#!/usr/bin/env python3
"""validate_v3_profile_calibration — the CALIBRATION test for the live weekly-course Authoring profiles.

A control profile that has never met a real page is a proposal. This validator is what makes the proposals
checkable, and it asks the five questions a calibration pass has to survive:

  A. THE INVARIANT EVIDENCE-POLICY LAYER IS ACTUALLY LOCKED. The claim-integrity thresholds reach every
     composition from the base profile, and no descendant can re-declare them — in EITHER direction. The
     direction matters: two of the four are CEILINGS, so weakening them reads as a tightening to the
     resolver's no-weakening guard, which is precisely why a posture was not sufficient to hold them.

  B. A COMPOSITION THAT CANNOT GOVERN A WEEKLY ARTIFACT SAYS SO, LOUDLY. `control_profile:base_invariant`
     resolves cleanly, pins every invariant control, supplies a full evidence-integrity floor, and supplies
     NO page-construction expectation. Preflighting a real page through it must produce a named, blocking,
     human-reserved SELECTION decision with a menu of capable compositions — never a silent run of
     `not_started` rows, and never a defaulted profile.

  C. THE PROFILES DETECT DEGRADATION THEY WERE NOT BUILT AGAINST. Real published pages are copied to
     off-mirror scratch and damaged by named mutations, and each damaged copy must come back non-passing on
     EXACTLY the property its mutation removed. The undamaged copy must come back clean on those same
     properties. A profile that passes every page of the corpus it was drawn from has described a sample; one
     that also catches what was removed from those pages describes a standard.

  D. RATIFICATION IS WHAT MAKES A PROFILE BLOCK. While an anatomy profile is `proposed`, role-derived
     findings are reported at advisory posture with the reason on the row. The SAME artifact, through the
     SAME composition, with the profile's lifecycle flipped to `active` in an isolated scratch root, must
     block. This is the property that stops an unratified standard rejecting a published course, and the
     property that stops ratification being cosmetic.

  E. FAMILY FIT DOES NOT REWARD THE LOOSEST PROFILE. The preflight's family-fit ranking must not name the
     generated-draft composition — whose floors are set for a 120-word stub — as the best fit for a real
     published page, and must be willing to report that NO profile describes an artifact rather than crowning
     the closest of several bad fits. This regression is asserted because it HAPPENED: the first
     implementation ranked on findings and did exactly that.

READ-ONLY WITH RESPECT TO EVERY COURSE, AND PROVEN SO. Case F hashes the tracked bytes of each published
course tree it touches before and after the whole run and refuses any difference. Nothing here renders,
executes, stages, commits, or writes into a course; mutated copies live only in off-mirror scratch.

ENVIRONMENT-DEPENDENT AND HONEST ABOUT IT. The published course repositories are outside this repository, so
a cold checkout cannot contain them. Cases that need them report N/A with that reason rather than passing —
"we could not run it" and "we ran it and it was clean" are different claims.

PINNED SNAPSHOTS FOR THE CALIBRATED CASES (2026-09-15, CURR-SUITE-BASELINE-V01-001). C1, C2, D3, and E5 were
calibrated against specific published pages as they stood in July 2026 and asserted against the LIVE copies.
The intro-stats repository was rewritten on 2026-08-10 and all four began failing on site drift, not on any
profile defect. They now read byte-exact snapshots of exactly those pages, pinned at a named commit under
examples/published_page_snapshots/ (provenance in PROVENANCE.yml there), so each case keeps its original
meaning and its original assertion. B2, E1, E2, E3, E4, and F1 still read the live repositories. L1 is an
advisory case that compares every snapshot with its live page and reports drift by name; it never fails.
Whether the snapshots become the STANDING meaning of the calibration cases is the owner's decision.

WHAT A CLEAN RUN DOES NOT MEAN. It does not mean any course is correct, well taught, accessible, licensed, or
releasable, and it does not mean any profile is approved. It means the proposed profiles behave the way their
records say they behave (OPERATING_RULES.md section 9).
"""
import hashlib
import os
import re
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import yaml  # noqa: E402

import _check_accounting as acct  # noqa: E402
import _observed_expectations as exp  # noqa: E402
import _page_benchmarks as bench  # noqa: E402
import _validator_runtime as rt  # noqa: E402  (the shared validator scaffolding)
import authoring_preflight as pf  # noqa: E402
import check_page_observed_anatomy as anat  # noqa: E402
import check_page_observed_visual_evidence as vis  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# The published course repositories. OUTSIDE this repository, read-only, never written. The folder that holds
# their checkouts is named by one environment variable; unset, empty, or naming no folder, the repositories count
# as absent and the live-course cases report N/A, exactly as when the checkouts are missing.
_PUBLISHED_ROOT_SETTING = os.environ.get("CURRICULUM_AGENT_V3_PUBLISHED_ROOT", "").strip()
PUBLISHED_ROOT = (_PUBLISHED_ROOT_SETTING
                  if _PUBLISHED_ROOT_SETTING and os.path.isdir(_PUBLISHED_ROOT_SETTING) else None)
# The pinned snapshots of the pages the calibrated cases (C1, C2, D3, E5) read; committed fixtures.
SNAPSHOT_ROOT = os.path.join(ROOT, "examples", "published_page_snapshots")
NA_REASON = ("the published course repositories are outside this repository and are not present in this "
             "environment, so the comparison against real live-course material could not be run")

