#!/usr/bin/env python3
"""validate_v3_page_observation — the COMPARATIVE SUPERIORITY TEST for the Authoring artifact-observation
layer. Read-only with respect to this repository and to every course.

WHAT IT PROVES, IN FOUR PARTS.

  A. THE OBSERVER IS SOUND AND COURSE-AGNOSTIC. `family_specific_tokens()` is empty for the observer, and the
     detector actually detects a planted token, so "generic" is executable evidence rather than a claim. The
     observation declares itself artifact-derived and leaks no private path or private field name.

  B. THE PROFILE COMPOSITION IS REAL. The control-profile chain resolves base-first, a family child tightens
     what it means to, an advisory value may be relaxed, a STRUCTURAL posture may not be weakened, and every
     resolved expectation names the profile that supplied it. A checker constant that moved into a profile but
     is never read would be no more visible than it was before.

  C. STRONG AND DAMAGED MATERIAL ARE DISTINGUISHED. Every benchmark case is materialized and evaluated, and
     each must come back non-passing on EXACTLY its declared property set. An unexpected extra failure fails
     the test as surely as a missing one, because a checker that flags everything discriminates nothing.

  D. A DECLARATION CANNOT SATISFY A RESTORED CHECK. Asserted three ways: the hollowed-artifact benchmark case
     must fail on every property whose evidence was removed while its declaration stays complete; mutating the
     artifact alone must change the verdict with the declaration held fixed; and mutating the declaration alone
     must change the verdict with the artifact held fixed.

PLUS TWO COMPARISONS AGAINST MATERIAL THIS HARNESS DID NOT AUTHOR, both environment-dependent and both
reported honestly as N/A when unavailable rather than silently skipped:

  E. REAL PRODUCED COURSE WEEKS, read-only and never copied. The strongest produced build must come back
     clean under the family composition, and the observer's corpus measures must reproduce the agreement
     figures recorded in migration/v2-course-quality-model.2026-07-29.yml. This is the only part of the test
     that can show the layer works on material it was not designed against.

  F. A V3-PRODUCED ARTIFACT. The bounded Authoring runtime is executed into off-mirror scratch and its own
     generated page is observed, proving the reconciliation the runtime writes is attributed from the artifact
     (`page_evidence_basis: observed_artifact`) rather than copied from the request.

WHAT A CLEAN RUN DOES NOT MEAN. It does not mean any course is correct, well taught, accessible, licensed, or
releasable. It means the observer sees what is there, the checks compare it against a visible expectation, and
a declaration cannot stand in for the artifact (OPERATING_RULES.md section 9).
"""
import glob
import os
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import yaml  # noqa: E402

import _artifact_observation as ao  # noqa: E402
import _check_accounting as acct  # noqa: E402
import _observed_expectations as exp  # noqa: E402
import _page_benchmarks as bench  # noqa: E402
import check_page_observed_anatomy as anat  # noqa: E402
import check_page_observed_visual_evidence as vis  # noqa: E402
import polish_page_anatomy as pa  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BENCHDIR = os.path.join(ROOT, "examples", "page_observation_benchmarks")

# The real produced courses. OUTSIDE this repository, read-only, never copied, never written.
# Declared as an environment dependency exactly like the frozen v2 root is: a cold checkout of v3 cannot
# contain a separate course tree, so the comparison is reported N/A rather than failed when it is absent.
COURSES_ROOT = os.path.join(os.path.dirname(ROOT), "courses")
REAL_COURSE_EXPECTATIONS = [
    # (build, control profile, expected level-2 agreement, expected counted-visual range)
    ("statistical-inference-build-2026-07-01",
     "control_profile:authoring_weekly_course_page_stats_visual_intensive", 1.00, (3, 8)),
    ("integral-transforms-build-2026-07-10",
     "control_profile:authoring_weekly_course_page_reading_guide_unit_note", 0.93, (4, 5)),
]

RESULTS = []


def case(name):
    def deco(fn):
        RESULTS.append((name, fn))
        return fn
    return deco


# =====================================================================================================
# A. the observer is sound and course-agnostic
# =====================================================================================================
@case("A1 the shared observer contains no course-family identifier, and the detector really detects")
def a1():
    probs = []
    for mod in (ao,):
        toks = mod.family_specific_tokens()
        if toks:
            probs.append("%s carries course-family token(s): %s" % (mod.__name__, toks))
    fd, tmp = tempfile.mkstemp(suffix=".py")
    os.close(fd)
    try:
        with open(tmp, "w", encoding="utf-8") as fh:
            fh.write("X = 'Convention & verification audit'\n")
        if not pa.family_specific_tokens(tmp):
            probs.append("the course-specific-token detector does not detect a planted token")
    finally:
        os.unlink(tmp)
    return probs


@case("A2 the observation is artifact-derived, leaks no private path or field, and refuses a private path")
def a2():
    probs = []
    obs = ao.observe_instructional_file(BENCHDIR, "strong_weekly_note.qmd")
    prov = obs.get("provenance") or {}
    if prov.get("derived_from") != "artifact_bytes_only":
        probs.append("the observation does not declare itself artifact-derived")
    if not prov.get("source_digest"):
        probs.append("the observation carries no source digest, so no record can be tied to this page")
    leaks = pa.observation_private_leaks(obs)
    if leaks:
        probs.append("the instructional observation leaks private material: %s" % leaks)
    for key in prov.get("front_matter_fields") or {}:
        entry = (prov["front_matter_fields"] or {})[key]
        if not isinstance(entry, dict) or "kind" not in entry:
            probs.append("front-matter inventory carries something other than a field shape for %r" % key)
    try:
        ao.observe_instructional_file(BENCHDIR, "assessment_production/secret.qmd")
        probs.append("a private-marked path was not refused")
    except ao.ArtifactObservationError:
        pass
    try:
        ao.observe_instructional_file(BENCHDIR, "../../escape.qmd")
        probs.append("a path escaping the artifact root was not refused")
    except ao.ArtifactObservationError:
        pass
    return probs


@case("A3 a digest is newline-insensitive, so a CRLF checkout cannot fake staleness")
def a3():
    lf = "# T\n\ntext\n"
    if ao.source_digest(lf) != ao.source_digest(lf.replace("\n", "\r\n")):
        return ["the source digest is newline-sensitive: a CRLF checkout would make every record read stale"]
    return []


