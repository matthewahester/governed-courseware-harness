#!/usr/bin/env python3
"""validate_v3_reinspection — superseded-plan classification and the reinspection seam.

Two layers of coverage, deliberately kept apart.

SYNTHETIC-FIRST, and self-contained. The end-to-end cases copy the tracked tree into a UNIQUE scratch
directory (allocated off the synced tree through `_validator_runtime`, so two concurrent runs cannot
collide), revise a governing control THERE,
and drive a real supersession and a real reinspection over the committed synthetic course family. Nothing
in the real repository is written, and no case depends on durable `_state/`, so a cold export of the
committed tree exercises the whole seam.

REAL-CASE, and skipped rather than faked when absent. `_state/` is gitignored, so the two real historical
operations — the Integral Transforms review and the first Curriculum Sweep — exist on a working machine and
not in a cold export. Those cases run against COPIES of that durable state when it is present and are
SKIPPED with their reason when it is not. A validator that quietly passed because its input was missing
would be asserting exactly nothing.

A test returns a LIST OF PROBLEM STRINGS; empty (or None) is a pass. A negative passes when the guarded
operation fails closed. The suite hashes the tracked tree before and after every case, hashes the real
durable workspaces it replays, and hashes every real course artifact it reads — because "we intended not
to write" and "we did not write" are different claims and only the second is evidence.
"""
import copy
import functools
import os
import shutil
import sys
import tempfile

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import _validator_runtime as rt  # noqa: E402  (the shared validator scaffolding)
import polish_curriculum_sweep as cs  # noqa: E402
import polish_closure as pc  # noqa: E402
import polish_format_consistency as fc  # noqa: E402
import polish_reinspect as rx  # noqa: E402
import polish_resolver as pr  # noqa: E402
import polish_supersession as sup  # noqa: E402
import polish_workbench as wb  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

RESULTS = []
SKIPPED = []

SKIP_DIRS = rt.POLISH_SKIP_DIRS

# The two real historical operations this seam exists for. Present on a working machine, absent from a
# cold export of the committed tree.
ITX_RUN = os.path.join(ROOT, "_state", "polish", "integral_transforms_format_consistency_01")
SWEEP_RUN = os.path.join(ROOT, "_state", "polish", "sweep_portfolio_shell_health_01")
# The course tree the real ITX workspace's operation spec inspects: the same expression r04 computes, and
# the spec's relative `../courses/...` root as the reader joins it onto ROOT. A sibling of the repository,
# so present on the Teaching tree and absent since the 2026-09-11 move to local disk. R20, R21 and R23
# open that operation, which re-validates the spec and reads this tree; they test it first (2026-09-17).
ITX_COURSE = os.path.join(os.path.dirname(ROOT), "courses", "integral-transforms-build-2026-07-10")

GOVERNING_CONTROL = "policy:polish_format_consistency"
CONTROL_PATH = os.path.join("controls", "policy", "polish_format_consistency.yml")

# The committed synthetic course family the end-to-end cases drive. It is a real operation spec over a
# real (synthetic) course, so the seam is exercised by the ordinary adapter rather than by a stub.
SYNTH_SPEC = "examples/format_consistency/synthetic_family_b/format_consistency_operation.yml"
# The one committed course family whose profile leaves a decision OPEN, so a recorded human
# answer exists to carry. Its course tree is a sibling of the repository.
ITX_SPEC = "examples/format_consistency/itx_page_anatomy/format_consistency_operation.yml"
ITX_PROFILE_PATH = os.path.join(
    "template_profiles", "course_family_page_anatomy.reading_guide_unit_note.yml")


_cases = rt.CaseRecorder(RESULTS)
_record, positive, negative = _cases.record, _cases.positive, _cases.negative


def expect_raises(fn, *exc):
    try:
        fn()
    except exc as e:
        return [], str(e)
    except Exception as e:                                             # noqa: BLE001
        return ["raised the WRONG error type %s: %s" % (type(e).__name__, e)], str(e)
    return ["did NOT fail closed — the guarded operation succeeded"], ""


_tree_digest = functools.partial(rt.tree_digest, skip_dirs=SKIP_DIRS, posix_keys=True, unreadable="UNREADABLE")


def _diff_digests(before, after):
    diffs = []
    for rel in sorted(set(before) | set(after)):
        b, a = before.get(rel), after.get(rel)
        if b is None:
            diffs.append("ADDED %s" % rel)
        elif a is None:
            diffs.append("REMOVED %s" % rel)
        elif a != b:
            diffs.append("CHANGED %s" % rel)
    return diffs


# ============================ a temp copy of the repository ======================================
class RepoCopy:
    """An isolated copy of the tracked tree, in which a governing control may be revised.

    This is how a supersession is made REAL rather than simulated: the control record actually moves, the
    bounded resolver actually re-derives a different plan, and the drift the classifier reads is the drift
    the runtime would hit. Simulating it by hand-editing a persisted plan would test the test.
    """

    def __init__(self):
        self.dir = rt.new_world_dir("reinspect_repo_")
        self.root = os.path.join(self.dir, "repo")
        shutil.copytree(ROOT, self.root,
                        ignore=shutil.ignore_patterns(*sorted(SKIP_DIRS)))
        self.state = os.path.join(self.root, "_state", "polish")
        os.makedirs(self.state, exist_ok=True)

    def control_version(self):
        for line in open(os.path.join(self.root, CONTROL_PATH), encoding="utf-8"):
            if line.startswith("version:"):
                return line.split(":", 1)[1].strip()
        return None

    def revise_control(self, to_version):
        """Revise the governing control IN THE COPY, exactly as a real doctrine change would."""
        p = os.path.join(self.root, CONTROL_PATH)
        with open(p, encoding="utf-8") as f:
            text = f.read()
        old = self.control_version()
        text = text.replace("version: %s\n" % old, "version: %s\n" % to_version, 1)
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        return old, to_version

    def open_synthetic(self, run_name="synth_fc"):
        """Open and inspect the committed synthetic family through the ORDINARY adapter."""
        run = os.path.join(self.state, run_name)
        op = fc.FormatConsistencyOperation.open(run, self.root, os.path.join(self.root, SYNTH_SPEC))
        op.inspect(run)
        op.report(run)
        return run, op

    def cleanup(self):
        rt.remove_world_dir(self.dir)


with_repo = functools.partial(rt.with_world, RepoCopy)


def _bump_version_line(path, frm, to):
    """Revise ONE canonical record's version, exactly as a real doctrine change would."""
    lines = wb.read_text(path).splitlines(keepends=True)
    for i, line in enumerate(lines):
        if line.strip() == "version: %s" % frm:
            lines[i] = line.replace(frm, to, 1)
            break
    else:
        raise AssertionError("no top-level version: %s line in %s" % (frm, path))
    wb.write_text(path, "".join(lines))


def _copy_run(run):
    """Copy a real durable run into a unique temp directory before anything touches it.

    A validator that mutated the evidence it replays would make the next run's input depend on this run's
    output — the same rule the closure validator's Integral Transforms replay follows.
    """
    base = tempfile.mkdtemp(prefix="reinspect_state_")
    dst = os.path.join(base, os.path.basename(os.path.normpath(run)))
    shutil.copytree(run, dst)
    return base, dst


def _catalog_with(version=None, drop=False, ref=GOVERNING_CONTROL):
    """The real canonical catalog with ONE governing control revised, or removed entirely."""
    cat = copy.deepcopy(pr.load_canonical(ROOT))
    if drop:
        cat.pop(ref, None)
        return cat
    cat[ref]["version"] = version
    cat[ref]["record"]["version"] = version
    return cat