TAUGHT = "control_profile:authoring_weekly_course_page_instructor_supported_lesson"
STATS = "control_profile:authoring_weekly_course_page_stats_visual_intensive"
DEFAULT = "control_profile:authoring_weekly_course_page"
DRAFT = "control_profile:authoring_weekly_course_page_v3_generated_draft"
BASE = "control_profile:base_invariant"

# (case_id, course, page, composition) — the live-course anchors this validator measures against.
LIVE_ANCHORS = [
    ("statistical-inference", "notes/week-08-hypothesis-tests-and-p-values.qmd", STATS),
    ("intro-stats", "notes/week05-association.qmd", TAUGHT),
    ("modern-sas", "notes/week-05-importing-cleaning-validating.qmd", DEFAULT),
]

RESULTS = []


def case(name):
    def deco(fn):
        RESULTS.append((name, fn))
        return fn
    return deco


def _published(course):
    # None when no published root is set: every reader is behind _have_published(), and L1 reads None as ABSENT.
    return os.path.join(PUBLISHED_ROOT, course) if PUBLISHED_ROOT else None


def _snapshot(course):
    return os.path.join(SNAPSHOT_ROOT, course)


def _have_published():
    return PUBLISHED_ROOT is not None and all(
        os.path.isfile(os.path.join(_published(c), *p.split("/"))) for c, p, _x in LIVE_ANCHORS)


def _scratch(sub):
    path = os.path.join(bench.scratch_root(), "profile-calibration", sub)
    shutil.rmtree(path, ignore_errors=True)
    os.makedirs(path, exist_ok=True)
    return path


# A stable digest of every .qmd under a course root — the read-only proof for case F.
_tree_digest = rt.qmd_tree_hexdigest


def _copy_page(course, rel, dest, src_root=None):
    """Copy ONE page plus the assets it can reach into scratch. The course tree is opened read-only."""
    src_root = src_root or _published(course)
    src = os.path.join(src_root, *rel.split("/"))
    out = os.path.join(dest, *rel.split("/"))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    shutil.copyfile(src, out)
    for candidate in ("assets", "figures"):
        s = os.path.join(src_root, candidate)
        if os.path.isdir(s):
            shutil.copytree(s, os.path.join(dest, candidate), dirs_exist_ok=True)
    return dest, rel


def _evaluate(root, rel, profile):
    a = anat.run_path(root, rel, profile)
    v = vis.run_path(root, rel, profile)
    rows = {p["property"]: p["status"] for p in (a["properties"] + v["properties"])}
    return rows


def _non_passing(rows):
    return {name for name, status in rows.items()
            if acct.normalise(status) not in acct.PASSING and acct.normalise(status) != "not_applicable"}


# =====================================================================================================
# A. the invariant evidence-policy layer
# =====================================================================================================
@case("A1 the claim-integrity thresholds reach every composition from the BASE profile and are locked")
def a1():
    probs = []
    keys = ("minimum_anchor_length", "blanket_anchor_distinct_line_limit",
            "numeric_tolerance_relative_max", "numeric_tolerance_absolute_floor", "stale_digest_behavior")
    for pid in sorted(exp.index_control_profiles()):
        resolved = exp.resolve_settings(pid)
        if not exp.is_invariant_layer(resolved, "claim_evidence_integrity"):
            probs.append("%s does not resolve claim_evidence_integrity as an invariant layer" % pid)
            continue
        for key in keys:
            if exp.value(resolved, "claim_evidence_integrity", key) is None:
                probs.append("%s resolves no claim_evidence_integrity.%s" % (pid, key))
            if exp.source_of(resolved, "claim_evidence_integrity", key) != BASE:
                probs.append("%s: %s is attributed to %r, not to the base profile — an evidence-integrity "
                             "threshold a course-family child could supply is a threshold it could move"
                             % (pid, key, exp.source_of(resolved, "claim_evidence_integrity", key)))
        # ...and the layer must never be counted as a page-construction expectation.
        if "claim_evidence_integrity" in exp.page_construction_groups(resolved):
            probs.append("%s counts the evidence-policy layer as a page-construction group" % pid)
    return probs


@case("A2 a descendant cannot re-declare a locked layer, in EITHER direction (the ceiling case)")
def a2():
    """The guard a `structural` posture could not supply: a raised ceiling reads as a tightening."""
    probs = []
    tmp = _scratch("layer-lock")
    os.makedirs(os.path.join(tmp, "control_profiles"), exist_ok=True)
    with open(os.path.join(tmp, "control_profiles", "p.yml"), "w", encoding="utf-8") as fh:
        yaml.safe_dump({"id": "control_profile:p", "profile_kind": "base", "inherits": [],
                        "settings": {"lock": {"invariant_layer": True, "posture": "structural",
                                              "blanket_limit": 3, "anchor_floor": 6}}}, fh)
    attempts = [
        ("RAISE a ceiling (weakens the guard; reads as a tightening to a direction test)", {"blanket_limit": 50}),
        ("LOWER a floor (weakens the guard; a direction test would catch this one)", {"anchor_floor": 1}),
        ("restate a value unchanged", {"blanket_limit": 3}),
        ("add a NEW key to the locked group", {"invented_threshold": 99}),
    ]
    for label, delta in attempts:
        child = {"invariant_layer": True, "posture": "structural"}
        child.update(delta)
        with open(os.path.join(tmp, "control_profiles", "c.yml"), "w", encoding="utf-8") as fh:
            yaml.safe_dump({"id": "control_profile:c", "profile_kind": "child",
                            "inherits": ["control_profile:p"], "settings": {"lock": child}}, fh)
        try:
            exp.resolve_settings("control_profile:c", root=tmp)
            probs.append("a child was allowed to %s inside an invariant evidence-policy layer" % label)
        except exp.ExpectationError:
            pass
    return probs


