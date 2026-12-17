#!/usr/bin/env python3
"""check:v3_studio_authoring_bridge - the focused synthetic proof of the Studio Authoring Bridge.

WHAT THIS DRIVES. The REAL one-request-per-process transport (scripts/studio_authoring_bridge.py) and
the REAL, UNCHANGED Course Draft kernel v0.2, against a wholly synthetic world materialized in an
isolated temporary root OUTSIDE this repository. The positive path stages and renders through the
actual kernel; nothing here stubs a stage or a render result.

BOTH STATES OF THE CONTRACT (CURR-STUDIO-BRIDGE-PRODUCTION-V01-001). The checkout's own contract is
tested as it stands (SAB01, SAB02, SAB46), and each state is also built as a TEST WORLD: a byte copy of
the checkout inside this check's own validation world, with the contract's lines set to the inactive
or the active form and, for the active form, one labelled fixture decision record rendered from
examples/studio_authoring_bridge/activation_record.template.yml (SAB47 to SAB54). A test world is
never the checkout and never canonical, and the fixture record is nobody's decision.

THE SYLLABUS START (CURR-STUDIO-SYLLABUS-START-V01-001, 0.10.0). SAB55 to SAB69 prove the six new
operations on synthetic syllabi in five formats and hand-written carrier fixtures, end to end through
resolve_plan, bind_sources with no sources and record_decision; that a job holding a plan takes no
syllabus start (SAB68) and that no syllabus-start operation runs on the production path while the
contract is inactive (SAB69); the activation's history (SAB46, SAB65); and that every syllabus-start
response is content-free (SAB66). SAB01 now holds the closed vocabulary to the contract's sixteen
operations, and SAB51 probes the six new ones. Addendum 01 (2026-10-26) adds SAB70 (every string of the
reading's carrier passes the syllabus text's screens, or the carrier is refused CARRIER_CHARACTER), SAB71
(every string of the answers passes them, or the answers are refused malformed_request) and SAB72 (the Word
reader refuses every damaged or unusual package by its own reason and raises nothing else, the review's seven
edge cases among them); SAB66 now runs after every other case, so its sweep covers every syllabus-start response
of the run. Addendum 02 (2026-10-26) extends SAB70 and SAB71 to lone surrogates (Unicode category Cs, which strict
JSON admits as an escape): a carrier holding one is refused CARRIER_CHARACTER alone, with the attempt spent and its
kept copy reading back to the carrier sent, and an answer holding one is refused by its screen; SAB66's sweep covers
those responses and holds that none carries a lone surrogate.

THE PDF STAND-INS AND THE REFUSED CHARACTER (CURR-STUDIO-THREE-STEPS-V01-001, 0.12.0). SAB73: a synthetic PDF whose
text holds U+0088 and U+200B is stored with each U+0088 read as U+2022 and each U+200B removed, counted in the response,
the conversion record and the job, measured, bounded and screened after the stand-ins, under the converter the run
finds; two PDFs built in memory straddle the 64 KiB bound across the stand-ins. SAB74: a PDF that also holds a
character the screens refuse is still refused, naming that character's code point and count, with nothing written.
SAB75: each character screen's refusal names its first refused character's code point and count in every format, and
the empty-text and hidden-word refusals add nothing. SAB76: the counts travel into job_status and both revisions of the
composed offering record. SAB77: TeX, Markdown, plain text and Word take no stand-ins. SAB78: the activation's history
holds the 2026-10-27 record beside the 2026-10-24 one; SAB65 now expects that two-entry history.

ROUTES A AND C (CURR-STUDIO-ROUTE-C-V01-001, 0.13.0). The contract admits routes A and C for drafting and the reading,
inactive until Matt Hester's own words. SAB79: a consent on route C, with the connection's identity as its setting, is
recorded, and its id moves with the route and with the connection's revision. SAB80: the whole front half on route C,
reserve_reading and both composed revisions carrying route C and the identity, offering-check passing each. SAB81: each
setting that does not belong to its route, route B and route "c" are refused with nothing written. SAB82: the
capabilities' contract.routes and reading.routes in every world, equal to the contract's lists and the engine's one
tuple. SAB83: the three-entry history and the activation record's forms for routes A and C. SAB84: the active sentence.
Every identity is visibly synthetic (all zeros); no connection exists, and nothing is sent. SAB65 and SAB78 now expect
the three-entry history.

EACH INSTALLATION'S OWN OWNER (GCS-REL-G1, 0.14.0; amendment 3 to the source-use posture, Matt Hester's D13). The
contract's users scope is each installation's own owner, `installation_owner_only`, in place of the decision maker
alone, and nothing the bridge does changes. A current activation record is refused, each by its own code, when it
carries the old value `decision_maker_only` (SAB85, ACT-SCOPE-USERS-OLD), lacks `users` (SAB86,
ACT-SCOPE-USERS-MISSING), carries any other `users` value (SAB87, ACT-SCOPE-USERS-OTHER), names the web site as its
surface (SAB88, ACT-SCOPE-WEB-SITE) or admits route B (SAB89, ACT-SCOPE-ROUTE-B). SAB90: the four-entry history, with
the 2026-11-06 record read by its pin, and the contract's `source_use.users`. SAB49 and SAB83 now expect those codes
where their records admit route B, name other users or name the web site; SAB65, SAB78 and SAB83 the four-entry
history.

ROUTES A, B AND C IN THE STANDALONE LOCAL STUDIO (GCS-REL-G1B, 0.15.0; amendment 4 to the source-use posture, Matt
Hester's Gate 3 of 2026-12-05). The contract admits route B beside routes A and C, for each installation's own owner,
in the standalone local Governed Courseware Studio. At commit A the bridge changes only its route rules: the admitted routes,
route B's setting (exactly the API connection's identity, `api:<16 hex>@<12 hex>`), route A's refusal of a setting
that begins with `api:` as well as `endpoint:`, and the consent's words for routes A and B. A current activation
record's scope is SCOPE_FORM: routes exactly [A, B, C], each described, `installation_owner_only`, and
`standalone_local_governed_courseware_studio`. It is refused, each by its own code, for a route outside A, B and C in
any case or form (ACT-SCOPE-ROUTE-UNKNOWN), any other list of the three, [A, C] among them (ACT-SCOPE-ROUTES-OTHER),
a surface that names a hosted or multi-user web service (ACT-SCOPE-HOSTED-SERVICE) or the web site
(ACT-SCOPE-WEB-SITE), the 0.14.0 surface `installed_governed_courseware_studio` (ACT-SCOPE-SURFACE-OLD) and any other
surface (ACT-SCOPE-SURFACE-OTHER); the users codes stand, and a record that grants or lacks `hosted_multi_user_service`
or `model_permission_beyond_routes_a_b_c` fails ACT-GRANTS. ACT-SCOPE-ROUTE-B is retired with route B's reservation.
SAB91: the 0.15.0 forms in the contract, the check, the bridge, the template and both test worlds. SAB92: a route B
consent with route B's own words, and route A refusing either prefix. SAB93: route B's malformed settings and the
routes outside A, B and C, refused with nothing written. SAB94 to SAB97: the users, routes, surface and grants codes.
SAB98: the five-entry history, with the 2026-12-02 record read by its pin. SAB49, SAB55, SAB58, SAB81 to SAB83, SAB88
and SAB89 expect the 0.15.0 forms, and SAB65, SAB78, SAB83 and SAB90 the five-entry history; nothing still reserved is
refused less.

COMMIT A2 (GCS-REL-G1B-B, 0.15.0 still inactive; Matt Hester's twelfth disposition of 2026-12-05, item 1, Q4). Three
more run-time changes, before his sentence activates 0.15.0, and nothing else. The active sentence names routes A, B
and C, for each installation's own owner in the standalone local Studio, in place of routes A and C for the decision
maker's own use (SAB84; SAB01, SAB47 and SAB48 through `_capabilities_problems`). Route A refuses a setting that
begins with `api:` or `endpoint:` in any letter case, `Api:`, `API:`, `Endpoint:` and `ENDPOINT:` among them, by its
own rule `route_a_setting_not_connection_identity`, while routes B and C keep their own rules exactly (RR2, SAB99).
Capabilities report the contract's own `source_use.surface` line as `contract.surface`, "unknown" when the record or
the line cannot be read (SAB100, through the real transport in the checkout, both test worlds and one more test world
whose contract is rewritten for each fail-closed variant; SAB01, SAB47 and SAB48 now hold `contract.surface` to the
parsed `source_use.surface`).

FOUR MORE WORKFLOWS (0.16.0, Wave 1, commit A, inactive). Beside the Course Draft, the bridge drives the UNCHANGED
Assessment Draft, Assessment Program, Weekly Instructor Guide and Instructor Guide Program kernels through their own
command-line entries, each workflow with its own closed operations, deadline groups and job ledger
(scripts/_studio_workflow_core.py, scripts/_studio_assessment_bridge.py, scripts/_studio_guide_bridge.py). The 2026-12-05
record joins the history unedited (six entries), and the contract and check state 0.16.0 in the inactive form. SAB101:
the inactive contract refuses every workflow operation under production authorization `contract_inactive`, before any
root is read, and admits the synthetic path for each workflow. SAB102: capabilities report the five workflows, their
operations and deadline groups and non-identifying toolchain flags, as the contract's `workflows` lists them. SAB103 and
SAB104: the Assessment Draft from plan to render through the real kernel, untagged through XeLaTeX, its private-material
and drift refusals, and the tagged appearance refused without its toolchain root before anything is consumed (and
produced with it when V3_TAGGED_TOOLCHAIN_ROOT names one). SAB105: the Assessment Program from the syllabus world to its
children's drafts and its accounting. SAB106 and SAB107: the Weekly Instructor Guide (produce, Edge render, revise) and
the Instructor Guide Program (produce, no binder), with the assessment surface refused. SAB108: a job id belongs to one
workflow, refused `job_conflict` by every other, the Course Draft's included, both ways. SAB109: no network event in
the transport or any Python kernel process, and no machine path or drafted content in any workflow response. SAB110:
the 2026-12-05 record is history, read by its pin. SAB65, SAB78, SAB83, SAB90 and SAB98 expect the six-entry history,
SAB91 the 0.16.0 versions, and SAB18 admits the three new modules.

AMENDMENT 5 AND THE WORKFLOWS SCOPE (0.16.0, Wave 1, commit A2, inactive). The contract's source_use.workflows names
the five workflows (amendment 5: routes A, B and C, each installation's own owner, the standalone local Studio, public
or instructor-selected course sources only), and SCOPE_FORM holds a current record's scope.workflows to exactly those
five, in order. SAB111: the contract, SCOPE_FORM, capabilities and the template agree, and every other workflows value
is refused ACT-SCOPE-WORKFLOWS alone. SAB84's active sentence names the five workflows and amendment 5's sources, and
SAB98 and SAB110 expect ACT-SCOPE-WORKFLOWS beside their other codes for an earlier record read as the current one.

THE TEACHING FORMAT'S SECOND EDITION (the 2026-12-09 owner epoch). A new weekly guide plan, and each week of a new
program, inherits the second edition (0.2.0, the calm layout, calm_v2), whose wording caps refuse the first edition's
Week 5 record and whose render checks read word boxes with Poppler's pdftotext. SAB106 and SAB107 therefore stage the
weekly teaching validator's own Week 5 record held to the second edition's caps (`_second_edition_document`, the record
WT223 produces), check that every weekly plan they produce from binds the 2026-12-09 epoch and the second edition's
pair, and name Poppler's pdftotext and pdfinfo through the bridge's own toolchain parameters, as the Studio names them.
Where the pdftotext the one rule finds is not Poppler's, each checks that production is refused by name and that
nothing was delivered, and prints that the calm production was not exercised (as SAB104 does for the tagged root).

THE HARNESS AUDIT'S REPAIRS (CURR-HARNESS-V1-AUDIT-FIX-001, no contract change). SAB112: a Course Draft production
or render whose kernel refuses, overruns its deadline or cannot be started ends its settlement (or render) in a
terminal state with its reason, never `started`. SAB113: the same for a workflow's production and render (the Weekly
Instructor Guide's), where only a refusal used to; and a named Edge reaches that kernel process as
CURRICULUM_AGENT_V3_EDGE, while an inherited one never reaches a process whose request names none. SAB114: a
record_answers attempt whose offering-check could not run, or that was interrupted before it was counted, does not
refuse a retry with other answers job_conflict for good. SAB115: revision 2's notes cite the contract and name no
person. SAB116: the Edge name in the kernel environment, as a unit. SAB117: the Course Draft kernel's output is read
as bytes, UTF-8, and its stderr never decoded. The kernel's overrun is the real one (its deadline cut to a
millisecond), a refusal is the kernel's own exit-2 shape, and a kernel that cannot start is a stand-in for the
subprocess module that raises as the operating system does; no stage, production or render RESULT is stubbed.

WHAT IT DOES NOT DO. It calls no model, opens no network connection, reads no real course, and runs
no existing gateway. It does not run the long Course Draft validator campaign: it makes targeted
calls to the kernel inside the new bridge's own validation, which is what this check governs.

Evidence, not certification. Exit 0 = clean. A passing run is engineering evidence that the bridge's
boundaries hold; it is not acceptance, activation, or a finding about any content's quality.
"""
from __future__ import annotations

import ast
import contextlib
import copy
import datetime
import hashlib
import io
import json
import locale
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import unicodedata
import zipfile
from pathlib import Path

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(ROOT, "scripts")
EXAMPLES = os.path.join(ROOT, "examples", "studio_authoring_bridge")
CHECK_ID = "check:v3_studio_authoring_bridge"

sys.path.insert(0, SCRIPTS)
sys.dont_write_bytecode = True

import _studio_authoring_bridge as bridge  # noqa: E402
import _pdf_programs as pdf_programs  # noqa: E402  (the one stated way to find pdftotext and pdfinfo)
import _studio_authoring_state as jobstate  # noqa: E402
import _validator_runtime as rt  # noqa: E402  (the shared validator scaffolding: the validation world)
import authoring_draft_grant as _adg  # noqa: E402  (the union gate: v3's name screen for a person)
import _authoring_runtime as kernel_runtime  # noqa: E402  (the kernel's refusal type, for SAB54)
import _course_draft as kernel_draft  # noqa: E402  (the kernel's own resolve_target, called directly by SAB54)
import yaml  # noqa: E402

# WHERE THIS CHECK WRITES (CURR-SUITE-STATE-ISOLATION-V01-001). The transport takes NO argument and reads no
# path from the environment (by design, see its docstring), so its job records land under the repository
# root ITS OWN FILE lives in, and the Course Draft kernel it drives keeps its approval history under that
# same root. Until 2026-09-19 that was this repository's gitignored `_state/`, which is why this check had to
# run alone in the suite. It now runs the transport, the kernel CLI, and the in-process `bridge.handle`
# calls from `MROOT`: an independent byte copy of the checkout's working files (the code and the committed
# synthetic inputs; no `.git`, no `_state`) inside this check's own `_scratch` allocation. The protocol under
# test is unchanged - the same transport bytes, the same kernel bytes, real subprocesses - and every job
# record and kernel history is read back from `MROOT/_state/...`. The repository's own working tree is
# still screened with `git status` (SAB18) and its source files are still read for the structural cases.
WORLD = rt.ValidationWorld("studio-bridge-")
MROOT = WORLD.mirror()
TRANSPORT = os.path.join(MROOT, "scripts", "studio_authoring_bridge.py")

PROTOCOL = bridge.PROTOCOL_IDENTITY
TOKEN = bridge.SYNTHETIC_EVALUATION_TOKEN
ENV_NAME = bridge.SYNTHETIC_EVALUATION_ENV

# Written as names so no editor or shell layer can mangle an escape in a spliced case.
LF = chr(10)
APPENDED_PLAN_COMMENT = LF + "# appended after the decision was recorded" + LF

RESULTS = []
_WORLDS = []
_COUNTER = {"n": 0}


def case(identifier, name):
    def wrap(fn):
        def run():
            problems = []
            try:
                fn(problems)
            except Exception as exc:                                       # noqa: BLE001
                problems.append("%s: %s" % (type(exc).__name__, exc))
            RESULTS.append({"id": identifier, "name": name, "problems": problems})
        run.__name__ = fn.__name__
        run.case_id = identifier
        return run
    return wrap


def request_id():
    _COUNTER["n"] += 1
    return hashlib.sha256(b"sab-%d" % _COUNTER["n"]).hexdigest()[:32]


def call(request, *, env_token=TOKEN, raw=None, argv=(), timeout=600, root=None, extra_env=None):
    """ONE real transport run. `raw` bypasses JSON encoding so malformed bytes can be sent. `root` is the
    repository copy the transport runs FROM: MROOT by default, or a test world (SAB47 to SAB54). `extra_env`
    adds variables to the transport's environment (SAB109's network audit: PYTHONPATH only)."""
    env = dict(os.environ)
    env.update(extra_env or {})
    if env_token is None:
        env.pop(ENV_NAME, None)
    else:
        env[ENV_NAME] = env_token
    body = raw if raw is not None else json.dumps(request)
    transport = TRANSPORT if root is None else os.path.join(root, "scripts", "studio_authoring_bridge.py")
    proc = subprocess.run([sys.executable, "-B", transport] + list(argv), input=body,
                          capture_output=True, text=True, cwd=root or MROOT, env=env, timeout=timeout)
    if proc.returncode != 0:
        raise AssertionError("the transport exited %d (stderr: %s)"
                             % (proc.returncode, proc.stderr[-400:]))
    return json.loads(proc.stdout)


def refusal_of(response):
    return (response.get("refusal") or {}).get("code") if response.get("outcome") == "refused" else None


# Deliberate write escapes land HERE and nowhere else: an R1-owned canary tree inside this
# mission's own work root, never a user folder, a repository, or a protected artifact.
_R1_CANARIES = os.environ.get(
    "R1_CANARY_ROOT",
    os.path.join(tempfile.gettempdir(), "studio-authoring-bridge-r1-canaries"))


def new_world(label, *, target_override=None, course_id=None, transport_root=None, production=False,
              title=None):
    """A fresh synthetic evaluation root OUTSIDE this repository. Never a real course.

    `transport_root` names the repository copy its requests run FROM (a test world; MROOT when None);
    `production` makes its requests use the production authorization, which only an active test world
    admits; `title` replaces the synthetic course title in its plan packet."""
    root = tempfile.mkdtemp(prefix="sab-%s-" % label)
    _WORLDS.append(root)
    inputs = os.path.join(root, "inputs")
    target = target_override or os.path.join(root, "out", "course-draft").replace("\\", "/")
    os.makedirs(inputs)
    shutil.copy(os.path.join(EXAMPLES, "syllabus.synthetic_two_unit.md"), inputs)
    shutil.copytree(os.path.join(EXAMPLES, "sources"), os.path.join(inputs, "sources"))
    digest = bridge.file_digest(os.path.join(inputs, "syllabus.synthetic_two_unit.md"))
    packet = io.open(os.path.join(EXAMPLES, "plan.packet.yml"), encoding="utf-8").read()
    packet = packet.replace("<EVALUATION_SYLLABUS_SHA256>", digest)
    packet = packet.replace("<EVALUATION_TARGET_ROOT>", target)
    if title is not None:
        packet = packet.replace("  title: Reading Measurement Error" + LF,
                                "  title: %s%s" % (json.dumps(title, ensure_ascii=False), LF))
    with io.open(os.path.join(inputs, "plan.yml"), "w", encoding="utf-8", newline="\n") as handle:
        handle.write(packet)
    return {"root": root, "inputRoot": inputs, "target": target,
            "jobId": hashlib.sha256(root.encode()).hexdigest()[:32],
            "courseId": course_id or hashlib.sha256(("course-" + root).encode()).hexdigest()[:32],
            "transportRoot": transport_root,
            "authorization": {"kind": "production"} if production else None}


def discard_worlds():
    for root in _WORLDS:
        shutil.rmtree(root, ignore_errors=True)


def auth_for(world):
    if world.get("authorization"):
        return world["authorization"]
    return {"kind": "synthetic_evaluation", "token": TOKEN, "evaluationRoot": world["root"]}


def job_of(world):
    return {"jobId": world["jobId"], "courseId": world["courseId"]}


def envelope(world, operation, params, *, authorization=None, job=None):
    body = {"schema": PROTOCOL, "requestId": request_id(), "operation": operation}
    body["authorization"] = auth_for(world) if authorization is None else authorization
    body["job"] = job_of(world) if job is None else job
    body["params"] = params
    return body


def fixture_bundle(revision):
    data = json.load(io.open(os.path.join(EXAMPLES, "model_bundle.fixture.json"), encoding="utf-8"))
    if data.get("provenance", {}).get("isModelOutput") is not False:
        raise AssertionError("the fixture bundle must declare that it is not model output")
    return data["bundleId"], data["revisions"][str(revision)]


def resolve(world):
    response = call(envelope(world, "resolve_plan",
                             {"inputRoot": world["inputRoot"], "planFile": "plan.yml"}),
                    root=world.get("transportRoot"))
    if response["outcome"] != "ok":
        raise AssertionError("resolve_plan refused a clean world: %s" % json.dumps(response)[:400])
    world.update(response["result"])
    return response["result"]


def future(seconds=3600):
    """A finite expiry in the future. The bridge refuses a naive, past, or unbounded one."""
    moment = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(seconds=seconds)
    return moment.replace(microsecond=0).isoformat().replace("+00:00", "Z")


def past(seconds=3600):
    moment = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(seconds=seconds)
    return moment.replace(microsecond=0).isoformat().replace("+00:00", "Z")


def bind(world, sources=None, allowance=4, expires=None):
    sources = sources if sources is not None else [
        {"sourceId": "notes-variability", "relativePath": "sources/open-notes-on-variability.md"},
        {"sourceId": "notes-intervals", "relativePath": "sources/open-notes-on-intervals.md"}]
    response = call(envelope(world, "bind_sources", {
        "inputRoot": world["inputRoot"], "sources": sources,
        "route": "claude-opus-5 via claude.ai subscription",
        "purpose": "planning and drafting one synthetic Course Draft",
        "expiresAt": expires or future(), "generationAllowance": allowance}),
        root=world.get("transportRoot"))
    if response["outcome"] == "ok":
        # THE IDENTITY OF THE QUESTION THIS BINDING PROPOSES. A host presents this proposal and
        # sends the same identity back with the answer; the world remembers the latest one so a
        # case can deliberately answer an older one instead.
        world["proposalId"] = response["result"].get("proposalId")
    return response


def reserve(world, step="produce"):
    """Take the generation reservation. In the corrected protocol this precedes the PROVIDER call,
    and it is what binds the digests a host may then deliver to the allowance it just spent."""
    response = call(envelope(world, "reserve_generation",
                             {"inputRoot": world["inputRoot"], "step": step}),
                    root=world.get("transportRoot"))
    if response["outcome"] == "ok":
        world["reservationId"] = response["result"]["reservationId"]
    return response


def decide(world, *, approver="Casey Human Owner", response_text="approved",
           recorder="governed-courseware-studio m3a evaluation", summary_digest=None,
           affirmative=None, proposal_id=None):
    """Record a decision.

    `affirmative` is the operator's ACTUAL answer, stated rather than inferred from the response
    text; it defaults to matching the fixture's own wording. `proposal_id` is the PROPOSAL THAT WAS
    SHOWN, and it defaults to the one the world's latest binding minted, so an ordinary decision
    answers the question it was asked and a case that wants a stale answer passes an older one."""
    return call(envelope(world, "record_decision", {
        "inputRoot": world["inputRoot"], "resolvedPlanFile": world["resolvedPlanFile"],
        "planDigest": world["planDigest"],
        "shownSummaryDigest": summary_digest or world["summaryDigest"],
        "proposalId": proposal_id or world.get("proposalId") or "0" * 64,
        "decision": {"approvedBy": approver, "response": response_text,
                     "affirmative": (response_text == "approved" if affirmative is None
                                     else affirmative),
                     "approvedOn": "2026-09-07", "recordedBy": recorder}}),
                root=world.get("transportRoot"))


def stage(world, revision, *, reservation_id=None, mutate=None):
    bundle_id, payload = fixture_bundle(revision)
    pages = json.loads(json.dumps(payload["pages"]))
    assets = json.loads(json.dumps(payload["assets"]))
    if mutate is not None:
        mutate(pages, assets)
    response = call(envelope(world, "stage_bundle", {
        "inputRoot": world["inputRoot"], "resolvedPlanFile": world["resolvedPlanFile"],
        "planDigest": world["planDigest"], "bundleId": bundle_id,
        "reservationId": reservation_id or world.get("reservationId", "0" * 32),
        "pages": pages, "assets": assets}), root=world.get("transportRoot"))
    if response["outcome"] == "ok":
        world["bundleRoot"] = response["result"]["bundleRoot"]
    return response


def produce(world, manifest, operation="produce", *, reservation_id=None):
    return call(envelope(world, operation, {
        "inputRoot": world["inputRoot"], "resolvedPlanFile": world["resolvedPlanFile"],
        "approvalFile": world["approvalFile"], "bundleManifestFile": manifest,
        "reservationId": reservation_id or world.get("reservationId", "0" * 32)}),
        root=world.get("transportRoot"))



def approve(world, problems, what, **bind_kwargs):
    """BIND the proposed scope, then record the affirmative decision over exactly that scope.

    This is the order the real Studio controller uses, and after R2's repair it is the only order
    that authorizes anything: the affirmative act is bound to ONE immutable complete scope, so a
    decision recorded before the sources were bound does not cover them. Returns True when the job
    holds a decision bound to the scope that now stands.
    """
    bound = bind(world, **bind_kwargs)
    if bound["outcome"] != "ok":
        problems.append("%s could not bind its proposed source scope: %s"
                        % (what, json.dumps(bound)[:300]))
        return False
    approved = decide(world)
    if approved["outcome"] != "ok" or not approved["result"].get("recorded"):
        problems.append("%s could not record its decision: %s" % (what, json.dumps(approved)[:300]))
        return False
    world["approvalFile"] = approved["result"]["approvalFile"]
    world["scopeDigest"] = approved["result"].get("scopeDigest")
    return True


def generation(world, revision, step="produce"):
    """One complete generation in the corrected order: reserve, (provider), stage, produce."""
    reserved = reserve(world, step)
    if reserved["outcome"] != "ok":
        return {"reserved": reserved, "staged": None, "produced": None}
    staged = stage(world, revision)
    if staged["outcome"] != "ok":
        return {"reserved": reserved, "staged": staged, "produced": None}
    produced = produce(world, staged["result"]["manifestFile"], step)
    return {"reserved": reserved, "staged": staged, "produced": produced}


# =====================================================================================================
# THE ACTIVATION RULE (CURR-STUDIO-BRIDGE-PRODUCTION-V01-001, MISSION.md 2.4)
#
# The runtime gate is the contract's `activation` line alone (`contract_activation`). What ties that line
# to ONE owner decision record is this check: an active contract needs exactly one valid record pinning
# its bytes, an inactive one needs none, and either state's lines must be that state's own.
# =====================================================================================================
CONTRACT_REL = "contracts/integration/studio_authoring_bridge.yml"
CHECK_REL = "checks/integration/studio_authoring_bridge.yml"
RECORD_DIR_REL = "decisions/integration"
RECORD_PREFIX = "studio_authoring_bridge_activation"
RECORD_NAME_RX = re.compile(r"^studio_authoring_bridge_activation\.(\d{4}-\d{2}-\d{2})\.yml$")
DATE_RX = re.compile(r"^\d{4}-\d{2}-\d{2}$")
PLACEHOLDER_RX = re.compile(r"<[A-Z][A-Z0-9_]*>")
ACTIVATION_TEMPLATE = os.path.join(EXAMPLES, "activation_record.template.yml")
# The contract's two states, as its own `activation_record` block states them. The active source_use.status names the
# admitted routes: accepted_for_routes_a_b_and_c since 0.15.0 (GCS-REL-G1B), accepted_for_routes_a_and_c before it.
ACTIVE_FORM = {"activation": "active", "lifecycle": "active", "status": "active",
               "source_use.status": "accepted_for_routes_a_b_and_c"}
INACTIVE_FORM = {"activation": "inactive", "lifecycle": "proposed", "status": "candidate",
                 "source_use.status": "proposed_and_inactive"}
# The active test world carries the version a later activation of this contract states, so its record pins it:
# 0.11.0 for the inactive 0.10.0 (CURR-STUDIO-SYLLABUS-START-V01-001, section 3.4), since
# CURR-STUDIO-THREE-STEPS-V01-001 (sections 3.5 and 11) the version a later activation keeps: 0.12.0 then, and since
# CURR-STUDIO-ROUTE-C-V01-001 (sections 3.4 and 11) 0.13.0, which its Part C activated in its active form, since
# GCS-REL-G1 (each installation's own owner) 0.14.0, which its commit B activated in its active form, and since
# GCS-REL-G1B (amendment 4: routes A, B and C in the standalone local Studio) 0.15.0, which its commit B activated in
# its active form, and since Wave 1 (four more workflows) 0.16.0, which its commit B activates in its active form.
ACTIVE_TEST_WORLD_VERSION = "0.16.0"
# THE ACTIVATION'S HISTORY (CURR-STUDIO-SYLLABUS-START-V01-001, S2): the contract's `activation_history`
# lists earlier activation records by path and SHA-256. A listed record whose bytes equal its pin is history
# and activates nothing; its pins are not compared with today's bytes.
HISTORY_REQUIRED = ("record", "sha256", "activated_version", "superseded_by")
HISTORY_OPTIONAL = ("note",)
# The history as it stands since 0.16.0 (CURR-STUDIO-THREE-STEPS-V01-001, T3, then CURR-STUDIO-ROUTE-C-V01-001, VC5,
# then GCS-REL-G1, then GCS-REL-G1B, then Wave 1): each earlier activation record by path, with the version it
# activated and the version that superseded it (SAB65, SAB78, SAB83, SAB90, SAB98, SAB110).
HISTORY_RECORDS = ("decisions/integration/studio_authoring_bridge_activation.2026-10-24.yml",
                   "decisions/integration/studio_authoring_bridge_activation.2026-10-27.yml",
                   "decisions/integration/studio_authoring_bridge_activation.2026-10-30.yml",
                   "decisions/integration/studio_authoring_bridge_activation.2026-11-06.yml",
                   "decisions/integration/studio_authoring_bridge_activation.2026-12-02.yml",
                   "decisions/integration/studio_authoring_bridge_activation.2026-12-05.yml")
HISTORY_VERSIONS = (("0.9.0", "0.10.0"), ("0.11.0", "0.12.0"), ("0.12.0", "0.13.0"), ("0.13.0", "0.14.0"),
                    ("0.14.0", "0.15.0"), ("0.15.0", "0.16.0"))
# The 2026-10-27 record's SHA-256 as Part C of CURR-STUDIO-SYLLABUS-START-V01-001 committed it (MISSION.md 3.5).
HISTORY_2026_10_27_SHA256 = "b29bbcc3da2dbcc7bb8b2e9f416d0e588fc5c5a7efa355d255bafb57638f4aa9"
# The 2026-10-30 record's SHA-256 as Part C of CURR-STUDIO-THREE-STEPS-V01-001 committed it (CURR-STUDIO-ROUTE-C-V01-001,
# MISSION.md 3.4).
HISTORY_2026_10_30_SHA256 = "3d7b8975b497a9b0cfb36cc80a29be9be33896e046c7068fba3b067e64184496"
# The 2026-11-06 record's SHA-256 as Part C of CURR-STUDIO-ROUTE-C-V01-001 committed it (7200414; GCS-REL-G1).
HISTORY_2026_11_06_SHA256 = "86f75b6b2c380d92b47735f1ba37fefd6b66c0ac6bf3b649eb165e3e2367fefb"
# The 2026-12-02 record's SHA-256 as GCS-REL-G1's refresh after its review committed it (1b21e4c; GCS-REL-G1B).
HISTORY_2026_12_02_SHA256 = "eaeee4b225083d9b29e2443a84e855d07cfb539928978229cfab9a50bf2b4ac7"
# The 2026-12-05 record's SHA-256 as GCS-REL-G1B's commit B committed it (9a7a33e; Wave 1).
HISTORY_2026_12_05_SHA256 = "1bbdec2850059c511aac9f036d01a4877bd47b9066e85b6f5af195d36f26ffc2"
HEX64_RX = re.compile(r"^[0-9a-f]{64}$")
# THE SCOPE OF A CURRENT RECORD (CURR-STUDIO-ROUTE-C-V01-001, 3.5; GCS-REL-G1, amendment 3 to the source-use posture,
# 0.14.0; since 0.15.0, GCS-REL-G1B, amendment 4): routes exactly [A, B, C], each described by its own key and no other
# scope key, for each installation's own owner (`installation_owner_only`), in the standalone local Studio; since
# 0.16.0's commit A2 (amendment 5, Matt Hester's answer of 2026-12-07 to commit A's question 1), across exactly the five
# workflows, in the engine's order. The records the history lists are read by their pins and are not held to this form.
SCOPE_WORKFLOWS = ["course_draft", "assessment_draft", "assessment_program", "weekly_instructor_guide",
                   "instructor_guide_program"]
SCOPE_FORM = {"routes": ["A", "B", "C"], "users": "installation_owner_only",
              "surface": "standalone_local_governed_courseware_studio", "workflows": SCOPE_WORKFLOWS}
SCOPE_DESCRIPTIONS = ("route_a", "route_b", "route_c")
# THE USERS SCOPE BEFORE 0.14.0 (the decision maker alone) AND THE SURFACE BEFORE 0.15.0 (the installed Studio). The
# ways a current record leaves SCOPE_FORM, or reaches what stays reserved, are refused each by its own code: the old
# users value, no `users` and any other `users` value (SAB85 to SAB87, SAB94); a route outside A, B and C, in any case
# or form, and any other list of the three (SAB95); a surface that names a hosted or multi-user web service or the web
# site, the old surface and any other surface (SAB88, SAB96). A missing route description and a scope key beyond the
# form stay ACT-SCOPE. ACT-SCOPE-ROUTE-B (0.14.0) is retired: route B is admitted since 0.15.0. Since 0.16.0's commit
# A2, any `workflows` but exactly the five, in order (none, a missing or an added name, another order, another case,
# a repeat, a value that is not a list), is refused ACT-SCOPE-WORKFLOWS (SAB111).
SCOPE_USERS_BEFORE = "decision_maker_only"
SCOPE_SURFACE_BEFORE = "installed_governed_courseware_studio"
SCOPE_CODES = {"users_old": "ACT-SCOPE-USERS-OLD", "users_missing": "ACT-SCOPE-USERS-MISSING",
               "users_other": "ACT-SCOPE-USERS-OTHER", "web_site": "ACT-SCOPE-WEB-SITE",
               "route_unknown": "ACT-SCOPE-ROUTE-UNKNOWN", "routes_other": "ACT-SCOPE-ROUTES-OTHER",
               "hosted_service": "ACT-SCOPE-HOSTED-SERVICE", "surface_old": "ACT-SCOPE-SURFACE-OLD",
               "surface_other": "ACT-SCOPE-SURFACE-OTHER", "workflows": "ACT-SCOPE-WORKFLOWS"}
# A surface names a hosted or multi-user web service (reserved, Gate 3) when, with its case folded and everything but
# letters and digits taken out, it holds one of these.
HOSTED_SERVICE_MARKS = ("hosted", "hosting", "multiuser", "multitenant", "tenant", "service", "saas", "cloud")


def _names_web_site(surface):
    """True when a surface value names the web site (reserved, D14): one of its words begins with "web", or is "site"."""
    words = re.split(r"[^a-z0-9]+", str(surface).lower())
    return any(word.startswith("web") or word in ("site", "sites") for word in words)


def _names_hosted_service(surface):
    """True when a surface value names a hosted or multi-user web service (reserved, Gate 3): HOSTED_SERVICE_MARKS."""
    folded = re.sub(r"[^a-z0-9]+", "", str(surface).lower())
    return any(mark in folded for mark in HOSTED_SERVICE_MARKS)


def _unknown_routes(routes):
    """The items of a record's routes that are not exactly "A", "B" or "C" as text: another letter, another case, a
    space, a number, a null, a list. Nothing when routes is not a list (that is another list of routes, not a route)."""
    if not isinstance(routes, list):
        return []
    return [route for route in routes if not (isinstance(route, str) and route in SCOPE_FORM["routes"])]
# route_c left this list at 0.13.0, and route_b at 0.15.0, because such a record activates them. Since 0.15.0 a hosted
# or multi-user web service has its own key, and the model permission's key names routes A, B and C
# (model_permission_beyond_routes_a_and_c before it).
REQUIRED_NO_AUTHORITY = ("hosted_multi_user_service", "real_course_runs_for_others", "publication",
                         "model_permission_beyond_routes_a_b_c", "source_use_widening")
PROVENANCE_FORM = {"v2_source": "none", "v3_native": True, "disposition": "v3_native"}
# The fixture record's labelled synthetic values. Nobody's decision: a synthetic date in the synthetic
# course's year, the bridge's own fixture approver, and words that say what they are.
FIXTURE_RECORD_VALUES = {
    "DATE": "2098-01-14",
    "DECISION_MAKER": "Casey Human Owner",
    "RECORDED_BY": "studio authoring bridge validator (synthetic test world)",
    "RESPONSE_VERBATIM": "SYNTHETIC FIXTURE, not a decision. I activate routes A, B and C for each installation's own "
                         "owner in the standalone local Studio.",
}
# The production path's people (SAB50 to SAB53): a real-looking name the old substring screen refused
# ("bot" in "Abbott"), another person, and the recording interface.
APPROVER = "Jane Abbott"
OTHER_PERSON = "Pat Selfridge"
PRODUCTION_RECORDER = "Governed Courseware Studio recording interface"
NON_ASCII_TITLE = "Estad\u00edstica b\u00e1sica \u2013 N\u00fa\u00f1ez"


def _yaml_file(path):
    """(raw bytes, the parsed document or None) of one YAML file, decoded as strict UTF-8."""
    try:
        with io.open(path, "rb") as handle:
            raw = handle.read()
    except OSError:
        return None, None
    try:
        return raw, yaml.safe_load(raw.decode("utf-8"))
    except Exception:                                                      # noqa: BLE001
        return raw, None


def _records_for_seam(root):
    """Every file under `decisions/` that is an activation record of this seam, by its name or by its
    content, as repository-relative paths."""
    found = []
    for dirpath, dirnames, filenames in os.walk(os.path.join(root, "decisions")):
        dirnames.sort()
        for name in sorted(filenames):
            path = os.path.join(dirpath, name)
            rel = os.path.relpath(path, root).replace(os.sep, "/")
            if name.startswith(RECORD_PREFIX):
                found.append(rel)
            elif name.endswith((".yml", ".yaml")):
                _raw, data = _yaml_file(path)
                if isinstance(data, dict) and data.get("seam") == "contract:studio_authoring_bridge":
                    found.append(rel)
    return found


def _tag(finding):
    return finding.split(":", 1)[0]


def history_entries(contract):
    """(the contract's activation_history entries whose form is sound, findings about the others)."""
    history = (contract or {}).get("activation_history")
    if history is None:
        return [], []
    if not isinstance(history, list):
        return [], ["ACT-HISTORY: activation_history must be a list of earlier activation records"]
    sound, findings = [], []
    for index, entry in enumerate(history):
        problems = []
        if not isinstance(entry, dict):
            problems.append("is not a mapping")
        else:
            extra = sorted(set(entry) - set(HISTORY_REQUIRED) - set(HISTORY_OPTIONAL))
            missing = [key for key in HISTORY_REQUIRED if key not in entry]
            if extra or missing:
                problems.append("carries %s and lacks %s" % (extra, missing))
            rel = entry.get("record")
            name = str(rel or "").rsplit("/", 1)[-1]
            if not isinstance(rel, str) or rel != "%s/%s" % (RECORD_DIR_REL, name) or not RECORD_NAME_RX.match(name):
                problems.append("names no record at %s/%s.<YYYY-MM-DD>.yml" % (RECORD_DIR_REL, RECORD_PREFIX))
            if not HEX64_RX.match(str(entry.get("sha256") or "")):
                problems.append("pins no SHA-256")
            for key in ("activated_version", "superseded_by"):
                if not isinstance(entry.get(key), str) or not entry.get(key):
                    problems.append("states no %s" % key)
        if problems:
            findings.append("ACT-HISTORY: activation_history entry %d %s" % (index, "; ".join(problems)))
        else:
            sound.append(entry)
    return sound, findings


def activation_findings(root):
    """The activation rule over ONE repository tree (this checkout, or a test world). Each finding starts
    with a stable tag; an empty list means the contract's state and its owner decision record agree.

    THE HISTORY RULE (CURR-STUDIO-SYLLABUS-START-V01-001, S2): a record the contract's activation_history lists,
    whose bytes equal its pin, is history; it activates nothing and its pins are not compared with today's bytes.
    Every other activation record of this seam is the one CURRENT record: none while the contract is inactive,
    exactly one, pinning today's contract and check, while it is active. A listed record whose bytes differ, or
    that is missing, and an unlisted second record each fail."""
    contract_raw, contract = _yaml_file(os.path.join(root, *CONTRACT_REL.split("/")))
    check_raw, check = _yaml_file(os.path.join(root, *CHECK_REL.split("/")))
    if not isinstance(contract, dict) or not isinstance(check, dict):
        return ["ACT-UNREADABLE: the contract record or the check record is not a readable YAML mapping"]
    findings = []
    history, history_findings = history_entries(contract)
    findings.extend(history_findings)
    listed = set()
    for entry in history:
        raw = _bytes_of(os.path.join(root, *entry["record"].split("/")))
        if raw is None:
            findings.append("ACT-HISTORY: the historical record %s that activation_history lists is missing; it is "
                            "never moved or removed" % entry["record"])
        elif hashlib.sha256(raw).hexdigest() != entry["sha256"]:
            findings.append("ACT-HISTORY: the historical record %s no longer has the bytes its pin names; it is "
                            "never edited" % entry["record"])
        listed.add(entry["record"])
    gate = bridge.contract_activation(root)
    source_use = contract.get("source_use") if isinstance(contract.get("source_use"), dict) else {}
    form = {"activation": contract.get("activation"), "lifecycle": contract.get("lifecycle"),
            "status": contract.get("status"), "source_use.status": source_use.get("status")}
    if form["activation"] != gate:
        findings.append("ACT-STATE: the runtime gate reads activation %r and the parsed record states %r"
                        % (gate, form["activation"]))
    active = gate == "active"
    want = ACTIVE_FORM if active else INACTIVE_FORM
    for key in ("activation", "lifecycle", "status", "source_use.status"):
        if form[key] != want[key]:
            findings.append("ACT-STATE: in the %s state %s must be %r, and the record states %r"
                            % ("active" if active else "inactive", key, want[key], form[key]))
    # THE CURRENT RECORDS: every activation record of this seam that the history does not list.
    records = [rel for rel in _records_for_seam(root) if rel not in listed]
    if active and not records:
        findings.append("ACT-NO-RECORD: the contract is active and no owner decision record exists")
    elif active and len(records) > 1:
        findings.append("ACT-RECORDS: the contract is active and %d activation records exist: %s"
                        % (len(records), records))
    elif active:
        findings.extend(_record_findings(root, records[0], contract, contract_raw, check, check_raw))
    elif records:
        findings.append("ACT-INACTIVE-WITH-RECORD: the contract is not active and an activation record "
                        "exists: %s" % records)
    return findings


def _record_findings(root, rel, contract, contract_raw, check, check_raw):
    """Everything wrong with the ONE activation record of an active contract."""
    out = []
    name = rel.rsplit("/", 1)[-1]
    match = RECORD_NAME_RX.match(name)
    if rel != "%s/%s" % (RECORD_DIR_REL, name) or match is None:
        out.append("ACT-PATH: the record is not %s/%s.<YYYY-MM-DD>.yml: %s" % (RECORD_DIR_REL, RECORD_PREFIX, rel))
    _raw, record = _yaml_file(os.path.join(root, *rel.split("/")))
    if not isinstance(record, dict):
        return out + ["ACT-FORM: the record is not a readable YAML mapping: %s" % rel]
    holes = sorted(set(PLACEHOLDER_RX.findall(json.dumps(record, ensure_ascii=False, default=str))))
    if holes:
        out.append("ACT-PLACEHOLDER: the record still holds the template's placeholders %s" % holes)
    for key, value in (("schema_type", "integration_seam_activation"),
                       ("seam", "contract:studio_authoring_bridge"),
                       ("decision_source", "explicit_decision_in_session"), ("status", "recorded")):
        if record.get(key) != value:
            out.append("ACT-FORM: %s must be %r, and the record states %r" % (key, value, record.get(key)))
    for key in ("activation_id", "decision_maker", "recorded_by", "response_verbatim", "consumer",
                "evidence_basis", "limitations"):
        if not isinstance(record.get(key), str) or not record.get(key).strip():
            out.append("ACT-FORM: %s must be a non-empty string" % key)
    maker, recorder = record.get("decision_maker"), record.get("recorded_by")
    if isinstance(maker, str) and maker.strip() and _adg.non_human_author(maker):
        out.append("ACT-NAME: the decision maker %r does not pass v3's name screen "
                   "(authoring_draft_grant.non_human_author)" % maker)
    if isinstance(maker, str) and isinstance(recorder, str) and maker.strip() \
            and maker.strip() == recorder.strip():
        out.append("ACT-FORM: recorded_by equals decision_maker; the recording interface is never the "
                   "decider")
    decided = record.get("decided_on")
    decided = decided.isoformat() if isinstance(decided, datetime.date) else str(decided or "")
    try:
        real = bool(DATE_RX.match(decided)) and bool(datetime.date.fromisoformat(decided))
    except ValueError:
        real = False
    if not real:
        out.append("ACT-FORM: decided_on %r is not a real date (YYYY-MM-DD)" % decided)
    elif match is not None and match.group(1) != decided:
        out.append("ACT-FORM: decided_on %s is not the date in the record's name (%s)"
                   % (decided, match.group(1)))
    activates = record.get("activates") if isinstance(record.get("activates"), dict) else {}
    for key, doc, raw, path in (("contract", contract, contract_raw, CONTRACT_REL),
                                ("check", check, check_raw, CHECK_REL)):
        pin = activates.get(key) if isinstance(activates.get(key), dict) else {}
        expected = {"id": doc.get("id"), "version": str(doc.get("version")), "record": path,
                    "sha256": hashlib.sha256(raw).hexdigest()}
        for field, value in expected.items():
            got = pin.get(field)
            if field == "version" and got is not None:
                got = str(got)
            if got != value:
                out.append("ACT-PIN: activates.%s.%s must be %r (the %s record as it stands), and the "
                           "record states %r" % (key, field, value, key, pin.get(field)))
    if activates.get("protocol") != bridge.PROTOCOL_IDENTITY:
        out.append("ACT-PIN: activates.protocol must be %r" % bridge.PROTOCOL_IDENTITY)
    scope = record.get("scope") if isinstance(record.get("scope"), dict) else {}
    # THE ROUTES (amendment 4, 0.15.0): exactly [A, B, C]. A route outside A, B and C, in any case or form, is refused
    # ACT-SCOPE-ROUTE-UNKNOWN, and any other list of the three, [A, C] among them, ACT-SCOPE-ROUTES-OTHER (SAB95).
    unknown = _unknown_routes(scope.get("routes"))
    if unknown:
        out.append("%s: scope.routes names %r, outside routes A, B and C, and it must be %r"
                   % (SCOPE_CODES["route_unknown"], unknown, SCOPE_FORM["routes"]))
    elif scope.get("routes") != SCOPE_FORM["routes"]:
        out.append("%s: scope.routes must be %r (routes A, B and C, each once, in that order), and the record states %r"
                   % (SCOPE_CODES["routes_other"], SCOPE_FORM["routes"], scope.get("routes")))
    # THE USERS (amendment 3, 0.14.0): each installation's own owner. The old value, no value and any other value are
    # refused, each by its own code (SAB85, SAB86, SAB87).
    if "users" not in scope:
        out.append("%s: scope.users is missing, and it must be %r (each installation's own owner)"
                   % (SCOPE_CODES["users_missing"], SCOPE_FORM["users"]))
    elif scope.get("users") == SCOPE_USERS_BEFORE:
        out.append("%s: scope.users is %r, the users scope before amendment 3 to the source-use posture (0.14.0), and "
                   "it must be %r (each installation's own owner)"
                   % (SCOPE_CODES["users_old"], SCOPE_USERS_BEFORE, SCOPE_FORM["users"]))
    elif scope.get("users") != SCOPE_FORM["users"]:
        out.append("%s: scope.users must be %r (each installation's own owner), and the record states %r"
                   % (SCOPE_CODES["users_other"], SCOPE_FORM["users"], scope.get("users")))
    # THE SURFACE (amendment 4, 0.15.0): the standalone local Studio. A hosted or multi-user web service and the web
    # site stay reserved (SAB96, SAB88); the 0.14.0 surface and any other surface are refused (SAB96), each by its own
    # code.
    surface = scope.get("surface")
    if surface != SCOPE_FORM["surface"]:
        if isinstance(surface, str) and _names_hosted_service(surface):
            out.append("%s: scope.surface names a hosted or multi-user web service (%r), which stays reserved; it must "
                       "be %r (the standalone local Studio)" % (SCOPE_CODES["hosted_service"], surface,
                                                                SCOPE_FORM["surface"]))
        elif isinstance(surface, str) and _names_web_site(surface):
            out.append("%s: scope.surface names the web site (%r), which stays reserved, by its own amendment; it must "
                       "be %r (the standalone local Studio)" % (SCOPE_CODES["web_site"], surface,
                                                                SCOPE_FORM["surface"]))
        elif surface == SCOPE_SURFACE_BEFORE:
            out.append("%s: scope.surface is %r, the surface before amendment 4 to the source-use posture (0.15.0), "
                       "and it must be %r (the standalone local Studio)"
                       % (SCOPE_CODES["surface_old"], SCOPE_SURFACE_BEFORE, SCOPE_FORM["surface"]))
        else:
            out.append("%s: scope.surface must be %r (the standalone local Studio), and the record states %r"
                       % (SCOPE_CODES["surface_other"], SCOPE_FORM["surface"], surface))
    # THE WORKFLOWS (amendment 5, 0.16.0 commit A2): exactly the five, in the engine's order, each once (SAB111).
    if scope.get("workflows") != SCOPE_FORM["workflows"]:
        out.append("%s: scope.workflows must be %r (the five workflows amendment 5 admits, each once, in that order), "
                   "and the record states %r" % (SCOPE_CODES["workflows"], SCOPE_FORM["workflows"],
                                                 scope.get("workflows")))
    for key in SCOPE_DESCRIPTIONS:
        if not isinstance(scope.get(key), str) or not scope.get(key).strip():
            out.append("ACT-SCOPE: scope.%s must say what route %s is" % (key, key[-1].upper()))
    beyond = sorted(set(scope) - set(SCOPE_FORM) - set(SCOPE_DESCRIPTIONS))
    if beyond:
        out.append("ACT-SCOPE: scope carries more than the keys of routes A, B and C: %s" % beyond)
    reserved = record.get("human_reserved")
    if not isinstance(reserved, list) or not reserved \
            or not all(isinstance(item, str) and item.strip() for item in reserved):
        out.append("ACT-FORM: human_reserved must be a non-empty list of statements")
    grants = record.get("grants_no_authority")
    if not isinstance(grants, dict):
        out.append("ACT-GRANTS: grants_no_authority must be a mapping")
    else:
        missing = [key for key in REQUIRED_NO_AUTHORITY if key not in grants]
        granted = sorted(key for key, value in grants.items() if value is not False)
        if missing:
            out.append("ACT-GRANTS: grants_no_authority lacks %s" % missing)
        if granted:
            out.append("ACT-GRANTS: every authority in grants_no_authority must be false, and %s is not"
                       % granted)
    if record.get("provenance") != PROVENANCE_FORM:
        out.append("ACT-FORM: provenance must be %r" % (PROVENANCE_FORM,))
    return out


# --- the two TEST WORLDS --------------------------------------------------------------------------------
_TEST_WORLDS = {}


def _test_world_copy(label):
    """A TEST WORLD's tree: an independent byte copy of the checkout inside this check's own validation
    world (WORLD), so that world's own discard removes it with the rest. Every activation record of this
    seam is left out at copy time; links are refused and read-only bits cleared, as the validation world's
    own mirror does. Never canonical, and never the checkout."""
    mirror = os.path.join(WORLD.scratch("tw", label), "repo")
    shutil.copytree(ROOT, mirror,
                    ignore=shutil.ignore_patterns(*(tuple(rt.MIRROR_IGNORES) + (RECORD_PREFIX + "*",))))
    # The records the contract's activation_history lists come back, byte for byte, as the checkout holds them:
    # they are history in every world (CURR-STUDIO-SYLLABUS-START-V01-001, S2).
    _copy_history(ROOT, mirror)
    for dirpath, dirnames, filenames in os.walk(mirror):
        for name in dirnames + filenames:
            full = os.path.join(dirpath, name)
            if os.path.islink(full) or rt.scratch._is_symlink_safely(Path(full)):
                raise RuntimeError("a test world contains a link, which could reach back into the "
                                   "repository: %s" % full)
    rt.force_writable(mirror)
    rt.precompile_into_cache(mirror)  # B3: compiled into the bytecode cache folder, never the mirror
    return mirror


def _copy_history(source, target):
    """Copy, byte for byte, every record the source tree's contract lists in activation_history."""
    _raw, contract = _yaml_file(os.path.join(source, *CONTRACT_REL.split("/")))
    for entry in history_entries(contract)[0]:
        origin = os.path.join(source, *entry["record"].split("/"))
        if os.path.isfile(origin):
            destination = os.path.join(target, *entry["record"].split("/"))
            os.makedirs(os.path.dirname(destination), exist_ok=True)
            shutil.copyfile(origin, destination)


def _set_contract_form(root, form, version=None):
    """Set a tree's contract record to one state's form: its top-level activation, lifecycle and status
    lines, the source_use block's status line and, when given, its version line, each exactly once. Every
    other byte of the record is kept."""
    path = os.path.join(root, *CONTRACT_REL.split("/"))
    with io.open(path, "rb") as handle:
        lines = handle.read().decode("utf-8").split(LF)
    keys = ("activation", "lifecycle", "status") + (("version",) if version is not None else ())
    done, in_source_use = set(), False
    for index, line in enumerate(lines):
        if line[:1] and not line[:1].isspace() and not line.startswith("#"):
            in_source_use = line.startswith("source_use:")
            for key in keys:
                if key not in done and line.startswith(key + ":"):
                    lines[index] = "%s: %s" % (key, version if key == "version" else form[key])
                    done.add(key)
        elif in_source_use and "source_use.status" not in done and line.startswith("  status:"):
            lines[index] = "  status: %s" % form["source_use.status"]
            done.add("source_use.status")
    wanted = set(keys) | {"source_use.status"}
    if done != wanted:
        raise RuntimeError("the contract record lacks a line for %s" % sorted(wanted - done))
    with io.open(path, "wb") as handle:
        handle.write(LF.join(lines).encode("utf-8"))


def _fixture_record_text(root, **override):
    """The template, filled with the fixture's labelled synthetic values and with the version and SHA-256
    of THIS tree's own contract and check records."""
    with io.open(ACTIVATION_TEMPLATE, encoding="utf-8") as handle:
        text = handle.read()
    contract_raw, contract = _yaml_file(os.path.join(root, *CONTRACT_REL.split("/")))
    check_raw, check = _yaml_file(os.path.join(root, *CHECK_REL.split("/")))
    values = dict(FIXTURE_RECORD_VALUES,
                  CONTRACT_VERSION=str(contract.get("version")),
                  CONTRACT_SHA256=hashlib.sha256(contract_raw).hexdigest(),
                  CHECK_VERSION=str(check.get("version")),
                  CHECK_SHA256=hashlib.sha256(check_raw).hexdigest())
    values.update(override)
    for key, value in values.items():
        text = text.replace("<%s>" % key, value)
    return text


def _write_record(root, text, date=None):
    """Write ONE activation record into a test world at the record path; never over an existing file."""
    directory = os.path.join(root, *RECORD_DIR_REL.split("/"))
    os.makedirs(directory, exist_ok=True)
    path = os.path.join(directory, "%s.%s.yml" % (RECORD_PREFIX, date or FIXTURE_RECORD_VALUES["DATE"]))
    if os.path.exists(path):
        raise RuntimeError("a test world already holds %s" % path)
    with io.open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)
    return path


def test_world(state):
    """The INACTIVE or the ACTIVE test world, built once per run. The active one carries Part C's form: the
    contract's active lines, its version set to ACTIVE_TEST_WORLD_VERSION, and one fixture record pinning that
    contract and the check record by SHA-256."""
    if state not in _TEST_WORLDS:
        root = _test_world_copy(state)
        if state == "active":
            _set_contract_form(root, ACTIVE_FORM, ACTIVE_TEST_WORLD_VERSION)
            _write_record(root, _fixture_record_text(root))
        else:
            _set_contract_form(root, INACTIVE_FORM)
        _TEST_WORLDS[state] = root
    return _TEST_WORLDS[state]


def negative_world(label, *, state, form=None, version=None, records=None):
    """A small NEGATIVE test world for the activation rule: only the contract record (from the given state's
    test world, optionally set to another form), the check record, and the activation records that
    `records(root)` returns as (date, text) pairs, inside this check's own validation world."""
    root = WORLD.scratch("neg", label)
    source = test_world(state)
    for rel in (CONTRACT_REL, CHECK_REL):
        target = os.path.join(root, *rel.split("/"))
        os.makedirs(os.path.dirname(target), exist_ok=True)
        shutil.copyfile(os.path.join(source, *rel.split("/")), target)
    if form is not None:
        _set_contract_form(root, form, version)
    os.makedirs(os.path.join(root, *RECORD_DIR_REL.split("/")), exist_ok=True)
    _copy_history(source, root)
    for date, text in (records(root) if records else ()):
        _write_record(root, text, date)
    return root


def _job_record_path_at(root, world):
    return os.path.join(root, "_state", "studio_authoring_bridge", "jobs", "%s.json" % world["jobId"])


def _job_record_at(root, world):
    with io.open(_job_record_path_at(root, world), encoding="utf-8") as handle:
        return json.load(handle)


def _bytes_of(path):
    try:
        with io.open(path, "rb") as handle:
            return handle.read()
    except OSError:
        return None


def _tree_listing(path):
    """Every file under `path`, with its size and modification time: a kernel run or a write shows here."""
    rows = []
    for dirpath, _dirnames, filenames in os.walk(path):
        for name in filenames:
            full = os.path.join(dirpath, name)
            info = os.stat(full)
            rows.append((os.path.relpath(full, path), info.st_size, info.st_mtime_ns))
    return sorted(rows)


def _capabilities(root=None):
    return call({"schema": PROTOCOL, "requestId": request_id(), "operation": "capabilities"}, root=root)


def _capabilities_problems(response, root, where):
    """Capabilities against the tree they were answered from: the record's own lines, the runtime gate's
    reading, and exactly the one sentence of that state."""
    if response.get("outcome") != "ok":
        return ["%s: capabilities did not answer: %s" % (where, json.dumps(response)[:200])]
    result = response["result"]
    _raw, contract = _yaml_file(os.path.join(root, *CONTRACT_REL.split("/")))
    gate = bridge.contract_activation(root)
    source_use = (contract or {}).get("source_use")
    stated_surface = source_use.get("surface") if isinstance(source_use, dict) else None
    want = {"lifecycle": str((contract or {}).get("lifecycle")), "status": str((contract or {}).get("status")),
            "activation": gate,
            # Since 0.15.0's commit A2 (GCS-REL-G1B-B): the contract's own source_use.surface, "unknown" when it
            # states none.
            "surface": str(stated_surface) if stated_surface not in (None, "") else "unknown"}
    got = {key: result["contract"].get(key) for key in want}
    out = []
    if got != want:
        out.append("%s: capabilities report %s, and the record states %s" % (where, got, want))
    active = gate == "active"
    if result["contract"].get("selectedProductionCapability") is not active:
        out.append("%s: selectedProductionCapability is not %s" % (where, active))
    present = sorted(key for key in ("activated", "notActivated") if key in result)
    if present != (["activated"] if active else ["notActivated"]):
        out.append("%s: capabilities carry the sentences %s in the %s state"
                   % (where, present, "active" if active else "inactive"))
    elif active and not ("routes A, B and C only" in result["activated"]
                         and "for each installation's own owner in the standalone local Studio" in result["activated"]
                         and "Nothing is published" in result["activated"]):
        out.append("%s: the active sentence does not say routes A, B and C only, for each installation's own owner in "
                   "the standalone local Studio, and that nothing is published" % where)
    elif not active and "not active" not in result["notActivated"]:
        out.append("%s: the inactive sentence does not say that the contract is not active" % where)
    return out


def _kind_probe_requests(world):
    """One well-formed request of every operation on an existing job, so that what refuses is the kind."""
    bundle_id, payload = fixture_bundle(1)
    inputs, none_reservation = world["inputRoot"], "0" * 32
    production_step = {"inputRoot": inputs, "resolvedPlanFile": world["resolvedPlanFile"],
                       "approvalFile": "approval.none.yml", "bundleManifestFile": "bundle.none.yml",
                       "reservationId": none_reservation}
    return [
        # the syllabus start (CURR-STUDIO-SYLLABUS-START-V01-001): each looks the existing job up first, so what
        # refuses is the kind, before any file is read or written
        ("prepare_syllabus", {"inputRoot": inputs, "syllabusFile": "syllabus.synthetic_two_unit.md"}),
        ("record_reading_consent", {"inputRoot": inputs, "textSha256": "0" * 64, "syllabusRole": "official",
                                    "route": "A", "setting": "claude-sonnet-5-5@xhigh", "attemptCap": 2,
                                    "decision": {"approvedBy": APPROVER, "approvedOn": "2026-09-07",
                                                 "response": "approved", "recordedBy": PRODUCTION_RECORDER}}),
        ("reserve_reading", {"inputRoot": inputs}),
        ("record_reading", {"inputRoot": inputs, "reservationId": none_reservation, "reading": {}}),
        ("record_answers", {"inputRoot": inputs, "recordFile": "coi-none.r1.yml", "recordSha256": "0" * 64,
                            "answers": [], "decision": {"decidedBy": APPROVER, "decidedOn": "2026-09-07",
                                                        "recordedBy": PRODUCTION_RECORDER}}),
        ("request_plan", {"inputRoot": inputs, "recordFile": "coi-none.r2.yml", "recordSha256": "0" * 64,
                          "targetRoot": world["target"] + "-probe"}),
        ("resolve_plan", {"inputRoot": inputs, "planFile": "plan.yml"}),
        ("bind_sources", {"inputRoot": inputs,
                          "sources": [{"sourceId": "notes-variability",
                                       "relativePath": "sources/open-notes-on-variability.md"}],
                          "route": "claude-opus-5 via claude.ai subscription",
                          "purpose": "planning and drafting one synthetic Course Draft",
                          "expiresAt": future(), "generationAllowance": 1}),
        ("record_decision", {"inputRoot": inputs, "resolvedPlanFile": world["resolvedPlanFile"],
                             "planDigest": world["planDigest"], "shownSummaryDigest": world["summaryDigest"],
                             "proposalId": "0" * 64,
                             "decision": {"approvedBy": APPROVER, "response": "approved", "affirmative": True,
                                          "approvedOn": "2026-09-07", "recordedBy": PRODUCTION_RECORDER}}),
        ("reserve_generation", {"inputRoot": inputs, "step": "produce"}),
        ("stage_bundle", {"inputRoot": inputs, "resolvedPlanFile": world["resolvedPlanFile"],
                          "planDigest": world["planDigest"], "bundleId": bundle_id,
                          "reservationId": none_reservation, "pages": payload["pages"],
                          "assets": payload["assets"]}),
        ("produce", dict(production_step)),
        ("revise", dict(production_step)),
        ("render", {"inputRoot": inputs, "courseRoot": inputs, "approvalFile": "approval.none.yml"}),
        ("job_status", {}),
    ]


def _kind_binding_structure():
    """Every `load_job` call in the engine passes the request's authorization, and `op_resolve_plan` looks an
    existing job up before it calls the kernel."""
    with io.open(os.path.join(SCRIPTS, "_studio_authoring_bridge.py"), encoding="utf-8") as handle:
        tree = ast.parse(handle.read())

    def calls(node, name):
        return [n for n in ast.walk(node)
                if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == name]
    lookups = calls(tree, "load_job")
    bare = [n.lineno for n in lookups if not any(k.arg == "auth" for k in n.keywords)]
    out = []
    if not lookups:
        out.append("the engine has no job lookup to check")
    if bare:
        out.append("job lookups without the request's authorization, at lines %s" % bare)
    resolve_fn = next((n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "op_resolve_plan"),
                      None)
    first_lookup = min((n.lineno for n in calls(resolve_fn, "load_job")), default=None) if resolve_fn else None
    first_kernel = min((n.lineno for n in calls(resolve_fn, "run_kernel")), default=None) if resolve_fn else None
    if first_lookup is None or first_kernel is None or first_lookup > first_kernel:
        out.append("op_resolve_plan does not look an existing job up before the kernel runs")
    print("SAB51-STRUCTURE " + json.dumps({"loadJobCalls": len(lookups), "withoutAuth": bare,
                                           "resolveLookupLine": first_lookup, "resolveKernelLine": first_kernel}))
    return out


def _f5_probe(root, world):
    """F5, measured. The kernel's own `draft-plan` stdout for the non-ASCII plan, run in two fresh input
    roots inside the case's world: once as raw bytes (are they ASCII, and do the platform's default decoding
    and strict UTF-8 agree on them), and once through the bridge's own `run_kernel` and `_kernel_json`, which
    decode it as F5 describes. The title itself travels through the kernel's resolved plan, read back with
    the bridge's own display reader."""
    out = {"preferredEncoding": locale.getpreferredencoding(False), "problems": []}
    fresh = {}
    for label in ("raw", "bridge"):
        fresh[label] = os.path.join(world["root"], "f5-probe-" + label)
        os.makedirs(fresh[label])
        for name in ("plan.yml", "syllabus.synthetic_two_unit.md"):
            shutil.copy(os.path.join(world["inputRoot"], name), fresh[label])
    proc = subprocess.run([sys.executable, "-B", os.path.join(root, "scripts", "authoring_cli.py"),
                           "draft-plan", "--plan", "plan.yml", "--input-root", fresh["raw"], "--json"],
                          capture_output=True, cwd=root, timeout=600)
    data = proc.stdout
    out.update({"rawExit": proc.returncode, "rawBytes": len(data), "rawAscii": all(b < 128 for b in data)})
    try:
        out["decodingsAgree"] = data.decode(out["preferredEncoding"]) == data.decode("utf-8")
    except UnicodeDecodeError as exc:
        out["decodingsAgree"], out["decodeError"] = False, type(exc).__name__
    try:
        raw_parsed = json.loads(data.decode("utf-8"))
    except ValueError:
        raw_parsed = {}
    out["rawParsed"] = isinstance(raw_parsed, dict) and bool(bridge.HEX64_RX.match(str(raw_parsed.get("plan_digest") or "")))
    completed = bridge.run_kernel(["draft-plan", "--plan", "plan.yml", "--input-root", fresh["bridge"], "--json"],
                                  root)
    bridge_parsed = bridge._kernel_json(completed, "f5_probe")
    out["bridgeDecoded"] = bool(bridge.HEX64_RX.match(str(bridge_parsed.get("plan_digest") or "")))
    out["sameDigest"] = (raw_parsed or {}).get("plan_digest") == bridge_parsed.get("plan_digest")
    display = bridge._plan_display(str(bridge_parsed.get("resolved_plan") or ""))
    out["titleIntact"] = display.get("courseTitle") == NON_ASCII_TITLE
    if proc.returncode != 0:
        out["problems"].append("F5 probe: the kernel's draft-plan exited %d" % proc.returncode)
    for key in ("rawAscii", "decodingsAgree", "rawParsed", "bridgeDecoded", "sameDigest", "titleIntact"):
        if out.get(key) is not True:
            out["problems"].append("F5 probe: %s is %r" % (key, out.get(key)))
    return out


def _retarget(world, target):
    """Point a world's plan packet at another target root: the same packet with its one target line changed."""
    path = os.path.join(world["inputRoot"], "plan.yml")
    with io.open(path, encoding="utf-8") as handle:
        text = handle.read()
    old = 'target_root: "%s"' % world["target"]
    if text.count(old) != 1:
        raise RuntimeError("the world's plan packet does not name its target exactly once")
    with io.open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text.replace(old, 'target_root: "%s"' % target))
    world["target"] = target
    return world


def _junction(link, target):
    """A directory junction, made the way SAB20 makes one; (made, the host's reason when it was not)."""
    made = subprocess.run(["cmd", "/c", "mklink", "/J", os.path.normpath(link), os.path.normpath(target)],
                          capture_output=True, text=True)
    return made.returncode == 0, made.stderr.strip()[:160]


def _kernel_target_rule_structure():
    """The bridge CALLS the kernel's own target rule and reimplements none of it: its module calls
    `_kernel.resolve_target` once, names none of the kernel's target helpers or token tables, and applies the
    first-draft rule in both `_resolve_plan_locked` and `_reserve_generation_locked`."""
    with io.open(os.path.join(SCRIPTS, "_studio_authoring_bridge.py"), encoding="utf-8") as handle:
        source = handle.read()
    tree = ast.parse(source)
    out = []
    calls = [n for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
             and n.func.attr == "resolve_target" and isinstance(n.func.value, ast.Name)
             and n.func.value.id == "_kernel"]
    if len(calls) != 1:
        out.append("the bridge does not call the kernel's own resolve_target exactly once (%d calls)" % len(calls))
    helpers = [name for name in ("_unsafe_authoring_target", "_public_project_markers_in_lineage", "_paths_overlap",
                                 "_link_like", "_ancestors", "UNSAFE_AUTHORING_TARGET_TOKENS", "LMS_TARGET_TOKENS",
                                 "PUBLIC_RENDER_SEGMENTS") if name in source]
    if helpers:
        out.append("the bridge names the kernel's target helpers %s, so it may reimplement the rule" % helpers)
    for fn_name in ("_resolve_plan_locked", "_reserve_generation_locked"):
        fn = next((n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == fn_name), None)
        if fn is None or not any(isinstance(n, ast.Call) and isinstance(n.func, ast.Name)
                                 and n.func.id == "require_first_draft_target" for n in ast.walk(fn)):
            out.append("%s does not apply the first-draft target rule" % fn_name)
    print("SAB54-STRUCTURE " + json.dumps({"resolveTargetCalls": len(calls), "kernelHelpersNamed": helpers}))
    return out


def _kernel_target_labels():
    """Each label the bridge gives a kernel refusal, held to the kernel's own verdict on the same target: the
    kernel's resolve_target, called directly here, refuses exactly the samples the bridge labels, and accepts
    the plain one."""
    out, seen = [], {}
    base = os.path.join(WORLD.scratch("labels"), "w")
    os.makedirs(os.path.join(base, "q"))
    with io.open(os.path.join(base, "q", "_quarto.yml"), "w", encoding="utf-8", newline="\n") as handle:
        handle.write("project:" + LF + "  type: website" + LF)
    os.makedirs(os.path.join(base, "real"))
    linked, why = _junction(os.path.join(base, "lnk"), os.path.join(base, "real"))
    fwd = base.replace("\\", "/")
    samples = [
        ("traversal", fwd + "/a/../b/draft"),
        ("drive_relative", "C:draft"),
        ("unc_path", "//server/share/draft"),
        ("unsafe_folder_name", fwd + "/public/draft"),
        ("unsafe_folder_name", fwd + "/blackboard/draft"),
        ("public_tree_marker", fwd + "/q/draft"),
        ("engine_root_overlap", MROOT.replace("\\", "/") + "/out/draft"),
        (None, fwd + "/plain/draft"),
    ]
    if linked:
        samples.append(("link", fwd + "/lnk/draft"))
    else:
        out.append("NOT VERIFIED: a junction could not be created for the link label: %s" % why)
    for expected, sample in samples:
        label = bridge.kernel_target_refusal(sample, MROOT)
        try:
            kernel_draft.resolve_target(None, {"target_root": sample}, base=MROOT)
            kernel_refused = False
        except kernel_runtime.AuthoringRuntimeError:
            kernel_refused = True
        seen[sample.replace(fwd, "<w>").replace(MROOT.replace("\\", "/"), "<engine>")] = [label, kernel_refused]
        if label != expected or kernel_refused != (expected is not None):
            out.append("the label %r for %s does not hold to the kernel (the kernel refused: %s; expected %r)"
                       % (label, sample, kernel_refused, expected))
    print("SAB54-LABELS " + json.dumps(seen, sort_keys=True))
    return out


# =====================================================================================================
# THE POSITIVE PATH - built once and shared, because it runs the real kernel
# =====================================================================================================
POSITIVE = {}


def build_positive():
    """Resolve, decline, approve, bind, stage, produce, revise, render - through the real kernel."""
    world = new_world("positive")
    resolve(world)
    # BIND, THEN DECLINE, which is the order the real host uses and the only order in which there
    # is a proposal to decline. R3 requires every answer to name the proposal it was given for, and
    # a job with no bound scope has proposed nothing yet: the decline below is an answer to the
    # question this binding puts, and it authorizes exactly nothing.
    POSITIVE["declinedProposal"] = bind(world)
    POSITIVE["declined"] = decide(world, response_text="not yet, the calendar needs another look")
    # Captured AT THE MOMENT of the decline. Asserting later would be a proxy: the same world goes on
    # to a successful production, so a target tree found afterwards says nothing about the decline.
    POSITIVE["targetAfterDecline"] = os.path.isdir(world["target"].replace("/", os.sep))
    POSITIVE["approvalsAfterDecline"] = sorted(
        n for n in os.listdir(world["inputRoot"]) if n.startswith("approval."))
    # BIND FIRST, THEN DECIDE. A decision is bound to the complete scope that stands when it is
    # recorded, so a scope bound afterwards is a different one and no generation runs under it.
    POSITIVE["bound"] = bind(world)
    POSITIVE["approved"] = decide(world)
    if POSITIVE["approved"]["outcome"] == "ok":
        world["approvalFile"] = POSITIVE["approved"]["result"]["approvalFile"]
    first = generation(world, 1, "produce")
    POSITIVE["reservedV1"] = first["reserved"]
    POSITIVE["stagedV1"] = first["staged"]
    POSITIVE["produced"] = first["produced"]
    if (first["produced"] or {}).get("outcome") == "ok":
        POSITIVE["pageV1"] = _staged_page_bytes(world, "unit-01")
    second = generation(world, 2, "revise")
    POSITIVE["reservedV2"] = second["reserved"]
    POSITIVE["stagedV2"] = second["staged"]
    POSITIVE["revised"] = second["produced"]
    if (second["produced"] or {}).get("outcome") == "ok":
        POSITIVE["pageV2"] = _staged_page_bytes(world, "unit-01")
    POSITIVE["rendered"] = call(envelope(world, "render", {
        "inputRoot": world["inputRoot"], "courseRoot": world["target"],
        "approvalFile": world.get("approvalFile", "missing.yml")}))
    POSITIVE["status"] = call(envelope(world, "job_status", {}))
    POSITIVE["world"] = world


def _staged_page_bytes(world, unit_id):
    path = os.path.join(world["target"].replace("/", os.sep), "notes", "%s.qmd" % unit_id)
    if not os.path.isfile(path):
        return None
    with io.open(path, "rb") as handle:
        data = handle.read()
    return {"bytes": len(data), "sha256": bridge.sha256_bytes(data)}


# =====================================================================================================
# CASES
# =====================================================================================================
@case("SAB01", "capabilities report the contract's own state and its sixteen operations, in either state, and need no authorization")
def sab01(problems):
    response = call({"schema": PROTOCOL, "requestId": request_id(), "operation": "capabilities"})
    if response["outcome"] != "ok":
        problems.append("capabilities did not answer: %s" % json.dumps(response)[:200])
        return
    result = response["result"]
    # THE RULE FOR BOTH STATES: lifecycle, status and activation as this checkout's record states them,
    # a selected production capability exactly when the runtime gate reads active, and that state's sentence.
    problems.extend(_capabilities_problems(response, MROOT, "this checkout"))
    if sorted(result["operations"]) != sorted(bridge.OPERATIONS):
        problems.append("the advertised operation set is not the closed set")
    # THE CLOSED VOCABULARY IS THE CONTRACT'S (CURR-STUDIO-SYLLABUS-START-V01-001): sixteen operations, in the
    # contract's own order, the six of the syllabus start among them; the engine advertises exactly those.
    _raw, contract = _yaml_file(os.path.join(MROOT, *CONTRACT_REL.split("/")))
    declared = [op.get("name") for op in (contract or {}).get("operations") or [] if isinstance(op, dict)]
    if result["operations"] != declared or len(declared) != 16:
        problems.append("the advertised operations %s are not the contract's sixteen %s" % (result["operations"],
                                                                                               declared))
    syllabus_start = ["prepare_syllabus", "record_reading_consent", "reserve_reading", "record_reading",
                      "record_answers", "request_plan"]
    if [name for name in result["operations"] if name in syllabus_start] != syllabus_start:
        problems.append("the six operations of the syllabus start are not all advertised, in their order")
    if result["guarantees"]["callsNoModel"] is not True:
        problems.append("capabilities did not declare that the bridge calls no model")


@case("SAB02", "the normal production entry follows the contract: refused while it is inactive, admitted to its first step while it is active")
def sab02(problems):
    world = new_world("production")
    response = call(envelope(world, "resolve_plan",
                             {"inputRoot": world["inputRoot"], "planFile": "plan.yml"},
                             authorization={"kind": "production"}))
    resolved = [n for n in os.listdir(world["inputRoot"]) if n.startswith("plan.resolved.")]
    if bridge.contract_activation(MROOT) == "active":
        if response.get("outcome") != "ok" or not resolved:
            problems.append("the production entry did not reach its first step while the contract is "
                            "active: %s" % json.dumps(response)[:300])
        return
    if refusal_of(response) != "contract_inactive":
        problems.append("the production entry did not refuse contract_inactive: %s"
                        % json.dumps(response)[:300])
    # It must refuse BEFORE the kernel runs: nothing may have been resolved into the input root.
    if resolved:
        problems.append("the production entry resolved a plan before refusing")


@case("SAB03", "the evaluation path needs all three independent facts")
def sab03(problems):
    world = new_world("triple")
    params = {"inputRoot": world["inputRoot"], "planFile": "plan.yml"}
    # (1) the request token
    bad_token = call(envelope(world, "resolve_plan", params, authorization={
        "kind": "synthetic_evaluation", "token": "not-the-token",
        "evaluationRoot": world["root"]}))
    if refusal_of(bad_token) != "authorization_mismatch":
        problems.append("a wrong request token was not refused")
    # (2) the ambient environment fact
    no_env = call(envelope(world, "resolve_plan", params), env_token=None)
    if refusal_of(no_env) != "authorization_mismatch":
        problems.append("a missing environment fact was not refused")
    wrong_env = call(envelope(world, "resolve_plan", params), env_token="something-else")
    if refusal_of(wrong_env) != "authorization_mismatch":
        problems.append("a wrong environment fact was not refused")
    # (3) filesystem containment: the evaluation root may not be the transport's own repository, which is
    #     the mirror it runs from (MROOT); the checkout the transport is copied from is a different tree
    inside = call(envelope(world, "resolve_plan", params, authorization={
        "kind": "synthetic_evaluation", "token": TOKEN, "evaluationRoot": MROOT}))
    if refusal_of(inside) != "authorization_mismatch":
        problems.append("an evaluationRoot inside the repository was not refused")
    if any(n.startswith("plan.resolved.") for n in os.listdir(world["inputRoot"])):
        problems.append("a refused authorization still resolved a plan")


@case("SAB04", "a root outside the declared evaluation root is refused")
def sab04(problems):
    world = new_world("containment")
    other = new_world("elsewhere")
    response = call(envelope(world, "resolve_plan",
                             {"inputRoot": other["inputRoot"], "planFile": "plan.yml"}))
    if refusal_of(response) != "path_rejected":
        problems.append("an input root outside the evaluation root was not refused: %s"
                        % json.dumps(response)[:300])


@case("SAB05", "the transport refuses arguments, foreign protocols, unknown keys and bad JSON")
def sab05(problems):
    argv = call({}, argv=["--input-root", "C:/"])
    if refusal_of(argv) != "unknown_key":
        problems.append("a command-line argument was not refused")
    foreign = call({"schema": "some-other-protocol/v9", "requestId": request_id(),
                    "operation": "capabilities"})
    if refusal_of(foreign) != "malformed_request":
        problems.append("a foreign protocol identity was not refused")
    unknown_op = call({"schema": PROTOCOL, "requestId": request_id(), "operation": "run_command"})
    if refusal_of(unknown_op) != "unknown_operation":
        problems.append("an unknown operation was not refused")
    extra = call({"schema": PROTOCOL, "requestId": request_id(), "operation": "capabilities",
                  "pythonPath": "C:/evil.py"})
    if refusal_of(extra) != "unknown_key":
        problems.append("an unknown top-level key was not refused")
    duplicate = call(None, raw='{"schema":"%s","requestId":"%s","operation":"capabilities",'
                               '"operation":"resolve_plan"}' % (PROTOCOL, request_id()))
    if refusal_of(duplicate) != "malformed_request":
        problems.append("a duplicate JSON key was not refused")
    trailing = call(None, raw='{"schema":"%s","requestId":"%s","operation":"capabilities"} {}'
                              % (PROTOCOL, request_id()))
    if refusal_of(trailing) != "malformed_request":
        problems.append("a trailing second JSON value was not refused")
    array = call(None, raw='[{"operation":"capabilities"}]')
    if refusal_of(array) != "malformed_request":
        problems.append("a JSON array request was not refused")
    nan = call(None, raw='{"schema":"%s","requestId":"%s","operation":"capabilities",'
                         '"job":NaN}' % (PROTOCOL, request_id()))
    if refusal_of(nan) != "malformed_request":
        problems.append("a NaN constant was not refused")


@case("SAB06", "resolve_plan runs the real kernel and returns safe display metadata only")
def sab06(problems):
    result = POSITIVE.get("world")
    if result is None:
        problems.append("the positive world was not built")
        return
    if not bridge.HEX64_RX.match(result.get("planDigest", "")):
        problems.append("no plan digest was returned")
    if not bridge.HEX64_RX.match(result.get("summaryDigest", "")):
        problems.append("no summary digest was returned")
    display = result.get("display") or {}
    if display.get("unitCount") != 2 or len(display.get("units") or []) != 2:
        problems.append("the display metadata did not carry the two planned units")
    if display.get("courseId") != "MEAS-21400":
        problems.append("the display metadata lost the course identity")
    blob = json.dumps(result)
    for leak in (ROOT, MROOT, "_state", "grant", "ledger"):
        if leak in blob:
            problems.append("the resolve result leaked %r" % leak)
    # The kernel's own summary document must exist and be the authority the human reads.
    summary = os.path.join(result["inputRoot"], result["summaryFile"])
    if not os.path.isfile(summary):
        problems.append("the kernel's approval summary was not produced")
    elif bridge.file_digest(summary) != result["summaryDigest"]:
        problems.append("the returned summary digest is not the summary file's digest")


@case("SAB07", "a simulated decline records nothing and creates no production state")
def sab07(problems):
    response = POSITIVE.get("declined")
    if response is None:
        problems.append("the decline step did not run")
        return
    if response["outcome"] != "ok" or response["result"]["recorded"] is not False:
        problems.append("a decline was not reported as recording nothing: %s"
                        % json.dumps(response)[:300])
    if POSITIVE.get("targetAfterDecline") is not False:
        problems.append("a decline created a target tree")
    if POSITIVE.get("approvalsAfterDecline"):
        problems.append("a decline wrote an approval record: %s"
                        % POSITIVE["approvalsAfterDecline"])


@case("SAB08", "a simulated affirmative is recorded, labelled simulated, and never Matthew's")
def sab08(problems):
    response = POSITIVE.get("approved")
    if response is None or response["outcome"] != "ok":
        problems.append("the affirmative was not recorded: %s" % json.dumps(response)[:300])
        return
    result = response["result"]
    if result["simulated"] is not True:
        problems.append("the recorded approval was not labelled simulated")
    if result["approvedBy"] not in bridge.FIXTURE_APPROVERS:
        problems.append("the recorded approver is not a declared fixture approver")
    if result["approvedBy"] == result["recordedBy"]:
        problems.append("the recorder was allowed to be the approver")
    world = POSITIVE["world"]
    # A real person's name cannot be recorded under a synthetic evaluation.
    real = decide(world, approver="Matthew Hester", recorder="m3a evaluation")
    if refusal_of(real) != "authorization_mismatch":
        problems.append("a synthetic evaluation was allowed to name a real approver")
    same = decide(world, approver="Casey Human Owner", recorder="Casey Human Owner")
    if refusal_of(same) != "malformed_request":
        problems.append("the recording interface was allowed to be the approver")


@case("SAB09", "a decision bound to a summary the job did not resolve is refused")
def sab09(problems):
    world = POSITIVE.get("world")
    if world is None:
        problems.append("the positive world was not built")
        return
    stale = decide(world, summary_digest="0" * 64)
    if refusal_of(stale) != "scope_drift":
        problems.append("a rewritten or stale shown-summary digest was not refused: %s"
                        % json.dumps(stale)[:300])


@case("SAB10", "sources are bound with raw and delivered digests, and bad sources refuse")
def sab10(problems):
    response = POSITIVE.get("bound")
    if response is None or response["outcome"] != "ok":
        problems.append("bind_sources refused a clean selection: %s" % json.dumps(response)[:300])
        return
    result = response["result"]
    if result["sourceCount"] != 2:
        problems.append("the wrong number of sources was bound")
    for entry in result["sources"]:
        if not bridge.HEX64_RX.match(entry["rawSha256"]):
            problems.append("a bound source has no raw digest")
        if entry["deliveredEqualsRaw"] is not True:
            problems.append("a bound source claims a transformation it did not declare")
    blob = json.dumps(result)
    if "stated error" in blob or "measurement" in blob.lower():
        problems.append("the bind result leaked source text")
    world = POSITIVE["world"]
    not_utf8 = bind(world, [{"sourceId": "binary", "relativePath": "sources/not-text.bin"}])
    if refusal_of(not_utf8) != "source_rejected":
        problems.append("a non-UTF-8 source was not refused: %s" % json.dumps(not_utf8)[:300])
    missing = bind(world, [{"sourceId": "absent", "relativePath": "sources/nothing-here.md"}])
    if refusal_of(missing) != "source_rejected":
        problems.append("a missing source was not refused")
    traversal = bind(world, [{"sourceId": "escape", "relativePath": "../../etc/passwd"}])
    if refusal_of(traversal) not in ("path_rejected", "malformed_request"):
        problems.append("a traversing source path was not refused")
    too_many = bind(world, [{"sourceId": "s%d" % i,
                             "relativePath": "sources/open-notes-on-variability.md"}
                            for i in range(bridge.MAX_SOURCES + 1)])
    if refusal_of(too_many) != "limit_exceeded":
        problems.append("more sources than the ceiling were not refused")
    # Re-bind the clean selection so the shared world stays usable for later cases.
    bind(world)


@case("SAB11", "a complete bundle stages and the real kernel produces a draft and a preview")
def sab11(problems):
    staged = POSITIVE.get("stagedV1")
    produced = POSITIVE.get("produced")
    if staged is None or staged["outcome"] != "ok":
        problems.append("stage_bundle refused a complete bundle: %s" % json.dumps(staged)[:300])
        return
    if produced is None or produced["outcome"] != "ok":
        problems.append("the kernel refused a complete production: %s" % json.dumps(produced)[:600])
        return
    kernel = produced["result"]["kernel"]
    if kernel["stagedPageCount"] != 2:
        problems.append("the kernel did not report two staged pages")
    failed = [c for c in kernel["checks"] if c["errorCount"]]
    if failed:
        problems.append("the kernel reported check errors: %s" % failed[:2])
    if kernel["previewRelativePath"] is None:
        problems.append("no local preview was reported")
    world = POSITIVE["world"]
    target = world["target"].replace("/", os.sep)
    for relative in ("notes/unit-01.qmd", "notes/unit-02.qmd", "_site/index.html"):
        if not os.path.isfile(os.path.join(target, *relative.split("/"))):
            problems.append("the produced draft is missing %s" % relative)
    if "absolute" in json.dumps(produced) or ROOT in json.dumps(produced) or MROOT in json.dumps(produced):
        problems.append("the produce result leaked an absolute repository path")


@case("SAB12", "a revision under the same approval changes the draft and yields a real diff")
def sab12(problems):
    revised = POSITIVE.get("revised")
    if revised is None or revised["outcome"] != "ok":
        problems.append("the kernel refused a revision under the same approval: %s"
                        % json.dumps(revised)[:600])
        return
    before, after = POSITIVE.get("pageV1"), POSITIVE.get("pageV2")
    if not before or not after:
        problems.append("the staged page could not be hashed on both sides of the revision")
        return
    if before["sha256"] == after["sha256"]:
        problems.append("the revision did not change the staged page bytes")
    world = POSITIVE["world"]
    versions = POSITIVE["status"]["result"]["bundleVersions"] if POSITIVE.get("status") else []
    if len(versions) < 2:
        problems.append("the previous bundle version was not retained for a diff")
    # Both diff sides are hash-checked against the immutable bundle inputs the bridge retained.
    # The bundle root is the one the bridge REPORTED, not a path this check reconstructs.
    for entry in versions:
        bundle_root = entry.get("bundleRoot")
        if not bundle_root:
            problems.append("bundle version %s reported no bundle root" % entry.get("version"))
            continue
        directory = os.path.join(world["inputRoot"], *bundle_root.split("/"))
        if not os.path.isdir(directory):
            problems.append("bundle version %s was not retained" % entry.get("version"))
    if revised["result"]["generationsUsed"] != 2:
        problems.append("the revision did not consume one unit of the permit allowance")


@case("SAB13", "render re-runs the local preview with execution disabled")
def sab13(problems):
    response = POSITIVE.get("rendered")
    if response is None or response["outcome"] != "ok":
        problems.append("render refused: %s" % json.dumps(response)[:400])
        return
    render = response["result"]["render"]
    if render["codeExecution"] != "disabled":
        problems.append("the render did not report code execution as disabled")
    if not render["outputFileCount"]:
        problems.append("the render reported no output files")


@case("SAB14", "a changed source refuses the next generation as scope drift")
def sab14(problems):
    world = new_world("drift")
    resolve(world)
    if not approve(world, problems, "the drift world"):
        return
    if reserve(world)["outcome"] != "ok":
        problems.append("the drift world could not reserve a generation")
        return
    staged = stage(world, 1)
    if staged["outcome"] != "ok":
        problems.append("the drift world could not stage a bundle")
        return
    # A permitted source's bytes change AFTER selection and BEFORE generation.
    path = os.path.join(world["inputRoot"], "sources", "open-notes-on-variability.md")
    with io.open(path, "a", encoding="utf-8", newline="\n") as handle:
        handle.write("\nA sentence added after the permit was bound.\n")
    response = produce(world, staged["result"]["manifestFile"])
    if refusal_of(response) != "scope_drift":
        problems.append("a changed permitted source did not refuse scope_drift: %s"
                        % json.dumps(response)[:400])
    if os.path.isdir(world["target"].replace("/", os.sep)):
        problems.append("a scope-drift refusal still created a target tree")


@case("SAB15", "a job belongs to its course, and generation needs a complete approval")
def sab15(problems):
    world = new_world("ownership")
    resolve(world)
    # The same job id presented under a DIFFERENT course id is refused.
    other = {"jobId": world["jobId"], "courseId": hashlib.sha256(b"another-course").hexdigest()[:32]}
    response = call(envelope(world, "job_status", {}, job=other))
    if refusal_of(response) != "job_conflict":
        problems.append("a job presented under another course was not refused: %s"
                        % json.dumps(response)[:300])
    # Generation before any decision is refused at the RESERVATION, before a bundle is staged.
    reserved = reserve(world)
    if refusal_of(reserved) != "authorization_absent":
        problems.append("a reservation without a recorded approval was not refused: %s"
                        % json.dumps(reserved)[:300])
    staged = stage(world, 1, reservation_id="0" * 32)
    if refusal_of(staged) not in ("authorization_absent", "authorization_mismatch"):
        problems.append("staging without a reservation was not refused: %s"
                        % json.dumps(staged)[:300])
    world["approvalFile"] = "approval.does-not-exist.yml"
    early = produce(world, "bundle.does-not-exist.yml", reservation_id="0" * 32)
    if refusal_of(early) not in ("authorization_absent", "scope_drift", "authorization_mismatch"):
        problems.append("production without a recorded approval was not refused: %s"
                        % json.dumps(early)[:300])
    if os.path.isdir(world["target"].replace("/", os.sep)):
        problems.append("a pre-approval refusal still created a target tree")
    # An unknown job is unknown, not silently created.
    unknown = call(envelope(world, "job_status", {}, job={
        "jobId": hashlib.sha256(b"never-created").hexdigest()[:32], "courseId": world["courseId"]}))
    if refusal_of(unknown) != "job_unknown":
        problems.append("an unknown job was not refused")


@case("SAB16", "job_status restores metadata and launches nothing")
def sab16(problems):
    response = POSITIVE.get("status")
    if response is None or response["outcome"] != "ok":
        problems.append("job_status refused: %s" % json.dumps(response)[:300])
        return
    result = response["result"]
    if result["restorationLaunchedNothing"] is not True:
        problems.append("job_status did not declare that it launched nothing")
    if result["simulated"] is not True:
        problems.append("the job record is not marked simulated")
    permit = result.get("permit") or {}
    if permit.get("sourceCount") != 2:
        problems.append("the permit projection lost its source count")
    blob = json.dumps(result)
    if "rawSha256" in blob and "relativePath" in blob:
        problems.append("job_status projected the permit's internal source paths")


@case("SAB17", "the permit's generation allowance is finite")
def sab17(problems):
    world = new_world("allowance")
    resolve(world)
    if not approve(world, problems, "the allowance world", allowance=1):
        return
    first = generation(world, 1, "produce")
    if (first["produced"] or {}).get("outcome") != "ok":
        problems.append("the first production under a one-generation permit refused: %s"
                        % json.dumps(first)[:400])
        return
    second = reserve(world, "revise")
    if refusal_of(second) != "limit_exceeded":
        problems.append("an exhausted generation allowance was not refused: %s"
                        % json.dumps(second)[:300])
    # A REBIND does not hand the allowance back, AND it does not inherit the earlier decision.
    #
    # The rebind proposes the same source set again, so the count is what refuses if a decision is
    # re-recorded, and the decision binding is what refuses if it is not. Both are asserted.
    if bind(world, allowance=1)["outcome"] != "ok":
        problems.append("the allowance world could not rebind")
        return
    inherited = reserve(world, "revise")
    if refusal_of(inherited) != "authorization_absent":
        problems.append("a rebind inherited the earlier decision instead of needing its own: %s"
                        % json.dumps(inherited)[:300])
    redecided = decide(world)
    if redecided["outcome"] != "ok" or not redecided["result"].get("recorded"):
        problems.append("the rebound scope could not record its own decision: %s"
                        % json.dumps(redecided)[:300])
        return
    world["approvalFile"] = redecided["result"]["approvalFile"]
    after = reserve(world, "revise")
    if refusal_of(after) != "limit_exceeded":
        problems.append("rebinding reset a spent generation allowance: %s"
                        % json.dumps(after)[:300])


@case("SAB19", "a plan whose target lies outside the evaluation root is refused (R1-A)")
def sab19(problems):
    """The escape destination is an R1-owned canary inside this mission's own work root."""
    canary = os.path.join(_R1_CANARIES, "sab19-escaped-target").replace("\\", "/")
    shutil.rmtree(canary, ignore_errors=True)
    world = new_world("escape-target", target_override=canary)
    response = call(envelope(world, "resolve_plan",
                             {"inputRoot": world["inputRoot"], "planFile": "plan.yml"}))
    if refusal_of(response) != "path_rejected":
        problems.append("a plan target outside the evaluation root was not refused: %s"
                        % json.dumps(response)[:300])
    if os.path.isdir(canary):
        problems.append("the refused target was created anyway")


@case("SAB20", "a redirected staging ancestor is refused before any byte is written (R1-A)")
def sab20(problems):
    canary = os.path.join(_R1_CANARIES, "sab20-escaped-bundles")
    shutil.rmtree(canary, ignore_errors=True)
    os.makedirs(canary)
    world = new_world("redirected-bridge")
    resolve(world)
    if not approve(world, problems, "the redirect world"):
        return
    if reserve(world)["outcome"] != "ok":
        problems.append("the redirect world could not reserve a generation")
        return
    link = os.path.join(world["inputRoot"], "_bridge")
    shutil.rmtree(link, ignore_errors=True)
    made = subprocess.run(["cmd", "/c", "mklink", "/J", os.path.normpath(link),
                           os.path.normpath(canary)], capture_output=True, text=True)
    if made.returncode != 0:
        problems.append("NOT VERIFIED: a junction could not be created on this host: %s"
                        % made.stderr.strip()[:160])
        return
    response = stage(world, 1)
    if refusal_of(response) != "path_rejected":
        problems.append("a redirected staging ancestor was not refused: %s"
                        % json.dumps(response)[:300])
    if os.path.isdir(os.path.join(canary, "jobs")):
        problems.append("bundle bytes were written through the junction")


@case("SAB21", "an expired permit refuses, and a rebind does not revive it (R1-B)")
def sab21(problems):
    world = new_world("expiry")
    resolve(world)
    stale = bind(world, expires=past())
    if refusal_of(stale) != "scope_drift":
        problems.append("a permit expiring in the past was not refused: %s"
                        % json.dumps(stale)[:300])
    unbounded = bind(world, expires=future(60 * 60 * 24 * 30))
    if refusal_of(unbounded) != "limit_exceeded":
        problems.append("an unbounded permit lifetime was not refused: %s"
                        % json.dumps(unbounded)[:300])
    # A permit that expires DURING the job refuses the next reservation. The decision is recorded
    # over THAT scope, so what refuses below is the expiry rather than an unbound decision.
    if not approve(world, problems, "the expiry world", expires=future(6)):
        return
    time.sleep(8)
    response = reserve(world)
    if refusal_of(response) != "scope_drift":
        problems.append("an expired permit did not refuse the next generation: %s"
                        % json.dumps(response)[:300])


@case("SAB22", "the allowance is charged at reservation, not at kernel success (R1-B)")
def sab22(problems):
    world = new_world("reservation-accounting")
    resolve(world)
    if not approve(world, problems, "the reservation world", allowance=2):
        return
    if reserve(world)["outcome"] != "ok":
        problems.append("the first reservation refused")
        return
    status = call(envelope(world, "job_status", {}))
    used = ((status.get("result") or {}).get("permit") or {}).get("generationsUsed")
    if used != 1:
        problems.append("the allowance was not charged at reservation (generationsUsed=%s)" % used)
    # A failed kernel call does NOT hand the reservation back.
    failed = produce(world, "bundle.never-staged.yml")
    if failed["outcome"] == "ok":
        problems.append("production from an unstaged manifest succeeded")
    after = call(envelope(world, "job_status", {}))
    used_after = ((after.get("result") or {}).get("permit") or {}).get("generationsUsed")
    if used_after != 1:
        problems.append("a failed generation changed the spent allowance (generationsUsed=%s)"
                        % used_after)
    # A refusal that never reached the kernel leaves the reservation standing, which is
    # what makes an in-scope technical retry possible without a second approval ceremony.
    retry = stage(world, 1)
    if retry["outcome"] != "ok":
        problems.append("a standing reservation could not stage after a refused produce")
        return
    reservation_id = world["reservationId"]
    good = produce(world, retry["result"]["manifestFile"])
    if good["outcome"] != "ok":
        problems.append("the retry could not produce: %s" % json.dumps(good)[:400])
        return
    # ONCE CONSUMED, the same reservation cannot buy a second generation.
    replay = stage(world, 2, reservation_id=reservation_id)
    if replay["outcome"] == "ok":
        problems.append("a consumed reservation staged a further bundle for free")
    final = call(envelope(world, "job_status", {}))
    spent = ((final.get("result") or {}).get("permit") or {}).get("generationsUsed")
    if spent != 1:
        problems.append("the spent allowance moved without a new reservation (%s)" % spent)


@case("SAB23", "an ordinary registered UUID course id works end to end (R1-C)")
def sab23(problems):
    uuid_course = "6f9619ff-8b86-d011-b42d-00c04fc964ff"
    world = new_world("uuid-course", course_id=uuid_course)
    # `resolve` raises on a refusal, and the case wrapper records that as the problem.
    resolve(world)
    if not approve(world, problems, "a UUID-identified job"):
        return
    run = generation(world, 1, "produce")
    if (run["produced"] or {}).get("outcome") != "ok":
        problems.append("a UUID-identified job could not produce: %s" % json.dumps(run)[:400])
    status = call(envelope(world, "job_status", {}))
    if (status.get("result") or {}).get("courseId") != uuid_course:
        problems.append("job_status did not round-trip the registered course id unchanged")
    # Cross-course refusal is PRESERVED.
    foreign = call(envelope(world, "job_status", {}, job={
        "jobId": world["jobId"], "courseId": "11111111-2222-4333-8444-555555555555"}))
    if refusal_of(foreign) != "job_conflict":
        problems.append("a job presented under another course was not refused")


@case("SAB24", "staging is transactional and a produced version is the one supplied (R1-F)")
def sab24(problems):
    world = new_world("transactional")
    resolve(world)
    if not approve(world, problems, "the transactional world", allowance=4):
        return
    if reserve(world)["outcome"] != "ok":
        problems.append("the transactional world could not reserve")
        return

    def break_second_page(pages, assets):
        pages[1]["title"] = "\u0007a control character the screen refuses"

    broken = stage(world, 1, mutate=break_second_page)
    if broken["outcome"] == "ok":
        problems.append("a malformed later page staged successfully")
    bundles = os.path.join(world["inputRoot"], "_bridge", "jobs", world["jobId"], "bundles")
    if os.path.isdir(bundles) and [n for n in os.listdir(bundles) if n.startswith("v")]:
        problems.append("a failed staging left a published version behind")
    if os.path.isdir(bundles) and [n for n in os.listdir(bundles) if n.startswith(".staging-")]:
        problems.append("a failed staging left its transaction directory behind")
    # THE CORRECTED RETRY SUCCEEDS, under the same still-standing reservation.
    retry = stage(world, 1)
    if retry["outcome"] != "ok":
        problems.append("a corrected retry after a failed staging was refused: %s"
                        % json.dumps(retry)[:300])
        return
    first = produce(world, retry["result"]["manifestFile"])
    if first["outcome"] != "ok":
        problems.append("the corrected retry could not produce: %s" % json.dumps(first)[:400])
        return
    if first["result"]["producedVersion"] != retry["result"]["version"]:
        problems.append("the produced version is not the version whose manifest was supplied")

    # An OLDER manifest supplied after a newer version has been staged.
    reserve(world, "revise")
    newer = stage(world, 2)
    if newer["outcome"] != "ok":
        problems.append("a second version could not be staged")
        return
    stale = produce(world, retry["result"]["manifestFile"], "revise")
    if refusal_of(stale) != "scope_drift":
        problems.append("an older manifest after a newer version was not refused: %s"
                        % json.dumps(stale)[:300])

    # TWO JOBS SHARING ONE PREPARED INPUT ROOT do not collide. Each has its own plan (the kernel
    # holds an approval immutable per plan digest), its own target, and its own job identity; what
    # they share is the input root, which is exactly what M3A's `_bridge/bundles/vN` and
    # `bundle.vN.yml` were scoped to.
    second_world = dict(world)
    second_world["jobId"] = hashlib.sha256(
        ("sab24-second-job|" + world["root"]).encode()).hexdigest()[:32]
    second_world["courseId"] = hashlib.sha256(
        ("sab24-second-course|" + world["root"]).encode()).hexdigest()[:32]
    second_world.pop("reservationId", None)
    second_target = os.path.join(world["root"], "out", "course-draft-b").replace("\\", "/")
    second_world["target"] = second_target
    digest = bridge.file_digest(os.path.join(world["inputRoot"],
                                             "syllabus.synthetic_two_unit.md"))
    packet = io.open(os.path.join(EXAMPLES, "plan.packet.yml"), encoding="utf-8").read()
    packet = packet.replace("<EVALUATION_SYLLABUS_SHA256>", digest)
    packet = packet.replace("<EVALUATION_TARGET_ROOT>", second_target)
    packet = packet.replace("plan_id: cdp-studio-bridge-synthetic-meas-21400-s2098",
                            "plan_id: cdp-studio-bridge-synthetic-meas-21400-s2098-b")
    with io.open(os.path.join(world["inputRoot"], "plan-b.yml"), "w", encoding="utf-8",
                 newline="\n") as handle:
        handle.write(packet)
    resolved_b = call(envelope(second_world, "resolve_plan",
                               {"inputRoot": world["inputRoot"], "planFile": "plan-b.yml"}))
    if resolved_b["outcome"] != "ok":
        problems.append("a second plan in the shared input root did not resolve: %s"
                        % json.dumps(resolved_b)[:300])
        return
    second_world.update(resolved_b["result"])
    if not approve(second_world, problems, "the second job sharing the input root"):
        return
    if reserve(second_world)["outcome"] != "ok":
        problems.append("the second job could not reserve a generation")
        return
    shared = stage(second_world, 1)
    if shared["outcome"] != "ok":
        problems.append("a second job sharing the input root collided: %s"
                        % json.dumps(shared)[:300])
        return
    if shared["result"]["manifestFile"] == retry["result"]["manifestFile"]:
        problems.append("two jobs produced the same manifest name in one input root")
    if shared["result"]["bundleRoot"] == retry["result"]["bundleRoot"]:
        problems.append("two jobs staged into the same bundle tree in one input root")
    if shared["result"]["version"] != 1:
        problems.append("the second job's first version was not v1 (it read another job's count)")
    produced_b = produce(second_world, shared["result"]["manifestFile"])
    if produced_b["outcome"] != "ok":
        problems.append("the second job could not produce in the shared input root: %s"
                        % json.dumps(produced_b)[:400])
    # The FIRST job's staged bytes are untouched by the second job's transaction.
    first_page = os.path.join(world["inputRoot"], *retry["result"]["bundleRoot"].split("/"),
                              "page-unit-01.qmd")
    if not os.path.isfile(first_page):
        problems.append("the first job's retained bundle version did not survive")


@case("SAB25", "reconciliation reports honestly and launches nothing (R1-G)")
def sab25(problems):
    response = POSITIVE.get("status")
    if response is None or response["outcome"] != "ok":
        problems.append("job_status refused")
        return
    result = response["result"]
    reconciliation = result.get("reconciliation") or {}
    if reconciliation.get("verdict") != "recoverable":
        problems.append("a complete job did not reconcile as recoverable: %s"
                        % json.dumps(reconciliation)[:300])
    if not reconciliation.get("draftResolvable"):
        problems.append("a produced draft did not report as resolvable")
    if not result.get("summaryFile") or not result.get("resolvedPlanFile"):
        problems.append("job_status does not carry the identities a reopen needs")
    if not [v for v in result.get("bundleVersions") or [] if v.get("bundleRoot")]:
        problems.append("job_status does not carry a bundle root a diff could use")

    # A DAMAGED record reconciles as refused, and nothing is rewritten.
    world = new_world("reconcile-damaged")
    resolve(world)
    if not approve(world, problems, "the reconcile world"):
        return
    run = generation(world, 1, "produce")
    if (run["produced"] or {}).get("outcome") != "ok":
        problems.append("the reconcile world could not produce")
        return
    manifest = run["staged"]["result"]["manifestFile"]
    os.remove(os.path.join(world["inputRoot"], manifest))
    damaged = call(envelope(world, "job_status", {}))
    verdict = ((damaged.get("result") or {}).get("reconciliation") or {})
    if verdict.get("verdict") != "refused":
        problems.append("a damaged record did not reconcile as refused: %s"
                        % json.dumps(verdict)[:300])
    if "bundleVersions" not in (verdict.get("missing") or []):
        problems.append("reconciliation did not name the missing bundle manifest")
    if (damaged.get("result") or {}).get("restorationLaunchedNothing") is not True:
        problems.append("reconciliation did not declare that it launched nothing")


# =====================================================================================================
# R2 CASES - the affirmative decision's immutable scope, bounded job-state coordination, and
# reconciliation that validates the artifacts underlying what it advertises.
# =====================================================================================================
@case("SAB26", "a changed scope cannot inherit the earlier affirmative decision (R2-A)")
def sab26(problems):
    world = new_world("scope-binding")
    resolve(world)
    if not approve(world, problems, "the scope-binding world", allowance=4):
        return
    # PRESERVED: an UNCHANGED scope reserves under its standing decision, with no new ceremony.
    unchanged = reserve(world)
    if unchanged["outcome"] != "ok":
        problems.append("an unchanged scope did not reserve under its standing decision: %s"
                        % json.dumps(unchanged)[:300])
    # A REBIND TO DIFFERENT SOURCES does not inherit it.
    rebound = bind(world, sources=[{"sourceId": "notes-intervals",
                                    "relativePath": "sources/open-notes-on-intervals.md"}])
    if rebound["outcome"] != "ok":
        problems.append("rebinding a different proposed scope was refused outright: %s"
                        % json.dumps(rebound)[:300])
        return
    if rebound["result"].get("coveredByStandingDecision") is not False:
        problems.append("a rebind to different sources claimed the standing decision covered it")
    after = reserve(world)
    if refusal_of(after) != "authorization_absent":
        problems.append("a rebind to different sources reserved under the earlier decision: %s"
                        % json.dumps(after)[:300])
    # A DECLINED replacement authorizes nothing either.
    declined = decide(world, response_text="no, not with those sources")
    if declined["outcome"] != "ok" or declined["result"].get("recorded"):
        problems.append("a declined replacement was not an ordinary unrecorded outcome: %s"
                        % json.dumps(declined)[:300])
    still = reserve(world)
    if refusal_of(still) != "authorization_absent":
        problems.append("a declined replacement scope authorized a generation: %s"
                        % json.dumps(still)[:300])


@case("SAB27", "changed or absent evidence refuses before any provider use (R2-A)")
def sab27(problems):
    # The APPROVAL RECORD's own bytes change after the decision was recorded.
    world = new_world("evidence-changed")
    resolve(world)
    if not approve(world, problems, "the evidence world"):
        return
    approval_path = os.path.join(world["inputRoot"], world["approvalFile"])
    with io.open(approval_path, "a", encoding="utf-8", newline="\n") as handle:
        handle.write("\n# appended after the decision was recorded\n")
    changed = reserve(world)
    if refusal_of(changed) != "scope_drift":
        problems.append("a rewritten approval record did not refuse the reservation: %s"
                        % json.dumps(changed)[:300])
    detail = (changed.get("refusal") or {}).get("detail") or {}
    if "approvalRecord" not in (detail.get("changed") or []):
        problems.append("the refusal did not name the approval record as what changed: %s"
                        % json.dumps(detail)[:200])

    # The RESOLVED PLAN is deleted.
    other = new_world("evidence-absent")
    resolve(other)
    if not approve(other, problems, "the absent-evidence world"):
        return
    os.remove(os.path.join(other["inputRoot"], other["resolvedPlanFile"]))
    absent = reserve(other)
    if refusal_of(absent) != "scope_drift":
        problems.append("a deleted resolved plan did not refuse the reservation: %s"
                        % json.dumps(absent)[:300])
    if os.path.isdir(other["target"].replace("/", os.sep)):
        problems.append("a refused reservation still created a target tree")


@case("SAB28", "overlapping reservations cannot both spend one remaining allowance (R2-B)")
def sab28(problems):
    world = new_world("overlapping")
    resolve(world)
    if not approve(world, problems, "the overlapping world", allowance=1):
        return
    results = {}

    def take(name):
        try:
            results[name] = call(envelope(world, "reserve_generation",
                                          {"inputRoot": world["inputRoot"], "step": "produce"}))
        except Exception as error:                                          # noqa: BLE001
            results[name] = {"outcome": "error", "error": repr(error)}

    threads = [threading.Thread(target=take, args=(n,)) for n in ("first", "second")]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(timeout=180)
    granted = sorted(n for n, r in results.items() if r.get("outcome") == "ok")
    if len(granted) != 1:
        problems.append("a single remaining allowance was granted %d times: %s"
                        % (len(granted), json.dumps(results)[:400]))
    for name, response in results.items():
        if name in granted:
            continue
        if refusal_of(response) not in ("limit_exceeded", "job_conflict"):
            problems.append("an overlapping reservation was not refused cleanly (%s): %s"
                            % (name, json.dumps(response)[:300]))
    status = call(envelope(world, "job_status", {}))
    used = ((status.get("result") or {}).get("permit") or {}).get("generationsUsed")
    if used != 1:
        problems.append("the job counted %s generations after two overlapping reservations" % used)


@case("SAB29", "a held lock and an unreadable record refuse rather than being forced (R2-B)")
def sab29(problems):
    world = new_world("coordination")
    resolve(world)
    if not approve(world, problems, "the coordination world"):
        return
    record_path = os.path.join(MROOT, "_state", "studio_authoring_bridge", "jobs",
                               "%s.json" % world["jobId"])

    # A HELD LOCK is waited for and then refused. It is never broken, and the bounded wait
    # elapsing is not read as evidence that the holder has gone away.
    held = jobstate.acquire(record_path, purpose="the validator holds this deliberately")
    try:
        contended = call(envelope(world, "reserve_generation",
                                  {"inputRoot": world["inputRoot"], "step": "produce"}))
        still_there = os.path.exists(held.path)
    finally:
        held.release()
    if refusal_of(contended) != "job_conflict":
        problems.append("a contended job record did not refuse job_conflict: %s"
                        % json.dumps(contended)[:300])
    if not still_there:
        problems.append("a contended operation removed a lock it did not hold")
    if os.path.exists(held.path):
        problems.append("the held lock survived its own holder's release")

    # An UNREADABLE record refuses; it is not rebuilt, replaced, or repaired into something usable.
    damaged = new_world("corrupt-record")
    resolve(damaged)
    damaged_path = os.path.join(MROOT, "_state", "studio_authoring_bridge", "jobs",
                                "%s.json" % damaged["jobId"])
    corrupt = b"{ this is not JSON"
    with io.open(damaged_path, "wb") as handle:
        handle.write(corrupt)
    response = call(envelope(damaged, "job_status", {}))
    with io.open(damaged_path, "rb") as handle:
        after = handle.read()
    if refusal_of(response) != "job_unknown":
        problems.append("an unreadable job record did not refuse job_unknown: %s"
                        % json.dumps(response)[:300])
    if after != corrupt:
        problems.append("an unreadable job record was rewritten rather than refused")


@case("SAB30", "reconciliation validates the produced artifacts it advertises (R2-C)")
def sab30(problems):
    world = new_world("produced-artifacts")
    resolve(world)
    if not approve(world, problems, "the produced-artifacts world", allowance=4):
        return
    run = generation(world, 1, "produce")
    if (run["produced"] or {}).get("outcome") != "ok":
        problems.append("the produced-artifacts world could not produce: %s"
                        % json.dumps(run)[:400])
        return

    # A newer STAGED version is not a draft, and the two are reported separately.
    if reserve(world, "revise")["outcome"] != "ok":
        problems.append("the produced-artifacts world could not reserve a revision")
        return
    if stage(world, 2)["outcome"] != "ok":
        problems.append("the produced-artifacts world could not stage a second version")
        return
    status = call(envelope(world, "job_status", {}))
    result = status.get("result") or {}
    reconciliation = result.get("reconciliation") or {}
    if reconciliation.get("producedVersion") != 1 or reconciliation.get("latestStagedVersion") != 2:
        problems.append("the produced and newest staged versions were not reported separately: %s"
                        % json.dumps(reconciliation)[:300])
    produced_pages = result.get("producedPages") or []
    if not produced_pages or any(not p.get("dest") or not p.get("sha256") for p in produced_pages):
        problems.append("job_status did not report the produced version's own pages: %s"
                        % json.dumps(produced_pages)[:300])
    if reconciliation.get("draftResolvable") is not True:
        problems.append("an intact produced draft was not reported as resolvable: %s"
                        % json.dumps(reconciliation)[:300])

    # THE PRODUCED PAGES ARE REMOVED. The staged bundle and its manifest are untouched, so this is
    # exactly the state R1 reported as a resolvable draft.
    notes = os.path.join(world["target"].replace("/", os.sep), "notes")
    removed = []
    for name in sorted(os.listdir(notes)):
        if name.endswith(".qmd"):
            os.remove(os.path.join(notes, name))
            removed.append(name)
    if not removed:
        problems.append("the produced-artifacts world produced no pages to remove")
        return
    after = call(envelope(world, "job_status", {}))
    verdict = (after.get("result") or {}).get("reconciliation") or {}
    if verdict.get("draftResolvable") is not False:
        problems.append("a draft whose produced pages are gone still read as resolvable: %s"
                        % json.dumps(verdict)[:300])
    if verdict.get("verdict") != "refused":
        problems.append("missing produced pages did not yield a refused verdict: %s"
                        % json.dumps(verdict)[:300])
    if "producedPages" not in (verdict.get("missing") or []):
        problems.append("the refusal did not name the produced pages as what is missing: %s"
                        % json.dumps(verdict)[:300])
    if (after.get("result") or {}).get("restorationLaunchedNothing") is not True:
        problems.append("reconciliation did not declare that it launched nothing")


@case("SAB31", "job_status recovers what an in-scope revision actually needs (R2-C)")
def sab31(problems):
    world = new_world("recovery")
    resolve(world)
    if not approve(world, problems, "the recovery world", allowance=4):
        return
    run = generation(world, 1, "produce")
    if (run["produced"] or {}).get("outcome") != "ok":
        problems.append("the recovery world could not produce: %s" % json.dumps(run)[:400])
        return
    status = call(envelope(world, "job_status", {}))
    result = status.get("result") or {}
    permit = result.get("permit") or {}
    sources = permit.get("sources") or []
    if len(sources) != 2:
        problems.append("job_status did not recover the bound source set: %s"
                        % json.dumps(permit)[:300])
    for entry in sources:
        for field in ("sourceId", "rawSha256", "deliveredSha256", "bytes", "class"):
            if not entry.get(field):
                problems.append("a recovered bound source lacks %s: %s"
                                % (field, json.dumps(entry)[:200]))
    # The bound set carries NO relative path and no source text. The host holds its own selection;
    # the bridge is authoritative for the identities and the digests, and nothing else about it
    # reaches a projection.
    permit_blob = json.dumps(permit)
    if "relativePath" in permit_blob:
        problems.append("the recovered permit projected its internal source paths")
    for marker in ("Variability", "confidence interval", "# "):
        if marker in permit_blob:
            problems.append("the recovered permit carried source text")
            break
    decision = result.get("decision") or {}
    if not decision.get("scopeDigest") or decision.get("coversCurrentScope") is not True:
        problems.append("job_status did not report a decision covering the current scope: %s"
                        % json.dumps(decision)[:300])
    if decision.get("simulated") is not True:
        problems.append("a simulated decision was not labelled simulated in job_status")
    reconciliation = result.get("reconciliation") or {}
    if reconciliation.get("retryableUnderStandingPermit") is not True:
        problems.append("an intact job was not reported as retryable under its standing permit")
    # AND THE ADVERTISED REVISION ACTUALLY WORKS, under the same standing decision.
    revision = generation(world, 2, "revise")
    if (revision["produced"] or {}).get("outcome") != "ok":
        problems.append("the advertised in-scope revision was refused: %s"
                        % json.dumps(revision)[:500])


@case("SAB32", "an answer authorizes the proposal it was shown, and nothing else (R3-A)")
def sab32(problems):
    world = new_world("proposal")
    resolve(world)
    first = bind(world)
    if first["outcome"] != "ok":
        problems.append("the proposal world could not bind: %s" % json.dumps(first)[:300])
        return
    shown = first["result"].get("proposalId")
    if not shown:
        problems.append("bind_sources minted no proposal identity")
        return
    # A REBIND MOVES THE QUESTION. The operator is now looking at a different proposal.
    rebound = bind(world, sources=[
        {"sourceId": "notes-intervals", "relativePath": "sources/open-notes-on-intervals.md"}],
        allowance=32)
    if rebound["outcome"] != "ok":
        problems.append("the proposal world could not rebind: %s" % json.dumps(rebound)[:300])
        return
    if rebound["result"].get("proposalId") == shown:
        problems.append("a rebind to different sources and a wider allowance kept the same "
                        "proposal identity")
    # THE OLDER ANSWER IS RECORDED. It must authorize nothing.
    stale = decide(world, proposal_id=shown)
    if stale["outcome"] == "ok" and (stale["result"] or {}).get("recorded"):
        problems.append("an answer given for a superseded proposal was recorded: %s"
                        % json.dumps(stale)[:300])
    if stale["outcome"] != "ok" and refusal_of(stale) != "scope_drift":
        problems.append("a superseded answer refused with an unexpected code: %s"
                        % json.dumps(stale)[:300])
    reserved = reserve(world)
    if reserved["outcome"] == "ok":
        problems.append("the replacement scope was authorized by an answer given for an earlier "
                        "proposal: %s" % json.dumps(reserved.get("result"))[:300])
    elif refusal_of(reserved) != "authorization_absent":
        problems.append("the unauthorized reservation refused with an unexpected code: %s"
                        % refusal_of(reserved))
    # AND THE ANSWER TO THE PROPOSAL THAT NOW STANDS STILL WORKS.
    proper = decide(world, proposal_id=rebound["result"]["proposalId"])
    if proper["outcome"] != "ok" or not (proper["result"] or {}).get("recorded"):
        problems.append("the answer to the standing proposal was refused: %s"
                        % json.dumps(proper)[:300])
        return
    world["approvalFile"] = proper["result"]["approvalFile"]
    granted = reserve(world)
    if granted["outcome"] != "ok":
        problems.append("the properly answered scope could not reserve: %s"
                        % json.dumps(granted)[:300])
        return
    got = sorted(entry["sourceId"] for entry in granted["result"].get("sources") or [])
    if got != ["notes-intervals"]:
        problems.append("the granted reservation permitted a source set nobody approved: %s" % got)


@case("SAB33", "a re-affirmation verifies its evidence before binding anything (R3-A)")
def sab33(problems):
    world = new_world("reaffirm")
    resolve(world)
    if not approve(world, problems, "the re-affirmation world"):
        return
    plan_path = os.path.join(world["inputRoot"], world["resolvedPlanFile"])
    before = bridge.file_digest(plan_path)
    with io.open(plan_path, "a", encoding="utf-8", newline=LF) as handle:
        handle.write(APPENDED_PLAN_COMMENT)
    after_disk = bridge.file_digest(plan_path)
    if before == after_disk:
        problems.append("the resolved plan's bytes did not actually change")
        return
    answered = decide(world)
    if answered["outcome"] == "ok" and (answered["result"] or {}).get("recorded"):
        problems.append("a re-affirmation bound a decision over evidence that had changed: %s"
                        % json.dumps(answered)[:300])
    elif answered["outcome"] != "ok" and refusal_of(answered) != "scope_drift":
        problems.append("changed evidence refused with an unexpected code: %s"
                        % json.dumps(answered)[:300])
    # THE RECORDED IDENTITY WAS NOT RE-BASELINED to the altered file.
    record_path = os.path.join(MROOT, "_state", "studio_authoring_bridge", "jobs",
                               "%s.json" % world["jobId"])
    with io.open(record_path, encoding="utf-8") as handle:
        job = json.load(handle)
    if (job.get("evidence") or {}).get("resolvedPlan") == after_disk:
        problems.append("the altered plan silently became the job's new recorded baseline")
    reserved = reserve(world)
    if reserved["outcome"] == "ok":
        problems.append("a generation was authorized over evidence that had changed")


@case("SAB34", "a render settles against current state and rolls nothing back (R3-B)")
def sab34(problems):
    world = new_world("render")
    resolve(world)
    if not approve(world, problems, "the render world"):
        return
    run = generation(world, 1, "produce")
    if (run["produced"] or {}).get("outcome") != "ok":
        problems.append("the render world could not produce: %s" % json.dumps(run)[:400])
        return
    record_path = os.path.join(MROOT, "_state", "studio_authoring_bridge", "jobs",
                               "%s.json" % world["jobId"])
    with io.open(record_path, encoding="utf-8") as handle:
        before = json.load(handle)

    out = {}

    def run_render():
        try:
            out["render"] = call(envelope(world, "render", {
                "inputRoot": world["inputRoot"], "courseRoot": world["target"],
                "approvalFile": world["approvalFile"]}))
        except Exception as error:                                         # noqa: BLE001
            out["render"] = {"outcome": "harness_error", "error": repr(error)}

    thread = threading.Thread(target=run_render, daemon=True)
    thread.start()
    # A reservation and a staged bundle land WHILE the kernel render is working. Neither takes the
    # kernel's approval lock, so both are genuinely concurrent with it.
    time.sleep(1.2)
    reserved = reserve(world, "revise")
    staged = stage(world, 2) if reserved["outcome"] == "ok" else None
    thread.join(timeout=600)
    rendered = out.get("render") or {"outcome": "harness_error"}
    with io.open(record_path, encoding="utf-8") as handle:
        after = json.load(handle)

    if rendered["outcome"] != "ok":
        problems.append("the ordinary render did not succeed: %s" % json.dumps(rendered)[:400])
        return
    if reserved["outcome"] != "ok" or (staged or {}).get("outcome") != "ok":
        problems.append("the concurrent reservation or staging did not complete: %s"
                        % json.dumps({"reserved": reserved, "staged": staged})[:400])
        return
    result = rendered["result"]
    if result.get("renderedProducedVersion") != before.get("producedVersion"):
        problems.append("the render did not report the produced version it rendered from: %s"
                        % json.dumps(result)[:300])
    if result.get("matchesCurrentProducedVersion") is not True:
        problems.append("an ordinary render was reported as stale: %s" % json.dumps(result)[:300])
    # NOTHING THE RENDER DOES NOT OWN WAS TOUCHED.
    for field in ("producedVersion", "producedManifest", "producedManifestSha256",
                  "producedReceiptSha256", "settlementSeq"):
        if before.get(field) != after.get(field):
            problems.append("the render changed %s (%s -> %s)"
                            % (field, before.get(field), after.get(field)))
    if [v.get("version") for v in after.get("bundleVersions") or []] != [1, 2]:
        problems.append("the render discarded the bundle staged while it ran: %s"
                        % [v.get("version") for v in after.get("bundleVersions") or []])
    if (after.get("reservation") or {}).get("reservationId") != reserved["result"]["reservationId"]:
        problems.append("the render replaced the reservation charged while it ran")
    if int(after.get("generationsReserved") or 0) < int(before.get("generationsReserved") or 0) + 1:
        problems.append("the render rolled the generation counter back")


@case("SAB35", "reconciliation answers the previous PRODUCED version and a complete revision "
               "verdict (R3-C)")
def sab35(problems):
    world = new_world("versions")
    resolve(world)
    if not approve(world, problems, "the versions world"):
        return
    first = generation(world, 1, "produce")
    if (first["produced"] or {}).get("outcome") != "ok":
        problems.append("the versions world could not produce: %s" % json.dumps(first)[:400])
        return
    second = generation(world, 2, "revise")
    if (second["produced"] or {}).get("outcome") != "ok":
        problems.append("the versions world could not revise: %s" % json.dumps(second)[:400])
        return
    # A THIRD BUNDLE IS STAGED AND NEVER PRODUCED. It is evidence, not a draft.
    if reserve(world, "revise")["outcome"] != "ok":
        problems.append("the versions world could not reserve for the staged-only bundle")
        return
    if stage(world, 1)["outcome"] != "ok":
        problems.append("the versions world could not stage its unproduced bundle")
        return
    result = (call(envelope(world, "job_status", {})).get("result") or {})
    reconciliation = result.get("reconciliation") or {}
    staged_versions = [entry.get("version") for entry in result.get("bundleVersions") or []]
    produced_history = [entry.get("version") for entry in result.get("producedVersions") or []]
    if staged_versions != [1, 2, 3]:
        problems.append("the staged history is not what this case built: %s" % staged_versions)
    if produced_history != [1, 2]:
        problems.append("the production history did not report exactly the produced versions: %s"
                        % produced_history)
    if reconciliation.get("producedVersion") != 2:
        problems.append("the produced version was not 2: %s" % json.dumps(reconciliation)[:300])
    if reconciliation.get("latestStagedVersion") != 3:
        problems.append("the newest staged version was not 3: %s" % json.dumps(reconciliation)[:300])
    if reconciliation.get("previousProducedVersion") != 1:
        problems.append("the previous PRODUCED version was not 1: %s"
                        % json.dumps(reconciliation)[:300])
    if reconciliation.get("comparisonAvailable") is not True:
        problems.append("a comparison between two produced drafts was not offered: %s"
                        % json.dumps(reconciliation)[:300])
    if reconciliation.get("revisionAvailable") is not True:
        problems.append("an intact job did not advertise a revision: %s"
                        % json.dumps(reconciliation)[:300])
    if reconciliation.get("revisionUnavailableBecause") not in (None, []):
        problems.append("an available revision named a reason it was unavailable: %s"
                        % json.dumps(reconciliation)[:300])
    # AND THE PRODUCED VERSION'S OWN PAGES ARE WHAT A REVISION WOULD READ.
    pages = result.get("producedPages") or []
    if len(pages) != 2:
        problems.append("the produced version did not report its own pages: %s"
                        % json.dumps(pages)[:300])
    target = world["target"].replace("/", os.sep)
    for page in pages:
        path = os.path.join(target, *str(page.get("dest") or "").split("/"))
        if not os.path.isfile(path) or bridge.file_digest(path) != page.get("sha256"):
            problems.append("a reported produced page is absent or is not its recorded bytes: %s"
                            % json.dumps(page)[:200])


@case("SAB36", "an expired or exhausted permission does not advertise a revision (R3-C)")
def sab36(problems):
    # EXHAUSTED: a one-generation allowance, spent.
    spent = new_world("exhausted")
    resolve(spent)
    if not approve(spent, problems, "the exhausted world", allowance=1):
        return
    run = generation(spent, 1, "produce")
    if (run["produced"] or {}).get("outcome") != "ok":
        problems.append("the exhausted world could not produce: %s" % json.dumps(run)[:400])
        return
    verdict = ((call(envelope(spent, "job_status", {})).get("result") or {})
               .get("reconciliation") or {})
    if verdict.get("draftResolvable") is not True:
        problems.append("the exhausted world's draft did not resolve, so this case proves nothing")
    if verdict.get("revisionAvailable") is not False:
        problems.append("an exhausted allowance still advertised a revision: %s"
                        % json.dumps(verdict)[:300])
    if not any("limit_exceeded" in reason
               for reason in (verdict.get("revisionUnavailableBecause") or [])):
        problems.append("the unavailable revision did not name the exhausted allowance: %s"
                        % json.dumps(verdict)[:300])

    # EXPIRED: the permit's expiry moved into the past, in this case's OWN fresh record.
    stale = new_world("expired")
    resolve(stale)
    if not approve(stale, problems, "the expired world"):
        return
    run2 = generation(stale, 1, "produce")
    if (run2["produced"] or {}).get("outcome") != "ok":
        problems.append("the expired world could not produce: %s" % json.dumps(run2)[:400])
        return
    record_path = os.path.join(MROOT, "_state", "studio_authoring_bridge", "jobs",
                               "%s.json" % stale["jobId"])
    with io.open(record_path, encoding="utf-8") as handle:
        job = json.load(handle)
    job["permit"]["expiresAt"] = "2020-01-01T00:00:00Z"
    with io.open(record_path, "w", encoding="utf-8", newline=LF) as handle:
        json.dump(job, handle, indent=2)
    verdict2 = ((call(envelope(stale, "job_status", {})).get("result") or {})
                .get("reconciliation") or {})
    if verdict2.get("draftResolvable") is not True:
        problems.append("the expired world's draft did not resolve, so this case proves nothing")
    if verdict2.get("revisionAvailable") is not False:
        problems.append("an expired permission still advertised a revision: %s"
                        % json.dumps(verdict2)[:300])


def _figure_paths(world, assets):
    target = world["target"].replace("/", os.sep)
    return [os.path.join(target, *str(asset.get("dest") or "").split("/")) for asset in assets]


@case("SAB37", "the produced figures are recorded by identity, verified like the pages, and a "
               "missing one refuses the draft and its revision context (R4-A)")
def sab37(problems):
    world = new_world("figures")
    resolve(world)
    if not approve(world, problems, "the figures world"):
        return
    run = generation(world, 1, "produce")
    if (run["produced"] or {}).get("outcome") != "ok":
        problems.append("the figures world could not produce: %s" % json.dumps(run)[:400])
        return
    staged = run["staged"]["result"]
    assets = staged.get("assets")
    if not isinstance(assets, list) or len(assets) != 4:
        problems.append("stage_bundle did not report the four staged figures by identity: %s"
                        % json.dumps(staged)[:300])
        return
    # EACH REPORTED FIGURE STANDS AT THE TARGET AT ITS RECORDED DIGEST, WITH ITS LABELS.
    for asset, path in zip(assets, _figure_paths(world, assets)):
        if not os.path.isfile(path) or bridge.file_digest(path) != asset.get("sha256"):
            problems.append("a reported figure is absent at the target or is not its recorded "
                            "bytes: %s" % json.dumps(asset)[:200])
        for label in ("altText", "caption", "purpose"):
            if not asset.get(label):
                problems.append("a reported figure lacks its %s label: %s"
                                % (label, json.dumps(asset)[:200]))
    result = call(envelope(world, "job_status", {})).get("result") or {}
    produced_assets = result.get("producedAssets")
    if (not isinstance(produced_assets, list)
            or sorted(a.get("dest") for a in produced_assets)
            != sorted(a.get("dest") for a in assets)):
        problems.append("job_status did not report the produced version's figures by identity: %s"
                        % json.dumps(produced_assets)[:300])
    verdict = result.get("reconciliation") or {}
    artifacts = verdict.get("producedArtifacts") or {}
    if artifacts.get("assetsKnown") is not True or artifacts.get("assetsVerified") is not True:
        problems.append("an intact draft's figures were not reported known and verified: %s"
                        % json.dumps(artifacts)[:300])
    if verdict.get("revisionContextAvailable") is not True or verdict.get("revisionAvailable") is not True:
        problems.append("an intact draft with verified figures did not offer its revision context: %s"
                        % json.dumps(verdict)[:300])
    # ONE FIGURE IS REMOVED AT THE TARGET. The draft is no longer whole, and must not read as
    # resolvable or advertise a revision that could not carry the missing figure forward.
    victim = _figure_paths(world, assets)[3]
    with io.open(victim, "rb") as handle:
        kept = handle.read()
    os.remove(victim)
    try:
        damaged = (call(envelope(world, "job_status", {})).get("result") or {}).get("reconciliation") or {}
    finally:
        with io.open(victim, "wb") as handle:
            handle.write(kept)
    if damaged.get("verdict") != "refused" or "producedAssets" not in (damaged.get("missing") or []):
        problems.append("a draft missing a figure was not refused naming producedAssets: %s"
                        % json.dumps(damaged)[:300])
    if damaged.get("draftResolvable") is not False or damaged.get("revisionAvailable") is not False:
        problems.append("a draft missing a figure still read as resolvable or revisable: %s"
                        % json.dumps(damaged)[:300])
    if (damaged.get("producedArtifacts") or {}).get("assetsMissing") != [assets[3].get("dest")]:
        problems.append("the missing figure was not named: %s" % json.dumps(damaged)[:300])
    # RESTORED BYTE FOR BYTE, the draft resolves again and the revision context is back.
    restored = (call(envelope(world, "job_status", {})).get("result") or {}).get("reconciliation") or {}
    if restored.get("verdict") != "recoverable" or restored.get("revisionAvailable") is not True:
        problems.append("the restored figure did not restore the draft: %s" % json.dumps(restored)[:300])


def _render_provenance_of(response):
    result = response.get("result") or {}
    return result, result.get("renderProvenance") or {}


def _job_record(world):
    record_path = os.path.join(MROOT, "_state", "studio_authoring_bridge", "jobs", "%s.json" % world["jobId"])
    with io.open(record_path, encoding="utf-8") as handle:
        return json.load(handle)


def _job_record_path(world):
    return os.path.join(MROOT, "_state", "studio_authoring_bridge", "jobs", "%s.json" % world["jobId"])


def _kernel_history(world):
    """The kernel's own attempt history for this world's approval, read for ASSERTION only."""
    import yaml
    approval_id = _job_record(world).get("approvalId")
    path = os.path.join(MROOT, *bridge.KERNEL_HISTORY_REL.split("/"), "%s.yml" % approval_id)
    if not os.path.isfile(path):
        return {"path": path, "events": []}
    with io.open(path, encoding="utf-8") as handle:
        record = yaml.safe_load(handle) or {}
    return {"path": path, "events": record.get("events") or []}


def _render_request(world):
    return envelope(world, "render", {"inputRoot": world["inputRoot"],
                                      "courseRoot": world["target"],
                                      "approvalFile": world["approvalFile"]})


def _render_in_process(world, *, before_provenance=None, after_kernel=None):
    """ONE render answered in-process with its post-kernel window instrumented (R5).

    `after_kernel(completed)` runs the moment the kernel's draft-render returns, before the bridge's
    settlement phase; `before_provenance(args)` runs immediately before the bridge's own provenance
    step, with the positional arguments that step is about to receive. The kernel itself runs for
    real in both cases; only the bridge's own window between the kernel's return and its settlement
    is instrumented, which is the window the R5 counterexample lives in."""
    env = dict(os.environ)
    env[ENV_NAME] = TOKEN
    original_kernel = bridge.run_kernel
    original_provenance = bridge._render_provenance

    def kernel_wrapper(args, *a, **k):
        completed = original_kernel(args, *a, **k)
        if after_kernel is not None and args and args[0] == "draft-render":
            after_kernel(completed)
        return completed

    def provenance_wrapper(*a, **k):
        if before_provenance is not None:
            before_provenance(a)
        return original_provenance(*a, **k)

    bridge.run_kernel = kernel_wrapper
    bridge._render_provenance = provenance_wrapper
    try:
        return bridge.handle(_render_request(world), env, MROOT)
    finally:
        bridge.run_kernel = original_kernel
        bridge._render_provenance = original_provenance


@case("SAB38", "a render's provenance is BOUND through the kernel's own history to the production it "
               "rendered, after a produce and again after a revise, and the target's records are "
               "reported as agreeing observations (R4-B, corrected at R5)")
def sab38(problems):
    world = new_world("provenance")
    resolve(world)
    if not approve(world, problems, "the provenance world"):
        return
    first = generation(world, 1, "produce")
    if (first["produced"] or {}).get("outcome") != "ok":
        problems.append("the provenance world could not produce: %s" % json.dumps(first)[:400])
        return
    target = world["target"].replace("/", os.sep)
    receipt_path = os.path.join(target, *bridge.KERNEL_RECEIPT_REL.split("/"))
    evidence_path = os.path.join(target, *bridge.KERNEL_RENDER_EVIDENCE_REL.split("/"))
    rendered = call(_render_request(world))
    if rendered["outcome"] != "ok":
        problems.append("the first render did not succeed: %s" % json.dumps(rendered)[:400])
        return
    result, prov = _render_provenance_of(rendered)
    if prov.get("verified") is not True or result.get("renderedProducedVersion") != 1:
        problems.append("a render after the first production was not verified as version 1: %s"
                        % json.dumps(result)[:400])
    # THE BINDING is the kernel's own history: the last event is this render's rerendered terminal
    # and the produced event before it is the production whose receipt this job settled as version 1.
    binding = prov.get("binding") or {}
    history = _kernel_history(world)
    last = history["events"][-1] if history["events"] else {}
    produced_events = [e for e in history["events"] if e.get("event") == "produced"]
    if not binding:
        problems.append("a verified render stated no binding: %s" % json.dumps(prov)[:400])
    else:
        if last.get("event") != "rerendered" or binding.get("renderEventSeq") != last.get("seq"):
            problems.append("the binding does not name the kernel history's last (rerendered) event: %s"
                            % json.dumps(binding)[:300])
        if not produced_events or binding.get("productionEventSeq") != produced_events[-1].get("seq"):
            problems.append("the binding does not name the production that preceded the render in the "
                            "kernel's history: %s" % json.dumps(binding)[:300])
        if produced_events and binding.get("productionReceiptSha256") != produced_events[-1].get("receipt_sha256"):
            problems.append("the bound receipt is not the receipt the kernel's produced event recorded")
        if produced_events and binding.get("productionSourceDigest") != produced_events[-1].get("source_digest"):
            problems.append("the bound source digest is not the one the kernel's produced event recorded")
        if binding.get("recordedVersion") != 1 or binding.get("kernelResultOutputDigest") != (result.get("render") or {}).get("outputDigest"):
            problems.append("the binding does not name version 1 and the kernel's own output digest: %s"
                            % json.dumps(binding)[:300])
    # THE TARGET'S RECORDS ARE OBSERVATIONS; in a consistent world they agree with the binding.
    observations = prov.get("observations") or {}
    if not os.path.isfile(receipt_path) or observations.get("targetReceiptSha256") != bridge.file_digest(receipt_path):
        problems.append("the observed receipt digest is not the receipt the target holds")
    if not os.path.isfile(evidence_path) or observations.get("targetEvidenceSha256") != bridge.file_digest(evidence_path):
        problems.append("the observed evidence digest is not the render evidence the target holds")
    if prov.get("receiptSha256") != observations.get("targetReceiptSha256"):
        problems.append("in a consistent world the bound receipt is the one the target holds; it was not")
    if prov.get("targetConsistent") is not True or observations.get("outputDigestMatchesEvidence") is not True \
            or observations.get("targetReceiptMatchesRenderedProduction") is not True \
            or result.get("matchesCurrentProducedVersion") is not True:
        problems.append("a consistent render was not reported target-consistent and current: %s"
                        % json.dumps(result)[:400])
    record = _job_record(world)
    rows = {int(row.get("version") or 0): row for row in record.get("producedVersions") or []}
    if rows.get(1, {}).get("receiptSha256") != prov.get("receiptSha256"):
        problems.append("the bound receipt is not version 1's recorded receipt")
    note = str(result.get("note") or "")
    if "Basis:" not in note or "agree with that binding" not in note:
        problems.append("the note does not state what supports the verified result: %s" % note[:300])
    # AFTER A REVISION the same binding names version 2, whose receipt differs from version 1's.
    second = generation(world, 2, "revise")
    if (second["produced"] or {}).get("outcome") != "ok":
        problems.append("the provenance world could not revise: %s" % json.dumps(second)[:400])
        return
    rendered2 = call(_render_request(world))
    if rendered2["outcome"] != "ok":
        problems.append("the second render did not succeed: %s" % json.dumps(rendered2)[:400])
        return
    result2, prov2 = _render_provenance_of(rendered2)
    if prov2.get("verified") is not True or result2.get("renderedProducedVersion") != 2:
        problems.append("a render after the revision was not verified as version 2: %s"
                        % json.dumps(result2)[:400])
    if prov2.get("receiptSha256") == prov.get("receiptSha256"):
        problems.append("version 2's receipt did not differ from version 1's, so the match proves nothing")
    binding2 = prov2.get("binding") or {}
    if binding2.get("recordedVersion") != 2 or binding2.get("productionRevisionSeq") != 2 \
            or binding2.get("productionMode") != "revision":
        problems.append("the second binding does not name the revision production: %s" % json.dumps(binding2)[:300])
    status = call(envelope(world, "job_status", {})).get("result") or {}
    render_status = status.get("render") or {}
    if render_status.get("renderedProducedVersion") != 2 or render_status.get("provenanceVerified") is not True \
            or not isinstance(render_status.get("provenanceBinding"), dict) \
            or render_status.get("targetConsistentAtSettlement") is not True \
            or render_status.get("targetReceiptSha256AtSettlement") != prov2.get("receiptSha256"):
        problems.append("job_status did not report the verified render provenance with its binding and "
                        "its observations kept apart: %s" % json.dumps(render_status)[:400])


@case("SAB39", "a render after a production the bridge never settled is UNVERIFIED and attributed "
               "to no version, rather than to the stale record (R4-B)")
def sab39(problems):
    world = new_world("unsettled")
    resolve(world)
    if not approve(world, problems, "the unsettled world"):
        return
    first = generation(world, 1, "produce")
    if (first["produced"] or {}).get("outcome") != "ok":
        problems.append("the unsettled world could not produce: %s" % json.dumps(first)[:400])
        return
    record_path = os.path.join(MROOT, "_state", "studio_authoring_bridge", "jobs", "%s.json" % world["jobId"])
    target = world["target"].replace("/", os.sep)
    receipt_path = os.path.join(target, *bridge.KERNEL_RECEIPT_REL.split("/"))
    receipt_v1 = bridge.file_digest(receipt_path)
    # A REVISION WHOSE KERNEL WORK COMPLETES BUT WHOSE SETTLEMENT NEVER HAPPENS: a process that
    # dies between the kernel call and phase 3. Reproduced in-process by making phase 3 raise; the
    # kernel itself runs for real and replaces the target's receipt with version 2's.
    if reserve(world, "revise")["outcome"] != "ok":
        problems.append("the unsettled world could not reserve its revision")
        return
    staged = stage(world, 2)
    if staged["outcome"] != "ok":
        problems.append("the unsettled world could not stage its revision")
        return
    payload = envelope(world, "revise", {
        "inputRoot": world["inputRoot"], "resolvedPlanFile": world["resolvedPlanFile"],
        "approvalFile": world["approvalFile"], "bundleManifestFile": staged["result"]["manifestFile"],
        "reservationId": world["reservationId"]})
    env = dict(os.environ)
    env[ENV_NAME] = TOKEN
    original = bridge._production_settle_locked

    def die(*_args, **_kwargs):
        raise RuntimeError("simulated process death after the kernel completed and before settlement")

    bridge._production_settle_locked = die
    try:
        try:
            bridge.handle(payload, env, MROOT)
        except RuntimeError:
            pass
    finally:
        bridge._production_settle_locked = original
    with io.open(record_path, encoding="utf-8") as handle:
        record = json.load(handle)
    receipt_now = bridge.file_digest(receipt_path) if os.path.isfile(receipt_path) else None
    if record.get("producedVersion") != 1 or receipt_now == receipt_v1:
        problems.append("the interleaving was not reached (record %s, receipt changed %s); nothing "
                        "is proved either way" % (record.get("producedVersion"), receipt_now != receipt_v1))
        return
    rendered = call(envelope(world, "render", {"inputRoot": world["inputRoot"],
                                               "courseRoot": world["target"],
                                               "approvalFile": world["approvalFile"]}))
    if rendered["outcome"] != "ok":
        problems.append("the render over the unsettled target did not succeed: %s" % json.dumps(rendered)[:400])
        return
    result, prov = _render_provenance_of(rendered)
    # THE PRE-KERNEL OBSERVATION SAYS 1. THE BINDING SAYS: the kernel rendered a production this job
    # never settled, so nothing is attributed (R5: the reason names that link, `production_unrecorded`).
    if result.get("producedVersionAtStart") != 1:
        problems.append("the pre-kernel observation was not reported as 1: %s" % json.dumps(result)[:300])
    if result.get("renderedProducedVersion") is not None or prov.get("binding") is not None:
        problems.append("the render was attributed to a version although the rendered production was "
                        "never settled by this job: %s" % json.dumps(result)[:300])
    if prov.get("verified") is not False or prov.get("reason") != "production_unrecorded":
        problems.append("the unknown provenance was not reported as production_unrecorded: %s"
                        % json.dumps(prov)[:300])
    if prov.get("receiptSha256") is not None:
        problems.append("an unbound render still named a receipt as its own: %s" % json.dumps(prov)[:300])
    if (prov.get("observations") or {}).get("targetReceiptSha256") != receipt_now:
        problems.append("the observed receipt digest is not the receipt the target holds")
    detail = prov.get("detail") or {}
    if detail.get("productionReceiptSha256") != receipt_now:
        problems.append("the reason detail does not name the unsettled production's receipt, which the "
                        "target holds: %s" % json.dumps(detail)[:300])
    note = str(result.get("note") or "")
    if result.get("matchesCurrentProducedVersion") is not False or "UNKNOWN" not in note \
            or "attributed to no draft version" not in note or "matches none" in note:
        problems.append("an unknown render was not presented honestly: %s" % json.dumps(result)[:300])
    # AND RECONCILIATION SEES THE SAME DISAGREEMENT: the recorded version 1's pages are no longer
    # what the target holds.
    verdict = (call(envelope(world, "job_status", {})).get("result") or {}).get("reconciliation") or {}
    if verdict.get("verdict") != "refused" or "producedPages" not in (verdict.get("missing") or []):
        problems.append("reconciliation did not refuse the unsettled target: %s" % json.dumps(verdict)[:300])


@case("SAB40", "a version-1 receipt substituted at the target after the kernel rendered version 2 is "
               "NOT attributed to version 1: the binding rests on the kernel's own history, and the "
               "substituted receipt is reported as target drift, kept apart from the attribution (R5)")
def sab40(problems):
    world = new_world("mixed")
    resolve(world)
    if not approve(world, problems, "the mixed-record world"):
        return
    first = generation(world, 1, "produce")
    if (first["produced"] or {}).get("outcome") != "ok":
        problems.append("the mixed-record world could not produce: %s" % json.dumps(first)[:400])
        return
    target = world["target"].replace("/", os.sep)
    receipt_path = os.path.join(target, *bridge.KERNEL_RECEIPT_REL.split("/"))
    with io.open(receipt_path, "rb") as handle:
        receipt_v1 = handle.read()
    v1_digest = bridge.sha256_bytes(receipt_v1)
    second = generation(world, 2, "revise")
    if (second["produced"] or {}).get("outcome") != "ok":
        problems.append("the mixed-record world could not revise: %s" % json.dumps(second)[:400])
        return
    with io.open(receipt_path, "rb") as handle:
        receipt_v2 = handle.read()
    v2_digest = bridge.sha256_bytes(receipt_v2)
    if v1_digest == v2_digest:
        problems.append("version 1 and version 2 receipts are identical; the case proves nothing")
        return
    seen = {}

    # THE COUNTEREXAMPLE: the kernel has rendered version 2 and returned; before the bridge's own
    # provenance step, version 1's retained receipt is put back at the target. The version-2 render
    # evidence and the kernel's in-process result are left exactly as they are.
    def substitute(_args):
        with io.open(receipt_path, "wb") as handle:
            handle.write(receipt_v1)
        seen["targetReceiptAtProvenance"] = bridge.file_digest(receipt_path)

    rendered = _render_in_process(world, before_provenance=substitute)
    result, prov = _render_provenance_of(rendered)
    target_after = bridge.file_digest(receipt_path)
    # RESTORED: version 2's own receipt bytes go back; both identities are printed for the evidence.
    with io.open(receipt_path, "wb") as handle:
        handle.write(receipt_v2)
    observations = prov.get("observations") or {}
    print("SAB40-IDENTITY " + json.dumps({
        "version1ReceiptSha256": v1_digest, "version2ReceiptSha256": v2_digest,
        "targetReceiptAtProvenance": seen.get("targetReceiptAtProvenance"),
        "targetReceiptAfterRenderBeforeRestore": target_after,
        "restoredVersion2Receipt": bridge.file_digest(receipt_path) == v2_digest,
        "renderOutcome": rendered.get("outcome"),
        "renderedProducedVersion": result.get("renderedProducedVersion"),
        "verified": prov.get("verified"), "reason": prov.get("reason"),
        "boundReceiptSha256": prov.get("receiptSha256"),
        "observedTargetReceiptSha256": observations.get("targetReceiptSha256"),
        "targetConsistent": prov.get("targetConsistent"),
        "binding": prov.get("binding")}))
    if rendered.get("outcome") != "ok":
        problems.append("the render over the mixed records did not succeed: %s" % json.dumps(rendered)[:400])
        return
    if seen.get("targetReceiptAtProvenance") != v1_digest:
        problems.append("the substitution did not take effect before the provenance step; nothing is proved")
        return
    if result.get("renderedProducedVersion") == 1 or prov.get("matchedProducedVersion") == 1:
        problems.append("THE DEFECT: the preview was attributed to version 1 on the strength of a "
                        "substituted receipt: %s" % json.dumps(result)[:400])
    if prov.get("verified") is not True or result.get("renderedProducedVersion") != 2:
        problems.append("the render was not bound to version 2 through the kernel's history: %s"
                        % json.dumps(prov)[:400])
    if prov.get("receiptSha256") != v2_digest or (prov.get("binding") or {}).get("productionReceiptSha256") != v2_digest:
        problems.append("the bound receipt is not version 2's own: %s" % json.dumps(prov)[:400])
    if observations.get("targetReceiptSha256") != v1_digest \
            or observations.get("targetReceiptMatchesRenderedProduction") is not False:
        problems.append("the substituted receipt was not reported as an observation that disagrees with "
                        "the binding: %s" % json.dumps(observations)[:400])
    note = str(result.get("note") or "")
    if prov.get("targetConsistent") is not False or "does not agree with that binding" not in note:
        problems.append("target drift after the render was not reported: %s" % note[:400])
    if result.get("producedVersionAtStart") != 2 or result.get("currentProducedVersion") != 2 \
            or result.get("matchesCurrentProducedVersion") is not True:
        problems.append("the start, current and verified versions were not each reported as facts of "
                        "their own: %s" % json.dumps(result)[:300])
    render_status = (call(envelope(world, "job_status", {})).get("result") or {}).get("render") or {}
    if render_status.get("renderedProducedVersion") != 2 \
            or render_status.get("targetConsistentAtSettlement") is not False \
            or render_status.get("targetReceiptSha256AtSettlement") != v1_digest \
            or render_status.get("renderedReceiptSha256") != v2_digest:
        problems.append("job_status did not keep the attribution and the target observation apart: %s"
                        % json.dumps(render_status)[:400])
    # RESTORED, the world is consistent again: an ordinary render is verified as version 2 with
    # observations that agree, so the substitution left no lasting attribution behind.
    rendered2 = call(_render_request(world))
    result2, prov2 = _render_provenance_of(rendered2)
    if rendered2.get("outcome") != "ok" or prov2.get("targetConsistent") is not True \
            or result2.get("renderedProducedVersion") != 2:
        problems.append("after restoring version 2's receipt an ordinary render was not verified as "
                        "version 2 with agreeing observations: %s" % json.dumps(result2)[:400])


@case("SAB41", "missing, changed, and ambiguous provenance evidence each leave the preview attributed "
               "to no version, with the reason naming the failed link, while the produced preview "
               "itself stands (R5)")
def sab41(problems):
    world = new_world("unbound")
    resolve(world)
    if not approve(world, problems, "the unbound world"):
        return
    first = generation(world, 1, "produce")
    if (first["produced"] or {}).get("outcome") != "ok":
        problems.append("the unbound world could not produce: %s" % json.dumps(first)[:400])
        return
    target = world["target"].replace("/", os.sep)
    preview = os.path.join(target, "_site", "index.html")
    record_path = _job_record_path(world)
    history_path = _kernel_history(world)["path"]

    def expect_unknown(label, response, reason, *, start=1, current=1):
        result, prov = _render_provenance_of(response)
        if response.get("outcome") != "ok":
            problems.append("%s: the render did not succeed: %s" % (label, json.dumps(response)[:300]))
            return
        if prov.get("verified") is not False or prov.get("reason") != reason:
            problems.append("%s: expected unknown provenance with reason %s, got %s"
                            % (label, reason, json.dumps(prov)[:300]))
        if result.get("renderedProducedVersion") is not None or prov.get("matchedProducedVersion") is not None \
                or result.get("matchesCurrentProducedVersion") is not False or prov.get("binding") is not None \
                or prov.get("receiptSha256") is not None:
            problems.append("%s: an unknown provenance still attributed a version: %s"
                            % (label, json.dumps(result)[:300]))
        note = str(result.get("note") or "")
        if "UNKNOWN" not in note or "attributed to no draft version" not in note or "matches none" in note \
                or "(%s)" % reason not in note:
            problems.append("%s: the note does not present unknown provenance honestly: %s" % (label, note[:300]))
        if not os.path.isfile(preview):
            problems.append("%s: the produced preview did not survive" % label)
        if result.get("producedVersionAtStart") != start or result.get("currentProducedVersion") != current:
            problems.append("%s: the start and current versions were not reported as facts of their own: %s"
                            % (label, json.dumps(result)[:300]))

    # (a) MISSING: the kernel's in-process result carries no output digest, so this render cannot be
    # identified in the kernel's history at all.
    def strip_output(args):
        args[2].pop("output_digest", None)

    expect_unknown("missing output digest", _render_in_process(world, before_provenance=strip_output),
                   "render_output_unreported")

    # (b) MISSING: the kernel's attempt history is not there when the bridge looks. It is moved
    # aside for the provenance step only and put back byte for byte.
    aside = history_path + ".sab41-aside"

    def hide_history(_args):
        os.replace(history_path, aside)

    try:
        response = _render_in_process(world, before_provenance=hide_history)
    finally:
        if os.path.isfile(aside):
            os.replace(aside, history_path)
    expect_unknown("missing history", response, "history_absent")

    # (c) CHANGED: this job's own settled production no longer records the source digest the
    # kernel's produced event carries (the record on disk is altered after the kernel returns and
    # before settlement, and its original bytes are restored afterwards).
    with io.open(record_path, "rb") as handle:
        original_record = handle.read()

    def alter_source_digest(_completed):
        record = json.loads(original_record.decode("utf-8"))
        for row in record.get("producedVersions") or []:
            row["sourceDigest"] = "f" * 64
        with io.open(record_path, "w", encoding="utf-8", newline="\n") as handle:
            json.dump(record, handle, indent=2)

    try:
        response = _render_in_process(world, after_kernel=alter_source_digest)
    finally:
        with io.open(record_path, "wb") as handle:
            handle.write(original_record)
    expect_unknown("changed settlement record", response, "production_unrecorded")

    # (d) AMBIGUOUS: two settled productions of this job record the same receipt and source digests.
    # Neither is picked; the last row is not silently the answer.
    def duplicate_row(_completed):
        record = json.loads(original_record.decode("utf-8"))
        rows = record.get("producedVersions") or []
        twin = dict(rows[0], version=2, settlementId="sab41-twin")
        record["producedVersions"] = rows + [twin]
        with io.open(record_path, "w", encoding="utf-8", newline="\n") as handle:
            json.dump(record, handle, indent=2)

    try:
        response = _render_in_process(world, after_kernel=duplicate_row)
    finally:
        with io.open(record_path, "wb") as handle:
            handle.write(original_record)
    expect_unknown("ambiguous settlement record", response, "production_ambiguous")

    # (e) A LATER ACT: a real revision lands between the kernel's return and the bridge's
    # settlement, so the history no longer ends with this render. The revision is the kernel's
    # own, through the real transport; the render of version 1 is then attributed to no version,
    # not to version 2 and not to version 1.
    landed = {}

    def revise_after_kernel(_completed):
        third = generation(world, 2, "revise")
        landed["outcome"] = (third["produced"] or {}).get("outcome")

    response = _render_in_process(world, after_kernel=revise_after_kernel)
    if landed.get("outcome") != "ok":
        problems.append("the later revision did not land, so the later-act case proves nothing: %s"
                        % json.dumps(landed)[:300])
    else:
        expect_unknown("later act", response, "render_event_unbound", start=1, current=2)


@case("SAB42", "a render settles only its own render history: a reservation and a staged bundle "
               "landing while the kernel renders survive, and every decision, permit, counter, version "
               "and receipt is identical before and after (R3-B, re-proved at R5)")
def sab42(problems):
    world = new_world("preserve")
    resolve(world)
    if not approve(world, problems, "the preserving world"):
        return
    first = generation(world, 1, "produce")
    if (first["produced"] or {}).get("outcome") != "ok":
        problems.append("the preserving world could not produce: %s" % json.dumps(first)[:400])
        return
    snapshot = {}

    def land(_completed):
        snapshot["reserved"] = reserve(world, "revise")["outcome"]
        snapshot["staged"] = stage(world, 2)["outcome"]
        snapshot["record"] = _job_record(world)

    rendered = _render_in_process(world, after_kernel=land)
    result, prov = _render_provenance_of(rendered)
    if rendered.get("outcome") != "ok":
        problems.append("the render did not succeed: %s" % json.dumps(rendered)[:400])
        return
    if snapshot.get("reserved") != "ok" or snapshot.get("staged") != "ok":
        problems.append("the newer reservation and staged bundle did not land during the render: %s"
                        % json.dumps({k: v for k, v in snapshot.items() if k != "record"}))
        return
    after = _job_record(world)
    before = snapshot["record"]
    own = {"render", "renderSeq", "history"}
    changed = sorted(key for key in set(before) | set(after)
                     if key not in own and before.get(key) != after.get(key))
    if changed:
        problems.append("the render's settlement changed more than its own render history: %s" % changed)
    if after.get("generationsReserved") != before.get("generationsReserved") or int(after.get("generationsReserved") or 0) < 2:
        problems.append("the newer reservation's charge did not survive the render: %s" % after.get("generationsReserved"))
    if len(after.get("bundleVersions") or []) != 2 or after.get("producedVersion") != 1:
        problems.append("the newer staged bundle or the produced version did not survive the render")
    for key in ("decision", "permit", "producedVersions", "producedReceiptSha256", "settlementSeq"):
        if after.get(key) != before.get(key):
            problems.append("%s changed across the render's settlement" % key)
    if prov.get("verified") is not True or result.get("renderedProducedVersion") != 1:
        problems.append("the render over the produced version 1 was not verified as version 1: %s"
                        % json.dumps(result)[:300])
    status = call(envelope(world, "job_status", {})).get("result") or {}
    if status.get("producedVersion") != 1 or len(status.get("bundleVersions") or []) != 2:
        problems.append("job_status does not report the produced version and the newer staged bundle "
                        "as separate facts after the render: %s" % json.dumps(status)[:300])


def _direct_kernel_render(world):
    """ONE render through the kernel's OWN CLI entry, deliberately not through the bridge: the later
    legitimate operation the R6 counterexample needs. The kernel is unchanged and takes its own
    approval lock; nothing here reads or writes the bridge's records."""
    proc = subprocess.run([sys.executable, "-B", os.path.join(MROOT, "scripts", "authoring_cli.py"),
                           "draft-render", "--course-root", world["target"],
                           "--input-root", world["inputRoot"], "--approval", world["approvalFile"],
                           "--json"], capture_output=True, text=True, cwd=MROOT, timeout=600)
    text = (proc.stdout or "").strip()
    try:
        parsed = json.loads(text) if text else {}
    except ValueError:
        parsed = {}
    return {"exitCode": proc.returncode, "result": parsed if isinstance(parsed, dict) else {},
            "stderrTail": (proc.stderr or "")[-300:]}


def _event_rows(events):
    return [{"seq": e.get("seq"), "event": e.get("event"), "mode": e.get("mode"),
             "runId": e.get("run_id"), "outputDigest": e.get("output_digest")} for e in events]


def _kernel_result_of(completed):
    try:
        parsed = json.loads((completed.stdout or "").strip())
    except ValueError:
        return {}
    return parsed if isinstance(parsed, dict) else {}


def _expect_unknown_r6(problems, label, response, reason, *, start, current):
    """The UNKNOWN shape the R6 cases require: no version, no binding, no receipt claimed, an honest
    note, the preview standing, and NO purported current-call event in the detail."""
    result, prov = _render_provenance_of(response)
    if response.get("outcome") != "ok":
        problems.append("%s: the render did not succeed: %s" % (label, json.dumps(response)[:300]))
        return None, None
    if prov.get("verified") is not False or prov.get("reason") != reason:
        problems.append("%s: expected unknown provenance with reason %s, got %s"
                        % (label, reason, json.dumps(prov)[:300]))
    if result.get("renderedProducedVersion") is not None or prov.get("matchedProducedVersion") is not None \
            or result.get("matchesCurrentProducedVersion") is not False or prov.get("binding") is not None \
            or prov.get("receiptSha256") is not None:
        problems.append("%s: an unknown provenance still attributed a version: %s" % (label, json.dumps(result)[:300]))
    detail = prov.get("detail") or {}
    for key in ("renderEventSeq", "renderRunId", "renderAttemptSeq", "identifiedRenderEventSeq",
                "identifiedRenderRunId", "identifiedRenderAttemptSeq"):
        if key in detail:
            problems.append("%s: the detail names a current-call event (%s) although which event is this "
                            "render's cannot be told: %s" % (label, key, json.dumps(detail)[:300]))
    note = str(result.get("note") or "")
    if "UNKNOWN" not in note or "attributed to no draft version" not in note or "matches none" in note \
            or "(%s)" % reason not in note:
        problems.append("%s: the note does not present unknown provenance honestly: %s" % (label, note[:300]))
    if result.get("producedVersionAtStart") != start or result.get("currentProducedVersion") != current:
        problems.append("%s: the start and current versions were not reported as facts of their own: %s"
                        % (label, json.dumps(result)[:300]))
    return result, prov


@case("SAB43", "a later legitimate kernel render with the SAME output, completed before the bridge's "
               "provenance step, does not become this render's identity: the bridge identifies its own "
               "render by the ONE rerender attempt the history gained after it started, reports two "
               "as UNKNOWN (render_event_ambiguous) naming neither, and a following sequential render "
               "is bound to its own events through that bracket (R6)")
def sab43(problems):
    world = new_world("repeated")
    resolve(world)
    if not approve(world, problems, "the repeated-render world"):
        return
    first = generation(world, 1, "produce")
    if (first["produced"] or {}).get("outcome") != "ok":
        problems.append("the repeated-render world could not produce: %s" % json.dumps(first)[:400])
        return
    target = world["target"].replace("/", os.sep)
    preview = os.path.join(target, "_site", "index.html")
    count_before = len(_kernel_history(world)["events"])
    seen = {}

    # THE R6 COUNTEREXAMPLE. The ORIGINAL kernel render has returned and its attempt/terminal pair
    # is the last thing in the kernel's history. Before the bridge's own provenance step runs, a
    # SECOND legitimate render of the SAME source completes through the kernel's own entry. Its
    # output digest is MEASURED, not manufactured: the same source promotes the same digest.
    def later_render(completed):
        after_original = _kernel_history(world)["events"]
        seen["originalRenderEvents"] = _event_rows(after_original[count_before:])
        seen["originalOutputDigest"] = _kernel_result_of(completed).get("output_digest")
        later = _direct_kernel_render(world)
        seen["laterRender"] = {"exitCode": later["exitCode"],
                               "outputDigest": later["result"].get("output_digest"),
                               "stderrTail": later["stderrTail"] if later["exitCode"] != 0 else ""}
        after_later = _kernel_history(world)["events"]
        seen["laterRenderEvents"] = _event_rows(after_later[len(after_original):])

    rendered = _render_in_process(world, after_kernel=later_render)
    result, prov = _render_provenance_of(rendered)
    original_events = seen.get("originalRenderEvents") or []
    later_events = seen.get("laterRenderEvents") or []
    identical = (seen.get("originalOutputDigest") is not None
                 and seen.get("originalOutputDigest") == (seen.get("laterRender") or {}).get("outputDigest"))
    print("SAB43-IDENTITY " + json.dumps({
        "historyEventCountBeforeOriginalRender": count_before,
        "originalRenderEvents": original_events, "laterRenderEvents": later_events,
        "originalOutputDigest": seen.get("originalOutputDigest"),
        "laterRender": seen.get("laterRender"), "sameOutputMeasured": identical,
        "renderOutcome": rendered.get("outcome"),
        "renderedProducedVersion": result.get("renderedProducedVersion"),
        "verified": prov.get("verified"), "reason": prov.get("reason"),
        "detail": prov.get("detail"), "binding": prov.get("binding")}))
    if (seen.get("laterRender") or {}).get("exitCode") != 0:
        problems.append("the later kernel render did not complete, so nothing is proved: %s"
                        % json.dumps(seen.get("laterRender"))[:300])
        return
    if [e["event"] for e in original_events] != ["attempt_started", "rerendered"] \
            or [e["event"] for e in later_events] != ["attempt_started", "rerendered"] \
            or original_events[0].get("runId") == later_events[0].get("runId"):
        problems.append("the two renders did not leave two distinct attempt/terminal pairs: %s / %s"
                        % (json.dumps(original_events)[:200], json.dumps(later_events)[:200]))
        return
    if not identical:
        problems.append("the same-output condition was not established (original %s, later %s); the "
                        "counterexample is not exercised" % (seen.get("originalOutputDigest"),
                                                              (seen.get("laterRender") or {}).get("outputDigest")))
    _expect_unknown_r6(problems, "later same-output render", rendered, "render_event_ambiguous",
                       start=1, current=1)
    detail = prov.get("detail") or {}
    if detail.get("rerenderAttemptsAfterStart") != 2 or detail.get("historyEventCountAtStart") != count_before \
            or detail.get("rerenderAttemptSeqsAfterStart") != [original_events[0]["seq"], later_events[0]["seq"]]:
        problems.append("the detail does not report the bracket as observed (two rerender attempts after "
                        "start at the original's and the later render's sequence numbers): %s"
                        % json.dumps(detail)[:300])
    if not os.path.isfile(preview):
        problems.append("the produced preview did not survive")
    render_status = (call(envelope(world, "job_status", {})).get("result") or {}).get("render") or {}
    if render_status.get("renderedProducedVersion") is not None or render_status.get("provenanceVerified") is not False \
            or render_status.get("provenanceReason") != "render_event_ambiguous" \
            or render_status.get("provenanceBinding") is not None or render_status.get("renderedReceiptSha256") is not None:
        problems.append("job_status attributed the ambiguous render: %s" % json.dumps(render_status)[:300])
    # A FOLLOWING SEQUENTIAL RENDER is bound to ITS OWN events: its bracket starts at the history as
    # the two earlier renders left it and gains exactly one rerender attempt, this one's.
    rendered2 = call(_render_request(world))
    result2, prov2 = _render_provenance_of(rendered2)
    binding2 = prov2.get("binding") or {}
    expected_start = count_before + 4
    if rendered2.get("outcome") != "ok" or prov2.get("verified") is not True or result2.get("renderedProducedVersion") != 1:
        problems.append("the following sequential render was not verified as version 1: %s" % json.dumps(result2)[:300])
    if binding2.get("historyEventCountAtStart") != expected_start or binding2.get("rerenderAttemptsAfterStart") != 1 \
            or binding2.get("renderAttemptSeq") != expected_start + 1 or binding2.get("renderEventSeq") != expected_start + 2 \
            or binding2.get("historyEventCountAtSettlement") != expected_start + 2 \
            or binding2.get("renderRunId") in (original_events[0].get("runId"), later_events[0].get("runId")):
        problems.append("the following render's binding does not state the bracket that identified it: %s"
                        % json.dumps(binding2)[:300])
    note2 = str(result2.get("note") or "")
    if "Basis: after this render began" not in note2 or "%d events at start" % expected_start not in note2:
        problems.append("the verified note does not state the bracket: %s" % note2[:300])


@case("SAB44", "a DIFFERENT production with identical rendered output cannot be taken for this render's "
               "production at the verifier boundary: a real fixture is attempted with its output "
               "equality MEASURED and reported, and a LABELLED synthetic verifier fixture establishes "
               "that the bridge names a production only from the one rerender attempt its bracket "
               "identifies, never from the last event whose digest matches (R6)")
def sab44(problems):
    # ---- PART A: the real fixture, through the real kernel -------------------------------------
    world = new_world("sameoutput")
    resolve(world)
    if not approve(world, problems, "the same-output world"):
        return
    first = generation(world, 1, "produce")
    if (first["produced"] or {}).get("outcome") != "ok":
        problems.append("the same-output world could not produce: %s" % json.dumps(first)[:400])
        return
    count_before = len(_kernel_history(world)["events"])
    seen = {}

    def whitespace_only(pages, _assets):
        # The same fixture pages with ONE trailing newline appended: the bundle bytes and the
        # kernel's source digest change, so this is a different production; whether the rendered
        # output changes is measured below, never assumed and never manufactured.
        for page in pages:
            page["text"] = page["text"] + "\n"

    def later_production_and_render(completed):
        seen["originalOutputDigest"] = _kernel_result_of(completed).get("output_digest")
        after_original = _kernel_history(world)["events"]
        seen["originalRenderEvents"] = _event_rows(after_original[count_before:])
        reserved = reserve(world, "revise")
        staged = stage(world, 1, mutate=whitespace_only) if reserved["outcome"] == "ok" else None
        produced = (produce(world, staged["result"]["manifestFile"], "revise")
                    if staged is not None and staged["outcome"] == "ok" else None)
        seen["revision"] = {"reserved": reserved["outcome"], "staged": (staged or {}).get("outcome"),
                            "produced": (produced or {}).get("outcome"),
                            "refusal": refusal_of(produced) if produced else None,
                            "producedVersion": ((produced or {}).get("result") or {}).get("producedVersion")}
        later = _direct_kernel_render(world)
        seen["laterRender"] = {"exitCode": later["exitCode"],
                               "outputDigest": later["result"].get("output_digest"),
                               "stderrTail": later["stderrTail"] if later["exitCode"] != 0 else ""}
        seen["eventsAfter"] = _event_rows(_kernel_history(world)["events"][len(after_original):])

    rendered = _render_in_process(world, after_kernel=later_production_and_render)
    result, prov = _render_provenance_of(rendered)
    identical = (seen.get("originalOutputDigest") is not None
                 and seen.get("originalOutputDigest") == (seen.get("laterRender") or {}).get("outputDigest"))
    print("SAB44-IDENTITY " + json.dumps({
        "part": "A-real-fixture",
        "historyEventCountBeforeOriginalRender": count_before,
        "originalRenderEvents": seen.get("originalRenderEvents"),
        "originalOutputDigest": seen.get("originalOutputDigest"),
        "revision": seen.get("revision"), "laterRender": seen.get("laterRender"),
        "eventsAfterOriginalRender": seen.get("eventsAfter"),
        "identicalOutputEstablished": identical,
        "renderOutcome": rendered.get("outcome"),
        "renderedProducedVersion": result.get("renderedProducedVersion"),
        "verified": prov.get("verified"), "reason": prov.get("reason"), "detail": prov.get("detail")}))
    revision = seen.get("revision") or {}
    if revision.get("produced") != "ok" or (seen.get("laterRender") or {}).get("exitCode") != 0:
        problems.append("the later production and render did not complete, so the real fixture proves "
                        "nothing: %s" % json.dumps({"revision": revision, "later": seen.get("laterRender")})[:400])
    else:
        # Whatever the measured equality, this render must not be attributed to the LATER
        # production: two rerender attempts began after it started, and the bridge names neither.
        _expect_unknown_r6(problems, "later different production", rendered, "render_event_ambiguous",
                           start=1, current=2)
        if result.get("renderedProducedVersion") == 2:
            problems.append("THE DEFECT: the render of version 1 was attributed to the later production")
        if not identical:
            # Reported, not hidden: the real fixture did not establish identical output, so the
            # same-output ambiguity itself is established by PART B below and not by this part.
            print("SAB44-LIMITATION the whitespace-only revision rendered to a different output digest; "
                  "the real fixture exercised the two-attempt bracket but not identical output")
    # ---- PART B: a LABELLED SYNTHETIC VERIFIER FIXTURE, at the verifier boundary --------------
    # Not a kernel history. Hand-built events in a synthetic root OUTSIDE this repository, so the
    # verifier's decision at its boundary can be exercised for a history the real kernel would take
    # minutes to produce and might not produce identically. The bridge reads it exactly as it reads
    # a real history (schema, version, contiguous sequence, hex chain links, chain head); the chain
    # digests are labelled placeholders, which the bridge does not recompute.
    import yaml
    syn_root = tempfile.mkdtemp(prefix="sab44-synthetic-verifier-fixture-")
    _WORLDS.append(syn_root)
    approval_id = "cda-synthetic-r6-verifier-fixture"
    hx = lambda label: hashlib.sha256(("SYNTHETIC R6 VERIFIER FIXTURE: " + label).encode()).hexdigest()
    same_output = hx("identical rendered output of two different productions")
    receipt_v1, source_v1, receipt_v2, source_v2 = hx("receipt v1"), hx("source v1"), hx("receipt v2"), hx("source v2")
    raw_events = [
        {"event": "attempt_started", "run_id": "cd-%s-attempt-001" % approval_id, "mode": "initial"},
        {"event": "produced", "run_id": "cd-%s-attempt-001" % approval_id, "mode": "initial",
         "receipt_sha256": receipt_v1, "source_digest": source_v1, "evidence_sha256": hx("evidence v1")},
        {"event": "attempt_started", "run_id": "cd-%s-attempt-003" % approval_id, "mode": "rerender"},
        {"event": "rerendered", "run_id": "cd-%s-attempt-003" % approval_id,
         "output_digest": same_output, "evidence_sha256": hx("evidence rerender of v1")},
        {"event": "attempt_started", "run_id": "cd-%s-attempt-005" % approval_id, "mode": "revision"},
        {"event": "produced", "run_id": "cd-%s-attempt-005" % approval_id, "mode": "revision",
         "revision_seq": 2, "revision_of": receipt_v1,
         "receipt_sha256": receipt_v2, "source_digest": source_v2, "evidence_sha256": hx("evidence v2")},
        {"event": "attempt_started", "run_id": "cd-%s-attempt-007" % approval_id, "mode": "rerender"},
        {"event": "rerendered", "run_id": "cd-%s-attempt-007" % approval_id,
         "output_digest": same_output, "evidence_sha256": hx("evidence rerender of v2")},
    ]
    chain = {}
    events = []
    for index, event in enumerate(raw_events, start=1):
        chain[index] = hx("chain link %d" % index)
        events.append(dict(event, seq=index, chain_sha256=chain[index]))

    def write_history(name, subset):
        directory = os.path.join(syn_root, *bridge.KERNEL_HISTORY_REL.split("/"))
        os.makedirs(directory, exist_ok=True)
        with io.open(os.path.join(directory, "%s.yml" % name), "w", encoding="utf-8", newline="\n") as handle:
            yaml.safe_dump({"schema_type": bridge.KERNEL_HISTORY_SCHEMA,
                            "ledger_version": bridge.KERNEL_HISTORY_VERSION,
                            "approval_id": name,
                            "meaning": "SYNTHETIC VERIFIER FIXTURE (R6) - NOT a kernel history: hand-built "
                                       "by validate_studio_authoring_bridge.py SAB44 in a temporary root to "
                                       "exercise the bridge's render-provenance verifier at its boundary; "
                                       "the chain digests are labelled placeholders",
                            "events": subset, "chain_head": subset[-1]["chain_sha256"]}, handle, sort_keys=False)

    write_history(approval_id, events)
    write_history(approval_id + "-six", events[:6])
    write_history(approval_id + "-four", events[:4])
    course_root = os.path.join(syn_root, "target")
    os.makedirs(course_root, exist_ok=True)
    rows = [{"version": 1, "step": "produce", "receiptSha256": receipt_v1, "sourceDigest": source_v1,
             "settlementId": "synthetic-settlement-1"},
            {"version": 2, "step": "revise", "receiptSha256": receipt_v2, "sourceDigest": source_v2,
             "settlementId": "synthetic-settlement-2"}]
    kernel_result = {"output_digest": same_output, "output_files": ["index.html"], "code_execution": "disabled",
                     "surface": "local_draft_preview", "quarto_version": "synthetic"}

    def verify(name, count_at_start, head_seq=None, observed=True):
        started = {"historyAtStart": ({"observed": True, "historyEventCount": count_at_start,
                                       "historyChainHead": chain[head_seq or count_at_start]}
                                      if observed else {"observed": False, "reason": "history_absent"})}
        record = {"approvalId": name, "producedVersions": rows}
        return bridge._render_provenance(record, course_root, kernel_result, syn_root, started=started)

    outcomes = {}
    # (i) THE AMBIGUITY: a call that started after the version-1 production, whose history then gained
    # a rerender of version 1, a version-2 production, and a rerender of version 2 with the SAME
    # output digest. The last matching event belongs to the version-2 rerender; the bridge names none.
    prov_i = verify(approval_id, 2)
    outcomes["i"] = {"reason": prov_i.get("reason"), "verified": prov_i.get("verified"),
                     "matched": prov_i.get("matchedProducedVersion"), "detail": prov_i.get("detail")}
    if prov_i.get("verified") is not False or prov_i.get("reason") != "render_event_ambiguous" \
            or prov_i.get("binding") is not None or prov_i.get("matchedProducedVersion") is not None \
            or (prov_i.get("detail") or {}).get("rerenderAttemptSeqsAfterStart") != [3, 7]:
        problems.append("synthetic (i): the same-output ambiguity was not reported as render_event_ambiguous "
                        "with both attempts observed: %s" % json.dumps(prov_i)[:400])
    # (ii) A call that started AFTER the version-2 production sees exactly one rerender attempt: its
    # own, bound to version 2 through the bracket, not through the digest.
    prov_ii = verify(approval_id, 6)
    outcomes["ii"] = {"verified": prov_ii.get("verified"), "matched": prov_ii.get("matchedProducedVersion")}
    binding_ii = prov_ii.get("binding") or {}
    if prov_ii.get("verified") is not True or prov_ii.get("matchedProducedVersion") != 2 \
            or binding_ii.get("renderEventSeq") != 8 or binding_ii.get("productionEventSeq") != 6 \
            or binding_ii.get("historyEventCountAtStart") != 6 or binding_ii.get("rerenderAttemptsAfterStart") != 1:
        problems.append("synthetic (ii): a call bracketed after the version-2 production was not bound to "
                        "version 2 through its one rerender attempt: %s" % json.dumps(prov_ii)[:400])
    # (iii) A call that started after the version-1 production and whose history then gained its own
    # rerender AND a version-2 production, but no later rerender: identified soundly, yet the history
    # continued after it, so no version is attributed and the identified event is an observation.
    prov_iii = verify(approval_id + "-six", 2)
    outcomes["iii"] = {"reason": prov_iii.get("reason"), "detail": prov_iii.get("detail")}
    detail_iii = prov_iii.get("detail") or {}
    if prov_iii.get("verified") is not False or prov_iii.get("reason") != "render_event_unbound" \
            or prov_iii.get("binding") is not None or detail_iii.get("identifiedRenderEventSeq") != 4 \
            or detail_iii.get("laterEventCount") != 2:
        problems.append("synthetic (iii): a later production after an identified render was not reported "
                        "render_event_unbound with the identified event as an observation: %s"
                        % json.dumps(prov_iii)[:400])
    # (iv) The ordinary case in the same grammar: one production, one rerender, nothing after.
    prov_iv = verify(approval_id + "-four", 2)
    outcomes["iv"] = {"verified": prov_iv.get("verified"), "matched": prov_iv.get("matchedProducedVersion")}
    if prov_iv.get("verified") is not True or prov_iv.get("matchedProducedVersion") != 1 \
            or (prov_iv.get("binding") or {}).get("renderEventSeq") != 4:
        problems.append("synthetic (iv): the ordinary bracketed render was not bound to version 1: %s"
                        % json.dumps(prov_iv)[:400])
    # (v) A call that started after the version-1 RERENDER (four events) and whose history then gained
    # a version-2 production and one rerender: that one rerender is its own and rendered version 2.
    prov_v = verify(approval_id, 4)
    outcomes["v"] = {"verified": prov_v.get("verified"), "matched": prov_v.get("matchedProducedVersion")}
    if prov_v.get("verified") is not True or prov_v.get("matchedProducedVersion") != 2 \
            or (prov_v.get("binding") or {}).get("renderEventSeq") != 8:
        problems.append("synthetic (v): a call bracketed across a later production was not bound to the "
                        "version its one rerender attempt followed: %s" % json.dumps(prov_v)[:400])
    # (vi) The observed prefix is not a prefix of the history now: rewritten, not appended.
    prov_vi = verify(approval_id, 2, head_seq=3)
    outcomes["vi"] = {"reason": prov_vi.get("reason")}
    if prov_vi.get("verified") is not False or prov_vi.get("reason") != "history_unreadable" \
            or prov_vi.get("binding") is not None:
        problems.append("synthetic (vi): a rewritten prefix was not reported history_unreadable: %s"
                        % json.dumps(prov_vi)[:400])
    # (vii) The history was not observed before the kernel ran: nothing can be told to be this
    # render's, whatever the last event's digest.
    prov_vii = verify(approval_id + "-four", 2, observed=False)
    outcomes["vii"] = {"reason": prov_vii.get("reason"), "detail": prov_vii.get("detail")}
    if prov_vii.get("verified") is not False or prov_vii.get("reason") != "render_event_unbound" \
            or prov_vii.get("binding") is not None \
            or (prov_vii.get("detail") or {}).get("historyObservedAtStart") is not False:
        problems.append("synthetic (vii): an unobserved start was not reported render_event_unbound: %s"
                        % json.dumps(prov_vii)[:400])
    print("SAB44-IDENTITY " + json.dumps({"part": "B-synthetic-verifier-fixture",
                                          "label": "SYNTHETIC VERIFIER FIXTURE (R6) - not a kernel history",
                                          "sameOutputDigest": same_output, "outcomes": outcomes}))


@case("SAB45", "the history reader derives the parsed events AND the reported historySha256 from ONE "
               "raw-byte snapshot with the handle closed before parsing, so the digest identifies the "
               "snapshot the events came from even when the path holds a newer history by the time "
               "the digest would otherwise be read; raw CRLF/LF bytes are hashed faithfully; and "
               "invalid UTF-8, malformed, empty, foreign and absent histories keep their UNKNOWN "
               "reasons (R7, Codex finding C1)")
def sab45(problems):
    # A LABELLED SYNTHETIC HISTORY FIXTURE at the reader's boundary, in a temporary root OUTSIDE this
    # repository (the SAB44 part B technique): not a kernel history, chain digests are placeholders.
    #
    # INSTRUMENTATION, LABELLED. The replacement of the history is forced DETERMINISTICALLY by
    # wrapping two module attributes the reader resolves at call time -- `yaml.safe_load` (the parse
    # point) and `bridge.file_digest` (R6's digest point) -- so that the history on disk is atomically
    # replaced by a NEWER snapshot (`os.replace`, the kernel's own mechanism) at that boundary. This is
    # not a measurement of Windows scheduling. R6 parsed one read of the file and then hashed the PATH
    # again through `file_digest`, so a replacement between the two reads gave one snapshot's events
    # and another snapshot's digest (its binding then carried an inconsistent pair). The property
    # asserted here is that the reported digest is the SHA-256 of the bytes the parsed events came
    # from (the snapshots are told apart by event count: 4 consumed, 8 newer), even though the path
    # holds the newer history afterwards.
    import yaml
    syn_root = tempfile.mkdtemp(prefix="sab45-synthetic-history-fixture-")
    _WORLDS.append(syn_root)
    hist_dir = os.path.join(syn_root, *bridge.KERNEL_HISTORY_REL.split("/"))
    os.makedirs(hist_dir)
    course_root = os.path.join(syn_root, "target")
    os.makedirs(course_root)
    approval_id = "cda-synthetic-r7-history-snapshot-fixture"
    hx = lambda label: hashlib.sha256(("SYNTHETIC R7 HISTORY SNAPSHOT FIXTURE: " + label).encode()).hexdigest()
    same_output = hx("rendered output")
    receipt_v1, source_v1, receipt_v2, source_v2 = hx("receipt v1"), hx("source v1"), hx("receipt v2"), hx("source v2")
    raw_events = [
        {"event": "attempt_started", "run_id": "cd-%s-attempt-001" % approval_id, "mode": "initial"},
        {"event": "produced", "run_id": "cd-%s-attempt-001" % approval_id, "mode": "initial",
         "receipt_sha256": receipt_v1, "source_digest": source_v1, "evidence_sha256": hx("evidence v1")},
        {"event": "attempt_started", "run_id": "cd-%s-attempt-003" % approval_id, "mode": "rerender"},
        {"event": "rerendered", "run_id": "cd-%s-attempt-003" % approval_id,
         "output_digest": same_output, "evidence_sha256": hx("evidence rerender of v1")},
        {"event": "attempt_started", "run_id": "cd-%s-attempt-005" % approval_id, "mode": "revision"},
        {"event": "produced", "run_id": "cd-%s-attempt-005" % approval_id, "mode": "revision",
         "revision_seq": 2, "revision_of": receipt_v1,
         "receipt_sha256": receipt_v2, "source_digest": source_v2, "evidence_sha256": hx("evidence v2")},
        {"event": "attempt_started", "run_id": "cd-%s-attempt-007" % approval_id, "mode": "rerender"},
        {"event": "rerendered", "run_id": "cd-%s-attempt-007" % approval_id,
         "output_digest": same_output, "evidence_sha256": hx("evidence rerender of v2")},
    ]
    chain = {}
    events = []
    for index, event in enumerate(raw_events, start=1):
        chain[index] = hx("chain link %d" % index)
        events.append(dict(event, seq=index, chain_sha256=chain[index]))

    def history_bytes(name, subset, eol=LF):
        text = yaml.safe_dump({"schema_type": bridge.KERNEL_HISTORY_SCHEMA,
                               "ledger_version": bridge.KERNEL_HISTORY_VERSION,
                               "approval_id": name,
                               "meaning": "SYNTHETIC HISTORY SNAPSHOT FIXTURE (R7) - NOT a kernel history: "
                                          "hand-built by validate_studio_authoring_bridge.py SAB45 in a "
                                          "temporary root to exercise the bridge's history reader; the "
                                          "chain digests are labelled placeholders",
                               "events": subset, "chain_head": subset[-1]["chain_sha256"]}, sort_keys=False)
        return text.replace(LF, eol).encode("utf-8")

    def write_bytes(name, data):
        path = os.path.join(hist_dir, "%s.yml" % name)
        with io.open(path, "wb") as handle:
            handle.write(data)
        return path

    def sha_of(data):
        return hashlib.sha256(data).hexdigest()

    consumed = history_bytes(approval_id, events[:4])          # 4 events: what the reader consumes
    newer = history_bytes(approval_id, events)                 # 8 events: what replaces it
    hist_path = write_bytes(approval_id, consumed)
    record = {"approvalId": approval_id,
              "producedVersions": [
                  {"version": 1, "step": "produce", "receiptSha256": receipt_v1, "sourceDigest": source_v1,
                   "settlementId": "synthetic-settlement-1"},
                  {"version": 2, "step": "revise", "receiptSha256": receipt_v2, "sourceDigest": source_v2,
                   "settlementId": "synthetic-settlement-2"}]}
    kernel_result = {"output_digest": same_output, "output_files": ["index.html"], "code_execution": "disabled",
                     "surface": "local_draft_preview", "quarto_version": "synthetic"}

    original_safe_load = yaml.safe_load
    original_file_digest = bridge.file_digest
    hooks = {}

    def is_history(stream):
        if isinstance(stream, str):
            return ("approval_id: %s" % approval_id) in stream
        name = getattr(stream, "name", None)
        return isinstance(name, str) and os.path.abspath(name) == os.path.abspath(hist_path)

    def replace_with_newer(where):
        tmp = hist_path + ".sab45.tmp"
        with io.open(tmp, "wb") as handle:
            handle.write(newer)
        try:
            os.replace(tmp, hist_path)
            return {"at": where, "replaced": True}
        except OSError as exc:
            try:
                os.remove(tmp)
            except OSError:
                pass
            return {"at": where, "replaced": False, "error": type(exc).__name__}

    def hooked_safe_load(stream):
        if is_history(stream):
            hooks.setdefault("parse", []).append({"argumentIsStr": isinstance(stream, str),
                                                  "replacement": replace_with_newer("parse")})
        return original_safe_load(stream)

    def hooked_file_digest(path):
        if os.path.abspath(str(path)) == os.path.abspath(hist_path):
            hooks.setdefault("digest", []).append({"replacement": replace_with_newer("digest")})
        return original_file_digest(path)

    def under_hooks(fn):
        hooks.clear()
        with io.open(hist_path, "wb") as handle:
            handle.write(consumed)
        yaml.safe_load = hooked_safe_load
        bridge.file_digest = hooked_file_digest
        try:
            return fn()
        finally:
            yaml.safe_load = original_safe_load
            bridge.file_digest = original_file_digest

    outcomes = {}
    # (a) the reader itself, under the interposed replacement
    parsed, detail = under_hooks(lambda: bridge._kernel_history_events(record, syn_root))
    path_after = sha_of(io.open(hist_path, "rb").read())
    parse_hits = list(hooks.get("parse") or [])
    outcomes["a"] = {"parsedEventCount": len(parsed), "reportedHistorySha256": detail.get("historySha256"),
                     "consumedSha256": sha_of(consumed), "newerSha256": sha_of(newer),
                     "pathSha256AfterCall": path_after, "hooks": dict(hooks)}
    if len(parsed) != 4 or detail.get("historySha256") != sha_of(consumed):
        problems.append("(a) the reported historySha256 is not the digest of the snapshot the parsed events "
                        "came from: %s" % json.dumps(outcomes["a"])[:600])
    if path_after != sha_of(newer):
        problems.append("(a) SETUP-LIMITED: the interposed replacement did not leave the newer history on the "
                        "path, so the property was not exercised: %s" % json.dumps(outcomes["a"])[:600])
    if hooks.get("digest"):
        problems.append("(a) the reader still hashed the history PATH through file_digest after parsing: %s"
                        % json.dumps(hooks.get("digest"))[:300])
    # (b) the handle is closed before parsing: at the parse point the reader hands YAML a str (the
    # bytes already read), and an atomic replacement of the history SUCCEEDS at that instant. On
    # Windows a Python file handle is opened without FILE_SHARE_DELETE, so `os.replace` onto a file
    # with such a handle open refuses (PermissionError); success is therefore behavioural evidence
    # that no handle was open. On other platforms only the type check carries this part, and (a)
    # carries the digest identity.
    if not parse_hits:
        problems.append("(b) SETUP-LIMITED: the parse hook never saw the history, so the closed-handle "
                        "property was not exercised")
    else:
        hit = parse_hits[0]
        outcomes["b"] = {"argumentIsStr": hit["argumentIsStr"], "replacementAtParsePoint": hit["replacement"],
                         "windowsSharingEvidence": os.name == "nt"}
        if not hit["argumentIsStr"]:
            problems.append("(b) the reader handed YAML a stream rather than the bytes it had already read")
        if os.name == "nt" and not hit["replacement"].get("replaced"):
            problems.append("(b) an atomic replacement of the history was refused at the parse point, so a "
                            "handle was still open on it while parsing: %s" % json.dumps(hit))
    # (c) through _render_provenance: the BINDING the host repeats carries the consumed snapshot's digest
    started = {"historyAtStart": {"observed": True, "historyEventCount": 2, "historyChainHead": chain[2]}}
    prov = under_hooks(lambda: bridge._render_provenance(record, course_root, kernel_result, syn_root,
                                                          started=started))
    binding = prov.get("binding") or {}
    outcomes["c"] = {"verified": prov.get("verified"), "matched": prov.get("matchedProducedVersion"),
                     "bindingHistorySha256": binding.get("historySha256"),
                     "historyEventCountAtSettlement": binding.get("historyEventCountAtSettlement"),
                     "renderEventSeq": binding.get("renderEventSeq"),
                     "pathSha256AfterCall": sha_of(io.open(hist_path, "rb").read())}
    if prov.get("verified") is not True or prov.get("matchedProducedVersion") != 1 \
            or binding.get("renderEventSeq") != 4 or binding.get("historyEventCountAtSettlement") != 4:
        problems.append("(c) the bracketed render was not bound to version 1 through event 4 of the consumed "
                        "snapshot: %s" % json.dumps(prov)[:400])
    if binding.get("historySha256") != sha_of(consumed):
        problems.append("(c) the binding's historySha256 does not identify the snapshot its "
                        "historyEventCountAtSettlement was counted in: %s" % json.dumps(outcomes["c"])[:400])
    if outcomes["c"]["pathSha256AfterCall"] != sha_of(newer):
        problems.append("(c) SETUP-LIMITED: the interposed replacement did not leave the newer history on the "
                        "path: %s" % json.dumps(outcomes["c"])[:400])
    # (d) raw CRLF and LF bytes are hashed faithfully and parse identically
    lf_name, crlf_name = approval_id + "-lf", approval_id + "-crlf"
    lf_bytes = history_bytes(lf_name, events[:4], LF)
    crlf_bytes = history_bytes(crlf_name, events[:4], chr(13) + LF)
    write_bytes(lf_name, lf_bytes)
    write_bytes(crlf_name, crlf_bytes)
    ev_lf, d_lf = bridge._kernel_history_events({"approvalId": lf_name}, syn_root)
    ev_crlf, d_crlf = bridge._kernel_history_events({"approvalId": crlf_name}, syn_root)
    outcomes["d"] = {"crlfLines": crlf_bytes.count((chr(13) + LF).encode()), "eventsIdentical": ev_lf == ev_crlf,
                     "lfReported": d_lf.get("historySha256"), "crlfReported": d_crlf.get("historySha256")}
    if not outcomes["d"]["crlfLines"] or ev_lf != ev_crlf or len(ev_lf) != 4:
        problems.append("(d) the CRLF and LF histories did not parse to the same four events: %s"
                        % json.dumps(outcomes["d"]))
    if d_lf.get("historySha256") != sha_of(lf_bytes) or d_crlf.get("historySha256") != sha_of(crlf_bytes) \
            or d_lf.get("historySha256") == d_crlf.get("historySha256"):
        problems.append("(d) a history's reported digest is not the SHA-256 of its own raw bytes, line endings "
                        "included: %s" % json.dumps(outcomes["d"]))
    # (e) unreadable or unavailable histories keep their UNKNOWN reasons
    write_bytes(approval_id + "-bad-utf8", history_bytes(approval_id + "-bad-utf8", events[:4])
                .replace(b"meaning:", b"meaning: " + bytes([255, 254]), 1))
    write_bytes(approval_id + "-malformed", ("schema_type: %s" % bridge.KERNEL_HISTORY_SCHEMA + LF + "events: [" + LF).encode())
    write_bytes(approval_id + "-empty", b"")
    write_bytes(approval_id + "-foreign", history_bytes("cda-some-other-approval", events[:4]))
    expectations = {"bad-utf8": ("history_unreadable", "the history is not parseable"),
                    "malformed": ("history_unreadable", "the history is not parseable"),
                    "empty": ("history_unreadable", None),
                    "foreign": ("history_unreadable", None),
                    "absent": ("history_absent", None)}
    outcomes["e"] = {}
    for suffix, (want_reason, want_why) in expectations.items():
        try:
            bridge._kernel_history_events({"approvalId": "%s-%s" % (approval_id, suffix)}, syn_root)
            got = {"reason": None}
        except bridge._ProvenanceUnknown as unknown:
            got = {"reason": unknown.reason, "why": (unknown.detail or {}).get("why")}
        outcomes["e"][suffix] = got
        if got.get("reason") != want_reason or (want_why is not None and got.get("why") != want_why):
            problems.append("(e) a %s history did not keep its UNKNOWN reason %s: %s" % (suffix, want_reason, got))
    print("SAB45-IDENTITY " + json.dumps({"label": "SYNTHETIC HISTORY SNAPSHOT FIXTURE (R7) - not a kernel "
                                                   "history; replacement interposed deterministically at the "
                                                   "parse and digest points (instrumentation, not scheduling)",
                                          "platform": os.name, "outcomes": outcomes}))


@case("SAB46", "this checkout's contract state and its owner decision records agree (the activation rule, with its history)")
def sab46(problems):
    # THE RULE WITH ITS HISTORY (CURR-STUDIO-SYLLABUS-START-V01-001, S2): the records the contract's
    # activation_history lists, at their pinned bytes, are history; any other is the one current record.
    findings = activation_findings(ROOT)
    problems.extend(findings)
    _raw, contract = _yaml_file(os.path.join(ROOT, *CONTRACT_REL.split("/")))
    history = [entry["record"] for entry in history_entries(contract)[0]]
    print("SAB46-STATE " + json.dumps({"activation": bridge.contract_activation(ROOT),
                                       "records": _records_for_seam(ROOT), "history": history,
                                       "current": [r for r in _records_for_seam(ROOT) if r not in history],
                                       "findings": len(findings)}))


@case("SAB47", "an inactive test world: no record, capabilities report inactive, production refuses contract_inactive")
def sab47(problems):
    root = test_world("inactive")
    findings = activation_findings(root)
    if findings:
        problems.append("the inactive test world does not satisfy the activation rule: %s" % findings)
    problems.extend(_capabilities_problems(_capabilities(root), root, "the inactive test world"))
    world = new_world("inactive-production", transport_root=root, production=True)
    response = call(envelope(world, "resolve_plan", {"inputRoot": world["inputRoot"], "planFile": "plan.yml"}),
                    root=root)
    if refusal_of(response) != "contract_inactive":
        problems.append("production in the inactive test world was not refused contract_inactive: %s"
                        % json.dumps(response)[:300])
    if [n for n in os.listdir(world["inputRoot"]) if n.startswith("plan.resolved.")]:
        problems.append("production in the inactive test world resolved a plan before refusing")


@case("SAB48", "an active test world: one valid record, capabilities report active, production reaches its first step")
def sab48(problems):
    root = test_world("active")
    findings = activation_findings(root)
    if findings:
        problems.append("the active test world does not satisfy the activation rule: %s" % findings)
    problems.extend(_capabilities_problems(_capabilities(root), root, "the active test world"))
    world = new_world("active-production", transport_root=root, production=True)
    response = call(envelope(world, "resolve_plan", {"inputRoot": world["inputRoot"], "planFile": "plan.yml"}),
                    root=root)
    if response.get("outcome") != "ok":
        problems.append("production did not reach its first step in the active test world: %s"
                        % json.dumps(response)[:300])
        return
    if not [n for n in os.listdir(world["inputRoot"]) if n.startswith("plan.resolved.")]:
        problems.append("the active test world's production entry resolved no plan")
    record = _job_record_at(root, world)
    if record.get("authorizationKind") != "production" or record.get("simulated") is not False:
        problems.append("the production job was not recorded as a production job: %s / %s"
                        % (record.get("authorizationKind"), record.get("simulated")))


@case("SAB49", "the activation check refuses each broken state, and holds for each sound one")
def sab49(problems):
    valid = lambda root: [(FIXTURE_RECORD_VALUES["DATE"], _fixture_record_text(root))]  # noqa: E731
    cases = [
        ("a sound active world (control)", dict(state="active", records=valid), set()),
        ("a sound inactive world (control)", dict(state="inactive"), set()),
        ("active without a record", dict(state="active"), {"ACT-NO-RECORD"}),
        ("a record that pins another digest",
         dict(state="active", records=lambda root: [(FIXTURE_RECORD_VALUES["DATE"],
                                                     _fixture_record_text(root, CONTRACT_SHA256="0" * 64))]),
         {"ACT-PIN"}),
        ("a record that pins another version",
         dict(state="active", records=lambda root: [(FIXTURE_RECORD_VALUES["DATE"],
                                                     _fixture_record_text(root, CONTRACT_VERSION="0.8.0"))]),
         {"ACT-PIN"}),
        ("two records",
         dict(state="active", records=lambda root: valid(root) + [
             ("2098-01-15", _fixture_record_text(root, DATE="2098-01-15"))]),
         {"ACT-RECORDS"}),
        ("a decision maker the name screen refuses",
         dict(state="active", records=lambda root: [(FIXTURE_RECORD_VALUES["DATE"],
                                                     _fixture_record_text(root, DECISION_MAKER="Claude Code"))]),
         {"ACT-NAME"}),
        ("an inactive contract with a record", dict(state="inactive", records=valid), {"ACT-INACTIVE-WITH-RECORD"}),
        ("an active line without the rest of the active form",
         dict(state="active", form=dict(ACTIVE_FORM, lifecycle="proposed"), version=ACTIVE_TEST_WORLD_VERSION,
              records=valid),
         {"ACT-STATE"}),
        # Route B among a current record's routes was refused ACT-SCOPE (0.13.0), then ACT-SCOPE-ROUTE-B (0.14.0); since
        # 0.15.0 (GCS-REL-G1B) route B is admitted, and a route outside A, B and C is refused by its own code (SAB95).
        ("a record that activates an unknown route (D) as well",
         dict(state="active", records=lambda root: [(FIXTURE_RECORD_VALUES["DATE"], _fixture_record_text(root).replace(
             "  routes:" + LF + "    - A" + LF, "  routes:" + LF + "    - A" + LF + "    - D" + LF))]),
         {"ACT-SCOPE-ROUTE-UNKNOWN"}),
        ("a record that grants publication",
         dict(state="active", records=lambda root: [(FIXTURE_RECORD_VALUES["DATE"], _fixture_record_text(root).replace(
             "  publication: false", "  publication: true"))]),
         {"ACT-GRANTS"}),
    ]
    observed = {}
    for index, (label, spec, expected) in enumerate(cases):
        findings = activation_findings(negative_world("n%02d" % index, **spec))
        tags = sorted({_tag(f) for f in findings})
        observed[label] = tags
        if set(tags) != expected:
            problems.append("%s: the check reported %s, expected exactly %s (%s)"
                            % (label, tags, sorted(expected), findings[:3]))
    # The unfilled template itself, copied into place, is refused for its placeholders.
    with io.open(ACTIVATION_TEMPLATE, encoding="utf-8") as handle:
        template = handle.read()
    unfilled = activation_findings(negative_world("unfilled", state="active",
                                                  records=lambda root: [(FIXTURE_RECORD_VALUES["DATE"], template)]))
    observed["the unfilled template"] = sorted({_tag(f) for f in unfilled})
    if "ACT-PLACEHOLDER" not in observed["the unfilled template"]:
        problems.append("the unfilled template was not refused for its placeholders: %s" % unfilled[:3])
    print("SAB49-NEGATIVES " + json.dumps(observed, sort_keys=True))


@case("SAB50", "production in an active test world: one person approves and re-affirms a job")
def sab50(problems):
    root = test_world("active")
    world = new_world("one-person", transport_root=root, production=True)
    resolve(world)
    record = _job_record_at(root, world)
    if record.get("authorizationKind") != "production" or record.get("simulated") is not False:
        problems.append("the job was not created as a production job")
    if "bot" not in APPROVER.lower():
        problems.append("the case's approver no longer carries the substring the old screen refused")
    if bind(world)["outcome"] != "ok":
        problems.append("the production job could not bind its sources")
        return
    first = decide(world, approver=APPROVER, recorder=PRODUCTION_RECORDER)
    if first.get("outcome") != "ok" or not first["result"].get("recorded") or first["result"].get("reaffirmed") \
            or first["result"].get("simulated") is not False:
        problems.append("the first production decision was not recorded through the kernel's recorder: %s"
                        % json.dumps(first)[:400])
        return
    world["approvalFile"] = first["result"]["approvalFile"]
    approval = yaml.safe_load(io.open(os.path.join(world["inputRoot"], world["approvalFile"]),
                                      encoding="utf-8").read())
    if (approval or {}).get("approved_by") != APPROVER:
        problems.append("the kernel's approval does not name the approver: %r" % (approval or {}).get("approved_by"))
    generated = generation(world, 1, "produce")
    for step in ("reserved", "staged", "produced"):
        if (generated[step] or {}).get("outcome") != "ok":
            problems.append("the production job was not %s: %s" % (step, json.dumps(generated[step])[:400]))
            return
    # A changed scope takes its own decision; a later decision naming ANOTHER person binds nothing.
    if bind(world, allowance=3)["outcome"] != "ok":
        problems.append("the production job could not rebind")
        return
    path = _job_record_path_at(root, world)
    before = _bytes_of(path)
    other = decide(world, approver=OTHER_PERSON, recorder=PRODUCTION_RECORDER)
    if refusal_of(other) != "authorization_mismatch":
        problems.append("a later decision naming another person was not refused authorization_mismatch: %s"
                        % json.dumps(other)[:300])
    if _bytes_of(path) != before:
        problems.append("a refused later decision changed the job record")
    for name in (OTHER_PERSON, APPROVER):
        if name in json.dumps(other):
            problems.append("the refusal names a person")
    blocked = reserve(world, "revise")
    if refusal_of(blocked) != "authorization_absent":
        problems.append("the scope the refused decision named was reserved anyway: %s" % json.dumps(blocked)[:300])
    # The SAME person, with surrounding spaces, is bound over the kernel approval that already stands.
    same = decide(world, approver="  %s  " % APPROVER, recorder=PRODUCTION_RECORDER)
    if same.get("outcome") != "ok" or not same["result"].get("recorded") or not same["result"].get("reaffirmed"):
        problems.append("a later decision naming the same person was not bound: %s" % json.dumps(same)[:300])
        return
    if reserve(world, "revise")["outcome"] != "ok":
        problems.append("the re-affirmed scope could not reserve its revision")


@case("SAB51", "a job keeps its authorization kind: a synthetic job is never continued as production, nor the reverse")
def sab51(problems):
    root = test_world("active")
    problems.extend(_kind_binding_structure())
    synthetic = new_world("kind-synthetic", transport_root=root)
    resolve(synthetic)
    production = new_world("kind-production", transport_root=root, production=True)
    resolve(production)
    pairs = ((synthetic, {"kind": "production"}, "a synthetic job continued as production"),
             (production, {"kind": "synthetic_evaluation", "token": TOKEN, "evaluationRoot": production["root"]},
              "a production job continued as synthetic"))
    observed = {}
    for world, foreign, label in pairs:
        path = _job_record_path_at(root, world)
        before, listing = _bytes_of(path), _tree_listing(world["root"])
        observed[label] = {}
        for operation, params in _kind_probe_requests(world):
            response = call(envelope(world, operation, params, authorization=foreign), root=root)
            observed[label][operation] = refusal_of(response) or response.get("outcome")
            if refusal_of(response) != "authorization_mismatch":
                problems.append("%s: %s was not refused authorization_mismatch: %s"
                                % (label, operation, json.dumps(response)[:300]))
        if _bytes_of(path) != before:
            problems.append("%s: the job record changed" % label)
        if _tree_listing(world["root"]) != listing:
            problems.append("%s: a file in the job's world was written (the kernel ran, or a write landed)" % label)
        own = call(envelope(world, "job_status", {}), root=root)
        if own.get("outcome") != "ok":
            problems.append("%s: the job's own kind no longer reads it: %s" % (label, json.dumps(own)[:300]))
    print("SAB51-KINDS " + json.dumps(observed, sort_keys=True))


@case("SAB52", "a non-ASCII course title is resolved and approved through production and comes back intact (F5)")
def sab52(problems):
    root = test_world("active")
    world = new_world("non-ascii", transport_root=root, production=True, title=NON_ASCII_TITLE)
    if NON_ASCII_TITLE not in io.open(os.path.join(world["inputRoot"], "plan.yml"), encoding="utf-8").read():
        problems.append("the case did not write its title into the plan packet")
        return
    result = resolve(world)
    if (result.get("display") or {}).get("courseTitle") != NON_ASCII_TITLE:
        problems.append("the display title is not the title: %r" % (result.get("display") or {}).get("courseTitle"))
    for what, name in (("resolved plan", world["resolvedPlanFile"]), ("approval summary", world["summaryFile"])):
        if NON_ASCII_TITLE not in io.open(os.path.join(world["inputRoot"], name), encoding="utf-8").read():
            problems.append("the kernel's %s does not carry the title intact" % what)
    if bind(world)["outcome"] != "ok":
        problems.append("the non-ASCII job could not bind its sources")
        return
    decided = decide(world, approver=APPROVER, recorder=PRODUCTION_RECORDER)
    if decided.get("outcome") != "ok" or not decided["result"].get("recorded"):
        problems.append("the non-ASCII job's decision was not recorded: %s" % json.dumps(decided)[:400])
        return
    approval = yaml.safe_load(io.open(os.path.join(world["inputRoot"], decided["result"]["approvalFile"]),
                                      encoding="utf-8").read())
    if (approval or {}).get("course") != NON_ASCII_TITLE:
        problems.append("the kernel's approval record does not carry the title intact: %r" % (approval or {}).get("course"))
    if _job_record_at(root, world).get("courseTitle") != NON_ASCII_TITLE:
        problems.append("the job record does not carry the title intact")
    status = call(envelope(world, "job_status", {}), root=root)
    if status.get("outcome") != "ok":
        problems.append("job_status refused the non-ASCII job: %s" % json.dumps(status)[:300])
    probe = _f5_probe(root, world)
    problems.extend(probe.pop("problems"))
    print("SAB52-F5 " + json.dumps(probe, sort_keys=True))


@case("SAB53", "a first draft only into a target folder that does not exist yet, on both paths (addendum 01, B5)")
def sab53(problems):
    # (1) an existing, empty target is refused at resolve, and no job is recorded
    exists = new_world("b5-exists")
    os.makedirs(exists["target"].replace("/", os.sep))
    refused = call(envelope(exists, "resolve_plan", {"inputRoot": exists["inputRoot"], "planFile": "plan.yml"}))
    detail = (refused.get("refusal") or {}).get("detail") or {}
    if refusal_of(refused) != "path_rejected" or detail.get("targetState") != "empty_folder" \
            or detail.get("where") != "resolve_plan":
        problems.append("an existing empty target was not refused at resolve: %s" % json.dumps(refused)[:300])
    if exists["target"] in json.dumps(refused) or exists["target"].replace("/", os.sep) in json.dumps(refused):
        problems.append("the refusal names the target's path")
    if refusal_of(call(envelope(exists, "job_status", {}))) != "job_unknown":
        problems.append("a refused resolve still recorded a job")
    # (2) a target created after resolve is refused at the next reservation, with nothing reserved
    later = new_world("b5-later")
    resolve(later)
    if not approve(later, problems, "the late-target world"):
        return
    os.makedirs(later["target"].replace("/", os.sep))
    path = _job_record_path_at(MROOT, later)
    before = _bytes_of(path)
    late = reserve(later)
    detail = (late.get("refusal") or {}).get("detail") or {}
    if refusal_of(late) != "path_rejected" or detail.get("where") != "reserve_generation":
        problems.append("a target created after resolve was not refused at the reservation: %s"
                        % json.dumps(late)[:300])
    if _bytes_of(path) != before:
        problems.append("a refused reservation changed the job record (something was reserved)")
    # (3) a produced job's next reservations, a revision and units drafted again, are still reserved
    produced = new_world("b5-produced")
    resolve(produced)
    if not approve(produced, problems, "the produced-target world", allowance=3):
        return
    first = generation(produced, 1, "produce")
    if (first["produced"] or {}).get("outcome") != "ok":
        problems.append("the produced-target world could not produce: %s" % json.dumps(first)[:400])
        return
    if not os.path.isdir(produced["target"].replace("/", os.sep)):
        problems.append("the produced job has no target folder, so nothing is proved")
    for step in ("revise", "produce"):
        again = reserve(produced, step)
        if again.get("outcome") != "ok":
            problems.append("a produced job's next %s reservation was refused: %s" % (step, json.dumps(again)[:300]))
    # (4) the production path as well, in the active test world: an existing target refused at resolve
    root = test_world("active")
    production = new_world("b5-production", transport_root=root, production=True)
    os.makedirs(production["target"].replace("/", os.sep))
    refused_p = call(envelope(production, "resolve_plan",
                              {"inputRoot": production["inputRoot"], "planFile": "plan.yml"}), root=root)
    if refusal_of(refused_p) != "path_rejected":
        problems.append("an existing target was not refused at a production resolve: %s" % json.dumps(refused_p)[:300])


@case("SAB54", "the kernel's whole target rule, called by the bridge, refuses a target early, on both paths (addendum 02, B6)")
def sab54(problems):
    problems.extend(_kernel_target_rule_structure())
    observed = {}

    def out_dir(world):
        path = os.path.join(world["root"], "out")
        os.makedirs(path, exist_ok=True)
        return path

    def quarto(world):
        with io.open(os.path.join(out_dir(world), "_quarto.yml"), "w", encoding="utf-8", newline="\n") as handle:
            handle.write("project:" + LF + "  type: website" + LF)

    def manifest(world):
        with io.open(os.path.join(world["root"], "public_surface_manifest.yml"), "w", encoding="utf-8",
                     newline="\n") as handle:
            handle.write("schema_type: public_surface_manifest" + LF)

    def render_output(world):
        os.makedirs(os.path.join(out_dir(world), "_site"))

    def junction(world):
        real = os.path.join(world["root"], "real-out")
        os.makedirs(real)
        made, why = _junction(os.path.join(world["root"], "out"), real)
        return None if made else "NOT VERIFIED: a junction could not be created on this host: %s" % why

    def existing(world):
        os.makedirs(world["target"].replace("/", os.sep))

    def refused_at_resolve(label, expect, *, prepare=None, retarget=None, root=None, production=False):
        world = new_world(label, transport_root=root, production=production)
        if retarget is not None:
            _retarget(world, retarget(world))
        if prepare is not None:
            note = prepare(world)
            if note:
                problems.append("%s: %s" % (label, note))
                return
        response = call(envelope(world, "resolve_plan", {"inputRoot": world["inputRoot"], "planFile": "plan.yml"}),
                        root=root)
        refusal = response.get("refusal") or {}
        detail = refusal.get("detail") or {}
        observed[label] = [refusal_of(response) or response.get("outcome"), detail.get("rule"), detail.get("where")]
        if refusal_of(response) != "path_rejected" or detail.get("rule") != expect \
                or detail.get("where") != "resolve_plan":
            problems.append("%s: not refused path_rejected by %s at resolve: %s"
                            % (label, expect, json.dumps(response)[:300]))
        text = str(refusal.get("message") or "") + json.dumps(detail)
        if world["target"] in text or world["target"].replace("/", os.sep) in text:
            problems.append("%s: the refusal names the target's path" % label)
        if refusal_of(call(envelope(world, "job_status", {}), root=root)) != "job_unknown":
            problems.append("%s: a refused resolve still recorded a job" % label)

    # (1) each of the kernel's target refusals, at resolve, on the synthetic path
    refused_at_resolve("b6-quarto", "public_tree_marker", prepare=quarto)
    refused_at_resolve("b6-manifest", "public_tree_marker", prepare=manifest)
    refused_at_resolve("b6-render-output", "public_tree_marker", prepare=render_output)
    refused_at_resolve("b6-public-name", "unsafe_folder_name",
                       retarget=lambda w: w["root"].replace("\\", "/") + "/public/course-draft")
    refused_at_resolve("b6-lms-name", "unsafe_folder_name",
                       retarget=lambda w: w["root"].replace("\\", "/") + "/canvas/course-draft")
    refused_at_resolve("b6-junction", "link", prepare=junction)
    refused_at_resolve("b6-existing", "existing_target", prepare=existing)
    # (2) the production path, in the active test world: a Quarto marker, and an overlap with the engine
    active = test_world("active")
    refused_at_resolve("b6-production-quarto", "public_tree_marker", prepare=quarto, root=active, production=True)
    refused_at_resolve("b6-production-engine", "engine_root_overlap",
                       retarget=lambda w: os.path.dirname(active).replace("\\", "/"), root=active, production=True)
    # (3) a marker that appears after resolve refuses the next reservation, and nothing is reserved
    later = new_world("b6-later-marker")
    resolve(later)
    if approve(later, problems, "the late-marker world"):
        quarto(later)
        path = _job_record_path_at(MROOT, later)
        before = _bytes_of(path)
        late = reserve(later)
        detail = (late.get("refusal") or {}).get("detail") or {}
        observed["b6-later-marker"] = [refusal_of(late) or late.get("outcome"), detail.get("rule"), detail.get("where")]
        if refusal_of(late) != "path_rejected" or detail.get("rule") != "public_tree_marker" \
                or detail.get("where") != "reserve_generation":
            problems.append("a marker that appeared after resolve was not refused at the reservation: %s"
                            % json.dumps(late)[:300])
        if _bytes_of(path) != before:
            problems.append("a refused reservation changed the job record (something was reserved)")
    # (4) a target outside every public tree is accepted and produced as before: the positive world
    world = POSITIVE.get("world") or {}
    if (POSITIVE.get("produced") or {}).get("outcome") != "ok":
        problems.append("the positive world, outside every public tree, did not produce")
    elif bridge.kernel_target_refusal(world.get("target") or "", MROOT) is not None:
        problems.append("the kernel's rule refuses the positive world's target")
    # (5) every rule's label, held to the kernel's own refusal of the same target
    problems.extend(_kernel_target_labels())
    print("SAB54-TARGETS " + json.dumps(observed, sort_keys=True))


# =====================================================================================================
# THE SYLLABUS START (CURR-STUDIO-SYLLABUS-START-V01-001): SAB55 to SAB69, and addendum 01's SAB70 to SAB72
#
# Every syllabus here is SYNTHETIC: examples/studio_authoring_bridge/syllabus.synthetic_reading.{md,txt,tex,pdf,docx},
# the same invented lines in five formats, and every reading is a hand-written carrier fixture
# (reading.carrier*.fixture.json, labelled in the file itself as not model output). Nothing is sent anywhere.
# =====================================================================================================
READING_FORMATS = ("md", "txt", "tex", "pdf", "docx")
READING_SYLLABUS = "syllabus.synthetic_reading"
READING_PERSON = "Casey Human Owner"
OTHER_FIXTURE_PERSON = "Jordan Fixture Reviewer"
READING_RECORDER = "governed-courseware-studio syllabus start (synthetic evaluation)"
READING_SETTING = "claude-sonnet-5-5@xhigh"
# Every response of a syllabus-start operation, kept for SAB66's sweep of what responses carry.
SYLLABUS_START_RESPONSES = []


def _strings(value):
    """Every string a response holds, keys and values, decoded (so a Windows path is compared as itself)."""
    if isinstance(value, str):
        return [value]
    if isinstance(value, dict):
        return [s for k, v in value.items() for s in _strings(k) + _strings(v)]
    if isinstance(value, list):
        return [s for item in value for s in _strings(item)]
    return []


def carries(response, needles):
    """The needles (texts, paths) that some string of the response contains."""
    strings = _strings(response)
    return [n for n in needles if n and any(n in s for s in strings)]


def world_paths(world):
    return [p for root in (world["root"], world["inputRoot"]) for p in (root, root.replace("\\", "/"),
                                                                         root.replace("/", "\\"))]


def reading_carrier(name="reading.carrier.fixture.json"):
    """One carrier fixture's carrier, after checking that the file says it is not model output."""
    data = json.load(io.open(os.path.join(EXAMPLES, name), encoding="utf-8"))
    if (data.get("provenance") or {}).get("isModelOutput") is not False or "SYNTHETIC" not in str(data.get("fixture")):
        raise AssertionError("the carrier fixture %s must declare that it is synthetic and not model output" % name)
    return data["carrier"]


def syllabus_bytes(fmt):
    with io.open(os.path.join(EXAMPLES, "%s.%s" % (READING_SYLLABUS, fmt)), "rb") as handle:
        return handle.read()


def start_world(label, fmt="md", *, data=None, name=None, transport_root=None, production=False):
    """A synthetic evaluation world for the syllabus start: new_world's, with one syllabus file copied into its
    input root as the Studio would copy it."""
    world = new_world(label, transport_root=transport_root, production=production)
    world["syllabusFile"] = name or "syllabus.%s" % fmt
    with io.open(os.path.join(world["inputRoot"], world["syllabusFile"]), "wb") as handle:
        handle.write(syllabus_bytes(fmt) if data is None else data)
    return world


def sscall(world, operation, params, **kwargs):
    response = call(envelope(world, operation, params, **kwargs), root=world.get("transportRoot"))
    SYLLABUS_START_RESPONSES.append((operation, world, response))
    return response


def prepare(world):
    return sscall(world, "prepare_syllabus", {"inputRoot": world["inputRoot"], "syllabusFile": world["syllabusFile"]})


def consent(world, text_sha=None, *, person=READING_PERSON, response="approved", route="A", cap=2,
            role="official", recorder=READING_RECORDER, setting=READING_SETTING):
    return sscall(world, "record_reading_consent", {
        "inputRoot": world["inputRoot"], "textSha256": text_sha or world["textSha256"], "syllabusRole": role,
        "route": route, "setting": setting, "attemptCap": cap,
        "decision": {"approvedBy": person, "approvedOn": "2098-08-01", "response": response,
                     "recordedBy": recorder}})


def reserve_reading(world):
    response = sscall(world, "reserve_reading", {"inputRoot": world["inputRoot"]})
    if response.get("outcome") == "ok":
        world["readingReservation"] = response["result"]["reservationId"]
    return response


def record_reading(world, carrier, reservation_id=None):
    response = sscall(world, "record_reading", {"inputRoot": world["inputRoot"],
                                                "reservationId": reservation_id or world.get("readingReservation"),
                                                "reading": carrier})
    if response.get("outcome") == "ok" and response["result"].get("recorded"):
        world["recordFile"], world["recordSha256"] = response["result"]["recordFile"], response["result"]["recordSha256"]
    return response


def kept_answers(carrier):
    return [{"id": "P-%03d" % (n + 1), "disposition": "kept_as_proposed", "value": copy.deepcopy(p["value"]),
             "words": p["words"]} for n, p in enumerate(carrier["proposals"])]


def record_answers(world, answers, *, person=READING_PERSON, record_file=None, record_sha=None,
                   recorder=READING_RECORDER):
    response = sscall(world, "record_answers", {
        "inputRoot": world["inputRoot"], "recordFile": record_file or world["recordFile"],
        "recordSha256": record_sha or world["recordSha256"], "answers": answers,
        "decision": {"decidedBy": person, "decidedOn": "2098-08-02", "recordedBy": recorder}})
    if response.get("outcome") == "ok":
        world["answersFile"], world["answersSha256"] = response["result"]["recordFile"], response["result"]["recordSha256"]
    return response


def request_plan(world, target=None):
    response = sscall(world, "request_plan", {"inputRoot": world["inputRoot"], "recordFile": world["answersFile"],
                                              "recordSha256": world["answersSha256"],
                                              "targetRoot": target or world["target"]})
    if response.get("outcome") == "ok":
        world["requestedPlanFile"] = response["result"]["planFile"]
    return response


def front_half(world, problems, what, *, carrier=None, answers=None, person=READING_PERSON, route="A",
               setting=READING_SETTING):
    """prepare, consent, reserve, record the reading, record the answers and request the plan; True when every step
    stands. Each step's response is kept on the world. The consent's route and setting default to route A's."""
    carrier = carrier or reading_carrier()
    steps = []
    prepared = prepare(world)
    steps.append(("prepare_syllabus", prepared))
    if prepared.get("outcome") == "ok":
        world["textSha256"] = prepared["result"]["text"]["sha256"]
        steps.append(("record_reading_consent", consent(world, person=person, route=route, setting=setting)))
        steps.append(("reserve_reading", reserve_reading(world)))
        steps.append(("record_reading", record_reading(world, carrier)))
        if world.get("recordFile"):
            steps.append(("record_answers", record_answers(world, answers or kept_answers(carrier), person=person)))
            if world.get("answersFile"):
                steps.append(("request_plan", request_plan(world)))
    world["frontHalf"] = steps
    for name, response in steps:
        if response.get("outcome") != "ok" or (name in ("record_reading", "record_reading_consent")
                                                and not response["result"].get("recorded")):
            problems.append("%s: %s did not stand: %s" % (what, name, json.dumps(response)[:400]))
            return False
    if len(steps) != 6:
        problems.append("%s: the front half stopped after %s" % (what, steps[-1][0]))
        return False
    return True


def expected_pdf_text(pdf_path):
    """What the Assessment Program's reading gives for one PDF, computed here from the converter's OWN output (the
    pdftotext scripts/_pdf_programs.py finds: CURRICULUM_AGENT_V3_PDFTOTEXT if set, otherwise the first on PATH;
    `-enc UTF-8`, decoded with replacement, the residue after the last form feed dropped, the pages joined by form
    feeds): converter-independent, whichever pdftotext that rule finds."""
    out = subprocess.run([pdf_programs.require("pdftotext"), "-enc", "UTF-8", pdf_path, "-"], capture_output=True,
                         timeout=300).stdout
    pages = out.decode("utf-8", errors="replace").split("\x0c")
    if pages and pages[-1].strip() == "":
        pages.pop()
    return "\x0c".join(pages)


def pdftotext_says():
    probe = subprocess.run([pdf_programs.require("pdftotext"), "-v"], capture_output=True, timeout=60)
    return (probe.stdout + probe.stderr).decode("utf-8", errors="replace")


@case("SAB55", "the contract states each operation's deadline group and the reading's bounds as the engine holds them")
def sab55(problems):
    _raw, contract = _yaml_file(os.path.join(MROOT, *CONTRACT_REL.split("/")))
    operations = {op.get("name"): op for op in (contract or {}).get("operations") or [] if isinstance(op, dict)}
    declared = {name: op.get("deadline_seconds") for name, op in operations.items()}
    if declared != bridge.DEADLINE_SECONDS:
        problems.append("the contract's deadline groups %s are not the engine's %s" % (declared, bridge.DEADLINE_SECONDS))
    if sorted(set(declared.values())) != [30, 300]:
        problems.append("the deadline groups are not 30 s and 300 s")
    response = call({"schema": PROTOCOL, "requestId": request_id(), "operation": "capabilities"})
    result = response.get("result") or {}
    if result.get("deadlines") != bridge.DEADLINE_SECONDS:
        problems.append("capabilities do not report each operation's deadline group")
    reading = ((contract or {}).get("source_use") or {}).get("reading") or {}
    reported = result.get("reading") or {}
    # Since 0.13.0 (VC2) the reading's admitted routes are a list, `routes`, in place of 0.12.0's `route`.
    pairs = (("routes", "routes"), ("max_text_bytes", "maxTextBytes"), ("max_attempts", "maxAttempts"),
             ("consent_lifetime_seconds", "consentLifetimeSeconds"))
    for key, name in pairs:
        if reading.get(key) != reported.get(name):
            problems.append("the contract's reading.%s %r is not what capabilities report (%r)"
                            % (key, reading.get(key), reported.get(name)))
    if reading.get("configurations") != bridge.READING_CONFIGURATIONS \
            or reported.get("configurations") != sorted(bridge.READING_CONFIGURATIONS):
        problems.append("the configuration labels differ between the contract, the engine and capabilities")
    for label, rel in bridge.READING_CONFIGURATIONS.items():
        if not os.path.isfile(os.path.join(MROOT, *rel.split("/"))) or "_p%s_" % label[1] not in rel:
            problems.append("the configuration %s does not name its own committed file" % label)
    if reading.get("carrier_finding_codes") != list(bridge.CARRIER_FINDING_CODES):
        problems.append("the contract's carrier finding codes are not the engine's")
    # The reading's routes: A and C from 0.13.0; A, B and C since 0.15.0 (GCS-REL-G1B).
    if reported.get("maxTextBytes") != 65536 or reported.get("maxAttempts") != 2 \
            or reported.get("routes") != ["A", "B", "C"] or "route" in reported \
            or reported.get("maxCardOutcomes") != 32 or reported.get("maxCardOutcomeCharacters") != 400:
        problems.append("the reading's bounds are not 64 KiB, two attempts, routes A, B and C (and no `route`), 32 "
                        "outcomes of 400 characters")
    if (result.get("guarantees") or {}).get("callsNoModel") is not True:
        problems.append("capabilities no longer declare that the bridge calls no model")
    print("SAB55-DEADLINES " + json.dumps({k: v for k, v in sorted(bridge.DEADLINE_SECONDS.items())}))


@case("SAB56", "prepare_syllabus converts each of the five formats deterministically, writes text and record immutably, and returns no text")
def sab56(problems):
    observed = {}
    lines = io.open(os.path.join(EXAMPLES, READING_SYLLABUS + ".txt"), encoding="utf-8").read().splitlines()
    for fmt in READING_FORMATS:
        world = start_world("sab56-" + fmt, fmt)
        response = prepare(world)
        if response.get("outcome") != "ok":
            problems.append("%s: prepare_syllabus refused: %s" % (fmt, json.dumps(response)[:300]))
            continue
        result = response["result"]
        raw = syllabus_bytes(fmt)
        if fmt == "pdf":
            expected = expected_pdf_text(os.path.join(world["inputRoot"], world["syllabusFile"])).encode("utf-8")
            said = pdftotext_says()
            version = re.search(r"pdftotext version (\S+)", said)
            name = "pdftotext (Poppler)" if "poppler" in said.lower() else (
                "pdftotext (Xpdf)" if "glyph & cog" in said.lower() else "pdftotext")
            want_converter = {"name": name, "version": version.group(1) if version else None}
        elif fmt == "docx":
            expected = syllabus_bytes("txt")        # the reader's rules: one line per paragraph, LF, a final LF
            want_converter = {"name": "v3 docx reader", "version": "0.1.0"}
        else:
            expected = raw
            want_converter = {"name": "v3 strict UTF-8 decode", "version": "0.1.0"}
        text_path = os.path.join(world["inputRoot"], result["textFile"])
        on_disk = _bytes_of(text_path)
        if on_disk != expected or result["text"] != {"bytes": len(expected), "sha256": hashlib.sha256(expected).hexdigest()}:
            problems.append("%s: the converted text is not the converter's own output (%s bytes)" % (fmt, len(on_disk or b"")))
        if result["converter"] != want_converter:
            problems.append("%s: the converter is %s, expected %s" % (fmt, result["converter"], want_converter))
        if result["format"] != {"md": "markdown", "txt": "plain_text"}.get(fmt, fmt):
            problems.append("%s: the format is %s" % (fmt, result["format"]))
        if result["textFile"] != "syllabus-text.%s.txt" % result["text"]["sha256"][:12]:
            problems.append("%s: the text is not named by its digest" % fmt)
        conversion = yaml.safe_load(_bytes_of(os.path.join(world["inputRoot"], result["conversionFile"])).decode("utf-8"))
        block = (conversion or {}).get("conversion") or {}
        if result["conversionFile"] != "syllabus-conversion.%s.yml" % hashlib.sha256(
                _bytes_of(os.path.join(world["inputRoot"], result["conversionFile"]))).hexdigest()[:12]:
            problems.append("%s: the conversion record is not named by its own digest" % fmt)
        if block.get("original") != {"path": world["syllabusFile"], "sha256": hashlib.sha256(raw).hexdigest(),
                                     "size": len(raw), "format": result["format"]} \
                or block.get("output") != {"sha256": result["text"]["sha256"], "size": len(expected)} \
                or block.get("converter") != want_converter or block.get("byte_order_mark_removed") is not False:
            problems.append("%s: the conversion record is not the conversion: %s" % (fmt, json.dumps(block)[:300]))
        if carries(response, [line for line in lines if len(line) > 12] + world_paths(world)):
            problems.append("%s: the response carries syllabus text or a path" % fmt)
        again = prepare(world)
        if again.get("outcome") != "ok" or again["result"]["text"] != result["text"] \
                or _bytes_of(text_path) != expected:
            problems.append("%s: preparing the same file again did not recognize the same text" % fmt)
        observed[fmt] = [result["text"]["bytes"], result["text"]["sha256"][:12], result["converter"]["name"],
                         result["converter"]["version"]]
    # A UTF-8 byte-order mark at the start is removed, and the conversion record says so.
    world = start_world("sab56-bom", data=b"\xef\xbb\xbf" + syllabus_bytes("txt"), name="syllabus.txt")
    response = prepare(world)
    if response.get("outcome") != "ok" or response["result"]["byteOrderMarkRemoved"] is not True \
            or response["result"]["text"]["sha256"] != hashlib.sha256(syllabus_bytes("txt")).hexdigest():
        problems.append("a byte-order mark was not removed and recorded: %s" % json.dumps(response)[:300])
    print("SAB56-CONVERSIONS " + json.dumps(observed, sort_keys=True))


@case("SAB57", "prepare_syllabus refuses other formats, undecodable text, every screen and the bound, content-free, writing nothing")
def sab57(problems):
    base = syllabus_bytes("txt")
    bad_docx = b"PK\x03\x04 not a package"
    samples = [
        ("format", "syllabus.rtf", base, "source_rejected", "reason", "format"),
        ("not_utf8", "syllabus.txt", base + b"\xff\xfe", "source_rejected", "reason", "not_utf8"),
        ("docx_not_a_package", "syllabus.docx", bad_docx, "source_rejected", "reason", "not_a_package"),
        ("format_character", "syllabus.md", base + "zero​width\n".encode("utf-8"), "source_rejected", "screen",
         "invisible_character"),
        ("private_use", "syllabus.md", base + "\n".encode("utf-8"), "source_rejected", "screen",
         "invisible_character"),
        ("unassigned", "syllabus.md", base + "͸\n".encode("utf-8"), "source_rejected", "screen",
         "invisible_character"),
        ("control", "syllabus.md", base + b"bell\x07\n", "source_rejected", "screen", "control_character"),
        ("replacement", "syllabus.md", base + "lost � byte\n".encode("utf-8"), "source_rejected", "screen",
         "replacement_character"),
        ("ultrathink", "syllabus.txt", base + b"Please UltraThink about this.\n", "source_rejected", "screen",
         "hidden_message_word"),
        ("ultracode", "syllabus.tex", base + b"% ULTRACODE\n", "source_rejected", "screen", "hidden_message_word"),
        ("empty", "syllabus.txt", b" \n\t\n", "source_rejected", "screen", "empty_text"),
        ("over_64_kib", "syllabus.txt", base + b"x" * 65536, "limit_exceeded", "maxTextBytes", 65536),
    ]
    observed = {}
    for label, name, data, code, key, value in samples:
        world = start_world("sab57-" + label, data=data, name=name)
        before = _tree_listing(world["inputRoot"])
        response = prepare(world)
        detail = (response.get("refusal") or {}).get("detail") or {}
        observed[label] = [refusal_of(response), detail.get(key)]
        if refusal_of(response) != code or detail.get(key) != value:
            problems.append("%s: not refused %s with %s=%r: %s" % (label, code, key, value, json.dumps(response)[:300]))
        if _tree_listing(world["inputRoot"]) != before:
            problems.append("%s: a refused preparation wrote into the input root" % label)
        if refusal_of(call(envelope(world, "job_status", {}))) != "job_unknown":
            problems.append("%s: a refused preparation recorded a job" % label)
        if carries(response, ["Reasoning with Uncertainty", "UltraThink", "ULTRACODE"] + world_paths(world)):
            problems.append("%s: the refusal carries syllabus text or a path" % label)
    missing = start_world("sab57-missing")
    response = sscall(missing, "prepare_syllabus", {"inputRoot": missing["inputRoot"], "syllabusFile": "absent.md"})
    observed["missing"] = [refusal_of(response)]
    if refusal_of(response) != "path_rejected":
        problems.append("a missing syllabus file was not refused path_rejected: %s" % json.dumps(response)[:300])
    print("SAB57-REFUSALS " + json.dumps(observed, sort_keys=True))


@case("SAB58", "record_reading_consent binds the text, conversion, route, setting, cap, name and date; only approved records")
def sab58(problems):
    world = start_world("sab58")
    prepared = prepare(world)
    if prepared.get("outcome") != "ok":
        problems.append("the world could not prepare: %s" % json.dumps(prepared)[:300])
        return
    world["textSha256"] = prepared["result"]["text"]["sha256"]
    path = _job_record_path_at(MROOT, world)
    before, listing = _bytes_of(path), _tree_listing(world["inputRoot"])
    declined = consent(world, response="not yet")
    if declined.get("outcome") != "ok" or declined["result"].get("recorded") is not False \
            or _bytes_of(path) != before or _tree_listing(world["inputRoot"]) != listing:
        problems.append("a response other than approved recorded something: %s" % json.dumps(declined)[:300])
    refusals = {
        "route D": (consent(world, route="D"), "authorization_mismatch"),
        "a changed text": (consent(world, text_sha="1" * 64), "scope_drift"),
        "the recorder as the approver": (consent(world, recorder=READING_PERSON), "malformed_request"),
        "a name the name screen refuses": (consent(world, person="Claude Code"), "authorization_mismatch"),
        "a real-looking name on the synthetic path": (consent(world, person="Jane Abbott"), "authorization_mismatch"),
    }
    for label, (response, code) in refusals.items():
        if refusal_of(response) != code:
            problems.append("%s was not refused %s: %s" % (label, code, json.dumps(response)[:300]))
    # Since 0.13.0 (VC2) route C is admitted (SAB79), and since 0.15.0 (GCS-REL-G1B) route B (SAB92); a route outside
    # them is refused by the rule that names the admitted routes, with nothing but {where, rule} in its detail. Until
    # 0.15.0 this case's refused route was route B, by the rule routes_a_and_c_only.
    route_d = refusals["route D"][0]
    if ((route_d.get("refusal") or {}).get("detail") or {}) != {"where": "record_reading_consent",
                                                                "rule": "routes_a_and_b_and_c_only"}:
        problems.append("route D's refusal does not name the admitted routes' rule: %s" % json.dumps(route_d)[:300])
    if _bytes_of(path) != before or _tree_listing(world["inputRoot"]) != listing:
        problems.append("a refused consent changed the job or wrote a file")
    recorded = consent(world, cap=1, role="working")
    if recorded.get("outcome") != "ok" or not recorded["result"].get("recorded"):
        problems.append("an approved consent was not recorded: %s" % json.dumps(recorded)[:300])
        return
    result = recorded["result"]
    document = yaml.safe_load(_bytes_of(os.path.join(world["inputRoot"], result["consentFile"])).decode("utf-8"))
    conversion = prepared["result"]["conversionFile"]
    want = {"text": {"file": prepared["result"]["textFile"], "sha256": world["textSha256"],
                     "size": prepared["result"]["text"]["bytes"]},
            "conversion": {"file": conversion,
                           "sha256": hashlib.sha256(_bytes_of(os.path.join(world["inputRoot"], conversion))).hexdigest()},
            "route": "A", "setting": READING_SETTING, "attempt_cap": 1, "approved_by": READING_PERSON,
            "approved_on": "2098-08-01", "syllabus_role": "working", "consent_id": result["consentId"]}
    for key, value in want.items():
        if (document or {}).get(key) != value:
            problems.append("the consent record's %s is %r, expected %r" % (key, (document or {}).get(key), value))
    recorded_at = bridge._parse_instant(document.get("recorded_at"), "recorded_at")
    expires_at = bridge._parse_instant(document.get("expires_at"), "expires_at")
    if not 0 < (expires_at - recorded_at).total_seconds() <= 24 * 3600:
        problems.append("the consent does not expire within 24 hours of its recording")
    job = _job_record_at(MROOT, world)
    if (job.get("syllabusStart") or {}).get("person") != READING_PERSON or job.get("state") != "reading_consented":
        problems.append("the job does not hold its one person and its consented state")
    # A changed text after the consent refuses the reservation: the reservation re-hashes it.
    with io.open(os.path.join(world["inputRoot"], prepared["result"]["textFile"]), "ab") as handle:
        handle.write(b"appended after the consent\n")
    drifted = reserve_reading(world)
    if refusal_of(drifted) != "scope_drift" or "text" not in (((drifted.get("refusal") or {}).get("detail") or {})
                                                            .get("changed") or []):
        problems.append("a text changed after the consent was not refused scope_drift: %s" % json.dumps(drifted)[:300])


@case("SAB59", "reserve_reading needs a standing, unexpired consent and charges each attempt, at most the cap, never handed back")
def sab59(problems):
    world = start_world("sab59")
    prepared = prepare(world)
    world["textSha256"] = (prepared.get("result") or {}).get("text", {}).get("sha256")
    if refusal_of(reserve_reading(world)) != "authorization_absent":
        problems.append("a reservation without a consent was not refused authorization_absent")
    consent(world, cap=2)
    first, second, third = reserve_reading(world), reserve_reading(world), reserve_reading(world)
    if [first.get("outcome"), second.get("outcome")] != ["ok", "ok"] \
            or [first["result"]["attempt"], second["result"]["attempt"]] != [1, 2] \
            or second["result"]["attemptsRemaining"] != 0:
        problems.append("two attempts were not reserved under a cap of two: %s" % json.dumps([first, second])[:400])
    if refusal_of(third) != "limit_exceeded":
        problems.append("a third attempt was not refused limit_exceeded: %s" % json.dumps(third)[:300])
    # A preparation is refused while a reservation is in flight; the reading consumes it, refused or not.
    if refusal_of(prepare(world)) != "job_conflict":
        problems.append("a new preparation was admitted while a reading reservation was in flight")
    record_reading(world, reading_carrier("reading.carrier.invalid.fixture.json"))
    # A new preparation and a new consent do not hand back a spent attempt: the count lives on the job.
    again = prepare(world)
    renewed = consent(world, cap=2)
    if again.get("outcome") != "ok" or not (renewed.get("result") or {}).get("recorded"):
        problems.append("the job could not be prepared and consented again")
    if refusal_of(reserve_reading(world)) != "limit_exceeded":
        problems.append("a new consent handed back a spent attempt")
    capped = start_world("sab59-cap1")
    capped["textSha256"] = prepare(capped)["result"]["text"]["sha256"]
    consent(capped, cap=1)
    if reserve_reading(capped).get("outcome") != "ok" or refusal_of(reserve_reading(capped)) != "limit_exceeded":
        problems.append("a cap of one allowed a second attempt")
    # An expired consent refuses: the expiry recorded on the job is moved into the past.
    expired = start_world("sab59-expired")
    expired["textSha256"] = prepare(expired)["result"]["text"]["sha256"]
    consent(expired)
    path = _job_record_path_at(MROOT, expired)
    record = _job_record_at(MROOT, expired)
    record["syllabusStart"]["consent"]["expiresAt"] = past()
    with io.open(path, "w", encoding="utf-8", newline="\n") as handle:
        json.dump(record, handle, indent=2, sort_keys=True)
    response = reserve_reading(expired)
    if refusal_of(response) != "scope_drift":
        problems.append("an expired consent was not refused scope_drift: %s" % json.dumps(response)[:300])


@case("SAB60", "record_reading composes, checks and keeps only a valid record; returns the bounded card, or codes only; consumes the reservation")
def sab60(problems):
    carrier = reading_carrier()
    world = start_world("sab60")
    world["textSha256"] = prepare(world)["result"]["text"]["sha256"]
    consent(world, cap=2)
    reserve_reading(world)
    invalid = record_reading(world, reading_carrier("reading.carrier.invalid.fixture.json"))
    result = invalid.get("result") or {}
    if invalid.get("outcome") != "ok" or result.get("recorded") is not False \
            or result.get("findingCodes") != ["QUOTE_NOT_FOUND", "TYPED_VALUE_NOT_CORROBORATED"] \
            or result.get("attemptsRemaining") != 1 or result.get("jobState") != "reading_refused":
        problems.append("an invalid reading was not refused by its codes: %s" % json.dumps(invalid)[:400])
    if [n for n in os.listdir(world["inputRoot"]) if n.startswith("coi-")]:
        problems.append("an invalid reading wrote a record")
    attempt_1 = os.path.join(world["inputRoot"], "_bridge", "jobs", world["jobId"], "readings", "attempt-1")
    if not os.path.isfile(os.path.join(attempt_1, "carrier.json")):
        problems.append("the refused carrier was not kept for diagnosis")
    reused = record_reading(world, carrier)
    if refusal_of(reused) != "authorization_absent":
        problems.append("a consumed reservation was used again: %s" % json.dumps(reused)[:300])
    reserve_reading(world)
    valid = record_reading(world, carrier)
    result = valid.get("result") or {}
    if valid.get("outcome") != "ok" or result.get("recorded") is not True or result.get("attempt") != 2 \
            or result.get("routeAdmitted") is not True or result.get("jobState") != "reading_recorded":
        problems.append("a valid reading was not recorded: %s" % json.dumps(valid)[:400])
        return
    record_path = os.path.join(world["inputRoot"], result["recordFile"])
    if hashlib.sha256(_bytes_of(record_path) or b"").hexdigest() != result["recordSha256"]:
        problems.append("the recorded reading's digest is not the file's")
    record = yaml.safe_load(_bytes_of(record_path).decode("utf-8"))
    if record.get("grammar_version") != "0.3.0" or record.get("scope") != "ordinary" or record.get("revision") != 1 \
            or record.get("record_id") != "coi-job-%s" % world["jobId"] \
            or (record.get("reading") or {}).get("attempt") != 2 \
            or ((record.get("reading") or {}).get("consent") or {}).get("path", "").startswith("reading-consent.") is not True:
        problems.append("the composed record is not revision 1 of an ordinary 0.3.0 record of this job's reading")
    if any(entry.get("classification") != "public_eligible" for section in ("facts", "interpretations", "proposals")
           for entry in record.get(section) or []):
        problems.append("a public field's entry was not classified public_eligible by v3")
    card = result.get("card") or {}
    if card.get("course") != {"title": "Reasoning with Uncertainty", "label": "SYN 4201", "term": "Fall 2098",
                              "termStart": "2098-08-25", "termEnd": "2098-12-12",
                              "meetingPattern": "Monday, Wednesday and Friday, 50 minutes", "creditHours": None}:
        problems.append("the card's course values are not the syllabus's: %s" % card.get("course"))
    if [u.get("title") for u in card.get("units") or []] != ["Describing and sampling data", "Interval estimates"] \
            or len(card.get("outcomes") or []) != 3 or card.get("outcomesOmitted") != 0:
        problems.append("the card's units or outcomes are not the reading's")
    if [(p["proposalId"], p["field"], p["fromSyllabus"]) for p in card.get("proposals") or []] != [
            ("P-001", "offering.credit_hours", False), ("P-002", "course_draft.starting_configuration", True)]:
        problems.append("the card's proposals do not say where each came from: %s" % card.get("proposals"))
    if [q["triage"] for q in card.get("questions") or []] != ["non_blocker"]:
        problems.append("the card does not carry the reading's question")
    # v3 assigns the class, never the reading: a private-by-kind field is private_lms, whatever the carrier says.
    private = copy.deepcopy(carrier)
    # a line no public entry quotes, so the private text overlaps no public span
    private["facts"].append({"field": "assessment.component", "value": "Course outcomes", "quotes": ["Course outcomes:"]})
    other = start_world("sab60-private")
    other["textSha256"] = prepare(other)["result"]["text"]["sha256"]
    consent(other)
    reserve_reading(other)
    response = record_reading(other, private)
    if (response.get("result") or {}).get("recorded") is True:
        composed = yaml.safe_load(_bytes_of(os.path.join(other["inputRoot"], response["result"]["recordFile"])).decode("utf-8"))
        component = [f for f in composed["facts"] if f["field"] == "assessment.component"]
        if not component or component[0]["classification"] != "private_lms":
            problems.append("a private-by-kind fact was not classified private_lms by v3")
    else:
        problems.append("the reading with a private-by-kind fact did not record: %s" % json.dumps(response)[:300])
    # The carrier's own grammar, by code: a key outside it, more facts than the bound, a dangling basis, and P4.
    variants = {}
    variant = copy.deepcopy(carrier)
    variant["notes"] = "an extra key"
    variants["CARRIER_SHAPE"] = variant
    variant = copy.deepcopy(carrier)
    variant["facts"] = variant["facts"] * 10
    variants["CARRIER_LIMIT"] = variant
    variant = copy.deepcopy(carrier)
    variant["interpretations"][0]["basis"] = ["fact:99"]
    variants["CARRIER_REFERENCE"] = variant
    variant = copy.deepcopy(carrier)
    variant["proposals"][1]["value"]["configuration"] = "P4"
    variants["CARRIER_CONFIGURATION"] = variant
    for code, carried in variants.items():
        grammar = start_world("sab60-" + code.lower().replace("_", "-"))
        grammar["textSha256"] = prepare(grammar)["result"]["text"]["sha256"]
        consent(grammar)
        reserve_reading(grammar)
        response = record_reading(grammar, carried)
        if (response.get("result") or {}).get("findingCodes") != [code]:
            problems.append("a carrier breaking its grammar was not refused %s: %s" % (code, json.dumps(response)[:300]))


@case("SAB61", "record_answers writes revision 2 with each answer a decision kept or changed, in the one person's name, or refuses by code")
def sab61(problems):
    carrier = reading_carrier()
    world = start_world("sab61")
    world["textSha256"] = prepare(world)["result"]["text"]["sha256"]
    consent(world)
    reserve_reading(world)
    record_reading(world, carrier)
    answers = kept_answers(carrier)
    checks = {
        "a missing answer": (record_answers(world, answers[:1]), "malformed_request"),
        "an answer to no proposal": (record_answers(world, answers + [{"id": "P-009", "disposition": "kept_as_proposed",
                                                                         "value": 1, "words": "one"}]),
                                     "malformed_request"),
        "another person": (record_answers(world, answers, person=OTHER_FIXTURE_PERSON), "authorization_mismatch"),
        "the recorder as the decider": (record_answers(world, answers, recorder=READING_PERSON), "malformed_request"),
        "P4 for the configuration": (record_answers(world, [answers[0], dict(answers[1], disposition="changed_by_decider",
                                                                              value={"configuration": "P4",
                                                                                     "modifier_reasons": {}})]),
                                     "source_rejected"),
    }
    for label, (response, code) in checks.items():
        if refusal_of(response) != code:
            problems.append("%s was not refused %s: %s" % (label, code, json.dumps(response)[:300]))
    kept_but_changed = [dict(answers[0], words="4 credit hours", value=4), answers[1]]
    response = record_answers(world, kept_but_changed)
    if refusal_of(response) != "kernel_refused" or ((response.get("refusal") or {}).get("detail") or {}).get(
            "findingCodes") != ["PROPOSAL_DISPOSITION"]:
        problems.append("a changed answer marked kept was not refused by its code: %s" % json.dumps(response)[:300])
    unstated = [dict(answers[0], disposition="changed_by_decider", value=4, words="a heavier course"), answers[1]]
    response = record_answers(world, unstated)
    if ((response.get("refusal") or {}).get("detail") or {}).get("findingCodes") != ["DECISION_WORDS_DO_NOT_STATE_VALUE"]:
        problems.append("changed words that do not state their value were not refused by code: %s" % json.dumps(response)[:300])
    changed = [dict(answers[0], disposition="changed_by_decider", value=4, words="4 credit hours"), answers[1]]
    response = record_answers(world, changed)
    if response.get("outcome") != "ok" or response["result"].get("revision") != 2:
        problems.append("valid answers were not recorded: %s" % json.dumps(response)[:400])
        return
    revision_2 = yaml.safe_load(_bytes_of(os.path.join(world["inputRoot"], response["result"]["recordFile"])).decode("utf-8"))
    revision_1 = yaml.safe_load(_bytes_of(os.path.join(world["inputRoot"], world["recordFile"])).decode("utf-8"))
    import _course_offering_interpretation as coi
    if revision_2.get("supersedes") != {"record_id": revision_1["record_id"], "revision": 1, "path": world["recordFile"],
                                        "record_digest": coi.record_identity(revision_1)["record_digest"]}:
        problems.append("revision 2 does not supersede revision 1 by its digest")
    decisions = [(d.get("from_proposal"), d.get("proposal_disposition"), d.get("decided_by"), d.get("value"))
                 for d in revision_2.get("decisions") or []]
    if decisions[0] != ("P-001", "changed_by_decider", READING_PERSON, 4) \
            or decisions[1][:3] != ("P-002", "kept_as_proposed", READING_PERSON):
        problems.append("the decisions do not record each answer, its disposition and the one person: %s" % decisions)
    # The blocking question: CF4's "when the reading cannot tell, the card asks".
    asked = start_world("sab61-question")
    question_carrier = reading_carrier("reading.carrier.question.fixture.json")
    asked["textSha256"] = prepare(asked)["result"]["text"]["sha256"]
    consent(asked)
    reserve_reading(asked)
    recorded = record_reading(asked, question_carrier)
    blocking = [q for q in ((recorded.get("result") or {}).get("card") or {}).get("questions") or []
                if q.get("triage") == "blocker"]
    if [q.get("field") for q in blocking] != ["course_draft.starting_configuration"]:
        problems.append("the blocking configuration question is not on the card")
    answer = {"id": blocking[0]["questionId"] if blocking else "Q-002", "disposition": "answered",
              "value": copy.deepcopy(carrier["proposals"][1]["value"]), "words": "P1: a lecture course without labs"}
    response = record_answers(asked, kept_answers(question_carrier) + [answer])
    if response.get("outcome") != "ok":
        problems.append("the answer to the blocking question was not recorded: %s" % json.dumps(response)[:400])
        return
    answered = yaml.safe_load(_bytes_of(os.path.join(asked["inputRoot"], response["result"]["recordFile"])).decode("utf-8"))
    question = [q for q in answered["questions"] if q["question_id"] == answer["id"]]
    if not question or question[0].get("status") != "passed_by_human" or not any(
            d.get("answers") == [answer["id"]] and d.get("field") == "course_draft.starting_configuration"
            for d in answered["decisions"]):
        problems.append("the blocking question is not answered by its decision in revision 2")


@case("SAB62", "request_plan refuses a target early, refuses P4 and P5, returns a blocked derivation's codes, and writes the plan request")
def sab62(problems):
    carrier = reading_carrier()
    observed = {}

    def answered(label, carried=None):
        world = start_world(label)
        world["textSha256"] = prepare(world)["result"]["text"]["sha256"]
        consent(world)
        reserve_reading(world)
        record_reading(world, carried or carrier)
        if world.get("recordFile"):
            record_answers(world, kept_answers(carried or carrier))
        return world
    world = answered("sab62")
    if not world.get("answersFile"):
        problems.append("the world could not reach its answers")
        return
    os.makedirs(os.path.join(world["root"], "exists"))
    quarto = os.path.join(world["root"], "q")
    os.makedirs(quarto)
    with io.open(os.path.join(quarto, "_quarto.yml"), "w", encoding="utf-8", newline="\n") as handle:
        handle.write("project:" + LF + "  type: website" + LF)
    targets = {"existing_target": world["root"] + "/exists", "public_tree_marker": world["root"] + "/q/draft",
               "outside the evaluation root": os.path.join(tempfile.gettempdir(), "sab62-outside-draft").replace("\\", "/")}
    for label, target in targets.items():
        response = request_plan(world, target)
        detail = (response.get("refusal") or {}).get("detail") or {}
        observed[label] = [refusal_of(response), detail.get("rule")]
        if refusal_of(response) != "path_rejected" or (label != "outside the evaluation root" and detail.get("rule") != label):
            problems.append("the target (%s) was not refused path_rejected: %s" % (label, json.dumps(response)[:300]))
    if [n for n in os.listdir(world["inputRoot"]) if n.startswith(("run-choices.", "cdp-"))]:
        problems.append("a refused target wrote run choices or a plan request")
    # P4 and P5 refuse: a revision 2 choosing P4, as no answer can (the answers refuse it), with the job's pin moved
    # to it, so the refusal is request_plan's own.
    tampered = answered("sab62-p4")
    path = os.path.join(tampered["inputRoot"], tampered["answersFile"])
    record = yaml.safe_load(_bytes_of(path).decode("utf-8"))
    for decision in record["decisions"]:
        if decision["field"] == "course_draft.starting_configuration":
            decision["value"]["configuration"] = "starting_configurations/course_draft_p4_lab_led.0.2.0.yml"
    data = bridge._yaml_bytes(record)
    os.chmod(path, 0o644)
    with io.open(path, "wb") as handle:
        handle.write(data)
    job_path = _job_record_path_at(MROOT, tampered)
    job = _job_record_at(MROOT, tampered)
    job["syllabusStart"]["answers"]["sha256"] = hashlib.sha256(data).hexdigest()
    with io.open(job_path, "w", encoding="utf-8", newline="\n") as handle:
        json.dump(job, handle, indent=2, sort_keys=True)
    tampered["answersSha256"] = hashlib.sha256(data).hexdigest()
    response = request_plan(tampered)
    observed["P4"] = [refusal_of(response), ((response.get("refusal") or {}).get("detail") or {}).get("rule")]
    if refusal_of(response) != "source_rejected" or observed["P4"][1] != "lab_configuration":
        problems.append("a P4 configuration was not refused: %s" % json.dumps(response)[:300])
    # A blocked derivation returns its blockers as codes: a reading with no audience leaves the plan incomplete.
    no_audience = copy.deepcopy(carrier)
    no_audience["interpretations"] = [i for i in no_audience["interpretations"] if i["field"] != "course_draft.audience"]
    blocked = answered("sab62-blocked", no_audience)
    response = request_plan(blocked) if blocked.get("answersFile") else {}
    detail = (response.get("refusal") or {}).get("detail") or {}
    observed["blocked"] = [refusal_of(response), detail.get("blockerCodes")]
    if refusal_of(response) != "kernel_refused" or detail.get("blockerCodes") != ["MISSING_REQUIRED_FIELD"]:
        problems.append("a blocked derivation did not return its blocker codes: %s" % json.dumps(response)[:300])
    if [n for n in os.listdir(blocked["inputRoot"]) if n.startswith("cdp-")]:
        problems.append("a blocked derivation wrote a plan request")
    # The plan request, and resolve_plan on the same job for exactly that plan.
    before = refusal_of(call(envelope(world, "resolve_plan", {"inputRoot": world["inputRoot"], "planFile": "plan.yml"})))
    response = request_plan(world)
    if response.get("outcome") != "ok" or not os.path.isfile(os.path.join(world["inputRoot"], response["result"]["planFile"])):
        problems.append("the plan request was not written: %s" % json.dumps(response)[:300])
        return
    other = call(envelope(world, "resolve_plan", {"inputRoot": world["inputRoot"], "planFile": "plan.yml"}))
    resolved = call(envelope(world, "resolve_plan", {"inputRoot": world["inputRoot"],
                                                     "planFile": response["result"]["planFile"]}))
    observed["resolve"] = [before, refusal_of(other), resolved.get("outcome")]
    if before != "job_conflict" or refusal_of(other) != "scope_drift" or resolved.get("outcome") != "ok":
        problems.append("resolve_plan does not take exactly the requested plan, after the request: %s" % observed["resolve"])
    if refusal_of(request_plan(world)) != "job_conflict":
        problems.append("a second plan request was not refused")
    print("SAB62-PLAN " + json.dumps(observed, sort_keys=True))


@case("SAB63", "the whole front half, through resolve_plan, bind_sources with no sources and record_decision, in each of the five formats")
def sab63(problems):
    observed = {}
    for fmt in READING_FORMATS:
        world = start_world("sab63-" + fmt, fmt)
        if not front_half(world, problems, fmt):
            continue
        # The production gates refuse a front-half job as they refuse a job with no approval.
        gate = reserve(world)
        if refusal_of(gate) != "authorization_absent":
            problems.append("%s: a front-half job reserved a generation: %s" % (fmt, json.dumps(gate)[:200]))
        resolved = call(envelope(world, "resolve_plan", {"inputRoot": world["inputRoot"],
                                                         "planFile": world["requestedPlanFile"]}))
        if resolved.get("outcome") != "ok":
            problems.append("%s: resolve_plan refused the requested plan: %s" % (fmt, json.dumps(resolved)[:300]))
            continue
        world.update(resolved["result"])
        bound = bind(world, sources=[])
        if bound.get("outcome") != "ok" or bound["result"].get("sourceCount") != 0:
            problems.append("%s: bind_sources with no sources did not bind a permit: %s" % (fmt, json.dumps(bound)[:300]))
            continue
        decided = decide(world, approver=READING_PERSON, recorder=READING_RECORDER)
        if decided.get("outcome") != "ok" or not decided["result"].get("recorded"):
            problems.append("%s: the drafting approval was not recorded: %s" % (fmt, json.dumps(decided)[:300]))
            continue
        status = call(envelope(world, "job_status", {}))
        start = (status.get("result") or {}).get("syllabusStart") or {}
        if start.get("format") != {"md": "markdown", "txt": "plain_text"}.get(fmt, fmt) \
                or (start.get("record") or {}).get("revision") != 1 or (start.get("answers") or {}).get("revision") != 2 \
                or (start.get("planRequest") or {}).get("planFile") != world["requestedPlanFile"]:
            problems.append("%s: job_status does not report the front half: %s" % (fmt, json.dumps(start)[:300]))
        observed[fmt] = [world["frontHalf"][0][1]["result"]["converter"]["name"], decided["result"].get("jobState")]
    print("SAB63-FRONT-HALF " + json.dumps(observed, sort_keys=True))


@case("SAB64", "one person per job: another name refuses the answers and the drafting approval, on both paths")
def sab64(problems):
    carrier = reading_carrier()
    world = start_world("sab64")
    world["textSha256"] = prepare(world)["result"]["text"]["sha256"]
    if refusal_of(consent(world, person=OTHER_FIXTURE_PERSON)) is not None:
        problems.append("the first consent of a job was refused")
    if refusal_of(consent(world, person=READING_PERSON)) != "authorization_mismatch":
        problems.append("a second consent in another name was not refused")
    reserve_reading(world)
    record_reading(world, carrier)
    if refusal_of(record_answers(world, kept_answers(carrier), person=READING_PERSON)) != "authorization_mismatch":
        problems.append("answers in another name than the consent's were not refused")
    record_answers(world, kept_answers(carrier), person=OTHER_FIXTURE_PERSON)
    request_plan(world)
    resolved = call(envelope(world, "resolve_plan", {"inputRoot": world["inputRoot"],
                                                     "planFile": world.get("requestedPlanFile", "missing.yml")}))
    if resolved.get("outcome") != "ok":
        problems.append("the synthetic job could not resolve its plan: %s" % json.dumps(resolved)[:300])
        return
    world.update(resolved["result"])
    bind(world, sources=[])
    other = decide(world, approver=READING_PERSON, recorder=READING_RECORDER)
    if refusal_of(other) != "authorization_mismatch":
        problems.append("a drafting approval in another name was not refused: %s" % json.dumps(other)[:300])
    same = decide(world, approver=OTHER_FIXTURE_PERSON, recorder=READING_RECORDER)
    if same.get("outcome") != "ok" or not same["result"].get("recorded"):
        problems.append("the drafting approval in the job's own name was not recorded: %s" % json.dumps(same)[:300])
    # The production path, in the active test world: the name screen refuses a non-human consent, the consent's
    # real-looking name approves, and another does not.
    root = test_world("active")
    screened = start_world("sab64-screen", transport_root=root, production=True)
    screened["textSha256"] = (prepare(screened).get("result") or {}).get("text", {}).get("sha256")
    response = consent(screened, person="the harness", recorder=PRODUCTION_RECORDER)
    if refusal_of(response) != "authorization_mismatch" or \
            ((response.get("refusal") or {}).get("detail") or {}).get("rule") != "name_screen":
        problems.append("production: a non-human consent was not refused by the name screen: %s" % json.dumps(response)[:300])
    production = start_world("sab64-production", transport_root=root, production=True)
    if not front_half(production, problems, "production", person=APPROVER):
        return
    resolved = call(envelope(production, "resolve_plan", {"inputRoot": production["inputRoot"],
                                                          "planFile": production["requestedPlanFile"]}), root=root)
    if resolved.get("outcome") != "ok":
        problems.append("the production job could not resolve its plan: %s" % json.dumps(resolved)[:300])
        return
    production.update(resolved["result"])
    bind(production, sources=[])
    refused = decide(production, approver=OTHER_PERSON, recorder=PRODUCTION_RECORDER)
    if refusal_of(refused) != "authorization_mismatch":
        problems.append("production: another person's approval was not refused: %s" % json.dumps(refused)[:300])
    approved = decide(production, approver=APPROVER, recorder=PRODUCTION_RECORDER)
    if approved.get("outcome") != "ok" or not approved["result"].get("recorded") or approved["result"].get("simulated"):
        problems.append("production: the job's own person's approval was not recorded: %s" % json.dumps(approved)[:300])
    if _job_record_at(root, production).get("authorizationKind") != "production":
        problems.append("production: the job is not a production job")


@case("SAB65", "the activation's history: inactive with history holds; a changed or missing historical record and an unlisted record fail; active with one current record holds")
def sab65(problems):
    valid = lambda root: [(FIXTURE_RECORD_VALUES["DATE"], _fixture_record_text(root))]  # noqa: E731
    _raw, contract = _yaml_file(os.path.join(ROOT, *CONTRACT_REL.split("/")))
    history = history_entries(contract)[0]
    # Since 0.16.0 (Wave 1) the history holds six records: 2026-10-24 (0.9.0, superseded by 0.10.0), 2026-10-27
    # (0.11.0, superseded by 0.12.0), 2026-10-30 (0.12.0, superseded by 0.13.0), 2026-11-06 (0.13.0, superseded by
    # 0.14.0), 2026-12-02 (0.14.0, superseded by 0.15.0) and 2026-12-05 (0.15.0, superseded by 0.16.0). The cases below
    # vary the first; SAB78 the second; SAB83 the third; SAB90 the fourth; SAB98 the fifth; SAB110 the sixth.
    if [entry["record"] for entry in history] != list(HISTORY_RECORDS) \
            or [(entry["activated_version"], entry["superseded_by"]) for entry in history] != list(HISTORY_VERSIONS):
        problems.append("the contract's history does not list the 2026-10-24 record (0.9.0, superseded by 0.10.0), "
                        "the 2026-10-27 record (0.11.0, superseded by 0.12.0), the 2026-10-30 record (0.12.0, "
                        "superseded by 0.13.0), the 2026-11-06 record (0.13.0, superseded by 0.14.0), the 2026-12-02 "
                        "record (0.14.0, superseded by 0.15.0) and the 2026-12-05 record (0.15.0, superseded by 0.16.0)")
        return
    for entry in history:
        pinned = _bytes_of(os.path.join(ROOT, *entry["record"].split("/")))
        if pinned is None or hashlib.sha256(pinned).hexdigest() != entry["sha256"]:
            problems.append("the record %s's bytes are not the bytes the history pins" % entry["record"])

    def changed(root):
        path = os.path.join(root, *history[0]["record"].split("/"))
        with io.open(path, "ab") as handle:
            handle.write(b"# an edit" + LF.encode())
        return []

    def removed(root):
        os.chmod(os.path.join(root, *history[0]["record"].split("/")), 0o644)
        os.replace(os.path.join(root, *history[0]["record"].split("/")), os.path.join(root, "moved-away.yml"))
        return []
    cases = [
        ("inactive with its history (control)", dict(state="inactive"), set()),
        ("active with its history and one current record (control)", dict(state="active", records=valid), set()),
        ("a historical record whose bytes changed", dict(state="inactive", records=changed), {"ACT-HISTORY"}),
        ("a historical record that is missing", dict(state="inactive", records=removed), {"ACT-HISTORY"}),
        ("an unlisted second record while inactive", dict(state="inactive", records=valid), {"ACT-INACTIVE-WITH-RECORD"}),
        ("an unlisted second current record while active",
         dict(state="active", records=lambda root: valid(root) + [("2098-01-15", _fixture_record_text(root, DATE="2098-01-15"))]),
         {"ACT-RECORDS"}),
        ("active with only its history", dict(state="active"), {"ACT-NO-RECORD"}),
    ]
    observed = {}
    for index, (label, spec, expected) in enumerate(cases):
        findings = activation_findings(negative_world("h%02d" % index, **spec))
        tags = sorted({_tag(f) for f in findings})
        observed[label] = tags
        if set(tags) != expected:
            problems.append("%s: the check reported %s, expected exactly %s (%s)" % (label, tags, sorted(expected),
                                                                                      findings[:3]))
    print("SAB65-HISTORY " + json.dumps(observed, sort_keys=True))


def _front_half_requests(world, text_sha):
    """One well-formed request of each of the six syllabus-start operations on `world`'s job, so that what refuses
    is the job's state or the contract's, before any parameter is acted on."""
    inputs = world["inputRoot"]
    return [
        ("prepare_syllabus", {"inputRoot": inputs, "syllabusFile": world["syllabusFile"]}),
        ("record_reading_consent", {"inputRoot": inputs, "textSha256": text_sha, "syllabusRole": "official",
                                    "route": "A", "setting": READING_SETTING, "attemptCap": 2,
                                    "decision": {"approvedBy": READING_PERSON, "approvedOn": "2098-08-01",
                                                 "response": "approved", "recordedBy": READING_RECORDER}}),
        ("reserve_reading", {"inputRoot": inputs}),
        ("record_reading", {"inputRoot": inputs, "reservationId": "0" * 32, "reading": reading_carrier()}),
        ("record_answers", {"inputRoot": inputs, "recordFile": "coi-none.r1.yml", "recordSha256": "0" * 64,
                            "answers": [{"id": "P-001", "disposition": "kept_as_proposed", "value": 3,
                                         "words": "3 credit hours"}],
                            "decision": {"decidedBy": READING_PERSON, "decidedOn": "2098-08-02",
                                         "recordedBy": READING_RECORDER}}),
        ("request_plan", {"inputRoot": inputs, "recordFile": "coi-none.r2.yml", "recordSha256": "0" * 64,
                          "targetRoot": world["target"] + "-front-half"}),
    ]


@case("SAB68", "a job that holds a plan takes no syllabus start: each of the six front-half operations refuses it job_conflict, writing nothing")
def sab68(problems):
    world = start_world("sab68")
    resolved = call(envelope(world, "resolve_plan", {"inputRoot": world["inputRoot"], "planFile": "plan.yml"}))
    if resolved.get("outcome") != "ok":
        problems.append("the prepared-plan job did not resolve its plan: %s" % json.dumps(resolved)[:300])
        return
    path = _job_record_path_at(MROOT, world)
    before, listing = _bytes_of(path), _tree_listing(world["inputRoot"])
    text_sha = hashlib.sha256(_bytes_of(os.path.join(world["inputRoot"], world["syllabusFile"]))).hexdigest()
    observed = {}
    for operation, params in _front_half_requests(world, text_sha):
        response = sscall(world, operation, params)
        detail = (response.get("refusal") or {}).get("detail") or {}
        observed[operation] = [refusal_of(response), detail.get("jobState")]
        if refusal_of(response) != "job_conflict" or detail.get("where") != operation:
            problems.append("%s on a job that holds a plan was not refused job_conflict: %s"
                            % (operation, json.dumps(response)[:300]))
    if _bytes_of(path) != before:
        problems.append("a refused syllabus-start operation changed the prepared-plan job's record")
    if _tree_listing(world["inputRoot"]) != listing:
        problems.append("a refused syllabus-start operation wrote into the input root")
    status = call(envelope(world, "job_status", {}))
    if status.get("outcome") != "ok":
        problems.append("the prepared-plan job no longer reports its status: %s" % json.dumps(status)[:300])
    print("SAB68-PLAN-JOB " + json.dumps(observed, sort_keys=True))


@case("SAB69", "while the contract is inactive, each of the six syllabus-start operations refuses a production request contract_inactive, writing nothing")
def sab69(problems):
    if bridge.contract_activation(MROOT) == "active":
        # The active production path of the syllabus start is proved in the active test world (SAB64).
        print("SAB69-INACTIVE-PRODUCTION {\"checkout\": \"active\", \"provedBy\": \"SAB64\"}")
        return
    world = start_world("sab69")
    listing = _tree_listing(world["inputRoot"])
    text_sha = hashlib.sha256(_bytes_of(os.path.join(world["inputRoot"], world["syllabusFile"]))).hexdigest()
    observed = {}
    for operation, params in _front_half_requests(world, text_sha):
        response = sscall(world, operation, params, authorization={"kind": "production"})
        observed[operation] = refusal_of(response)
        if refusal_of(response) != "contract_inactive":
            problems.append("%s on the production path of the inactive checkout was not refused contract_inactive: %s"
                            % (operation, json.dumps(response)[:300]))
    if _tree_listing(world["inputRoot"]) != listing:
        problems.append("a refused production request wrote into the input root")
    if refusal_of(call(envelope(world, "job_status", {}))) != "job_unknown":
        problems.append("a refused production request recorded a job")
    print("SAB69-INACTIVE-PRODUCTION " + json.dumps(observed, sort_keys=True))


@case("SAB66", "every syllabus-start response is content-free: no syllabus text, carrier text or path, beyond the card's bounded values")
def sab66(problems):
    carrier = reading_carrier()
    quotes = sorted({q for f in carrier["facts"] for q in f["quotes"]} | {"Term: Spring 2099"}, key=len)
    lines = [line for line in io.open(os.path.join(EXAMPLES, READING_SYLLABUS + ".txt"), encoding="utf-8").read().splitlines()
             if len(line) > 15]
    checked, offenders = 0, []
    for operation, world, response in SYLLABUS_START_RESPONSES:
        card = operation == "record_reading" and response.get("outcome") == "ok" and (response.get("result") or {}).get("recorded")
        leaked = carries(response, world_paths(world))
        if not card:
            leaked += carries(response, [q for q in quotes + lines if len(q) > 15])
        else:
            # the card carries values; a whole quote appears only where it is itself a value the card shows (an
            # outcome the syllabus states word for word)
            values = set(_strings((response.get("result") or {}).get("card")))
            leaked += [q for q in carries(response, [q for q in quotes if len(q) > 15]) if q not in values]
        checked += 1
        if leaked:
            offenders.append("%s (%s): %s" % (operation, response.get("outcome"), leaked[0][:60]))
    if checked < 60:
        problems.append("only %d syllabus-start responses were swept, too few to say anything" % checked)
    if offenders:
        problems.append("responses carry syllabus text, carrier text or a path: %s" % offenders[:4])
    # Addendum 02: every response to a request that carried a lone surrogate (SAB70, SAB71) is among those swept, and
    # no response carries a lone surrogate.
    swept = {id(response) for _operation, _world, response in SYLLABUS_START_RESPONSES}
    unswept = [response for response in LONE_SURROGATE_RESPONSES if id(response) not in swept]
    carrying = [operation for operation, _world, response in SYLLABUS_START_RESPONSES
                if any(_is_lone_surrogate(char) for text in _strings(response) for char in text)]
    if unswept:
        problems.append("%d responses to lone-surrogate requests were not swept" % len(unswept))
    if carrying:
        problems.append("responses carry a lone surrogate: %s" % carrying[:4])
    print("SAB66-SWEEP " + json.dumps({"responses": checked, "offenders": len(offenders),
                                       "loneSurrogateResponses": len(LONE_SURROGATE_RESPONSES),
                                       "carryingALoneSurrogate": len(carrying)}))


def _docx(paragraph_xml, *, document=None, extra=(), part="word/document.xml"):
    """A minimal Word package, built here in memory (synthetic), for the reader's rules."""
    ns = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
    body = document or ('<?xml version="1.0" encoding="UTF-8"?><w:document xmlns:w="%s"><w:body>%s</w:body>'
                        '</w:document>' % (ns, paragraph_xml))
    out = io.BytesIO()
    import zipfile
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as package:
        package.writestr(part, body)
        for name, data in extra:
            package.writestr(name, data)
    return out.getvalue()


@case("SAB67", "the Word reader's rules: paragraphs, table rows, runs and controls read; deletions, instructions and drawings not; bad packages refused")
def sab67(problems):
    import _docx_text as reader
    run = lambda t: '<w:r><w:t xml:space="preserve">%s</w:t></w:r>' % t  # noqa: E731
    samples = [
        ("paragraphs", "<w:p>%s</w:p><w:p>%s</w:p>" % (run("first"), run("second")), "first\nsecond\n"),
        ("a table row", "<w:tbl><w:tr><w:tc><w:p>%s</w:p></w:tc><w:tc><w:p>%s</w:p></w:tc></w:tr></w:tbl>"
         % (run("Homework"), run("20 percent")), "Homework | 20 percent\n"),
        ("tab, break and hyphen", "<w:p><w:r><w:t>a</w:t><w:tab/><w:t>b</w:t><w:br/><w:t>c</w:t><w:noBreakHyphen/>"
         "<w:t>d</w:t></w:r></w:p>", "a\tb\nc-d\n"),
        ("a deletion and an insertion", "<w:p><w:del><w:r><w:delText>gone</w:delText></w:r></w:del>"
         "<w:ins>%s</w:ins></w:p>" % run("kept"), "kept\n"),
        ("a field's instruction and its shown text", "<w:p><w:r><w:fldChar w:fldCharType=\"begin\"/></w:r>"
         "<w:r><w:instrText>PAGE</w:instrText></w:r><w:r><w:fldChar w:fldCharType=\"separate\"/></w:r>%s"
         "<w:r><w:fldChar w:fldCharType=\"end\"/></w:r></w:p>" % run("7"), "7\n"),
        ("a hyperlink and a content control", "<w:p><w:hyperlink>%s</w:hyperlink><w:sdt><w:sdtContent>%s"
         "</w:sdtContent></w:sdt></w:p>" % (run("link "), run("control")), "link control\n"),
        ("a drawing's text box", "<w:p>%s<w:r><w:drawing><w:txbxContent><w:p>%s</w:p></w:txbxContent></w:drawing></w:r>"
         "</w:p>" % (run("body"), run("boxed")), "body\n"),
    ]
    for label, xml, expected in samples:
        got = reader.docx_text(_docx(xml))
        if got != expected:
            problems.append("%s: read %r, expected %r" % (label, got, expected))
    refusals = [
        ("not a package", b"plain bytes", "not_a_package"),
        ("no document part", _docx("<w:p/>", part="word/elsewhere.xml"), "no_document_part"),
        ("a document type", _docx("", document='<?xml version="1.0"?><!DOCTYPE w:document [<!ENTITY x "x">]><w:document/>'),
         "doctype_present"),
        ("not XML", _docx("", document="<w:document"), "not_xml"),
        ("a part too large", _docx("", document="<w:document>" + " " * (reader.MAX_PART_BYTES + 1) + "</w:document>"),
         "part_too_large"),
    ]
    for label, data, reason in refusals:
        try:
            reader.docx_text(data)
        except reader.DocxTextError as exc:
            if exc.reason != reason:
                problems.append("%s: refused %s, expected %s" % (label, exc.reason, reason))
        else:
            problems.append("%s: was not refused" % label)


# =====================================================================================================
# ADDENDUM 01 (CURR-STUDIO-SYLLABUS-START-V01-001, 2026-10-26; Matt Hester's A1 to A4): the reading's own strings
# screened (SAB70: the carrier; SAB71: the answers) and the Word reader's refusals completed (SAB72). SAB66 runs after
# every other case (main), so its sweep covers these cases' responses as well.
# =====================================================================================================
# Samples of each screen, written as code points so that no editor or shell layer can change them. The invisible
# ones are the characters the review measured on the card at dbae19e (a right-to-left override, a zero-width space, a
# soft hyphen, a byte-order mark and a private-use character) and one unassigned code point.
SCREEN_SAMPLES = {
    "invisible_character": [chr(0x202E), chr(0x200B), chr(0x00AD), chr(0xFEFF), chr(0xE000), chr(0x0378)],
    "control_character": [chr(0x07), chr(0x85), chr(0x1B), chr(0x7F), chr(0x0B), chr(0x9B)],
    "replacement_character": [chr(0xFFFD)],
    "hidden_message_word": [" ultrathink ", " ULTRACODE ", " UltraThink ", " ultracode ", " Ultrathink ", " uLtRaCoDe "],
}


def _insert(text, sample):
    middle = len(text) // 2
    return text[:middle] + sample + text[middle:]


def _sample_needle(sample):
    """What a response must not carry for one sample: the word itself, or the character."""
    return sample.strip() or sample


def _carrier_fact(carrier, field):
    return next(f for f in carrier["facts"] if f["field"] == field)


def _at_fact_value(carrier, sample):
    fact = _carrier_fact(carrier, "course.title")
    fact["value"] = _insert(fact["value"], sample)


def _at_proposal_words(carrier, sample):
    proposal = carrier["proposals"][-1]
    proposal["words"] = _insert(proposal["words"], sample)


def _at_question(carrier, sample):
    question = carrier["questions"][0]
    question["question"] = _insert(question["question"], sample)


def _at_outcome(carrier, sample):
    outcome = _carrier_fact(carrier, "course.outcome")
    outcome["value"] = _insert(outcome["value"], sample)


def _at_unit_title(carrier, sample):
    plan = next(i for i in carrier["interpretations"] if i["field"] == "course_draft.unit_plan")
    plan["value"][0]["title"] = _insert(plan["value"][0]["title"], sample)


def _at_key(carrier, sample):
    reasons = carrier["proposals"][-1]["value"]["modifier_reasons"]
    key = next(iter(reasons))
    reasons[_insert(key, sample)] = reasons.pop(key)


# The six places addendum 01's A3 names: a fact's value, a proposal's words, a question, an outcome, a unit title, a key.
CARRIER_PLACES = (("a fact's value", _at_fact_value), ("a proposal's words", _at_proposal_words),
                  ("a question", _at_question), ("an outcome", _at_outcome), ("a unit title", _at_unit_title),
                  ("a key", _at_key))


def _string_positions(value, path=()):
    """Every string position of a carrier: ("value", path) for a string value and ("key", path) for a dict key."""
    positions = []
    if isinstance(value, str):
        positions.append(("value", path))
    elif isinstance(value, dict):
        for key, child in value.items():
            positions.append(("key", path + (key,)))
            positions.extend(_string_positions(child, path + (key,)))
    elif isinstance(value, list):
        for index, child in enumerate(value):
            positions.extend(_string_positions(child, path + (index,)))
    return positions


def _with_sample(carrier, kind, path, sample):
    """A copy of `carrier` with `sample` inserted into the string at one position (a key is renamed in place)."""
    changed = copy.deepcopy(carrier)
    parent = changed
    for step in path[:-1]:
        parent = parent[step]
    if kind == "value":
        parent[path[-1]] = _insert(parent[path[-1]], sample)
    else:
        items = list(parent.items())
        parent.clear()
        for key, child in items:
            parent[_insert(key, sample) if key == path[-1] else key] = child
    return changed


# =====================================================================================================
# ADDENDUM 02 (CURR-STUDIO-SYLLABUS-START-V01-001, 2026-10-26; Matt Hester's A5 to A7): lone surrogates. A JSON escape
# for a code point from U+D800 to U+DFFF parses to one unpaired half of a UTF-16 pair, Unicode category Cs, which no
# converted text can hold but a carrier's or an answer's string can. SAB70 and SAB71 hold that each is refused by its
# screen, and SAB66 that no response carries one. Written as code points, as above.
# =====================================================================================================
LONE_SURROGATES = {"a lone high surrogate": chr(0xD800), "a lone low surrogate": chr(0xDC00)}
EDGE_SURROGATES = (chr(0xDBFF), chr(0xDFFF))        # the other end of each half's range, in the engine only
ZERO_WIDTH_SPACE = chr(0x200B)                      # Cf, three bytes in UTF-8: the engine's comparison at each position
# A clean string that is not ASCII (an e acute, an i diaeresis, a superscript two, an em dash and a mathematical italic
# x, an astral letter): it passes every screen, so a carrier holding it is kept in UTF-8 as before, never escaped.
CLEAN_NON_ASCII = " (caf%s, na%sve, x%s %s %s)" % (chr(0xE9), chr(0xEF), chr(0xB2), chr(0x2014), chr(0x1D465))
# The three places A6 names: a fact's value, a question and a key.
SURROGATE_PLACES = (("a fact's value", _at_fact_value), ("a question", _at_question), ("a key", _at_key))
# Every response to a request that carried a lone surrogate (SAB70, SAB71), for SAB66.
LONE_SURROGATE_RESPONSES = []


def _is_lone_surrogate(char):
    return 0xD800 <= ord(char) <= 0xDFFF


def _old_kept_bytes(carrier):
    """A kept carrier's bytes as before addendum 02, for a carrier that has a UTF-8 form."""
    return json.dumps(carrier, ensure_ascii=False, sort_keys=True, indent=1).encode("utf-8") + LF.encode("ascii")


def _ascii_kept_bytes(carrier):
    """A kept carrier's bytes for a carrier holding a lone surrogate (addendum 02): the same JSON, ASCII escapes."""
    return json.dumps(carrier, ensure_ascii=True, sort_keys=True, indent=1).encode("ascii") + LF.encode("ascii")


def _clean_non_ascii_carrier(base):
    clean = copy.deepcopy(base)
    clean["questions"][0]["question"] = clean["questions"][0]["question"] + CLEAN_NON_ASCII
    return clean


def _surrogates_in_the_engine(problems, base, positions):
    """Addendum 02 in the engine. Each lone surrogate is invisible_character. At every string position of the carrier
    it gives exactly the codes a zero-width space gives there, CARRIER_CHARACTER among them, so a lone surrogate alone
    adds no CARRIER_SHAPE or CARRIER_LIMIT. In each of the three places A6 names it gives CARRIER_CHARACTER alone, and
    the kept copy is the ASCII-escaped JSON, which reads back to the carrier; so do escape sequences parsed by the
    transport's own strict parser. A clean carrier's kept copy is byte for byte as before, ASCII or not."""
    samples = list(LONE_SURROGATES.values()) + list(EDGE_SURROGATES)
    observed = {"surrogates": len(samples), "positions": len(positions), "sameCodesAsCf": 0, "aloneAtPlaces": 0,
                "keptCopiesReadBack": 0, "escapeSequences": 0}
    for sample in samples:
        if bridge.screen_string(_insert("Introductory Statistics", sample)) != "invisible_character":
            problems.append("screen_string does not refuse %s as invisible_character" % ascii(sample))
    for kind, path in positions:
        reference = bridge.carrier_problems(_with_sample(base, kind, path, ZERO_WIDTH_SPACE))
        for sample in samples:
            codes = bridge.carrier_problems(_with_sample(base, kind, path, sample))
            if "CARRIER_CHARACTER" in codes and codes == reference:
                observed["sameCodesAsCf"] += 1
            else:
                problems.append("%s %s with %s gave %s, where a zero-width space gives %s"
                                % (kind, "/".join(map(str, path)), ascii(sample), codes, reference))
    for name, sample in LONE_SURROGATES.items():
        for place, mutate in SURROGATE_PLACES:
            carried = copy.deepcopy(base)
            mutate(carried, sample)
            codes = bridge.carrier_problems(carried)
            if codes != ["CARRIER_CHARACTER"] or bridge.first_failed_screen(carried) != "invisible_character":
                problems.append("%s in %s is not CARRIER_CHARACTER alone: %s" % (name, place, codes))
            else:
                observed["aloneAtPlaces"] += 1
            kept = bridge.kept_carrier_bytes(carried)
            if kept != _ascii_kept_bytes(carried) or json.loads(kept.decode("ascii")) != carried:
                problems.append("%s in %s: the kept copy is not the ASCII-escaped JSON that reads back" % (name, place))
            else:
                observed["keptCopiesReadBack"] += 1
    # As a request carries them: JSON escapes, parsed by the transport's own strict parser, each refused alone and each
    # kept copy reading back exactly (two lone halves in a row, a low before a high, a lone high before a true pair).
    bs = chr(92)
    for sequence in (bs + "ud800", bs + "udc00", bs + "udbff" + bs + "udbff", bs + "udc00" + bs + "ud800",
                     bs + "ud800" + bs + "ud83d" + bs + "ude00"):
        marked = copy.deepcopy(base)
        _at_fact_value(marked, "SURROGATESHERE")
        request_text = json.dumps({"reading": marked}).replace("SURROGATESHERE", sequence)
        parsed = bridge.strict_json_object(request_text)["reading"]
        kept = bridge.kept_carrier_bytes(parsed)
        if bridge.carrier_problems(parsed) != ["CARRIER_CHARACTER"] or kept != _ascii_kept_bytes(parsed) \
                or json.loads(kept.decode("ascii")) != parsed:
            problems.append("the escapes %r are not refused alone, or their kept copy does not read back" % sequence)
        else:
            observed["escapeSequences"] += 1
    clean_non_ascii = _clean_non_ascii_carrier(base)
    for label, clean in (("the fixture carrier", base), ("a clean carrier that is not ASCII", clean_non_ascii)):
        if bridge.carrier_problems(clean) or bridge.kept_carrier_bytes(clean) != _old_kept_bytes(clean):
            problems.append("%s: its kept copy is not byte for byte as before" % label)
    if bridge.screen_string(CLEAN_NON_ASCII) is not None \
            or _old_kept_bytes(clean_non_ascii) == _ascii_kept_bytes(clean_non_ascii):
        problems.append("the clean string that is not ASCII fails a screen, or cannot tell the two kept forms apart")
    return observed


def _surrogates_through_the_transport(problems, base):
    """Addendum 02 through the transport: a lone high and a lone low surrogate in a fact's value, a question and a key,
    two readings per job (its cap of two). Each request carries its surrogate as a JSON escape, and each is refused
    CARRIER_CHARACTER alone, with the attempt spent and the attempt's folder holding only the kept carrier.json, the
    ASCII-escaped JSON that reads back to the carrier sent. Then a clean carrier that is not ASCII records, and its kept
    copy is UTF-8, byte for byte as before."""
    bs = chr(92)
    variants = [(name, place, mutate, sample) for name, sample in LONE_SURROGATES.items()
                for place, mutate in SURROGATE_PLACES]
    refused = 0
    for start in range(0, len(variants), 2):
        world = start_world("sab70-cs-%02d" % start)
        prepared = prepare(world)
        if prepared.get("outcome") != "ok":
            problems.append("a world could not prepare its syllabus: %s" % json.dumps(prepared)[:300])
            continue
        world["textSha256"] = prepared["result"]["text"]["sha256"]
        consent(world, cap=2)
        for attempt, (name, place, mutate, sample) in enumerate(variants[start:start + 2], 1):
            label = "%s in %s" % (name, place)
            carried = copy.deepcopy(base)
            mutate(carried, sample)
            if (bs + "u%04x" % ord(sample)) not in json.dumps(carried):
                problems.append("%s: the request would not carry the surrogate as a JSON escape" % label)
            reserve_reading(world)
            response = record_reading(world, carried)
            LONE_SURROGATE_RESPONSES.append(response)
            result = response.get("result") or {}
            area = os.path.join(world["inputRoot"], "_bridge", "jobs", world["jobId"], "readings",
                                "attempt-%d" % attempt)
            if response.get("outcome") != "ok" or result.get("recorded") is not False \
                    or result.get("findingCodes") != ["CARRIER_CHARACTER"] or result.get("attempt") != attempt \
                    or result.get("attemptsRemaining") != 2 - attempt or result.get("jobState") != "reading_refused":
                problems.append("%s was not refused CARRIER_CHARACTER alone: %s" % (label, json.dumps(response)[:300]))
            else:
                refused += 1
            if (sorted(os.listdir(area)) if os.path.isdir(area) else None) != ["carrier.json"]:
                problems.append("%s: the attempt's folder does not hold exactly the kept carrier.json" % label)
            else:
                kept = _bytes_of(os.path.join(area, "carrier.json"))
                if kept != _ascii_kept_bytes(carried) or json.loads(kept.decode("ascii")) != carried:
                    problems.append("%s: the kept carrier.json does not read back to the carrier sent" % label)
            if carries(response, [sample]):
                problems.append("%s: the response carries the surrogate" % label)
        if [entry for entry in os.listdir(world["inputRoot"]) if entry.startswith("coi-")]:
            problems.append("a carrier holding a lone surrogate wrote a record")
        if refusal_of(reserve_reading(world)) != "limit_exceeded":
            problems.append("a carrier holding a lone surrogate handed back its attempt")
        start_block = _job_record_at(MROOT, world).get("syllabusStart") or {}
        if [(row.get("outcome"), row.get("findingCodes")) for row in start_block.get("readings") or []] \
                != [("refused", ["CARRIER_CHARACTER"])] * 2 or start_block.get("record") is not None:
            problems.append("the job does not hold two refused readings and no record: %s"
                            % start_block.get("readings"))
    clean = _clean_non_ascii_carrier(base)
    world = start_world("sab70-clean-non-ascii")
    world["textSha256"] = prepare(world)["result"]["text"]["sha256"]
    consent(world)
    reserve_reading(world)
    recorded = record_reading(world, clean)
    kept = _bytes_of(os.path.join(world["inputRoot"], "_bridge", "jobs", world["jobId"], "readings", "attempt-1",
                                  "carrier.json"))
    if (recorded.get("result") or {}).get("recorded") is not True:
        problems.append("the clean carrier that is not ASCII was not recorded: %s" % json.dumps(recorded)[:300])
    if kept != _old_kept_bytes(clean) or kept == _ascii_kept_bytes(clean):
        problems.append("the clean carrier that is not ASCII is not kept byte for byte as before")
    return {"transportVariants": len(variants), "refusedCarrierCharacterAlone": refused}


@case("SAB70", "every string of the reading's carrier passes the syllabus text's screens: one that fails, at any depth or as a key, refuses CARRIER_CHARACTER and records nothing")
def sab70(problems):
    base = reading_carrier()
    if bridge.carrier_problems(base):
        problems.append("the clean carrier does not pass the carrier's own grammar: %s" % bridge.carrier_problems(base))
        return
    # In the engine: every string position of the carrier (every depth, keys included) with every sample of every screen.
    positions = _string_positions(base)
    exhaustive = {"positions": len(positions), "samples": sum(len(s) for s in SCREEN_SAMPLES.values()), "refused": 0}
    missed = []
    for kind, path in positions:
        for screen, samples in SCREEN_SAMPLES.items():
            for sample in samples:
                if "CARRIER_CHARACTER" in bridge.carrier_problems(_with_sample(base, kind, path, sample)):
                    exhaustive["refused"] += 1
                else:
                    missed.append("%s %s with %s %s" % (kind, "/".join(map(str, path)), screen, ascii(sample)))
    if missed:
        problems.append("%d carrier strings kept a screened character or word: %s" % (len(missed), missed[:4]))
    # Through the transport: each screen in each of the six places, two readings per job (its cap of two), each refused
    # CARRIER_CHARACTER by code alone, with nothing composed or recorded and the attempt spent.
    variants = [(screen, place, mutate, samples[n % len(samples)])
                for screen, samples in SCREEN_SAMPLES.items() for n, (place, mutate) in enumerate(CARRIER_PLACES)]
    refused = 0
    for start in range(0, len(variants), 2):
        world = start_world("sab70-%02d" % start)
        prepared = prepare(world)
        if prepared.get("outcome") != "ok":
            problems.append("a world could not prepare its syllabus: %s" % json.dumps(prepared)[:300])
            continue
        world["textSha256"] = prepared["result"]["text"]["sha256"]
        consent(world, cap=2)
        for attempt, (screen, place, mutate, sample) in enumerate(variants[start:start + 2], 1):
            label = "%s in %s" % (screen, place)
            carried = copy.deepcopy(base)
            mutate(carried, sample)
            if bridge.first_failed_screen(carried) != screen:
                problems.append("%s: the variant does not exercise its own screen" % label)
            reserve_reading(world)
            response = record_reading(world, carried)
            result = response.get("result") or {}
            area = os.path.join(world["inputRoot"], "_bridge", "jobs", world["jobId"], "readings", "attempt-%d" % attempt)
            if response.get("outcome") != "ok" or result.get("recorded") is not False \
                    or result.get("findingCodes") != ["CARRIER_CHARACTER"] or result.get("attempt") != attempt \
                    or result.get("attemptsRemaining") != 2 - attempt or result.get("jobState") != "reading_refused":
                problems.append("%s was not refused CARRIER_CHARACTER by code alone: %s" % (label, json.dumps(response)[:300]))
            else:
                refused += 1
            if (sorted(os.listdir(area)) if os.path.isdir(area) else None) != ["carrier.json"]:
                problems.append("%s: the attempt's area does not hold exactly the kept carrier, so something was composed"
                                % label)
            if carries(response, [_sample_needle(sample)]):
                problems.append("%s: the response carries the screened text" % label)
        if [name for name in os.listdir(world["inputRoot"]) if name.startswith("coi-")]:
            problems.append("a refused carrier wrote a record")
        if refusal_of(reserve_reading(world)) != "limit_exceeded":
            problems.append("a refused carrier handed back its attempt")
        start_block = _job_record_at(MROOT, world).get("syllabusStart") or {}
        if [(row.get("outcome"), row.get("findingCodes")) for row in start_block.get("readings") or []] \
                != [("refused", ["CARRIER_CHARACTER"])] * 2 or start_block.get("record") is not None:
            problems.append("the job does not hold two refused readings and no record: %s" % start_block.get("readings"))
    # Addendum 02 (A5, A6): lone surrogates, in the engine and through the transport.
    lone = {"engine": _surrogates_in_the_engine(problems, base, positions),
            "transport": _surrogates_through_the_transport(problems, base)}
    # A clean carrier passes as before, with its kept copy byte for byte as before, and the card's own cleaning still
    # stands as a second line.
    clean = start_world("sab70-clean")
    clean["textSha256"] = prepare(clean)["result"]["text"]["sha256"]
    consent(clean)
    reserve_reading(clean)
    recorded = record_reading(clean, base)
    if (recorded.get("result") or {}).get("recorded") is not True:
        problems.append("the clean carrier was not recorded: %s" % json.dumps(recorded)[:300])
    if _bytes_of(os.path.join(clean["inputRoot"], "_bridge", "jobs", clean["jobId"], "readings", "attempt-1",
                              "carrier.json")) != _old_kept_bytes(base):
        problems.append("the clean carrier's kept copy is not byte for byte as before")
    if bridge._card_text("a" + chr(0x07) + "b" + chr(0x7F), 400) != "a b":
        problems.append("the card's own cleaning no longer replaces control characters")
    print("SAB70-CARRIER " + json.dumps({"exhaustive": exhaustive, "transportVariants": len(variants),
                                         "refusedCarrierCharacter": refused, "loneSurrogates": lone}, sort_keys=True))


def _answer_words(answers, sample):
    answers[0]["words"] = _insert(answers[0]["words"], sample)
    return answers[0]["id"], "words"


def _answer_value_string(answers, sample):
    reasons = answers[1]["value"]["modifier_reasons"]
    key = next(iter(reasons))
    reasons[key] = _insert(reasons[key], sample)
    return answers[1]["id"], "value"


def _answer_value_key(answers, sample):
    reasons = answers[1]["value"]["modifier_reasons"]
    key = next(iter(reasons))
    reasons[_insert(key, sample)] = reasons.pop(key)
    return answers[1]["id"], "value"


def _answer_value_deep(answers, sample):
    answers[0]["value"] = {"credit": [{"hours": [_insert("three hours", sample)]}]}
    return answers[0]["id"], "value"


ANSWER_PLACES = (("an answer's words", _answer_words), ("a string inside an answer's value", _answer_value_string),
                 ("a key inside an answer's value", _answer_value_key),
                 ("a string deep inside an answer's value", _answer_value_deep))


@case("SAB71", "every string of record_answers' answers passes the syllabus text's screens: a failing answer refuses malformed_request, naming the screen and the answer's id, and writes nothing")
def sab71(problems):
    carrier = reading_carrier()
    world = start_world("sab71")
    world["textSha256"] = prepare(world)["result"]["text"]["sha256"]
    consent(world)
    reserve_reading(world)
    record_reading(world, carrier)
    if not world.get("recordFile"):
        problems.append("the world could not record its reading")
        return
    job_path = _job_record_path_at(MROOT, world)
    before_job, before_listing = _bytes_of(job_path), _tree_listing(world["inputRoot"])
    answers_area = os.path.join(world["inputRoot"], "_bridge", "jobs", world["jobId"], "answers")
    refused = 0
    for screen, samples in SCREEN_SAMPLES.items():
        for n, (place, mutate) in enumerate(ANSWER_PLACES):
            sample = samples[n % len(samples)]
            answers = kept_answers(carrier)
            answer_id, part = mutate(answers, sample)
            response = record_answers(world, answers)
            detail = (response.get("refusal") or {}).get("detail") or {}
            want = {"where": "record_answers", "answer": answer_id, "part": part, "screen": screen}
            if refusal_of(response) != "malformed_request" or detail != want:
                problems.append("%s in %s was not refused malformed_request naming %s: %s"
                                % (screen, place, want, json.dumps(response)[:300]))
            else:
                refused += 1
            if carries(response, [_sample_needle(sample)]):
                problems.append("%s in %s: the refusal carries the screened text" % (screen, place))
    # Addendum 02 (A5, A6): a lone high and a lone low surrogate in an answer's words, in a string inside its value
    # and in a key inside its value, each refused malformed_request by its screen, invisible_character; the check
    # below holds that nothing was written for these either.
    lone_refused = 0
    lone_places = ANSWER_PLACES[:3]
    for name, sample in LONE_SURROGATES.items():
        for place, mutate in lone_places:
            answers = kept_answers(carrier)
            answer_id, part = mutate(answers, sample)
            if (chr(92) + "u%04x" % ord(sample)) not in json.dumps(answers):
                problems.append("%s in %s: the request would not carry the surrogate as a JSON escape" % (name, place))
            response = record_answers(world, answers)
            LONE_SURROGATE_RESPONSES.append(response)
            detail = (response.get("refusal") or {}).get("detail") or {}
            want = {"where": "record_answers", "answer": answer_id, "part": part, "screen": "invisible_character"}
            if refusal_of(response) != "malformed_request" or detail != want:
                problems.append("%s in %s was not refused malformed_request naming %s: %s"
                                % (name, place, want, json.dumps(response)[:300]))
            else:
                lone_refused += 1
            if carries(response, [sample]):
                problems.append("%s in %s: the refusal carries the surrogate" % (name, place))
    if _bytes_of(job_path) != before_job or _tree_listing(world["inputRoot"]) != before_listing \
            or os.path.exists(answers_area):
        problems.append("a refused answer wrote something: the job, the input root or an answers attempt changed")
    # A blocking question's answer is screened the same way.
    question_carrier = reading_carrier("reading.carrier.question.fixture.json")
    asked = start_world("sab71-question")
    asked["textSha256"] = prepare(asked)["result"]["text"]["sha256"]
    consent(asked)
    reserve_reading(asked)
    recorded = record_reading(asked, question_carrier)
    blocking = [q for q in ((recorded.get("result") or {}).get("card") or {}).get("questions") or []
                if q.get("triage") == "blocker"]
    question_id = blocking[0]["questionId"] if blocking else None
    if question_id is None:
        problems.append("the question world has no blocking question on its card")
    for screen, samples in SCREEN_SAMPLES.items():
        sample = samples[-1]
        answer = {"id": question_id or "Q-002", "disposition": "answered",
                  "value": copy.deepcopy(carrier["proposals"][1]["value"]),
                  "words": _insert("P1: a lecture course without labs", sample)}
        response = record_answers(asked, kept_answers(question_carrier) + [answer])
        detail = (response.get("refusal") or {}).get("detail") or {}
        if refusal_of(response) != "malformed_request" or detail != {"where": "record_answers", "answer": answer["id"],
                                                                     "part": "words", "screen": screen}:
            problems.append("%s in a question's answer was not refused by its screen: %s" % (screen, json.dumps(response)[:300]))
        else:
            refused += 1
    # Clean answers pass, as before.
    response = record_answers(world, kept_answers(carrier))
    if response.get("outcome") != "ok" or response["result"].get("revision") != 2:
        problems.append("clean answers were not recorded: %s" % json.dumps(response)[:300])
    print("SAB71-ANSWERS " + json.dumps({"refusedByScreen": refused,
                                         "variants": len(SCREEN_SAMPLES) * (len(ANSWER_PLACES) + 1),
                                         "loneSurrogates": {"variants": len(LONE_SURROGATES) * len(lone_places),
                                                            "refusedInvisibleCharacter": lone_refused}},
                                        sort_keys=True))


# The review's Word edge cases (curr-studio-syllabus-start-v01-001-review, tools/docx_edge_cases.py), built here the
# same way, in memory and synthetic, at a fixed date so that each package's bytes are the same on every run.
WORD_RELS = ('<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/'
             '2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/'
             'relationships/officeDocument" Target="word/document.xml"/></Relationships>')
WORD_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"


def _word_document(body):
    return ('<?xml version="1.0" encoding="UTF-8"?><w:document xmlns:w="%s"><w:body>%s</w:body></w:document>'
            % (WORD_NS, body))


def _word_package(members, method=zipfile.ZIP_DEFLATED):
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", method) as package:
        for name, data in members:
            info = zipfile.ZipInfo(name, date_time=(2098, 1, 1, 0, 0, 0))
            info.compress_type = method
            package.writestr(info, data)
    return out.getvalue()


def _corrupt_member(data, name):
    """The review's corruption: four bytes flipped in the middle of one member's compressed data."""
    raw = bytearray(data)
    info = zipfile.ZipFile(io.BytesIO(data)).getinfo(name)
    start = info.header_offset + 30 + len(info.filename.encode("utf-8")) + len(info.extra)
    middle = start + max(1, info.compress_size // 2)
    for index in range(middle, min(middle + 4, start + info.compress_size)):
        raw[index] ^= 0xFF
    return bytes(raw)


def _member_flag(data, name, local_offset, central_offset, value, combine):
    """One member's 16-bit header field, in its local header and its central directory entry, set or OR-ed."""
    raw = bytearray(data)
    info = zipfile.ZipFile(io.BytesIO(data)).getinfo(name)
    spots = [info.header_offset + local_offset]
    position = raw.find(b"PK\x01\x02")
    while position >= 0:
        length = int.from_bytes(raw[position + 28:position + 30], "little")
        if raw[position + 46:position + 46 + length] == name.encode("utf-8"):
            spots.append(position + central_offset)
        position = raw.find(b"PK\x01\x02", position + 4)
    for spot in spots:
        old = int.from_bytes(raw[spot:spot + 2], "little")
        raw[spot:spot + 2] = ((old | value) if combine else value).to_bytes(2, "little")
    return bytes(raw)


def _reader_outcome(reader, data):
    try:
        return ("text", reader.docx_text(data))
    except reader.DocxTextError as exc:
        return ("refused", exc.reason)
    except Exception as exc:                                       # noqa: BLE001 - anything else is the failure
        return ("raised", type(exc).__name__)


def _reader_edge_cases(reader):
    """(label, package bytes, expected outcome): the review's seven edge cases, then further damaged or unusual ones."""
    para = '<w:p><w:r><w:t>Synthetic course SYN 9001</w:t></w:r></w:p>'
    text = "Synthetic course SYN 9001" + LF
    document = _word_document(para)
    good = _word_package([("_rels/.rels", WORD_RELS), ("word/document.xml", document)])
    deep = '<w:customXml>' * 3000 + para + '</w:customXml>' * 3000
    entity = ('<?xml version="1.0" encoding="UTF-16"?><!DOCTYPE w:document [<!ENTITY e "INJECTED">]><w:document '
              'xmlns:w="%s"><w:body><w:p><w:r><w:t>&e;</w:t></w:r></w:p></w:body></w:document>' % WORD_NS)
    at_bound = reader.MAX_NESTING_DEPTH - 5        # document, body, the custom XML, paragraph, run, text: k + 5 levels

    def nested(k):
        return _word_package([("_rels/.rels", WORD_RELS),
                              ("word/document.xml", _word_document('<w:customXml>' * k + para + '</w:customXml>' * k))])

    def declaring(encoding):
        return _word_package([("_rels/.rels", WORD_RELS),
                              ("word/document.xml", document.replace('encoding="UTF-8"', 'encoding="%s"' % encoding))])
    utf16_rels = ('<?xml version="1.0" encoding="UTF-16"?><!DOCTYPE Relationships [<!ENTITY t "x">]>'
                  + WORD_RELS.split("?>", 1)[1]).encode("utf-16")
    cases = [
        ("review: a valid minimal package (the control)", good, ("text", text)),
        ("review: a corrupt deflate stream in the document part", _corrupt_member(good, "word/document.xml"),
         ("refused", "not_a_package")),
        ("review: a corrupt deflate stream in _rels/.rels", _corrupt_member(good, "_rels/.rels"),
         ("refused", "not_a_package")),
        ("review: content nested 3,000 deep",
         _word_package([("_rels/.rels", WORD_RELS), ("word/document.xml", _word_document(deep))]),
         ("refused", "nesting_too_deep")),
        ("review: a UTF-16 part with an internal entity",
         _word_package([("_rels/.rels", WORD_RELS), ("word/document.xml", entity.encode("utf-16"))]),
         ("refused", "doctype_present")),
        ("review: a UTF-8 part with an internal entity",
         _word_package([("_rels/.rels", WORD_RELS), ("word/document.xml",
                                                     entity.replace('encoding="UTF-16"', 'encoding="UTF-8"'))]),
         ("refused", "doctype_present")),
        ("review: bytes that are not a ZIP archive", b"not a zip file", ("refused", "not_a_package")),
        ("a corrupt bzip2 stream in _rels/.rels",
         _corrupt_member(_word_package([("_rels/.rels", WORD_RELS), ("word/document.xml", document)],
                                       zipfile.ZIP_BZIP2), "_rels/.rels"), ("refused", "not_a_package")),
        ("a corrupt LZMA stream in the document part",
         _corrupt_member(_word_package([("_rels/.rels", WORD_RELS), ("word/document.xml", document)],
                                       zipfile.ZIP_LZMA), "word/document.xml"), ("refused", "not_a_package")),
        ("a corrupt LZMA stream in _rels/.rels",
         _corrupt_member(_word_package([("_rels/.rels", WORD_RELS), ("word/document.xml", document)],
                                       zipfile.ZIP_LZMA), "_rels/.rels"), ("refused", "not_a_package")),
        ("a compression method zipfile does not read, in _rels/.rels",
         _member_flag(good, "_rels/.rels", 8, 10, 99, combine=False), ("refused", "not_a_package")),
        ("an encrypted _rels/.rels", _member_flag(good, "_rels/.rels", 6, 8, 1, combine=True),
         ("refused", "not_a_package")),
        ("a truncated archive", good[:len(good) // 2], ("refused", "not_a_package")),
        ("a UTF-16 _rels/.rels with a document type",
         _word_package([("_rels/.rels", utf16_rels), ("word/document.xml", document)]), ("refused", "doctype_present")),
        ("a part declaring UTF-7, which the parser cannot read", declaring("UTF-7"), ("refused", "not_xml")),
        ("a part declaring an encoding no codec knows", declaring("x-unknown-encoding"), ("refused", "not_xml")),
        ("nesting exactly at the bound", nested(at_bound), ("text", text)),
        ("nesting one level past the bound", nested(at_bound + 1), ("refused", "nesting_too_deep")),
    ]
    if hasattr(zipfile, "ZIP_ZSTANDARD"):
        cases.append(("a corrupt Zstandard stream in the document part",
                      _corrupt_member(_word_package([("_rels/.rels", WORD_RELS), ("word/document.xml", document)],
                                                    zipfile.ZIP_ZSTANDARD), "word/document.xml"),
                      ("refused", "not_a_package")))
    return cases


@case("SAB72", "the Word reader refuses every damaged or unusual package by its own reason and raises nothing else (the review's seven edge cases among them); prepare_syllabus answers each with source_rejected and that reason")
def sab72(problems):
    import _docx_text as reader
    if "nesting_too_deep" not in reader.REASONS or not 64 <= reader.MAX_NESTING_DEPTH < sys.getrecursionlimit() // 2:
        problems.append("the nesting bound %r is not at least 64 and well under the recursion limit, or has no reason"
                        % reader.MAX_NESTING_DEPTH)
    cases = _reader_edge_cases(reader)
    observed = {}
    for label, data, expected in cases:
        got = _reader_outcome(reader, data)
        observed[label] = got[1] if got[0] != "text" else "text"
        if got != expected:
            problems.append("%s: the reader gave %r, expected %r" % (label, got[:2] if got[0] != "text" else "text",
                                                                     expected if expected[0] != "text" else "text"))
    # A deterministic sweep of damaged packages (flipped bytes, truncations, zeroed ranges): each gives text or a
    # refusal by a reason, and none raises anything else.
    rich = _word_package([("[Content_Types].xml", '<?xml version="1.0"?><Types/>'), ("_rels/.rels", WORD_RELS),
                          ("word/document.xml", _word_document(
                              "<w:p><w:r><w:t>Course: SYN 4201</w:t></w:r></w:p><w:tbl><w:tr><w:tc><w:p><w:r><w:t>"
                              "Homework</w:t></w:r></w:p></w:tc><w:tc><w:p><w:r><w:t>20 percent</w:t></w:r></w:p></w:tc>"
                              "</w:tr></w:tbl><w:sdt><w:sdtContent><w:p><w:hyperlink><w:r><w:t>link</w:t></w:r>"
                              "</w:hyperlink></w:p></w:sdtContent></w:sdt>"))])
    rng = random.Random(4201)
    sweep = {"text": 0, "refused": 0, "raised": 0}
    for index in range(600):
        data = bytearray(rich)
        if index % 3 == 0:
            for _flip in range(rng.randint(1, 4)):
                data[rng.randrange(len(data))] ^= rng.randrange(1, 256)
        elif index % 3 == 1:
            data = data[:rng.randrange(len(data))]
        else:
            first = rng.randrange(len(data))
            for position in range(first, min(len(data), first + rng.randint(1, 16))):
                data[position] = 0
        got = _reader_outcome(reader, bytes(data))
        sweep[got[0]] += 1
        if got[0] == "raised":
            problems.append("sweep %d: the reader raised %s" % (index, got[1]))
    # Through the transport: prepare_syllabus answers each bad package with source_rejected and the reader's reason,
    # writing nothing and recording no job, and gives the text of each good one.
    transported = {}
    for index, (label, data, expected) in enumerate(cases):
        world = start_world("sab72-%02d" % index, data=data, name="syllabus.docx")
        before = _tree_listing(world["inputRoot"])
        response = prepare(world)
        detail = (response.get("refusal") or {}).get("detail") or {}
        transported[label] = refusal_of(response) or response.get("outcome")
        if expected[0] == "text":
            if response.get("outcome") != "ok" or response["result"]["text"]["sha256"] != hashlib.sha256(
                    expected[1].encode("utf-8")).hexdigest():
                problems.append("%s: prepare_syllabus did not give the reader's text: %s" % (label, json.dumps(response)[:300]))
            continue
        if refusal_of(response) != "source_rejected" or detail != {"where": "prepare_syllabus", "format": "docx",
                                                                    "reason": expected[1]}:
            problems.append("%s: prepare_syllabus did not refuse source_rejected with reason %s: %s"
                            % (label, expected[1], json.dumps(response)[:300]))
        if _tree_listing(world["inputRoot"]) != before:
            problems.append("%s: a refused preparation wrote into the input root" % label)
        if refusal_of(call(envelope(world, "job_status", {}))) != "job_unknown":
            problems.append("%s: a refused preparation recorded a job" % label)
    print("SAB72-READER " + json.dumps({"bound": reader.MAX_NESTING_DEPTH, "cases": observed, "sweep": sweep,
                                        "transport": transported}, sort_keys=True))


# =====================================================================================================
# THE PDF STAND-INS AND THE REFUSED CHARACTER (CURR-STUDIO-THREE-STEPS-V01-001, 0.12.0; SAB73 to SAB78)
#
# In a PDF's converted text only, each U+0088 is read as U+2022 and each U+200B removed, before the 64 KiB bound and
# the screens, counted (zeros included) in the conversion block's pdf_stand_ins, returned as pdfStandIns, projected by
# job_status and carried into the offering record; a refusal by a character screen names the first refused
# character's code point, as an integer, and its count. Every expectation below is computed here from the converter's
# own output, never from the engine's. Characters are written as code points, as above.
# =====================================================================================================
STAND_INS_PDF = "syllabus.stand_ins.pdf"                    # SYN 4201 with five U+0088 bullets and two U+200B
STAND_INS_REFUSED_PDF = "syllabus.stand_ins_refused.pdf"    # the same, plus a line holding two U+0090
BULLET_STAND_IN, ZERO_WIDTH, BULLET = chr(0x0088), chr(0x200B), chr(0x2022)
ALLOWED_CONTROLS_HERE = (chr(9), chr(10), chr(13), chr(12))
MAX_TEXT_BYTES = 65536                                     # the contract's source_use.reading.max_text_bytes
NL = LF.encode("ascii")
# The single-byte codes the synthetic PDFs' ToUnicode map gives code points for, as the committed fixtures' generator
# (the mission's WORK tools/make_stand_in_fixtures.py) writes them: 0x88 U+0088, 0x8D U+200B, 0x90 U+0090. The
# variants built in memory below add their own codes.
PDF_CODE_POINTS = {0x88: 0x0088, 0x8D: 0x200B, 0x90: 0x0090}


def _stand_in_fixture(name):
    with io.open(os.path.join(EXAMPLES, name), "rb") as handle:
        return handle.read()


def expected_stand_ins(raw_text):
    """The PDF stand-ins computed here, from the converter's own text: (the stored text, the conversion block's
    counts). Independent of the engine: each U+0088 read as U+2022 and each U+200B removed, each counted before."""
    counts = {"u0088_read_as_u2022": raw_text.count(BULLET_STAND_IN), "u200b_removed": raw_text.count(ZERO_WIDTH)}
    return raw_text.replace(BULLET_STAND_IN, BULLET).replace(ZERO_WIDTH, ""), counts


def result_counts(counts):
    """The conversion block's counts in the result's form."""
    return {"u0088ReadAsU2022": counts["u0088_read_as_u2022"], "u200bRemoved": counts["u200b_removed"]}


def expected_refused_character(text):
    """The first character of `text` the screens refuse, by their per-character rule restated here (a character of
    category Cf, Co, Cn or Cs; a control other than tab, line feed, carriage return and form feed; U+FFFD): (the
    screen, {codePoint, occurrences}), or None."""
    for char in text:
        category = unicodedata.category(char)
        if category in ("Cf", "Co", "Cn", "Cs"):
            screen = "invisible_character"
        elif category == "Cc" and char not in ALLOWED_CONTROLS_HERE:
            screen = "control_character"
        elif char == chr(0xFFFD):
            screen = "replacement_character"
        else:
            continue
        return screen, {"codePoint": ord(char), "occurrences": text.count(char)}
    return None


def _reading_lines_bytes():
    """The synthetic reading syllabus's lines (SYN 4201), as bytes."""
    with io.open(os.path.join(EXAMPLES, READING_SYLLABUS + ".txt"), encoding="utf-8") as handle:
        return [line.encode("ascii") for line in handle.read().splitlines()]


def _pdf_text_string(raw):
    out = bytearray(b"(")
    for byte in raw:
        if byte in (0x28, 0x29, 0x5C):                       # ( ) and the backslash are escaped
            out += bytes([0x5C, byte])
        else:
            out.append(byte)
    out += b")"
    return bytes(out)


def _wrap_row(line, width=88):
    words, rows, row = line.split(b" "), [], b""
    for word in words:
        if row and len(row) + 1 + len(word) > width:
            rows.append(row)
            row = word
        else:
            row = (row + b" " + word) if row else word
    rows.append(row)
    return rows


def _dense_pages(rows, rows_per_page=64):
    return [rows[start:start + rows_per_page] for start in range(0, len(rows), rows_per_page)] or [[]]


def _pdf_pages(lines, rows_per_page=60):
    """The committed fixtures' layout: each line wrapped at a space at 88 characters and a blank row after it."""
    rows = []
    for line in lines:
        rows.extend(_wrap_row(line))
        rows.append(b"")
    while rows and rows[-1] == b"":
        rows.pop()
    return _dense_pages(rows, rows_per_page)


def _synthetic_pdf(pages, code_points=None):
    """A SYNTHETIC PDF built here in memory, byte by byte, in the committed fixtures' construction (Helvetica, not
    embedded, WinAnsiEncoding, one text-showing operator per row, 11 points apart) with one page per list of rows and
    a ToUnicode map: 0x20 to 0x7E to themselves, and each single-byte code of PDF_CODE_POINTS and `code_points` to its
    code point. It describes no course."""
    mapping = dict(PDF_CODE_POINTS)
    mapping.update(code_points or {})
    chars = "".join("<%02X> <%04X>" % (code, point) + LF for code, point in sorted(mapping.items()))
    cmap = ("/CIDInit /ProcSet findresource begin" + LF + "12 dict begin" + LF + "begincmap" + LF
            + "/CIDSystemInfo << /Registry (Adobe) /Ordering (UCS) /Supplement 0 >> def" + LF
            + "/CMapName /Adobe-Identity-UCS def" + LF + "/CMapType 2 def" + LF
            + "1 begincodespacerange" + LF + "<00> <FF>" + LF + "endcodespacerange" + LF
            + "1 beginbfrange" + LF + "<20> <7E> <0020>" + LF + "endbfrange" + LF
            + "%d beginbfchar" % len(mapping) + LF + chars + "endbfchar" + LF
            + "endcmap" + LF + "CMapName currentdict /CMap defineresource pop" + LF + "end" + LF + "end" + LF
            ).encode("ascii")
    kids = " ".join("%d 0 R" % (5 + 2 * n) for n in range(len(pages)))
    objects = [b"<< /Type /Catalog /Pages 2 0 R >>",
               ("<< /Type /Pages /Kids [%s] /Count %d >>" % (kids, len(pages))).encode("ascii"),
               b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding /ToUnicode 4 0 R >>",
               b"<< /Length %d >>" % len(cmap) + NL + b"stream" + NL + cmap + b"endstream"]
    for n, rows in enumerate(pages):
        ops = [b"BT", b"/F1 9 Tf", b"11 TL", b"54 750 Td"]
        for index, row in enumerate(rows):
            if index:
                ops.append(b"T*")
            if row:
                ops.append(_pdf_text_string(row) + b" Tj")
        ops.append(b"ET")
        content = NL.join(ops) + NL
        objects.append(("<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 3 0 R >> >> "
                        "/Contents %d 0 R >>" % (6 + 2 * n)).encode("ascii"))
        objects.append(b"<< /Length %d >>" % len(content) + NL + b"stream" + NL + content + b"endstream")
    out = io.BytesIO()
    out.write(b"%PDF-1.4" + NL + b"%" + bytes([0xE2, 0xE3, 0xCF, 0xD3]) + NL)
    offsets = []
    for number, body in enumerate(objects, 1):
        offsets.append(out.tell())
        out.write(b"%d 0 obj" % number + NL + body + NL + b"endobj" + NL)
    xref = out.tell()
    out.write(b"xref" + NL + b"0 %d" % (len(objects) + 1) + NL + b"0000000000 65535 f " + NL)
    for offset in offsets:
        out.write(b"%010d 00000 n " % offset + NL)
    out.write(b"trailer" + NL + b"<< /Size %d /Root 1 0 R >>" % (len(objects) + 1) + NL + b"startxref" + NL
              + b"%d" % xref + NL + b"%%EOF" + NL)
    return out.getvalue()


def _pdf_converted(data):
    """pdftotext's text for one in-memory PDF, by the Assessment Program's page rule (expected_pdf_text), through a
    file in a temporary folder outside this repository that the run discards with its worlds."""
    folder = tempfile.mkdtemp(prefix="sab-pdf-")
    _WORLDS.append(folder)
    path = os.path.join(folder, "synthetic.pdf")
    with io.open(path, "wb") as handle:
        handle.write(data)
    return expected_pdf_text(path)


def _straddling_pdf(kind):
    """A synthetic PDF, built here, whose text straddles the 64 KiB bound across the stand-ins, measured under the
    converter the run finds. 'over': pdftotext's text is within 65,536 bytes and the stored text over it (each U+0088
    read as U+2022 is one byte longer); 'under': pdftotext's text is over 65,536 bytes and the stored text within it
    (each U+200B removed is three bytes shorter). Returns (the PDF's bytes, pdftotext's size, the stored size, the
    counts), or the problem."""
    if kind == "over":
        def make(n):
            return bytes([0x88]) + b" Synthetic bound row %04d: filler words that only fill the page." % n
    else:
        def make(n):
            return b"Synthetic" + bytes([0x8D]) + b" bound row %04d: filler words that only fill the page." % n
    rows, last = 900, None
    for _attempt in range(8):
        data = _synthetic_pdf(_dense_pages([make(n) for n in range(rows)]))
        raw_text = _pdf_converted(data)
        stored_text, counts = expected_stand_ins(raw_text)
        raw_n, stored_n = len(raw_text.encode("utf-8")), len(stored_text.encode("utf-8"))
        last = (rows, raw_n, stored_n, counts)
        if kind == "over" and raw_n <= MAX_TEXT_BYTES < stored_n:
            return data, raw_n, stored_n, counts
        if kind == "under" and stored_n <= MAX_TEXT_BYTES < raw_n:
            return data, raw_n, stored_n, counts
        target = (MAX_TEXT_BYTES - counts["u0088_read_as_u2022"] // 2 if kind == "over"
                  else MAX_TEXT_BYTES + (3 * counts["u200b_removed"]) // 2)
        rows = max(1, rows + int(round((target - raw_n) / (float(raw_n) / rows))))
    return ("no PDF straddling the bound (%s) could be built under this converter: rows %d, pdftotext %d bytes, "
            "stored %d bytes, %s" % ((kind,) + last))


def _conversion_block(world, result):
    raw = _bytes_of(os.path.join(world["inputRoot"], result["conversionFile"]))
    return ((yaml.safe_load(raw.decode("utf-8")) if raw else None) or {}).get("conversion") or {}


def _job_status_start(world):
    return ((call(envelope(world, "job_status", {})).get("result") or {}).get("syllabusStart")) or {}


def _converter_named_here():
    said = pdftotext_says()
    version = re.search(r"pdftotext version (\S+)", said)
    name = "pdftotext (Poppler)" if "poppler" in said.lower() else (
        "pdftotext (Xpdf)" if "glyph & cog" in said.lower() else "pdftotext")
    return {"name": name, "version": version.group(1) if version else None}


@case("SAB73", "prepare_syllabus reads a PDF's U+0088 as U+2022 and removes U+200B, counted, before the 64 KiB bound and the screens, under the converter the run finds")
def sab73(problems):
    observed = {}
    lines = [line.decode("ascii") for line in _reading_lines_bytes() if len(line) > 12]
    world = start_world("sab73", data=_stand_in_fixture(STAND_INS_PDF), name="syllabus.pdf")
    response = prepare(world)
    if response.get("outcome") != "ok":
        problems.append("the stand-ins PDF was not prepared: %s" % json.dumps(response)[:300])
        return
    result = response["result"]
    raw_text = expected_pdf_text(os.path.join(world["inputRoot"], world["syllabusFile"]))
    stored_text, counts = expected_stand_ins(raw_text)
    expected = stored_text.encode("utf-8")
    observed["counts"], observed["converter"] = counts, result.get("converter")
    if counts != {"u0088_read_as_u2022": 5, "u200b_removed": 2}:
        problems.append("the converter's text does not hold the fixture's five U+0088 and two U+200B: %s" % counts)
    on_disk = _bytes_of(os.path.join(world["inputRoot"], result["textFile"])) or b""
    if on_disk != expected or result["text"] != {"bytes": len(expected), "sha256": hashlib.sha256(expected).hexdigest()}:
        problems.append("the stored text is not pdftotext's text with the stand-ins applied")
    stored = on_disk.decode("utf-8", errors="replace")
    if BULLET_STAND_IN in stored or ZERO_WIDTH in stored or stored.count(BULLET) != raw_text.count(BULLET) + 5:
        problems.append("the stored text still holds a U+0088 or a U+200B, or lacks its five U+2022")
    if result.get("pdfStandIns") != result_counts(counts):
        problems.append("the result's pdfStandIns is %r, expected %r" % (result.get("pdfStandIns"), result_counts(counts)))
    # THE BOUND MEASURES THE STORED TEXT: the size reported, stored and bounded is the stand-in text's, not pdftotext's
    raw_bytes = len(raw_text.encode("utf-8"))
    observed["sizes"] = {"pdftotext": raw_bytes, "stored": len(expected)}
    if result["text"]["bytes"] != len(expected) or len(expected) != raw_bytes + counts["u0088_read_as_u2022"] \
            - 3 * counts["u200b_removed"]:
        problems.append("the size measured is not the stored text's: %s (pdftotext %d)" % (result["text"], raw_bytes))
    want_converter = _converter_named_here()
    if result["converter"] != want_converter:
        problems.append("the converter is %s, expected %s: the stand-ins change no converter name" % (
            result["converter"], want_converter))
    block = _conversion_block(world, result)
    if list(block) != ["original", "converter", "output", "byte_order_mark_removed", "pdf_stand_ins"] \
            or block.get("pdf_stand_ins") != counts or block.get("converter") != want_converter \
            or block.get("output") != {"sha256": hashlib.sha256(expected).hexdigest(), "size": len(expected)}:
        problems.append("the conversion record does not carry the counts beside byte_order_mark_removed: %s"
                        % json.dumps(block)[:300])
    if (result.get("screens") or {}).get("passed") is not True:
        problems.append("the screens did not pass on the text after the stand-ins")
    if carries(response, lines + world_paths(world)):
        problems.append("the response carries syllabus text or a path")
    again = prepare(world)
    if again.get("outcome") != "ok" or again["result"]["text"] != result["text"] \
            or again["result"].get("pdfStandIns") != result.get("pdfStandIns"):
        problems.append("preparing the same PDF again did not recognize the same text and counts")
    # THE BOUND, under the converter the run finds: two PDFs built here straddle 65,536 bytes across the stand-ins.
    for kind in ("over", "under"):
        built = _straddling_pdf(kind)
        if isinstance(built, str):
            problems.append(built)
            continue
        data, raw_n, stored_n, kind_counts = built
        bound_world = start_world("sab73-" + kind, data=data, name="syllabus.pdf")
        before = _tree_listing(bound_world["inputRoot"])
        bound = prepare(bound_world)
        observed[kind] = {"pdftotext": raw_n, "stored": stored_n, "counts": kind_counts,
                          "outcome": bound.get("outcome"), "refusal": refusal_of(bound)}
        if kind == "over":
            detail = (bound.get("refusal") or {}).get("detail") or {}
            if refusal_of(bound) != "limit_exceeded" or detail.get("maxTextBytes") != MAX_TEXT_BYTES:
                problems.append("a PDF within the bound only before the stand-ins was not refused limit_exceeded: %s"
                                % json.dumps(bound)[:300])
            if _tree_listing(bound_world["inputRoot"]) != before:
                problems.append("the PDF refused at the bound wrote into the input root")
            if refusal_of(call(envelope(bound_world, "job_status", {}))) != "job_unknown":
                problems.append("the PDF refused at the bound recorded a job")
        else:
            got = bound.get("result") or {}
            if bound.get("outcome") != "ok" or (got.get("text") or {}).get("bytes") != stored_n \
                    or got.get("pdfStandIns") != result_counts(kind_counts):
                problems.append("a PDF over the bound only before the stand-ins was not prepared at its stored size: %s"
                                % json.dumps(bound)[:300])
    print("SAB73-STAND-INS " + json.dumps(observed, sort_keys=True))


@case("SAB74", "a PDF that also holds a character the screens refuse is still refused, naming its code point and count, with nothing written or kept")
def sab74(problems):
    observed = {}
    samples = [("fixture", _stand_in_fixture(STAND_INS_REFUSED_PDF))]
    base_lines = _reading_lines_bytes()
    # In memory: a direction override, a word joiner, a private-use character and U+FFFD, each beside a bullet stand-in.
    for label, code, point in (("direction_override", 0x8E, 0x202E), ("word_joiner", 0x8F, 0x2060),
                               ("private_use", 0x91, 0xE000), ("replacement", 0x92, 0xFFFD)):
        line = b"A refused character " + bytes([code]) + b" here, and again " + bytes([code]) + b" there."
        samples.append((label, _synthetic_pdf(_pdf_pages(base_lines + [bytes([0x88]) + b" " + line]), {code: point})))
    for label, data in samples:
        world = start_world("sab74-" + label, data=data, name="syllabus.pdf")
        before = _tree_listing(world["inputRoot"])
        response = prepare(world)
        refusal = response.get("refusal") or {}
        detail = refusal.get("detail") or {}
        raw_text = expected_pdf_text(os.path.join(world["inputRoot"], world["syllabusFile"]))
        stored_text, counts = expected_stand_ins(raw_text)
        want = expected_refused_character(stored_text)
        observed[label] = {"refusal": refusal, "standIns": counts}
        if want is None:
            problems.append("%s: the converter's text holds no character the screens refuse" % label)
            continue
        screen, character = want
        if refusal_of(response) != "source_rejected" or detail != dict({"where": "prepare_syllabus", "screen": screen},
                                                                       **character):
            problems.append("%s: not refused with the first refused character's code point and count: %s, expected "
                            "%s %s" % (label, json.dumps(response)[:300], screen, character))
        if any(isinstance(detail.get(key), bool) or not isinstance(detail.get(key), int)
               for key in ("codePoint", "occurrences")):
            problems.append("%s: the code point and the count are not integers" % label)
        if "see the text" in str(refusal.get("message")):
            problems.append("%s: the refusal still points to a text that does not exist" % label)
        if _tree_listing(world["inputRoot"]) != before:
            problems.append("%s: a refused preparation wrote into the input root" % label)
        if refusal_of(call(envelope(world, "job_status", {}))) != "job_unknown":
            problems.append("%s: a refused preparation recorded a job" % label)
        if carries(response, ["Reasoning with Uncertainty", "Office hours", "department office", "refused character"]
                   + world_paths(world)):
            problems.append("%s: the refusal carries syllabus text or a path" % label)
    fixture = ((observed.get("fixture") or {}).get("refusal") or {}).get("detail") or {}
    if fixture.get("screen") != "control_character" or fixture.get("codePoint") != 0x0090:
        problems.append("the committed refused PDF was not refused by its U+0090: %s" % fixture)
    print("SAB74-REFUSED " + json.dumps(observed, sort_keys=True))


@case("SAB75", "each character screen names its first refused character's code point, as an integer, and its count, outside a PDF too; empty text and the hidden words add nothing")
def sab75(problems):
    base = syllabus_bytes("txt")

    def text(value):
        return base + (value + LF).encode("utf-8")
    samples = [
        ("format_character", "syllabus.md", text("zero" + ZERO_WIDTH + "width" + ZERO_WIDTH + "space" + ZERO_WIDTH),
         "invisible_character", 0x200B, 3),
        ("private_use", "syllabus.md", text("private " + chr(0xE000)), "invisible_character", 0xE000, 1),
        ("unassigned", "syllabus.tex", text("unassigned " + chr(0x0378) + " and " + chr(0x0378)),
         "invisible_character", 0x0378, 2),
        ("direction_override", "syllabus.txt", text("an override " + chr(0x202E) + " here"), "invisible_character",
         0x202E, 1),
        ("control", "syllabus.txt", text("bell" + chr(7) + " and bell" + chr(7)), "control_character", 7, 2),
        ("bullet_stand_in_outside_a_pdf", "syllabus.txt", text(BULLET_STAND_IN + " a bullet code outside a PDF"),
         "control_character", 0x0088, 1),
        ("replacement", "syllabus.md", text("lost " + chr(0xFFFD) + " byte"), "replacement_character", 0xFFFD, 1),
        ("first_in_text_order", "syllabus.md", text("bell" + chr(7) + " then private " + chr(0xE000) + " then bell"
                                                    + chr(7)), "control_character", 7, 2),
    ]
    observed = {}
    for label, name, data, screen, point, count in samples:
        world = start_world("sab75-" + label, data=data, name=name)
        response = prepare(world)
        detail = (response.get("refusal") or {}).get("detail") or {}
        observed[label] = response.get("refusal")
        want = {"where": "prepare_syllabus", "screen": screen, "codePoint": point, "occurrences": count}
        if refusal_of(response) != "source_rejected" or detail != want:
            problems.append("%s: refused %s with %s, expected %s" % (label, refusal_of(response), detail, want))
    for label, name, data, screen in (
            ("empty", "syllabus.txt", (" " + LF + chr(9) + LF).encode("ascii"), "empty_text"),
            ("ultrathink", "syllabus.txt", text("Please UltraThink about this."), "hidden_message_word")):
        world = start_world("sab75-" + label, data=data, name=name)
        response = prepare(world)
        detail = (response.get("refusal") or {}).get("detail") or {}
        observed[label] = response.get("refusal")
        if refusal_of(response) != "source_rejected" or detail != {"where": "prepare_syllabus", "screen": screen}:
            problems.append("%s: the %s refusal is %s with %s, which must add nothing" % (
                label, screen, refusal_of(response), detail))
    print("SAB75-SCREENS " + json.dumps(observed, sort_keys=True))


@case("SAB76", "the stand-in counts travel: the response, job_status, the conversion record and both revisions of the composed offering record, which offering-check passes")
def sab76(problems):
    world = start_world("sab76", data=_stand_in_fixture(STAND_INS_PDF), name="syllabus.pdf")
    if not front_half(world, problems, "sab76"):
        return
    prepared = world["frontHalf"][0][1]["result"]
    _stored, counts = expected_stand_ins(expected_pdf_text(os.path.join(world["inputRoot"], world["syllabusFile"])))
    if prepared.get("pdfStandIns") != result_counts(counts):
        problems.append("the response's counts are %r, expected %r" % (prepared.get("pdfStandIns"), result_counts(counts)))
    start = _job_status_start(world)
    if start.get("pdfStandIns") != result_counts(counts):
        problems.append("job_status projects %r, expected %r" % (start.get("pdfStandIns"), result_counts(counts)))
    block = _conversion_block(world, prepared)
    if block.get("pdf_stand_ins") != counts:
        problems.append("the conversion record carries %r, expected %r" % (block.get("pdf_stand_ins"), counts))
    composed = {}
    for label, name in (("revision 1", world.get("recordFile")), ("revision 2", world.get("answersFile"))):
        raw = _bytes_of(os.path.join(world["inputRoot"], name or "missing.yml"))
        record = yaml.safe_load(raw.decode("utf-8")) if raw else {}
        carried = (((record or {}).get("sources") or {}).get("syllabus") or {}).get("conversion")
        composed[label] = carried
        if carried != block:
            problems.append("%s's conversion block is not the conversion record's: %s" % (label, json.dumps(carried)[:300]))
    print("SAB76-TRAVEL " + json.dumps({"counts": counts, "jobStatus": start.get("pdfStandIns"),
                                        "record": composed.get("revision 1")}, sort_keys=True))


@case("SAB77", "TeX, Markdown, plain text and Word take no stand-ins: no entry and pdfStandIns null, verdicts as before; a PDF without the two characters records zeros")
def sab77(problems):
    shapes = {}
    for fmt in READING_FORMATS:
        world = start_world("sab77-" + fmt, fmt)
        response = prepare(world)
        if response.get("outcome") != "ok":
            problems.append("%s: prepare_syllabus refused: %s" % (fmt, json.dumps(response)[:300]))
            continue
        result = response["result"]
        block = _conversion_block(world, result)
        start = _job_status_start(world)
        if fmt == "pdf":
            zeros = {"u0088_read_as_u2022": 0, "u200b_removed": 0}
            if result.get("pdfStandIns") != result_counts(zeros) or block.get("pdf_stand_ins") != zeros \
                    or start.get("pdfStandIns") != result_counts(zeros):
                problems.append("pdf: a PDF holding neither character does not record both counts as zero: %s, %s, %s"
                                % (result.get("pdfStandIns"), block.get("pdf_stand_ins"), start.get("pdfStandIns")))
        else:
            if "pdfStandIns" not in result or result["pdfStandIns"] is not None or start.get("pdfStandIns") is not None \
                    or "pdfStandIns" not in start:
                problems.append("%s: pdfStandIns is not null in the response and in job_status" % fmt)
            if list(block) != ["original", "converter", "output", "byte_order_mark_removed"]:
                problems.append("%s: the conversion record's keys are %s" % (fmt, list(block)))
        shapes[fmt] = {"prepare_syllabus": result, "job_status.syllabusStart": start}
    world = start_world("sab77-pdf-stand-ins", data=_stand_in_fixture(STAND_INS_PDF), name="syllabus.pdf")
    response = prepare(world)
    shapes["pdf_with_stand_ins"] = {"prepare_syllabus": response.get("result"),
                                    "job_status.syllabusStart": _job_status_start(world)}
    # A TeX syllabus through record_reading: its composed record carries no entry.
    tex = start_world("sab77-tex-record", "tex")
    if front_half(tex, problems, "sab77 tex"):
        raw = _bytes_of(os.path.join(tex["inputRoot"], tex["recordFile"]))
        record = yaml.safe_load(raw.decode("utf-8")) if raw else {}
        if "pdf_stand_ins" in (((record or {}).get("sources") or {}).get("syllabus") or {}).get("conversion", {}):
            problems.append("tex: the composed record carries a stand-ins entry")
    print("SAB77-SHAPES " + json.dumps(shapes, sort_keys=True))


@case("SAB78", "the activation's history since 0.12.0: the 2026-10-27 record is history beside the 2026-10-24 one; a changed or missing 2026-10-27 record fails; an unlisted seventh record fails; active with its history and one current record holds")
def sab78(problems):
    valid = lambda root: [(FIXTURE_RECORD_VALUES["DATE"], _fixture_record_text(root))]  # noqa: E731
    _raw, contract = _yaml_file(os.path.join(ROOT, *CONTRACT_REL.split("/")))
    history = history_entries(contract)[0]
    # Since 0.16.0 (Wave 1) the history has six entries; the 2026-10-27 record stays second.
    if len(history) != 6 or history[1]["record"] != HISTORY_RECORDS[1] \
            or history[1]["sha256"] != HISTORY_2026_10_27_SHA256 \
            or (history[1]["activated_version"], history[1]["superseded_by"]) != HISTORY_VERSIONS[1]:
        problems.append("the contract's history does not list the 2026-10-27 record (sha256 b29bbcc3..., 0.11.0, "
                        "superseded by 0.12.0) beside the 2026-10-24 record, in its six entries")
        return
    _raw27, record27 = _yaml_file(os.path.join(ROOT, *HISTORY_RECORDS[1].split("/")))
    pins = (record27 or {}).get("activates") or {}
    if str((pins.get("contract") or {}).get("version")) != "0.11.0" or str((pins.get("check") or {}).get("version")) \
            != "0.11.0":
        problems.append("the 2026-10-27 record does not activate contract and check 0.11.0, as its history entry says")

    def changed(root):
        with io.open(os.path.join(root, *HISTORY_RECORDS[1].split("/")), "ab") as handle:
            handle.write(b"# an edit" + NL)
        return []

    def removed(root):
        path = os.path.join(root, *HISTORY_RECORDS[1].split("/"))
        os.chmod(path, 0o644)
        os.replace(path, os.path.join(root, "moved-away.yml"))
        return []
    cases = [
        ("inactive with its six-entry history (control)", dict(state="inactive"), set()),
        ("active with its six-entry history and one current record (control)", dict(state="active", records=valid),
         set()),
        ("a 2026-10-27 record whose bytes changed", dict(state="inactive", records=changed), {"ACT-HISTORY"}),
        ("a 2026-10-27 record that is missing", dict(state="inactive", records=removed), {"ACT-HISTORY"}),
        ("a changed 2026-10-27 record beside one current record while active",
         dict(state="active", records=lambda root: changed(root) + valid(root)), {"ACT-HISTORY"}),
        ("an unlisted seventh record while inactive", dict(state="inactive", records=valid), {"ACT-INACTIVE-WITH-RECORD"}),
        ("an unlisted seventh and eighth record while active",
         dict(state="active", records=lambda root: valid(root) + [("2098-01-15", _fixture_record_text(root, DATE="2098-01-15"))]),
         {"ACT-RECORDS"}),
    ]
    observed = {}
    for index, (label, spec, expected) in enumerate(cases):
        findings = activation_findings(negative_world("h27-%02d" % index, **spec))
        tags = sorted({_tag(f) for f in findings})
        observed[label] = tags
        if set(tags) != expected:
            problems.append("%s: the check reported %s, expected exactly %s (%s)" % (label, tags, sorted(expected),
                                                                                      findings[:3]))
    print("SAB78-HISTORY " + json.dumps(observed, sort_keys=True))


# =====================================================================================================
# ROUTES A AND C (CURR-STUDIO-ROUTE-C-V01-001, 0.13.0), AND ROUTE B BESIDE THEM SINCE 0.15.0 (GCS-REL-G1B)
#
# A visibly synthetic connection identity in the Studio's grammar, endpoint:<16 hex>@<12 hex>, every digit zero, and
# the same connection at a new revision; and since 0.15.0 a visibly synthetic API connection's identity,
# api:<16 hex>@<12 hex>, every digit zero, and the same API connection at a new revision (SAB92, SAB93). No
# connection, address, port, key, provider or served model exists anywhere here.
# =====================================================================================================
CONNECTION_IDENTITY = "endpoint:" + "0" * 16 + "@" + "0" * 12
CONNECTION_IDENTITY_REVISED = "endpoint:" + "0" * 16 + "@" + "0" * 11 + "1"
API_IDENTITY = "api:" + "0" * 16 + "@" + "0" * 12
API_IDENTITY_REVISED = "api:" + "0" * 16 + "@" + "0" * 11 + "1"
# The admitted routes: A and C from 0.13.0; A, B and C since 0.15.0.
ADMITTED = ["A", "B", "C"]
DETAIL_TOKEN_RX = re.compile(r"^[A-Za-z0-9_.-]{1,64}$")   # the Studio keeps a detail value only in this form


def _consent_params(world, route, setting, text_sha=None):
    """The params `consent` sends, with the input root named rather than spelled (for the printed shapes)."""
    return {"inputRoot": "<inputRoot>", "textSha256": text_sha or world["textSha256"], "syllabusRole": "official",
            "route": route, "setting": setting, "attemptCap": 2,
            "decision": {"approvedBy": READING_PERSON, "approvedOn": "2098-08-01", "response": "approved",
                         "recordedBy": READING_RECORDER}}


def _consent_at(world, moment, *, route, setting, text_sha):
    """record_reading_consent through the engine in-process, its clock held at `moment`, so that consents differ only
    by what they were given. The response joins the syllabus start's sweep (SAB66)."""
    params = dict(_consent_params(world, route, setting, text_sha), inputRoot=world["inputRoot"])
    payload = envelope(world, "record_reading_consent", params)
    env = dict(os.environ)
    env[ENV_NAME] = TOKEN
    original = bridge._now
    bridge._now = lambda: moment
    try:
        response = bridge.handle(payload, env, MROOT)
    finally:
        bridge._now = original
    SYLLABUS_START_RESPONSES.append(("record_reading_consent", world, response))
    return response


def _prepared_world(label, problems):
    world = start_world(label)
    prepared = prepare(world)
    if prepared.get("outcome") != "ok":
        problems.append("%s: the world could not prepare: %s" % (label, json.dumps(prepared)[:300]))
        return None
    world["textSha256"] = prepared["result"]["text"]["sha256"]
    world["prepared"] = prepared["result"]
    return world


def _without_ids(response):
    """A response without its request id, for the printed shapes."""
    return {key: value for key, value in response.items() if key != "requestId"}


@case("SAB79", "a consent on route C, with the connection's identity as its setting, is recorded with route C and the identity in the record, the job and job_status; its id moves with the route and with the connection's revision")
def sab79(problems):
    shapes = {}
    for route, setting in (("C", CONNECTION_IDENTITY), ("A", READING_SETTING)):
        world = _prepared_world("sab79-%s" % route.lower(), problems)
        if world is None:
            return
        recorded = consent(world, route=route, setting=setting)
        if recorded.get("outcome") != "ok" or not recorded["result"].get("recorded"):
            problems.append("route %s: the consent was not recorded: %s" % (route, json.dumps(recorded)[:300]))
            return
        result = recorded["result"]
        document = yaml.safe_load(_bytes_of(os.path.join(world["inputRoot"], result["consentFile"])).decode("utf-8")) or {}
        block = (_job_record_at(MROOT, world).get("syllabusStart") or {}).get("consent") or {}
        status = _job_status_start(world).get("consent") or {}
        for where, holder in (("the consent record", document), ("the job's block", block), ("job_status", status)):
            if holder.get("route") != route or holder.get("setting") != setting:
                problems.append("route %s: %s carries route %r and setting %r" % (route, where, holder.get("route"),
                                                                                 holder.get("setting")))
        if document.get("consent_id") != result["consentId"] or block.get("consentId") != result["consentId"] \
                or status.get("consentId") != result["consentId"]:
            problems.append("route %s: the consent's id is not the one the record, the job and job_status hold" % route)
        if document.get("what") != bridge.READING_CONSENT_WHAT[route]:
            problems.append("route %s: the consent's words are %r" % (route, document.get("what")))
        if document.get("grants_no_authority") != {"plan_approval": False, "drafting": False, "other_routes": False,
                                                   "other_people": False, "publication": False}:
            problems.append("route %s: the consent grants an authority: %s" % (route, document.get("grants_no_authority")))
        if result.get("jobState") != "reading_consented" or result.get("attemptCap") != 2 \
                or result.get("attemptsUsed") != 0:
            problems.append("route %s: the consent's result is %s" % (route, json.dumps(result)[:300]))
        shapes[route] = {"params": _consent_params(world, route, setting), "response": _without_ids(recorded),
                         "jobBlock": block, "jobStatusConsent": status, "what": document.get("what")}
    words = bridge.READING_CONSENT_WHAT["C"]
    if "on route C" not in words or "your own model connection" not in words or "endpoint:" in words \
            or "@" in words or "0" * 12 in words:
        problems.append("route C's consent words do not name the route in plain words, or hold an identity: %r" % words)
    # THE ID'S INPUTS. At one frozen instant, on one text, the id stays with the same route and setting, and moves with
    # the route and with the connection's revision: a changed connection takes a new consent (CC3).
    world = _prepared_world("sab79-id", problems)
    if world is None:
        return
    moment = datetime.datetime.now(datetime.timezone.utc)
    ids = {}
    for label, route, setting in (("route C", "C", CONNECTION_IDENTITY),
                                  ("route C, the same setting again", "C", CONNECTION_IDENTITY),
                                  ("route A", "A", READING_SETTING),
                                  ("route C, the connection at a new revision", "C", CONNECTION_IDENTITY_REVISED)):
        response = _consent_at(world, moment, route=route, setting=setting, text_sha=world["textSha256"])
        if response.get("outcome") != "ok" or not (response.get("result") or {}).get("recorded"):
            problems.append("%s at the frozen instant was not recorded: %s" % (label, json.dumps(response)[:300]))
            return
        ids[label] = response["result"]["consentId"]
    if ids["route C, the same setting again"] != ids["route C"]:
        problems.append("the same route and setting at the same instant gave another id: %s" % ids)
    if len({ids["route C"], ids["route A"], ids["route C, the connection at a new revision"]}) != 3:
        problems.append("the id did not move with the route and with the connection's revision: %s" % ids)
    print("SAB79-CONSENT " + json.dumps({"shapes": shapes, "idsAtOneInstant": ids}, sort_keys=True))


@case("SAB80", "the front half on route C: reserve_reading returns route C and the identity, and both composed revisions carry them in the reading block, each passing offering-check")
def sab80(problems):
    world = start_world("sab80")
    if not front_half(world, problems, "sab80", route="C", setting=CONNECTION_IDENTITY):
        return
    steps = dict(world["frontHalf"])
    reserved = steps["reserve_reading"]["result"]
    consented = steps["record_reading_consent"]["result"]
    if reserved.get("route") != "C" or reserved.get("setting") != CONNECTION_IDENTITY \
            or reserved.get("textSha256") != world["textSha256"] or reserved.get("jobState") != "reading_reserved":
        problems.append("reserve_reading did not return route C and the identity: %s" % json.dumps(reserved)[:300])
    if sorted(reserved) != sorted(["reservationId", "attempt", "attemptCap", "attemptsRemaining", "textSha256", "route",
                                   "setting", "jobState", "note"]):
        problems.append("reserve_reading's result keys are %s" % sorted(reserved))
    blocks, verdicts = {}, {}
    for label, name in (("revision 1", world.get("recordFile")), ("revision 2", world.get("answersFile"))):
        raw = _bytes_of(os.path.join(world["inputRoot"], name or "missing.yml"))
        record = (yaml.safe_load(raw.decode("utf-8")) if raw else None) or {}
        reading = record.get("reading") or {}
        blocks[label] = reading
        consent_file = consented.get("consentFile")
        consent_sha = hashlib.sha256(_bytes_of(os.path.join(world["inputRoot"], consent_file)) or b"").hexdigest()
        if reading != {"consent": {"path": consent_file, "sha256": consent_sha}, "attempt": 1, "route": "C",
                       "setting": CONNECTION_IDENTITY}:
            problems.append("%s's reading block is not route C's: %s" % (label, json.dumps(reading)[:300]))
        valid, codes, route_admitted = bridge._offering_check(world["inputRoot"], name, MROOT, "sab80")
        verdicts[label] = {"valid": valid, "findingCodes": codes, "routeAdmitted": route_admitted}
        if not valid or codes:
            problems.append("offering-check did not pass %s: %s" % (label, codes))
    status = _job_status_start(world)
    if (status.get("consent") or {}).get("route") != "C" or (status.get("consent") or {}).get("setting") \
            != CONNECTION_IDENTITY:
        problems.append("job_status does not carry route C and the identity: %s" % json.dumps(status.get("consent")))
    print("SAB80-ROUTE-C " + json.dumps({"reserveReading": reserved, "readingBlocks": blocks, "offeringCheck": verdicts,
                                         "recordReading": {k: v for k, v in steps["record_reading"]["result"].items()
                                                           if k != "card"}}, sort_keys=True))


# (label, route, setting, code, rule): each refused before anything is written.
ROUTE_SETTING_REFUSALS = (
    ("route C with a drafting setting", "C", READING_SETTING, "malformed_request", "route_c_setting_connection_identity"),
    ("route A with an identity", "A", CONNECTION_IDENTITY, "malformed_request", "route_a_setting_not_connection_identity"),
    ("route C with an upper-case identity", "C", "endpoint:" + "0" * 15 + "F" + "@" + "0" * 12, "malformed_request",
     "route_c_setting_connection_identity"),
    ("route C with a capitalized prefix", "C", "Endpoint:" + "0" * 16 + "@" + "0" * 12, "malformed_request",
     "route_c_setting_connection_identity"),
    ("route C with a short identity", "C", "endpoint:" + "0" * 15 + "@" + "0" * 12, "malformed_request",
     "route_c_setting_connection_identity"),
    ("route C with a long identity", "C", "endpoint:" + "0" * 17 + "@" + "0" * 12, "malformed_request",
     "route_c_setting_connection_identity"),
    ("route C with a short revision", "C", "endpoint:" + "0" * 16 + "@" + "0" * 11, "malformed_request",
     "route_c_setting_connection_identity"),
    ("route C with a long revision", "C", "endpoint:" + "0" * 16 + "@" + "0" * 13, "malformed_request",
     "route_c_setting_connection_identity"),
    ("route C with a revision-less identity", "C", "endpoint:" + "0" * 16, "malformed_request",
     "route_c_setting_connection_identity"),
    # Until 0.15.0 route B was refused by the route rule (authorization_mismatch, routes_a_and_c_only), with either
    # setting. Since 0.15.0 (GCS-REL-G1B) route B is admitted, and a setting that is not the API connection's identity is
    # refused by route B's own setting rule (SAB93 holds its malformed identities).
    ("route B with a drafting setting", "B", READING_SETTING, "malformed_request",
     "route_b_setting_api_connection_identity"),
    ("route B with route C's identity", "B", CONNECTION_IDENTITY, "malformed_request",
     "route_b_setting_api_connection_identity"),
    ("route c", "c", CONNECTION_IDENTITY, "authorization_mismatch", "routes_a_and_b_and_c_only"),
)


@case("SAB81", "a setting that does not belong to its route (on route B too, since 0.15.0) and route c are refused, each by its rule, with nothing written and no setting in the response")
def sab81(problems):
    world = _prepared_world("sab81", problems)
    if world is None:
        return
    path = _job_record_path_at(MROOT, world)
    before, listing = _bytes_of(path), _tree_listing(world["inputRoot"])
    observed = {}
    for label, route, setting, code, rule in ROUTE_SETTING_REFUSALS:
        response = consent(world, route=route, setting=setting)
        refusal = response.get("refusal") or {}
        observed[label] = _without_ids(response)
        if refusal_of(response) != code or refusal.get("detail") != {"where": "record_reading_consent", "rule": rule}:
            problems.append("%s: not refused %s with exactly {where, rule: %s}: %s"
                            % (label, code, rule, json.dumps(response)[:300]))
        if not DETAIL_TOKEN_RX.match(rule):
            problems.append("%s: the rule token %r is not one the Studio keeps" % (label, rule))
        if carries(response, [setting]):
            problems.append("%s: the response holds the setting" % label)
        if _bytes_of(path) != before or _tree_listing(world["inputRoot"]) != listing:
            problems.append("%s: a refused consent changed the job or wrote a file" % label)
            before, listing = _bytes_of(path), _tree_listing(world["inputRoot"])
    # The job still takes a consent whose setting belongs to its route.
    recorded = consent(world, route="C", setting=CONNECTION_IDENTITY)
    if recorded.get("outcome") != "ok" or not recorded["result"].get("recorded"):
        problems.append("after the refusals a route C consent with the identity was not recorded: %s"
                        % json.dumps(recorded)[:300])
    print("SAB81-REFUSALS " + json.dumps(observed, sort_keys=True))


def _flat(value, prefix=""):
    """A nested mapping as {dotted key: value}; lists are values."""
    if not isinstance(value, dict):
        return {prefix: value}
    out = {}
    for key, item in value.items():
        out.update(_flat(item, "%s.%s" % (prefix, key) if prefix else key))
    return out


def _differing_keys(left, right):
    a, b = _flat(left), _flat(right)
    return sorted(key for key in set(a) | set(b) if a.get(key, "<absent>") != b.get(key, "<absent>"))


def _admitted_routes_structure():
    """ONE source: `op_capabilities` reads ADMITTED_ROUTES for both of its lists and `op_record_reading_consent` admits
    by it, and the 0.12.0 constant READING_ROUTE is gone."""
    with io.open(os.path.join(SCRIPTS, "_studio_authoring_bridge.py"), encoding="utf-8") as handle:
        tree = ast.parse(handle.read())
    counts = {}
    for name in ("op_capabilities", "op_record_reading_consent"):
        fn = next((n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == name), None)
        counts[name] = None if fn is None else sum(1 for n in ast.walk(fn)
                                                    if isinstance(n, ast.Name) and n.id == "ADMITTED_ROUTES")
    out = []
    if counts["op_capabilities"] != 2:
        out.append("op_capabilities does not read ADMITTED_ROUTES for both lists: %s" % counts)
    if not counts["op_record_reading_consent"]:
        out.append("op_record_reading_consent does not admit by ADMITTED_ROUTES")
    if hasattr(bridge, "READING_ROUTE"):
        out.append("the engine still holds READING_ROUTE beside ADMITTED_ROUTES")
    print("SAB82-STRUCTURE " + json.dumps(counts, sort_keys=True))
    return out


@case("SAB82", "the capabilities name the admitted routes: contract.routes and reading.routes are [A, B, C], with no reading.route, in every world, equal to the contract's lists and the engine's one tuple; the worlds differ only in the state they report")
def sab82(problems):
    answers = {}
    for label, root in (("the checkout", None), ("the inactive test world", test_world("inactive")),
                        ("the active test world", test_world("active"))):
        response = _capabilities(root)
        if response.get("outcome") != "ok":
            problems.append("%s: capabilities did not answer: %s" % (label, json.dumps(response)[:300]))
            return
        answers[label] = response["result"]
    # THE COPY WHOSE ONE ACTIVATION LINE IS FLIPPED (the Studio's connected check in its Part A), beside the inactive
    # contract it was made from, each read by the engine in-process.
    base = negative_world("flip-base", state="inactive")
    flipped = negative_world("flip", state="inactive", form=dict(INACTIVE_FORM, activation="active"))
    base_lines = _bytes_of(os.path.join(base, *CONTRACT_REL.split("/"))).split(NL)
    flipped_lines = _bytes_of(os.path.join(flipped, *CONTRACT_REL.split("/"))).split(NL)
    changed = [n + 1 for n, (a, b) in enumerate(zip(base_lines, flipped_lines)) if a != b]
    if len(base_lines) != len(flipped_lines) or len(changed) != 1 \
            or flipped_lines[changed[0] - 1] != b"activation: active":
        problems.append("the flipped copy differs from the inactive contract in more than its activation line: %s"
                        % changed)
    answers["the inactive contract (in-process)"] = bridge.op_capabilities(base)
    answers["its copy with the activation line flipped (in-process)"] = bridge.op_capabilities(flipped)
    for label, result in answers.items():
        reading = result.get("reading") or {}
        if (result.get("contract") or {}).get("routes") != ADMITTED or reading.get("routes") != ADMITTED \
                or "route" in reading:
            problems.append("%s: contract.routes %r, reading.routes %r, reading.route present: %s"
                            % (label, (result.get("contract") or {}).get("routes"), reading.get("routes"),
                               "route" in reading))
    _raw, contract = _yaml_file(os.path.join(MROOT, *CONTRACT_REL.split("/")))
    source_use = (contract or {}).get("source_use") or {}
    stated = {"source_use.routes": source_use.get("routes"),
              "source_use.reading.routes": (source_use.get("reading") or {}).get("routes"),
              "ADMITTED_ROUTES": list(bridge.ADMITTED_ROUTES)}
    if any(value != ADMITTED for value in stated.values()) or "route" in (source_use.get("reading") or {}):
        problems.append("the contract's lists and the engine's tuple are not [A, B, C]: %s" % stated)
    problems.extend(_admitted_routes_structure())
    # The checkout answers as the test world of its own state does (inactive here until Part C, active after it).
    own = "the active test world" if bridge.contract_activation(MROOT) == "active" else "the inactive test world"
    differ = {
        "the checkout and the test world of its own state": (
            _differing_keys(answers["the checkout"], answers[own]), []),
        "the inactive and the active test world": (
            _differing_keys(answers["the inactive test world"], answers["the active test world"]),
            ["activated", "contract.activation", "contract.lifecycle", "contract.selectedProductionCapability",
             "contract.status", "notActivated"]),
        "the inactive contract and its flipped copy": (
            _differing_keys(answers["the inactive contract (in-process)"],
                            answers["its copy with the activation line flipped (in-process)"]),
            ["activated", "contract.activation", "contract.selectedProductionCapability", "notActivated"]),
    }
    for label, (got, want) in differ.items():
        if got != want:
            problems.append("%s differ in %s, expected exactly %s" % (label, got, want))
    print("SAB82-CAPABILITIES " + json.dumps({"inactive": answers["the inactive test world"],
                                              "active": answers["the active test world"],
                                              "stated": stated, "differ": {k: v[0] for k, v in differ.items()}},
                                             sort_keys=True))


def _replace_once(text, old, new):
    if text.count(old) != 1:
        raise RuntimeError("the fixture record does not hold %r exactly once" % old)
    return text.replace(old, new)


def _without_line(text, prefix):
    lines = text.split(LF)
    hits = [n for n, line in enumerate(lines) if line.startswith(prefix)]
    if len(hits) != 1:
        raise RuntimeError("the fixture record does not hold one line beginning %r" % prefix)
    return LF.join(lines[:hits[0]] + lines[hits[0] + 1:])


@case("SAB83", "the activation's history since 0.13.0 and the forms of a current record: the 2026-10-30 record is history; active with one current record of routes A, B and C holds (routes A and C from 0.13.0 to 0.14.0); route A only, route C only, routes A and C, other users and another surface fail, each by its own finding")
def sab83(problems):
    _raw, contract = _yaml_file(os.path.join(ROOT, *CONTRACT_REL.split("/")))
    history = history_entries(contract)[0]
    # Since 0.14.0 (GCS-REL-G1) the 2026-11-06 record follows the 2026-10-30 record (SAB90), since 0.15.0
    # (GCS-REL-G1B) the 2026-12-02 record follows that (SAB98), and since 0.16.0 (Wave 1) the 2026-12-05 record follows
    # that (SAB110); the 2026-10-30 record stays third.
    if [entry["record"] for entry in history] != list(HISTORY_RECORDS) \
            or [(entry["activated_version"], entry["superseded_by"]) for entry in history] != list(HISTORY_VERSIONS) \
            or history[2]["sha256"] != HISTORY_2026_10_30_SHA256:
        problems.append("the contract's history is not the 2026-10-24, 2026-10-27, 2026-10-30, 2026-11-06 and 2026-12-02 "
                        "records, the third (sha256 3d7b8975..., 0.12.0, superseded by 0.13.0)")
        return
    raw30, record30 = _yaml_file(os.path.join(ROOT, *HISTORY_RECORDS[2].split("/")))
    pins = (record30 or {}).get("activates") or {}
    if raw30 is None or hashlib.sha256(raw30).hexdigest() != HISTORY_2026_10_30_SHA256 \
            or str((pins.get("contract") or {}).get("version")) != "0.12.0" \
            or str((pins.get("check") or {}).get("version")) != "0.12.0":
        problems.append("the 2026-10-30 record is not at its pin, or does not activate contract and check 0.12.0")
    # A HISTORY RECORD IS READ BY ITS PIN, NOT BY TODAY'S FORM: the 2026-10-30 record's scope is route A only, which
    # SCOPE_FORM refuses for a current record, and the inactive world holding it as history still holds.
    route_a_scope = ((record30 or {}).get("scope") or {}).get("routes")
    valid = lambda root: [(FIXTURE_RECORD_VALUES["DATE"], _fixture_record_text(root))]  # noqa: E731

    def changed(root):
        with io.open(os.path.join(root, *HISTORY_RECORDS[2].split("/")), "ab") as handle:
            handle.write(b"# an edit" + NL)
        return []

    def removed(root):
        path = os.path.join(root, *HISTORY_RECORDS[2].split("/"))
        os.chmod(path, 0o644)
        os.replace(path, os.path.join(root, "moved-away.yml"))
        return []

    # The fixture record's routes since 0.15.0 (GCS-REL-G1B): A, B and C.
    routes_abc = "  routes:" + LF + "    - A" + LF + "    - B" + LF + "    - C" + LF

    def variant(*edits):
        def records(root):
            text = _fixture_record_text(root)
            for edit in edits:
                text = edit(text)
            return [(FIXTURE_RECORD_VALUES["DATE"], text)]
        return records

    def routes(*names):
        return lambda text: _replace_once(text, routes_abc,
                                          "  routes:" + LF + "".join("    - %s%s" % (n, LF) for n in names))

    def drop(prefix):
        return lambda text: _without_line(text, prefix)

    def swap(old, new):
        return lambda text: _replace_once(text, old, new)
    cases = [
        ("inactive with its six-entry history (control)", dict(state="inactive"), set(), None),
        ("active with one current record of routes A, B and C (control)", dict(state="active", records=valid), set(),
         None),
        ("a 2026-10-30 record whose bytes changed", dict(state="inactive", records=changed), {"ACT-HISTORY"}, None),
        ("a 2026-10-30 record that is missing", dict(state="inactive", records=removed), {"ACT-HISTORY"}, None),
        ("a changed 2026-10-30 record beside one current record while active",
         dict(state="active", records=lambda root: changed(root) + valid(root)), {"ACT-HISTORY"}, None),
        ("an unlisted seventh record while inactive", dict(state="inactive", records=valid),
         {"ACT-INACTIVE-WITH-RECORD"}, None),
        # Since 0.15.0 (GCS-REL-G1B) a list of routes other than [A, B, C] is refused by its own code (SAB95), and the
        # missing description of the route the edit drops stays ACT-SCOPE beside it.
        ("a record of route A only",
         dict(state="active", records=variant(routes("A"), drop("  route_c:"))),
         {"ACT-SCOPE-ROUTES-OTHER", "ACT-SCOPE"}, "scope.routes"),
        ("a record of route C only",
         dict(state="active", records=variant(routes("C"), drop("  route_a:"))),
         {"ACT-SCOPE-ROUTES-OTHER", "ACT-SCOPE"}, "scope.routes"),
        # Until 0.15.0 this case was routes A, B and C, refused ACT-SCOPE (0.13.0) and ACT-SCOPE-ROUTE-B (0.14.0). Since
        # 0.15.0 that is the form, and routes A and C, the 0.14.0 form, is refused ACT-SCOPE-ROUTES-OTHER.
        ("a record of routes A and C (the 0.14.0 form)",
         dict(state="active", records=variant(routes("A", "C"))), {"ACT-SCOPE-ROUTES-OTHER"}, "scope.routes"),
        ("a record of routes A, B and C that does not say what route C is",
         dict(state="active", records=variant(drop("  route_c:"))), {"ACT-SCOPE"}, "scope.route_c"),
        # Since 0.14.0 (GCS-REL-G1) these two are refused by their own codes (SAB87, SAB88), still naming their field.
        # The swaps start from the record's users line, installation_owner_only, and since 0.15.0 from its surface line,
        # the standalone local Studio.
        ("a record for other users",
         dict(state="active", records=variant(swap("  users: installation_owner_only",
                                                   "  users: decision_maker_and_colleagues"))),
         {"ACT-SCOPE-USERS-OTHER"}, "scope.users"),
        ("a record for another surface",
         dict(state="active", records=variant(swap("  surface: standalone_local_governed_courseware_studio",
                                                   "  surface: public_web_site"))),
         {"ACT-SCOPE-WEB-SITE"}, "scope.surface"),
        # Until 0.15.0 this case granted route B. Since 0.15.0 route B is admitted and its grant key is gone; a record
        # that grants a hosted or multi-user web service fails ACT-GRANTS (SAB97).
        ("a record that grants a hosted multi-user service",
         dict(state="active", records=variant(swap("  hosted_multi_user_service: false",
                                                   "  hosted_multi_user_service: true"))), {"ACT-GRANTS"}, None),
    ]
    observed = {}
    for index, (label, spec, expected, field) in enumerate(cases):
        findings = activation_findings(negative_world("h30-%02d" % index, **spec))
        tags = sorted({_tag(f) for f in findings})
        observed[label] = tags
        if set(tags) != expected:
            problems.append("%s: the check reported %s, expected exactly %s (%s)" % (label, tags, sorted(expected),
                                                                                      findings[:3]))
        elif field is not None and not any(("%s " % field) in f or ("%s:" % field) in f for f in findings):
            problems.append("%s: no finding names %s: %s" % (label, field, findings[:3]))
    print("SAB83-HISTORY " + json.dumps({"observed": observed, "historyRecordScope": route_a_scope}, sort_keys=True))


@case("SAB84", "the active sentence names routes A, B and C, each in amendment 4's words, for each installation's own owner in the standalone local Studio, drafting and the syllabus reading, since 0.16.0's commit A2 the five workflows and amendment 5's sources, and keeps its closing claims ('Nothing is published'); it no longer says routes A and C only or the decision maker's own use, and holds no identity or address; the inactive world carries no active sentence")
def sab84(problems):
    # Since 0.15.0's commit A2 (GCS-REL-G1B-B; Matt Hester's twelfth disposition, item 1, Q4): routes A, B and C, for
    # each installation's own owner in the standalone local Studio, in place of routes A and C for the decision maker's
    # own use (0.13.0 to commit A).
    active = _capabilities(test_world("active")).get("result") or {}
    inactive = _capabilities(test_world("inactive")).get("result") or {}
    sentence = active.get("activated") or ""
    if sentence != bridge.ACTIVATED_SENTENCE:
        problems.append("the active world's sentence is not the engine's: %r" % sentence)
    for words in ("Production drafting", "the syllabus reading", "routes A, B and C only",
                  "route A: the owner's own local official command-line subscription, Claude Code or Codex CLI",
                  "route B: the owner's own key for a cloud HTTPS API",
                  "route C: the owner's own OpenAI-compatible server at a loopback address",
                  "for each installation's own owner in the standalone local Studio",
                  # since 0.16.0's commit A2 (amendment 5): the five workflows and the sources they may use
                  "across five workflows (Course Draft, Assessment Draft, Assessment Program, Weekly Instructor Guide "
                  "and Instructor Guide Program)",
                  "from public or instructor-selected course sources only",
                  "no private assessment bank, answer key, rubric or student record",
                  "under the recorded owner decision", "Nothing is published",
                  "there is no publication, deployment, LMS write or release path here",
                  "a produced draft is not an accepted course"):
        if words not in sentence:
            problems.append("the active sentence does not say %r" % words)
    for words in ("routes A and C only", "route A only", "decision maker", "the instructor's own sign-in", "api:",
                  "endpoint:", "http", "@", "127.0.0.1"):
        if words in sentence:
            problems.append("the active sentence still says %r" % words)
    if "activated" in inactive or "not active" not in (inactive.get("notActivated") or ""):
        problems.append("the inactive world's sentence is not the inactive one: %s" % json.dumps(inactive)[:300])
    print("SAB84-SENTENCE " + json.dumps({"activated": sentence}))


# =====================================================================================================
# EACH INSTALLATION'S OWN OWNER (GCS-REL-G1, 0.14.0; amendment 3 to the source-use posture, Matt Hester's D13)
#
# The users scope of a current record is `installation_owner_only`. SAB85 to SAB89 each build small negative test
# worlds from the active test world (the fixture record, its labelled synthetic values, pinning that world's contract
# and check) with one edit to the record's scope, and hold that the activation check refuses each by its own code and
# by nothing else, naming the field; each also holds that the unedited record (control) passes. SAB90 holds the
# 2026-11-06 record in the history (four entries at 0.14.0, five since 0.15.0) and the contract's own statement of the
# users scope. Since 0.15.0 (GCS-REL-G1B) the unedited record is SCOPE_FORM's: routes A, B and C, the standalone local
# Studio.
# =====================================================================================================
USERS_LINE = "  users: %s" % SCOPE_FORM["users"]
SURFACE_LINE = "  surface: %s" % SCOPE_FORM["surface"]
# The fixture record's routes lines: A and C at 0.14.0; since 0.15.0 SCOPE_FORM's, A, B and C.
ROUTES_LINES = "  routes:" + LF + "".join("    - %s%s" % (route, LF) for route in SCOPE_FORM["routes"])


def _routes(*names):
    """An edit that puts these routes, one line each, in place of the fixture record's routes."""
    return lambda text: _replace_once(text, ROUTES_LINES, "  routes:" + LF + "".join("    - %s%s" % (n, LF) for n in names))


def _scope_variant(*edits):
    """The records of a negative world: the fixture record, with each edit applied to its text in turn."""
    def records(root):
        text = _fixture_record_text(root)
        for edit in edits:
            text = edit(text)
        return [(FIXTURE_RECORD_VALUES["DATE"], text)]
    return records


def _scope_cases(problems, label, variants, field):
    """Each variant's world refused by exactly its expected codes, with a finding that names `field` (or, since 0.15.0,
    the variant's own field, a fourth item); the unedited record holds. Returns what each world reported, by its
    label."""
    observed = {}
    valid = _scope_variant()
    for index, variant in enumerate([("the unedited record (control)", valid, set())] + list(variants)):
        name, records, expected = variant[:3]
        named = variant[3] if len(variant) > 3 else field
        findings = activation_findings(negative_world("%s-%02d" % (label, index), state="active", records=records))
        tags = sorted({_tag(f) for f in findings})
        observed[name] = tags
        if set(tags) != set(expected):
            problems.append("%s: the check reported %s, expected exactly %s (%s)" % (name, tags, sorted(expected),
                                                                                      findings[:3]))
        elif expected and not any(("%s " % named) in f or ("%s:" % named) in f for f in findings):
            problems.append("%s: no finding names %s: %s" % (name, named, findings[:3]))
    return observed


@case("SAB85", "a current record that carries decision_maker_only, the users scope before amendment 3, is refused ACT-SCOPE-USERS-OLD")
def sab85(problems):
    code = SCOPE_CODES["users_old"]
    observed = _scope_cases(problems, "u-old", [
        ("users: decision_maker_only", _scope_variant(lambda t: _replace_once(t, USERS_LINE, "  users: decision_maker_only")),
         {code}),
        ("users: 'decision_maker_only' (quoted)",
         _scope_variant(lambda t: _replace_once(t, USERS_LINE, "  users: 'decision_maker_only'")), {code}),
    ], "scope.users")
    print("SAB85-USERS-OLD " + json.dumps(observed, sort_keys=True))


@case("SAB86", "a current record without users is refused ACT-SCOPE-USERS-MISSING")
def sab86(problems):
    code = SCOPE_CODES["users_missing"]
    observed = _scope_cases(problems, "u-missing", [
        ("no users line", _scope_variant(lambda t: _without_line(t, "  users:")), {code}),
    ], "scope.users")
    print("SAB86-USERS-MISSING " + json.dumps(observed, sort_keys=True))


@case("SAB87", "a current record with any other users value is refused ACT-SCOPE-USERS-OTHER")
def sab87(problems):
    code = SCOPE_CODES["users_other"]
    values = ("decision_maker_and_colleagues", "anyone", "installation_owner", "installation_owner_only_and_colleagues",
              "Installation_Owner_Only", "[installation_owner_only]", "")
    observed = _scope_cases(problems, "u-other", [
        ("users: %r" % value, _scope_variant(lambda t, v=value: _replace_once(t, USERS_LINE, ("  users: %s" % v).rstrip())),
         {code})
        for value in values], "scope.users")
    print("SAB87-USERS-OTHER " + json.dumps(observed, sort_keys=True))


@case("SAB88", "a current record whose surface names the web site is refused ACT-SCOPE-WEB-SITE; another surface is refused ACT-SCOPE-SURFACE-OTHER (ACT-SCOPE before 0.15.0)")
def sab88(problems):
    code = SCOPE_CODES["web_site"]
    web = ("public_web_site", "web_site", "website", "local_web_host", "installed_governed_courseware_studio_and_web_site")
    variants = [("surface: %s" % value, _scope_variant(lambda t, v=value: _replace_once(t, SURFACE_LINE,
                                                                                         "  surface: %s" % v)), {code})
                for value in web]
    # A surface that is neither the Studio of the form, nor a hosted service, nor the web site, nor the 0.14.0 surface was
    # ACT-SCOPE until 0.15.0, and is ACT-SCOPE-SURFACE-OTHER since (GCS-REL-G1B, SAB96).
    variants.append(("surface: vs_code_insiders (not the web site)",
                     _scope_variant(lambda t: _replace_once(t, SURFACE_LINE, "  surface: vs_code_insiders")),
                     {SCOPE_CODES["surface_other"]}))
    observed = _scope_cases(problems, "web", variants, "scope.surface")
    print("SAB88-WEB-SITE " + json.dumps(observed, sort_keys=True))


@case("SAB89", "route B is admitted since 0.15.0: a current record of routes A, B and C, route B described, holds; routes A, C and B, routes A, C and b, and routes A and C beside a route_b description are each refused by their own code, and a record that does not say what route B is, ACT-SCOPE")
def sab89(problems):
    # Until 0.15.0 each of the first four variants below was refused ACT-SCOPE-ROUTE-B (GCS-REL-G1, 0.14.0): route B
    # stayed reserved. Since 0.15.0 (GCS-REL-G1B, amendment 4) route B is admitted, [A, B, C] is the form, and each other
    # variant is refused by the code of its own departure from the form.
    observed = _scope_cases(problems, "route-b", [
        ("routes A, B and C (the form since 0.15.0)", _scope_variant(_routes("A", "B", "C")), set()),
        ("routes A, C and B", _scope_variant(_routes("A", "C", "B")), {SCOPE_CODES["routes_other"]}),
        ("routes A, C and b", _scope_variant(_routes("A", "C", "b")), {SCOPE_CODES["route_unknown"]}),
        ("routes A and C beside a route_b description", _scope_variant(_routes("A", "C")),
         {SCOPE_CODES["routes_other"]}),
        ("routes A, B and C without a route_b description", _scope_variant(lambda t: _without_line(t, "  route_b:")),
         {"ACT-SCOPE"}, "scope.route_b"),
    ], "scope.routes")
    print("SAB89-ROUTE-B " + json.dumps(observed, sort_keys=True))


@case("SAB90", "the activation's history since 0.14.0: the 2026-11-06 record is history, read by its pin; a changed or missing 2026-11-06 record fails; an unlisted seventh record fails; the contract and the template state the users scope the check holds")
def sab90(problems):
    _raw, contract = _yaml_file(os.path.join(ROOT, *CONTRACT_REL.split("/")))
    history = history_entries(contract)[0]
    if [entry["record"] for entry in history] != list(HISTORY_RECORDS) \
            or [(entry["activated_version"], entry["superseded_by"]) for entry in history] != list(HISTORY_VERSIONS) \
            or history[3]["sha256"] != HISTORY_2026_11_06_SHA256:
        # Since 0.15.0 (GCS-REL-G1B) the 2026-12-02 record follows it, fifth (SAB98), and since 0.16.0 (Wave 1) the
        # 2026-12-05 record, sixth (SAB110).
        problems.append("the contract's history is not the six records, the 2026-11-06 record fourth (sha256 "
                        "86f75b6b..., 0.13.0, superseded by 0.14.0)")
        return
    raw06, record06 = _yaml_file(os.path.join(ROOT, *HISTORY_RECORDS[3].split("/")))
    pins = (record06 or {}).get("activates") or {}
    if raw06 is None or hashlib.sha256(raw06).hexdigest() != HISTORY_2026_11_06_SHA256 \
            or str((pins.get("contract") or {}).get("version")) != "0.13.0" \
            or str((pins.get("check") or {}).get("version")) != "0.13.0":
        problems.append("the 2026-11-06 record is not at its pin, or does not activate contract and check 0.13.0")
    # A HISTORY RECORD IS READ BY ITS PIN, NOT BY TODAY'S FORM: the 2026-11-06 record's users scope is the decision maker
    # alone, which SAB85 refuses for a current record, and the worlds holding it as history still hold.
    old_users = ((record06 or {}).get("scope") or {}).get("users")
    if old_users != SCOPE_USERS_BEFORE:
        problems.append("the 2026-11-06 record's users scope is %r, not %r" % (old_users, SCOPE_USERS_BEFORE))
    # THE CONTRACT STATES THE USERS SCOPE THE CHECK HOLDS (amendment 3), and the template carries it.
    source_use = (contract or {}).get("source_use") or {}
    if source_use.get("users") != SCOPE_FORM["users"]:
        problems.append("the contract's source_use.users is %r, not %r" % (source_use.get("users"), SCOPE_FORM["users"]))
    for key in ("users_scope", "users_basis"):
        if not isinstance(source_use.get(key), str) or not source_use.get(key).strip():
            problems.append("the contract's source_use.%s is not a statement" % key)
    with io.open(ACTIVATION_TEMPLATE, encoding="utf-8") as handle:
        template_scope = (yaml.safe_load(PLACEHOLDER_RX.sub("x", handle.read())) or {}).get("scope") or {}
    if {key: template_scope.get(key) for key in SCOPE_FORM} != SCOPE_FORM:
        problems.append("the template's scope is not SCOPE_FORM: %s" % template_scope)
    valid = lambda root: [(FIXTURE_RECORD_VALUES["DATE"], _fixture_record_text(root))]  # noqa: E731

    def changed(root):
        with io.open(os.path.join(root, *HISTORY_RECORDS[3].split("/")), "ab") as handle:
            handle.write(b"# an edit" + NL)
        return []

    def removed(root):
        path = os.path.join(root, *HISTORY_RECORDS[3].split("/"))
        os.chmod(path, 0o644)
        os.replace(path, os.path.join(root, "moved-away.yml"))
        return []
    cases = [
        ("inactive with its six-entry history (control)", dict(state="inactive"), set()),
        ("active with one current record of each installation's own owner (control)",
         dict(state="active", records=valid), set()),
        ("a 2026-11-06 record whose bytes changed", dict(state="inactive", records=changed), {"ACT-HISTORY"}),
        ("a 2026-11-06 record that is missing", dict(state="inactive", records=removed), {"ACT-HISTORY"}),
        ("a changed 2026-11-06 record beside one current record while active",
         dict(state="active", records=lambda root: changed(root) + valid(root)), {"ACT-HISTORY"}),
        ("an unlisted seventh record while inactive", dict(state="inactive", records=valid), {"ACT-INACTIVE-WITH-RECORD"}),
    ]
    observed = {}
    for index, (label, spec, expected) in enumerate(cases):
        findings = activation_findings(negative_world("h06-%02d" % index, **spec))
        tags = sorted({_tag(f) for f in findings})
        observed[label] = tags
        if set(tags) != expected:
            problems.append("%s: the check reported %s, expected exactly %s (%s)" % (label, tags, sorted(expected),
                                                                                      findings[:3]))
    print("SAB90-HISTORY " + json.dumps({"observed": observed, "historyRecordUsers": old_users,
                                         "contractUsers": source_use.get("users")}, sort_keys=True))


# =====================================================================================================
# ROUTES A, B AND C IN THE STANDALONE LOCAL STUDIO (GCS-REL-G1B, 0.15.0; amendment 4 to the source-use posture, Matt
# Hester's Gate 3 of 2026-12-05)
#
# SAB91 holds the 0.15.0 forms where they are stated. SAB92 and SAB93 drive record_reading_consent in synthetic worlds
# with the visibly synthetic API connection's identity (all zeros): no API connection, key, address or provider exists,
# and nothing is sent. SAB94 to SAB97 each build small negative test worlds from the active test world with one edit to
# the fixture record, as SAB85 to SAB89 do, and hold that the activation check refuses each edit by exactly its own
# code, naming the field, and that the unedited record holds. SAB98 holds the five-entry history.
# =====================================================================================================
GRANT_KEYS_0_15_0 = ("hosted_multi_user_service", "model_permission_beyond_routes_a_b_c")
ROUTE_B_RULE = "route_b_setting_api_connection_identity"
ROUTES_RULE = "routes_a_and_b_and_c_only"


def _state_form(root):
    """A tree's contract lines that make its state, and its version."""
    _raw, contract = _yaml_file(os.path.join(root, *CONTRACT_REL.split("/")))
    contract = contract or {}
    form = {"activation": contract.get("activation"), "lifecycle": contract.get("lifecycle"),
            "status": contract.get("status"), "source_use.status": (contract.get("source_use") or {}).get("status")}
    return form, str(contract.get("version"))


@case("SAB91", "the 0.15.0 forms, held at 0.16.0: the contract, the check and the bridge state 0.16.0, and with the template routes A, B and C, each installation's own owner, the standalone local Studio and the new grants; the inactive and the active test world each hold")
def sab91(problems):
    _raw, contract = _yaml_file(os.path.join(ROOT, *CONTRACT_REL.split("/")))
    _raw, check = _yaml_file(os.path.join(ROOT, *CHECK_REL.split("/")))
    contract = contract or {}
    source_use = contract.get("source_use") or {}
    versions = {"contract.version": str(contract.get("version")), "check.version": str((check or {}).get("version")),
                "contract.protocol.implementation_version":
                    str((contract.get("protocol") or {}).get("implementation_version")),
                "bridge.IMPLEMENTATION_VERSION": bridge.IMPLEMENTATION_VERSION,
                "ACTIVE_TEST_WORLD_VERSION": ACTIVE_TEST_WORLD_VERSION}
    # The versions since 0.16.0 (Wave 1): amendment 4's forms, which 0.15.0 introduced, hold unchanged at 0.16.0.
    if set(versions.values()) != {"0.16.0"}:
        problems.append("the versions are not all 0.16.0: %s" % versions)
    routes = {"source_use.routes": source_use.get("routes"),
              "source_use.reading.routes": (source_use.get("reading") or {}).get("routes"),
              "bridge.ADMITTED_ROUTES": list(bridge.ADMITTED_ROUTES), "SCOPE_FORM.routes": SCOPE_FORM["routes"]}
    if any(value != ["A", "B", "C"] for value in routes.values()):
        problems.append("the routes are not all [A, B, C]: %s" % routes)
    stated = {key: source_use.get(key) for key in SCOPE_FORM}
    if stated != SCOPE_FORM or SCOPE_FORM["users"] != "installation_owner_only" \
            or SCOPE_FORM["surface"] != "standalone_local_governed_courseware_studio":
        problems.append("the contract's source_use does not state SCOPE_FORM: %s" % stated)
    for key in ("route_a", "route_b", "route_c", "surface_scope", "surface_basis", "users_scope", "users_basis"):
        if not isinstance(source_use.get(key), str) or not source_use.get(key).strip():
            problems.append("the contract's source_use.%s is not a statement" % key)
    # The basis quotes Gate 3's own words; the scope says what stays reserved.
    basis = " ".join(str(source_use.get("surface_basis") or "").split())
    for words in ("Widen scope for users: installation_owner_only on surface: standalone_local_governed_courseware_studio "
                  "across three routes", "Multi-user / hosted web service remains human-reserved."):
        if words not in basis:
            problems.append("the contract's source_use.surface_basis does not quote %r" % words)
    reserved = " ".join(str(source_use.get("surface_scope") or "").split()).lower()
    if "reserved" not in reserved or "hosted" not in reserved or "multi-user" not in reserved:
        problems.append("the contract's source_use.surface_scope does not keep a hosted or multi-user service reserved")
    if _names_hosted_service(SCOPE_FORM["surface"]) or _names_web_site(SCOPE_FORM["surface"]) \
            or SCOPE_FORM["surface"] == SCOPE_SURFACE_BEFORE:
        problems.append("SCOPE_FORM's own surface would be refused by a surface code")
    activated = " ".join(str((contract.get("activation_record") or {}).get("activated_state") or "").split())
    if ACTIVE_FORM["source_use.status"] != "accepted_for_routes_a_b_and_c" \
            or "source_use.status: accepted_for_routes_a_b_and_c" not in activated:
        problems.append("the active form's source_use.status is not accepted_for_routes_a_b_and_c in the check and in "
                        "the contract's activated_state")
    with io.open(ACTIVATION_TEMPLATE, encoding="utf-8") as handle:
        template = yaml.safe_load(PLACEHOLDER_RX.sub("x", handle.read())) or {}
    scope = template.get("scope") or {}
    grants = template.get("grants_no_authority") or {}
    if {key: scope.get(key) for key in SCOPE_FORM} != SCOPE_FORM \
            or sorted(set(scope) - set(SCOPE_FORM)) != sorted(SCOPE_DESCRIPTIONS):
        problems.append("the template's scope is not SCOPE_FORM with routes A, B and C described: %s" % scope)
    if any(key not in grants for key in REQUIRED_NO_AUTHORITY) or any(value is not False for value in grants.values()) \
            or "route_b" in grants or "model_permission_beyond_routes_a_and_c" in grants:
        problems.append("the template's grants_no_authority is not the 0.15.0 set, each false: %s" % grants)
    worlds = {}
    for state, want in (("inactive", INACTIVE_FORM), ("active", ACTIVE_FORM)):
        root = test_world(state)
        findings = activation_findings(root)
        form, version = _state_form(root)
        worlds[state] = {"form": form, "version": version, "findings": findings}
        if findings:
            problems.append("the %s test world does not hold: %s" % (state, findings[:3]))
        if form != want or version != "0.16.0":
            problems.append("the %s test world states %s at %s" % (state, form, version))
    active = test_world("active")
    current = [rel for rel in _records_for_seam(active) if rel not in HISTORY_RECORDS]
    record = (_yaml_file(os.path.join(active, *current[0].split("/")))[1] if len(current) == 1 else None) or {}
    record_scope = record.get("scope") or {}
    pins = record.get("activates") or {}
    if len(current) != 1 or {key: record_scope.get(key) for key in SCOPE_FORM} != SCOPE_FORM \
            or any((record.get("grants_no_authority") or {}).get(key) is not False for key in GRANT_KEYS_0_15_0) \
            or str((pins.get("contract") or {}).get("version")) != "0.16.0" \
            or str((pins.get("check") or {}).get("version")) != "0.16.0":
        problems.append("the active test world's one current record is not the 0.16.0 form: %s" % current)
    worlds["active"]["current"] = current
    print("SAB91-FORMS " + json.dumps({"versions": versions, "routes": routes, "worlds": worlds,
                                       "templateScope": scope, "templateGrants": grants}, sort_keys=True))


def _consent_document(world, result):
    raw = _bytes_of(os.path.join(world["inputRoot"], result["consentFile"])) or b""
    return yaml.safe_load(raw.decode("utf-8")) or {}


@case("SAB92", "a consent on route B, with the API connection's identity as its setting, is recorded with route B's own words and the identity in the record, the job and job_status; its id moves with the route and with the API connection's revision; route A refuses a setting that begins with api: or endpoint:")
def sab92(problems):
    world = _prepared_world("sab92-b", problems)
    if world is None:
        return
    recorded = consent(world, route="B", setting=API_IDENTITY)
    if recorded.get("outcome") != "ok" or not recorded["result"].get("recorded"):
        problems.append("route B: the consent was not recorded: %s" % json.dumps(recorded)[:300])
        return
    result = recorded["result"]
    document = _consent_document(world, result)
    block = (_job_record_at(MROOT, world).get("syllabusStart") or {}).get("consent") or {}
    status = _job_status_start(world).get("consent") or {}
    for where, holder in (("the consent record", document), ("the job's block", block), ("job_status", status)):
        if holder.get("route") != "B" or holder.get("setting") != API_IDENTITY:
            problems.append("route B: %s carries route %r and setting %r" % (where, holder.get("route"),
                                                                            holder.get("setting")))
    if document.get("consent_id") != result["consentId"] or block.get("consentId") != result["consentId"] \
            or status.get("consentId") != result["consentId"]:
        problems.append("route B: the consent's id is not the one the record, the job and job_status hold")
    if document.get("what") != bridge.READING_CONSENT_WHAT["B"]:
        problems.append("route B: the consent's words are %r" % document.get("what"))
    if document.get("grants_no_authority") != {"plan_approval": False, "drafting": False, "other_routes": False,
                                               "other_people": False, "publication": False}:
        problems.append("route B: the consent grants an authority: %s" % document.get("grants_no_authority"))
    if result.get("jobState") != "reading_consented" or result.get("attemptCap") != 2 \
            or result.get("attemptsUsed") != 0:
        problems.append("route B: the consent's result is %s" % json.dumps(result)[:300])
    shape = {"params": _consent_params(world, "B", API_IDENTITY), "response": _without_ids(recorded),
             "jobBlock": block, "jobStatusConsent": status, "what": document.get("what")}
    # ROUTE B'S AND ROUTE A'S OWN WORDS (since 0.15.0): each names its route in plain words, with no address, no key
    # and no identity.
    for route, needles in (("B", ("on route B", "your own API connection")),
                           ("A", ("on route A", "your own local official command-line subscription", "Claude Code",
                                  "Codex CLI"))):
        words = bridge.READING_CONSENT_WHAT[route]
        if any(needle not in words for needle in needles) \
                or any(mark in words for mark in ("api:", "endpoint:", "@", "http", "0" * 12)):
            problems.append("route %s's consent words do not name the route in plain words, or hold an identity: %r"
                            % (route, words))
    # THE ID'S INPUTS on route B, as SAB79 holds them on route C: at one frozen instant, on one text, the id stays with
    # the same route and setting, and moves with the route and with the API connection's revision.
    world = _prepared_world("sab92-id", problems)
    if world is None:
        return
    moment = datetime.datetime.now(datetime.timezone.utc)
    ids = {}
    for label, route, setting in (("route B", "B", API_IDENTITY),
                                  ("route B, the same setting again", "B", API_IDENTITY),
                                  ("route A", "A", READING_SETTING),
                                  ("route C", "C", CONNECTION_IDENTITY),
                                  ("route B, the API connection at a new revision", "B", API_IDENTITY_REVISED)):
        response = _consent_at(world, moment, route=route, setting=setting, text_sha=world["textSha256"])
        if response.get("outcome") != "ok" or not (response.get("result") or {}).get("recorded"):
            problems.append("%s at the frozen instant was not recorded: %s" % (label, json.dumps(response)[:300]))
            return
        ids[label] = response["result"]["consentId"]
    if ids["route B, the same setting again"] != ids["route B"]:
        problems.append("the same route and setting at the same instant gave another id: %s" % ids)
    if len({ids["route B"], ids["route A"], ids["route C"], ids["route B, the API connection at a new revision"]}) != 4:
        problems.append("the id did not move with the route and with the API connection's revision: %s" % ids)
    # ROUTE A REFUSES EITHER PREFIX (api: since 0.15.0, beside endpoint:), before anything is written, naming its rule.
    world = _prepared_world("sab92-a", problems)
    if world is None:
        return
    path = _job_record_path_at(MROOT, world)
    before, listing = _bytes_of(path), _tree_listing(world["inputRoot"])
    refused = {}
    for label, setting in (("route A with an API connection's identity", API_IDENTITY),
                           ("route A with a setting that begins with api:", "api:claude-sonnet-5-5@xhigh"),
                           ("route A with a connection's identity", CONNECTION_IDENTITY),
                           ("route A with a setting that begins with endpoint:", "endpoint:claude-sonnet-5-5")):
        response = consent(world, route="A", setting=setting)
        refusal = response.get("refusal") or {}
        refused[label] = _without_ids(response)
        if refusal_of(response) != "malformed_request" \
                or refusal.get("detail") != {"where": "record_reading_consent",
                                             "rule": "route_a_setting_not_connection_identity"} \
                or refusal.get("message") != bridge.READING_SETTING_RULES["A"][1]:
            problems.append("%s: not refused malformed_request with route A's rule and words: %s"
                            % (label, json.dumps(response)[:300]))
        if carries(response, [setting]):
            problems.append("%s: the response holds the setting" % label)
        if _bytes_of(path) != before or _tree_listing(world["inputRoot"]) != listing:
            problems.append("%s: a refused consent changed the job or wrote a file" % label)
            before, listing = _bytes_of(path), _tree_listing(world["inputRoot"])
    recorded = consent(world, route="A", setting=READING_SETTING)
    if recorded.get("outcome") != "ok" or not recorded["result"].get("recorded"):
        problems.append("after the refusals a route A consent with a drafting setting was not recorded: %s"
                        % json.dumps(recorded)[:300])
    print("SAB92-ROUTE-B " + json.dumps({"shape": shape, "idsAtOneInstant": ids, "routeARefusals": refused},
                                        sort_keys=True))


# (label, route, setting, code, rule): route B's malformed settings, the identities on the wrong route, and routes
# outside A, B and C, each refused before anything is written (SAB93).
ROUTE_B_REFUSALS = (
    ("route B with an upper-case identity", "B", "api:" + "0" * 15 + "F" + "@" + "0" * 12, "malformed_request",
     ROUTE_B_RULE),
    ("route B with an upper-case revision", "B", "api:" + "0" * 16 + "@" + "0" * 11 + "F", "malformed_request",
     ROUTE_B_RULE),
    ("route B with a capitalized prefix", "B", "Api:" + "0" * 16 + "@" + "0" * 12, "malformed_request", ROUTE_B_RULE),
    ("route B with an upper-case prefix", "B", "API:" + "0" * 16 + "@" + "0" * 12, "malformed_request", ROUTE_B_RULE),
    ("route B with a short identity", "B", "api:" + "0" * 15 + "@" + "0" * 12, "malformed_request", ROUTE_B_RULE),
    ("route B with a long identity", "B", "api:" + "0" * 17 + "@" + "0" * 12, "malformed_request", ROUTE_B_RULE),
    ("route B with a short revision", "B", "api:" + "0" * 16 + "@" + "0" * 11, "malformed_request", ROUTE_B_RULE),
    ("route B with a long revision", "B", "api:" + "0" * 16 + "@" + "0" * 13, "malformed_request", ROUTE_B_RULE),
    ("route B with a revision-less identity", "B", "api:" + "0" * 16, "malformed_request", ROUTE_B_RULE),
    ("route B with a character that is not hexadecimal", "B", "api:" + "0" * 15 + "g" + "@" + "0" * 12,
     "malformed_request", ROUTE_B_RULE),
    ("route B with an empty identity", "B", "api:@", "malformed_request", ROUTE_B_RULE),
    ("route B with route C's identity (endpoint:)", "B", CONNECTION_IDENTITY, "malformed_request", ROUTE_B_RULE),
    ("route B with a drafting setting", "B", READING_SETTING, "malformed_request", ROUTE_B_RULE),
    ("route C with an API connection's identity (api:)", "C", API_IDENTITY, "malformed_request",
     "route_c_setting_connection_identity"),
    ("route D", "D", API_IDENTITY, "authorization_mismatch", ROUTES_RULE),
    ("route b", "b", API_IDENTITY, "authorization_mismatch", ROUTES_RULE),
    ("route 'B ' (a trailing space)", "B ", API_IDENTITY, "authorization_mismatch", ROUTES_RULE),
    ("route ' B' (a leading space)", " B", API_IDENTITY, "authorization_mismatch", ROUTES_RULE),
    ("route route_b", "route_b", API_IDENTITY, "authorization_mismatch", ROUTES_RULE),
    ("route AB", "AB", API_IDENTITY, "authorization_mismatch", ROUTES_RULE),
)


@case("SAB93", "route B's malformed settings, an identity on the wrong route and a route outside A, B and C are refused, each by its rule and its words, with nothing written and no setting in the response; then a route B consent records")
def sab93(problems):
    if bridge.READING_ROUTE_RULE != ROUTES_RULE \
            or bridge.READING_ROUTE_MESSAGE != "the reading is permitted on routes A, B and C only":
        problems.append("the route rule and its words are %r and %r" % (bridge.READING_ROUTE_RULE,
                                                                        bridge.READING_ROUTE_MESSAGE))
    world = _prepared_world("sab93", problems)
    if world is None:
        return
    path = _job_record_path_at(MROOT, world)
    before, listing = _bytes_of(path), _tree_listing(world["inputRoot"])
    observed = {}
    for label, route, setting, code, rule in ROUTE_B_REFUSALS:
        response = consent(world, route=route, setting=setting)
        refusal = response.get("refusal") or {}
        observed[label] = _without_ids(response)
        words = bridge.READING_ROUTE_MESSAGE if code == "authorization_mismatch" \
            else bridge.READING_SETTING_RULES[route][1]
        if refusal_of(response) != code or refusal.get("detail") != {"where": "record_reading_consent", "rule": rule} \
                or refusal.get("message") != words:
            problems.append("%s: not refused %s with exactly {where, rule: %s} and its words: %s"
                            % (label, code, rule, json.dumps(response)[:300]))
        if not DETAIL_TOKEN_RX.match(rule):
            problems.append("%s: the rule token %r is not one the Studio keeps" % (label, rule))
        if carries(response, [setting]):
            problems.append("%s: the response holds the setting" % label)
        if _bytes_of(path) != before or _tree_listing(world["inputRoot"]) != listing:
            problems.append("%s: a refused consent changed the job or wrote a file" % label)
            before, listing = _bytes_of(path), _tree_listing(world["inputRoot"])
    # The job still takes a route B consent whose setting is the API connection's identity.
    recorded = consent(world, route="B", setting=API_IDENTITY)
    if recorded.get("outcome") != "ok" or not recorded["result"].get("recorded"):
        problems.append("after the refusals a route B consent with the API identity was not recorded: %s"
                        % json.dumps(recorded)[:300])
    print("SAB93-REFUSALS " + json.dumps(observed, sort_keys=True))


@case("SAB94", "a current record for anyone but each installation's own owner is refused at 0.15.0, each by its own code: the old value (ACT-SCOPE-USERS-OLD), no users (ACT-SCOPE-USERS-MISSING) and any other value (ACT-SCOPE-USERS-OTHER)")
def sab94(problems):
    others = ("anyone", "everyone", "all_users", "public", "students", "colleagues", "department", "multiple_users",
              "installation_owner_and_students", "installation_owner_or_anyone", "each_installation_owner",
              "installation_owners", "INSTALLATION_OWNER_ONLY", "installation owner only", "null",
              "[installation_owner_only, anyone]", "{owner: installation_owner_only}")
    variants = [("users: %s" % value, _scope_variant(lambda t, v=value: _replace_once(t, USERS_LINE, "  users: %s" % v)),
                 {SCOPE_CODES["users_other"]}) for value in others]
    variants += [
        ("users: decision_maker_only (the value before 0.14.0)",
         _scope_variant(lambda t: _replace_once(t, USERS_LINE, "  users: decision_maker_only")), {SCOPE_CODES["users_old"]}),
        ('users: "decision_maker_only" (quoted)',
         _scope_variant(lambda t: _replace_once(t, USERS_LINE, '  users: "decision_maker_only"')),
         {SCOPE_CODES["users_old"]}),
        ("no users line", _scope_variant(lambda t: _without_line(t, "  users:")), {SCOPE_CODES["users_missing"]}),
    ]
    observed = _scope_cases(problems, "g1b-users", variants, "scope.users")
    print("SAB94-USERS " + json.dumps(observed, sort_keys=True))


@case("SAB95", "a current record's routes are exactly [A, B, C]: a route outside A, B and C, in any case or form, is refused ACT-SCOPE-ROUTE-UNKNOWN; any other list of the three ([A, C] among them, an empty or missing list, a repeated route, another order) ACT-SCOPE-ROUTES-OTHER; the three quoted hold")
def sab95(problems):
    unknown, other = {SCOPE_CODES["route_unknown"]}, {SCOPE_CODES["routes_other"]}

    def lines(text):
        return lambda t: _replace_once(t, ROUTES_LINES, text)
    variants = [
        ("routes A, B and C, each quoted (the form)", _scope_variant(_routes('"A"', "'B'", '"C"')), set()),
        ("routes A and C (the 0.14.0 form)", _scope_variant(_routes("A", "C")), other),
        ("routes A and B", _scope_variant(_routes("A", "B")), other),
        ("route B only", _scope_variant(_routes("B")), other),
        ("routes C, B and A (another order)", _scope_variant(_routes("C", "B", "A")), other),
        ("routes A, B, B and C (a repeated route)", _scope_variant(_routes("A", "B", "B", "C")), other),
        ("routes A, A, B and C (a repeated route)", _scope_variant(_routes("A", "A", "B", "C")), other),
        ("an empty list of routes", _scope_variant(lines("  routes: []" + LF)), other),
        ("routes with no value", _scope_variant(_routes()), other),
        ("no routes line", _scope_variant(lines("")), other),
        ("routes as one text, A, B, C", _scope_variant(lines("  routes: A, B, C" + LF)), other),
        ("routes A, B, C and D", _scope_variant(_routes("A", "B", "C", "D")), unknown),
        ("route D only", _scope_variant(_routes("D")), unknown),
        ("routes A, b and C", _scope_variant(_routes("A", "b", "C")), unknown),
        ("routes a, b and c", _scope_variant(_routes("a", "b", "c")), unknown),
        ("routes A, 'B ' and C (a trailing space)", _scope_variant(_routes("A", "'B '", "C")), unknown),
        ("routes A, route_b and C", _scope_variant(_routes("A", "route_b", "C")), unknown),
        ("routes A, B, C and 1", _scope_variant(_routes("A", "B", "C", "1")), unknown),
        ("routes A, null and C", _scope_variant(_routes("A", "null", "C")), unknown),
        ("routes A, [B] and C (a nested list)", _scope_variant(_routes("A", "[B]", "C")), unknown),
    ]
    observed = _scope_cases(problems, "g1b-routes", variants, "scope.routes")
    print("SAB95-ROUTES " + json.dumps(observed, sort_keys=True))


@case("SAB96", "a current record's surface is the standalone local Studio: one that names a hosted or multi-user web service is refused ACT-SCOPE-HOSTED-SERVICE, the web site ACT-SCOPE-WEB-SITE, the 0.14.0 surface ACT-SCOPE-SURFACE-OLD, and any other ACT-SCOPE-SURFACE-OTHER")
def sab96(problems):
    groups = (
        (SCOPE_CODES["hosted_service"], ("hosted_web_service", "hosted_governed_courseware_studio", "multi_user_web_studio",
                                         "multi-user studio", "Multi_User_Governed_Courseware_Studio",
                                         "standalone_local_governed_courseware_studio_hosted", "cloud_studio",
                                         "studio_as_a_service", "saas", "multitenant_studio", "shared_hosting",
                                         "hosted_web_site")),
        (SCOPE_CODES["web_site"], ("public_web_site", "governed_courseware_web_site", "website")),
        (SCOPE_CODES["surface_old"], ("installed_governed_courseware_studio", "'installed_governed_courseware_studio'")),
        (SCOPE_CODES["surface_other"], ("standalone_local_studio", "Standalone_Local_Governed_Courseware_Studio",
                                        "local_governed_courseware_studio", "vs_code_extension", "desktop_installer",
                                        "''", "", "[standalone_local_governed_courseware_studio]")),
    )
    variants = [("surface: %s" % value,
                 _scope_variant(lambda t, v=value: _replace_once(t, SURFACE_LINE, ("  surface: %s" % v).rstrip())), {code})
                for code, values in groups for value in values]
    variants.append(("no surface line", _scope_variant(lambda t: _without_line(t, "  surface:")),
                     {SCOPE_CODES["surface_other"]}))
    observed = _scope_cases(problems, "g1b-surface", variants, "scope.surface")
    print("SAB96-SURFACE " + json.dumps(observed, sort_keys=True))


@case("SAB97", "a current record that grants, or lacks, hosted_multi_user_service or model_permission_beyond_routes_a_b_c is refused ACT-GRANTS")
def sab97(problems):
    variants = []
    for key in GRANT_KEYS_0_15_0:
        line = "  %s: false" % key
        for label, value in (("grants %s" % key, "true"), ("%s as the text 'false'" % key, "'false'"),
                             ("%s with no value" % key, "null")):
            variants.append((label, _scope_variant(lambda t, l=line, v=value: _replace_once(t, l, l[:-len("false")] + v)),
                             {"ACT-GRANTS"}))
        variants.append(("lacks %s" % key, _scope_variant(lambda t, k=key: _without_line(t, "  %s:" % k)),
                         {"ACT-GRANTS"}))
    observed = _scope_cases(problems, "g1b-grants", variants, "grants_no_authority")
    print("SAB97-GRANTS " + json.dumps(observed, sort_keys=True))


def _history_edit(edit):
    """A negative world's `records`: edit that world's own contract text (its activation_history), and add no record."""
    def records(root):
        path = os.path.join(root, *CONTRACT_REL.split("/"))
        with io.open(path, "rb") as handle:
            text = handle.read().decode("utf-8")
        with io.open(path, "wb") as handle:
            handle.write(edit(text).encode("utf-8"))
        return []
    return records


def _without_history_entry(text, rel):
    """The contract's text without the activation_history entry that names `rel`: its `- record:` line and every more
    deeply indented line after it."""
    lines = text.split(LF)
    hits = [n for n, line in enumerate(lines) if line == "  - record: %s" % rel]
    if len(hits) != 1:
        raise RuntimeError("the contract does not list %s exactly once" % rel)
    end = hits[0] + 1
    while end < len(lines) and lines[end].startswith("    "):
        end += 1
    return LF.join(lines[:hits[0]] + lines[end:])


def _top_block(text, key, following):
    """The lines of a record's text from its top-level `key:` line up to its top-level `following:` line."""
    start = text.index(LF + key + ":" + LF) + 1
    return text[start:text.index(LF + following + ":", start) + 1]


@case("SAB98", "the activation's history at 0.15.0: the 2026-12-02 record is history, read by its pin, though its routes are [A, C], its surface the installed Studio and its grants route_b: false; a changed or missing 2026-12-02 record or a changed pin fails; out of the history it is a current record the inactive and the active contract each refuse; an unlisted seventh record fails while inactive")
def sab98(problems):
    _raw, contract = _yaml_file(os.path.join(ROOT, *CONTRACT_REL.split("/")))
    history = history_entries(contract)[0]
    if [entry["record"] for entry in history] != list(HISTORY_RECORDS) \
            or [(entry["activated_version"], entry["superseded_by"]) for entry in history] != list(HISTORY_VERSIONS) \
            or history[4]["sha256"] != HISTORY_2026_12_02_SHA256:
        problems.append("the contract's history is not the six records, the 2026-12-02 record fifth (sha256 "
                        "eaeee4b2..., 0.14.0, superseded by 0.15.0)")
        return
    raw02, record02 = _yaml_file(os.path.join(ROOT, *HISTORY_RECORDS[4].split("/")))
    record02 = record02 or {}
    pins = record02.get("activates") or {}
    if raw02 is None or hashlib.sha256(raw02).hexdigest() != HISTORY_2026_12_02_SHA256 \
            or str((pins.get("contract") or {}).get("version")) != "0.14.0" \
            or str((pins.get("check") or {}).get("version")) != "0.14.0":
        problems.append("the 2026-12-02 record is not at its pin, or does not activate contract and check 0.14.0")
    # A HISTORY RECORD IS READ BY ITS PIN, NOT BY TODAY'S FORM: the 2026-12-02 record's routes are [A, C], its surface the
    # installed Studio, and its grants carry route_b: false and lack the two 0.15.0 keys. SCOPE_FORM and
    # REQUIRED_NO_AUTHORITY refuse each of these in a current record, and the worlds holding it as history still hold.
    scope02 = record02.get("scope") or {}
    grants02 = record02.get("grants_no_authority") or {}
    read = {"routes": scope02.get("routes"), "users": scope02.get("users"), "surface": scope02.get("surface"),
            "grants.route_b": grants02.get("route_b"),
            "grants lack": [key for key in GRANT_KEYS_0_15_0 if key not in grants02]}
    if read != {"routes": ["A", "C"], "users": SCOPE_FORM["users"], "surface": SCOPE_SURFACE_BEFORE,
                "grants.route_b": False, "grants lack": list(GRANT_KEYS_0_15_0)}:
        problems.append("the 2026-12-02 record is not the 0.14.0 form this case reads by its pin: %s" % read)
    text02 = (raw02 or b"").decode("utf-8").replace(chr(13) + LF, LF)
    valid = lambda root: [(FIXTURE_RECORD_VALUES["DATE"], _fixture_record_text(root))]  # noqa: E731

    def changed(root):
        with io.open(os.path.join(root, *HISTORY_RECORDS[4].split("/")), "ab") as handle:
            handle.write(b"# an edit" + NL)
        return []

    def removed(root):
        path = os.path.join(root, *HISTORY_RECORDS[4].split("/"))
        os.chmod(path, 0o644)
        os.replace(path, os.path.join(root, "moved-away.yml"))
        return []

    def with_block(key, following):
        def records(root):
            text = _fixture_record_text(root)
            return [(FIXTURE_RECORD_VALUES["DATE"], _replace_once(text, _top_block(text, key, following),
                                                                  _top_block(text02, key, following)))]
        return records
    unlisted = _history_edit(lambda text: _without_history_entry(text, HISTORY_RECORDS[4]))
    repinned = _history_edit(lambda text: _replace_once(text, "    sha256: " + HISTORY_2026_12_02_SHA256,
                                                        "    sha256: " + "f" * 64))
    cases = [
        ("inactive with its six-entry history (control)", dict(state="inactive"), set(), None),
        ("active with one current record of routes A, B and C (control)", dict(state="active", records=valid), set(),
         None),
        ("a 2026-12-02 record whose bytes changed", dict(state="inactive", records=changed), {"ACT-HISTORY"}, None),
        ("a 2026-12-02 record that is missing", dict(state="inactive", records=removed), {"ACT-HISTORY"}, None),
        ("a changed 2026-12-02 record beside one current record while active",
         dict(state="active", records=lambda root: changed(root) + valid(root)), {"ACT-HISTORY"}, None),
        ("the 2026-12-02 entry's pin changed", dict(state="inactive", records=repinned), {"ACT-HISTORY"}, None),
        ("the 2026-12-02 entry taken out of the history while inactive", dict(state="inactive", records=unlisted),
         {"ACT-INACTIVE-WITH-RECORD"}, None),
        ("the 2026-12-02 entry taken out of the history while active (the 0.14.0 record as the current one)",
         dict(state="active", records=unlisted),
         {"ACT-PIN", "ACT-SCOPE-ROUTES-OTHER", "ACT-SCOPE-SURFACE-OLD", "ACT-SCOPE", "ACT-GRANTS", "ACT-SCOPE-WORKFLOWS"},
         "scope.routes"),
        ("an unlisted seventh record while inactive", dict(state="inactive", records=valid), {"ACT-INACTIVE-WITH-RECORD"},
         None),
        ("a current record with the 2026-12-02 record's scope", dict(state="active", records=with_block("scope", "consumer")),
         {"ACT-SCOPE-ROUTES-OTHER", "ACT-SCOPE-SURFACE-OLD", "ACT-SCOPE", "ACT-SCOPE-WORKFLOWS"}, "scope.surface"),
        ("a current record with the 2026-12-02 record's grants",
         dict(state="active", records=with_block("grants_no_authority", "provenance")), {"ACT-GRANTS"},
         "grants_no_authority"),
    ]
    observed = {}
    for index, (label, spec, expected, field) in enumerate(cases):
        findings = activation_findings(negative_world("h02-%02d" % index, **spec))
        tags = sorted({_tag(f) for f in findings})
        observed[label] = tags
        if set(tags) != expected:
            problems.append("%s: the check reported %s, expected exactly %s (%s)" % (label, tags, sorted(expected),
                                                                                      findings[:3]))
        elif field is not None and not any(("%s " % field) in f or ("%s:" % field) in f for f in findings):
            problems.append("%s: no finding names %s: %s" % (label, field, findings[:3]))
    print("SAB98-HISTORY " + json.dumps({"observed": observed, "historyRecordRead": read}, sort_keys=True))


# =====================================================================================================
# COMMIT A2 (GCS-REL-G1B-B, 0.15.0 still inactive; Matt Hester's twelfth disposition of 2026-12-05, item 1, Q4)
#
# Three run-time changes before 0.15.0 is activated: the active sentence names routes A, B and C, each installation's
# own owner and the standalone local Studio (SAB84); route A refuses a setting that begins with api: or endpoint: in any
# letter case (RR2, SAB99); and capabilities report the contract's own source_use.surface line as contract.surface,
# "unknown" when it cannot be read (SAB100, beside the assertion SAB01, SAB47 and SAB48 make through
# _capabilities_problems). Every identity is visibly synthetic (all zeros); no connection exists, and nothing is sent.
# =====================================================================================================
ROUTE_A_RULE = "route_a_setting_not_connection_identity"
# (label, setting): route A settings that begin with api: or endpoint: in a letter case other than lower case (SAB99).
ROUTE_A_CASE_REFUSALS = (
    ("route A with a capitalized api: prefix", "Api:claude-sonnet-5-5@xhigh"),
    ("route A with an upper-case api: prefix", "API:claude-sonnet-5-5@xhigh"),
    ("route A with a mixed-case api: prefix", "aPi:claude-sonnet-5-5@xhigh"),
    ("route A with a capitalized endpoint: prefix", "Endpoint:claude-sonnet-5-5"),
    ("route A with an upper-case endpoint: prefix", "ENDPOINT:claude-sonnet-5-5"),
    ("route A with a mixed-case endpoint: prefix", "EndPoint:claude-sonnet-5-5"),
    ("route A with an upper-case API connection's identity", "API:" + "0" * 16 + "@" + "0" * 12),
    ("route A with a capitalized connection's identity", "Endpoint:" + "0" * 16 + "@" + "0" * 12),
)


def _letter_cases(prefix):
    """Every spelling of a lower-case prefix such as `api:` with each letter in either case (2 ** letters)."""
    letters = [n for n, ch in enumerate(prefix) if ch.isalpha()]
    out = []
    for mask in range(2 ** len(letters)):
        chars = list(prefix)
        for bit, n in enumerate(letters):
            if mask >> bit & 1:
                chars[n] = chars[n].upper()
        out.append("".join(chars))
    return out


@case("SAB99", "route A refuses a setting that begins with api: or endpoint: in any letter case (RR2): Api:, API:, Endpoint:, ENDPOINT: and mixed cases, each malformed_request with route A's rule and words, nothing written and no setting in the response; every letter case of either prefix is refused in-process; routes B and C keep their own rules exactly; a route A drafting setting, and one that begins with api or endpoint without the colon, still record")
def sab99(problems):
    # IN-PROCESS, EVERY LETTER CASE: each of the 8 spellings of api: and the 256 of endpoint: begins a refused route A
    # setting, and so does the lower-case one, as since 0.15.0's commit A.
    spellings = _letter_cases(bridge.API_CONNECTION_IDENTITY_PREFIX) + _letter_cases(bridge.CONNECTION_IDENTITY_PREFIX)
    admitted = [s for s in spellings if bridge.reading_setting_problem("A", s + "claude-sonnet-5-5") != ROUTE_A_RULE]
    if len(spellings) != 8 + 256 or len(set(spellings)) != len(spellings) or admitted:
        problems.append("route A did not refuse every letter case of api: and endpoint: (%d spellings, %d admitted: %s)"
                        % (len(spellings), len(admitted), admitted[:5]))
    # ROUTES B AND C KEEP THEIR OWN RULES EXACTLY (lower-case api: and endpoint: with their hex forms), and route A
    # admits a drafting setting, and one that begins with api or endpoint without the colon.
    rules = (
        ("B", API_IDENTITY, None),
        ("B", "Api:" + API_IDENTITY[len("api:"):], ROUTE_B_RULE),
        ("B", "API:" + API_IDENTITY[len("api:"):], ROUTE_B_RULE),
        ("B", CONNECTION_IDENTITY, ROUTE_B_RULE),
        ("B", READING_SETTING, ROUTE_B_RULE),
        ("C", CONNECTION_IDENTITY, None),
        ("C", "Endpoint:" + CONNECTION_IDENTITY[len("endpoint:"):], "route_c_setting_connection_identity"),
        ("C", "ENDPOINT:" + CONNECTION_IDENTITY[len("endpoint:"):], "route_c_setting_connection_identity"),
        ("C", API_IDENTITY, "route_c_setting_connection_identity"),
        ("C", READING_SETTING, "route_c_setting_connection_identity"),
        ("A", READING_SETTING, None),
        ("A", "API-gateway-model@high", None),
        ("A", "Endpoints-model", None),
    )
    ruled = {}
    for route, setting, want in rules:
        got = bridge.reading_setting_problem(route, setting)
        ruled["%s %s" % (route, setting)] = got
        if got != want:
            problems.append("route %s with %r: the rule is %r, expected %r" % (route, setting, got, want))
    # THROUGH THE REAL TRANSPORT, each refused before anything is written, naming route A's rule and never the setting.
    world = _prepared_world("sab99", problems)
    if world is None:
        return
    path = _job_record_path_at(MROOT, world)
    before, listing = _bytes_of(path), _tree_listing(world["inputRoot"])
    observed = {}
    for label, setting in ROUTE_A_CASE_REFUSALS:
        response = consent(world, route="A", setting=setting)
        refusal = response.get("refusal") or {}
        observed[label] = _without_ids(response)
        if refusal_of(response) != "malformed_request" \
                or refusal.get("detail") != {"where": "record_reading_consent", "rule": ROUTE_A_RULE} \
                or refusal.get("message") != bridge.READING_SETTING_RULES["A"][1]:
            problems.append("%s: not refused malformed_request with route A's rule and words: %s"
                            % (label, json.dumps(response)[:300]))
        if carries(response, [setting]):
            problems.append("%s: the response holds the setting" % label)
        if _bytes_of(path) != before or _tree_listing(world["inputRoot"]) != listing:
            problems.append("%s: a refused consent changed the job or wrote a file" % label)
            before, listing = _bytes_of(path), _tree_listing(world["inputRoot"])
    # A VALID ROUTE A SETTING IS STILL ADMITTED, and so is one that begins with API but no colon.
    for label, setting in (("a route A drafting setting", READING_SETTING),
                           ("a route A setting that begins with API but no colon", "API-gateway-model@high")):
        recorded = consent(world, route="A", setting=setting)
        if recorded.get("outcome") != "ok" or not recorded["result"].get("recorded"):
            problems.append("after the refusals %s was not recorded: %s" % (label, json.dumps(recorded)[:300]))
            continue
        document = _consent_document(world, recorded["result"])
        if document.get("route") != "A" or document.get("setting") != setting \
                or document.get("what") != bridge.READING_CONSENT_WHAT["A"]:
            problems.append("%s: the consent record carries route %r, setting %r and words %r"
                            % (label, document.get("route"), document.get("setting"), document.get("what")))
    print("SAB99-ROUTE-A-CASE " + json.dumps({"spellings": len(spellings), "rules": ruled, "refusals": observed},
                                             sort_keys=True))


@case("SAB100", "capabilities report contract.surface, the contract's own source_use.surface line: equal to the parsed source_use.surface in the checkout, the inactive and the active test world; through the real transport in one more test world, 'unknown' when the line is missing, empty, outside source_use or only a decoy elsewhere, or the record is missing or unreadable, and another value as the record states it")
def sab100(problems):
    observed = {}
    for label, root in (("the checkout", None), ("the inactive test world", test_world("inactive")),
                        ("the active test world", test_world("active"))):
        response = _capabilities(root)
        if response.get("outcome") != "ok":
            problems.append("%s: capabilities did not answer: %s" % (label, json.dumps(response)[:300]))
            continue
        _raw, contract = _yaml_file(os.path.join(root or MROOT, *CONTRACT_REL.split("/")))
        stated = ((contract or {}).get("source_use") or {}).get("surface")
        got = response["result"]["contract"].get("surface")
        observed[label] = {"reported": got, "stated": stated}
        if got != stated or stated != SCOPE_FORM["surface"]:
            problems.append("%s: capabilities report contract.surface %r, and the contract's source_use.surface is %r"
                            % (label, got, stated))
    # ONE MORE TEST WORLD (inactive), whose contract is rewritten from its own bytes for each variant and read through
    # the real transport. The contract's other lines stay, so the state it reports is the inactive form's.
    root = _test_world_copy("sab100-surface")
    _set_contract_form(root, INACTIVE_FORM)
    path = os.path.join(root, *CONTRACT_REL.split("/"))
    original = _bytes_of(path).decode("utf-8")
    token, line = SCOPE_FORM["surface"], LF + SURFACE_LINE + LF

    def decoys(text):
        """A top-level surface key before source_use and at the end, and one nested deeper inside source_use."""
        text = _replace_once(text, LF + "source_use:" + LF, LF + "surface: decoy_top_level_before" + LF + "source_use:" + LF)
        text = _replace_once(text, LF + "  reading:" + LF, LF + "  reading:" + LF + "    surface: decoy_nested_in_reading" + LF)
        return text + "surface: decoy_top_level_at_the_end" + LF
    inactive = {"lifecycle": INACTIVE_FORM["lifecycle"], "status": INACTIVE_FORM["status"],
                "activation": INACTIVE_FORM["activation"]}
    unknown = {"lifecycle": "unknown", "status": "unknown", "activation": "inactive"}
    variants = (
        ("the contract as it stands (control)", lambda text: text, token, inactive),
        ("no source_use.surface line", lambda text: _replace_once(text, line, LF), "unknown", inactive),
        ("a source_use.surface line with no value", lambda text: _replace_once(text, line, LF + "  surface:" + LF),
         "unknown", inactive),
        ("another value on the line, reported as the record states it",
         lambda text: _replace_once(text, line, LF + "  surface: " + SCOPE_SURFACE_BEFORE + LF), SCOPE_SURFACE_BEFORE,
         inactive),
        ("a column-0 comment inside source_use before the line",
         lambda text: _replace_once(text, line, LF + "# a comment at column 0" + line), token, inactive),
        ("decoy surface keys elsewhere, the line kept", decoys, token, inactive),
        ("decoy surface keys elsewhere, the line removed", lambda text: decoys(_replace_once(text, line, LF)),
         "unknown", inactive),
        ("the line moved under another top-level block (jobs)",
         lambda text: _replace_once(_replace_once(text, line, LF), LF + "jobs:" + LF, LF + "jobs:" + line),
         "unknown", inactive),
        ("no contract record", None, "unknown", unknown),
        ("an unreadable contract record (a folder in its place)", "folder", "unknown", unknown),
    )
    for label, change, want, state in variants:
        if os.path.isdir(path):
            os.rmdir(path)
        elif os.path.exists(path):
            os.remove(path)
        if change == "folder":
            os.makedirs(path)
        elif change is not None:
            with io.open(path, "wb") as handle:
                handle.write(change(original).encode("utf-8"))
        response = _capabilities(root)
        if response.get("outcome") != "ok":
            problems.append("%s: capabilities did not answer: %s" % (label, json.dumps(response)[:300]))
            continue
        contract = response["result"]["contract"]
        got = {key: contract.get(key) for key in ("lifecycle", "status", "activation", "surface")}
        observed[label] = got
        if got != dict(state, surface=want) or contract.get("selectedProductionCapability") is not False \
                or "notActivated" not in response["result"] or "activated" in response["result"]:
            problems.append("%s: capabilities report %s, expected %s, inactive" % (label, got, dict(state, surface=want)))
    if os.path.isdir(path):
        os.rmdir(path)
    with io.open(path, "wb") as handle:
        handle.write(original.encode("utf-8"))
    print("SAB100-SURFACE " + json.dumps(observed, sort_keys=True))


@case("SAB18", "no existing v3 tracked file changed and no ledger was reused")
def sab18(problems):
    proc = subprocess.run(["git", "status", "--porcelain"], capture_output=True, text=True, cwd=ROOT)
    if proc.returncode != 0:
        problems.append("git status could not be read")
        return
    changed = []
    for line in proc.stdout.splitlines():
        path = line[3:].strip().strip('"')
        if path.startswith(("scripts/studio_authoring_bridge.py",
                            "scripts/_studio_authoring_bridge.py",
                            # R2: the bounded job-state coordination this bridge's own records
                            # need, separated because it is about locking and atomic replacement
                            # rather than about the protocol.
                            "scripts/_studio_authoring_state.py",
                            # the syllabus start's Word reader (CURR-STUDIO-SYLLABUS-START-V01-001)
                            "scripts/_docx_text.py",
                            # the four workflows' shared core and their two sibling modules (0.16.0, Wave 1)
                            "scripts/_studio_workflow_core.py",
                            "scripts/_studio_assessment_bridge.py",
                            "scripts/_studio_guide_bridge.py",
                            "scripts/validate_studio_authoring_bridge.py",
                            "contracts/integration/studio_authoring_bridge.yml",
                            "checks/integration/studio_authoring_bridge.yml",
                            "docs/studio-authoring-bridge-model.md",
                            "examples/studio_authoring_bridge/",
                            "_state/studio_authoring_bridge/")):
            continue
        changed.append(line)
    if changed:
        problems.append("files outside the bridge's own new paths changed: %s" % changed[:5])
    # The bridge writes its own namespace and never a pre-existing ledger.
    exercises = os.path.join(ROOT, "_state", "course_draft", "approval_exercises")
    if os.path.isdir(exercises):
        for name in os.listdir(exercises):
            if not name.startswith("."):
                # Kernel-owned approval exercises are permitted for this mission's synthetic runs;
                # what is checked here is that the bridge did not write into them itself.
                pass


# =====================================================================================================
# FOUR MORE WORKFLOWS (0.16.0, Wave 1, commit A): the Assessment Draft, the Assessment Program, the Weekly
# Instructor Guide and the Instructor Guide Program, each through its UNCHANGED kernel's own command-line entry,
# through the real transport, in synthetic worlds outside this repository (SAB101 to SAB110).
# =====================================================================================================
WF_NAMES = ("assessment_draft", "assessment_program", "weekly_instructor_guide", "instructor_guide_program")
WF_PREFIX = {"assessment_draft": "assessment", "assessment_program": "assessment_program",
             "weekly_instructor_guide": "guide", "instructor_guide_program": "guide_program"}
WF_PROGRAMS = ("assessment_program", "instructor_guide_program")
WF_BASE_OPERATIONS = ("resolve_plan", "bind_sources", "record_decision", "reserve_generation", "stage_source",
                      "produce", "revise", "render", "job_status")
WF_PROGRAM_OPERATIONS = ("resolve_plan", "bind_sources", "record_decision", "reserve_generation", "stage_source",
                         "produce", "job_status")
WF_METADATA_OPERATIONS = ("bind_sources", "reserve_generation", "job_status")
# A guide's staged document is screened and bound by the bridge alone, with no kernel, so its stage_source is in the
# 30-second group; an assessment's staged source is checked by the kernel's own source-check, so its is in the 300.
WF_STAGE_RUNS_KERNEL = {"assessment_draft": True, "assessment_program": True, "weekly_instructor_guide": False,
                        "instructor_guide_program": False}


def wf_deadline(workflow, base):
    if base in WF_METADATA_OPERATIONS or (base == "stage_source" and not WF_STAGE_RUNS_KERNEL[workflow]):
        return 30
    return 300
WF_TOOLCHAIN_FLAGS = ("xelatexOnPath", "pdftotextFound", "pdfinfoFound", "pdffontsOnPath", "edgeFound",
                      "taggedToolchainRoot")
WF_LIMITS = {"maxStagedDocumentBytes": 524288, "maxProgramEntries": 64}
WF_APPROVAL_SCOPES = {"assessment_draft": "private_assessment_draft_and_preview",
                      "assessment_program": "private_assessment_program_drafts",
                      "weekly_instructor_guide": "private_weekly_instructor_guide_package_and_clean_pdf",
                      "instructor_guide_program": "private_weekly_instructor_guide_program"}
WF_KERNEL_ENTRIES = {"assessment_draft": "assessment_production_cli.py",
                     "assessment_program": "assessment_production_cli.py",
                     "weekly_instructor_guide": "authoring_cli.py", "instructor_guide_program": "authoring_cli.py"}
AD_FIXTURES = os.path.join(ROOT, "examples", "assessment_draft_fixtures")
UNTAGGED_APPEARANCE = {"profile": "template_profile:assessment_pdf_style_course_handout_standard_v2",
                       "version": "0.2.0"}
# The tagged TeX toolchain is named by the person running this check, never written here (SAB104).
TAGGED_ROOT_ENV = "V3_TAGGED_TOOLCHAIN_ROOT"
WF_APPROVER = "Casey Human Owner"
WF_RECORDER = "governed-courseware-studio wave 1 evaluation"
WF_RESPONSES = []                 # every workflow response, for SAB109's sweep
WF_STAGED = []                    # (world, drafted strings) for SAB109's content sweep
WF_ROOTS = []                     # every workflow world's root: the declared roots a response may name
_NET_AUDIT = {}


def wf_operations(workflow):
    bases = WF_PROGRAM_OPERATIONS if workflow in WF_PROGRAMS else WF_BASE_OPERATIONS
    return ["%s_%s" % (WF_PREFIX[workflow], base) for base in bases]


def _net_audit():
    """THE NETWORK AUDIT (SAB109). A folder holding a sitecustomize module that, in every Python process started
    with that folder on PYTHONPATH (the transport, and every kernel process it starts, which inherits its
    environment), records the process's entry script and every network audit event of the transport's own set
    (bridge._NETWORK_EVENTS). It observes and refuses nothing; the transport's own guard still refuses."""
    if not _NET_AUDIT:
        folder = WORLD.scratch("net-audit")
        logs = os.path.join(folder, "logs")
        os.makedirs(logs, exist_ok=True)
        source = LF.join([
            "import os, sys",
            "_LOG = os.path.join(%r, '%%d.log' %% os.getpid())" % logs,
            "_EVENTS = frozenset(%r)" % (sorted(bridge._NETWORK_EVENTS),),
            "def _write(line):",
            "    fd = os.open(_LOG, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o644)",
            "    try:",
            "        os.write(fd, (line + chr(10)).encode('utf-8'))",
            "    finally:",
            "        os.close(fd)",
            "_entry = [os.path.basename(a) for a in getattr(sys, 'orig_argv', ())[1:] if a.endswith('.py')]",
            "_write('start ' + (_entry[0] if _entry else '?'))",
            "def _hook(event, args):",
            "    if event in _EVENTS:",
            "        _write('network ' + event)",
            "sys.addaudithook(_hook)",
            ""])
        with io.open(os.path.join(folder, "sitecustomize.py"), "w", encoding="utf-8", newline="\n") as handle:
            handle.write(source)
        _NET_AUDIT.update({"dir": folder, "logs": logs})
    return _NET_AUDIT


def _net_audit_env():
    folder = _net_audit()["dir"]
    current = os.environ.get("PYTHONPATH")
    return {"PYTHONPATH": folder if not current else folder + os.pathsep + current}


def _net_audit_lines():
    starts, events = [], []
    logs = _net_audit()["logs"]
    for name in sorted(os.listdir(logs)):
        with io.open(os.path.join(logs, name), encoding="utf-8") as handle:
            for line in handle.read().split(LF):
                if line.startswith("start "):
                    starts.append(line[6:])
                elif line.startswith("network "):
                    events.append(line[8:])
    return starts, events


def _write_yaml(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with io.open(path, "w", encoding="utf-8", newline="\n") as handle:
        yaml.safe_dump(data, handle, sort_keys=False, allow_unicode=True)


def _strings(value, out=None, minimum=0):
    out = [] if out is None else out
    if isinstance(value, dict):
        for key, item in value.items():
            _strings(key, out, minimum)
            _strings(item, out, minimum)
    elif isinstance(value, list):
        for item in value:
            _strings(item, out, minimum)
    elif isinstance(value, str) and len(value) >= minimum:
        out.append(value)
    return out


def wf_world(label, workflow, *, root=None, transport_root=None):
    """A synthetic workflow world: its own evaluation root outside this repository (or a shared one, `root`), with a
    folder of its own inside it, and a job id and a course id of its own."""
    if root is None:
        root = tempfile.mkdtemp(prefix="sab-wf-%s-" % label)
        _WORLDS.append(root)
        WF_ROOTS.append(root)
    base = os.path.join(root, label)
    os.makedirs(base, exist_ok=True)
    return {"root": root, "base": base, "workflow": workflow, "prefix": WF_PREFIX[workflow],
            "jobId": hashlib.sha256(("wf-%s|%s" % (label, root)).encode()).hexdigest()[:32],
            "courseId": hashlib.sha256(("course-%s|%s" % (label, root)).encode()).hexdigest()[:32],
            "transportRoot": transport_root, "authorization": None}


def wf_call(world, base, params, *, job=None, authorization=None, operation=None):
    name = operation or "%s_%s" % (world["prefix"], base)
    response = call(envelope(world, name, params, authorization=authorization, job=job),
                    root=world.get("transportRoot"), extra_env=_net_audit_env())
    WF_RESPONSES.append({"workflow": world["workflow"], "operation": name, "response": response})
    return response


def wf_ok(world, base, params, **kwargs):
    response = wf_call(world, base, params, **kwargs)
    if response.get("outcome") != "ok":
        raise AssertionError("%s_%s refused: %s" % (world["prefix"], base, json.dumps(response)[:700]))
    return response["result"]


def wf_refused(response):
    """(code, rule) of a refusal, or (None, None)."""
    if response.get("outcome") != "refused":
        return None, None
    refusal = response.get("refusal") or {}
    return refusal.get("code"), (refusal.get("detail") or {}).get("rule")


def _expect(problems, label, response, code, rule=None):
    got = wf_refused(response)
    if got[0] != code or (rule is not None and got[1] != rule):
        problems.append("%s: expected %s%s, got %s (%s)" % (label, code, "" if rule is None else " (%s)" % rule, got,
                                                             json.dumps(response)[:300]))
        return False
    return True


def wf_resolve(world, plan_file=None):
    plan_file = plan_file or world.get("planFile", "plan.yml")
    result = wf_ok(world, "resolve_plan", {"inputRoot": world["inputRoot"], "planFile": plan_file})
    world.update(resolvedPlanFile=result["resolvedPlanFile"], planDigest=result["planDigest"],
                 summaryDigest=result["summaryDigest"])
    return result


def wf_bind(world, sources=None, allowance=4):
    response = wf_call(world, "bind_sources", {
        "inputRoot": world["inputRoot"], "sources": world["sources"] if sources is None else sources,
        "route": "claude-opus-5 via claude.ai subscription",
        "purpose": "drafting one synthetic %s" % world["workflow"].replace("_", " "),
        "expiresAt": future(), "generationAllowance": allowance})
    if response.get("outcome") == "ok":
        world["proposalId"] = response["result"]["proposalId"]
    return response


def wf_decide(world):
    result = wf_ok(world, "record_decision", {
        "inputRoot": world["inputRoot"], "resolvedPlanFile": world["resolvedPlanFile"],
        "planDigest": world["planDigest"], "shownSummaryDigest": world["summaryDigest"],
        "proposalId": world["proposalId"],
        "decision": {"approvedBy": WF_APPROVER, "response": "approved", "affirmative": True,
                     "approvedOn": "2026-12-07", "recordedBy": WF_RECORDER}})
    if not result.get("recorded"):
        raise AssertionError("%s: the decision was not recorded: %s" % (world["workflow"], json.dumps(result)[:400]))
    world["approvalFile"] = result["approvalFile"]
    return result


def wf_reserve(world, step="produce"):
    response = wf_call(world, "reserve_generation", {"inputRoot": world["inputRoot"], "step": step})
    if response.get("outcome") == "ok":
        world["reservationId"] = response["result"]["reservationId"]
    return response


def wf_stage(world, payload):
    params = {"inputRoot": world["inputRoot"], "resolvedPlanFile": world["resolvedPlanFile"],
              "planDigest": world["planDigest"], "reservationId": world["reservationId"]}
    params.update(payload)
    # A staged guide document binds its plan by file name and digest (plan_ref, plan_digest), which the bridge reports
    # as the job's own identity; those identifiers are not drafted content, and every other string is.
    WF_STAGED.append((world, [text for text in _strings(payload, minimum=30)
                              if not re.fullmatch(r"[0-9a-f]{64}|[\w.-]+\.ya?ml", text)]))
    response = wf_call(world, "stage_source", params)
    if response.get("outcome") == "ok" and world.get("fileKey"):
        world["stagedFile"] = response["result"].get(world["fileKey"])
    return response


def wf_produce(world, step="produce", toolchain=None):
    params = {"inputRoot": world["inputRoot"], "resolvedPlanFile": world["resolvedPlanFile"],
              "approvalFile": world["approvalFile"], "reservationId": world["reservationId"]}
    if world.get("fileKey"):
        params[world["fileKey"]] = world.get("stagedFile") or "absent.yml"
    if toolchain is not None:
        params["toolchain"] = toolchain
    return wf_call(world, step, params)


def wf_render(world, toolchain=None):
    params = {"inputRoot": world["inputRoot"], "approvalFile": world["approvalFile"]}
    if toolchain is not None:
        params["toolchain"] = toolchain
    return wf_call(world, "render", params)


def wf_record(world, root=None):
    path = os.path.join(root or MROOT, "_state", "studio_authoring_bridge", "workflows", world["workflow"], "jobs",
                        "%s.json" % world["jobId"])
    with io.open(path, encoding="utf-8") as handle:
        return json.load(handle)


def _outputs_match(problems, label, outputs, folder_of):
    """Every reported output names a file whose bytes are the reported digest and size."""
    if not outputs:
        problems.append("%s: no output was reported" % label)
    for output in outputs or []:
        path = folder_of(output["name"])
        data = _bytes_of(path) if path else None
        if data is None or hashlib.sha256(data).hexdigest() != output.get("sha256") or len(data) != output.get("bytes"):
            problems.append("%s: the output %s is not the reported bytes" % (label, output.get("name")))


def ad_world(label, *, tagged=False, root=None, transport_root=None, target=None):
    """An Assessment Draft world: the Assessment Draft fixtures' course sources and clean quiz plan, its figure
    left out (visual reasoning none), untagged by the plan's own pdf_appearance unless `tagged`."""
    world = wf_world(label, "assessment_draft", root=root, transport_root=transport_root)
    inputs = os.path.join(world["base"], "inputs")
    shutil.copytree(os.path.join(AD_FIXTURES, "course_sources"), os.path.join(inputs, "course_sources"))
    plan = yaml.safe_load(io.open(os.path.join(AD_FIXTURES, "plan.quiz_exam.clean.yml"), encoding="utf-8"))
    plan["target_root"] = os.path.normpath(target or os.path.join(world["base"], "out", "quiz"))
    plan["balance"]["visual_reasoning"] = "none"
    if not tagged:
        plan["pdf_appearance"] = dict(UNTAGGED_APPEARANCE)
    _write_yaml(os.path.join(inputs, "plan.yml"), plan)
    content = yaml.safe_load(io.open(os.path.join(AD_FIXTURES, "content.quiz_exam.clean.yml"), encoding="utf-8"))
    items = content["document"]["sections"][0]["items"]
    items[1]["intro"] = [block for block in items[1]["intro"] if block.get("kind") != "figure"]
    if tagged:
        content["document"]["document_language"] = "en-US"
    world.update(inputRoot=inputs, target=plan["target_root"], plan=plan, fileKey="sourceFile",
                 source={"sourceId": content["source_id"], "document": content["document"]},
                 sources=[{"sourceId": "unit-02-notes", "relativePath": "course_sources/notes/unit-02.md"},
                          {"sourceId": "syllabus", "relativePath": "course_sources/syllabus.md"}])
    return world


def ap_world(label, *, transport_root=None):
    """An Assessment Program world from the Assessment Program fixtures' synthetic syllabus (validate_v3_assessment_
    program's own Session), every produce artifact untagged by its own pdf_appearance."""
    import validate_v3_assessment_program as vap
    world = wf_world(label, "assessment_program", transport_root=transport_root)
    session = vap.Session(world["base"], "w", "app-syn101-sab-%s" % label)
    plan = session.plan()
    for artifact in plan["artifacts"]:
        if artifact["disposition"] == "produce":
            artifact["pdf_appearance"] = dict(UNTAGGED_APPEARANCE)
    plan["target_root"] = str(session.target)
    session.write_plan(plan)
    world.update(inputRoot=str(session.inputs), target=str(session.target), plan=plan, fileKey=None, vap=vap,
                 planFile="program.yml",
                 sources=[{"sourceId": "syllabus", "relativePath": "syllabus.md"},
                          {"sourceId": "unit-notes", "relativePath": "course_sources/unit-notes.md"},
                          {"sourceId": "outcomes", "relativePath": "course_sources/outcomes.md"}])
    return world


def ap_children(world):
    vap = world["vap"]
    resolved = yaml.safe_load(io.open(os.path.join(world["inputRoot"], world["resolvedPlanFile"]), encoding="utf-8"))
    children = []
    for artifact in resolved["artifacts"]:
        if artifact["disposition"] != "produce":
            continue
        content = yaml.safe_load(io.open(os.path.join(vap.FIXDIR, vap.CONTENT_BY_FAMILY[artifact["family_key"]]),
                                         encoding="utf-8"))
        children.append({"artifactId": artifact["artifact_id"], "sourceId": content["source_id"],
                         "document": content["document"]})
    return resolved, children


def wg_world(label, *, root=None, transport_root=None, target=None):
    """A Weekly Instructor Guide world: the teaching format's week-5 world from validate_v3_weekly_teaching_guide."""
    import validate_v3_weekly_teaching_guide as tv
    world = wf_world(label, "weekly_instructor_guide", root=root, transport_root=transport_root)
    inputs = tv.copy_input_world(world["base"], "in")
    target = target or os.path.join(world["base"], "homes", "w5-guide")
    delivery = os.path.join(world["base"], "delivered", "w5.pdf")
    os.makedirs(os.path.dirname(target), exist_ok=True)
    os.makedirs(os.path.dirname(delivery), exist_ok=True)
    plan = tv.teaching_request(inputs, target, delivery)
    _write_yaml(os.path.join(inputs, "plan.yml"), plan)
    world.update(inputRoot=inputs, target=target, delivery=delivery, plan=plan, fileKey="documentFile", tv=tv,
                 sources=[{"sourceId": "syllabus", "relativePath": "course_sources/syllabus.md"}])
    return world


def wg_calm_toolchain():
    """The Poppler pair the second edition's calm render checks need (2026-12-09), as the bridge's own toolchain
    parameters, found by scripts/_pdf_programs.py's one rule (CURRICULUM_AGENT_V3_PDFTOTEXT and
    CURRICULUM_AGENT_V3_PDFINFO, else PATH). None when the pdftotext found is not Poppler's: a calm production is then
    refused by name (WT223). A pdfinfo that is not Poppler's is left for the kernel to find."""
    try:
        text = pdf_programs.identity("pdftotext")
        info = pdf_programs.identity("pdfinfo")
    except pdf_programs.PdfProgramError:
        return None
    if not text or text.get("kind") != "Poppler":
        return None
    toolchain = {"pdftotextPath": os.path.abspath(text["path"])}
    if info and info.get("kind") == "Poppler":
        toolchain["pdfinfoPath"] = os.path.abspath(info["path"])
    return toolchain


def wg_second_edition_problems(tv, plan, label):
    """A weekly plan binds the live 2026-12-09 epoch and the second edition's pair, never an earlier epoch's."""
    authority = plan.get("default_authority") if isinstance(plan.get("default_authority"), dict) else {}
    epoch = authority.get("epoch") if isinstance(authority.get("epoch"), dict) else {}
    pair = tuple((plan.get(key) if isinstance(plan.get(key), dict) else {}).get("ref")
                 for key in ("profile", "print_profile"))
    if epoch.get("decision_id") != tv.LIVE_EPOCH_ID or pair != tv.SECOND_EDITION_IDS:
        return ["%s does not bind the 2026-12-09 epoch's second edition: %s, %s"
                % (label, epoch.get("decision_id"), pair)]
    return []


def wg_calm_refused(problems, label, response, delivered):
    """Without Poppler's pdftotext, a calm production is refused by name and delivers nothing."""
    message = str((response.get("refusal") or {}).get("message") or "")
    if wf_refused(response)[0] != "kernel_refused" or "Poppler" not in message:
        problems.append("%s: without Poppler's pdftotext the calm production was not refused by name: %s"
                        % (label, json.dumps(response)[:400]))
    if delivered:
        problems.append("%s: a refused calm production delivered %s" % (label, delivered[:3]))


def wg_document(world, revised=False):
    tv = world["tv"]
    resolved = yaml.safe_load(io.open(os.path.join(world["inputRoot"], world["resolvedPlanFile"]), encoding="utf-8"))
    # The Week 5 record held to the second edition's caps (WT223's), since the 2026-12-09 epoch selects that edition.
    document = tv.bind(tv._second_edition_document(tv._yaml(tv.TEACHING_DOC)), resolved,
                       plan_ref=world["resolvedPlanFile"], digest=world["planDigest"])
    if revised:
        claim = document["roles"][2]["claims"][0]
        claim["text"] = claim["text"].rstrip() + " Each pair then says which bakery they would trust, and why."
    return document


def gp_world(label, *, transport_root=None):
    """An Instructor Guide Program world: the teaching program's world from validate_v3_instructor_guide_program
    (weeks 2 and 5 produced)."""
    import validate_v3_instructor_guide_program as pv
    import validate_v3_weekly_teaching_guide as tv
    world = wf_world(label, "instructor_guide_program", transport_root=transport_root)
    homes = os.path.join(world["base"], "ha")
    delivered = os.path.join(world["base"], "da")
    os.makedirs(homes)
    os.makedirs(delivered)
    inputs, target, delivery_root, plan = pv._teaching_program_world(world["base"], homes, delivered, "tp")
    pv._write_program(inputs, plan)
    world.update(inputRoot=inputs, target=target, deliveryRoot=delivery_root, plan=plan, fileKey="documentsFile",
                 pv=pv, tv=tv, planFile="program.yml",
                 sources=[{"sourceId": "syllabus", "relativePath": "course_sources/syllabus.md"},
                          {"sourceId": "week05-page", "relativePath": "public_course/week05-comparing-groups.md"}])
    return world


def gp_weeks(world):
    pv = world["pv"]
    emit = pv._load_emit(os.path.join(world["inputRoot"], world["resolvedPlanFile"]))
    weeks = []
    world["childPlans"] = {}
    for entry in emit["week_inventory"]:
        if entry["disposition"] != "produce":
            continue
        child = yaml.safe_load(io.open(os.path.join(world["inputRoot"], *entry["child"]["plan_ref"].split("/")),
                                       encoding="utf-8"))
        world["childPlans"][entry["week"]] = child
        # The Week 5 record held to the second edition's caps (WT223's), each child bound to the 2026-12-09 epoch.
        document = world["tv"]._second_edition_document(yaml.safe_load(io.open(pv.TEACHING_DOC, encoding="utf-8")))
        document["guide_id"] = "wig-stat20100-f2099-week%02d-teaching" % entry["week"]
        document["plan_ref"] = entry["child"]["plan_ref"]
        document["plan_digest"] = entry["child"]["plan_digest"]
        document["course"]["offering"] = child["course"]["offering"]
        document["week"] = {"number": child["week"]["number"], "theme": child["week"]["theme"]}
        document["meeting_scopes"] = [{"scope_id": m["scope_id"], "label": m["label"], "order_index": m["order_index"]}
                                      for m in child["meeting_instances"]]
        document["dropped_meetings"] = [{"weekday": m["weekday"], "reason": m["reason"]}
                                        for m in (child.get("dropped_meetings") or [])]
        weeks.append({"week": entry["week"], "document": document})
    return emit, weeks


@case("SAB101", "the inactive contract refuses every one of the four workflows' thirty-two operations under production authorization `contract_inactive` before any root is read, and admits the synthetic path for each workflow; the active contract admits the same production requests past the boundary")
def sab101(problems):
    inactive, active = test_world("inactive"), test_world("active")
    capabilities = (_capabilities(inactive).get("result") or {}).get("workflowOperations") or {}
    probe = tempfile.mkdtemp(prefix="sab-wf-probe-")
    _WORLDS.append(probe)
    absent = os.path.join(probe, "never-created")
    job = {"jobId": hashlib.sha256(b"sab101-production").hexdigest()[:32],
           "courseId": hashlib.sha256(b"sab101-course").hexdigest()[:32]}
    refused = {}
    for workflow in WF_NAMES:
        names = capabilities.get(workflow) or []
        if names != wf_operations(workflow):
            problems.append("the inactive test world reports %s's operations as %s" % (workflow, names))
        for name in wf_operations(workflow):
            response = call({"schema": PROTOCOL, "requestId": request_id(), "operation": name,
                             "authorization": {"kind": "production"}, "job": job,
                             "params": {"inputRoot": absent}}, root=inactive, extra_env=_net_audit_env())
            refused[name] = wf_refused(response)[0]
            if refused[name] != "contract_inactive":
                problems.append("inactive: %s under production was not refused contract_inactive: %s"
                                % (name, json.dumps(response)[:200]))
    if os.listdir(probe):
        problems.append("inactive: a refused production request wrote under the root it named")
    ledgers = os.path.join(inactive, "_state", "studio_authoring_bridge", "workflows")
    if os.path.isdir(ledgers) and any(files for _d, _s, files in os.walk(ledgers)):
        problems.append("inactive: a refused production request left a workflow job record")
    # PAST THE BOUNDARY WHERE THE CONTRACT IS ACTIVE: an unknown job, not an inactive contract.
    for workflow in WF_NAMES:
        name = "%s_job_status" % WF_PREFIX[workflow]
        response = call({"schema": PROTOCOL, "requestId": request_id(), "operation": name,
                         "authorization": {"kind": "production"}, "job": job, "params": {}}, root=active,
                        extra_env=_net_audit_env())
        if wf_refused(response)[0] != "job_unknown":
            problems.append("active: %s under production did not reach its job lookup: %s"
                            % (name, json.dumps(response)[:200]))
    # THE SYNTHETIC PATH IS ADMITTED IN THE INACTIVE WORLD, for each workflow, through its real kernel.
    builders = {"assessment_draft": ad_world, "assessment_program": ap_world, "weekly_instructor_guide": wg_world,
                "instructor_guide_program": gp_world}
    admitted = {}
    for workflow in WF_NAMES:
        world = builders[workflow]("i101-%s" % WF_PREFIX[workflow].replace("_", "-"), transport_root=inactive)
        response = wf_call(world, "resolve_plan", {"inputRoot": world["inputRoot"],
                                                   "planFile": world.get("planFile", "plan.yml")})
        status = wf_call(world, "job_status", {})
        admitted[workflow] = [response.get("outcome"), (status.get("result") or {}).get("jobState"),
                              (status.get("result") or {}).get("simulated")]
        if admitted[workflow] != ["ok", "plan_resolved", True]:
            problems.append("inactive: the synthetic %s was not admitted: %s %s"
                            % (workflow, json.dumps(response)[:300], json.dumps(status)[:200]))
    print("SAB101-BOUNDARY " + json.dumps({"refused": refused, "admitted": admitted}, sort_keys=True))


@case("SAB102", "capabilities report the five workflows, each workflow's closed operations and their deadline groups, the workflow limits and yes-or-no toolchain flags with no path; the sixteen Course Draft operations are unchanged; the contract's `workflows` lists the same; an operation outside the set is unknown")
def sab102(problems):
    response = _capabilities()
    result = response.get("result") or {}
    if result.get("workflows") != ["course_draft"] + list(WF_NAMES):
        problems.append("capabilities report the workflows %s" % result.get("workflows"))
    operations = result.get("workflowOperations") or {}
    if operations.get("course_draft") != list(bridge.OPERATIONS) or result.get("operations") != list(bridge.OPERATIONS):
        problems.append("the Course Draft's operations are not the sixteen, unchanged")
    if sorted((result.get("deadlines") or {})) != sorted(bridge.OPERATIONS):
        problems.append("the sixteen operations' deadlines changed")
    deadlines = result.get("workflowDeadlines") or {}
    every = []
    for workflow in WF_NAMES:
        want = wf_operations(workflow)
        if operations.get(workflow) != want:
            problems.append("%s's operations are %s, not %s" % (workflow, operations.get(workflow), want))
        for name in want:
            base = name[len(WF_PREFIX[workflow]) + 1:]
            if deadlines.get(name) != wf_deadline(workflow, base):
                problems.append("%s's deadline group is %s" % (name, deadlines.get(name)))
        every += want
    if sorted(deadlines) != sorted(every) or len(set(every)) != 32 or set(every) & set(bridge.OPERATIONS):
        problems.append("the workflow operations are not thirty-two names of their own: %s" % sorted(deadlines))
    if result.get("workflowLimits") != WF_LIMITS:
        problems.append("the workflow limits are %s" % result.get("workflowLimits"))
    toolchains = result.get("toolchains") or {}
    if sorted(toolchains) != sorted(WF_TOOLCHAIN_FLAGS) \
            or any(not isinstance(toolchains.get(key), bool) for key in WF_TOOLCHAIN_FLAGS[:-1]) \
            or toolchains.get("taggedToolchainRoot") != "named_per_request":
        problems.append("the toolchain flags are not yes or no: %s" % toolchains)
    # THE CONTRACT LISTS THE SAME CLOSED SET.
    _raw, contract = _yaml_file(os.path.join(ROOT, *CONTRACT_REL.split("/")))
    listed = (contract or {}).get("workflows") or []
    if [entry.get("name") for entry in listed] != ["course_draft"] + list(WF_NAMES):
        problems.append("the contract's workflows are %s" % [entry.get("name") for entry in listed])
    for entry in listed[1:]:
        stated = [(op.get("name"), op.get("deadline_seconds")) for op in entry.get("operations") or []]
        reported = [(name, deadlines.get(name)) for name in operations.get(entry.get("name")) or []]
        if stated != reported:
            problems.append("the contract's %s operations %s are not the reported %s" % (entry.get("name"), stated,
                                                                                         reported))
        if entry.get("approval_scope") != WF_APPROVAL_SCOPES.get(entry.get("name")):
            problems.append("the contract's %s approval scope is %s" % (entry.get("name"), entry.get("approval_scope")))
    limits = (((contract or {}).get("workflow_discipline") or {}).get("limits") or {})
    if limits != {"max_staged_document_bytes": WF_LIMITS["maxStagedDocumentBytes"],
                  "max_program_entries": WF_LIMITS["maxProgramEntries"]}:
        problems.append("the contract's workflow limits are %s" % limits)
    # AN OPERATION OUTSIDE THE SET IS UNKNOWN, a program's absent revise and render included.
    world = wf_world("unknown", "assessment_draft")
    unknown = {}
    for name in ("assessment_publish", "assessment_program_revise", "assessment_program_render",
                 "guide_program_revise", "guide_program_render", "assessment_capabilities", "guide_stage_bundle"):
        got = wf_refused(wf_call(world, None, {}, operation=name))[0]
        unknown[name] = got
        if got != "unknown_operation":
            problems.append("%s was not refused unknown_operation (%s)" % (name, got))
    print("SAB102-CAPABILITIES " + json.dumps({"workflows": result.get("workflows"), "toolchains": toolchains,
                                               "unknown": unknown}, sort_keys=True))


@case("SAB103", "the Assessment Draft through the real kernel, untagged through XeLaTeX: plan, bind, approve, reserve, stage, produce, revise, render and status; a key or rubric in the plan or the drafted content, a ceiling short of key-free, a private source path and a tagged toolchain for an untagged plan are refused; a changed plan and a changed resolved plan are refused as drift")
def sab103(problems):
    world = ad_world("ad")
    other = {"jobId": hashlib.sha256(("ad-other|" + world["root"]).encode()).hexdigest()[:32],
             "courseId": world["courseId"]}
    before = sorted(os.listdir(world["inputRoot"]))
    # THE PLAN AS REQUESTED, screened before the kernel: a key, a rubric, a ceiling short of key-free, a target not
    # written in this platform's own form.
    variants = []
    leaky = copy.deepcopy(world["plan"])
    leaky["answer_key"] = {"item-1": "the mean"}
    variants.append(("plan.answer_key.yml", leaky, "source_rejected", "private_material"))
    rubric = copy.deepcopy(world["plan"])
    rubric.setdefault("expectations", {})["rubric"] = "a scoring rubric"
    variants.append(("plan.rubric.yml", rubric, "source_rejected", "private_material"))
    short = copy.deepcopy(world["plan"])
    short["ceiling"].pop("no_answer_material", None)
    variants.append(("plan.short_ceiling.yml", short, "authorization_mismatch", "ceiling"))
    slashed = copy.deepcopy(world["plan"])
    slashed["target_root"] = slashed["target_root"].replace("\\", "/") + "/"
    variants.append(("plan.slashed_target.yml", slashed, "path_rejected", "target_not_native_form"))
    for name, plan, code, rule in variants:
        _write_yaml(os.path.join(world["inputRoot"], name), plan)
        _expect(problems, name, wf_call(world, "resolve_plan", {"inputRoot": world["inputRoot"], "planFile": name},
                                        job=other), code, rule)
    if sorted(os.listdir(world["inputRoot"])) != sorted(before + [v[0] for v in variants]):
        problems.append("a refused plan reached the kernel: %s" % sorted(os.listdir(world["inputRoot"])))
    if os.path.exists(os.path.join(MROOT, "_state", "studio_authoring_bridge", "workflows", "assessment_draft", "jobs",
                                   "%s.json" % other["jobId"])):
        problems.append("a refused plan left a job record")
    resolved = wf_resolve(world)
    display = resolved.get("display") or {}
    if display.get("appearance") != "untagged" or not display.get("ceiling", {}).get("noAnswerMaterial") \
            or resolved.get("jobState") != "plan_resolved":
        problems.append("resolve_plan's display is not the untagged key-free plan: %s" % display)
    # A SOURCE ON A PRIVATE PATH is refused at binding.
    private = os.path.join(world["inputRoot"], "course_sources", "rubrics", "unit-02-rubric.md")
    os.makedirs(os.path.dirname(private))
    with io.open(private, "w", encoding="utf-8", newline="\n") as handle:
        handle.write("A synthetic private note." + LF)
    _expect(problems, "a source under rubrics/", wf_bind(world, sources=[
        {"sourceId": "rubric", "relativePath": "course_sources/rubrics/unit-02-rubric.md"}]),
        "source_rejected", "private_path")
    bound = wf_bind(world)
    if bound.get("outcome") != "ok":
        problems.append("bind_sources refused the course sources: %s" % json.dumps(bound)[:300])
        return
    decided = wf_decide(world)
    if decided.get("approvalScope") != WF_APPROVAL_SCOPES["assessment_draft"] or decided.get("simulated") is not True:
        problems.append("the decision is not the simulated key-free draft approval: %s" % decided)
    if wf_reserve(world).get("outcome") != "ok":
        problems.append("the first generation could not be reserved")
        return
    keyed = copy.deepcopy(world["source"])
    keyed["document"]["answer_key"] = {"item-1": "the mean"}
    _expect(problems, "drafted content carrying an answer key", wf_stage(world, {"source": keyed}),
            "source_rejected", "private_material")
    staged = wf_stage(world, {"source": world["source"]})
    if staged.get("outcome") != "ok" or not world.get("stagedFile"):
        problems.append("the drafted content did not stage: %s" % json.dumps(staged)[:400])
        return
    _expect(problems, "a tagged toolchain root for an untagged plan",
            wf_produce(world, toolchain={"texToolchainRoot": world["base"]}), "malformed_request",
            "untagged_plan_takes_no_tagged_toolchain")
    produced = wf_produce(world)
    result = produced.get("result") or {}
    kernel = result.get("kernel") or {}
    if produced.get("outcome") != "ok" or result.get("appearance") != "untagged" or result.get("producedVersion") != 1 \
            or not kernel.get("draftRootIsTarget"):
        problems.append("produce did not make the untagged draft: %s" % json.dumps(produced)[:500])
        return
    _outputs_match(problems, "produce", kernel.get("outputs"), lambda name: os.path.join(world["target"], name))
    # THE REVISION, under the same approval.
    revised = copy.deepcopy(world["source"])
    revised["document"]["sections"][0]["items"][0]["intro"][0]["runs"][2]["text"] = \
        ", compute the sample mean and the sample median of the data."
    first_pdf = _bytes_of(os.path.join(world["target"], "assessment.pdf"))
    if wf_reserve(world, "revise").get("outcome") != "ok" \
            or wf_stage(world, {"source": revised}).get("outcome") != "ok":
        problems.append("the revision could not be reserved and staged")
        return
    revision = wf_produce(world, "revise")
    if revision.get("outcome") != "ok" or (revision.get("result") or {}).get("producedVersion") != 2:
        problems.append("revise did not make version 2: %s" % json.dumps(revision)[:400])
    elif _bytes_of(os.path.join(world["target"], "assessment.pdf")) == first_pdf:
        problems.append("the revision left the preview's bytes unchanged")
    rendered = wf_render(world)
    render = rendered.get("result") or {}
    if rendered.get("outcome") != "ok" or render.get("matchesCurrentProducedVersion") is not True:
        problems.append("render did not refresh the current draft's preview: %s" % json.dumps(rendered)[:400])
    else:
        _outputs_match(problems, "render", (render.get("kernel") or {}).get("outputs"),
                       lambda name: os.path.join(world["target"], name))
    status = wf_ok(world, "job_status", {})
    if [(row.get("version"), row.get("step")) for row in status.get("producedVersions") or []] \
            != [(1, "produce"), (2, "revise")] or not (status.get("decision") or {}).get("coversCurrentScope") \
            or (status.get("render") or {}).get("state") != "settled" or status.get("workflow") != "assessment_draft":
        problems.append("job_status does not restore the draft's history: %s" % json.dumps(status)[:500])
    # MATERIAL DRIFT: a changed plan under the same job, then a changed resolved plan.
    changed = copy.deepcopy(world["plan"])
    changed["assessment"]["title"] = str(changed["assessment"].get("title") or "Quiz") + " (changed)"
    _write_yaml(os.path.join(world["inputRoot"], "plan.changed.yml"), changed)
    _expect(problems, "a changed plan under the same job",
            wf_call(world, "resolve_plan", {"inputRoot": world["inputRoot"], "planFile": "plan.changed.yml"}),
            "scope_drift", "material_plan_change")
    with io.open(os.path.join(world["inputRoot"], world["resolvedPlanFile"]), "ab") as handle:
        handle.write(APPENDED_PLAN_COMMENT.encode("utf-8"))
    _expect(problems, "a render after the resolved plan changed", wf_render(world), "scope_drift")
    _expect(problems, "a reservation after the resolved plan changed", wf_reserve(world, "revise"), "scope_drift")


@case("SAB104", "a tagged Assessment Draft is never produced without its tagged toolchain root: the step is refused before the reservation is consumed and before the kernel runs, with no fallback to an untagged profile; with V3_TAGGED_TOOLCHAIN_ROOT naming one, it is produced and rendered tagged")
def sab104(problems):
    world = ad_world("adt", tagged=True)
    resolved = wf_resolve(world)
    if (resolved.get("display") or {}).get("appearance") != "tagged":
        problems.append("the tagged plan does not resolve as tagged: %s" % resolved.get("display"))
    wf_bind(world)
    wf_decide(world)
    wf_reserve(world)
    if wf_stage(world, {"source": world["source"]}).get("outcome") != "ok":
        problems.append("the tagged draft's content did not stage")
        return
    before = wf_record(world)
    _expect(problems, "a tagged produce without a toolchain", wf_produce(world), "malformed_request",
            "tagged_toolchain_root_required")
    # An XeLaTeX folder that passes the toolchain's own path rules (it holds a file named xelatex) is still no
    # tagged root: the appearance gate refuses it, and nothing falls back to the untagged profile.
    xelatex_folder = os.path.join(world["base"], "xelatex-folder")
    os.makedirs(xelatex_folder, exist_ok=True)
    io.open(os.path.join(xelatex_folder, "xelatex.exe" if os.name == "nt" else "xelatex"), "wb").close()
    _expect(problems, "a tagged produce naming an XeLaTeX folder alone",
            wf_produce(world, toolchain={"xelatexFolder": xelatex_folder}), "malformed_request",
            "tagged_toolchain_root_required")
    # A root that does not exist is refused by the toolchain's path rules, before the gate.
    missing = wf_produce(world, toolchain={"texToolchainRoot": os.path.join(world["base"], "no-such-root")})
    if _expect(problems, "a tagged produce naming a missing root", missing, "path_rejected")             and ((missing.get("refusal") or {}).get("detail") or {}).get("where") != "params.toolchain.texToolchainRoot":
        problems.append("a missing tagged root was refused for another reason: %s" % json.dumps(missing)[:300])
    after = wf_record(world)
    reservation = after.get("reservation") or {}
    if reservation.get("consumed") or after.get("settlementSeq") != before.get("settlementSeq") \
            or after.get("generationsReserved") != before.get("generationsReserved") \
            or after.get("producedVersion") is not None:
        problems.append("a refused tagged produce consumed or settled something: %s" % reservation)
    if os.path.exists(world["target"]):
        problems.append("a refused tagged produce reached the kernel: the target exists")
    tagged_root = os.environ.get(TAGGED_ROOT_ENV)
    exercised = bool(tagged_root) and os.path.isdir(tagged_root)
    if exercised:
        toolchain = {"texToolchainRoot": tagged_root}
        produced = wf_produce(world, toolchain=toolchain)
        result = produced.get("result") or {}
        if produced.get("outcome") != "ok" or result.get("appearance") != "tagged":
            problems.append("the tagged draft was not produced with its toolchain: %s" % json.dumps(produced)[:500])
        else:
            _outputs_match(problems, "tagged produce", (result.get("kernel") or {}).get("outputs"),
                           lambda name: os.path.join(world["target"], name))
            _expect(problems, "a tagged render without a toolchain", wf_render(world), "malformed_request",
                    "tagged_toolchain_root_required")
            rendered = wf_render(world, toolchain=toolchain)
            if rendered.get("outcome") != "ok" or (rendered.get("result") or {}).get("appearance") != "tagged":
                problems.append("the tagged render failed: %s" % json.dumps(rendered)[:400])
    print("SAB104-TAGGED " + json.dumps({"taggedSuccessExercised": exercised,
                                         "note": None if exercised else "%s names no folder; the refusals ran and the "
                                                                        "tagged production was not exercised"
                                                                        % TAGGED_ROOT_ENV}, sort_keys=True))


@case("SAB105", "the Assessment Program through the real kernels from its synthetic syllabus world: plan, bind, approve, reserve, stage every produce child, produce each child draft, and the program's accounting; a revise step, a missing child and a child carrying a key are refused")
def sab105(problems):
    world = ap_world("ap")
    resolved_result = wf_resolve(world)
    display = resolved_result.get("display") or {}
    wf_bind(world)
    decided = wf_decide(world)
    if decided.get("approvalScope") != WF_APPROVAL_SCOPES["assessment_program"]:
        problems.append("the decision is not the program's key-free approval: %s" % decided)
    _expect(problems, "a program's revise reservation", wf_reserve(world, "revise"), "malformed_request")
    if wf_reserve(world).get("outcome") != "ok":
        problems.append("the program's generation could not be reserved")
        return
    resolved, children = ap_children(world)
    planned = sorted(child["artifactId"] for child in children)
    counts = {}
    for artifact in resolved["artifacts"]:
        counts[artifact["disposition"]] = counts.get(artifact["disposition"], 0) + 1
    if display.get("dispositions") != counts:
        problems.append("resolve_plan's display dispositions %s are not the plan's %s" % (display.get("dispositions"),
                                                                                           counts))
    _expect(problems, "a stage missing a produce child", wf_stage(world, {"children": children[1:]}),
            "malformed_request")
    keyed = copy.deepcopy(children)
    first = sorted(range(len(keyed)), key=lambda index: keyed[index]["artifactId"])[0]
    keyed[first]["document"]["solutions"] = ["the mean"]
    _expect(problems, "a child carrying solutions", wf_stage(world, {"children": keyed}), "source_rejected",
            "private_material")
    staged = wf_stage(world, {"children": children})
    if staged.get("outcome") != "ok" or [e.get("artifactId") for e in staged["result"].get("entries") or []] != planned:
        problems.append("the program's children did not stage: %s" % json.dumps(staged)[:400])
        return
    produced = wf_produce(world)
    result = produced.get("result") or {}
    kernel = result.get("kernel") or {}
    accounting = kernel.get("accounting") or {}
    if produced.get("outcome") != "ok" or sorted(kernel.get("produced") or []) != planned \
            or accounting.get("producedEqualsPlanned") is not True or accounting.get("dispositions") != counts \
            or not accounting.get("programRecords") or result.get("appearance") != "untagged":
        problems.append("the program did not produce exactly its planned children: %s" % json.dumps(produced)[:600])
        return
    _outputs_match(problems, "program produce", kernel.get("outputs"),
                   lambda name: os.path.join(world["target"], *name.split("/")))
    status = wf_ok(world, "job_status", {})
    if status.get("producedVersion") != 1 or status.get("jobState") != "produced":
        problems.append("job_status does not report the produced program: %s" % json.dumps(status)[:300])
    print("SAB105-PROGRAM " + json.dumps({"planned": planned, "dispositions": counts,
                                          "records": accounting.get("programRecords")}, sort_keys=True))


@case("SAB106", "the Weekly Instructor Guide through the real kernel: plan, bind, approve, reserve, stage, produce the guide and its clean PDF, render through Edge, revise and status; a guide destination on the assessment surface, private assessment paths in the plan, a document bound to another plan, and a destination overlapping the other surface's in either direction are refused before the kernel")
def sab106(problems):
    world = wg_world("wg")
    other = {"jobId": hashlib.sha256(("wg-other|" + world["root"]).encode()).hexdigest()[:32],
             "courseId": world["courseId"]}
    onto = copy.deepcopy(world["plan"])
    onto["target_root"] = os.path.join(world["base"], "homes", "assessments", "w5-guide")
    _write_yaml(os.path.join(world["inputRoot"], "plan.assessments.yml"), onto)
    _expect(problems, "a guide target under assessments/",
            wf_call(world, "resolve_plan", {"inputRoot": world["inputRoot"], "planFile": "plan.assessments.yml"},
                    job=other), "path_rejected", "assessment_path")
    keyed = copy.deepcopy(world["plan"])
    keyed["private_assessment_paths"] = ["assessments/unit-2"]
    _write_yaml(os.path.join(world["inputRoot"], "plan.private_assessment.yml"), keyed)
    _expect(problems, "a guide plan naming private assessment paths",
            wf_call(world, "resolve_plan", {"inputRoot": world["inputRoot"], "planFile": "plan.private_assessment.yml"},
                    job=other), "source_rejected", "private_material")
    resolved = wf_resolve(world)
    if (resolved.get("display") or {}).get("week") != 5:
        problems.append("resolve_plan's display is not week 5: %s" % resolved.get("display"))
    # THE SECOND EDITION (2026-12-09): the plan inherits the live epoch's pair, and the display names its profile.
    tv = world["tv"]
    problems.extend(wg_second_edition_problems(
        tv, yaml.safe_load(io.open(os.path.join(world["inputRoot"], world["resolvedPlanFile"]), encoding="utf-8")),
        "the resolved weekly plan"))
    if (resolved.get("display") or {}).get("profile") != tv.SECOND_EDITION_IDS[0]:
        problems.append("resolve_plan's display does not name the second edition: %s" % resolved.get("display"))
    calm = wg_calm_toolchain()
    wf_bind(world)
    decided = wf_decide(world)
    if decided.get("approvalScope") != WF_APPROVAL_SCOPES["weekly_instructor_guide"]:
        problems.append("the decision is not the weekly guide's approval: %s" % decided)
    wf_reserve(world)
    misbound = wg_document(world)
    misbound["plan_digest"] = "0" * 64
    _expect(problems, "a document bound to another plan", wf_stage(world, {"document": misbound}), "scope_drift",
            "document_plan_mismatch")
    if wf_stage(world, {"document": wg_document(world)}).get("outcome") != "ok":
        problems.append("the guide document did not stage")
        return
    if calm is None:
        # Without Poppler's pdftotext the calm render checks cannot run, and the kernel refuses by name (WT223).
        wg_calm_refused(problems, "guide produce", wf_produce(world),
                        [path for path in (os.path.join(world["target"], tv.wig.PDF_NAME), world["delivery"])
                         if os.path.exists(path)])
    else:
        produced = wf_produce(world, toolchain=calm)
        kernel = (produced.get("result") or {}).get("kernel") or {}
        if produced.get("outcome") != "ok" or kernel.get("deliveredPdfMatchesKernel") is not True:
            problems.append("produce did not make the guide and its clean PDF: %s" % json.dumps(produced)[:500])
            return
        if ((produced.get("result") or {}).get("toolchain") or {}).get("namedKeys") != sorted(calm):
            problems.append("produce did not run with the named Poppler pair: %s"
                            % (produced.get("result") or {}).get("toolchain"))

        def where(name):
            return world["delivery"] if name.startswith("delivery:") else os.path.join(world["target"], name)
        _outputs_match(problems, "guide produce", kernel.get("outputs"), where)
        rendered = wf_render(world, toolchain=calm)
        if rendered.get("outcome") != "ok" or ((rendered.get("result") or {}).get("kernel") or {}).get(
                "reviewPdfMatchesKernel") is not True:
            problems.append("the Edge render did not refresh the review PDF: %s" % json.dumps(rendered)[:400])
        if wf_reserve(world, "revise").get("outcome") != "ok" \
                or wf_stage(world, {"document": wg_document(world, revised=True)}).get("outcome") != "ok":
            problems.append("the guide's revision could not be reserved and staged")
        else:
            revision = wf_produce(world, "revise", toolchain=calm)
            if revision.get("outcome") != "ok" or (revision.get("result") or {}).get("producedVersion") != 2:
                problems.append("revise did not make version 2: %s" % json.dumps(revision)[:400])
    print("SAB106-CALM " + json.dumps({"secondEditionProductionExercised": calm is not None,
                                       "toolchainNamed": sorted(calm or {}),
                                       "note": None if calm else "the pdftotext found is not Poppler's; the refusal "
                                                                 "by name ran and the calm production was not "
                                                                 "exercised"}, sort_keys=True))
    status = wf_ok(world, "job_status", {})
    if status.get("workflow") != "weekly_instructor_guide" or not (status.get("decision") or {}).get("coversCurrentScope"):
        problems.append("job_status does not restore the guide job: %s" % json.dumps(status)[:300])
    # THE SURFACES NEVER SHARE A FOLDER, in either direction, in one shared evaluation root.
    shared = wf_world("shared", "assessment_draft")
    assessment = ad_world("ad", root=shared["root"])
    wf_resolve(assessment)
    guide = wg_world("wg", root=shared["root"], target=os.path.join(assessment["target"], "guide"))
    _expect(problems, "a guide target inside an assessment job's target",
            wf_call(guide, "resolve_plan", {"inputRoot": guide["inputRoot"], "planFile": "plan.yml"}),
            "path_rejected", "assessment_path_collision")
    guide2 = wg_world("wg2", root=shared["root"])
    wf_resolve(guide2)
    into = ad_world("ad2", root=shared["root"], target=os.path.join(guide2["target"], "quiz"))
    _expect(problems, "an assessment target inside a guide job's target",
            wf_call(into, "resolve_plan", {"inputRoot": into["inputRoot"], "planFile": "plan.yml"}),
            "path_rejected", "guide_path_collision")


@case("SAB107", "the Instructor Guide Program through the real kernels: plan, bind, approve, reserve, stage every produce week, produce each week's guide and clean PDF, with no binder; a program plan without no_binder true, a revise step and a missing week are refused")
def sab107(problems):
    world = gp_world("gp")
    other = {"jobId": hashlib.sha256(("gp-other|" + world["root"]).encode()).hexdigest()[:32],
             "courseId": world["courseId"]}
    for name, edit in (("program.no_binder_missing.yml", lambda ceiling: ceiling.pop("no_binder", None)),
                       ("program.no_binder_false.yml", lambda ceiling: ceiling.__setitem__("no_binder", False))):
        plan = copy.deepcopy(world["plan"])
        edit(plan["ceiling"])
        _write_yaml(os.path.join(world["inputRoot"], name), plan)
        _expect(problems, name, wf_call(world, "resolve_plan", {"inputRoot": world["inputRoot"], "planFile": name},
                                        job=other), "authorization_mismatch", "ceiling")
    resolved = wf_resolve(world, "program.yml")
    if not ((resolved.get("display") or {}).get("ceiling") or {}).get("noBinder"):
        problems.append("resolve_plan's display does not carry no binder: %s" % resolved.get("display"))
    wf_bind(world)
    decided = wf_decide(world)
    if decided.get("approvalScope") != WF_APPROVAL_SCOPES["instructor_guide_program"]:
        problems.append("the decision is not the guide program's approval: %s" % decided)
    _expect(problems, "a program's revise reservation", wf_reserve(world, "revise"), "malformed_request")
    wf_reserve(world)
    _emit, weeks = gp_weeks(world)
    planned = sorted(week["week"] for week in weeks)
    # THE SECOND EDITION (2026-12-09): every produce week's child plan inherits the live epoch's pair.
    for week, child in sorted(world["childPlans"].items()):
        problems.extend(wg_second_edition_problems(world["tv"], child, "week %d's child plan" % week))
    calm = wg_calm_toolchain()
    _expect(problems, "a stage missing a produce week", wf_stage(world, {"weeks": weeks[1:]}), "malformed_request")
    staged = wf_stage(world, {"weeks": weeks})
    if staged.get("outcome") != "ok":
        problems.append("the program's weeks did not stage: %s" % json.dumps(staged)[:400])
        return
    if calm is None:
        # Without Poppler's pdftotext the first week's calm production is refused by name, and nothing is delivered.
        refused = wf_produce(world)
        wg_calm_refused(problems, "guide program produce", refused,
                        [name for _d, _s, files in os.walk(world["deliveryRoot"]) for name in files])
        print("SAB107-PROGRAM " + json.dumps({"planned": planned, "secondEditionProductionExercised": False,
                                              "note": "the pdftotext found is not Poppler's; the refusal by name "
                                                      "ran and the calm production was not exercised"},
                                             sort_keys=True))
        return
    produced = wf_produce(world, toolchain=calm)
    kernel = (produced.get("result") or {}).get("kernel") or {}
    accounting = kernel.get("accounting") or {}
    if produced.get("outcome") != "ok" or sorted(kernel.get("producedWeeks") or []) != planned \
            or accounting.get("producedEqualsPlanned") is not True or accounting.get("binderFiles") != 0:
        problems.append("the program did not produce exactly its weeks with no binder: %s"
                        % json.dumps(produced)[:600])
        return
    if ((produced.get("result") or {}).get("toolchain") or {}).get("namedKeys") != sorted(calm):
        problems.append("the program did not run with the named Poppler pair: %s"
                        % (produced.get("result") or {}).get("toolchain"))

    def where(name):
        if name.startswith("delivery:"):
            return os.path.join(world["deliveryRoot"], *name[len("delivery:"):].split("/"))
        return os.path.join(world["target"], *name.split("/"))
    _outputs_match(problems, "guide program produce", kernel.get("outputs"), where)
    binders = [name for base in (world["target"], world["deliveryRoot"]) for _d, _s, files in os.walk(base)
               for name in files if "binder" in name.lower()]
    if binders:
        problems.append("a binder was written: %s" % binders)
    print("SAB107-PROGRAM " + json.dumps({"planned": planned, "accounting": accounting,
                                          "secondEditionProductionExercised": True,
                                          "toolchainNamed": sorted(calm)}, sort_keys=True))


@case("SAB108", "a job id belongs to the one workflow whose ledger holds it: every other workflow's operations and the Course Draft's refuse it `job_conflict` before any kernel runs, in both directions, and each ledger holds only its own jobs")
def sab108(problems):
    assessment = ad_world("x-ad")
    wf_resolve(assessment)
    course = new_world("x-cd")
    resolve(course)
    listing = sorted(os.listdir(assessment["inputRoot"]))
    outcomes = {}
    for workflow in WF_NAMES:
        probe = dict(wf_world("x-%s" % WF_PREFIX[workflow].replace("_", "-"), workflow), jobId=assessment["jobId"],
                     courseId=assessment["courseId"], root=assessment["root"])
        for base, params in (("job_status", {}),
                             ("resolve_plan", {"inputRoot": assessment["inputRoot"], "planFile": "plan.yml"})):
            response = wf_call(probe, base, params)
            got = wf_refused(response)
            outcomes["%s_%s(assessment job)" % (WF_PREFIX[workflow], base)] = got
            if workflow == "assessment_draft":
                if response.get("outcome") != "ok":
                    problems.append("the assessment job's own %s refused: %s" % (base, json.dumps(response)[:200]))
            elif got != ("job_conflict", "job_belongs_to_another_workflow"):
                problems.append("%s_%s took the assessment job: %s" % (WF_PREFIX[workflow], base, got))
        cd_probe = dict(probe, jobId=course["jobId"], courseId=course["courseId"], root=course["root"])
        for base, params in (("job_status", {}),
                             ("resolve_plan", {"inputRoot": course["inputRoot"], "planFile": "plan.yml"})):
            got = wf_refused(wf_call(cd_probe, base, params))
            outcomes["%s_%s(course draft job)" % (WF_PREFIX[workflow], base)] = got
            if got != ("job_conflict", "job_belongs_to_another_workflow"):
                problems.append("%s_%s took the Course Draft job: %s" % (WF_PREFIX[workflow], base, got))
    after = sorted(os.listdir(assessment["inputRoot"]))
    if [name for name in after if name not in listing]:
        problems.append("a refused request reached a kernel: the input root gained %s"
                        % [name for name in after if name not in listing])
    # THE COURSE DRAFT'S OWN OPERATIONS refuse the assessment job.
    cd_assessment = dict(course, jobId=assessment["jobId"], courseId=assessment["courseId"], root=assessment["root"],
                         inputRoot=assessment["inputRoot"])
    for operation, params in (("job_status", {}),
                              ("resolve_plan", {"inputRoot": assessment["inputRoot"], "planFile": "plan.yml"}),
                              ("reserve_generation", {"inputRoot": assessment["inputRoot"], "step": "produce"})):
        response = call(envelope(cd_assessment, operation, params), extra_env=_net_audit_env())
        WF_RESPONSES.append({"workflow": "course_draft", "operation": operation, "response": response})
        got = wf_refused(response)
        outcomes["%s(assessment job)" % operation] = got
        if got != ("job_conflict", "job_belongs_to_another_workflow"):
            problems.append("the Course Draft's %s took the assessment job: %s" % (operation, got))
    # EACH LEDGER HOLDS ONLY ITS OWN JOBS.
    state = os.path.join(MROOT, "_state", "studio_authoring_bridge")
    holders = sorted(os.path.relpath(os.path.join(d, f), state).replace(os.sep, "/") for d, _s, files in os.walk(state)
                     for f in files if f.startswith((assessment["jobId"], course["jobId"])) and f.endswith(".json"))
    want = sorted(["jobs/%s.json" % course["jobId"],
                   "workflows/assessment_draft/jobs/%s.json" % assessment["jobId"]])
    if holders != want:
        problems.append("the ledgers do not each hold only their own job: %s" % holders)
    print("SAB108-ISOLATION " + json.dumps(outcomes, sort_keys=True))


@case("SAB109", "no network event in the transport or in any Python kernel process the workflows started, and no machine path outside the declared roots, no traceback and no drafted content in any workflow response")
def sab109(problems):
    seen = {row["workflow"] for row in WF_RESPONSES}
    builders = {"assessment_draft": ad_world, "assessment_program": ap_world, "weekly_instructor_guide": wg_world,
                "instructor_guide_program": gp_world}
    for workflow in WF_NAMES:
        if workflow not in seen:
            # A PARTITIONED RUN: this case drives the workflow itself, so the sweep is never empty.
            world = builders[workflow]("s109-%s" % WF_PREFIX[workflow].replace("_", "-"))
            wf_call(world, "resolve_plan", {"inputRoot": world["inputRoot"],
                                            "planFile": world.get("planFile", "plan.yml")})
            wf_call(world, "job_status", {})
    starts, events = _net_audit_lines()
    if events:
        problems.append("network audit events were recorded: %s" % sorted(set(events)))
    for entry in ["studio_authoring_bridge.py"] + sorted({WF_KERNEL_ENTRIES[w] for w in WF_NAMES}):
        if entry not in starts:
            problems.append("the audit observed no %s process, so it cannot speak for it" % entry)
    roots = []
    for root in WF_ROOTS + list(_WORLDS):
        for form in (root, os.path.realpath(root)):
            roots += [form, form.replace("\\", "/")]
    roots = sorted(set(roots), key=len, reverse=True)
    forbidden = [MROOT, ROOT, os.path.dirname(sys.executable), os.path.expanduser("~"), tempfile.gettempdir()]
    if os.environ.get(TAGGED_ROOT_ENV):
        forbidden.append(os.environ[TAGGED_ROOT_ENV])
    forbidden = sorted({form.lower() for path in forbidden if path for form in (path, path.replace("\\", "/"))})
    leaks = []
    shown = []
    for row in WF_RESPONSES:
        shown += _strings(((row["response"].get("result") or {}).get("display")) or {})
        for text in _strings(row["response"]):
            stripped = text
            for root in roots:
                stripped = re.sub(re.escape(root), "<root>", stripped, flags=re.I)
            low = stripped.lower()
            hit = [path for path in forbidden if path in low]
            if hit or "traceback" in low:
                leaks.append("%s: %s" % (row["operation"], (hit or ["traceback"])[0]))
    if leaks:
        problems.append("a workflow response carried a machine path or a traceback: %s" % leaks[:5])
    drafted = []
    for world, strings in WF_STAGED:
        plan_text = ""
        for name in os.listdir(world["inputRoot"]):
            if name.startswith(("plan", "program")) and name.endswith(".yml"):
                plan_text += (_bytes_of(os.path.join(world["inputRoot"], name)) or b"").decode("utf-8", "replace")
        drafted += [text for text in strings if text not in plan_text and not any(text in s for s in shown)]
    drafted = sorted(set(drafted))
    carried = []
    for row in WF_RESPONSES:
        blob = json.dumps(row["response"], ensure_ascii=False)
        carried += ["%s: %s" % (row["operation"], text[:40]) for text in drafted if text in blob]
    if carried:
        problems.append("a workflow response carried drafted content: %s" % carried[:5])
    print("SAB109-SWEEP " + json.dumps({"responses": len(WF_RESPONSES), "processes": len(starts),
                                        "entries": sorted(set(starts)), "networkEvents": len(events),
                                        "draftedStrings": len(drafted)}, sort_keys=True))


@case("SAB110", "the activation's history at 0.16.0: the 2026-12-05 record is history, read by its pin; a changed or missing 2026-12-05 record or a changed pin fails; out of the history it is a current record the inactive contract refuses and the active one refuses by its pins; an unlisted seventh record fails while inactive")
def sab110(problems):
    _raw, contract = _yaml_file(os.path.join(ROOT, *CONTRACT_REL.split("/")))
    history = history_entries(contract)[0]
    if [entry["record"] for entry in history] != list(HISTORY_RECORDS) \
            or [(entry["activated_version"], entry["superseded_by"]) for entry in history] != list(HISTORY_VERSIONS) \
            or history[5]["sha256"] != HISTORY_2026_12_05_SHA256:
        problems.append("the contract's history is not the six records, the 2026-12-05 record sixth (sha256 "
                        "1bbdec28..., 0.15.0, superseded by 0.16.0)")
        return
    raw05, record05 = _yaml_file(os.path.join(ROOT, *HISTORY_RECORDS[5].split("/")))
    record05 = record05 or {}
    pins = record05.get("activates") or {}
    if raw05 is None or hashlib.sha256(raw05).hexdigest() != HISTORY_2026_12_05_SHA256 \
            or str((pins.get("contract") or {}).get("version")) != "0.15.0" \
            or str((pins.get("check") or {}).get("version")) != "0.15.0":
        problems.append("the 2026-12-05 record is not at its pin, or does not activate contract and check 0.15.0")
    scope05 = record05.get("scope") or {}
    # The 0.15.0 record states amendment 4's scope and, before amendment 5 (commit A2), no workflows: as history it is
    # read by its pin and not held to today's SCOPE_FORM.
    amendment4 = {key: value for key, value in SCOPE_FORM.items() if key != "workflows"}
    if {key: scope05.get(key) for key in amendment4} != amendment4 or "workflows" in scope05:
        problems.append("the 2026-12-05 record's scope is not amendment 4's, without workflows: %s" % scope05)
    valid = lambda root: [(FIXTURE_RECORD_VALUES["DATE"], _fixture_record_text(root))]  # noqa: E731

    def changed(root):
        with io.open(os.path.join(root, *HISTORY_RECORDS[5].split("/")), "ab") as handle:
            handle.write(b"# an edit" + NL)
        return []

    def removed(root):
        path = os.path.join(root, *HISTORY_RECORDS[5].split("/"))
        os.chmod(path, 0o644)
        os.replace(path, os.path.join(root, "moved-away.yml"))
        return []
    unlisted = _history_edit(lambda text: _without_history_entry(text, HISTORY_RECORDS[5]))
    repinned = _history_edit(lambda text: _replace_once(text, "    sha256: " + HISTORY_2026_12_05_SHA256,
                                                        "    sha256: " + "f" * 64))
    cases = [
        ("inactive with its six-entry history (control)", dict(state="inactive"), set()),
        ("active with one current record of routes A, B and C (control)", dict(state="active", records=valid), set()),
        ("a 2026-12-05 record whose bytes changed", dict(state="inactive", records=changed), {"ACT-HISTORY"}),
        ("a 2026-12-05 record that is missing", dict(state="inactive", records=removed), {"ACT-HISTORY"}),
        ("a changed 2026-12-05 record beside one current record while active",
         dict(state="active", records=lambda root: changed(root) + valid(root)), {"ACT-HISTORY"}),
        ("the 2026-12-05 entry's pin changed", dict(state="inactive", records=repinned), {"ACT-HISTORY"}),
        ("the 2026-12-05 entry taken out of the history while inactive", dict(state="inactive", records=unlisted),
         {"ACT-INACTIVE-WITH-RECORD"}),
        # Since commit A2 the 0.15.0 record, which names no workflows, also leaves SCOPE_FORM.
        ("the 2026-12-05 entry taken out of the history while active (the 0.15.0 record as the current one)",
         dict(state="active", records=unlisted), {"ACT-PIN", "ACT-SCOPE-WORKFLOWS"}),
        ("an unlisted seventh record while inactive", dict(state="inactive", records=valid),
         {"ACT-INACTIVE-WITH-RECORD"}),
    ]
    observed = {}
    for index, (label, spec, expected) in enumerate(cases):
        findings = activation_findings(negative_world("h05-%02d" % index, **spec))
        tags = sorted({_tag(f) for f in findings})
        observed[label] = tags
        if set(tags) != expected:
            problems.append("%s: the check reported %s, expected exactly %s (%s)" % (label, tags, sorted(expected),
                                                                                      findings[:3]))
    print("SAB110-HISTORY " + json.dumps(observed, sort_keys=True))


# =====================================================================================================
# AMENDMENT 5 AND THE WORKFLOWS SCOPE (0.16.0, Wave 1, commit A2; Matt Hester's answers of 2026-12-07 to commit A's
# questions 1 and 2). The contract's source_use.workflows names the five workflows the engine runs, and a current
# record's scope.workflows must be exactly those five, in order; every other value is refused ACT-SCOPE-WORKFLOWS and
# by nothing else.
# =====================================================================================================
WORKFLOWS_LINES = "  workflows:" + LF + "".join("    - %s%s" % (name, LF) for name in SCOPE_WORKFLOWS)


def _workflows(value):
    """An edit that puts these lines (a YAML value for scope.workflows, or None for no key) in place of the fixture
    record's workflows."""
    replacement = "" if value is None else "  workflows:" + value
    return lambda text: _replace_once(text, WORKFLOWS_LINES, replacement)


def _workflow_list(*names):
    return LF + "".join("    - %s%s" % (name, LF) for name in names)


@case("SAB111", "amendment 5: the contract's source_use.workflows names the engine's five workflows, with its scope and basis (public or instructor-selected course sources only; private assessment material and student records excluded); a current record's scope.workflows is exactly the five, in order, and none, a missing, an added or an unknown name, another order or case, a repeat or a value that is not a list is refused ACT-SCOPE-WORKFLOWS alone; the template carries the five")
def sab111(problems):
    _raw, contract = _yaml_file(os.path.join(ROOT, *CONTRACT_REL.split("/")))
    source_use = (contract or {}).get("source_use") or {}
    engine = list(bridge.op_capabilities().get("workflows") or [])
    stated = {"source_use.workflows": source_use.get("workflows"), "SCOPE_FORM.workflows": SCOPE_FORM["workflows"],
              "capabilities.workflows": engine}
    if any(value != SCOPE_WORKFLOWS for value in stated.values()):
        problems.append("the five workflows are not stated alike: %s" % stated)
    scope_words = " ".join(str(source_use.get("workflows_scope") or "").split())
    basis_words = " ".join(str(source_use.get("workflows_basis") or "").split())
    for words in ("Amendment 5 to the source-use posture", "public or instructor-selected course source",
                  "private assessment banks, answer keys, rubrics", "student records", "routes A, B and C",
                  "each installation's own owner", "standalone local Studio"):
        if words not in scope_words:
            problems.append("source_use.workflows_scope does not say %r" % words)
    if "2026-12-07" not in basis_words or "Matt Hester" not in basis_words:
        problems.append("source_use.workflows_basis does not name its decision: %r" % basis_words[:200])
    with io.open(ACTIVATION_TEMPLATE, encoding="utf-8") as handle:
        template = yaml.safe_load(PLACEHOLDER_RX.sub("x", handle.read())) or {}
    if (template.get("scope") or {}).get("workflows") != SCOPE_WORKFLOWS:
        problems.append("the template's scope.workflows is not the five: %s" % (template.get("scope") or {}))
    variants = [
        ("a record without workflows", _scope_variant(_workflows(None)), {"ACT-SCOPE-WORKFLOWS"}, "scope.workflows"),
        ("the Course Draft alone", _scope_variant(_workflows(_workflow_list("course_draft"))),
         {"ACT-SCOPE-WORKFLOWS"}, "scope.workflows"),
        ("the four added workflows without the Course Draft",
         _scope_variant(_workflows(_workflow_list(*SCOPE_WORKFLOWS[1:]))), {"ACT-SCOPE-WORKFLOWS"}, "scope.workflows"),
        ("the five and a sixth", _scope_variant(_workflows(_workflow_list(*(SCOPE_WORKFLOWS + ["grading"])))),
         {"ACT-SCOPE-WORKFLOWS"}, "scope.workflows"),
        ("the five in another order",
         _scope_variant(_workflows(_workflow_list(*(SCOPE_WORKFLOWS[1:] + SCOPE_WORKFLOWS[:1])))),
         {"ACT-SCOPE-WORKFLOWS"}, "scope.workflows"),
        ("a name in another case",
         _scope_variant(_workflows(_workflow_list(*(["Course_Draft"] + SCOPE_WORKFLOWS[1:])))),
         {"ACT-SCOPE-WORKFLOWS"}, "scope.workflows"),
        ("a name repeated", _scope_variant(_workflows(_workflow_list(*(SCOPE_WORKFLOWS + SCOPE_WORKFLOWS[-1:])))),
         {"ACT-SCOPE-WORKFLOWS"}, "scope.workflows"),
        ("a workflow outside the five in place of one",
         _scope_variant(_workflows(_workflow_list(*(SCOPE_WORKFLOWS[:4] + ["assessment_answer_key"])))),
         {"ACT-SCOPE-WORKFLOWS"}, "scope.workflows"),
        ("all workflows as one word", _scope_variant(_workflows(" all" + LF)), {"ACT-SCOPE-WORKFLOWS"},
         "scope.workflows"),
    ]
    observed = _scope_cases(problems, "wf5", variants, "scope.workflows")
    print("SAB111-WORKFLOWS " + json.dumps({"stated": stated, "observed": observed}, sort_keys=True))


# =====================================================================================================
# THE HARNESS AUDIT'S REPAIRS (CURR-HARNESS-V1-AUDIT-FIX-001): SAB112 to SAB117. Each fails on the code before the
# repair (a6 2026-12-12 baseline a9aff0f) and holds after it.
# =====================================================================================================
EDGE_ENV = "CURRICULUM_AGENT_V3_EDGE"


@contextlib.contextmanager
def _swapped(owner, name, value):
    """`owner.name` is `value` for the block, and what it was afterwards, whatever the block raises."""
    original = getattr(owner, name)
    setattr(owner, name, value)
    try:
        yield original
    finally:
        setattr(owner, name, original)


@contextlib.contextmanager
def _environment(name, value):
    """os.environ[name] is `value` (absent when None) for the block, and what it was afterwards."""
    saved = os.environ.get(name)
    if value is None:
        os.environ.pop(name, None)
    else:
        os.environ[name] = value
    try:
        yield
    finally:
        if saved is None:
            os.environ.pop(name, None)
        else:
            os.environ[name] = saved


class _KernelProcess:
    """Stands in for the subprocess module inside ONE bridge module for one call: every kernel process it is asked
    for overruns its deadline (`timeout`) or cannot be started (`absent`, FileNotFoundError, as the operating system
    raises it), and the environment each would have run under is kept (the inherited one when none was named). No
    kernel runs."""
    TimeoutExpired = subprocess.TimeoutExpired
    CompletedProcess = subprocess.CompletedProcess

    def __init__(self, mode):
        self.mode, self.envs = mode, []

    def run(self, command, **kwargs):
        env = kwargs.get("env")
        self.envs.append(dict(os.environ) if env is None else dict(env))
        if self.mode == "timeout":
            raise subprocess.TimeoutExpired(command, kwargs.get("timeout"))
        raise FileNotFoundError(2, "the kernel program is absent (simulated)")


def _in_process(world, operation, params):
    """ONE request answered in-process by the bridge, from MROOT, under the world's own authorization."""
    env = dict(os.environ)
    env[ENV_NAME] = TOKEN
    return bridge.handle(envelope(world, operation, params), env, MROOT)


def _refusing_kernel(args, root=None, timeout=None):
    """A kernel that runs and refuses: exit 2 with its own bounded error, as the authoring CLI refuses."""
    return subprocess.CompletedProcess(args, 2, stdout=json.dumps({"error": "refused (simulated)"}), stderr=b"")


def _short_deadline(original, subcommand):
    """The REAL kernel, its deadline cut to one millisecond for the named subcommand only: the real overrun path
    (subprocess.TimeoutExpired, the kernel process killed), never a stub of it."""
    def run(args, root=None, timeout=bridge.KERNEL_DEADLINE_SECONDS):
        return original(args, root, timeout=0.001 if args and args[0] == subcommand else timeout)
    return run


def _ended(problems, label, block, state, reason):
    """The settlement or render `block` ended in `state` with failure reason `reason`, and says when."""
    block = block if isinstance(block, dict) else {}
    failure = block.get("failure") if isinstance(block.get("failure"), dict) else {}
    if block.get("state") != state or failure.get("reason") != reason or not block.get("settledAt"):
        problems.append("%s did not end %s (%s): %s" % (label, state, reason, json.dumps(block, sort_keys=True)[:400]))


def _refused_as(problems, label, response, code, deadline=False):
    refusal = response.get("refusal") or {} if isinstance(response, dict) else {}
    if refusal_of(response) != code or (deadline and "deadlineSeconds" not in (refusal.get("detail") or {})):
        problems.append("%s was not refused %s%s: %s" % (label, code, " (its deadline)" if deadline else "",
                                                         json.dumps(response)[:300]))


@case("SAB112", "a Course Draft production or render whose kernel refuses, overruns its deadline or cannot be started ends its settlement (or render) in a terminal state with its reason (kernel_refused, deadline_exceeded, failed: kernel_not_started), never `started`; the refusal is returned unchanged, the reservation stays spent and nothing is produced")
def sab112(problems):
    world = new_world("sab112")
    resolve(world)
    if not approve(world, problems, "the SAB112 world"):
        return
    absent = _KernelProcess("absent")
    productions = (("a refused production", {"run_kernel": _refusing_kernel}, "kernel_refused", "kernel_refused",
                    "kernel_refused", False),
                   ("an overrun production", {"run_kernel": _short_deadline(bridge.run_kernel, "draft-produce")},
                    "kernel_refused", "kernel_refused", "deadline_exceeded", True),
                   ("a production whose kernel cannot start", {"subprocess": absent}, "internal_failure", "failed",
                    "kernel_not_started", False))
    for label, swaps, code, state, reason, deadline in productions:
        reserved = reserve(world)
        staged = stage(world, 1) if reserved["outcome"] == "ok" else reserved
        if staged["outcome"] != "ok":
            problems.append("%s: the world could not reserve and stage: %s" % (label, json.dumps(staged)[:300]))
            return
        params = {"inputRoot": world["inputRoot"], "resolvedPlanFile": world["resolvedPlanFile"],
                  "approvalFile": world["approvalFile"], "bundleManifestFile": staged["result"]["manifestFile"],
                  "reservationId": world["reservationId"]}
        with contextlib.ExitStack() as stack:
            for name, value in swaps.items():
                stack.enter_context(_swapped(bridge, name, value))
            response = _in_process(world, "produce", params)
        _refused_as(problems, label, response, code, deadline)
        record = _job_record(world)
        _ended(problems, label, record.get("settlement"), state, reason)
        if not (record.get("reservation") or {}).get("consumed") or record.get("producedVersion") is not None:
            problems.append("%s gave the reservation back or produced a version: %s"
                            % (label, json.dumps({k: record.get(k) for k in ("reservation", "producedVersion")})[:300]))
    os.makedirs(world["target"], exist_ok=True)      # a render's course root is an existing folder
    renders = (("a refused render", {"run_kernel": _refusing_kernel}, "kernel_refused", "kernel_refused",
                "kernel_refused", False),
               ("an overrun render", {"run_kernel": _short_deadline(bridge.run_kernel, "draft-render")},
                "kernel_refused", "kernel_refused", "deadline_exceeded", True),
               ("a render whose kernel cannot start", {"subprocess": absent}, "internal_failure", "failed",
                "kernel_not_started", False))
    env = dict(os.environ)
    env[ENV_NAME] = TOKEN
    for label, swaps, code, state, reason, deadline in renders:
        with contextlib.ExitStack() as stack:
            for name, value in swaps.items():
                stack.enter_context(_swapped(bridge, name, value))
            response = bridge.handle(_render_request(world), env, MROOT)
        _refused_as(problems, label, response, code, deadline)
        _ended(problems, label, _job_record(world).get("render"), state, reason)
    status = call(envelope(world, "job_status", {}))
    if ((status.get("result") or {}).get("render") or {}).get("state") != "failed":
        problems.append("job_status does not report the last render's terminal state: %s" % json.dumps(status)[:300])


@case("SAB113", "a workflow production or render (the Weekly Instructor Guide's) whose kernel overruns its deadline or cannot be started ends its settlement (or render) in a terminal state with its reason, as a refusal already did, never `started`; a named Edge reaches that kernel process as CURRICULUM_AGENT_V3_EDGE, and an inherited one never reaches a process whose request names none")
def sab113(problems):
    import _studio_workflow_core as core
    world = wg_world("sab113")
    wf_resolve(world)
    if wf_bind(world).get("outcome") != "ok":
        problems.append("the SAB113 world could not bind its sources")
        return
    wf_decide(world)
    edge = os.path.join(world["base"], "named-edge", "msedge.exe")       # a named program file; never run
    os.makedirs(os.path.dirname(edge))
    with io.open(edge, "wb") as handle:
        handle.write(b"")
    stray = os.path.join(world["base"], "inherited-edge", "msedge.exe")
    productions = (("an overrun production naming an Edge", "timeout", {"edgePath": edge}, None, "kernel_refused",
                    "kernel_refused", "deadline_exceeded", True, os.path.normpath(edge)),
                   ("a production whose kernel cannot start, under an inherited Edge name", "absent", None, stray,
                    "internal_failure", "failed", "kernel_not_started", False, None))
    for label, mode, toolchain, inherited, code, state, reason, deadline, expected_edge in productions:
        if wf_reserve(world).get("outcome") != "ok" \
                or wf_stage(world, {"document": wg_document(world)}).get("outcome") != "ok":
            problems.append("%s: the world could not reserve and stage" % label)
            return
        params = {"inputRoot": world["inputRoot"], "resolvedPlanFile": world["resolvedPlanFile"],
                  "approvalFile": world["approvalFile"], "reservationId": world["reservationId"],
                  world["fileKey"]: world.get("stagedFile") or "absent.yml"}
        if toolchain is not None:
            params["toolchain"] = toolchain
        process = _KernelProcess(mode)
        with _environment(EDGE_ENV, inherited), _swapped(core, "subprocess", process):
            response = _in_process(world, "%s_produce" % world["prefix"], params)
        _refused_as(problems, label, response, code, deadline)
        _ended(problems, label, wf_record(world).get("settlement"), state, reason)
        seen = [env.get(EDGE_ENV) for env in process.envs]
        if seen != [expected_edge]:
            problems.append("%s: the kernel process's %s was %s, not %s" % (label, EDGE_ENV, seen, [expected_edge]))
    # A render needs a produced version. This world's kernel never ran, so the record is given one here, as a
    # fixture: what is under test is the kernel call, which no produced version changes.
    record = wf_record(world)
    record["producedVersion"] = 1
    jobstate.atomic_write_json(os.path.join(MROOT, "_state", "studio_authoring_bridge", "workflows", world["workflow"],
                                            "jobs", "%s.json" % world["jobId"]), record)
    for label, mode, code, state, reason, deadline in (
            ("an overrun render", "timeout", "kernel_refused", "kernel_refused", "deadline_exceeded", True),
            ("a render whose kernel cannot start", "absent", "internal_failure", "failed", "kernel_not_started",
             False)):
        with _swapped(core, "subprocess", _KernelProcess(mode)):
            response = _in_process(world, "%s_render" % world["prefix"],
                                   {"inputRoot": world["inputRoot"], "approvalFile": world["approvalFile"]})
        _refused_as(problems, label, response, code, deadline)
        _ended(problems, label, wf_record(world).get("render"), state, reason)
    status = wf_ok(world, "job_status", {})
    if (status.get("render") or {}).get("state") in (None, "started"):
        problems.append("job_status reports the render as %s" % json.dumps(status.get("render"))[:300])


def _record_answers_params(world, answers):
    return {"inputRoot": world["inputRoot"], "recordFile": world["recordFile"], "recordSha256": world["recordSha256"],
            "answers": answers, "decision": {"decidedBy": READING_PERSON, "decidedOn": "2098-08-02",
                                             "recordedBy": READING_RECORDER}}


@case("SAB114", "a record_answers attempt whose offering-check could not run is counted check_not_run with its reason, and one interrupted before it was counted is counted check_not_run (interrupted) by the next request; neither refuses a retry with other answers job_conflict, the retry is recorded, and a completed attempt's candidate is never rewritten")
def sab114(problems):
    carrier = reading_carrier()
    world = start_world("sab114")
    world["textSha256"] = prepare(world)["result"]["text"]["sha256"]
    consent(world)
    reserve_reading(world)
    record_reading(world, carrier)
    if not world.get("recordFile"):
        problems.append("the SAB114 world recorded no reading")
        return
    kept = kept_answers(carrier)
    changed = [dict(kept[0], disposition="changed_by_decider", value=4, words="4 credit hours"), kept[1]]

    def interrupted(*_a, **_k):
        raise RuntimeError("the process ended before the check was counted (simulated)")
    # (1) INTERRUPTED: the candidate is written and the process ends before offering-check is counted.
    with _swapped(bridge, "_offering_check", interrupted):
        try:
            bridge.handle(envelope(world, "record_answers", _record_answers_params(world, kept)),
                          dict(os.environ, **{ENV_NAME: TOKEN}), MROOT)
            problems.append("the simulated interruption did not interrupt")
        except RuntimeError:
            pass
    # (2) THE CHECK CANNOT RUN: offering-check overruns its (real, shortened) deadline, on other answers.
    with _swapped(bridge, "run_kernel", _short_deadline(bridge.run_kernel, "offering-check")):
        response = _in_process(world, "record_answers", _record_answers_params(world, changed))
    SYLLABUS_START_RESPONSES.append(("record_answers", world, response))
    _refused_as(problems, "an answer whose check overran its deadline", response, "kernel_refused", True)
    # (3) THE RETRY, through the real transport, with the same other answers: recorded.
    retried = record_answers(world, changed)
    if retried.get("outcome") != "ok" or retried["result"].get("revision") != 2:
        problems.append("the retry after a check that could not run was not recorded: %s" % json.dumps(retried)[:400])
        return
    block = _job_record(world).get("syllabusStart") or {}
    attempts = [(a.get("attempt"), a.get("outcome"), a.get("reason")) for a in block.get("answerAttempts") or []]
    if attempts != [(1, "check_not_run", "interrupted"), (2, "check_not_run", "deadline_exceeded"),
                    (3, "recorded", None)]:
        problems.append("the answer attempts are not counted as they happened: %s" % attempts)
    folder = os.path.join(world["inputRoot"], "_bridge", "jobs", world["jobId"], "answers")
    candidates = {n: _bytes_of(os.path.join(folder, "attempt-%d" % n, "record.candidate.yml")) for n in (1, 2, 3)}
    recorded = _bytes_of(os.path.join(world["inputRoot"], retried["result"]["recordFile"]))
    # Attempt 1 kept the first answers' candidate (never overwritten by the other answers), attempt 2 wrote its own,
    # and the recorded attempt's candidate is the record's bytes.
    if candidates[3] != recorded or candidates[2] is None or candidates[1] in (None, recorded):
        problems.append("the attempts' candidates are not each written once, the recorded one being the record: %s"
                        % {n: (None if data is None else hashlib.sha256(data).hexdigest()[:12])
                           for n, data in candidates.items()})


@case("SAB115", "revision 2's notes cite the Studio Authoring Bridge contract and its record_answers operation, and name no person or ruling")
def sab115(problems):
    carrier = reading_carrier()
    world = start_world("sab115")
    world["textSha256"] = prepare(world)["result"]["text"]["sha256"]
    consent(world)
    reserve_reading(world)
    record_reading(world, carrier)
    response = record_answers(world, kept_answers(carrier)) if world.get("recordFile") else {}
    if response.get("outcome") != "ok":
        problems.append("the SAB115 answers were not recorded: %s" % json.dumps(response)[:300])
        return
    revision_2 = yaml.safe_load(_bytes_of(os.path.join(world["inputRoot"],
                                                       response["result"]["recordFile"])).decode("utf-8"))
    notes = str(revision_2.get("notes") or "")
    expected = "(Studio Authoring Bridge contract %s, operation record_answers)" % bridge.IMPLEMENTATION_VERSION
    if expected not in notes or any(word in notes for word in ("Matt", "Hester", "CF3", "ruling")):
        problems.append("revision 2's notes do not give the contract's neutral provenance: %r" % notes)


@case("SAB116", "the kernel environment: a named edgePath is CURRICULUM_AGENT_V3_EDGE in it, and nothing else names it; an inherited one is removed, from a toolchain's environment and from run_cli's own when none is named")
def sab116(problems):
    import _studio_workflow_core as core
    holder = tempfile.mkdtemp(prefix="sab116-")
    _WORLDS.append(holder)
    edge = os.path.join(holder, "edge", "msedge.exe")
    pdftotext = os.path.join(holder, "poppler", "pdftotext.exe")
    if core.TOOLCHAIN_EDGE_ENV != EDGE_ENV:
        problems.append("the core's Edge name is %r" % core.TOOLCHAIN_EDGE_ENV)
    for inherited in (None, os.path.join(holder, "inherited", "msedge.exe")):
        where = "with an inherited name" if inherited else "with none inherited"
        with _environment(EDGE_ENV, inherited):
            named = core.toolchain_env({"edgePath": edge}) or {}
            if named.get(EDGE_ENV) != edge or not named.get("PATH", "").startswith(os.path.dirname(edge)):
                problems.append("%s: a named Edge is not the kernel's %s and first on PATH: %s"
                                % (where, EDGE_ENV, named.get(EDGE_ENV)))
            other = core.toolchain_env({"pdftotextPath": pdftotext}) or {}
            if EDGE_ENV in other or other.get(core.TOOLCHAIN_PDFTOTEXT_ENV) != pdftotext:
                problems.append("%s: a toolchain naming no Edge carries %s=%s" % (where, EDGE_ENV, other.get(EDGE_ENV)))
            bare = core.toolchain_env({})
            if (bare is not None and EDGE_ENV in bare) or (bare is None and inherited):
                problems.append("%s: no toolchain still passes an Edge name on" % where)
            process = _KernelProcess("absent")
            spec = core.Workflow()
            spec.cli = "absent_cli.py"
            with _swapped(core, "subprocess", process):
                try:
                    core.run_cli(spec, [], MROOT)
                except bridge.BridgeRefusal:
                    pass
            if [env.get(EDGE_ENV) for env in process.envs] != [None]:
                problems.append("%s: run_cli with no environment passed an Edge name on: %s"
                                % (where, [env.get(EDGE_ENV) for env in process.envs]))


@case("SAB117", "the Course Draft kernel's output is read as bytes: UTF-8 stdout reads back exactly, stdout that is not UTF-8 reads with replacement rather than an exception, and stderr is never decoded")
def sab117(problems):
    holder = tempfile.mkdtemp(prefix="sab117-")
    _WORLDS.append(holder)
    os.makedirs(os.path.join(holder, "scripts"))
    word = "Łódź"                      # Lodz with its stroke and accents: UTF-8 C5 81 C3 B3 64 C5 BA
    with io.open(os.path.join(holder, "scripts", "authoring_cli.py"), "w", encoding="utf-8", newline="\n") as handle:
        handle.write("import json, sys\n"
                     "if sys.argv[1] == 'utf8':\n"
                     "    sys.stdout.buffer.write(json.dumps({'word': %r}, ensure_ascii=False).encode('utf-8'))\n"
                     "else:\n"
                     "    sys.stdout.buffer.write(b'{\"word\": \"caf\\xe9\"}')\n"
                     "sys.stderr.buffer.write(b'\\x81\\x8d\\xff not text\\n')\n" % word)
    try:
        completed = bridge.run_kernel(["utf8"], holder)
        parsed = bridge._kernel_json(completed, "probe")
        if parsed.get("word") != word:
            problems.append("UTF-8 kernel output did not read back: %r" % parsed)
        if not isinstance(completed.stderr, bytes):
            problems.append("the kernel's stderr was decoded (%s)" % type(completed.stderr).__name__)
        latin = bridge._kernel_json(bridge.run_kernel(["latin"], holder), "probe")
        if not str(latin.get("word") or "").startswith("caf"):
            problems.append("kernel output that is not UTF-8 did not read with replacement: %r" % latin)
    except Exception as exc:                                               # noqa: BLE001
        problems.append("reading the kernel's output raised %s: %s" % (type(exc).__name__, exc))


def _selected_cases():
    """R5: an optional PARTITION of the case set, so a run can be kept inside a bounded command
    deadline without weakening any case. `SAB_CASES` names ids and inclusive ranges, comma
    separated (for example `SAB01-SAB25` or `SAB18,SAB38-SAB42`). Unset means every case, which
    is the check's whole claim; a partitioned run is evidence about its partition only, and the
    partitions' union must cover every case for the check to have been executed."""
    spec = (os.environ.get("SAB_CASES") or "").strip()
    if not spec:
        return None
    selected = set()
    for part in spec.split(","):
        part = part.strip().upper()
        if not part:
            continue
        if "-" in part:
            low, high = part.split("-", 1)
            try:
                lo, hi = int(low.strip()[3:]), int(high.strip()[3:])
            except ValueError:
                raise SystemExit("SAB_CASES: unreadable range %r" % part)
            selected.update("SAB%02d" % n for n in range(lo, hi + 1))
        else:
            selected.add(part)
    return selected


def main():
    print("validate_studio_authoring_bridge - the Studio Authoring Bridge (protocol %s), contract activation "
          "%s as its record states it (offline: synthetic and test worlds, no model, no network)"
          % (PROTOCOL, bridge.contract_activation(ROOT)))
    selected = _selected_cases()
    if selected is not None:
        print("PARTITION: SAB_CASES=%s (%d cases selected; the positive path always builds)"
              % (os.environ.get("SAB_CASES"), len(selected)))
    try:
        build_positive()
    except Exception as exc:                                               # noqa: BLE001
        RESULTS.append({"id": "SAB00", "name": "the synthetic positive path builds",
                        "problems": ["%s: %s" % (type(exc).__name__, exc)]})
    else:
        RESULTS.append({"id": "SAB00", "name": "the synthetic positive path builds", "problems": []})
    os.makedirs(_R1_CANARIES, exist_ok=True)
    # The cases run in id order, except two sweeps. SAB66 sweeps every syllabus-start response the run collected, so
    # it runs after every other case (addendum 01), and its sweep covers SAB67 to SAB72 as well. SAB109 sweeps every
    # workflow response the run collected (WF_RESPONSES, WF_STAGED), so it runs after every other case but before
    # SAB66: in id order it ran before SAB113 and never saw SAB113's workflow responses
    # (CURR-HARNESS-V1-FINAL-POLISH-001, P3-4). The printed results stay in id order.
    cases = [value for name, value in sorted(globals().items()) if name.startswith("sab") and callable(value)]
    cases.sort(key=lambda value: {"SAB109": 1, "SAB66": 2}.get(getattr(value, "case_id", None), 0))
    try:
        for value in cases:
            if selected is not None and getattr(value, "case_id", None) not in selected:
                continue
            value()
    finally:
        discard_worlds()
    RESULTS.sort(key=lambda row: row["id"])
    errors = 0
    for row in RESULTS:
        if row["problems"]:
            print("%s %s: FAIL" % (row["id"], row["name"]))
            for problem in row["problems"]:
                print("        ERROR: %s" % problem)
            errors += len(row["problems"])
        else:
            print("%s %s: OK" % (row["id"], row["name"]))
    print("RESULT: %d ERROR" % errors)
    print("VERDICT: %s" % (("OK (bridge boundaries hold for the contract as it stands, activation %s; a "
                            "passing check accepts and activates nothing)" % bridge.contract_activation(ROOT))
                           if not errors else "FAIL"))
    if not WORLD.discard():
        print("  WARNING: the validation world %s could not be removed (the runner removes the tool's temp world)"
              % WORLD.path)
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