# ============================ synthetic end-to-end (cold-export safe) ============================
@positive("R01 a revised governing control makes a completed inspection SUPERSEDED, not broken")
def r01():
    def body(r):
        run, op = r.open_synthetic()
        before = sup.classify_plan(run, r.root, op.selection)
        if before["state"] != sup.PLAN_CURRENT:
            return ["a freshly-opened operation is not classified current (%s)" % before["state"]]
        old, new = r.revise_control("9.9.9")
        after = sup.classify_plan(run, r.root, op.selection)
        probs = []
        if after["state"] != sup.PLAN_SUPERSEDED:
            probs.append("a revised governing control did not classify as superseded (got %s: %s)"
                         % (after["state"], after["reasons"][:2]))
            return probs
        moved = after["delta"]["version_movements"]
        if not any(m["ref"] == GOVERNING_CONTROL and m["from"] == old and m["to"] == new for m in moved):
            probs.append("the delta does not name the revision %s -> %s (got %s)" % (old, new, moved))
        if after["delta"]["identity_changes"] or after["delta"]["unknown_refs"]:
            probs.append("a pure version revision was reported as an identity change or an unknown ref")
        # the drift guard itself must be untouched: it still refuses, with its own message
        errs, msg = expect_raises(
            lambda: wb.reresolve_and_verify(run, r.root, op.selection, template_kind=fc.TEMPLATE_KIND),
            wb.WorkbenchError)
        if errs:
            probs += ["the drift guard stopped refusing a moved plan: %s" % errs]
        elif "refusing to resume against a moved plan" not in msg:
            probs.append("the drift guard's refusal message changed: %r" % msg)
        return probs
    return with_repo(body)


@positive("R02 a superseded inspection is carried forward: new identity, current pins, live basis, linked")
def r02():
    def body(r):
        run, op = r.open_synthetic()
        old, new = r.revise_control("9.9.9")
        hist_before = sup.directory_digest(run)
        res = rx.reinspect(run, r.root, date="synthetic")
        probs = []
        if res["new_operation_id"] == op.op_id:
            probs.append("the reinspection reused the historical operation identity")
        if res["generation"] != 2:
            probs.append("a first reinspection is not generation 2 (got %s)" % res["generation"])
        if os.path.normpath(res["new_run"]) == os.path.normpath(run):
            probs.append("the reinspection wrote into the historical run directory")
        # the NEW operation is pinned to the CURRENT controls
        cur = wb.load_yaml(wb.sp(res["new_run"], wb.SELECTED_CONTROL_SET))
        pinned = {c["ref"]: c["resolved_version"] for c in cur["selected_controls"]}
        if pinned.get(GOVERNING_CONTROL) != new:
            probs.append("the new operation is not pinned to the current control version (%s != %s)"
                         % (pinned.get(GOVERNING_CONTROL), new))
        # ...and the HISTORICAL one still records the superseded pin, unrepinned
        hist = wb.load_yaml(wb.sp(run, wb.SELECTED_CONTROL_SET))
        hist_pinned = {c["ref"]: c["resolved_version"] for c in hist["selected_controls"]}
        if hist_pinned.get(GOVERNING_CONTROL) != old:
            probs.append("the historical plan was REPINNED (%s, expected the superseded %s)"
                         % (hist_pinned.get(GOVERNING_CONTROL), old))
        if _diff_digests(hist_before, sup.directory_digest(run)):
            probs.append("the historical run directory changed during the reinspection")
        # the new operation classifies CURRENT, and resumes normally
        c2 = sup.classify_plan(res["new_run"], r.root, op.selection)
        if c2["state"] != sup.PLAN_CURRENT:
            probs.append("the reinspection's own plan is not current (%s)" % c2["state"])
        # the linkage verifies, binds both sides, and grants nothing
        link = wb.load_yaml(wb.sp(res["new_run"], sup.LINK_FILE))
        lp = sup.link_problems(link, r.root)
        if lp:
            probs.append("the produced linkage does not verify: %s" % lp[:3])
        if any(link["grants"].values()):
            probs.append("the linkage grants something")
        # compared through normpath: a durable record stores ONE separator style, which is not necessarily
        # the one os.path.join produced for the caller on this platform
        if os.path.normpath(link["historical"]["run"]) != os.path.normpath(run)                 or os.path.normpath(link["current"]["run"]) != os.path.normpath(res["new_run"]):
            probs.append("the linkage does not name both operations")
        # the artifact basis was RE-ESTABLISHED, not inherited
        if not res["artifact_basis"].get("re_established"):
            probs.append("the artifact basis was not re-established")
        if not res["artifact_basis"].get("current_corpus_digest"):
            probs.append("the reinspection recorded no current corpus digest")
        return probs
    return with_repo(body)


@positive("R03 the reinspection runs the ORDINARY analyzer and reporting path, not a legacy checker")
def r03():
    def body(r):
        run, _op = r.open_synthetic()
        r.revise_control("9.9.9")
        res = rx.reinspect(run, r.root, date="synthetic")
        new = res["new_run"]
        probs = []
        op_new = fc.FormatConsistencyOperation.from_workspace(new, r.root)
        if op_new.op_id != res["new_operation_id"]:
            probs.append("the new workspace does not reconstruct its minted identity from disk")
        views = op_new.decision_views(new)
        for level in ("normal", "detailed", "audit"):
            if level not in views:
                probs.append("the ordinary reporting path lost the %s level" % level)
        # ONE derivation, read by all three levels
        n, d, a = views["normal"], views["detailed"], views["audit"]
        if not n.get("carries_forward_historical_operation"):
            probs.append("the normal view does not say this inspection carries a historical one forward")
        h = n.get("historical_summary") or {}
        contrast = a.get("historical_contrast") or {}
        if h.get("historical_operation_id") != (contrast.get("historical_operation") or {}).get("operation_id"):
            probs.append("the normal and audit views disagree about which operation is carried forward")
        if (d.get("historical_contrast") or {}).get("outcome_delta") != contrast.get("outcome_delta"):
            probs.append("the detailed and audit views disagree about the outcome delta")
        # historical outcome and current outcome are BOTH reported and are kept apart
        if h.get("historical_findings_total") is None or h.get("current_findings_total") is None:
            probs.append("the normal view does not separate the historical outcome from the current one")
        # the ordinary run report exists, keeps its six separated sections, and gains one distinct heading
        import check_run_report_structure as crr
        rp = wb.sp(new, wb.RUN_REPORT)
        probs += ["the reinspection's run report is malformed: %s" % e for e in crr.validate(rp)]
        text = wb.read_text(rp)
        if "## Historical operation carried forward" not in text:
            probs.append("the run report does not report the historical operation it carries forward")
        # and the ordinary structural checks still accept the produced records
        import check_polish_workspace_structure as cws
        import check_polish_findings_ledger as cfl
        probs += ["workspace: %s" % e for e in cws.validate(wb.sp(new, wb.WORKSPACE))]
        probs += ["ledger: %s" % e for e in cfl.validate(wb.sp(new, wb.LEDGER))]
        return probs
    return with_repo(body)