@case("A3 the evidence-observation vocabulary does not overstate what the layer proves")
def a3():
    """Rendering and execution are declared FALSE as values, so a capability change must edit this layer."""
    probs = []
    resolved = exp.resolve_settings(DEFAULT)
    for key, want in (("final_rendering_inspected", False), ("code_execution_performed", False),
                      ("interpretation_quality", "human_reserved"),
                      ("render_time_output_disposition", "not_evaluated_by_source_observation")):
        got = exp.value(resolved, "evidence_observation_policy", key)
        if got != want:
            probs.append("evidence_observation_policy.%s must be %r, got %r" % (key, want, got))
    # ...and the retired name must be gone from every profile and every consuming check.
    #
    # LIVE USE, not any mention. A rename is only honest if the records EXPLAIN it, so the old name must
    # survive in prose — the base profile's `vocabulary_reasoning` quotes it precisely to say what it
    # overstated, and deleting that sentence would delete the reason. What must be gone is the name acting
    # as a setting: a YAML key, or a Python string handed to a settings lookup. Those two shapes are matched
    # exactly rather than by a prose heuristic, which is what the first version of this assertion used and
    # why it flagged the explanation as the thing it was explaining.
    import re
    stale = []
    key_re = re.compile(r"^\s*rendered_output_required_for_declared_visual\s*:")
    lookup_re = re.compile(r"""["']rendered_output_required_for_declared_visual["']""")
    for base_dir in ("control_profiles", "template_profiles", "scripts", "checks", "contracts"):
        for root_dir, _dirs, files in os.walk(os.path.join(ROOT, base_dir)):
            for name in files:
                if not name.endswith((".yml", ".py", ".md")):
                    continue
                path = os.path.join(root_dir, name)
                with open(path, encoding="utf-8", errors="replace") as fh:
                    text = fh.read()
                for line in text.splitlines():
                    if key_re.match(line) or lookup_re.search(line):
                        stale.append("%s: %s" % (os.path.relpath(path, ROOT).replace(os.sep, "/"),
                                                 line.strip()[:90]))
    if stale:
        probs.append("the retired setting name is still in live use as a key or a lookup: %s"
                     % "; ".join(stale[:4]))
    return probs


# =====================================================================================================
# B. a composition that cannot govern a weekly artifact
# =====================================================================================================
@case("B1 base_invariant alone is reported NON-EVALUABLE with a blocking human-reserved decision")
def b1():
    probs = []
    resolved = exp.resolve_settings(BASE)
    cap = exp.page_construction_capability(BASE, resolved)
    if cap["evaluable_for_ordinary_weekly_production"]:
        probs.append("base_invariant alone must not be reported evaluable for weekly production")
    dec = cap.get("blocking_decision") or {}
    if dec.get("decision_authority") != "human_reserved":
        probs.append("the blocking selection decision must be human_reserved, got %r"
                     % dec.get("decision_authority"))
    if not dec.get("what_is_missing"):
        probs.append("the blocking decision does not name what is missing")
    if not dec.get("why_no_default_is_installed"):
        probs.append("the blocking decision does not say why no default was installed — a default installed "
                     "silently is the failure this decision exists to prevent")
    for pid in (DEFAULT, STATS, TAUGHT, DRAFT):
        if pid not in (dec.get("candidate_selections") or []):
            probs.append("the blocking decision does not offer %s, which DOES supply a construction profile"
                         % pid)
    # ...and the layer is still supplied, so "cannot govern a page" is not "resolves nothing".
    if "claim_evidence_integrity" not in cap["invariant_evidence_policy_groups"]:
        probs.append("base_invariant must still supply the invariant evidence-policy layer")
    if cap["page_construction_groups"]:
        probs.append("base_invariant must supply no page-construction group, got %s"
                     % cap["page_construction_groups"])
    return probs


@case("B2 preflighting a REAL published page through base_invariant blocks instead of reporting nothing")
def b2():
    if not _have_published():
        return ["N/A: " + NA_REASON]
    probs = []
    course, rel, _p = LIVE_ANCHORS[0]
    rec = pf.preflight_page(_published(course), rel, BASE, compare_all=False)
    if rec["preflight_status"] != "blocked_no_page_construction_profile":
        probs.append("a real page preflighted through base_invariant returned %r, not a blocking selection "
                     "decision" % rec["preflight_status"])
    if not rec.get("human_decisions_required"):
        probs.append("the blocked preflight names no human decision")
    if rec.get("checks"):
        probs.append("a non-evaluable composition must not report check results at all — a `not_started` "
                     "ledger beside a blocked verdict invites a reader to treat it as a run that happened")
    # the page WAS observed: the block is about the composition, not about being unable to read the artifact
    if not (rec.get("observation") or {}).get("source_digest"):
        probs.append("the blocked preflight carries no observation, so it cannot show the page was readable")
    return probs