@case("A4 an unlabelled visual gets a synthesised identity that can never match a declaration")
def a4():
    obs = ao.observe_instructional(
        "p.qmd", "---\ntitle: T\n---\n\n## S\n\n![alt](assets/x.png)\n\ntext about it\n")
    v = (obs["visuals"]["declared"] or [None])[0]
    if v is None:
        return ["an unlabelled markdown image was not observed at all"]
    probs = []
    if v.get("identified"):
        probs.append("an image with no #fig- anchor was marked identified")
    attribution, unattributed, _unplanned = vis.attribute_declared_visuals(
        obs, [{"visual_id": "fig-planned", "caption": ""}])
    if attribution or unattributed != ["fig-planned"]:
        probs.append("a synthesised visual id satisfied a declared id: %s" % attribution)
    return probs


@case("A5 rendered output is observed / absent / not_evaluated, and never defaulted to a pass")
def a5():
    probs = []
    obs = ao.observe_instructional_file(BENCHDIR, "strong_weekly_note.qmd")
    if len(obs["visuals"]["rendered_output_observed"]) != 3 or obs["visuals"]["rendered_output_absent"]:
        probs.append("the strong reference's three local assets should all be observed, got observed=%s absent=%s"
                     % (obs["visuals"]["rendered_output_observed"], obs["visuals"]["rendered_output_absent"]))
    # with probing OFF, existence must be not_evaluated — never absent, and never observed
    off = ao.observe_instructional_file(BENCHDIR, "strong_weekly_note.qmd", probe_assets=False)
    if off["visuals"]["rendered_output_observed"] or off["visuals"]["rendered_output_absent"]:
        probs.append("with probing disabled, existence must be not_evaluated, got observed=%s absent=%s"
                     % (off["visuals"]["rendered_output_observed"], off["visuals"]["rendered_output_absent"]))
    if len(off["visuals"]["rendered_output_not_evaluated"]) != 3:
        probs.append("with probing disabled all three visuals must be not_evaluated, got %s"
                     % off["visuals"]["rendered_output_not_evaluated"])
    # a non-local reference is not_evaluated, not absent
    web = ao.observe_instructional(
        "p.qmd", "## S\n\n![a](https://example.invalid/x.png){#fig-w}\n\ntext\n",
        asset_probe=lambda t: {"status": ao.EVIDENCE_ABSENT, "resolved_path": None, "bytes": None,
                               "reason": "probe should not have been called"})
    st = (web["visuals"]["declared"][0].get("rendered_output") or {}).get("status")
    if st != ao.EVIDENCE_NOT_EVALUATED:
        probs.append("a non-local visual reference must be not_evaluated, got %r" % st)
    return probs


@case("A6 unexecuted plotting code is never rendered evidence, and a paired chunk is not a finding")
def a6():
    probs = []
    lone = ao.observe_instructional(
        "p.qmd", "## S\n\n```{r}\n#| eval: false\nhist(x)\n```\n\nprose\n")
    rows = lone["visuals"]["source_without_output"]
    if not rows or rows[0]["status"] != "source_without_output":
        probs.append("an eval:false plotting chunk with no rendered visual must be source_without_output, got %s"
                     % rows)
    if lone["visuals"]["counts"]["counted_visuals"]:
        probs.append("an unexecuted plotting chunk must not be counted as a visual")
    strong = ao.observe_instructional_file(BENCHDIR, "strong_weekly_note.qmd")
    paired = strong["visuals"]["source_without_output"]
    if not paired or paired[0]["status"] != "paired_with_rendered_visual":
        probs.append("the reference's eval:false chunk is paired with a rendered figure and must not be "
                     "reported, got %s" % paired)
    return probs


# =====================================================================================================
# B. the profile composition is real
# =====================================================================================================
@case("B1 the control-profile composition resolves, tightens, and records every value's provenance")
def b1():
    probs = list(exp.self_test())
    rec = exp.provenance_record(
        "control_profile:authoring_weekly_course_page_stats_visual_intensive",
        exp.resolve_settings("control_profile:authoring_weekly_course_page_stats_visual_intensive"))
    if rec["profile_chain"][0] != "control_profile:base_invariant":
        probs.append("the recorded chain must be base-first, got %s" % rec["profile_chain"])
    groups = {g["group"]: g for g in rec["expectations"]}
    for group in ("page_anatomy", "instructional_extent", "worked_examples", "practice",
                  "learning_outcomes", "visual_evidence", "visual_frequency", "interpretation",
                  "executable_evidence", "cross_week_consistency"):
        if group not in groups:
            probs.append("the expectation provenance record omits group %r" % group)
        elif not groups[group]["value_sources"]:
            probs.append("group %r records no per-value provenance" % group)
    return probs


@case("B2 a required expectation the composition does not supply is not_started, never a code-side default")
def b2():
    """A profile chain that supplies NO expectations must produce unevaluated properties, not passes."""
    probs = []
    tmp = tempfile.mkdtemp()
    try:
        os.makedirs(os.path.join(tmp, "control_profiles"))
        with open(os.path.join(tmp, "control_profiles", "empty.yml"), "w", encoding="utf-8") as fh:
            yaml.safe_dump({"id": "control_profile:empty_for_test", "profile_kind": "base",
                            "inherits": [], "settings": {}}, fh)
        resolved = exp.resolve_settings("control_profile:empty_for_test", root=tmp)
        obs = ao.observe_instructional_file(BENCHDIR, "strong_weekly_note.qmd")
        errors, _warn, props = vis.evaluate(obs, resolved, declared={})
        by = {p["property"]: p for p in props}
        if errors:
            probs.append("an empty composition must not produce structural errors, got %s" % errors)
        for name in ("source_without_output", "visual_frequency"):
            st = acct.normalise(by.get(name, {}).get("status"))
            if st in acct.PASSING:
                probs.append("property %r passed under a composition that supplies no expectation for it "
                             "(status %r) — a missing expectation must never read as a pass" % (name, st))
            if st == "not_started" and not by[name].get("status_reason"):
                probs.append("property %r is not_started with no reason" % name)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return probs