@positive("R04 a prior human decision carries forward as BINDING when its whole authority basis holds")
def r04():
    """The complement of R05, driven end to end rather than asserted.

    The supersession here is a revision to the CONTROL PROFILE, which moves the plan without moving any
    control the run exercises — so the authority basis a recorded answer depends on is untouched, and the
    answer legitimately still binds. It needs a course family whose profile actually leaves a decision
    open, which is the real Integral Transforms family; the course tree is a sibling of the repository, so
    the case is SKIPPED rather than faked when it is not present.
    """
    course = os.path.join(os.path.dirname(ROOT), "courses", "integral-transforms-build-2026-07-10")
    if not os.path.isdir(course):
        SKIPPED.append("SKIPPED[R04]: %s is not present, so no committed course family with an OPEN profile "
                       "decision is available to drive the binding-carry case end to end" % course)
        return []
    r = RepoCopy()
    try:
        shutil.copytree(course, os.path.join(r.dir, "courses", os.path.basename(course)),
                        ignore=shutil.ignore_patterns(*sorted(SKIP_DIRS)))
        run = os.path.join(r.state, "itx_fresh")
        op = fc.FormatConsistencyOperation.open(run, r.root, os.path.join(r.root, ITX_SPEC))
        op.inspect(run)
        probs = []

        # the profile leaves one family decision open; answer it through the ORDINARY route
        profile = wb.load_yaml(os.path.join(r.root, ITX_PROFILE_PATH))
        dec = (profile.get("unresolved_decisions") or [None])[0]
        if not dec:
            return ["the course family profile no longer leaves a decision open; the case cannot be built"]
        rec = wb.open_workspace(run)
        q = next((x for x in rec["workspace"]["active_questions"]
                  if x["question_id"] == "Q-%s" % dec["decision_id"]), None)
        if q is None:
            return ["the inspection did not ask the family's open decision; the case cannot be built"]
        fid = q["finding_ref"]
        option = (dec.get("decision_options") or [{}])[0].get("option_id")
        wb.record_human_answer(run, rec["workspace"], rec["ledger"], {
            "answer_id": "HA-CARRY-1", "finding_ref": fid, "question_ref": q["question_id"],
            "answered_by": "A Person", "date": "synthetic",
            "scope": "finding %s only" % fid, "answer": "recorded for the binding-carry case",
            "notation": {"profile_decision": {
                "schema_type": "polish_course_family_profile_decision",
                "decision_type": "course_family_profile_decision",
                "decision_source": "direct_human_response",
                "course_identity": op.course_identity,
                "profile_ref": op.profile_ref, "profile_version": profile.get("version"),
                "selection": {"selected": True, "rationale": "the family under review"},
                "posture_decisions": [{"scope_kind": "profile_decision",
                                       "scope_ref": dec["decision_id"],
                                       "selected_option_id": option,
                                       "posture": "advisory",
                                       "rationale": "recorded for the binding-carry case"}]}},
        }, "synthetic", "FCD", "format_consistency_decision_answer")
        wb.save_ledger(run, rec["ledger"])
        wb.save_workspace(run, rec["workspace"])

        # supersede the plan WITHOUT moving any exercised control: revise the control PROFILE
        prof_path = os.path.join(r.root, "control_profiles", "base_invariant.yml")
        _bump_version_line(prof_path, "0.1.0", "0.9.9")
        c = sup.classify_plan(run, r.root, op.selection)
        if c["state"] != sup.PLAN_SUPERSEDED:
            return ["revising the control profile did not supersede the plan (%s: %s)"
                    % (c["state"], c["reasons"][:2])]
        if sup.exercised_controls(c["persisted_scs"]) != sup.exercised_controls(c["current_scs"]):
            return ["the case is not isolated: the exercised control set moved too"]

        res = rx.reinspect(run, r.root, date="synthetic")
        row = next((x for x in res["decision_carry"] if x["finding_ref"] == fid), None)
        if row is None:
            probs.append("the recorded answer produced no carry row")
        elif row["carried_as"] != sup.CARRY_BINDING:
            probs.append("an answer whose complete basis is unchanged did not carry as binding: %s"
                         % row["basis_failures"][:3])
        elif row["reopened"]:
            probs.append("a binding answer was nevertheless reopened")
        if fid not in res["decisions_carried_binding"]:
            probs.append("the binding answer was not replayed into the new operation")
        # it was replayed through the ORDINARY route, so it is a real recorded human answer there
        new_led = wb.load_ledger(res["new_run"])
        carried = next((f for f in new_led["findings"] if f["finding_id"] == fid), None)
        if not carried or not carried.get("human_answers"):
            probs.append("the new operation carries no recorded human answer for %s" % fid)
        elif carried["human_answers"][0].get("answered_by") != "A Person":
            probs.append("the replayed answer lost its human answerer")
        elif not carried["human_answers"][0].get("human_supplied"):
            probs.append("the replayed answer was not recorded as human-supplied")
        # and the question is NOT asked again, because it is answered
        new_ws = wb.load_workspace(res["new_run"])
        still_open = [x for x in (new_ws.get("active_questions") or [])
                      if x.get("status") == "awaiting_human"]
        if still_open:
            probs.append("a binding carried decision left its question open anyway: %s"
                         % [x["question_id"] for x in still_open])
        return probs
    finally:
        r.cleanup()


@negative("R05 a prior human decision does NOT carry when any part of its authority basis moved")
def r05():
    ledger = {"findings": [{"finding_id": "FC-x-1", "human_answers": [{
        "answer_id": "HA1", "answered_by": "A Person", "date": "d", "human_supplied": True,
        "scope": "finding FC-x-1 only", "answer": "C"}]}]}
    base_scs = {"selected_controls": [{"ref": "policy:p", "resolved_version": "0.1.0",
                                       "applicability": "exercised"}]}
    pin = {"ref": "template_profile:t", "version": "0.1.0", "artifact_digest": "aaa"}
    probs = []

    def carry(scs2=None, pin2=None, ci2="course", ids=("FC-x-1",)):
        return sup.decision_carry(ledger, base_scs, scs2 or base_scs, pin, pin2 or pin, "course", ci2,
                                  current_profile=None, current_finding_ids=list(ids))[0]

    if carry()["carried_as"] != sup.CARRY_BINDING:
        probs.append("the control case does not bind, so the negatives below prove nothing")
    cases = [
        ("an EXERCISED control was revised",
         {"scs2": {"selected_controls": [{"ref": "policy:p", "resolved_version": "0.2.0",
                                          "applicability": "exercised"}]}}, "was revised 0.1.0 -> 0.2.0"),
        ("an exercised control is no longer exercised",
         {"scs2": {"selected_controls": [{"ref": "policy:p", "resolved_version": "0.1.0",
                                          "applicability": "not_applicable"}]}}, "no longer exercises"),
        ("a control is newly exercised",
         {"scs2": {"selected_controls": [{"ref": "policy:p", "resolved_version": "0.1.0",
                                          "applicability": "exercised"},
                                         {"ref": "policy:q", "resolved_version": "0.1.0",
                                          "applicability": "exercised"}]}}, "now exercises"),
        ("the profile was revised", {"pin2": dict(pin, version="0.2.0")}, "was revised 0.1.0 -> 0.2.0"),
        ("the profile RECORD changed under an unchanged version",
         {"pin2": dict(pin, artifact_digest="bbb")}, "itself changed at the same version"),
        ("the profile was replaced", {"pin2": dict(pin, ref="template_profile:other")}, "changed from"),
        ("the course identity changed", {"ci2": "other-course"}, "course identity changed"),
        ("the finding is no longer reported", {"ids": ()}, "is not reported by the current inspection"),
    ]
    for label, kw, needle in cases:
        row = carry(**kw)
        if row["carried_as"] != sup.CARRY_HISTORICAL_CONTEXT or not row["reopened"]:
            probs.append("NOT DEMOTED: %s" % label)
        elif not any(needle in f for f in row["basis_failures"]):
            probs.append("%s was demoted without stating why (wanted %r, got %s)"
                         % (label, needle, row["basis_failures"][:2]))
        elif not row["historical_answer"].get("answer"):
            probs.append("%s discarded the historical answer instead of preserving it" % label)
    # a non-human or over-reaching recorded answer never binds, whatever else holds
    for label, mutate, needle in (
            ("a model-authored answer", {"answered_by": "an automated assistant"}, "model-authored"),
            ("an unscoped answer", {"scope": "everything"}, "does not name its finding"),
            ("an over-broad answer", {"scope": "finding FC-x-1 and all findings"}, "over-broad"),
            ("an authority-claiming answer",
             {"scope": "finding FC-x-1 — authorize the write"}, "claims operating"),
            ("an answer not marked human-supplied", {"human_supplied": False}, "not marked human-supplied")):
        led2 = copy.deepcopy(ledger)
        led2["findings"][0]["human_answers"][0].update(mutate)
        row = sup.decision_carry(led2, base_scs, base_scs, pin, pin, "course", "course",
                                 current_profile=None, current_finding_ids=["FC-x-1"])[0]
        if row["carried_as"] != sup.CARRY_HISTORICAL_CONTEXT:
            probs.append("NOT DEMOTED: %s" % label)
        elif not any(needle in f for f in row["basis_failures"]):
            probs.append("%s was demoted for the wrong reason: %s" % (label, row["basis_failures"][:2]))
    return probs