# =====================================================================================================
# C. degradation the profiles were not built against
# =====================================================================================================
# Each mutation removes ONE property's evidence from a REAL published page. The undamaged copy must pass the
# named property and each damaged copy must not. Mutations are text-level and named, so the diff is the record.
DEGRADATIONS = [
    {"case_id": "strip_practice_section",
     "course": "statistical-inference", "page": "notes/week-08-hypothesis-tests-and-p-values.qmd",
     "profile": STATS, "expect_non_passing": {"practice", "page_anatomy"},
     "cut_section": "Low-stakes self-checks (ungraded)",
     "what_it_proves": "removing the ungraded practice beat is detected, not absorbed by the surrounding spine"},
    {"case_id": "strip_worked_example_section",
     "course": "statistical-inference", "page": "notes/week-08-hypothesis-tests-and-p-values.qmd",
     "profile": STATS, "expect_non_passing": {"worked_examples", "page_anatomy"},
     "cut_section": "Worked examples",
     "collateral": {"instructional_extent", "visual_frequency"},
     "collateral_reason": ("the worked-example section carries 1,100 prose words and 5 of the page's 8 "
                          "figures, so cutting it really does shorten the page and remove visuals. Declared "
                          "as collateral rather than tolerated silently: an undeclared extra failure is how "
                          "a checker that flags everything hides behind a passing test"),
     "what_it_proves": "a page whose worked example is deleted is detected even though 11 other beats remain"},
    {"case_id": "break_every_figure_target",
     "course": "statistical-inference", "page": "notes/week-08-hypothesis-tests-and-p-values.qmd",
     "profile": STATS, "expect_non_passing": {"visual_source_vs_rendered"},
     "replace": [(".png", ".png.missing")],
     "what_it_proves": ("a local asset target that resolves to no file is detected — the property the old "
                        "name claimed and the new name states exactly")},
    {"case_id": "strip_outcomes_from_taught_page",
     "course": "intro-stats", "page": "notes/week05-association.qmd",
     "profile": TAUGHT, "expect_non_passing": {"learning_outcomes", "page_anatomy"},
     "cut_section": "What you should be able to do by Friday",
     "what_it_proves": "the taught-lesson profile detects a removed frame beat in ITS OWN dialect"},
    {"case_id": "hollow_the_taught_page_to_a_stub",
     "course": "intro-stats", "page": "notes/week05-association.qmd",
     "profile": TAUGHT, "expect_non_passing": {"instructional_extent", "page_anatomy", "learning_outcomes",
                                               "worked_examples", "practice"},
     "keep_first_lines": 40,
     "collateral": {"visual_frequency"},
     "collateral_reason": ("truncating the page to 40 lines removes the figures along with everything else. "
                          "A stub has no visuals, and reporting that is correct rather than incidental"),
     "what_it_proves": ("a page reduced to a stub fails extent AND every beat below the cut — the failure "
                        "mode a profile drawn from its own corpus is least likely to catch")},
]


def _apply_mutation(root, rel, spec):
    path = os.path.join(root, *rel.split("/"))
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    if spec.get("cut_section"):
        lines, out, cutting = text.splitlines(), [], False
        for ln in lines:
            if ln.startswith("## "):
                cutting = spec["cut_section"].lower() in ln.lower()
            if not cutting:
                out.append(ln)
        text = "\n".join(out)
    for old, new in (spec.get("replace") or []):
        text = text.replace(old, new)
    if spec.get("keep_first_lines"):
        text = "\n".join(text.splitlines()[:spec["keep_first_lines"]])
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


@case("C1 every named degradation of a PINNED SNAPSHOT of a REAL published page is detected on exactly its "
      "property set")
def c1():
    probs = []
    for spec in DEGRADATIONS:
        clean_root, rel = _copy_page(spec["course"], spec["page"], _scratch("clean/" + spec["case_id"]),
                                     src_root=_snapshot(spec["course"]))
        clean = _evaluate(clean_root, rel, spec["profile"])
        damaged_root, _rel = _copy_page(spec["course"], spec["page"], _scratch("damaged/" + spec["case_id"]),
                                        src_root=_snapshot(spec["course"]))
        _apply_mutation(damaged_root, rel, spec)
        damaged = _evaluate(damaged_root, rel, spec["profile"])

        for prop in spec["expect_non_passing"]:
            if prop not in damaged:
                probs.append("%s: property %r was not reported at all" % (spec["case_id"], prop))
                continue
            if acct.normalise(damaged[prop]) in acct.PASSING:
                probs.append("%s: %r PASSED on the damaged copy (%s) — the profile does not detect %s"
                             % (spec["case_id"], prop, damaged[prop], spec["what_it_proves"]))
        # ...and the mutation must have CHANGED something. A property already non-passing on the clean copy
        # proves nothing about detection, so the comparison is against the clean copy, not against a constant.
        newly = _non_passing(damaged) - _non_passing(clean)
        if not newly:
            probs.append("%s: the mutation changed NO property's disposition. A degradation the profile "
                         "cannot see is a degradation the profile permits." % spec["case_id"])
        # COLLATERAL IS DECLARED, NEVER TOLERATED. Some mutations genuinely remove more than one property's
        # evidence — cutting the section that holds five figures really does change the visual count. Those
        # are named in the case with a reason. Anything NOT named is a discrimination failure: a checker that
        # flags everything discriminates nothing, and an undeclared extra failure is how that hides.
        stray = newly - set(spec["expect_non_passing"]) - set(spec.get("collateral") or ())
        if stray:
            probs.append("%s: the mutation newly broke UNDECLARED propert(ies) %s — either the checker is "
                         "over-flagging, or this is real collateral that the case must declare with a reason"
                         % (spec["case_id"], sorted(stray)))
        for prop in (spec.get("collateral") or ()):
            if prop not in newly:
                probs.append("%s: declares %r as collateral but the mutation did not change it — a declared "
                             "exemption that is never exercised silently widens what the case tolerates"
                             % (spec["case_id"], prop))
    return probs