# =====================================================================================================
# C. strong and damaged material are distinguished
# =====================================================================================================
def _run_case(kase, cases, sub):
    scratch = os.path.join(bench.scratch_root(), sub, kase["case_id"])
    root, rel, plan = bench.materialize(kase, scratch, cases=cases)
    a = anat.run_path(root, rel, kase["control_profile"], declared=plan)
    v = vis.run_path(root, rel, kase["control_profile"], declared=plan)
    return a, v


def _not_passing(res):
    return {p["property"] for p in res["properties"]
            if acct.normalise(p["status"]) not in acct.PASSING
            and acct.normalise(p["status"]) != "not_applicable"}


@case("C1 every benchmark case is distinguished on exactly its declared property set")
def c1():
    probs = []
    cases = bench.load_cases()
    rows = cases.get("cases") or []
    if len(rows) < 10:
        probs.append("the benchmark corpus is suspiciously small (%d cases); the superiority test needs the "
                     "declared failure modes" % len(rows))
    strong_seen = 0
    for kase in rows:
        cid = kase["case_id"]
        try:
            a, v = _run_case(kase, cases, "validator")
        except Exception as e:                                                       # noqa: BLE001
            probs.append("%s: %s: %s" % (cid, type(e).__name__, e))
            continue
        want_a = set((kase.get("expect") or {}).get("anatomy_properties_not_passing") or [])
        want_v = set((kase.get("expect") or {}).get("visual_properties_not_passing") or [])
        got_a, got_v = _not_passing(a), _not_passing(v)
        if got_a != want_a:
            probs.append("%s anatomy: expected %s, got %s" % (cid, sorted(want_a), sorted(got_a)))
        if got_v != want_v:
            probs.append("%s visual: expected %s, got %s" % (cid, sorted(want_v), sorted(got_v)))
        for res, label in ((a, "anatomy"), (v, "visual")):
            probs.extend("%s %s: %s" % (cid, label, f)
                         for f in acct.property_findings(res["receipt_entry"]["check"],
                                                         res["receipt_entry"]))
        if kase.get("kind") == "strong":
            strong_seen += 1
            if a["errors"] or v["errors"]:
                probs.append("%s: the STRONG reference produced structural error(s): %s / %s"
                             % (cid, a["errors"], v["errors"]))
    if not strong_seen:
        probs.append("the benchmark corpus declares no STRONG case, so there is nothing to distinguish from")
    return probs


@case("C2 every declared failure mode in the mission is covered by at least one benchmark case")
def c2():
    """The required failure modes, asserted against the corpus so a mode cannot quietly disappear."""
    required = {
        "insufficient instructional substance": "instructional_extent",
        "missing expected section": "page_anatomy",
        "declared visual with no real output": "visual_source_vs_rendered",
        "plotting source without rendered evidence": "source_without_output",
        "visual without interpretation": "interpretation_cues",
        "missing worked example": "worked_examples",
        "missing practice component": "practice",
        "missing or unobservable learning outcomes": "learning_outcomes",
    }
    cases = bench.load_cases()
    declared = set()
    for kase in cases.get("cases") or []:
        e = kase.get("expect") or {}
        declared |= set(e.get("anatomy_properties_not_passing") or [])
        declared |= set(e.get("visual_properties_not_passing") or [])
    return ["no benchmark case exercises %r (property %r)" % (mode, prop)
            for mode, prop in sorted(required.items()) if prop not in declared]


# =====================================================================================================
# D. a declaration cannot satisfy a restored check
# =====================================================================================================
@case("D1 a rich declaration over a hollowed artifact fails on every property whose evidence was removed")
def d1():
    probs = []
    cases = bench.load_cases()
    kase = next((k for k in (cases.get("cases") or [])
                 if k["case_id"] == "declaration_only_cannot_satisfy"), None)
    if kase is None:
        return ["the anti-tautology benchmark case is missing from the corpus"]
    a, v = _run_case(kase, cases, "validator")
    # FINDINGS, not exit code. Since 2026-07-30 an anatomy profile that is not `lifecycle: active` reports its
    # role expectations at ADVISORY posture, so a case pinned to a `proposed` profile produces warnings rather
    # than errors. That demotion is the point: an unratified standard reports and does not reject. What must
    # NEVER change is that the properties come back NON-PASSING — a declaration must not be able to satisfy
    # them at any posture — so the assertion is on the findings and the property ledger, not on severity.
    if not (a["errors"] or a["warnings"]):
        probs.append("the hollowed artifact produced NO anatomy finding at all while its declaration "
                     "remained complete — a declaration is satisfying a check")
    for name in ("learning_outcomes", "worked_examples", "practice", "page_anatomy"):
        row = next((p for p in a["properties"] if p["property"] == name), None)
        st = acct.normalise((row or {}).get("status"))
        if st in acct.PASSING:
            probs.append("property %r PASSED on an artifact from which it was removed (status %r)" % (name, st))
        # ...and where the finding WAS demoted, the demotion must be visible on the row. A severity that
        # quietly changed would be worse than one that blocked wrongly.
        if row is not None and st == "warning" and not row.get("posture_downgraded_because_profile_unratified"):
            probs.append("property %r was reported advisory without recording WHY — a posture that changes "
                         "silently is indistinguishable from an expectation that was never structural" % name)
    st = acct.normalise(next((p["status"] for p in v["properties"]
                              if p["property"] == "declared_visual_observed"), None))
    if st in acct.PASSING:
        probs.append("three declared visuals were reported observed on an artifact carrying none")
    return probs


@case("D2 holding the declaration fixed, mutating the ARTIFACT changes the verdict")
def d2():
    probs = []
    cases = bench.load_cases()
    strong = next(k for k in cases["cases"] if k["case_id"] == "strong_reference")
    damaged = dict(strong)
    damaged["case_id"] = "d2_artifact_mutated"
    damaged["mutations"] = [{"op": "delete_section", "label": "Learning goals"}]
    a_ok, _v_ok = _run_case(strong, cases, "validator-d2")
    a_bad, _v_bad = _run_case(damaged, cases, "validator-d2")
    if _not_passing(a_ok):
        probs.append("the unmutated reference should be clean, got %s" % sorted(_not_passing(a_ok)))
    if "learning_outcomes" not in _not_passing(a_bad):
        probs.append("removing the outcomes from the ARTIFACT, with the declaration unchanged, did not "
                     "change the learning-outcome verdict")
    return probs