@negative("R06 TAMPERED durable state is distinguished from a historical inspection and refused")
def r06():
    def body(r):
        run, op = r.open_synthetic()
        r.revise_control("9.9.9")
        probs = []
        good = wb.load_yaml(wb.sp(run, wb.SELECTED_CONTROL_SET))
        plan = wb.load_yaml(wb.sp(run, wb.RESOLVED_RUN_PLAN))
        cases = [
            ("a repinned canonical path",
             lambda d, _p: d["selected_controls"][0].__setitem__("canonical_path", "controls/elsewhere.yml"),
             "never moves a record"),
            ("a pin with no resolved version",
             lambda d, _p: d["selected_controls"][0].__setitem__("resolved_version", "latest"),
             "is not a resolved version"),
            ("a role the resolver never writes",
             lambda d, _p: d["selected_controls"][0].__setitem__("role", "override"),
             "the resolver never writes"),
            ("a duplicated control pin",
             lambda d, _p: d["selected_controls"].append(dict(d["selected_controls"][0])),
             "pins each control once"),
            ("an invariant floor naming a control the set does not pin",
             lambda d, _p: d["invariant_floor"].append("control:invented"),
             "does not pin"),
            ("a resolution that claims a different resolver",
             lambda d, _p: d.__setitem__("resolved_by", "check:something_else"),
             "not the bounded resolver"),
            ("a plan resolved for a different operation",
             lambda d, _p: d.__setitem__("for_operation", "selection_request:something_else"),
             "not for this operation"),
            ("a lane and owner the resolver never pairs",
             lambda _d, p: p.__setitem__("owner", "assessment_production"),
             "never writes a mismatched pair"),
            # `authoring` + `private` used to be the forbidden pair here. It is now PERMITTED: owner and
            # surface are orthogonal, and Authoring owns private authoring support (docs/run-model.md §3a).
            # The case is kept — it tests that a plan bound to a surface its lane may not target is TAMPERED
            # rather than merely unsupported — retargeted onto a pair that is still forbidden. `lms` is the
            # right choice because it is permitted to NO lane: release and LMS publication are human-reserved,
            # so this negative can never be invalidated by a later widening of an owner's surfaces.
            ("a lane bound to a surface the resolver forbids",
             lambda _d, p: p.__setitem__("target_surface", "lms"),
             "the resolver forbids"),
        ]
        for label, mutate, needle in cases:
            d, p = copy.deepcopy(good), copy.deepcopy(plan)
            mutate(d, p)
            wb.dump_yaml(d, wb.sp(run, wb.SELECTED_CONTROL_SET))
            wb.dump_yaml(p, wb.sp(run, wb.RESOLVED_RUN_PLAN))
            c = sup.classify_plan(run, r.root, op.selection)
            if c["state"] != sup.PLAN_TAMPERED:
                probs.append("%s classified %s, not tampered" % (label, c["state"]))
            elif not any(needle in x for x in c["reasons"]):
                probs.append("%s was refused for the wrong reason: %s" % (label, c["reasons"][:2]))
            errs, _m = expect_raises(lambda: rx.reinspect(run, r.root, date="synthetic"),
                                     rx.ReinspectError)
            if errs:
                probs.append("a reinspection of %s was NOT refused: %s" % (label, errs))
        wb.dump_yaml(good, wb.sp(run, wb.SELECTED_CONTROL_SET))
        wb.dump_yaml(plan, wb.sp(run, wb.RESOLVED_RUN_PLAN))
        return probs
    return with_repo(body)


@negative("R07 MALFORMED durable state is distinguished from a historical inspection and refused")
def r07():
    def body(r):
        run, op = r.open_synthetic()
        r.revise_control("9.9.9")
        probs = []
        for label, text in (("an empty plan record", ""),
                            ("a corrupt plan record", "selected_controls: [\n"),
                            ("a plan that is not a record", "- just\n- a\n- list\n")):
            wb.write_text(wb.sp(run, wb.SELECTED_CONTROL_SET), text)
            c = sup.classify_plan(run, r.root, op.selection)
            if c["state"] != sup.PLAN_MALFORMED:
                probs.append("%s classified %s, not malformed" % (label, c["state"]))
            errs, _m = expect_raises(lambda: rx.reinspect(run, r.root, date="synthetic"),
                                     rx.ReinspectError)
            if errs:
                probs.append("a reinspection of %s was NOT refused: %s" % (label, errs))
        os.remove(wb.sp(run, wb.SELECTED_CONTROL_SET))
        c = sup.classify_plan(run, r.root, op.selection)
        if c["state"] != sup.PLAN_MALFORMED:
            probs.append("a missing plan record classified %s, not malformed" % c["state"])
        return probs
    return with_repo(body)


@negative("R08 MISSING HISTORICAL CONTROLS are refused, never guessed around")
def r08():
    def body(r):
        run, op = r.open_synthetic()
        probs = []
        # (a) the governing control is gone from the canonical catalog entirely
        c = sup.classify_plan(run, r.root, op.selection, catalog=_catalog_with(drop=True),
                              registry=pr.load_registry(r.root))
        if c["state"] != sup.PLAN_UNSUPPORTED:
            probs.append("a pinned control absent from the catalog classified %s, not unsupported"
                         % c["state"])
        elif not any("not readable" in x for x in c["reasons"]):
            probs.append("a missing historical control was refused for the wrong reason: %s" % c["reasons"])
        # (b) end to end: a persisted pin naming a record that does not exist at all
        withdrawn = "policy:polish_format_consistency_withdrawn"
        scs = wb.load_yaml(wb.sp(run, wb.SELECTED_CONTROL_SET))
        for entry in scs["selected_controls"]:
            if entry["ref"] == GOVERNING_CONTROL:
                entry["ref"] = withdrawn
        wb.dump_yaml(scs, wb.sp(run, wb.SELECTED_CONTROL_SET))
        # keep the record otherwise SELF-CONSISTENT: the intended defect is a control record that no
        # longer exists, not a plan whose trace obligations stopped covering its own selections
        plan = wb.load_yaml(wb.sp(run, wb.RESOLVED_RUN_PLAN))
        plan["trace_obligations"] = sorted(set(plan["trace_obligations"])
                                           - {GOVERNING_CONTROL} | {withdrawn})
        wb.dump_yaml(plan, wb.sp(run, wb.RESOLVED_RUN_PLAN))
        c2 = sup.classify_plan(run, r.root, op.selection)
        if c2["state"] != sup.PLAN_UNSUPPORTED:
            probs.append("a pin naming a withdrawn record classified %s, not unsupported" % c2["state"])
        errs, msg = expect_raises(lambda: rx.reinspect(run, r.root, date="synthetic"), rx.ReinspectError)
        if errs:
            probs.append("a reinspection over missing historical controls was NOT refused: %s" % errs)
        elif "unsupported" not in msg:
            probs.append("the refusal does not name the state it refused: %r" % msg)
        return probs
    return with_repo(body)