@case("C2 the UNDAMAGED pinned snapshots of the published pages pass the properties their degradations break")
def c2():
    """The other half of C1: detection is only meaningful if the clean artifact does not also trip."""
    probs = []
    for spec in DEGRADATIONS:
        root, rel = _copy_page(spec["course"], spec["page"], _scratch("baseline/" + spec["case_id"]),
                               src_root=_snapshot(spec["course"]))
        rows = _evaluate(root, rel, spec["profile"])
        for prop in spec["expect_non_passing"]:
            # `instructional_extent` on the intro-stats page is legitimately advisory-clean; the properties
            # asserted here are only those the clean page really does satisfy.
            if prop in ("page_anatomy", "practice") and spec["profile"] == TAUGHT:
                continue  # the taught family's declared, recorded independent-practice gap — see the profile
            if prop in rows and acct.normalise(rows[prop]) not in acct.PASSING \
                    and acct.normalise(rows[prop]) != "not_applicable":
                probs.append("%s: the UNDAMAGED page already reports %r as %s, so its degradation proves "
                             "nothing about detection" % (spec["case_id"], prop, rows[prop]))
    return probs


# =====================================================================================================
# D. ratification is what makes a profile block
# =====================================================================================================
def _synthetic_ratification_root(lifecycle):
    """A scratch repo whose SYNTHETIC family declares a required role no test page carries.

    WHY SYNTHETIC. The first version of these two cases flipped the lifecycle of a SHIPPED profile and
    asserted against a real published page. That made the test depend on which profiles happened to be
    `proposed` and on what a real course happened to contain — so the moment the owner ratified the
    instructor-supported family and option D let companion routing satisfy practice, D1 started passing
    vacuously and D2 started failing on a premise that was no longer true. Neither outcome said anything
    about the MECHANISM the cases exist to prove.

    A synthetic family with one deliberately-unbindable required role proves it directly and keeps proving it
    whatever the shipped profiles are ratified to.
    """
    fake = _scratch("ratification-%s" % lifecycle)
    for sub in ("control_profiles", "template_profiles"):
        shutil.copytree(os.path.join(ROOT, sub), os.path.join(fake, sub), dirs_exist_ok=True)

    anatomy = {
        "id": "template_profile:course_family_page_anatomy_ratification_probe",
        "kind": "template_profile", "template_kind": "course_family_page_anatomy",
        "version": "0.1.0", "surface": "public", "lifecycle": lifecycle,
        "title": "Ratification probe (synthetic)",
        "match_policy": {"default_mode": "normalized"},
        "variants": [{"variant_id": "only", "default": True, "title": "only", "selection_rules": []}],
        "structural_roles": [{
            "role_id": "beat_that_is_absent",
            "instructional_function": "fn_misconception",
            "preferred_label": "A beat no probe page carries",
            "accepted_labels": ["A beat no probe page carries"],
            "label_policy": "aliases_equal", "expected_level": 2,
            "cardinality": {"min": 1, "max": 1}, "order_index": 10,
            "applicability": {"default": "required"},
            "rationale": "synthetic; exists to be absent",
            "evidence": "synthetic probe role",
        }],
    }
    with open(os.path.join(fake, "template_profiles", "probe.yml"), "w", encoding="utf-8") as fh:
        yaml.safe_dump(anatomy, fh)

    child = {
        "id": "control_profile:ratification_probe", "kind": "control_profile", "version": "0.1.0",
        "profile_kind": "child", "lifecycle": "active",
        "inherits": ["control_profile:authoring_weekly_course_page"],
        "settings": {"page_anatomy": {
            "anatomy_profile": "template_profile:course_family_page_anatomy_ratification_probe",
            "posture": "structural"}},
    }
    with open(os.path.join(fake, "control_profiles", "probe.yml"), "w", encoding="utf-8") as fh:
        yaml.safe_dump(child, fh)

    page_root = _scratch("ratification-page-%s" % lifecycle)
    os.makedirs(os.path.join(page_root, "notes"), exist_ok=True)
    with open(os.path.join(page_root, "notes", "probe.qmd"), "w", encoding="utf-8") as fh:
        fh.write("---\ntitle: Probe\n---\n\n## Something else entirely\n\n"
                 + ("filler prose. " * 60) + "\n")
    return fake, page_root, "notes/probe.qmd"