@case("D3 holding the artifact fixed, mutating the DECLARATION changes the verdict")
def d3():
    probs = []
    cases = bench.load_cases()
    strong = next(k for k in cases["cases"] if k["case_id"] == "strong_reference")
    over = dict(strong)
    over["case_id"] = "d3_declaration_mutated"
    over["plan_overrides"] = {"learning_outcomes": ["a"] * 12}
    a_bad, _v = _run_case(over, cases, "validator-d3")
    if "learning_outcomes" not in _not_passing(a_bad):
        probs.append("declaring twelve outcomes against a page that states five did not change the verdict — "
                     "the declared-versus-observed reconciliation is not live")
    return probs


@case("D4 an observation is never taken from the declaration: the observed record carries no plan field")
def d4():
    probs = []
    cases = bench.load_cases()
    kase = next(k for k in cases["cases"] if k["case_id"] == "declaration_only_cannot_satisfy")
    root, rel, plan = bench.materialize(kase, os.path.join(bench.scratch_root(), "validator-d4",
                                                           kase["case_id"]), cases=cases)
    obs = ao.observe_instructional_file(root, rel)
    blob = yaml.safe_dump(obs, allow_unicode=True)
    for declared_id in [x["visual_id"] for x in (plan.get("visual_artifacts") or [])]:
        if declared_id in blob:
            probs.append("the observation of a figure-free artifact mentions declared visual id %r — the "
                         "observed record has absorbed the declaration" % declared_id)
    for outcome in (plan.get("learning_outcomes") or [])[:2]:
        if str(outcome)[:30] in blob:
            probs.append("the observation mentions a declared outcome string — the observed record has "
                         "absorbed the declaration")
    return probs


# =====================================================================================================
# E. real produced course weeks (environment-dependent, read-only, never copied)
# =====================================================================================================
def _courses_available():
    return os.path.isdir(COURSES_ROOT)


@case("E1 the strongest produced build passes every property it can, and reports one TRUE finding")
def e1():
    """The reference produced week, measured against the strictest composition.

    IT IS NOT ASSERTED CLEAN, AND THAT IS THE POINT. Every structural property passes except one:
    `executable_claim_evidence` reports a finding, because the page states concrete numbers ($n=36$,
    $\\bar{x}=49.8$, $z=1.92$, $p\\approx0.0548$) and the course carries NO execution-evidence records at all
    — it has no `_state/execution_evidence/` directory. That finding is TRUE about the produced corpus, it is
    exactly what v2's always-on claim obligation existed to surface, and v3 could not see it until this
    tranche because the claim list was author-supplied.

    So the assertion is precise: this ONE property must be non-passing and every other property must pass.
    Asserting the week clean would have required either weakening the detector or pretending the finding was
    not there; asserting it broadly broken would overstate what was found.
    """
    if not _courses_available():
        return ["N/A: the produced course tree is not reachable at %s" % COURSES_ROOT]
    probs = []
    build = "statistical-inference-build-2026-07-01"
    root = os.path.join(COURSES_ROOT, build)
    if not os.path.isdir(root):
        return ["N/A: %s is not present" % build]
    rel = "notes/week-08-hypothesis-tests-and-p-values.qmd"
    profile = "control_profile:authoring_weekly_course_page_stats_visual_intensive"
    a = anat.run_path(root, rel, profile)
    v = vis.run_path(root, rel, profile)
    if a["errors"]:
        probs.append("the reference produced week reports structural anatomy error(s): %s" % a["errors"])
    got_v = _not_passing(v)
    # TWO properties, and both for the same root cause: the course carries no execution-evidence records at
    # all. `executable_claim_evidence` reports the MISSING record; `claim_evidence_integrity` reports that
    # attribution therefore could not be evaluated (not_started, never a pass). Keeping them separate is the
    # point — one says "there is no evidence", the other says "so nothing could be attributed".
    if got_v != {"executable_claim_evidence", "claim_evidence_integrity"}:
        probs.append("expected exactly the two claim properties to be non-passing (the course carries no "
                     "execution-evidence records), got %s" % sorted(got_v))
    integrity = next((p for p in v["properties"] if p["property"] == "claim_evidence_integrity"), {})
    if acct.normalise(integrity.get("status")) != "not_started":
        probs.append("with no evidence record at all, claim attribution must be not_started rather than "
                     "asserted either way, got %r" % integrity.get("status"))
    if _not_passing(a):
        probs.append("expected every anatomy property to pass on the reference produced week, got %s"
                     % sorted(_not_passing(a)))
    if os.path.isdir(os.path.join(root, "_state", "execution_evidence")):
        probs.append("this build now HAS an execution-evidence directory, so the recorded reason for the "
                     "expected finding no longer holds and this case needs revisiting")
    obs = a["observation"]
    if len(obs["visuals"]["rendered_output_observed"]) != 8:
        probs.append("expected all 8 of the week's figures to resolve, got %s"
                     % len(obs["visuals"]["rendered_output_observed"]))
    if obs["visuals"]["rendered_output_absent"]:
        probs.append("a produced week references a figure that does not exist: %s"
                     % obs["visuals"]["rendered_output_absent"])
    swo = [r for r in obs["visuals"]["source_without_output"] if r["status"] == "source_without_output"]
    if swo:
        probs.append("the reference week's paired eval:false chunk was misreported as "
                     "source_without_output: %s" % swo)
    return probs