@negative("R09 a changed OPERATION is not the same inspection under new controls, and is refused")
def r09():
    def body(r):
        run, op = r.open_synthetic()
        plan = wb.load_yaml(wb.sp(run, wb.RESOLVED_RUN_PLAN))
        probs = []
        for field, value in (("authorization", "promote_public"),):
            d = copy.deepcopy(plan)
            d[field] = value
            wb.dump_yaml(d, wb.sp(run, wb.RESOLVED_RUN_PLAN))
            c = sup.classify_plan(run, r.root, op.selection)
            if c["state"] != sup.PLAN_UNSUPPORTED:
                probs.append("a changed %s classified %s, not unsupported" % (field, c["state"]))
            elif not any("no longer the same operation" in x for x in c["reasons"]):
                probs.append("a changed %s was refused for the wrong reason: %s" % (field, c["reasons"]))
        # the runbook itself moving is an identity change, not a revision
        d = copy.deepcopy(plan)
        d["runbook"] = dict(d["runbook"], ref="runbook:polish:polish_curriculum_sweep")
        wb.dump_yaml(d, wb.sp(run, wb.RESOLVED_RUN_PLAN))
        c = sup.classify_plan(run, r.root, op.selection)
        if c["state"] != sup.PLAN_UNSUPPORTED:
            probs.append("a changed runbook classified %s, not unsupported" % c["state"])
        # a write-capable entry type is never carried forward at all
        errs, msg = expect_raises(lambda: rx.adapter_for("external_operation"), rx.ReinspectError)
        if errs:
            probs.append("a write-capable entry type was accepted for reinspection: %s" % errs)
        elif "READ-ONLY" not in msg:
            probs.append("the refusal does not say why a write-capable operation is excluded")
        errs, _m = expect_raises(lambda: rx.adapter_for("not_an_entry_type"), rx.ReinspectError)
        if errs:
            probs.append("an unknown entry type was accepted for reinspection: %s" % errs)
        return probs
    return with_repo(body)


@negative("R10 INVALID LINKAGE is disclosed and never followed")
def r10():
    def body(r):
        run, _op = r.open_synthetic()
        r.revise_control("9.9.9")
        res = rx.reinspect(run, r.root, date="synthetic")
        state_root = os.path.dirname(os.path.normpath(run))
        probs = []
        found = sup.linked_reinspections(state_root, run, r.root)
        if len(found["valid"]) != 1 or found["invalid"]:
            probs.append("a genuine linkage was not found as valid: %s" % found)

        link_path = wb.sp(res["new_run"], sup.LINK_FILE)
        good = wb.load_yaml(link_path)

        def check(label, mutate_link=None, mutate_index=None, needle=None,
                  reseal_index=False):
            if mutate_link:
                d = copy.deepcopy(good)
                mutate_link(d)
                wb.dump_yaml(d, link_path)
            idx_path = sup.index_path(state_root)
            idx_backup = wb.load_yaml(idx_path)
            if mutate_index:
                d2 = copy.deepcopy(idx_backup)
                mutate_index(d2)
                wb.dump_yaml(d2, idx_path)
            if reseal_index:
                d2 = wb.load_yaml(idx_path)
                for e in d2["entries"]:
                    e["entry_digest"] = pc._digest({k: v for k, v in e.items()
                                                    if k != "entry_digest"})
                wb.dump_yaml(d2, idx_path)
            out = sup.linked_reinspections(state_root, run, r.root)
            if out["valid"]:
                probs.append("FOLLOWED ANYWAY: %s" % label)
            elif needle and not any(needle in p for e in out["invalid"] for p in e["problems"]):
                probs.append("%s was rejected for the wrong reason: %s"
                             % (label, [e["problems"][:2] for e in out["invalid"]]))
            wb.dump_yaml(good, link_path)
            wb.dump_yaml(idx_backup, idx_path)

        check("a hand-edited link record", lambda d: d.__setitem__("generation", 7),
              needle="does not recompute")
        check("a link that names a different historical run",
              lambda d: d.__setitem__("historical", dict(d["historical"], run=run + "_other")),
              needle="does not name this historical run")
        check("a link that grants a write authorization",
              lambda d: d.__setitem__("write_authorization_ref", "AUTH-1"), needle="confers nothing")
        check("an edited index entry", None,
              lambda d: d["entries"][0].__setitem__("link_digest", "0" * 64),
              needle="does not recompute")
        check("an index entry whose digest disagrees with the canonical record", None,
              lambda d: d["entries"][0].__setitem__("link_digest", "0" * 64),
              needle="does not match the canonical link record", reseal_index=True)
        check("an index whose chain is broken", None,
              lambda d: d["entries"][0].__setitem__("prev_entry_digest", "0" * 64),
              needle="claims a predecessor", reseal_index=True)
        check("an index naming a link record that is not there", None,
              lambda d: d["entries"][0].__setitem__("link_ref", os.path.join(run, "nope.yml")),
              needle="canonical link record is missing", reseal_index=True)

        # the historical operation CHANGING invalidates the linkage that claims it was carried forward
        led = wb.load_ledger(run)
        led["findings"][0]["evidence"] = "edited after the reinspection"
        wb.save_ledger(run, led)
        out = sup.linked_reinspections(state_root, run, r.root)
        if out["valid"]:
            probs.append("FOLLOWED ANYWAY: a linkage whose historical operation has since changed")
        elif not any("has CHANGED" in p for e in out["invalid"] for p in e["problems"]):
            probs.append("a changed historical operation was reported for the wrong reason: %s"
                         % [e["problems"][:2] for e in out["invalid"]])
        return probs
    return with_repo(body)


@positive("R11 a REPEATED reinspection chains by generation and never silently collides")
def r11():
    def body(r):
        run, _op = r.open_synthetic()
        r.revise_control("9.9.9")
        first = rx.reinspect(run, r.root, date="synthetic")
        probs = []
        # (a) reinspecting the SAME historical operation again is refused, and points at the one that exists
        errs, msg = expect_raises(lambda: rx.reinspect(run, r.root, date="synthetic"), rx.ReinspectError)
        if errs:
            probs.append("a repeated reinspection of one historical operation was not refused: %s" % errs)
        elif "already exists" not in msg or first["new_run"] not in msg:
            probs.append("the refusal does not point at the reinspection that already exists: %r" % msg)
        # (b) reinspecting a CURRENT operation is refused as having nothing to carry forward
        errs, msg = expect_raises(lambda: rx.reinspect(first["new_run"], r.root, date="synthetic"),
                                  rx.ReinspectError)
        if errs:
            probs.append("reinspecting a current operation was not refused: %s" % errs)
        elif "nothing to carry forward" not in msg:
            probs.append("the refusal does not say the plan is current: %r" % msg)
        # (c) a further generation is derived, not typed, and chains to its predecessor's link
        ident = rx.next_identity(first["new_run"], r.root)
        if ident["generation"] != 3 or not ident["new_run"].endswith("_r3"):
            probs.append("a further reinspection does not derive generation 3 (%s)" % ident)
        if ident["base_operation_id"] != first["link"]["historical"]["operation_id"]:
            probs.append("a further generation lost the base operation identity")
        if rx._prev_link_digest(first["new_run"]) != first["link"]["link_digest"]:
            probs.append("a further generation would not chain to its predecessor's link")
        # (d) the chain rules are enforced on the record itself
        g3 = sup.build_link(historical=first["link"]["current"], current=dict(first["link"]["current"],
                            run=ident["new_run"], operation_id=ident["operation_id"],
                            workspace_id=ident["workspace_id"]),
                            classification={"state": sup.PLAN_SUPERSEDED, "reasons": [], "delta": {}},
                            artifact_basis={}, carry_rows=[], generation=3,
                            prev_link_digest=None, date="synthetic")
        if not any("names no predecessor link" in p for p in sup.link_problems(g3, r.root)):
            probs.append("a generation-3 link with no predecessor was not refused")
        errs, _m = expect_raises(lambda: sup.build_link(
            historical={}, current={}, classification={"state": sup.PLAN_SUPERSEDED},
            artifact_basis={}, carry_rows=[], generation=1), sup.SupersessionError)
        if errs:
            probs.append("a link at generation 1 was accepted: %s" % errs)
        return probs
    return with_repo(body)