def _run_probe(lifecycle):
    fake, page_root, rel = _synthetic_ratification_root(lifecycle)
    saved = anat.ROOT, exp.ROOT
    try:
        anat.ROOT, exp.ROOT = fake, fake
        return anat.run_path(page_root, rel, "control_profile:ratification_probe")
    finally:
        anat.ROOT, exp.ROOT = saved


@case("D1 an UNRATIFIED anatomy profile reports its missing required role at ADVISORY posture, with the reason")
def d1():
    probs = []
    result = _run_probe("proposed")
    row = {p["property"]: p for p in result["properties"]}.get("page_anatomy") or {}
    if acct.normalise(row.get("status")) == "blocked":
        probs.append("a `proposed` anatomy profile produced a BLOCKING finding — a standard nobody has "
                     "approved may not reject an artifact")
    if acct.normalise(row.get("status")) in acct.PASSING:
        probs.append("the missing required role was not reported at all (%r) — the demotion must change the "
                     "finding's AUTHORITY, never make it disappear" % row.get("status"))
    if not row.get("posture_downgraded_because_profile_unratified"):
        probs.append("the finding was demoted WITHOUT recording why — a posture that changes silently is "
                     "indistinguishable from an expectation that was never structural")
    if result["errors"]:
        probs.append("an unratified profile produced structural errors: %s" % result["errors"][:2])
    if not result["warnings"]:
        probs.append("the demotion swallowed the evidence entirely")
    return probs


@case("D2 the SAME artifact BLOCKS once that anatomy profile is ratified — ratification is not cosmetic")
def d2():
    probs = []
    result = _run_probe("active")
    row = {p["property"]: p for p in result["properties"]}.get("page_anatomy") or {}
    if acct.normalise(row.get("status")) != "blocked":
        probs.append("with the anatomy profile RATIFIED, the missing required role reported %r rather than "
                     "blocking — ratification would then be cosmetic and the advisory demotion permanent "
                     "rather than provisional" % row.get("status"))
    if row.get("posture_downgraded_because_profile_unratified"):
        probs.append("a RATIFIED profile still carried the unratified-demotion marker")
    if not result["errors"]:
        probs.append("a ratified profile produced no structural error on an artifact missing a required role")
    return probs


@case("D3 companion-routed practice satisfies the requirement WITHOUT claiming the companion was seen")
def d3():
    """Option D, asserted at the row level: the permission is real and its limit is on the record."""
    probs = []
    root, rel = _copy_page("intro-stats", "notes/week05-association.qmd", _scratch("companion-routed"),
                           src_root=_snapshot("intro-stats"))
    result = anat.run_path(root, rel, TAUGHT)
    row = {p["property"]: p for p in result["properties"]}.get("practice") or {}
    if acct.normalise(row.get("status")) not in acct.PASSING:
        probs.append("companion-routed practice did not satisfy the requirement (%r) — option D permits the "
                     "delivery, so a routed page must pass" % row.get("status"))
    observed = row.get("observed") or {}
    if observed.get("delivery_mode") != "companion_routed":
        probs.append("the row does not record WHICH delivery mode satisfied it (%r) — a bare pass would hide "
                     "that the companion was never opened" % observed.get("delivery_mode"))
    if observed.get("independent_items") != "not_counted_companion_routed":
        probs.append("item volume was reported as a count (%r) under companion routing, implying an "
                     "enumeration nobody observed" % observed.get("independent_items"))
    notes = " ".join(row.get("notes") or [])
    if "NOT" not in notes or "companion" not in notes.lower():
        probs.append("the row carries no note stating that the companion artifact was never opened")
    # ...and the REQUIREMENT is untouched: a mode the parent never blessed must still be refused.
    if exp.value(exp.resolve_settings(TAUGHT), "practice", "independent_practice_required") is not True:
        probs.append("option D relaxed independent_practice_required — it was only ever about delivery")
    return probs


# =====================================================================================================
# E. family fit does not reward the loosest profile
# =====================================================================================================
@case("E1 family fit never names the generated-draft composition the best fit for a published page")
def e1():
    if not _have_published():
        return ["N/A: " + NA_REASON]
    probs = []
    for course, rel, profile in LIVE_ANCHORS:
        rec = pf.preflight_page(_published(course), rel, profile, compare_all=True)
        fam = rec["family_fit_comparison"]
        if fam.get("best_observable_fit") == DRAFT:
            probs.append("%s/%s: the generated-draft composition — whose floors are set for a 120-word stub — "
                         "was named the best fit for a published page. A ranking that rewards demanding least "
                         "is the escape hatch this calibration exists to close." % (course, rel))
        if fam.get("best_observable_fit") and profile not in (fam.get("tied_on_anatomy_fit") or []):
            probs.append("%s/%s: the selected composition %s is not among the best-fitting (%s)"
                         % (course, rel, profile, fam.get("best_observable_fit")))
    return probs


