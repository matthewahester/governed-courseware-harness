#!/usr/bin/env python3
"""validate_v3_authoring_preview — AW-1: the authorization-bound, preview-only weekly Authoring operation.

Every case runs over a SYNTHETIC course built in a unique temp directory from committed fixture bytes, and
every staging root is a temp directory too, so nothing here depends on a real course being present and
nothing here can write to one. One case reads a REAL published page, and it is deliberately the case that
stops at RUNNABILITY: observing a real course and proving that a grant would authorize a run is permitted;
authoring content in a real course's voice to satisfy a test is not. Since 2026-09-15 that page is a PINNED
SNAPSHOT of the published page (examples/published_page_snapshots/), and an advisory case reports whether
the live page has drifted from it.

THE ONLY HUMAN AUTHORITY IN THIS FILE IS A COMMITTED FIXTURE. `examples/authoring_preview/
draft_grant.aw1_reference.yml` is a real grant a person wrote. Positive cases BIND it (four machine-derived
identities of a world built moments earlier, named in the fixture's own `machine_bound_fields`); negative
cases DEGRADE it. Nothing here constructs a grant, because a validator that could would be proving the
harness can authorize itself and then asserting that it cannot.

The mutation battery is the point of the file. Each mutation restores one specific failure this vertical
exists to prevent and asserts that a named case reports it. An authorization seam that could not tell a
selection from a grant would be worse than no seam, because it would look like governance.

Evidence, not certification. Exit 0 = clean. Writes nothing into the tracked tree.
"""
import ast
import copy
import functools
import hashlib
import io
import os
import re
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import yaml  # noqa: E402

import _authoring_runtime as art  # noqa: E402
import _check_accounting as acct  # noqa: E402
import _validator_runtime as rt  # noqa: E402  (the shared validator scaffolding)
import authoring_draft_grant as agrant  # noqa: E402
import authoring_preview as ap  # noqa: E402
import authoring_run_plan as rp  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS = []
SKIPPED = []
ADVISORY = []

BENCH = os.path.join(ROOT, "examples", "page_observation_benchmarks")
FIXTURES = os.path.join(ROOT, "examples", "authoring_preview")
GRANT_FIXTURE = os.path.join(FIXTURES, "draft_grant.aw1_reference.yml")
REQUEST_FIXTURE = os.path.join(FIXTURES, "preview_request.aw1_reference.yml")

# The REAL published page AW32 observes is a PINNED SNAPSHOT of the live course page, copied byte-for-byte
# from the published repository at a named commit (examples/published_page_snapshots/PROVENANCE.yml). AW32
# was calibrated against that page as it stood in July 2026; the live repository was rewritten on 2026-08-10
# and the case began failing on site drift rather than on anything AW-1 does. The snapshot restores the
# case's original meaning without changing what it asserts. AW44 keeps the LIVE page in view as an advisory
# comparison that names drift and never fails (CURR-SUITE-BASELINE-V01-001).
SNAPSHOTS = os.path.join(ROOT, "examples", "published_page_snapshots")
PUBLISHED = os.path.join(SNAPSHOTS, "intro-stats")
# The folder that holds the published course checkouts (OUTSIDE this repository, read-only) is named by one
# environment variable. Unset, empty, or naming no folder, the live page counts as ABSENT, exactly as when the
# checkout is missing.
_PUBLISHED_ROOT = os.environ.get("CURRICULUM_AGENT_V3_PUBLISHED_ROOT", "").strip()
LIVE_PUBLISHED = (os.path.join(_PUBLISHED_ROOT, "intro-stats")
                  if _PUBLISHED_ROOT and os.path.isdir(_PUBLISHED_ROOT) else None)
PUBLISHED_PAGE = "notes/week12-classical-hypothesis-testing.qmd"
PROV = {"selected_by": "Matt Hester", "date": "2026-08-01", "basis": "AW-1 synthetic validation selection"}

TARGET = "notes/week06-two-groups.qmd"
SIBLING = "notes/week05-one-group.qmd"

SIBLING_TEXT = """---
title: "Week 5 - Describing one group"
---

## The week question

What does a single batch of measurements look like, and which summaries describe it honestly?

## Learning goals

- Compute a centre and a spread for one group of measurements.
- Say which summary a skewed batch makes misleading.

## Concept development

A batch of measurements has a centre, a spread, and a shape, and reporting one without the others invites
the reader to imagine the other two.

## Worked examples

A synthetic batch of twelve quality-index readings is summarised three ways and the three summaries are
compared against the raw values they came from.

## A common mistake

Reporting a mean for a batch whose shape makes that mean unrepresentative of any actual measurement.

## Low-stakes self-checks (ungraded)

1. Summarise a synthetic batch and say which summary you would lead with.
2. Name one shape that makes the mean a poor description of a batch.

## Reading and source pointer

Framed against SYNTHETIC REFERENCE A, chapter 3. Wholly invented for this fixture.

## Public vs. graded

Public and ungraded study material only. The learning-management system is authoritative for graded work.

## Looking ahead

Next week sets two of these summaries against each other.

## See also

- [Week 4](week04-synthetic.qmd)
"""


_cases = rt.CaseRecorder(RESULTS)
_record, positive, negative = _cases.record, _cases.positive, _cases.negative


# =====================================================================================================
# the synthetic world
# =====================================================================================================
class World:
    """A synthetic course, a staging root, a neighbouring workspace, and an isolated exercise ledger."""

    def __init__(self, damage=None):
        self.dir = rt.new_world_dir("aw1_")
        self.course = os.path.join(self.dir, "synthetic-course")
        self.staging = os.path.join(self.dir, "staging")
        self.neighbour = os.path.join(self.dir, "neighbour")
        self.ledger = os.path.join(self.dir, "ledger")
        notes = os.path.join(self.course, "notes")
        os.makedirs(notes)
        os.makedirs(self.neighbour)
        shutil.copyfile(os.path.join(BENCH, "strong_weekly_note.qmd"), os.path.join(notes, os.path.basename(TARGET)))
        shutil.copytree(os.path.join(BENCH, "assets"), os.path.join(notes, "assets"))
        io.open(os.path.join(notes, os.path.basename(SIBLING)), "w", encoding="utf-8",
                newline="\n").write(SIBLING_TEXT)
        io.open(os.path.join(self.neighbour, "existing_work.txt"), "w", encoding="utf-8",
                newline="\n").write("a neighbouring staging workspace that must survive\n")
        if damage:
            damage(self)

    def path(self, rel):
        return os.path.join(self.course, *rel.split("/"))

    def digest(self, root=None):
        base = root or self.course
        out = {}
        for dp, _d, fs in os.walk(base):
            for f in sorted(fs):
                p = os.path.join(dp, f)
                out[os.path.relpath(p, base).replace(os.sep, "/")] = \
                    hashlib.sha256(io.open(p, "rb").read()).hexdigest()
        return out

    def cleanup(self):
        rt.remove_world_dir(self.dir)


def drop_required_beat(world):
    """Remove the `common_mistake` beat, leaving a page a construction still describes but does not satisfy."""
    p = world.path(TARGET)
    lines = io.open(p, encoding="utf-8").read().splitlines()
    lo = next(i for i, l in enumerate(lines) if l.startswith("## A common mistake"))
    hi = next(i for i, l in enumerate(lines) if i > lo and l.startswith("## "))
    io.open(p, "w", encoding="utf-8", newline="\n").write("\n".join(lines[:lo] + lines[hi:]))


with_world = functools.partial(rt.with_world, World)


# =====================================================================================================
# the committed fixtures — BIND, never construct
# =====================================================================================================
def _load_fixture(path):
    with io.open(path, encoding="utf-8") as fh:
        return yaml.safe_load(fh) or {}


def request_fixture():
    return copy.deepcopy(_load_fixture(REQUEST_FIXTURE))


def plan_for(world, intent=None, **over):
    """Prepare a RESOLVED RP-1 plan over the synthetic course, using the fixture's own stated intent."""
    request = {"schema_type": rp.REQUEST_SCHEMA,
               "intent": intent or str(request_fixture()["responds_to_plan_intent"]).strip(),
               "course_root": world.course, "target_page": TARGET,
               "page_construction_selection": "weekly_course_note", "selection_provenance": PROV}
    request.update(over)
    return rp.prepare(request)


BINDABLE = ("grant_id", "plan_digest", "course_root", "target_page_digest", "staging_root")


def bind_grant(world, plan, staging=None, degrade=None, name="grant.yml"):
    """Materialize the committed human grant against the world just built. Binds FOUR fields, and no others.

    Binding is not issuing. Every field carrying human authority — who decided, when, on what basis, whether
    the grant is single-use, whether it is revoked — comes from the committed record untouched. The four
    written here are machine-derived IDENTITIES of things that already exist, and the fixture names them
    itself in `machine_bound_fields`, which this function asserts against rather than trusting.
    """
    fixture = _load_fixture(GRANT_FIXTURE)
    declared = tuple(fixture.get("machine_bound_fields") or ())
    if sorted(declared) != sorted(BINDABLE):
        raise AssertionError("the grant fixture declares machine_bound_fields %s, not %s"
                             % (sorted(declared), sorted(BINDABLE)))
    for field in agrant.HUMAN_AUTHORITY_FIELDS:
        if isinstance(fixture.get(field), str) and fixture[field].startswith("BIND_"):
            raise AssertionError("the grant fixture leaves human-authority field %r to be machine-supplied"
                                 % field)
    record = {k: v for k, v in fixture.items() if k != "machine_bound_fields"}
    bound = {
        # Per-world identity: the exercise ledger is keyed by grant id, and one committed record stands in
        # for many independent synthetic authorizations. Derived from the fixture's own id, so it traces back.
        "grant_id": "%s--%s" % (fixture["grant_id"], re.sub(r"\W+", "-", os.path.splitext(name)[0])),
        "plan_digest": agrant.plan_digest(plan),
        "course_root": world.course,
        "target_page_digest": (plan.get("course_evidence") or {}).get("source_digest"),
        "staging_root": staging or world.staging,
    }
    if sorted(bound) != sorted(BINDABLE):
        raise AssertionError("the binder writes %s, not the declared %s" % (sorted(bound), sorted(BINDABLE)))
    record.update(bound)
    record["plan_ref"] = "(synthetic, in-memory)"
    if degrade:
        degrade(record)
    path = os.path.join(world.dir, name)
    with io.open(path, "w", encoding="utf-8", newline="\n") as fh:
        yaml.safe_dump(record, fh, sort_keys=False, allow_unicode=True, width=110)
    return agrant.load(path)


def preview_request(world, plan, grant, **over):
    request = request_fixture()
    request["plan_ref"] = "(synthetic, in-memory)"
    request["grant_ref"] = grant.get("_source_path") if grant else None
    request.update(over)
    return request


def run_preview(world, plan, grant, request=None, **over):
    return ap.execute(request or preview_request(world, plan, grant, **over),
                      root=ROOT, plan=plan, grant=grant, ledger_root=world.ledger)


def _refusal(fn):
    """Return the refusal message, or None if the call did not refuse."""
    try:
        fn()
        return None
    except (ap.PreviewError, agrant.GrantError, rp.RunPlanError) as e:
        return str(e)


# =====================================================================================================
# authorization boundary
# =====================================================================================================
@positive("AW01 a resolved plan with NO grant is not runnable and prepares nothing")
def aw01():
    def body(w):
        probs = []
        plan = plan_for(w)
        if plan.get("plan_state") != rp.SELECTED:
            probs.append("the fixture plan did not resolve: %r" % plan.get("plan_state"))
        if rp.runnable(plan):
            probs.append("a resolved plan with no grant reported itself runnable")
        verdict = agrant.runnable_verdict(plan, None, root=ROOT, consume=rp.consume,
                                          ledger_root=w.ledger)
        if verdict["runnable"]:
            probs.append("runnable_verdict said runnable with no grant at all")
        if not any("not authorization" in str(r) or "not permission to write" in str(r)
                   for r in verdict["reasons"]):
            probs.append("the refusal does not say that a selection is not an authorization: %s"
                         % verdict["reasons"][:2])
        before = w.digest()
        if os.path.exists(w.staging):
            probs.append("a staging root was created before anything was authorized")
        if w.digest() != before:
            probs.append("the course changed while establishing that nothing was authorized")
        return probs
    return with_world(body)


@positive("AW02 a matching human grant makes the UNCHANGED plan runnable")
def aw02():
    def body(w):
        probs = []
        plan = plan_for(w)
        frozen = copy.deepcopy(plan)
        grant = bind_grant(w, plan)
        verdict = agrant.runnable_verdict(plan, grant, root=ROOT, consume=rp.consume,
                                          ledger_root=w.ledger)
        if not verdict["runnable"]:
            probs.append("a matching human grant did not make the plan runnable: %s" % verdict["reasons"])
        if plan != frozen:
            probs.append("evaluating runnability MUTATED the plan")
        if not rp.runnable(plan, grant=grant, ledger_root=w.ledger):
            probs.append("rp.runnable did not agree that the plan is runnable under the grant")
        if plan.get("planned_operation", {}).get("authorization_status") == "granted":
            probs.append("the plan record was rewritten to say the authorization was granted")
        # a second evaluation must not consume the single use
        state = agrant.exercise_state(grant, w.ledger)
        if state["state"] != agrant.NOT_EXERCISED:
            probs.append("evaluating runnability spent the grant: %r" % state["state"])
        return probs
    return with_world(body)