@negative("R12 a reinspection writes no course file and inherits no authorization")
def r12():
    def body(r):
        run, op = r.open_synthetic()
        course = os.path.join(r.root, *op.spec["artifact_root"].split("/"))
        before = _tree_digest(course)
        # a historical workspace whose recorded authorization differs from the spec's: the reinspection
        # must take the spec's, re-read now, and never the historical one
        ws = wb.load_workspace(run)
        ws["authorization"] = dict(ws["authorization"], granted_by="Someone Else",
                                   scope="a historical grant that must not be inherited")
        wb.save_workspace(run, ws)
        r.revise_control("9.9.9")
        res = rx.reinspect(run, r.root, date="synthetic")
        probs = []
        drift = _diff_digests(before, _tree_digest(course))
        if drift:
            probs.append("the reinspection wrote into the course: %s" % drift[:5])
        if res["course_files_written"]:
            probs.append("the reinspection reports course files written: %s" % res["course_files_written"])
        new_ws = wb.load_workspace(res["new_run"])
        spec_auth = (op.spec.get("human_authorization") or {}).get("authorized_by")
        if new_ws["authorization"].get("granted_by") != spec_auth:
            probs.append("the reinspection did not re-read its authorization from the operation spec "
                         "(got %r, the spec says %r)" % (new_ws["authorization"].get("granted_by"),
                                                         spec_auth))
        if new_ws["authorization"].get("granted_by") == "Someone Else":
            probs.append("the reinspection INHERITED the historical operation's authorization")
        link = res["link"]
        if (link["historical"].get("authorization_recorded") or {}).get("granted_by") != "Someone Else":
            probs.append("the historical grant was not recorded as history")
        if any(link["grants"].values()) or "authorization_inherited" in link:
            probs.append("the linkage record confers or inherits authorization")
        # the evaluation summary's own untouched-verification still holds
        summ = wb.load_yaml(wb.sp(res["new_run"], "evaluation_summary.yml"))
        if summ.get("course_files_written") or not (summ.get("course_untouched_verification") or {}) \
                .get("byte_identical"):
            probs.append("the ordinary analyzer's untouched verification did not hold")
        return probs
    return with_repo(body)


@negative("R13 the seam adds no proof, no owner lane, and no writer")
def r13():
    probs = []
    import check_semantic_coverage as csc
    if len(csc.AUTHORIZED_PROOFS) != 3:
        probs.append("the frozen proof ceiling is no longer three: %s" % sorted(csc.AUTHORIZED_PROOFS))
    import polish_scenarios as ps
    if len(ps.authorized_scenarios()) != 3:
        probs.append("the registered scenario set is no longer the three authorized proofs: %s"
                     % ps.authorized_scenarios())
    for mod in (sup, rx):
        text = wb.read_text(mod.__file__)
        if "polish_scenarios" in text and "register" in text:
            probs.append("%s reaches into the proof registry" % os.path.basename(mod.__file__))
    for spec in rx.ADAPTERS.values():
        if getattr(spec["cls"], "proof_id", "unset") is not None:
            probs.append("a reinspectable entry type declares a proof_id")
    # the owner lanes are exactly the two the resolver knows; the seam introduces none
    if sorted(pr.LANE_PERMITTED_SURFACES) != ["assessment_production", "authoring"]:
        probs.append("the owner-lane set changed: %s" % sorted(pr.LANE_PERMITTED_SURFACES))
    # OWNER and SURFACE are orthogonal, but the permitted SETS are still closed and default-deny:
    # authoring writes public or private, AP writes private, and `lms` is permitted to NO lane because
    # release and LMS publication are human-reserved (docs/run-model.md section 3a).
    if sorted(pr.LANE_PERMITTED_SURFACES["authoring"]) != ["private", "public"]:
        probs.append("the authoring permitted-surface set changed: %s"
                     % sorted(pr.LANE_PERMITTED_SURFACES["authoring"]))
    if sorted(pr.LANE_PERMITTED_SURFACES["assessment_production"]) != ["private"]:
        probs.append("the AP permitted-surface set changed: %s"
                     % sorted(pr.LANE_PERMITTED_SURFACES["assessment_production"]))
    if any("lms" in v for v in pr.LANE_PERMITTED_SURFACES.values()):
        probs.append("lms became a permitted write surface for an owner lane; release is human-reserved")
    # neither module reaches past the runtime into the raw engine, or hand-assigns a disposition
    for mod in (sup, rx):
        hits = wb.driver_bypass_problems(mod.__file__)
        if hits:
            probs.append("%s bypasses the runtime: %s" % (os.path.basename(mod.__file__), hits))
    return probs


# ============================ the two REAL historical operations ================================
# THE RENAMED-PIN SKIP GUARD WAS REMOVED 2026-07-31, and its removal is the point.
#
# On 2026-07-30 the owner-ratified rename of the reading-guide family retired an id the real durable ITX
# workspace pins. polish_supersession then classified that workspace `unsupported` — correctly, because a pin
# naming a record that no longer exists breaks the current resolution too — and R20, R21 and R23 had to be
# SKIPPED with that reason. A skip was the honest handling of an unrunnable case, but it was never the fix.
#
# The fix was the supersession ALIAS: the successor profile declares `superseded_ids`, polish_resolver indexes
# the retired identity as `lifecycle: superseded` pointing at its successor, and plan_delta collapses the
# removed/added pair into an `identity_supersessions` row. Historical pins are readable again, so all three
# cases EXECUTE. The guard that let them skip is deleted rather than left dormant: a skip path that can no
# longer fire is a place a future real failure could hide.
def _real_case(run, label, fn, course=None):
    """Run `fn` over a COPY of a real durable workspace, or record a SKIP naming what was absent.

    `course`, when given, is the course tree the workspace's operation spec inspects. Opening the operation
    re-validates that spec, which reads the tree, so an absent tree is a missing INPUT to skip on (after
    the workspace itself is found present), not a defect for the case to raise inside. The state-absent
    skip keeps its wording and comes first, so a cold export skips exactly as before.
    """
    if not os.path.isdir(run):
        SKIPPED.append("SKIPPED[%s]: %s is not present (durable `_state/` is gitignored, so this case "
                       "does not exist in a cold export of the committed tree)"
                       % (label, os.path.relpath(run, ROOT)))
        return []
    if course is not None and not os.path.isdir(course):
        SKIPPED.append("SKIPPED[%s]: %s is present but the course tree its operation spec inspects (%s) "
                       "is not present beside this checkout" % (label, os.path.relpath(run, ROOT), course))
        return []
    before = sup.directory_digest(run)
    base, copy_run = _copy_run(run)
    try:
        probs = fn(copy_run) or []
    finally:
        shutil.rmtree(base, ignore_errors=True)
    drift = _diff_digests(before, sup.directory_digest(run))
    if drift:
        probs.append("THE REPLAY MUTATED THE REAL DURABLE OPERATION IT REPLAYS: %s" % drift[:5])
    return probs