@case("E2 an artifact no profile describes is reported as such, not filed under the closest bad fit")
def e2():
    if not _have_published():
        return ["N/A: " + NA_REASON]
    probs = []
    rec = pf.preflight_page(_published("math-software"), "notes/week13-cas-bridge.qmd", TAUGHT,
                            compare_all=True)
    fam = rec["family_fit_comparison"]
    if not fam.get("no_profile_describes_this_artifact"):
        probs.append("math-software week13 was assigned a describing profile (%s). No composition binds more "
                     "than one of its declared roles on that page; naming a winner would file a taxonomy "
                     "question as a quality finding." % fam.get("best_observable_fit"))
    if fam.get("no_profile_describes_this_artifact") and not fam.get("no_profile_reason"):
        probs.append("the 'no profile describes this artifact' verdict carries no reason")
    return probs


@case("E3 an UNHOMED artifact stops at a needs_owner_decision boundary that routes nothing")
def e3():
    if not _have_published():
        return ["N/A: " + NA_REASON]
    probs = []
    rec = pf.preflight_page(_published("math-software"), "notes/week13-cas-bridge.qmd", TAUGHT,
                            compare_all=True)
    if rec["preflight_status"] != pf.UNHOMED_STATUS:
        probs.append("a page no profile describes reported %r. An ordinary status invites a reader to act on "
                     "findings computed against a standard that, by this determination, does not apply to the "
                     "artifact." % rec["preflight_status"])
    homing = rec.get("artifact_family_homing") or {}
    if homing.get("a_profile_describes_this_artifact"):
        probs.append("the homing boundary reports this artifact as homed")
    d = homing.get("blocking_decision") or {}
    if d.get("decision_id") != pf.UNHOMED_DECISION_ID:
        probs.append("the boundary does not name the open decision %r (got %r)"
                     % (pf.UNHOMED_DECISION_ID, d.get("decision_id")))
    if d.get("decision_authority") != "human_reserved":
        probs.append("the homing decision is not marked human_reserved")
    grants = d.get("grants_no_authority") or {}
    if not grants or any(v is not False for v in grants.values()):
        probs.append("the boundary does not declare every authority explicitly FALSE: %r" % grants)
    # THE POINT OF THE CASE: it must not route. A destination named in the boundary's PROSE would answer the
    # owner's taxonomy question by implication, on the evidence of one page. `recorded_in` is excluded by
    # name: it cites where the open decision is written down, which a reader needs in order to answer it, and
    # is the opposite of a route — it points at the question, not at a destination.
    blob = " ".join(str(v) for k, v in d.items() if k != "recorded_in")
    if "control_profile:" in blob or "course_family_page_anatomy." in blob:
        probs.append("the boundary names a destination profile, which routes the page implicitly: %s"
                     % blob[:200])
    if not rec["human_decisions_required"] or \
            rec["human_decisions_required"][0].get("decision_id") != pf.UNHOMED_DECISION_ID:
        probs.append("the homing decision is not the FIRST decision required; a boundary reported below "
                     "routine reviewer judgments reads as routine")
    if "property_severity_if_this_profile_applied" not in rec:
        probs.append("the underlying property severity was discarded rather than preserved")
    return probs


@case("E4 the homing boundary cannot be switched off with --no-compare")
def e4():
    if not _have_published():
        return ["N/A: " + NA_REASON]
    probs = []
    rec = pf.preflight_page(_published("math-software"), "notes/week13-cas-bridge.qmd", TAUGHT,
                            compare_all=False)
    if rec["preflight_status"] != pf.UNHOMED_STATUS:
        probs.append("skipping the family comparison suppressed the unhomed boundary (status %r). A boundary "
                     "a command-line flag can turn off is not a boundary." % rec["preflight_status"])
    homing = rec.get("artifact_family_homing") or {}
    if homing.get("comparison_ran"):
        probs.append("the record claims the comparison ran when it did not")
    if homing.get("any_composition_describes_this_artifact") is not None:
        probs.append("with no comparison run, the record still claims to know whether ANOTHER composition "
                     "describes the artifact — a question it did not ask")
    return probs


@case("E5 a page a profile DOES describe (pinned snapshots of three published pages) is not given the "
      "unhomed boundary")
def e5():
    probs = []
    for course, rel in [("statistical-inference", "notes/week-08-hypothesis-tests-and-p-values.qmd"),
                        ("statistical-inference", "notes/week-14-inference-project-workshop.qmd"),
                        ("intro-stats", "notes/week12-classical-hypothesis-testing.qmd")]:
        rec = pf.preflight_page(_snapshot(course), rel, TAUGHT, compare_all=True)
        if rec["preflight_status"] == pf.UNHOMED_STATUS:
            probs.append("%s/%s: a described page was pushed to the unhomed boundary. A boundary that fires "
                         "on ordinary pages converts every finding into a taxonomy question and stops the "
                         "preflight reporting anything." % (course, rel))
        if (rec.get("artifact_family_homing") or {}).get("blocking_decision"):
            probs.append("%s/%s: a described page carries an unhomed blocking decision" % (course, rel))
    return probs