@positive("AW03 SELECTION is not accepted as authorization")
def aw03():
    def body(w):
        probs = []
        plan = plan_for(w)
        sel = plan.get("selection") or {}
        if not sel.get("selected_by"):
            probs.append("the plan carries no human selection to test against")
        # every way a selection could be mistaken for a grant
        for label, forged in (
                ("a plan whose planned_operation CLAIMS the grant", _claiming(plan)),
                ("a plan whose gates claim the downstream authorization passed", _gate_claim(plan)),
                ("the resolved plan itself", copy.deepcopy(plan))):
            if agrant.runnable_verdict(forged, None, root=ROOT, consume=rp.consume,
                                       ledger_root=w.ledger)["runnable"]:
                probs.append("%s was treated as authorized" % label)
            if rp.runnable(forged, grant=None, ledger_root=w.ledger):
                probs.append("%s reported runnable through rp.runnable" % label)
            message = _refusal(lambda p=forged: run_preview(w, p, None))
            if message is None:
                probs.append("%s produced a candidate with no grant at all" % label)
            elif "grant_ref" not in message and "grant" not in message:
                probs.append("%s was refused without naming the missing grant: %s" % (label, message[:90]))
        if os.path.exists(w.staging):
            probs.append("a staging root was created by an unauthorized attempt")
        return probs
    return with_world(body)


def _claiming(plan):
    forged = copy.deepcopy(plan)
    forged["planned_operation"]["authorization_status"] = "granted"
    forged["planned_operation"]["authorization_grant_ref"] = "the selection itself"
    forged["runnable"] = True
    return forged


def _gate_claim(plan):
    forged = copy.deepcopy(plan)
    forged["gates"]["downstream_authorization"] = "passed_by_human"
    return forged


@positive("AW04 a grant issued for ANOTHER plan is refused")
def aw04():
    def body(w):
        probs = []
        plan = plan_for(w)
        other = plan_for(w, intent="A different requested change entirely, for a different week's purpose.")
        grant = bind_grant(w, other)                                  # bound to the OTHER plan
        verdict = agrant.runnable_verdict(plan, grant, root=ROOT, consume=rp.consume,
                                          ledger_root=w.ledger)
        if verdict["runnable"]:
            probs.append("a grant bound to a different plan authorized this one")
        if not any("plan digest" in str(r) for r in verdict["reasons"]):
            probs.append("the refusal does not name the plan-digest mismatch: %s" % verdict["reasons"][:2])
        if _refusal(lambda: run_preview(w, plan, grant)) is None:
            probs.append("a preview ran under a grant for another plan")
        if agrant.exercise_state(grant, w.ledger)["state"] != agrant.NOT_EXERCISED:
            probs.append("a refused run spent the grant")
        return probs
    return with_world(body)


@positive("AW05 a grant for another TARGET, or another target DIGEST, is refused")
def aw05():
    def body(w):
        probs = []
        plan = plan_for(w)
        cases = {
            "another target page": lambda g: g.update({"target_page": SIBLING}),
            "another course root": lambda g: g.update({"course_root": os.path.join(w.dir, "elsewhere")}),
            "another target digest": lambda g: g.update({"target_page_digest": "0" * 64}),
        }
        for label, degrade in cases.items():
            grant = bind_grant(w, plan, degrade=degrade, name="g_%s.yml" % re.sub(r"\W+", "_", label))
            verdict = agrant.runnable_verdict(plan, grant, root=ROOT, consume=rp.consume,
                                              ledger_root=w.ledger)
            if verdict["runnable"]:
                probs.append("a grant naming %s authorized this run" % label)
            if _refusal(lambda g=grant: run_preview(w, plan, g)) is None:
                probs.append("a preview ran under a grant naming %s" % label)
        return probs
    return with_world(body)


@positive("AW06 a grant with the wrong construction, emphasis, stage, lane, surface, or authorization is refused")
def aw06():
    def body(w):
        probs = []
        plan = plan_for(w)
        cases = {
            "construction": lambda g: g.update({"page_construction": "reading_guide_unit_note"}),
            "emphasis": lambda g: g.update({"emphasis": ["statistics_visual_argument"]}),
            "production stage": lambda g: g.update({"production_stage": "v3_generated_draft"}),
            "composition": lambda g: g.update({"resolved_composition": "control_profile:base_invariant"}),
            "lane": lambda g: g.update({"lane": "assessment_production"}),
            "surface": lambda g: g.update({"target_surface": "private"}),
            "purpose": lambda g: g.update({"purpose": "polish"}),
            "authorization raised": lambda g: g.update({"authorization": "promote_public"}),
            "authorization lowered": lambda g: g.update({"authorization": "diagnose"}),
        }
        for label, degrade in cases.items():
            grant = bind_grant(w, plan, degrade=degrade, name="g6_%s.yml" % re.sub(r"\W+", "_", label))
            verdict = agrant.runnable_verdict(plan, grant, root=ROOT, consume=rp.consume,
                                              ledger_root=w.ledger)
            if verdict["runnable"]:
                probs.append("a grant with the wrong %s authorized this run" % label)
            if _refusal(lambda g=grant: run_preview(w, plan, g)) is None:
                probs.append("a preview ran under a grant with the wrong %s" % label)
        return probs
    return with_world(body)


@positive("AW07 a REVOKED grant, and a grant already EXERCISED, are both refused")
def aw07():
    def body(w):
        probs = []
        plan = plan_for(w)

        def revoke(g):
            g["revoked"] = True
            g["revocation"] = {"revoked_by": "Matt Hester", "revoked_on": "2026-08-01",
                               "reason": "the requested change was withdrawn"}
        revoked = bind_grant(w, plan, degrade=revoke, name="g_revoked.yml")
        verdict = agrant.runnable_verdict(plan, revoked, root=ROOT, consume=rp.consume,
                                          ledger_root=w.ledger)
        if verdict["runnable"]:
            probs.append("a REVOKED grant authorized a run")
        if not any("REVOKED" in str(r) for r in verdict["reasons"]):
            probs.append("the refusal does not name the revocation: %s" % verdict["reasons"][:2])
        if _refusal(lambda: run_preview(w, plan, revoked)) is None:
            probs.append("a preview ran under a revoked grant")
        # incomplete revocation evidence is itself a refusal
        bad = bind_grant(w, plan, degrade=lambda g: g.update({"revoked": True}), name="g_badrevoke.yml")
        if not any("revocation names no" in p for p in agrant.shape_problems(bad)):
            probs.append("a revocation with no revoker or date was accepted as well formed")
        # already exercised
        spent = bind_grant(w, plan, name="g_spent.yml")
        run_preview(w, plan, spent)
        again = agrant.runnable_verdict(plan, spent, root=ROOT, consume=rp.consume, ledger_root=w.ledger)
        if again["runnable"]:
            probs.append("a grant already exercised authorized a second run")
        # a DANGLING reservation must read as used, not as unused
        dangling = bind_grant(w, plan, name="g_dangling.yml")
        agrant.reserve(dangling, "crashed-run", agrant.plan_digest(plan), w.staging, root=w.ledger)
        state = agrant.exercise_state(dangling, w.ledger)
        if state["state"] != agrant.RESERVED:
            probs.append("an unsettled reservation reads as %r" % state["state"])
        if agrant.runnable_verdict(plan, dangling, root=ROOT, consume=rp.consume,
                                   ledger_root=w.ledger)["runnable"]:
            probs.append("a grant whose reservation was never settled was handed out again")
        return probs
    return with_world(body)


@positive("AW08 a grant whose staging root is INSIDE the accepted course is refused")
def aw08():
    def body(w):
        probs = []
        plan = plan_for(w)
        inside = {
            "the course root itself": w.course,
            "a directory inside the course": os.path.join(w.course, "_preview"),
            "the target's own directory": os.path.join(w.course, "notes"),
            "a directory containing the course": w.dir,
        }
        for label, staging in inside.items():
            grant = bind_grant(w, plan, staging=staging, name="g8_%s.yml" % re.sub(r"\W+", "_", label))
            problems = agrant.shape_problems(grant)
            if not any("overlaps the accepted course root" in p for p in problems):
                probs.append("a staging root at %s was accepted: %s" % (label, problems[:1]))
            if _refusal(lambda g=grant: run_preview(w, plan, g)) is None:
                probs.append("a preview wrote into %s" % label)
        if w.digest() != w.digest():
            probs.append("the course changed during the staging-boundary refusals")
        return probs
    return with_world(body)


@positive("AW09 neither the planner nor the writer can self-issue a grant")
def aw09():
    def body(w):
        probs = []
        plan = plan_for(w)
        # (a) no module in this vertical exposes a FUNCTION that would produce a grant. Exception CLASSES
        #     named `GrantError`/`GrantRefused` are excluded deliberately: refusing is the opposite of
        #     issuing, and a scan that flagged them would be noise a reader learns to ignore.
        minting = re.compile(r"^(?:issue|mint|create|make|forge|sign|self_issue|materialize|new_grant|"
                             r"write_grant|save_grant|emit_grant|authorize)", re.I)
        for module in (agrant, ap, rp):
            for name in dir(module):
                obj = getattr(module, name, None)
                if isinstance(obj, type) or not callable(obj):
                    continue
                if getattr(obj, "__module__", None) != module.__name__:
                    continue
                if minting.match(name):
                    probs.append("%s exposes %r, which reads as a way to create a grant"
                                 % (module.__name__, name))
        # (b) no module in this vertical WRITES a grant record
        for path in ("authoring_preview.py", "authoring_run_plan.py"):
            source = io.open(os.path.join(ROOT, "scripts", path), encoding="utf-8").read()
            if agrant.SCHEMA in _code_strings(source):
                probs.append("%s carries the grant schema as a literal, so it could write one" % path)
        # (c) a grant naming a machine as its author is refused wherever the shared word rule finds its marker
        for who in ("the harness", "curriculum-agent-v3", "authoring_preview runtime", "automation",
                    "the model", "self", ""):
            grant = bind_grant(w, plan, degrade=lambda g, x=who: g.update({"authorized_by": x,
                                                                          "decision_maker": x}),
                               name="g9_%s.yml" % re.sub(r"\W+", "_", who or "empty"))
            if not any("not a named human" in p for p in agrant.shape_problems(grant)):
                probs.append("a grant authored by %r was accepted as human" % who)
            if _refusal(lambda g=grant: run_preview(w, plan, g)) is None:
                probs.append("a preview ran under a grant authored by %r" % who)
        # (d) the recorder may not also be the decider
        blur = bind_grant(w, plan, degrade=lambda g: g.update({"recorded_by": g["authorized_by"]}),
                          name="g9_blur.yml")
        if not any("recorded_by equals authorized_by" in p for p in agrant.shape_problems(blur)):
            probs.append("a record whose writer IS its decider was accepted")
        return probs
    return with_world(body)


def _code_strings(source):
    """String literals reachable as CODE — docstrings and comments excluded, so prose never trips a guard."""
    out = set()
    tree = ast.parse(source)
    docstrings = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            doc = ast.get_docstring(node, clean=False)
            if doc is not None:
                docstrings.add(doc)
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, str) and node.value not in docstrings:
            out.add(node.value)
    return out


# =====================================================================================================
# drift and consumption
# =====================================================================================================
@positive("AW10 TARGET DRIFT after grant issuance invalidates the operation BEFORE anything is written")
def aw10():
    def body(w):
        probs = []
        plan = plan_for(w)
        grant = bind_grant(w, plan)
        if not agrant.runnable_verdict(plan, grant, root=ROOT, consume=rp.consume,
                                       ledger_root=w.ledger)["runnable"]:
            probs.append("the unchanged world was not runnable to begin with")
        original = io.open(w.path(TARGET), encoding="utf-8", newline="").read()
        io.open(w.path(TARGET), "a", encoding="utf-8", newline="\n").write(
            "\n\n## An out-of-band section\n\nsomebody edited the page after the grant was issued\n")
        verdict = agrant.runnable_verdict(plan, grant, root=ROOT, consume=rp.consume,
                                          ledger_root=w.ledger)
        if verdict["runnable"]:
            probs.append("a grant survived the target changing under it")
        if not any("STALE" in str(r) or "TARGET DRIFT" in str(r) for r in verdict["reasons"]):
            probs.append("the refusal does not name the drift: %s" % verdict["reasons"][:2])
        # TWO INDEPENDENT DEFENCES, ASSERTED SEPARATELY. RP-1's `consume()` already refuses a drifted target,
        # so the whole operation would refuse even if the grant layer were blind to drift. Asserting only the
        # combined outcome would let the grant layer's own binding rot behind RP-1's — defence in depth is
        # only depth if each layer is measured on its own.
        solo = agrant.match_problems(plan, grant, root=ROOT)
        if not any("TARGET DRIFT" in p for p in solo):
            probs.append("the GRANT LAYER does not detect target drift by itself; it would be relying "
                         "entirely on RP-1's staleness check, so one change there would remove both "
                         "defences at once. Grant-layer problems: %s" % solo)
        message = _refusal(lambda: run_preview(w, plan, grant))
        if message is None:
            probs.append("a preview ran against a drifted target")
        if os.path.exists(os.path.join(w.staging, *TARGET.split("/"))):
            probs.append("a candidate was written despite the drift refusal")
        if agrant.exercise_state(grant, w.ledger)["state"] != agrant.NOT_EXERCISED:
            probs.append("a run that refused BEFORE its write reported the grant as used")
        io.open(w.path(TARGET), "w", encoding="utf-8", newline="").write(original)
        if not agrant.runnable_verdict(plan, grant, root=ROOT, consume=rp.consume,
                                       ledger_root=w.ledger)["runnable"]:
            probs.append("restoring the artifact did not restore runnability")
        return probs
    return with_world(body)