@case("E2 the observer reproduces the recorded corpus measures for two materially different families")
def e2():
    if not _courses_available():
        return ["N/A: the produced course tree is not reachable at %s" % COURSES_ROOT]
    probs = []
    for build, profile, want_agreement, want_visual_range in REAL_COURSE_EXPECTATIONS:
        root = os.path.join(COURSES_ROOT, build)
        if not os.path.isdir(root):
            probs.append("N/A: %s is not present" % build)
            continue
        rels = sorted("notes/" + os.path.basename(p)
                      for p in glob.glob(os.path.join(root, "notes", "week-*.qmd")))
        if not rels:
            probs.append("N/A: %s carries no weekly notes" % build)
            continue
        resolved = exp.resolve_settings(profile, root=ROOT)
        _path, anatomy = exp.anatomy_profile_path(resolved, root=ROOT)
        corpus = ao.observe_corpus(root, rels, profile=anatomy)
        if corpus["shape_basis"] != "role_sequence":
            probs.append("%s: a profile was supplied so agreement must use the role-sequence basis, got %r"
                         % (build, corpus["shape_basis"]))
        got = round(corpus["level_2_count_agreement"], 2)
        if got != want_agreement:
            probs.append("%s: recorded level-2 agreement is %.2f, observer reports %.2f — the migration "
                         "record and the observer disagree" % (build, want_agreement, got))
        lo, hi = corpus["visual_range"]
        if (lo, hi) != want_visual_range:
            probs.append("%s: recorded counted-visual range is %s, observer reports %s"
                         % (build, list(want_visual_range), [lo, hi]))
        absent = sum(len(o["visuals"]["rendered_output_absent"]) for o in corpus["observations"])
        if absent:
            probs.append("%s: %d figure reference(s) resolve to no file" % (build, absent))
    return probs


@case("E3 the reading-guide family's one divergent unit is its documented exception, not a defect")
def e3():
    if not _courses_available():
        return ["N/A: the produced course tree is not reachable at %s" % COURSES_ROOT]
    root = os.path.join(COURSES_ROOT, "integral-transforms-build-2026-07-10")
    if not os.path.isdir(root):
        return ["N/A: the reading-guide-family build is not present"]
    resolved = exp.resolve_settings("control_profile:authoring_weekly_course_page_reading_guide_unit_note", root=ROOT)
    _p, anatomy = exp.anatomy_profile_path(resolved, root=ROOT)
    rels = sorted("notes/" + os.path.basename(p)
                  for p in glob.glob(os.path.join(root, "notes", "week-*.qmd")))
    corpus = ao.observe_corpus(root, rels, profile=anatomy)
    divergences = corpus["divergences"]
    if len(divergences) != 1:
        return ["expected exactly one divergent unit in the reading-guide family, got %d: %s"
                % (len(divergences), [d["artifact"] for d in divergences])]
    d = divergences[0]
    excused = set()
    for exc in (anatomy.get("permitted_exceptions") or []):
        excused |= set(exc.get("excuses_roles") or [])
    missing = set(d["missing_from_modal_shape"])
    if not missing or not missing.issubset(excused):
        return ["the divergent unit %s is missing %s, which the profile's permitted exceptions do not excuse "
                "(%s) — the observer would be reporting a defect where the profile records a design"
                % (d["artifact"], sorted(missing), sorted(excused))]
    return []