# =====================================================================================================
# F. the courses were not touched
# =====================================================================================================
@case("F1 every published course tree this validator read is byte-identical afterwards")
def f1():
    if not _have_published():
        return ["N/A: " + NA_REASON]
    probs = []
    for course in sorted({c for c, _p, _x in LIVE_ANCHORS} | {"math-software", "intro-stats"}):
        root = _published(course)
        if not os.path.isdir(root):
            continue
        after = _tree_digest(root)
        before = _BASELINE_DIGESTS.get(course)
        if before is None:
            probs.append("%s: no baseline digest was captured, so read-only cannot be asserted" % course)
        elif before != after:
            probs.append("%s: the course tree CHANGED during this run (%s -> %s). A calibration validator "
                         "that writes into a live course has violated the one boundary it exists inside."
                         % (course, before[:12], after[:12]))
    return probs


_BASELINE_DIGESTS = {}


# =====================================================================================================
# L. the live pages, kept in view (advisory)
# =====================================================================================================
@case("L1 ADVISORY every pinned snapshot is compared with its LIVE published page; drift is reported by name "
      "and never fails")
def l1():
    """Advisory only. C1, C2, D3, and E5 assert against the snapshots; this case keeps the live pages in view.

    For every page in examples/published_page_snapshots/PROVENANCE.yml it reads the live page (if the
    published repository is present) and the snapshot, compares their bytes after CRLF/LF normalization (a
    checkout's line-ending convention is not drift), and prints IDENTICAL, DRIFTED, or ABSENT by page name
    with the pinned source commit. It asserts nothing, so it never fails and never reports N/A: a drifted
    live page is information for the owner, not a profile defect.
    """
    def digest(path):
        return hashlib.sha256(open(path, "rb").read().replace(b"\r\n", b"\n")).hexdigest()

    try:
        with open(os.path.join(SNAPSHOT_ROOT, "PROVENANCE.yml"), encoding="utf-8") as fh:
            prov = yaml.safe_load(fh) or {}
    except OSError as e:
        print("        ADVISORY[L1]: the snapshot provenance record could not be read (%s)" % e)
        return []
    for row in prov.get("files") or []:
        if row.get("role") != "page":
            continue
        course, rel = row.get("course"), row.get("source_path")
        commit = str(row.get("source_commit") or "unrecorded")[:12]
        pinned = os.path.join(_snapshot(course), *rel.split("/"))
        live = os.path.join(_published(course), *rel.split("/")) if PUBLISHED_ROOT else None
        if not os.path.isfile(pinned):
            print("        ADVISORY[L1]: %s/%s: pinned snapshot MISSING" % (course, rel))
            continue
        pinned_digest = digest(pinned)
        if live is None or not os.path.isfile(live):
            print("        ADVISORY[L1]: %s/%s: live page ABSENT (published repository not present on this "
                  "machine); pinned snapshot from commit %s stands" % (course, rel, commit))
        elif digest(live) == pinned_digest:
            print("        ADVISORY[L1]: %s/%s: live page IDENTICAL to the pinned snapshot (commit %s)"
                  % (course, rel, commit))
        else:
            live_digest = digest(live)
            print("        ADVISORY[L1]: %s/%s: live page DRIFTED from the pinned snapshot (commit %s): live "
                  "sha256 %s, pinned %s. Advisory only; the calibrated cases assert against the snapshot."
                  % (course, rel, commit, live_digest[:12], pinned_digest[:12]))
    return []


def main(argv=None):
    print("validate_v3_profile_calibration (live weekly-course Authoring profile calibration)")
    if _have_published():
        for course in sorted({c for c, _p, _x in LIVE_ANCHORS} | {"math-software", "intro-stats"}):
            root = _published(course)
            if os.path.isdir(root):
                _BASELINE_DIGESTS[course] = _tree_digest(root)
    else:
        print("  NOTE  the published course repositories are absent; live-course cases report N/A")

    failures = na = 0
    for name, fn in RESULTS:
        try:
            probs = fn() or []
        except Exception as e:  # noqa: BLE001 — a crashing case is a failing case, reported not swallowed
            probs = ["the case raised %s: %s" % (type(e).__name__, e)]
        if probs and all(str(p).startswith("N/A:") for p in probs):
            na += 1
            print("  N/A   %s" % name)
            print("        %s" % probs[0][5:])
            # ALSO emitted in the governed skip shape. An N/A case is a case that did not execute, and
            # calling it something other than a skip is how it would escape reconciliation — the same
            # untagged-prose gap the expected-skip inventory closes for every other validator. The suite
            # matches these against registries/expected_skips.v3.yml like any other skip.
            cid = re.match(r"^([A-Z]{1,3}\d{1,3})\b", name)
            print("  SKIPPED[%s]: %s — %s"
                  % (cid.group(1) if cid else "UNIDENTIFIED", name, " ".join(probs[0][5:].split())))
            continue
        if probs:
            failures += 1
            print("  FAIL  %s" % name)
            for p in probs:
                print("        %s" % p)
        else:
            print("  PASS  %s" % name)

    print("")
    print("=== summary ===")
    print("  %d case(s): %d passed, %d failed, %d not applicable here"
          % (len(RESULTS), len(RESULTS) - failures - na, failures, na))
    print("RESULT: %d FAILURE" % failures)
    print("VERDICT: %s" % ("OK (the proposed profiles behave as their records say — EVIDENCE, not approval)"
                           if not failures else "FAIL"))
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