@positive("R20 the real Integral Transforms review: the 0.1.0 -> 0.2.0 revision made it SUPERSEDED")
def r20():
    def body(run):
        op = fc.FormatConsistencyOperation.from_workspace(run, ROOT)
        persisted = wb.load_yaml(wb.sp(run, wb.SELECTED_CONTROL_SET))
        pinned = {c["ref"]: c["resolved_version"] for c in persisted["selected_controls"]}
        probs = []
        if pinned.get(GOVERNING_CONTROL) != "0.1.0":
            probs.append("the historical review no longer pins %s at 0.1.0 (it pins %s); this case is "
                         "about that exact revision" % (GOVERNING_CONTROL, pinned.get(GOVERNING_CONTROL)))
            return probs
        # THE CASE: classify the real persisted plan against the canonical records as they stood at the
        # FIRST revision, 0.2.0. The catalog is the real one with that one control at that one version.
        c = sup.classify_plan(run, ROOT, op.selection, catalog=_catalog_with("0.2.0"),
                              registry=pr.load_registry(ROOT))
        if c["state"] != sup.PLAN_SUPERSEDED:
            probs.append("the 0.1.0 -> 0.2.0 revision classified %s, not superseded (%s)"
                         % (c["state"], c["reasons"][:2]))
            return probs
        moved = c["delta"]["version_movements"]
        if not any(m["ref"] == GOVERNING_CONTROL and m["from"] == "0.1.0" and m["to"] == "0.2.0"
                   for m in moved):
            probs.append("the delta does not name the 0.1.0 -> 0.2.0 revision: %s" % moved)
        if len(moved) != 1 or c["delta"]["added_refs"] or c["delta"]["removed_refs"] \
                or c["delta"]["identity_changes"]:
            probs.append("the 0.1.0 -> 0.2.0 case is not an isolated single-control revision: %s"
                         % c["delta"])
        if not any("0.1.0 -> 0.2.0" in x for x in c["reasons"]):
            probs.append("the explanation does not state the revision a human would need to see: %s"
                         % c["reasons"])
        # and the exercised-control basis really did move, which is what reopens the recorded answer
        h_ex = sup.exercised_controls(c["persisted_scs"])
        cur_ex = sup.exercised_controls(c["current_scs"])
        if h_ex.get(GOVERNING_CONTROL) != "0.1.0" or cur_ex.get(GOVERNING_CONTROL) != "0.2.0":
            probs.append("the revised control is not in the run's EXERCISED set on both sides "
                         "(%s vs %s)" % (h_ex.get(GOVERNING_CONTROL), cur_ex.get(GOVERNING_CONTROL)))
        return probs
    return _real_case(ITX_RUN, "R20", body, course=ITX_COURSE)


@positive("R21 the real Integral Transforms review is carried forward, and its answer is reopened")
def r21():
    def body(run):
        op = fc.FormatConsistencyOperation.from_workspace(run, ROOT)
        c = sup.classify_plan(run, ROOT, op.selection)
        probs = []
        if c["state"] != sup.PLAN_SUPERSEDED:
            probs.append("the real historical review classifies %s under today's controls (%s)"
                         % (c["state"], c["reasons"][:2]))
            return probs
        hist_led = wb.load_ledger(run)
        answered = [f["finding_id"] for f in hist_led["findings"] if f.get("human_answers")]
        course_before = _tree_digest(op.artifact_root)
        res = rx.reinspect(run, ROOT, date="synthetic")
        if _diff_digests(course_before, _tree_digest(op.artifact_root)):
            probs.append("carrying the real review forward wrote into the real course")
        if res["new_operation_id"] == op.op_id:
            probs.append("the reinspection reused the historical operation identity")
        # the recorded human answer is preserved as CONTEXT and its question is reopened
        for fid in answered:
            row = next((x for x in res["decision_carry"] if x["finding_ref"] == fid), None)
            if row is None:
                probs.append("the recorded answer on %s produced no carry row" % fid)
                continue
            if row["carried_as"] != sup.CARRY_HISTORICAL_CONTEXT or not row["reopened"]:
                probs.append("the recorded answer on %s was carried as binding across a revised "
                             "exercised control" % fid)
            if not any(GOVERNING_CONTROL in f for f in row["basis_failures"]):
                probs.append("the reason the answer no longer binds does not name the revised control: %s"
                             % row["basis_failures"][:2])
            if not (row["historical_answer"] or {}).get("answer"):
                probs.append("the historical answer was not preserved as context")
        # the reopened question is genuinely open again in the NEW operation, asked by the ordinary path
        new_ws = wb.load_workspace(res["new_run"])
        open_q = [q for q in (new_ws.get("active_questions") or []) if q.get("status") == "awaiting_human"]
        if answered and not open_q:
            probs.append("no question was reopened in the new operation")
        # the historical operation still reads exactly as it did
        hist_after = wb.load_ledger(run)
        if hist_after != hist_led:
            probs.append("the historical ledger changed")
        # the live artifact basis was re-established: the historical repair really did land, so the
        # earlier preferred-label finding is NOT reported now, and that is recorded rather than dropped
        delta = res["contrast"]["outcome_delta"]
        if not (delta["still_reported"] or delta["no_longer_reported"] or delta["newly_reported"]):
            probs.append("the contrast records no relationship between the two outcomes")
        if res["contrast"]["historical_outcome"]["findings_total"] is None:
            probs.append("the historical outcome was not read from the historical operation")
        return probs
    return _real_case(ITX_RUN, "R21", body, course=ITX_COURSE)


@positive("R22 the real Curriculum Sweep workspace is superseded by this revision and carried forward")
def r22():
    def body(run):
        op = cs.CurriculumSweepOperation.from_workspace(run, ROOT)
        c = sup.classify_plan(run, ROOT, op.selection)
        probs = []
        if c["state"] != sup.PLAN_SUPERSEDED:
            probs.append("the real sweep workspace classifies %s, not superseded (%s)"
                         % (c["state"], c["reasons"][:2]))
            return probs
        if not any(m["ref"] == GOVERNING_CONTROL for m in c["delta"]["version_movements"]):
            probs.append("the sweep's supersession is not the governing control's revision: %s"
                         % c["delta"]["version_movements"])
        res = rx.reinspect(run, ROOT, date="synthetic")
        if res["entry_type"] != cs.ENTRY_TYPE:
            probs.append("the sweep was carried forward as a different entry type")
        if res["new_operation_id"] == op.op_id:
            probs.append("the reinspection reused the historical sweep identity")
        # the ordinary sweep runtime ran: a fresh sweep state, and the ordinary three report levels
        new = res["new_run"]
        if not os.path.exists(wb.sp(new, cs.SWEEP_FILE)):
            probs.append("the carried-forward sweep produced no sweep state")
        op_new = cs.CurriculumSweepOperation.from_workspace(new, ROOT)
        views = op_new.decision_views(new)
        if not views["normal"].get("carries_forward_historical_operation"):
            probs.append("the sweep's normal view does not report the historical operation")
        h = views["normal"]["historical_summary"]
        if h["historical_findings_total"] is None or h["current_findings_total"] is None:
            probs.append("the sweep's normal view does not separate historical from current outcome")
        if h["historical_evidence_preserved_unchanged"] is not True:
            probs.append("the sweep does not report the historical operation's durable evidence and "
                         "recorded outcome as preserved unchanged")
        # the new sweep state is pinned to the CURRENT control version, the historical one is not
        new_state = wb.load_yaml(wb.sp(new, cs.SWEEP_FILE))
        old_state = wb.load_yaml(wb.sp(run, cs.SWEEP_FILE))
        if (new_state.get("control") or {}).get("version") == (old_state.get("control") or {}).get("version"):
            probs.append("the carried-forward sweep records the same control version as the historical one")
        if not res["link"]["artifact_basis"].get("re_established"):
            probs.append("the sweep's artifact basis was not re-established")
        return probs
    return _real_case(SWEEP_RUN, "R22", body)