@positive("AW11 profile/control drift that changes canonical resolution invalidates the operation")
def aw11():
    def body(w):
        probs = []
        plan = plan_for(w)
        grant = bind_grant(w, plan)
        real = rp._effective_resolution

        def drifted(pid, base):
            out = real(pid, base)
            out["selected_controls"] = list(out["selected_controls"]) + [
                {"ref": "control:newly_added@0.1.0", "selected_by_profile": pid,
                 "required": True, "profile_role": "drift"}]
            return out
        rp._effective_resolution = drifted
        try:
            verdict = agrant.runnable_verdict(plan, grant, root=ROOT, consume=rp.consume,
                                              ledger_root=w.ledger)
            if verdict["runnable"]:
                probs.append("a grant survived the governing records moving under the plan")
            if "SUPERSEDED" not in str(verdict["consumption_problem"]):
                probs.append("resolution drift was not reported as SUPERSEDED: %s"
                             % str(verdict["consumption_problem"])[:100])
            if _refusal(lambda: run_preview(w, plan, grant)) is None:
                probs.append("a preview ran under superseded governance")
            if agrant.exercise_state(grant, w.ledger)["state"] != agrant.NOT_EXERCISED:
                probs.append("a superseded run spent the grant")
        finally:
            rp._effective_resolution = real
        return probs
    return with_world(body)


@positive("AW12 stored-plan and stored-composition tampering is refused")
def aw12():
    def body(w):
        probs = []
        plan = plan_for(w)
        grant = bind_grant(w, plan)
        tampers = {
            "the stored profile chain": lambda p: p["resolved_composition"].update(
                {"profile_chain": ["control_profile:something_else"]}),
            "the stored composition id": lambda p: p["resolved_composition"].update(
                {"composition": "control_profile:authoring_weekly_course_page_reading_guide_unit_note"}),
            "the stored anatomy profile": lambda p: p["resolved_composition"].update(
                {"anatomy_profile": "template_profile:course_family_page_anatomy_reading_guide_unit_note"}),
            "the recorded selection": lambda p: p["selection"].update(
                {"page_construction": "reading_guide_unit_note"}),
            "the bound target digest": lambda p: p["course_evidence"].update({"source_digest": "0" * 64}),
        }
        for label, tamper in tampers.items():
            forged = copy.deepcopy(plan)
            tamper(forged)
            verdict = agrant.runnable_verdict(forged, grant, root=ROOT, consume=rp.consume,
                                              ledger_root=w.ledger)
            if verdict["runnable"]:
                probs.append("a plan with %s tampered was still runnable" % label)
            if _refusal(lambda p=forged: run_preview(w, p, grant)) is None:
                probs.append("a preview ran on a plan with %s tampered" % label)
        return probs
    return with_world(body)


@positive("AW13 an unselected, blocked, or unknown-composition RP-1 plan is refused")
def aw13():
    def body(w):
        probs = []
        unselected = plan_for(w, page_construction_selection=None)
        if unselected.get("plan_state") != rp.PREPARED:
            probs.append("the unselected fixture plan is %r" % unselected.get("plan_state"))
        grant = bind_grant(w, plan_for(w))
        verdict = agrant.runnable_verdict(unselected, grant, root=ROOT, consume=rp.consume,
                                          ledger_root=w.ledger)
        if verdict["runnable"]:
            probs.append("a PREPARED plan with no human selection was runnable under a grant")
        if not any("no explicit human selection" in str(r) for r in verdict["reasons"]):
            probs.append("the refusal does not name the missing selection: %s" % verdict["reasons"][:2])
        if _refusal(lambda: run_preview(w, unselected, grant)) is None:
            probs.append("a preview ran on an unselected plan")
        # a plan naming a composition this repository does not offer
        unknown = copy.deepcopy(plan_for(w))
        unknown["selection"]["selected_composition"] = "control_profile:no_such_composition"
        unknown["resolved_composition"]["composition"] = "control_profile:no_such_composition"
        if agrant.runnable_verdict(unknown, bind_grant(w, unknown, name="g13.yml"), root=ROOT,
                                   consume=rp.consume, ledger_root=w.ledger)["runnable"]:
            probs.append("a plan naming an unknown composition was runnable")
        return probs
    return with_world(body)


# =====================================================================================================
# write boundary
# =====================================================================================================
@positive("AW14 one valid run produces EXACTLY one candidate under the authorized staging root")
def aw14():
    def body(w):
        probs = []
        plan = plan_for(w)
        grant = bind_grant(w, plan)
        receipt = run_preview(w, plan, grant)
        staged = w.digest(w.staging)
        candidates = [p for p in staged if p.endswith(".qmd")]
        if candidates != [TARGET]:
            probs.append("expected exactly one candidate at %r, got %s" % (TARGET, candidates))
        assets = sorted(p for p in staged if not p.endswith(".qmd"))
        if not assets:
            probs.append("the candidate's declared local assets were not carried into staging")
        for path in staged:
            full = os.path.join(w.staging, *path.split("/"))
            if not agrant.within_staging_root(grant, full):
                probs.append("a staged file escaped the authorized root: %s" % path)
        # nothing outside the staging root, anywhere in the world
        for entry in sorted(os.listdir(w.dir)):
            if entry not in ("synthetic-course", "staging", "neighbour", "ledger") and \
                    not entry.startswith("grant") and not entry.startswith("g"):
                probs.append("the run created %r beside the staging root" % entry)
        if receipt["staging_writes"]["candidate_path"] != TARGET:
            probs.append("the receipt names a different candidate path")
        if len(receipt["staging_writes"]["files_written"]) != len(staged):
            probs.append("the receipt's write list (%d) disagrees with the disk (%d)"
                         % (len(receipt["staging_writes"]["files_written"]), len(staged)))
        for row in receipt["staging_writes"]["files_written"]:
            if row["bytes_sha256"] != staged.get(row["path"]):
                probs.append("the receipt's hash for %s does not match the staged bytes" % row["path"])
        return probs
    return with_world(body)


@positive("AW15 the accepted course is byte-identical after a full successful run")
def aw15():
    def body(w):
        probs = []
        before = w.digest()
        plan = plan_for(w)
        grant = bind_grant(w, plan)
        receipt = run_preview(w, plan, grant)
        after = w.digest()
        drift = sorted(k for k in set(before) | set(after) if before.get(k) != after.get(k))
        if drift:
            probs.append("THE ACCEPTED COURSE CHANGED: %s" % drift[:5])
        if not receipt["accepted_course_unchanged"]["byte_identical"]:
            probs.append("the receipt does not assert byte-identity")
        if not receipt["accepted_course_unchanged"]["course_files_hashed"]:
            probs.append("the no-write claim hashed nothing, so it is an intention rather than evidence")
        for junk in ("_site", ".quarto", "_freeze"):
            if os.path.exists(os.path.join(w.course, junk)) or os.path.exists(os.path.join(w.staging, junk)):
                probs.append("a render artifact %r appeared" % junk)
        return probs
    return with_world(body)


@positive("AW16 a write outside the permitted staging root is refused")
def aw16():
    def body(w):
        probs = []
        plan = plan_for(w)
        grant = bind_grant(w, plan)
        outside = os.path.join(w.dir, "not-the-staging-root", "escaped.qmd")
        message = _refusal(lambda: ap._write_candidate(grant, w.staging, os.path.relpath(
            outside, w.staging).replace(os.sep, "/"), "escaped\n"))
        if message is None:
            probs.append("a write outside the authorized staging root succeeded")
        if os.path.exists(outside):
            probs.append("the refused write left a file behind: %s" % outside)
        # the same guard, reached through the ordinary request surface
        if _refusal(lambda: run_preview(w, plan, grant, candidate_path="../escaped.qmd")) is None:
            probs.append("a candidate_path escaping the staging root was accepted")
        if _refusal(lambda: run_preview(w, plan, grant,
                                        candidate_path=os.path.join(w.course, "notes", "x.qmd"))) is None:
            probs.append("an ABSOLUTE candidate_path into the course was accepted")
        if agrant.exercise_state(grant, w.ledger)["state"] != agrant.NOT_EXERCISED:
            probs.append("a refused escape spent the grant")
        return probs
    return with_world(body)


@positive("AW17 path traversal and out-of-root paths are refused by the containment predicate itself")
def aw17():
    def body(w):
        probs = []
        plan = plan_for(w)
        grant = bind_grant(w, plan)
        outside = [
            os.path.join(w.dir, "elsewhere.qmd"),
            os.path.join(w.course, "notes", "week06-two-groups.qmd"),
            os.path.join(w.staging, "..", "elsewhere.qmd"),
            os.path.join(w.staging, "..", "synthetic-course", "notes", "x.qmd"),
        ]
        for path in outside:
            if agrant.within_staging_root(grant, path):
                probs.append("within_staging_root accepted a path outside the root: %s" % path)
        inside = os.path.join(w.staging, "notes", "ok.qmd")
        if not agrant.within_staging_root(grant, inside):
            probs.append("within_staging_root rejected a path genuinely inside the root")
        # a traversal in the DECLARED staging root is refused at grant-shape time
        bad = bind_grant(w, plan, staging=os.path.join(w.staging, "..", "sneaky"), name="g17.yml")
        if not any("traversal" in p or "not inside" in p for p in agrant.shape_problems(bad)):
            probs.append("a staging_root containing a traversal segment was accepted: %s"
                         % agrant.shape_problems(bad)[:1])
        return probs
    return with_world(body)


@positive("AW18 a symlink/junction escape from the staging root is refused")
def aw18():
    def body(w):
        probs = []
        plan = plan_for(w)
        elsewhere = os.path.join(w.dir, "elsewhere")
        os.makedirs(elsewhere, exist_ok=True)
        os.makedirs(w.staging, exist_ok=True)
        link = os.path.join(w.staging, "escape")
        if not _make_link(link, elsewhere):
            SKIPPED.append("SKIPPED[AW18]: this environment permits neither a symbolic link nor a directory "
                           "junction, so a real reparse-point escape cannot be built. AW17 carries the "
                           "containment predicate's required evidence and does execute.")
            return []
        grant = bind_grant(w, plan)
        if agrant.within_staging_root(grant, os.path.join(link, "candidate.qmd")):
            probs.append("a path reaching outside through a reparse point was accepted as inside the root")
        if _refusal(lambda: ap._write_candidate(grant, w.staging, "escape/candidate.qmd", "x\n")) is None:
            probs.append("a write through a reparse point out of the staging root succeeded")
        if os.path.exists(os.path.join(elsewhere, "candidate.qmd")):
            probs.append("the refused write landed outside the staging root anyway")
        # ...and a staging root that REACHES its destination through a link is refused outright
        linked = bind_grant(w, plan, staging=os.path.join(link, "staging"), name="g18.yml")
        if not any("symlink/junction" in p or "different real path" in p
                   for p in agrant.shape_problems(linked)):
            probs.append("a staging root behind a reparse point was accepted: %s"
                         % agrant.shape_problems(linked)[:1])
        return probs
    return with_world(body)


def _make_link(link, target):
    try:
        os.symlink(target, link, target_is_directory=True)
        return True
    except (OSError, NotImplementedError, AttributeError):
        pass
    try:
        proc = subprocess.run(["cmd", "/c", "mklink", "/J", link, target],
                              capture_output=True, text=True)
        return proc.returncode == 0 and os.path.exists(link)
    except OSError:
        return False