# =====================================================================================================
# F. a v3-produced artifact
# =====================================================================================================
@case("F1 the bounded Authoring runtime's own generated page is observed, not declared")
def f1():
    probs = []
    fixture = os.path.join(ROOT, "examples", "authoring_rich_course_fixture")
    if not os.path.isfile(os.path.join(fixture, "request.rich.yml")):
        return ["N/A: the rich-course fixture request is not present"]
    target = os.path.join(bench.scratch_root(), "v3-produced")
    os.makedirs(target, exist_ok=True)
    course = os.path.join(target, "generated-synthetic-rich-course")
    if os.path.exists(course):
        shutil.rmtree(course, ignore_errors=True)
    proc = subprocess.run(
        [sys.executable, os.path.join(ROOT, "scripts", "authoring_cli.py"), "execute",
         "--request", "request.rich.yml", "--input-root", fixture, "--target-root", target],
        cwd=ROOT, capture_output=True, text=True, errors="replace")
    if proc.returncode != 0:
        return ["N/A: the bounded Authoring runtime could not execute here (exit %d): %s"
                % (proc.returncode, ((proc.stderr or proc.stdout) or "").strip().splitlines()[-1:] )]
    recs = sorted(glob.glob(os.path.join(course, "_state", "authoring", "visual_reconciliation", "*.yml")))
    if not recs:
        return ["the produced candidate carries no visual-reconciliation record"]
    observed_any = False
    for path in recs:
        with open(path, encoding="utf-8") as fh:
            rec = yaml.safe_load(fh) or {}
        if rec.get("page_evidence_basis") != "observed_artifact":
            probs.append("%s: page_evidence_basis is %r, so the runtime did not observe its own page"
                         % (os.path.basename(path), rec.get("page_evidence_basis")))
            continue
        if not rec.get("observed_source_digest"):
            probs.append("%s: the reconciliation carries no observed source digest" % os.path.basename(path))
        for vid in rec.get("page_visual_ids") or []:
            observed_any = True
            signal = ((rec.get("attribution") or {}).get(vid) or {}).get("signal")
            if signal not in ("anchor_or_id", "asset_target_path", "caption_fragment"):
                probs.append("%s: declared visual %r was attributed by %r, which is not an artifact signal"
                             % (os.path.basename(path), vid, signal))
    if not observed_any:
        probs.append("no declared visual was attributed from a produced page, so the observed path was not "
                     "actually exercised")
    # THE NEGATIVE. Strip the image out of a produced page and re-observe: the attribution must collapse.
    pages = sorted(glob.glob(os.path.join(course, "notes", "week-*.qmd")))
    tampered = None
    for page in pages:
        with open(page, encoding="utf-8") as fh:
            text = fh.read()
        if "![" in text:
            tampered = page
            stripped = "\n".join(ln for ln in text.splitlines() if not ln.lstrip().startswith("!["))
            with open(page, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(stripped + "\n")
            break
    if tampered is None:
        probs.append("no produced page carried an image, so the negative could not be exercised")
    else:
        rel = os.path.relpath(tampered, course).replace(os.sep, "/")
        obs = ao.observe_instructional_file(course, rel)
        plan_id = None
        for path in recs:
            with open(path, encoding="utf-8") as fh:
                rec = yaml.safe_load(fh) or {}
            if rec.get("observed_page_ref") == rel:
                plan_id = (rec.get("visual_plan_ids") or [None])[0]
        if plan_id:
            attribution, unattributed, _unplanned = vis.attribute_declared_visuals(
                obs, [{"visual_id": plan_id}])
            if attribution or unattributed != [plan_id]:
                probs.append("after the image was removed from a produced page, the declared visual %r was "
                             "STILL attributed (%s) — the page side is not observational" % (plan_id, attribution))
    return probs


# =====================================================================================================
# G. THE ORDINARY GOVERNED AUTHORING PATH
#
# Everything above tests the observation layer and its checks directly. This section tests the thing the
# integration is actually for: that a NORMAL bounded Authoring run resolves the checks, invokes them over the
# page it just wrote, discharges them per property, and cannot close without them.
# =====================================================================================================
RICH_FIXTURE = os.path.join(ROOT, "examples", "authoring_rich_course_fixture")
_ORDINARY_RUNS = {}


def _run_ordinary(label, request_mutator=None):
    """Execute the bounded Authoring CLI into off-mirror scratch and return (returncode, output, course_root).

    `request_mutator` receives the parsed request and may change it, which is how the negative cases damage
    exactly one thing. The mutated request is written into the scratch input root, never into the repository.
    """
    if label in _ORDINARY_RUNS:
        return _ORDINARY_RUNS[label]
    base = os.path.join(bench.scratch_root(), "ordinary", label)
    inp, target = os.path.join(base, "input"), os.path.join(base, "target")
    os.makedirs(inp, exist_ok=True)
    os.makedirs(target, exist_ok=True)
    for name in sorted(os.listdir(RICH_FIXTURE)):
        src = os.path.join(RICH_FIXTURE, name)
        dst = os.path.join(inp, name)
        if os.path.isdir(src):
            for asset in sorted(os.listdir(src)):
                os.makedirs(dst, exist_ok=True)
                shutil.copyfile(os.path.join(src, asset), os.path.join(dst, asset))
        else:
            shutil.copyfile(src, dst)
    request_path = os.path.join(inp, "request.rich.yml")
    with open(request_path, encoding="utf-8") as fh:
        request = yaml.safe_load(fh)
    if request_mutator is not None:
        request_mutator(request)
    with open(request_path, "w", encoding="utf-8", newline="\n") as fh:
        yaml.safe_dump(request, fh, sort_keys=False, allow_unicode=True, width=4000)
    course = os.path.join(target, str((request.get("output") or {}).get("course_root") or "course"))
    if os.path.exists(course):
        shutil.rmtree(course, ignore_errors=True)
    proc = subprocess.run(
        [sys.executable, os.path.join(ROOT, "scripts", "authoring_cli.py"), "execute",
         "--request", "request.rich.yml", "--input-root", inp, "--target-root", target],
        cwd=ROOT, capture_output=True, text=True, errors="replace")
    out = (proc.stdout or "") + (proc.stderr or "")
    _ORDINARY_RUNS[label] = (proc.returncode, out, course)
    return _ORDINARY_RUNS[label]


def _receipt(course):
    path = os.path.join(course, "_state", "authoring", "runtime_receipt.yml")
    if not os.path.isfile(path):
        return None
    with open(path, encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def _resolved_plan(course, operation="author_week_slice"):
    path = os.path.join(course, "_state", "resolution", operation, "resolved_run_plan.yml")
    if not os.path.isfile(path):
        return None
    with open(path, encoding="utf-8") as fh:
        return yaml.safe_load(fh)


OBSERVED_CHECKS = ("check:page_observed_anatomy", "check:page_observed_visual_evidence")


@case("G1 a normal governed Authoring run resolves, invokes, and discharges both observed checks")
def g1():
    rc, out, course = _run_ordinary("clean")
    if rc != 0:
        return ["the ordinary Authoring run did not complete: %s" % out.strip().splitlines()[-3:]]
    probs = []
    plan = _resolved_plan(course)
    if plan is None:
        return ["the run wrote no resolved run plan for author_week_slice"]
    pinned = {str(c.get("ref")) for c in (plan.get("checks") or [])}
    for cid in OBSERVED_CHECKS:
        if cid not in pinned:
            probs.append("the resolver did not pin %s into the run plan" % cid)
    receipt = _receipt(course)
    if receipt is None:
        return probs + ["the run wrote no runtime receipt"]
    entries = [e for e in receipt.get("checks") or [] if e.get("check") in OBSERVED_CHECKS]
    if not entries:
        probs.append("the receipt carries no observed-evidence discharge record at all")
    for entry in entries:
        if not entry.get("properties"):
            probs.append("%s discharged with no per-property block" % entry["check"])
        probs.extend(acct.property_findings(entry["check"], entry))
        for row in entry.get("properties") or []:
            if not str(row.get("evidence_ref") or "").strip():
                probs.append("%s property %r carries no evidence reference"
                             % (entry["check"], row.get("property")))
    # the run's own expectation provenance must be present, chained, and attributed
    prov = receipt.get("observed_expectation_resolution")
    if not prov:
        probs.append("the receipt carries no observed_expectation_resolution record")
    else:
        if (prov.get("profile_chain") or [None])[0] != "control_profile:base_invariant":
            probs.append("the receipt's expectation chain does not start at the base invariant profile")
        if prov.get("selected_control_profile") != \
                "control_profile:authoring_weekly_course_page_v3_generated_draft":
            probs.append("the receipt records an unexpected selected composition: %r"
                         % prov.get("selected_control_profile"))
    # declared-vs-discharged must reconcile clean over the REAL plan and receipt
    findings, _ledger = acct.reconcile(plan.get("checks") or [], receipt.get("checks") or [])
    probs.extend("declared-vs-discharged: %s" % f for f in findings
                 if any(cid in f for cid in OBSERVED_CHECKS))
    return probs


@case("G2 removing either observed checker's discharge record blocks closure")
def g2():
    """The closure mechanism, exercised on the REAL plan and receipt rather than on a synthetic pair."""
    rc, _out, course = _run_ordinary("clean")
    if rc != 0:
        return ["N/A: the clean ordinary run is unavailable"]
    plan, receipt = _resolved_plan(course), _receipt(course)
    if plan is None or receipt is None:
        return ["N/A: the clean run produced no plan/receipt"]
    probs = []
    for cid in OBSERVED_CHECKS:
        stripped = [e for e in receipt["checks"] if e.get("check") != cid]
        findings, ledger = acct.reconcile(plan.get("checks") or [], stripped)
        if not any(cid in f and "evidence_missing" in f for f in findings):
            probs.append("removing %s from the receipt did NOT produce an evidence_missing finding — a "
                         "declared check with no discharge record must block closure" % cid)
        row = next((r for r in ledger if r["check"] == cid), None)
        if row is None or row.get("status") != "evidence_missing":
            probs.append("the ledger does not mark %s evidence_missing after its record was removed" % cid)
    # ...and the focused runtime checker refuses the tampered receipt too
    import check_authoring_runtime as runtime_check
    tampered = dict(receipt)
    tampered["checks"] = [e for e in receipt["checks"] if e.get("check") not in OBSERVED_CHECKS]
    path = os.path.join(course, "_state", "authoring", "runtime_receipt.yml")
    with open(path, encoding="utf-8") as fh:
        original = fh.read()
    try:
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            yaml.safe_dump(tampered, fh, sort_keys=False, allow_unicode=True, width=4000)
        errs = runtime_check.validate_path(course)
        if not any("page_observed" in e for e in errs):
            probs.append("check:authoring_runtime accepted a receipt with both observed-evidence discharges "
                         "removed: %s" % errs[:3])
    finally:
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(original)
    return probs


@case("G3 damaging the produced ARTIFACT flips the verdict with the declaration untouched")
def g3():
    rc, _out, course = _run_ordinary("clean")
    if rc != 0:
        return ["N/A: the clean ordinary run is unavailable"]
    probs = []
    pages = sorted(glob.glob(os.path.join(course, "notes", "week-*.qmd")))
    target = None
    for page in pages:
        with open(page, encoding="utf-8") as fh:
            text = fh.read()
        if "![" in text:
            target = (page, text)
            break
    if target is None:
        return ["no produced page carried an image, so the artifact-damage negative could not run"]
    page, original = target
    rel = os.path.relpath(page, course).replace(os.sep, "/")
    profile = "control_profile:authoring_weekly_course_page_v3_generated_draft"
    plan_path = os.path.join(course, "_authoring", "visual_plans",
                             os.path.basename(page).replace(".qmd", ".yml"))
    declared = {}
    if os.path.isfile(plan_path):
        with open(plan_path, encoding="utf-8") as fh:
            vp = yaml.safe_load(fh) or {}
        declared = {"visual_artifacts": [{"visual_id": vp.get("visual_id"),
                                          "asset_target_path": vp.get("asset_target_path"),
                                          "caption": vp.get("caption")}]}
    before = vis.run_path(course, rel, profile, declared=declared)
    if _not_passing(before):
        probs.append("the undamaged produced page should be clean, got %s" % sorted(_not_passing(before)))
    try:
        stripped = "\n".join(ln for ln in original.splitlines() if not ln.lstrip().startswith("!["))
        with open(page, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(stripped + "\n")
        after = vis.run_path(course, rel, profile, declared=declared)
        got = _not_passing(after)
        if "declared_visual_observed" not in got:
            probs.append("removing the figure from the produced ARTIFACT, with the declaration unchanged, did "
                         "not change the verdict (got %s) — the page side is not observational" % sorted(got))
        if not after["errors"]:
            probs.append("the damaged artifact produced no structural error, so the run would still close")
    finally:
        with open(page, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(original)
    return probs


@case("G4 changing the selected profile changes the applicable expectations, with provenance")
def g4():
    probs = []
    draft = exp.resolve_settings("control_profile:authoring_weekly_course_page_v3_generated_draft")
    live = exp.resolve_settings("control_profile:authoring_weekly_course_page")
    stats = exp.resolve_settings("control_profile:authoring_weekly_course_page_stats_visual_intensive")
    trio = [("generated draft", draft, 120), ("live default", live, 2400), ("stats family", stats, 2500)]
    for label, resolved, want in trio:
        got = exp.value(resolved, "instructional_extent", "minimum_prose_words")
        if got != want:
            probs.append("%s composition should resolve extent %s, got %r" % (label, want, got))
    if len({exp.source_of(r, "instructional_extent", "minimum_prose_words") for _l, r, _w in trio}) != 3:
        probs.append("the three compositions must attribute their extent value to three DIFFERENT profiles, "
                     "otherwise the provenance is not really recorded")
    # the anatomy profile actually changes too, which is what makes the expectations *applicable* differently
    anat_ids = {exp.value(r, "page_anatomy", "anatomy_profile") for _l, r, _w in trio}
    if len(anat_ids) < 2:
        probs.append("changing the composition did not change the selected anatomy profile: %s" % anat_ids)
    # ...and every structural expectation is IDENTICAL across all three, which is the other half of the claim
    for group, key in (("worked_examples", "minimum_instances"),
                       ("practice", "independent_practice_required"),
                       ("learning_outcomes", "declared_outcomes_must_appear_on_page"),
                       ("visual_evidence", "declared_visual_must_be_observed_in_artifact"),
                       ("visual_evidence", "local_output_asset_must_resolve"),
                       ("visual_evidence", "source_without_output_reported"),
                       ("claim_evidence_integrity", "blanket_anchor_distinct_line_limit"),
                       ("claim_evidence_integrity", "numeric_tolerance_relative_max"),
                       ("evidence_observation_policy", "final_rendering_inspected"),
                       ("evidence_observation_policy", "code_execution_performed")):
        vals = {exp.value(r, group, key) for _l, r, _w in trio}
        if len(vals) != 1:
            probs.append("structural expectation %s.%s differs across compositions (%s) — a family choice "
                         "must not move a structural invariant" % (group, key, vals))
    return probs


@case("G5 a profile child cannot relax a structural expectation, by posture or by value")
def g5():
    probs = []
    tmp = tempfile.mkdtemp()
    try:
        os.makedirs(os.path.join(tmp, "control_profiles"))
        parent = {"id": "control_profile:g5_parent", "profile_kind": "base", "inherits": [],
                  "settings": {"worked_examples": {"posture": "structural", "minimum_instances": 1},
                               "practice": {"posture": "structural", "independent_practice_required": True}}}
        with open(os.path.join(tmp, "control_profiles", "parent.yml"), "w", encoding="utf-8") as fh:
            yaml.safe_dump(parent, fh)
        attempts = [
            ("turn a structural flag off",
             {"practice": {"posture": "structural", "independent_practice_required": False}}),
            ("lower a structural minimum",
             {"worked_examples": {"posture": "structural", "minimum_instances": 0}}),
            ("downgrade the posture and then relax",
             {"worked_examples": {"posture": "advisory", "minimum_instances": 0}}),
        ]
        for label, settings in attempts:
            with open(os.path.join(tmp, "control_profiles", "child.yml"), "w", encoding="utf-8") as fh:
                yaml.safe_dump({"id": "control_profile:g5_child", "profile_kind": "child",
                                "inherits": ["control_profile:g5_parent"], "settings": settings}, fh)
            try:
                exp.resolve_settings("control_profile:g5_child", root=tmp)
                probs.append("a child was allowed to %s — a structural invariant must not be relaxable by a "
                             "child" % label)
            except exp.ExpectationError:
                pass
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    # and the SHIPPED generated-draft child, which relaxes several advisory values, keeps every structural one
    draft = exp.resolve_settings("control_profile:authoring_weekly_course_page_v3_generated_draft")
    for group, key in (("worked_examples", "minimum_instances"),
                       ("practice", "independent_practice_required"),
                       ("learning_outcomes", "required_on_page"),
                       ("visual_evidence", "local_output_asset_must_resolve"),
                       ("visual_evidence", "declared_visual_must_be_observed_in_artifact")):
        if exp.source_of(draft, group, key) != "control_profile:authoring_weekly_course_page":
            probs.append("the generated-draft child overrode structural %s.%s, which it must inherit"
                         % (group, key))
    # The claim-integrity thresholds moved OUT of the course-style layer (2026-07-30). They must now reach
    # this child from the BASE profile, and the group must be locked rather than merely structural — the
    # posture guard recognises a lowered number, and two of these four are ceilings.
    for key in ("minimum_anchor_length", "blanket_anchor_distinct_line_limit",
                "numeric_tolerance_relative_max", "numeric_tolerance_absolute_floor"):
        if exp.source_of(draft, "claim_evidence_integrity", key) != "control_profile:base_invariant":
            probs.append("claim_evidence_integrity.%s must reach every composition from the BASE invariant "
                         "profile, got %r" % (key, exp.source_of(draft, "claim_evidence_integrity", key)))
    if not exp.is_invariant_layer(draft, "claim_evidence_integrity"):
        probs.append("claim_evidence_integrity must resolve as a locked invariant evidence-policy layer")
    return probs


@case("G6 an ordinary run whose evidence record cites an unattributable anchor is REFUSED")
def g6():
    """End-to-end claim integrity: the failure must stop the run and name the specific state."""
    def damage(request):
        weeks = request.get("weeks") or []
        if not weeks:
            raise AssertionError("the rich fixture declares no weeks")
        week = weeks[0]
        # put a concrete numeric promise into the page the runtime will write...
        week["worked_example"] = (str(week.get("worked_example") or "") +
                                 " The synthetic run lands near 2.04 with n = 12 per group.")
        # ...and attach an evidence record whose anchor appears nowhere in the produced page.
        week["executable_claims_mode"] = "required"
        week["executable_claims_evidence"] = {
            "schema_type": "executable_claims_evidence",
            "page_ref": "notes/%s.qmd" % week.get("slug"),
            "runtime": "not run", "seed_policy": "not applicable", "run_date": "not run",
            "runner": "synthetic negative fixture", "extraction": "not applicable",
            "computed_evidence_status": "computed_and_reproduced",
            "correctness_signoff_status": "pending_human_review",
            "boundary_statement": "PRIVATE evidence record; no key, solution, or grading content.",
            "executable_claims_mode": "required",
            "records": [{"claim_id": "c1", "anchor": "a phrase that appears on no produced page",
                         "claimed_value": 2.04, "tolerance": 0.01, "status": "matches"}],
        }
    rc, out, _course = _run_ordinary("bad_anchor", damage)
    if rc == 0:
        return ["the ordinary run COMPLETED with an evidence record citing an unattributable anchor — a "
                "claim-integrity failure must block closure"]
    probs = []
    if "claim_evidence_integrity" not in out and "anchor_not_on_page" not in out:
        probs.append("the refusal does not name the claim-integrity failure: %s" % out.strip()[-400:])
    if "anchor_not_on_page" not in out:
        probs.append("the refusal does not name the SPECIFIC state (anchor_not_on_page): %s"
                     % out.strip()[-400:])
    return probs


# =====================================================================================================
def main(argv=None):
    import argparse
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--quiet", action="store_true")
    a = ap.parse_args(argv)
    print("=== v3 page-observation comparative superiority test (read-only) ===")
    print("root: %s" % ROOT)
    print("produced courses: %s\n" % (COURSES_ROOT if _courses_available() else "NOT REACHABLE (parts E1-E3 N/A)"))
    failures, na = 0, 0
    for name, fn in RESULTS:
        try:
            probs = fn() or []
        except Exception as e:                                                       # noqa: BLE001
            probs = ["raised %s: %s" % (type(e).__name__, e)]
        skipped = [p for p in probs if str(p).startswith("N/A")]
        real = [p for p in probs if not str(p).startswith("N/A")]
        if skipped and not real:
            na += 1
            print("  N/A   %s" % name)
            for p in skipped:
                print("        %s" % p)
            continue
        if real:
            failures += 1
            print("  FAIL  %s" % name)
            for p in real:
                print("        %s" % p)
        else:
            print("  PASS  %s" % name)
    print("")
    print("=== summary ===")
    print("  %d case(s): %d passed, %d failed, %d not applicable here"
          % (len(RESULTS), len(RESULTS) - failures - na, failures, na))
    if na:
        print("  NOT APPLICABLE cases did not run and are NOT counted as clean: 'we could not look' and "
              "'we looked and it was fine' are different claims.")
    print("RESULT: %d FAILURE" % failures)
    print("VERDICT: %s" % ("OK (the observer sees what is there and a declaration cannot stand in for the "
                           "artifact — EVIDENCE, not certification)" if not failures else "FAIL"))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