@negative("R24 a SUPERSEDED identity resolves for reading but is REFUSED for new selection")
def r24():
    """The supersession alias, asserted directly rather than only exercised through R20-R23.

    Both halves matter and they pull against each other. If the retired id did not resolve, every durable
    record pinning it would become unreadable — which is exactly what happened on 2026-07-30 and what forced
    three cases here to skip. If it resolved as an ordinary active record, one profile would have two live
    identities and new work could bind to the name the owner retired.
    """
    import polish_resolver as pr
    probs = []
    cat, reg = pr.load_canonical(ROOT), pr.load_registry(ROOT)
    retired = "template_profile:course_family_page_anatomy_integral_transforms_public_notes"
    successor = "template_profile:course_family_page_anatomy_reading_guide_unit_note"

    entry = cat.get(retired)
    if entry is None:
        probs.append("the retired identity %s does not resolve at all, so every historical record pinning "
                     "it is unreadable — the failure the alias exists to prevent" % retired)
        return probs
    if entry.get("lifecycle") != "superseded":
        probs.append("the retired identity resolves with lifecycle %r; an alias must be `superseded`, never "
                     "a second ACTIVE identity for one record" % entry.get("lifecycle"))
    if entry.get("superseded_by") != successor:
        probs.append("the alias does not name its successor (got %r)" % entry.get("superseded_by"))
    if not entry.get("superseded_by_decision"):
        probs.append("the alias names no decision that retired the identity, so the rename is unattributed")

    try:
        pr._pin(cat, reg, retired)
        probs.append("a SUPERSEDED identity was pinned for new work — the retired name is still selectable, "
                     "so the rename can be silently undone one request at a time")
    except pr.ResolverError as e:
        if successor not in str(e):
            probs.append("the refusal does not name the successor to select instead: %s" % e)

    try:
        pr._pin(cat, reg, successor)
    except pr.ResolverError as e:
        probs.append("the SUCCESSOR could not be pinned: %s" % e)

    # the live record must never be displaced by an alias, whatever order the tree is walked in
    if (cat.get(successor) or {}).get("lifecycle") != "active":
        probs.append("the successor is not active; an alias has displaced a live record")
    return probs


@negative("R25 a renamed pin is reported as an identity SUPERSESSION, not as removal-plus-addition")
def r25():
    """`plan_delta` must not describe a rename as two unrelated events, nor as a different operation."""
    probs = []
    import polish_resolver as pr
    cat = pr.load_canonical(ROOT)
    retired = "template_profile:course_family_page_anatomy_integral_transforms_public_notes"
    successor = "template_profile:course_family_page_anatomy_reading_guide_unit_note"

    # `template_profiles` are pinned on the PLAN, controls on the selected_control_set (see _pins_of).
    scs = {"selected_controls": [], "control_profile": {"ref": "control_profile:y",
                                                        "resolved_version": "0.1.0"}}
    def plan_with(ref):
        return {"runbook": {"ref": "runbook:x", "resolved_version": "0.1.0"},
                "template_profiles": [{"ref": ref, "resolved_version": "0.1.0"}]}
    delta = sup.plan_delta(scs, plan_with(retired), scs, plan_with(successor), catalog=cat)

    sups = delta.get("identity_supersessions") or []
    if not sups:
        probs.append("a renamed pin produced no identity_supersessions row; it is being reported as "
                     "unrelated removal and addition, which reads as 'one profile stopped governing and "
                     "another started'")
    else:
        row = sups[0]
        if row.get("from") != retired or row.get("to") != successor:
            probs.append("the supersession row does not name the rename correctly: %s" % row)
        if not row.get("superseded_by_decision"):
            probs.append("the supersession row carries no decision attribution")
    if any(r.get("ref") == retired for r in (delta.get("removed_refs") or [])):
        probs.append("the retired id is still reported as a plain REMOVAL alongside its supersession")
    if any(a.get("ref") == successor for a in (delta.get("added_refs") or [])):
        probs.append("the successor is still reported as a plain ADDITION alongside its supersession")
    if delta.get("identity_changes"):
        probs.append("a rename was reported as an OPERATION identity change (%s), which classifies the plan "
                     "UNSUPPORTED — a renamed record is the same operation, not a different one"
                     % delta["identity_changes"])
    if not any(successor in ln and retired in ln for ln in sup.describe_delta(delta)):
        probs.append("describe_delta does not explain the rename in one human sentence: %s"
                     % sup.describe_delta(delta))
    return probs


@negative("R23 ordinary interaction explains a real historical operation without asking for an id")
def r23():
    def body(run):
        probs = []
        c = rx.classify(run, ROOT)
        lines = sup.explain(c, wb.load_workspace(run))
        text = "\n".join(lines)
        if "HISTORICAL" not in text:
            probs.append("the explanation does not say the inspection is historical")
        if "unchanged" not in text:
            probs.append("the explanation does not say the earlier operation is preserved")
        if not any(GOVERNING_CONTROL in ln for ln in lines):
            probs.append("the explanation does not name the control that moved")
        offer = "\n".join(rx.offer_lines(run, c, ROOT))
        if "reinspect --state" not in offer:
            probs.append("no way forward is offered")
        for token in ("operation_id", "workspace_id", "-workspace"):
            if token in offer:
                probs.append("the offer asks the user for an internal identifier (%s)" % token)
        # the identity the offer would mint is DERIVED, not requested
        ident = rx.next_identity(run, ROOT)
        for f in ("operation_id", "workspace_id", "ledger_id", "generation", "new_run"):
            if not ident.get(f):
                probs.append("the derived identity omits %s" % f)
        return probs
    return _real_case(ITX_RUN, "R23", body, course=ITX_COURSE)


TESTS = [r01, r02, r03, r04, r05, r06, r07, r08, r09, r10, r11, r12, r13,
         r20, r21, r22, r23, r24, r25]


def main(argv):
    before = _tree_digest(ROOT)
    for t in TESTS:
        t()
    after = _tree_digest(ROOT)
    drift = _diff_digests(before, after)
    _record("negative", "R99 the suite writes nothing into the tracked tree (fixture integrity)",
            ["a validation run modified the tracked tree: %s" % d for d in drift[:8]])
    failed = [r for r in RESULTS if r["problems"]]
    print("validate_v3_reinspection — superseded-plan classification and the reinspection seam")
    print("  %d positive case(s), %d negative case(s)"
          % (sum(1 for r in RESULTS if r["kind"] == "positive"),
             sum(1 for r in RESULTS if r["kind"] == "negative")))
    for r in RESULTS:
        print("  %-4s %-8s %s" % ("FAIL" if r["problems"] else "ok", r["kind"], r["name"]))
        for p in r["problems"]:
            print("        ERROR: %s" % p)
    for s in SKIPPED:
        # GOVERNED SHAPE `SKIPPED[<case_id>]: <reason>` — check:skip_inventory reconciles these against
        # registries/expected_skips.v3.yml. A skip reported only in prose matches nothing.
        print("  %s" % (s if s.startswith("SKIPPED[") else "SKIPPED: %s" % s))
    print("  fixture integrity: %d tracked file(s) hashed before/after; %d difference(s)"
          % (len(before), len(drift)))
    print("RESULT: %d ERROR" % len(failed))
    print("VERDICT: %s" % ("OK" if not failed else "FAIL"))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