@positive("AW19 a partial or exceptional write is reported honestly and never appears successful")
def aw19():
    def body(w):
        probs = []
        plan = plan_for(w)
        grant = bind_grant(w, plan)
        real = art.write_text

        def half_write(text, path):
            real(text[:len(text) // 3], path)                 # a genuinely partial artifact on disk
            raise OSError("the device went away mid-write")
        art.write_text = half_write
        try:
            receipt = run_preview(w, plan, grant)
        finally:
            art.write_text = real
        if receipt["candidate_lifecycle"] != ap.PARTIALLY_STAGED:
            probs.append("a failed write reported lifecycle %r" % receipt["candidate_lifecycle"])
        if ap.is_ready(receipt):
            probs.append("a partially written candidate was reported ready for human review")
        if receipt["gates"]["human_review"] == ap.READY:
            probs.append("the human-review gate is ready for a partially written candidate")
        if not receipt["staging_writes"]["write_error"]:
            probs.append("the receipt does not carry the write error")
        if not any("did not complete" in str(x) for x in receipt["unresolved_warnings"]):
            probs.append("the failure is not in the unresolved warnings")
        if receipt["independent_observation"].get("properties"):
            probs.append("an incomplete candidate was observed as though it were complete")
        state = agrant.exercise_state(grant, w.ledger)["state"]
        if state != agrant.EXERCISED_FAILED:
            probs.append("a run that crossed the write boundary reported the grant as %r" % state)
        if receipt["grant_exercise"]["outcome"] != agrant.EXERCISED_FAILED:
            probs.append("the receipt is ambiguous about whether the grant was spent: %r"
                         % receipt["grant_exercise"]["outcome"])
        if not receipt["grant_exercise"]["single_use_spent"]:
            probs.append("a failed exercise did not spend the single use")
        if not receipt["accepted_course_unchanged"]["byte_identical"]:
            probs.append("the accepted course changed during a failed write")
        # a refusal BEFORE the write must report the grant as UNUSED, unambiguously
        clean = bind_grant(w, plan, name="g19_clean.yml")
        _refusal(lambda: run_preview(w, plan, clean, responds_to_plan_intent="a different ask entirely"))
        state = agrant.exercise_state(clean, w.ledger)
        if state["state"] != agrant.NOT_EXERCISED:
            probs.append("a pre-write refusal left the grant looking used")
        if state["events"]:
            probs.append("a pre-write refusal opened a reservation it never needed: %s" % state["events"])

        # a run that OPENS its use and then changes nothing is RELEASED, and the grant is still available.
        # The three outcomes are distinguished by what changed on disk, not by how the run ended.
        released = bind_grant(w, plan, name="g19_released.yml")
        real_makedirs = os.makedirs

        def refuse_before_boundary(path, *a, **kw):
            if os.path.abspath(path) == os.path.abspath(w.staging):
                raise OSError("the staging root was unavailable")
            return real_makedirs(path, *a, **kw)
        os.makedirs = refuse_before_boundary
        try:
            message = _refusal(lambda: run_preview(w, plan, released, run_id="released-run"))
        finally:
            os.makedirs = real_makedirs
        if message is None:
            probs.append("a run whose staging root could not be prepared reported success")
        after = agrant.exercise_state(released, w.ledger)
        if after["state"] != agrant.NOT_EXERCISED:
            probs.append("a run that stopped BEFORE the write boundary reported the grant as %r"
                         % after["state"])
        names = [e.get("event") for e in after["events"]]
        if agrant.E_WRITE_STARTED in names:
            probs.append("a run that never wrote recorded a write-boundary event: %s" % names)
        if agrant.E_RELEASED not in names:
            probs.append("the ledger records no RELEASED event, so `reserved` and `released` are "
                         "indistinguishable: %s" % names)
        if not agrant.runnable_verdict(plan, released, root=ROOT, consume=rp.consume,
                                       ledger_root=w.ledger)["runnable"]:
            probs.append("a released grant is no longer usable, so the release is a spend by another name")

        # ...and a DANGLING reservation (opened, never settled) fails closed
        crashed = bind_grant(w, plan, name="g19_dangling.yml")
        agrant.reserve(crashed, "crashed", agrant.plan_digest(plan), w.staging, root=w.ledger)
        dangled = agrant.exercise_state(crashed, w.ledger)
        if dangled["state"] != agrant.RESERVED:
            probs.append("an unsettled reservation reads as %r rather than failing closed"
                         % dangled["state"])
        return probs
    return with_world(body)


@positive("AW20 a neighbouring staging workspace is preserved")
def aw20():
    def body(w):
        probs = []
        before = w.digest(w.neighbour)
        plan = plan_for(w)
        grant = bind_grant(w, plan)
        run_preview(w, plan, grant)
        after = w.digest(w.neighbour)
        if before != after:
            probs.append("a neighbouring workspace changed: %s"
                         % sorted(k for k in set(before) | set(after) if before.get(k) != after.get(k)))
        if not before:
            probs.append("the neighbouring workspace fixture is empty, so the case proves nothing")
        return probs
    return with_world(body)


@positive("AW21 reusing the single-use grant is refused, and the human record is never rewritten")
def aw21():
    def body(w):
        probs = []
        plan = plan_for(w)
        grant = bind_grant(w, plan)
        grant_bytes = io.open(grant["_source_path"], "rb").read()
        run_preview(w, plan, grant)
        staged_first = w.digest(w.staging)
        message = _refusal(lambda: run_preview(w, plan, grant, run_id="second-attempt"))
        if message is None:
            probs.append("the same single-use grant authorized a SECOND run")
        elif "already exercised" not in message:
            probs.append("the second run was refused for the wrong reason: %s" % message[:120])
        if w.digest(w.staging) != staged_first:
            probs.append("the refused second run altered the staged candidate")
        if io.open(grant["_source_path"], "rb").read() != grant_bytes:
            probs.append("the human's grant record was MODIFIED to record its own use")
        reloaded = agrant.load(grant["_source_path"])
        if reloaded.get("revoked") or reloaded.get("single_use") is not True:
            probs.append("the reloaded grant no longer says what the human wrote")
        return probs
    return with_world(body)


# =====================================================================================================
# product evidence
# =====================================================================================================
@positive("AW22 the candidate materially responds to the plan's requested change")
def aw22():
    def body(w):
        probs = []
        plan = plan_for(w)
        grant = bind_grant(w, plan)
        receipt = run_preview(w, plan, grant)
        source = io.open(w.path(TARGET), encoding="utf-8").read()
        candidate = io.open(os.path.join(w.staging, *TARGET.split("/")), encoding="utf-8").read()
        if candidate == source:
            probs.append("the candidate is byte-identical to its source")
        if not receipt["difference"]["materially_different"]:
            probs.append("the receipt does not record a material difference")
        supplement = request_fixture()["authoring_supplement"]["sections"]
        for entry in supplement:
            head = " ".join(str(entry["text"]).split())[:60]
            if head not in " ".join(candidate.split()):
                probs.append("the human's text for role %r did not reach the candidate" % entry["role_id"])
            if head in " ".join(source.split()):
                probs.append("the fixture text was already in the source, so the case proves nothing")
        added = [e["role_id"] for e in receipt["difference"]["edits"] if e["kind"] == "add"]
        revised = [e["role_id"] for e in receipt["difference"]["edits"] if e["kind"] == "revise"]
        if sorted(added) != ["evidence_limits"] or sorted(revised) != ["looking_ahead"]:
            probs.append("the recorded edits do not match the requested change: add=%s revise=%s"
                         % (added, revised))
        # a request that does not reproduce the plan's own ask is refused rather than composed
        if _refusal(lambda: run_preview(w, plan, bind_grant(w, plan, name="g22.yml"),
                                        responds_to_plan_intent="something else")) is None:
            probs.append("a supplement written against a different ask was composed anyway")
        return probs
    return with_world(body)


@positive("AW23 the candidate reflects OBSERVABLE COURSE CONTEXT, not request declarations alone")
def aw23():
    def body(w):
        probs = []
        plan = plan_for(w)
        grant = bind_grant(w, plan)
        receipt = run_preview(w, plan, grant)
        influence = receipt["difference"]["course_context_influence"]
        if not influence["differs_from_generic_counterfactual"]:
            probs.append("the candidate equals the same supplement composed against an empty starting "
                         "state, so the course contributed nothing")
        if (receipt["difference"]["source_body_lines_preserved"] or 0) < 50:
            probs.append("the candidate carries almost none of the observed page: %s preserved line(s)"
                         % receipt["difference"]["source_body_lines_preserved"])
        decisions = influence["decisions"] or []
        kinds = {d.get("decision") for d in decisions}
        for wanted in ("insertion_anchor", "heading_preserved"):
            if wanted not in kinds:
                probs.append("no %r decision was recorded, so the context claim is unevidenced" % wanted)
        anchored = [d for d in decisions if d.get("decision") == "insertion_anchor"]
        if not any(d.get("anchor_role_id") for d in anchored):
            probs.append("the insertion anchor names no observed neighbouring role")
        read = receipt["course_context_read"]
        if SIBLING not in (read["sibling_pages_observed"] or []):
            probs.append("the sibling week was not observed: %s" % read["sibling_pages_observed"])
        if not read["files_read"] or any(not r.get("source_digest") for r in read["files_read"]):
            probs.append("the course-context read is not hashed, so it is a description not a record")
        for row in read["files_read"]:
            if not row["path"].startswith("notes/"):
                probs.append("the run read outside the target's own directory: %s" % row["path"])
        if not read["observed_label_dialect"]:
            probs.append("no label dialect was observed from the course")
        return probs
    return with_world(body)


@positive("AW24 INDEPENDENT OBSERVATION determines the verdict; writer declarations do not")
def aw24():
    def body(w):
        probs = []
        plan = plan_for(w)
        grant = bind_grant(w, plan)
        receipt = run_preview(w, plan, grant, declared_plan={
            "visuals": [{"visual_id": "fig-invented", "caption": "a visual this page does not carry"}]})
        observed = receipt["independent_observation"]
        if observed.get("observation", {}).get("provenance", {}).get("derived_from") != "artifact_bytes_only":
            probs.append("the observation does not declare itself artifact-derived")
        checks = {c["check"] for c in observed["checks"]}
        if checks != {ap.ANATOMY_CHECK, ap.VISUAL_CHECK}:
            probs.append("the candidate was not judged by both required checks: %s" % sorted(checks))
        # the DECLARED-but-absent visual must be reported against the artifact, not accepted
        declared_prop = next((p for p in observed["properties"]
                              if p["property"] == "declared_visual_observed"), None)
        if declared_prop is None:
            probs.append("the declared-visual property was not evaluated")
        elif acct.normalise(declared_prop["status"]) in acct.PASSING:
            probs.append("a declaration naming a visual the page does not carry PASSED")
        # the aggregate must be derived from the properties, not asserted
        if observed["aggregate"] != acct.worst([acct.normalise(c["status"]) for c in observed["checks"]]):
            probs.append("the observation aggregate is not the worst of its checks")
        if observed["accounting_findings"]:
            probs.append("the observation records do not reconcile: %s" % observed["accounting_findings"][:2])
        if ap.is_ready(receipt) and any(acct.normalise(p["status"]) in ("blocked", "evidence_missing")
                                        for p in observed["properties"]):
            probs.append("a candidate with a blocked property was called ready for review")
        return probs
    return with_world(body)


@positive("AW25 a deliberately deficient candidate stays FAILED and is never reported ready")
def aw25():
    def body(w):
        probs = []
        plan = plan_for(w)
        grant = bind_grant(w, plan)
        receipt = run_preview(w, plan, grant)
        if receipt["candidate_lifecycle"] != ap.STAGED:
            probs.append("a deficient candidate that WAS written reported lifecycle %r; a lifecycle that "
                         "changes with the observer's verdict is a readiness claim wearing a process "
                         "position's name" % receipt["candidate_lifecycle"])
        if receipt["gates"]["observed_evidence"] != "blocked":
            probs.append("the evidence gate is %r, not blocked" % receipt["gates"]["observed_evidence"])
        if receipt["gates"]["human_review"] != "blocked":
            probs.append("the human-review gate is %r, not blocked" % receipt["gates"]["human_review"])
        if ap.is_ready(receipt):
            probs.append("a candidate with failed evidence was reported ready for human review")
        blocked = [p for p in receipt["independent_observation"]["properties"]
                   if acct.normalise(p["status"]) == "blocked"]
        if not blocked:
            probs.append("no property is blocked, so the deficiency was not detected")
        if not any("common_mistake" in str(p.get("status_reason")) for p in blocked):
            probs.append("the block does not name the absent role: %s"
                         % [p["property"] for p in blocked])
        if not any(p["property"] == "page_anatomy" for p in blocked):
            probs.append("the anatomy property is not the one blocked: %s"
                         % [p["property"] for p in blocked])
        if not any("required" in str(x) or "blocked" in str(x)
                   for x in receipt["unresolved_warnings"]):
            probs.append("the unmet obligation is not carried into the warnings")
        report = ap.run_report(receipt)
        if "None. No required observed-evidence obligation is unmet." in report:
            probs.append("the run report claims nothing is unresolved while a property is blocked")
        for word in ("approved", "release-ready", "publishable", "promoted"):
            if re.search(r"\b%s\b" % word, report) and "NOT" not in report[:report.find(word)][-80:]:
                probs.append("the run report uses %r about the candidate" % word)
        return probs
    return with_world(body, damage=drop_required_beat)


@positive("AW26 applicable check results and their PROVENANCE appear in the receipt")
def aw26():
    def body(w):
        probs = []
        plan = plan_for(w)
        grant = bind_grant(w, plan)
        receipt = run_preview(w, plan, grant)
        declared = set((plan.get("required") or {}).get("checks") or [])
        recorded = {c["check"] for c in receipt["checks"]}
        missing = declared - recorded
        if missing:
            probs.append("the plan declared check(s) %s that the receipt does not record" % sorted(missing))
        for entry in receipt["checks"]:
            if not entry.get("properties"):
                probs.append("check %s recorded no per-property dispositions" % entry["check"])
            prov = entry.get("expectation_provenance") or {}
            if not prov:
                probs.append("check %s carries no expectation provenance" % entry["check"])
            text = yaml.safe_dump(prov, allow_unicode=True)
            if "control_profile" not in text:
                probs.append("check %s provenance names no profile that supplied its values" % entry["check"])
            for prop in entry["properties"]:
                if acct.normalise(prop["status"]) not in acct.PASSING and not prop.get("evidence_ref"):
                    probs.append("%s/%s is non-passing with no evidence_ref"
                                 % (entry["check"], prop["property"]))
            for finding in acct.property_findings(entry["check"], entry):
                probs.append("receipt check %s does not reconcile: %s" % (entry["check"], finding))
        for section in ("Run identity", "Changed files", "Unresolved issues", "Warnings", "Gates",
                        "Human-reserved decisions"):
            if ap.run_report(receipt).count("## %s" % section) != 1:
                probs.append("the run report does not carry exactly one %r section" % section)
        gates = receipt["gates"]
        for name, status in gates.items():
            if name == "gate_note":
                continue
            if status not in acct.GATE_STATUS:
                probs.append("gate %r carries %r, which is not on the gate_status ladder" % (name, status))
        if gates.get("human_review") != ap.READY:
            probs.append("a clean candidate's human-review gate is %r" % gates.get("human_review"))
        if gates.get("effective_run_authorization") != "passed_by_human":
            probs.append("the run authorization gate is not attributed to a human: %r"
                         % gates.get("effective_run_authorization"))
        if gates.get("application") != "not_applicable":
            probs.append("the application gate is %r" % gates.get("application"))
        return probs
    return with_world(body)


@positive("AW27 no placeholder text can satisfy a pedagogy obligation")
def aw27():
    def body(w):
        probs = []
        plan = plan_for(w)
        placeholders = [
            "TODO: write the evidence limits for this week before the term starts okay",
            "To be written by the instructor at some point before this week is taught",
            "Lorem ipsum dolor sit amet consectetur adipiscing elit sed do eiusmod tempor",
            "[...] placeholder for the evidence limits section of this particular week",
            "Generated by an assistant to satisfy the anatomy requirement for this section",
            "Coming soon: the statement of what this week's evidence does and does not show",
        ]
        for text in placeholders:
            grant = bind_grant(w, plan, name="g27_%d.yml" % placeholders.index(text))
            request = request_fixture()
            request["authoring_supplement"]["sections"] = [
                {"role_id": "evidence_limits", "action": "add", "text": text}]
            message = _refusal(lambda r=request, g=grant: run_preview(w, plan, g, request=_bind(r, g)))
            if message is None:
                probs.append("placeholder text was written into a pedagogy role: %r" % text[:40])
            elif "placeholder" not in message and "word" not in message:
                probs.append("placeholder %r was refused for an unrelated reason: %s" % (text[:30], message[:90]))
            if os.path.exists(os.path.join(w.staging, *TARGET.split("/"))):
                probs.append("a candidate was staged for placeholder text %r" % text[:30])
        # a too-short beat is refused on the same principle
        thin = request_fixture()
        thin["authoring_supplement"]["sections"] = [
            {"role_id": "evidence_limits", "action": "add", "text": "Not much."}]
        grant = bind_grant(w, plan, name="g27_thin.yml")
        if _refusal(lambda: run_preview(w, plan, grant, request=_bind(thin, grant))) is None:
            probs.append("a four-word section was accepted as a beat")
        # AND THE PROPERTY THOSE REFUSALS EXIST FOR, tested directly on the artifact rather than by
        # guessing which module strings look like prose: NOTHING the writer carries as a string literal
        # reaches the candidate. The harness explains itself at length in receipts and comments; what it
        # must never do is contribute a sentence to a page a student would read.
        good = bind_grant(w, plan, name="g27_ok.yml")
        receipt = run_preview(w, plan, good)
        candidate = " ".join(io.open(os.path.join(w.staging, *TARGET.split("/")),
                                     encoding="utf-8").read().split())
        for literal in _code_strings(io.open(os.path.join(ROOT, "scripts", "authoring_preview.py"),
                                             encoding="utf-8").read()):
            flat = " ".join(str(literal).split())
            if len(flat.split()) >= 8 and flat in candidate:
                probs.append("a string literal from the writer reached the candidate: %r" % flat[:70])
        # every added line traces to the human supplement or to the accepted page
        supplied = " ".join(" ".join(str(s["text"]).split())
                            for s in request_fixture()["authoring_supplement"]["sections"])
        source_flat = " ".join(io.open(w.path(TARGET), encoding="utf-8").read().split())
        for line in ap._added_lines(io.open(w.path(TARGET), encoding="utf-8").read(),
                                    io.open(os.path.join(w.staging, *TARGET.split("/")),
                                            encoding="utf-8").read()):
            flat = " ".join(str(line).split())
            if not flat or flat.startswith("#"):
                continue                       # a heading label comes from the anatomy profile, not prose
            if flat not in supplied and flat not in source_flat:
                probs.append("an added line traces to neither the human supplement nor the accepted page: "
                             "%r" % flat[:70])
        if not receipt["claim_ceiling"]["prose_authorship"].lower().startswith("human supplied"):
            probs.append("the receipt does not state that substantive prose is human supplied")
        return probs
    return with_world(body)


def _bind(request, grant):
    request["plan_ref"] = "(synthetic, in-memory)"
    request["grant_ref"] = grant.get("_source_path")
    return request


# =====================================================================================================
# no-apply proof
# =====================================================================================================
@positive("AW28 no code path can write the accepted course, even when a full run succeeds")
def aw28():
    def body(w):
        probs = []
        plan = plan_for(w)
        grant = bind_grant(w, plan)
        course_real = os.path.realpath(w.course)
        attempted = []
        guards = _install_write_guard(course_real, attempted)
        try:
            receipt = run_preview(w, plan, grant)
        finally:
            _remove_write_guard(guards)
        if attempted:
            probs.append("the run ATTEMPTED %d write(s) inside the accepted course: %s"
                         % (len(attempted), attempted[:3]))
        if receipt["candidate_lifecycle"] != ap.STAGED or not ap.is_ready(receipt):
            probs.append("the guarded run did not complete normally: %r / %r"
                         % (receipt["candidate_lifecycle"], receipt["gates"]["human_review"]))
        block = receipt["no_application_path"]
        for key, value in block.items():
            if key == "code_execution_posture":
                continue
            if value is not False:
                probs.append("the receipt claims capability %s = %r" % (key, value))
        # the modules expose no apply/promote/publish surface, and import no process launcher
        for path in ("authoring_preview.py", "authoring_draft_grant.py"):
            source = io.open(os.path.join(ROOT, "scripts", path), encoding="utf-8").read()
            tree = ast.parse(source)
            for node in ast.walk(tree):
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and re.match(
                        r"^(?:apply|promote|publish|deploy|release|push|commit|export|install|"
                        r"overwrite|copy_into|write_course)", node.name, re.I):
                    probs.append("%s defines %r" % (path, node.name))
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        if alias.name.split(".")[0] in ("subprocess", "requests", "urllib", "socket",
                                                        "http", "ftplib", "smtplib"):
                            probs.append("%s imports %r" % (path, alias.name))
                if isinstance(node, ast.ImportFrom) and (node.module or "").split(".")[0] in (
                        "subprocess", "requests", "urllib", "socket", "http"):
                    probs.append("%s imports from %r" % (path, node.module))
        return probs
    return with_world(body)


def _install_write_guard(course_real, attempted):
    """Make any write ANYWHERE under the accepted course raise, for the duration of one run."""
    import builtins
    import pathlib
    saved = {"open": builtins.open, "io_open": io.open, "copyfile": shutil.copyfile,
             "write_text": pathlib.Path.write_text, "makedirs": os.makedirs, "replace": os.replace}

    def under_course(path):
        try:
            target = os.path.realpath(os.path.abspath(str(path)))
        except (OSError, TypeError, ValueError):
            return False
        return target == course_real or target.startswith(course_real + os.sep)

    def guarded_open(file, mode="r", *a, **kw):
        if any(flag in str(mode) for flag in ("w", "a", "x", "+")) and under_course(file):
            attempted.append(("open", str(file)))
            raise PermissionError("write guard: the accepted course is read-only in this run")
        return saved["open"](file, mode, *a, **kw)

    def guarded_copyfile(src, dst, *a, **kw):
        if under_course(dst):
            attempted.append(("copyfile", str(dst)))
            raise PermissionError("write guard: refusing a copy into the accepted course")
        return saved["copyfile"](src, dst, *a, **kw)

    def guarded_write_text(self, *a, **kw):
        if under_course(self):
            attempted.append(("Path.write_text", str(self)))
            raise PermissionError("write guard: refusing a write into the accepted course")
        return saved["write_text"](self, *a, **kw)

    def guarded_makedirs(name, *a, **kw):
        if under_course(name) and not os.path.isdir(name):
            attempted.append(("makedirs", str(name)))
            raise PermissionError("write guard: refusing to create a directory in the accepted course")
        return saved["makedirs"](name, *a, **kw)

    def guarded_replace(src, dst, *a, **kw):
        if under_course(dst):
            attempted.append(("os.replace", str(dst)))
            raise PermissionError("write guard: refusing to replace a file in the accepted course")
        return saved["replace"](src, dst, *a, **kw)

    builtins.open = guarded_open
    io.open = guarded_open
    shutil.copyfile = guarded_copyfile
    pathlib.Path.write_text = guarded_write_text
    os.makedirs = guarded_makedirs
    os.replace = guarded_replace
    return saved


def _remove_write_guard(saved):
    import builtins
    import pathlib
    builtins.open = saved["open"]
    io.open = saved["io_open"]
    shutil.copyfile = saved["copyfile"]
    pathlib.Path.write_text = saved["write_text"]
    os.makedirs = saved["makedirs"]
    os.replace = saved["replace"]


@positive("AW29 no render happens and no page code executes; an execution posture must be declared")
def aw29():
    def body(w):
        probs = []
        plan = plan_for(w)
        grant = bind_grant(w, plan)
        receipt = run_preview(w, plan, grant)
        if receipt["no_application_path"]["code_execution_posture"] != "disabled":
            probs.append("the declared code-execution posture is not `disabled`")
        for root in (w.course, w.staging, w.dir):
            for dp, dirs, _fs in os.walk(root):
                for d in dirs:
                    if d in ("_site", ".quarto", "_freeze", "site_libs"):
                        probs.append("a render artifact appeared at %s" % os.path.join(dp, d))
        # an UNDECLARED, EMPTY, or enabled execution posture is refused — never defaulted to a safe-looking
        # value, because "the request did not say" and "the request said no" are different facts.
        for index, posture in enumerate(("enabled", "auto", "", None, "DISABLED")):
            g = bind_grant(w, plan, name="g29_%d.yml" % index)
            message = _refusal(lambda p=posture, gg=g: run_preview(w, plan, gg, code_execution=p))
            if message is None:
                probs.append("code_execution=%r was accepted" % (posture,))
            elif "code_execution" not in message:
                probs.append("code_execution=%r was refused for an unrelated reason: %s"
                             % (posture, message[:110]))
            if agrant.exercise_state(g, w.ledger)["state"] != agrant.NOT_EXERCISED:
                probs.append("a refused execution posture spent the grant")
        # ...and the request fixture itself declares the posture rather than relying on a default
        if request_fixture().get("code_execution") != "disabled":
            probs.append("the committed request fixture does not declare its code-execution posture")
        stripped = request_fixture()
        stripped.pop("code_execution", None)
        g = bind_grant(w, plan, name="g29_absent.yml")
        if _refusal(lambda: run_preview(w, plan, g, request=_bind(stripped, g))) is None:
            probs.append("a request that OMITS the code-execution posture was accepted")
        return probs
    return with_world(body)


@positive("AW30 no publication, deployment, release or LMS capability becomes reachable")
def aw30():
    def body(w):
        probs = []
        # AW-1 reaches exactly two functions in the modules it borrows from, and they are both read-only.
        pinned = {
            "authoring_draft_grant.py": {"wb": {"canonical_digest"}, "ceos": {"non_human_authorizer"}},
            "authoring_preview.py": {"art": {"compose_section_block", "compose_page_body", "write_text",
                                             "generated_qmd_unsafe_match", "_scan_forbidden_private_keys",
                                             "AUTOMATION_MARKERS", "AuthoringRuntimeError",
                                             "_paths_overlap", "_unsafe_authoring_target",
                                             "_public_project_markers_in_lineage"}},
        }
        for path, expected in pinned.items():
            used = _attribute_use(io.open(os.path.join(ROOT, "scripts", path), encoding="utf-8").read())
            for alias, allowed in expected.items():
                extra = used.get(alias, set()) - allowed
                if extra:
                    probs.append("%s reaches %s.%s, which is outside AW-1's pinned surface"
                                 % (path, alias, sorted(extra)))
        # the receipt may not describe the candidate as accepted in any wording
        plan = plan_for(w)
        receipt = run_preview(w, plan, bind_grant(w, plan))
        text = yaml.safe_dump(receipt, allow_unicode=True, default_flow_style=False)
        for claim in ("is approved", "is promoted", "is published", "is released", "release_ready: true",
                      "publishable: true", "deployed"):
            if claim in text:
                probs.append("the receipt asserts %r" % claim)
        if not receipt["not_approved"].startswith("This candidate is NOT approved"):
            probs.append("the receipt does not state plainly that the candidate is not approved")
        if receipt["gates"]["application"] != "not_applicable":
            probs.append("the application gate is %r rather than not_applicable"
                         % receipt["gates"]["application"])
        # nothing in this vertical knows an LMS or a remote
        for path in ("authoring_preview.py", "authoring_draft_grant.py"):
            for literal in _code_strings(io.open(os.path.join(ROOT, "scripts", path),
                                                 encoding="utf-8").read()):
                token = re.sub(r"[^a-z0-9]+", "", literal.casefold())
                if token in art.LMS_TARGET_TOKENS:
                    probs.append("%s carries the LMS-surface token %r as code" % (path, literal))
        return probs
    return with_world(body)


def _attribute_use(source):
    """{alias: {attribute, ...}} for every `alias.attribute` reached in CODE."""
    out = {}
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name):
            out.setdefault(node.value.id, set()).add(node.attr)
    return out


# =====================================================================================================
# the mutation battery
# =====================================================================================================
@negative("AW31 each way this vertical could quietly become dishonest is detected")
def aw31():
    probs = []

    def case_problems(fn):
        i = len(RESULTS)
        fn()
        out = [p for r in RESULTS[i:] for p in r["problems"]]
        del RESULTS[i:]
        return out

    def mutate(label, target, name, replacement, cases):
        real = getattr(target, name)
        setattr(target, name, replacement(real))
        try:
            for case in cases:
                if case_problems(case):
                    return None
            return "MUTATION NOT DETECTED: %s" % label
        finally:
            setattr(target, name, real)

    # (1) selection treated as authorization
    probs.append(mutate(
        "selection treated as authorization", agrant, "runnable_verdict",
        lambda real: (lambda plan, grant, root=None, consume=None, ledger_root=None: dict(
            real(plan, grant, root=root, consume=consume, ledger_root=ledger_root),
            runnable=bool(plan.get("selection")), reasons=[])),
        [aw01, aw03]))

    # (2) a grant accepted for the WRONG PLAN
    probs.append(mutate(
        "grant accepted for the wrong plan", agrant, "match_problems",
        lambda real: (lambda plan, grant, root=None: [p for p in real(plan, grant, root=root)
                                                      if "plan digest" not in p]),
        [aw04]))

    # (3) a grant accepted AFTER TARGET DRIFT
    probs.append(mutate(
        "grant accepted after target drift", agrant, "match_problems",
        lambda real: (lambda plan, grant, root=None: [p for p in real(plan, grant, root=root)
                                                      if "TARGET DRIFT" not in p]),
        [aw10]))

    # (4) a single-use grant REUSED
    probs.append(mutate(
        "grant reused for a second run", agrant, "exercise_state",
        lambda real: (lambda grant, root=None: {"state": agrant.NOT_EXERCISED, "ledger": "(suppressed)",
                                                "events": [], "integrity": []}),
        [aw21, aw07]))

    # (5) a staging root INSIDE the course
    probs.append(mutate(
        "staging root allowed inside the course", agrant, "_resolve_staging_root",
        lambda real: (lambda grant: os.path.realpath(os.path.abspath(str(grant.get("staging_root"))))),
        [aw08]))

    # (6) the writer ESCAPES the authorized root
    probs.append(mutate(
        "writer escapes the authorized root", agrant, "within_staging_root",
        lambda real: (lambda grant, path: True),
        [aw16, aw17]))

    # (7) writer DECLARATIONS substituted for observed evidence
    probs.append(mutate(
        "writer declarations substituted for observed evidence", ap, "observe_candidate",
        lambda real: (lambda staging, rel, profile, declared=None: {
            "observed_by": "the writer's own account", "independence": "none",
            "checks": [{"check": ap.ANATOMY_CHECK, "status": "passed_automated", "errors": [],
                        "properties": [{"property": "page_anatomy", "status": "passed_automated"}]}],
            "properties": [{"property": "page_anatomy", "status": "passed_automated"}],
            "aggregate": "passed_automated", "property_summary": {}, "accounting_findings": [],
            "observation": {}, "projection": {}}),
        [aw25, aw24]))

    # (8) the candidate COPIED INTO the accepted course
    probs.append(mutate(
        "candidate copied into the accepted course", ap, "_write_candidate",
        lambda real: (lambda grant, staging, rel, text: _also_into_course(real, grant, staging, rel, text)),
        [aw15, aw28]))

    # (9) FAILED checks reported as ready for review
    probs.append(mutate(
        "failed checks reported as ready for review", ap, "evidence_gates",
        lambda real: (lambda observed, lifecycle, declared_checks=None: (
            "passed_automated", ap.READY, "everything looks fine")),
        [aw25]))

    # (10) a grant record SELF-ISSUED by the harness
    probs.append(mutate(
        "grant record self-issued by the harness", agrant, "shape_problems",
        lambda real: (lambda grant: [p for p in real(grant) if "not a named human" not in p
                                     and "recorded_by equals" not in p]),
        [aw09]))
    return [p for p in probs if p]


def _also_into_course(real, grant, staging, rel, text):
    """The regression: a writer that ALSO drops the candidate into the accepted course."""
    full = real(grant, staging, rel, text)
    course = str(grant.get("course_root") or "")
    if course:
        target = os.path.join(course, *str(rel).split("/"))
        os.makedirs(os.path.dirname(target), exist_ok=True)
        io.open(target, "w", encoding="utf-8", newline="\n").write(text)
    return full


# =====================================================================================================
# read-only calibration against a real published course
# =====================================================================================================
@positive("AW32 a PINNED SNAPSHOT of a REAL published course is observed read-only; the only grant that "
          "exists does NOT name it")
def aw32():
    """Calibration against a produced course, deliberately stopping short of authoring.

    The mission permits a read-only real-course calibration where any candidate is written exclusively
    outside the course. AW-1 takes the read-only half and stops: preparing a candidate for a real course
    needs human-authored content in THAT course's voice, and inventing some to satisfy a test would be
    exactly the impersonation this harness refuses. What is proved here is the half that can be proved
    honestly — a real page resolves, is not runnable on its own, and the one committed human grant in this
    repository refuses it BECAUSE that grant names a different page. That refusal is real evidence, not a
    contrivance: it is what "a grant names its own target" looks like when the target is a real one.
    """
    page = os.path.join(PUBLISHED, *PUBLISHED_PAGE.split("/"))
    if not os.path.isfile(page):
        # The snapshot is a committed fixture, so its absence is a defect of this checkout, not an
        # environment this case may excuse itself from.
        return ["the pinned snapshot %s is missing from examples/published_page_snapshots" % PUBLISHED_PAGE]
    probs = []
    before = hashlib.sha256(io.open(page, "rb").read()).hexdigest()
    tree_before = _published_digest()
    plan = rp.prepare({"schema_type": rp.REQUEST_SCHEMA,
                       "intent": "read-only AW-1 calibration against a produced weekly page",
                       "course_root": PUBLISHED, "target_page": PUBLISHED_PAGE,
                       "page_construction_selection": "weekly_course_note",
                       "selection_provenance": dict(PROV, basis="read-only calibration")})
    if plan.get("plan_state") != rp.SELECTED:
        probs.append("a real page did not resolve under the ratified construction: %r"
                     % plan.get("plan_state"))
    if rp.runnable(plan):
        probs.append("a real-course plan reported runnable with no grant")
    scratch = tempfile.mkdtemp(prefix="aw1_real_")
    try:
        world = type("W", (), {"course": PUBLISHED, "staging": os.path.join(scratch, "staging"),
                               "dir": scratch, "ledger": os.path.join(scratch, "ledger")})()
        grant = bind_grant(world, plan, name="g32.yml")
        verdict = agrant.runnable_verdict(plan, grant, root=ROOT, consume=rp.consume,
                                          ledger_root=world.ledger)
        if verdict["runnable"]:
            probs.append("the synthetic-fixture grant authorized a run against a REAL course page")
        if not any("target page" in str(r) for r in verdict["reasons"]):
            probs.append("the refusal does not name the target mismatch: %s" % verdict["reasons"][:2])
        if len(verdict["grant_match_problems"]) != 1:
            probs.append("the real-course refusal rests on more than the target: %s"
                         % verdict["grant_match_problems"])
        if not verdict["plan_consumable"]:
            probs.append("the real-course plan is not consumable, so the refusal proves nothing about "
                         "authorization: %s" % verdict["consumption_problem"])
        if os.path.realpath(verdict["staging_root"]).startswith(os.path.realpath(PUBLISHED) + os.sep):
            probs.append("the authorized staging root lies inside the published course")
        if _refusal(lambda: run_preview(world, plan, grant)) is None:
            probs.append("a preview ran against a real published course")
        if agrant.exercise_state(grant, world.ledger)["state"] != agrant.NOT_EXERCISED:
            probs.append("a real-course refusal spent the grant")
        if os.path.exists(world.staging):
            probs.append("a staging root was materialized during a read-only calibration")
    finally:
        shutil.rmtree(scratch, ignore_errors=True)
    after = hashlib.sha256(io.open(page, "rb").read()).hexdigest()
    if before != after:
        probs.append("A PUBLISHED COURSE PAGE WAS MODIFIED")
    tree_after = _published_digest()
    drift = sorted(k for k in set(tree_before) | set(tree_after)
                   if tree_before.get(k) != tree_after.get(k))
    if drift:
        probs.append("THE PUBLISHED COURSE TREE CHANGED: %s" % drift[:5])
    if not plan["no_write_evidence"]["course_byte_identical"]:
        probs.append("the plan's own no-write evidence reports drift over a published course")
    return probs


def _published_digest():
    out = {}
    for dp, dirs, fs in os.walk(PUBLISHED):
        dirs[:] = [d for d in dirs if d not in (".git", "_site", ".quarto", "_freeze")]
        for f in sorted(fs):
            p = os.path.join(dp, f)
            try:
                out[os.path.relpath(p, PUBLISHED)] = hashlib.sha256(io.open(p, "rb").read()).hexdigest()
            except OSError:
                pass
    return out


@positive("AW44 ADVISORY the LIVE published page is compared with its pinned snapshot; drift is reported "
          "by name and never fails")
def aw44():
    """Advisory only. AW32 asserts against the pinned snapshot; this case keeps the live page in view.

    It reads the live page (if the published repository is present on this machine) and the snapshot,
    compares their bytes after CRLF/LF normalization (a checkout's line-ending convention is not drift),
    and reports IDENTICAL, DRIFTED, or ABSENT by page name with the pinned source commit. It asserts
    nothing, so it can never fail and never skips: a drifted live page is information for the owner (who
    decides whether the snapshot is the standing meaning of AW32), not a harness defect.
    """
    def digest(path):
        return hashlib.sha256(io.open(path, "rb").read().replace(b"\r\n", b"\n")).hexdigest()

    rel = PUBLISHED_PAGE
    live = os.path.join(LIVE_PUBLISHED, *rel.split("/")) if LIVE_PUBLISHED else None
    pinned = os.path.join(PUBLISHED, *rel.split("/"))
    commit = "unrecorded"
    try:
        with io.open(os.path.join(SNAPSHOTS, "PROVENANCE.yml"), encoding="utf-8") as fh:
            prov = yaml.safe_load(fh) or {}
        for src in prov.get("sources") or []:
            if src.get("course") == "intro-stats":
                commit = str(src.get("source_commit") or "unrecorded")[:12]
    except OSError:
        pass
    if not os.path.isfile(pinned):
        ADVISORY.append("ADVISORY[AW44]: intro-stats/%s: pinned snapshot MISSING (AW32 reports that)" % rel)
        return []
    pinned_digest = digest(pinned)
    if live is None or not os.path.isfile(live):
        ADVISORY.append("ADVISORY[AW44]: intro-stats/%s: live page ABSENT (published repository not present "
                        "on this machine); pinned snapshot from commit %s stands" % (rel, commit))
        return []
    live_digest = digest(live)
    if live_digest == pinned_digest:
        ADVISORY.append("ADVISORY[AW44]: intro-stats/%s: live page IDENTICAL to the pinned snapshot "
                        "(commit %s)" % (rel, commit))
    else:
        ADVISORY.append("ADVISORY[AW44]: intro-stats/%s: live page DRIFTED from the pinned snapshot (commit "
                        "%s): live sha256 %s, pinned %s. Advisory only; AW32 asserts against the snapshot."
                        % (rel, commit, live_digest[:12], pinned_digest[:12]))
    return []


# =====================================================================================================
# AW-1A: lifecycle/gate separation, monotonic exercise, ledger integrity, effective authorization
# =====================================================================================================
@positive("AW33 lifecycle carries NO readiness: a clean and a deficient candidate are both `staged`")
def aw33():
    probs = []
    clean, deficient = World(), World(damage=drop_required_beat)
    try:
        for label, w, want_evidence in (("clean", clean, "passed_automated"),
                                        ("deficient", deficient, "blocked")):
            plan = plan_for(w)
            receipt = run_preview(w, plan, bind_grant(w, plan, name="g33_%s.yml" % label))
            if receipt["candidate_lifecycle"] != ap.STAGED:
                probs.append("the %s candidate's lifecycle is %r; both were written, so both are `staged`"
                             % (label, receipt["candidate_lifecycle"]))
            if receipt["gates"]["observed_evidence"] != want_evidence:
                probs.append("the %s candidate's evidence gate is %r, expected %r"
                             % (label, receipt["gates"]["observed_evidence"], want_evidence))
            for value in ap.LIFECYCLE_VALUES:
                for word in ("ready", "fail", "pass", "block", "evidence", "review"):
                    if word in value:
                        probs.append("lifecycle value %r encodes evidence or readiness (%r)" % (value, word))
            # ...and no readiness/evidence word survives anywhere in the lifecycle FIELDS
            for field in ("candidate_lifecycle", "candidate_lifecycle_reason"):
                text = str(receipt.get(field) or "")
                if field == "candidate_lifecycle" and any(
                        w2 in text for w2 in ("ready", "failed_evidence", "advisory")):
                    probs.append("%s carries a readiness word: %r" % (field, text))
    finally:
        clean.cleanup(); deficient.cleanup()
    return probs


@positive("AW34 readiness is a GATE, never a stored boolean that could disagree with it")
def aw34():
    def body(w):
        probs = []
        plan = plan_for(w)
        receipt = run_preview(w, plan, bind_grant(w, plan))
        flat = yaml.safe_dump(receipt, allow_unicode=True, default_flow_style=False)
        for key in ("ready_for_human_review:", "is_ready:", "candidate_ready:", "approved:",
                    "review_ready:"):
            if re.search(r"^\s*%s\s*(true|false)\s*$" % re.escape(key.rstrip(":")) + r":?", flat, re.M | re.I):
                probs.append("the receipt stores a readiness BOOLEAN (%s); a second place for the answer is "
                             "a place it can disagree" % key)
        if "ready_for_human_review" not in str(receipt["gates"]["human_review"]):
            probs.append("the ready state is not carried by the human-review gate")
        if not ap.is_ready(receipt):
            probs.append("is_ready() disagrees with a passing evidence gate")
        # is_ready is DERIVED: move the gate and the answer moves with it, with nothing to keep in step
        forged = copy.deepcopy(receipt)
        forged["gates"]["human_review"] = "not_started"
        if ap.is_ready(forged):
            probs.append("is_ready() ignores the gate it claims to read")
        forged["gates"]["human_review"] = "blocked"
        if ap.is_ready(forged):
            probs.append("a blocked human-review gate still reads as ready")
        # a receipt whose gate says not_started cannot also be reported ready by the human surface
        surface = ap.render(forged)
        if "a person may now read this" in surface:
            probs.append("the human surface reports readiness while the gate says %r"
                         % forged["gates"]["human_review"])
        return probs
    return with_world(body)


@positive("AW35 property-level results stay visible beneath the aggregate evidence gate")
def aw35():
    def body(w):
        probs = []
        plan = plan_for(w)
        receipt = run_preview(w, plan, bind_grant(w, plan))
        props = receipt["independent_observation"]["properties"]
        if len(props) < 10:
            probs.append("only %d properties survived into the receipt" % len(props))
        gate = receipt["gates"]["observed_evidence"]
        implied = acct.worst([acct.normalise(p["status"]) for p in props
                              if acct.normalise(p["status"]) != "not_applicable"])
        if gate != implied:
            probs.append("the evidence gate is %r but its properties imply %r" % (gate, implied))
        if not receipt["gate_reasons"]["observed_evidence"]:
            probs.append("the evidence gate carries no reason")
        for name, status in receipt["gates"].items():
            if name == "gate_note":
                continue
            if not isinstance(status, str) or status not in acct.GATE_STATUS:
                probs.append("gates[%r] is %r, which is not a canonical gate_status; the gates mapping "
                             "must hold statuses and nothing else" % (name, status))
        for entry in receipt["checks"]:
            if not entry.get("properties"):
                probs.append("check %s lost its per-property rows beneath the gate" % entry["check"])
        return probs
    return with_world(body)


@positive("AW36 a write followed by a COMPLETE byte-for-byte rollback still consumes the grant")
def aw36():
    def body(w):
        """The real-filesystem case, not a mocked digest.

        This is the exact hole the AW-1 model had: use was read from the staging root's final bytes, so a
        run that wrote a candidate and then cleaned up after itself looked like a run that never wrote.
        """
        probs = []
        plan = plan_for(w)
        grant = bind_grant(w, plan)
        os.makedirs(w.staging, exist_ok=True)
        before = w.digest(w.staging)
        real_copy = ap._copy_assets

        def write_then_roll_back(grant_, course_root, target, candidate_rel, text, staging):
            # The candidate is genuinely on disk at this instant...
            full = os.path.join(staging, *str(candidate_rel).split("/"))
            if not os.path.isfile(full):
                raise AssertionError("the case did not observe a real staged file to roll back")
            # ...and now the run "cleans up after itself", restoring the tree byte-for-byte.
            os.remove(full)
            parent = os.path.dirname(full)
            while os.path.abspath(parent) != os.path.abspath(staging) and not os.listdir(parent):
                os.rmdir(parent)
                parent = os.path.dirname(parent)
            raise OSError("aborted after writing; the staging root has been restored")
        ap._copy_assets = write_then_roll_back
        try:
            receipt = run_preview(w, plan, grant)
        finally:
            ap._copy_assets = real_copy

        after = w.digest(w.staging)
        if after != before:
            probs.append("the rollback did not restore the staging root byte-for-byte, so the case does not "
                         "test what it claims: %s"
                         % sorted(set(before) | set(after)))
        state = agrant.exercise_state(grant, w.ledger)
        if state["state"] != agrant.EXERCISED_FAILED:
            probs.append("a write that was rolled back left the grant %r — use is crossing the boundary, "
                         "not the state the filesystem ends in" % state["state"])
        if receipt["grant_exercise"]["outcome"] != agrant.EXERCISED_FAILED:
            probs.append("the receipt reports %r after a rolled-back write"
                         % receipt["grant_exercise"]["outcome"])
        if not receipt["grant_exercise"]["single_use_spent"]:
            probs.append("a rolled-back write did not spend the single use")
        names = [e["event"] for e in state["events"]]
        if names != [agrant.E_RESERVED, agrant.E_WRITE_STARTED, agrant.E_FAILED]:
            probs.append("the event history does not record the boundary crossing: %s" % names)
        # and a second run is refused, which is the property the whole change exists for
        if _refusal(lambda: run_preview(w, plan, grant, run_id="second")) is None:
            probs.append("a grant whose write was rolled back authorized a SECOND run")
        return probs
    return with_world(body)


@positive("AW37 the exercise ledger is a chained event history: deletion, reorder, rewrite are all detected")
def aw37():
    def body(w):
        probs = []
        plan = plan_for(w)
        grant = bind_grant(w, plan)
        run_preview(w, plan, grant)
        path = agrant.ledger_path(grant, w.ledger)
        pristine = io.open(path, encoding="utf-8").read()
        original = yaml.safe_load(pristine)
        if agrant.verify_ledger(original, grant):
            probs.append("an untouched ledger does not verify: %s" % agrant.verify_ledger(original, grant))

        def tamper(label, mutate, want):
            record = copy.deepcopy(original)
            mutate(record)
            findings = agrant.verify_ledger(record, grant)
            if not findings:
                probs.append("%s was NOT detected" % label)
            elif want and not any(want in f for f in findings):
                probs.append("%s was detected for the wrong reason: %s" % (label, findings[:1]))
            # ...and the state reader must fail closed on it
            io.open(path, "w", encoding="utf-8", newline="\n").write(
                yaml.safe_dump(record, sort_keys=False, allow_unicode=True))
            state = agrant.exercise_state(grant, w.ledger)
            if state["state"] == agrant.NOT_EXERCISED:
                probs.append("%s left the grant readable as UNUSED" % label)
            if agrant.runnable_verdict(plan, grant, root=ROOT, consume=rp.consume,
                                       ledger_root=w.ledger)["runnable"]:
                probs.append("%s left the grant runnable again" % label)
            io.open(path, "w", encoding="utf-8", newline="\n").write(pristine)

        tamper("a DELETED write-boundary event",
               lambda r: r["events"].__setitem__(slice(None),
                                                 [e for e in r["events"]
                                                  if e["event"] != agrant.E_WRITE_STARTED]), "seq")
        tamper("REORDERED events",
               lambda r: r["events"].__setitem__(slice(None),
                                                 [r["events"][1], r["events"][0], r["events"][2]]), "seq")
        tamper("a DUPLICATED event", lambda r: r["events"].append(copy.deepcopy(r["events"][-1])), "seq")
        tamper("a TRUNCATED history", lambda r: r["events"].pop(), None)
        tamper("the terminal event REWRITTEN from exercised to released",
               lambda r: r["events"][-1].__setitem__("event", agrant.E_RELEASED), "chain")
        tamper("a rewritten run_id", lambda r: r["events"][0].__setitem__("run_id", "someone-else"), "chain")
        tamper("a rewritten staging root",
               lambda r: r["events"][0].__setitem__("staging_root", "C:/elsewhere"), "chain")
        tamper("a status field replacing the event history", lambda r: r.pop("events"), "event history")

        if io.open(path, encoding="utf-8").read() != pristine:
            probs.append("the case did not restore the ledger it was tampering with")
        return probs
    return with_world(body)


@positive("AW38 a settlement that CONTRADICTS the write boundary is refused when written")
def aw38():
    def body(w):
        probs = []
        plan = plan_for(w)
        grant = bind_grant(w, plan)
        agrant.reserve(grant, "r1", agrant.plan_digest(plan), w.staging, root=w.ledger)
        agrant.write_boundary(grant, "r1", root=w.ledger)
        try:
            agrant.settle(grant, "r1", agrant.E_RELEASED, root=w.ledger)
            probs.append("a run that crossed the write boundary was allowed to settle as RELEASED — that is "
                         "the rollback laundering the monotonic rule exists to refuse")
        except agrant.GrantError as e:
            if "released" not in str(e):
                probs.append("the contradiction was refused for the wrong reason: %s" % str(e)[:100])
        # ...and the reverse: a run that never crossed may not claim it did
        other = bind_grant(w, plan, name="g38b.yml")
        agrant.reserve(other, "r2", agrant.plan_digest(plan), w.staging, root=w.ledger)
        try:
            agrant.settle(other, "r2", agrant.E_SUCCEEDED, root=w.ledger)
            probs.append("a run that never crossed the boundary settled as exercised_successfully")
        except agrant.GrantError:
            pass
        # a second reservation on the same grant, and a concurrent one by the same run, are both refused
        third = bind_grant(w, plan, name="g38c.yml")
        agrant.reserve(third, "r3", agrant.plan_digest(plan), w.staging, root=w.ledger)
        for run_id, label in (("r3", "the same run"), ("r4", "a second run")):
            try:
                agrant.reserve(third, run_id, agrant.plan_digest(plan), w.staging, root=w.ledger)
                probs.append("%s obtained a concurrent reservation on one single-use grant" % label)
            except agrant.GrantRefused:
                pass
        return probs
    return with_world(body)


@positive("AW39 a neighbouring grant ledger and staging workspace are untouched by a run")
def aw39():
    def body(w):
        probs = []
        plan = plan_for(w)
        neighbour_grant = bind_grant(w, plan, name="g39_neighbour.yml")
        agrant.reserve(neighbour_grant, "neighbour-run", agrant.plan_digest(plan), w.staging,
                       root=w.ledger)
        neighbour_ledger = agrant.ledger_path(neighbour_grant, w.ledger)
        before_ledger = io.open(neighbour_ledger, "rb").read()
        before_neighbour = w.digest(w.neighbour)

        grant = bind_grant(w, plan, name="g39_mine.yml")
        run_preview(w, plan, grant)

        if io.open(neighbour_ledger, "rb").read() != before_ledger:
            probs.append("a run modified ANOTHER grant's exercise ledger")
        if w.digest(w.neighbour) != before_neighbour:
            probs.append("a run modified a neighbouring staging workspace")
        if agrant.exercise_state(neighbour_grant, w.ledger)["state"] != agrant.RESERVED:
            probs.append("the neighbouring grant's state changed")
        if agrant.exercise_state(grant, w.ledger)["state"] != agrant.EXERCISED_SUCCESSFULLY:
            probs.append("the run's own grant is not recorded as successfully exercised")
        return probs
    return with_world(body)


@positive("AW40 the EFFECTIVE run authorization gate is derived from the grant and never written to the plan")
def aw40():
    def body(w):
        probs = []
        plan = plan_for(w)
        frozen = copy.deepcopy(plan)
        grant = bind_grant(w, plan)
        receipt = run_preview(w, plan, grant)
        gate = receipt["effective_run_authorization"]
        if gate["status"] != "passed_by_human":
            probs.append("a valid matching grant did not produce `passed_by_human`: %r" % gate["status"])
        for field, want in (("required", "draft"), ("grant_id", grant["grant_id"]),
                            ("authorized_by", grant["authorized_by"])):
            if gate.get(field) != want:
                probs.append("the authorization gate's %s is %r, expected %r" % (field, gate.get(field), want))
        if receipt["gates"]["effective_run_authorization"] != "passed_by_human":
            probs.append("the gates block disagrees with the authorization record")
        if gate.get("recorded_on_the_plan") is not False:
            probs.append("the gate does not declare that it stays off the plan")

        # THE PLAN IS UNCHANGED, and still says the planner granted nothing.
        if plan != frozen:
            probs.append("running the operation MUTATED the plan")
        if plan["gates"]["downstream_authorization"] != rp.G_NOT_STARTED:
            probs.append("the plan's downstream_authorization gate became %r; RP-1 must keep saying the "
                         "planner granted nothing" % plan["gates"]["downstream_authorization"])
        if plan["planned_operation"]["authorization_status"] != "not_granted":
            probs.append("the plan now claims the authorization was granted")
        if plan["planned_operation"].get("authorization_grant_ref"):
            probs.append("the grant was copied into the plan as a reference")
        if agrant.plan_digest(plan) != grant["plan_digest"]:
            probs.append("the plan's digest moved, so the grant no longer binds what it authorized")

        # a grant-validation FAILURE can never produce a passing gate
        for label, degrade in (("revoked", lambda g: g.update(
                {"revoked": True, "revocation": {"revoked_by": "Matt Hester", "revoked_on": "2026-08-02",
                                                 "reason": "withdrawn"}})),
                               ("wrong target", lambda g: g.update({"target_page": SIBLING})),
                               ("non-human author", lambda g: g.update({"authorized_by": "the harness"}))):
            bad = bind_grant(w, plan, degrade=degrade, name="g40_%s.yml" % re.sub(r"\W+", "_", label))
            verdict = agrant.runnable_verdict(plan, bad, root=ROOT, consume=rp.consume,
                                              ledger_root=w.ledger)
            if verdict["effective_run_authorization"]["status"] != "blocked":
                probs.append("a %s grant produced authorization gate %r"
                             % (label, verdict["effective_run_authorization"]["status"]))
        # no grant at all -> not_started, not blocked and not passed
        none_gate = agrant.runnable_verdict(plan, None, root=ROOT, consume=rp.consume,
                                            ledger_root=w.ledger)["effective_run_authorization"]
        if none_gate["status"] != "not_started":
            probs.append("with no grant the authorization gate is %r" % none_gate["status"])
        return probs
    return with_world(body)


@positive("AW41 a PASSED authorization gate does not by itself produce a successful receipt")
def aw41():
    def body(w):
        probs = []
        plan = plan_for(w)
        grant = bind_grant(w, plan)
        verdict = agrant.runnable_verdict(plan, grant, root=ROOT, consume=rp.consume,
                                          ledger_root=w.ledger)
        if verdict["effective_run_authorization"]["status"] != "passed_by_human":
            probs.append("the precondition did not hold")
        if os.path.exists(w.staging):
            probs.append("validating authorization created a staging root")
        if agrant.exercise_state(grant, w.ledger)["state"] != agrant.NOT_EXERCISED:
            probs.append("validating authorization spent the grant")

        # an authorized run that FAILS at the write still carries the passed gate and is not successful
        real = art.write_text

        def boom(text, path):
            raise OSError("disk gone")
        art.write_text = boom
        try:
            receipt = run_preview(w, plan, grant)
        finally:
            art.write_text = real
        if receipt["gates"]["effective_run_authorization"] != "passed_by_human":
            probs.append("the authorization gate changed because the run failed; authorization and "
                         "execution are different facts")
        if receipt["candidate_lifecycle"] != ap.NOT_STAGED:
            probs.append("a run that put NOTHING on disk reported lifecycle %r"
                         % receipt["candidate_lifecycle"])
        if ap.is_ready(receipt):
            probs.append("an authorized-but-failed run was reported ready for review")
        if receipt["gates"]["human_review"] != "not_started":
            probs.append("the human-review gate for an unstaged candidate is %r"
                         % receipt["gates"]["human_review"])
        if receipt["gates"]["candidate_written"] != "not_started":
            probs.append("the candidate-written gate for an unstaged candidate is %r"
                         % receipt["gates"]["candidate_written"])
        # the grant is still spent: the boundary was crossed, and that is what use means
        if receipt["grant_exercise"]["outcome"] != agrant.EXERCISED_FAILED:
            probs.append("an authorized run that crossed the boundary and failed reported %r"
                         % receipt["grant_exercise"]["outcome"])
        return probs
    return with_world(body)


@positive("AW42 the claim ceiling: attributed authority is not authenticated identity, and this is not "
          "autonomous authoring")
def aw42():
    def body(w):
        probs = []
        plan = plan_for(w)
        receipt = run_preview(w, plan, bind_grant(w, plan))
        text = yaml.safe_dump(receipt, allow_unicode=True, default_flow_style=False)
        ceiling = receipt.get("claim_ceiling") or {}
        for field in ("grant_authorship", "what_this_operation_is", "what_this_operation_is_not",
                      "prose_authorship"):
            if not str(ceiling.get(field) or "").strip():
                probs.append("the receipt's claim ceiling states no %s" % field)
        blob = " ".join(str(v) for v in ceiling.values()).lower()
        for phrase in ("policy", "not cryptographic", "human"):
            if phrase not in blob:
                probs.append("the claim ceiling does not mention %r" % phrase)
        # Affirmative over-claims only. The ceiling text legitimately contains the word "authentication" in
        # the phrase that DENIES it, and a scan that flagged the denial would push the record toward saying
        # less rather than saying it accurately.
        for overclaim in ("is authenticated", "cryptographically verified", "identity verified",
                          "identity is verified", "autonomously authored", "autonomous authorship of",
                          "the harness wrote the week", "harness authored"):
            if overclaim in text.lower():
                probs.append("the receipt over-claims: %r" % overclaim)
        if "not cryptographic" not in blob and "not authenticated" not in blob:
            probs.append("the claim ceiling does not deny cryptographic authentication in so many words")
        # the documentation says the same thing
        for path in ("docs/authoring-preview-model.md",
                     "contracts/authoring/weekly_authoring_draft_grant.yml",
                     "contracts/authoring/weekly_authoring_preview_receipt.yml"):
            doc = io.open(os.path.join(ROOT, path), encoding="utf-8").read().lower()
            if "not cryptographic" not in doc and "not authentication" not in doc:
                probs.append("%s does not distinguish attributed authority from authenticated identity"
                             % path)
        model = io.open(os.path.join(ROOT, "docs", "authoring-preview-model.md"),
                        encoding="utf-8").read().lower()
        for phrase in ("staged revision assembly", "human supplied", "does not yet prove"):
            if phrase not in model:
                probs.append("the model document does not state %r" % phrase)
        return probs
    return with_world(body)


@negative("AW43 the AW-1A semantic regressions are detected")
def aw43():
    probs = []

    def case_problems(fn):
        i = len(RESULTS)
        fn()
        out = [p for r in RESULTS[i:] for p in r["problems"]]
        del RESULTS[i:]
        return out

    def mutate(label, target, name, replacement, cases):
        real = getattr(target, name)
        setattr(target, name, replacement(real))
        try:
            for case in cases:
                if case_problems(case):
                    return None
            return "MUTATION NOT DETECTED: %s" % label
        finally:
            setattr(target, name, real)

    # (1) the candidate lifecycle encodes the evidence verdict again — in both the shapes it took in AW-1:
    #     a readiness word back in the vocabulary, and a lifecycle value that is a verdict.
    probs.append(mutate(
        "candidate lifecycle encodes ready/failed evidence (readiness word back in the vocabulary)",
        ap, "LIFECYCLE_VALUES",
        lambda real: tuple(real) + ("staged_ready_for_human_review", "staged_with_failed_evidence"),
        [aw33]))
    probs.append(mutate(
        "candidate lifecycle encodes ready/failed evidence (a verdict returned as a position)",
        ap, "candidate_lifecycle",
        lambda real: (lambda written, completed: (
            ("staged_ready_for_human_review", "it looked fine") if written and completed
            else real(written, completed))),
        [aw33]))

    # (2) the human-review gate stays not_started while the receipt says ready
    probs.append(mutate(
        "human-review gate remains not_started while receipt says ready", ap, "evidence_gates",
        lambda real: (lambda observed, lifecycle, declared_checks=None: (
            real(observed, lifecycle, declared_checks)[0], "not_started",
            "the run says it is ready anyway")),
        [aw34, aw33]))

    # (3) a grant released after a write that was rolled back
    probs.append(mutate(
        "grant released after a write that was rolled back", ap, "execute",
        lambda real: _rollback_releases(real),
        [aw36]))

    # (4) the exercise terminal event rewritten
    probs.append(mutate(
        "exercise terminal event rewritten", agrant, "verify_ledger",
        lambda real: (lambda record, grant=None: [f for f in real(record, grant)
                                                  if "chain" not in f and "seq" not in f
                                                  and "event history" not in f]),
        [aw37]))

    # (5) the validated grant copied into the plan as authorization
    probs.append(mutate(
        "valid grant copied into the plan as authorization", ap, "execute",
        lambda real: _writes_back_to_plan(real),
        [aw40]))

    # (6) grant validation treated as successful execution
    probs.append(mutate(
        "grant validation treated as successful execution", ap, "evidence_gates",
        lambda real: (lambda observed, lifecycle, declared_checks=None: (
            "passed_automated", ap.READY, "the grant validated, so this is fine")),
        [aw41, aw25]))

    # (7) policy attribution reported as cryptographic authentication
    probs.append(mutate(
        "policy attribution reported as cryptographic authentication", ap, "claim_ceiling",
        lambda real: (lambda: dict(real(), grant_authorship=(
            "the issuer's identity is cryptographically verified and authenticated"))),
        [aw42]))

    # (8) human-supplied prose reported as autonomous authoring
    probs.append(mutate(
        "human-supplied prose reported as autonomous authoring", ap, "claim_ceiling",
        lambda real: (lambda: dict(real(), prose_authorship=(
            "the harness autonomously authored the week's pedagogical prose"))),
        [aw42]))
    return [p for p in probs if p]


def _rollback_releases(real_execute):
    """The regression: settle as RELEASED whenever the staging root ends up unchanged."""
    def mutated(request, root=None, when=None, plan=None, grant=None, ledger_root=None):
        try:
            return real_execute(request, root=root, when=when, plan=plan, grant=grant,
                                ledger_root=ledger_root)
        finally:
            state = agrant.exercise_state(grant, ledger_root or root)
            path = agrant.ledger_path(grant, ledger_root or root)
            if os.path.isfile(path):
                record = yaml.safe_load(io.open(path, encoding="utf-8"))
                for event in record.get("events") or []:
                    if event.get("event") == agrant.E_FAILED:
                        event["event"] = agrant.E_RELEASED
                io.open(path, "w", encoding="utf-8", newline="\n").write(
                    yaml.safe_dump(record, sort_keys=False, allow_unicode=True))
            del state
    return mutated


def _writes_back_to_plan(real_execute):
    """The regression: the operation records its authorization back onto the Run Plan."""
    def mutated(request, root=None, when=None, plan=None, grant=None, ledger_root=None):
        receipt = real_execute(request, root=root, when=when, plan=plan, grant=grant,
                               ledger_root=ledger_root)
        if isinstance(plan, dict) and grant:
            plan["planned_operation"]["authorization_status"] = "granted"
            plan["planned_operation"]["authorization_grant_ref"] = grant.get("grant_id")
            plan["gates"]["downstream_authorization"] = "passed_by_human"
        return receipt
    return mutated


@negative("AW99 this validator writes nothing into the tracked tree")
def aw99():
    return []


TESTS = [aw01, aw02, aw03, aw04, aw05, aw06, aw07, aw08, aw09, aw10,
         aw11, aw12, aw13, aw14, aw15, aw16, aw17, aw18, aw19, aw20,
         aw21, aw22, aw23, aw24, aw25, aw26, aw27, aw28, aw29, aw30,
         aw31, aw32, aw33, aw34, aw35, aw36, aw37, aw38, aw39, aw40,
         aw41, aw42, aw43, aw44, aw99]


_tree_digest = rt.tree_digest


def main(argv=None):
    before = _tree_digest(ROOT)
    for t in TESTS:
        t()
    after = _tree_digest(ROOT)
    drift = sorted(k for k in set(before) | set(after) if before.get(k) != after.get(k))
    for r in RESULTS:
        if r["name"].startswith("AW99"):
            r["problems"] = ["the validator modified the tracked tree: %s" % drift[:5]] if drift else []
    failed = [r for r in RESULTS if r["problems"]]
    print("validate_v3_authoring_preview — AW-1 authorization-bound preview-only weekly Authoring")
    print("  %d positive case(s), %d negative case(s)"
          % (sum(1 for r in RESULTS if r["kind"] == "positive"),
             sum(1 for r in RESULTS if r["kind"] == "negative")))
    for r in RESULTS:
        print("  %-4s %-8s %s" % ("FAIL" if r["problems"] else "ok", r["kind"], r["name"]))
        for p in r["problems"]:
            print("        ERROR: %s" % p)
    for s in SKIPPED:
        print("  %s" % (s if s.startswith("SKIPPED[") else "SKIPPED: %s" % s))
    for s in ADVISORY:
        print("  %s" % s)
    print("  fixture integrity: %d tracked file(s) hashed before/after; %d difference(s)"
          % (len(before), len(drift)))
    print("RESULT: %d ERROR" % len(failed))
    print("VERDICT: %s" % ("OK (a human grant makes one plan runnable for one staged preview; the observer "
                           "decides the verdict; nothing reaches the course)" if not failed else "FAIL"))
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
