#!/usr/bin/env python3
"""validate_v3_format_consistency — the focused validator for the Format and Course Consistency Polish
tool family (page-anatomy analyzer).

It tests the GENERIC ENGINE, not one static expected report:

  * positives prove the same analyzer evaluates two materially different page families correctly, that a
    semantic role survives an alias, that an optional or topic-dependent expectation is not a failure, that
    a declared variant and a permitted exception are honoured, that an unresolved family decision stays
    advisory and raises a targeted question, and that findings live in the ordinary Polish workspace and
    keep their identity across a resumed inspection;
  * negatives prove the load-bearing boundaries fail CLOSED: no profile, an unknown or inapplicable
    profile, a malformed/duplicated/colliding/authority-grabbing profile, an ambiguous role match, an
    unresolvable variant, a page trying to select an easier variant, private leakage, course-specific code
    in the generic engine, a real missing role / order / cardinality / title violation, and every write
    path on a read-only inspection.

Read-only with respect to the real course. Exit 0 = clean. Writes only under a temporary directory and the
declared _state run directories.
"""
import copy
import glob
import io
import os
import shutil
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import yaml  # noqa: E402

import _validator_runtime as rt  # noqa: E402  (the shared validator scaffolding)
import check_course_family_page_profile as ccfp  # noqa: E402
import polish_engine as pe  # noqa: E402
import polish_format_consistency as fc  # noqa: E402
import polish_page_anatomy as pa  # noqa: E402
import polish_profile_eval as pev  # noqa: E402
import polish_resolver as pr  # noqa: E402
import polish_workbench as wb  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIXTURE_DIR = os.path.join(ROOT, "examples", "format_consistency", "synthetic_family_b")
CONTRAST_PROFILE = os.path.join(ROOT, "template_profiles",
                                "course_family_page_anatomy.synthetic_contrast_family.yml")
ITX_PROFILE = os.path.join(ROOT, "template_profiles",
                           "course_family_page_anatomy.reading_guide_unit_note.yml")
ITX_SPEC = os.path.join(ROOT, "examples", "format_consistency", "itx_page_anatomy",
                        "format_consistency_operation.yml")

RESULTS = []
SKIPPED = []

_cases = rt.CaseRecorder(RESULTS)
_record, positive, negative = _cases.record, _cases.positive, _cases.negative


def expect_raises(fn, *exc_types):
    """Return [] when fn() raises one of exc_types, else a problem describing what happened instead."""
    try:
        fn()
    except exc_types as e:
        return [], str(e)
    except Exception as e:                                            # noqa: BLE001
        return ["raised the WRONG error type %s: %s" % (type(e).__name__, e)], str(e)
    return ["did NOT fail closed — the guarded operation succeeded"], ""


def load(path):
    return yaml.safe_load(io.open(path, encoding="utf-8").read())


def outcomes(res, outcome=None, kind=None, role=None):
    out = []
    for e in res["evaluations"]:
        if outcome and e["outcome"] != outcome:
            continue
        if kind and e.get("mismatch_kind") != kind:
            continue
        if role and e.get("role_id") != role:
            continue
        out.append(e)
    return out


def finding_outcomes(res):
    return [e for e in res["evaluations"] if e["outcome"] in pev.FINDING_OUTCOMES]


GROUNDED = {"control:boundary_public_private_lms", "control:course_site_family_profile",
            "policy:polish_format_consistency", "policy:polish_route_and_disposition"}

# The INDEPENDENT human decision that grounds the contrast fixture family's profile-only expectations.
# It lives outside the profile on purpose: no profile can approve itself, so the only way to exercise the
# GROUNDED branch is to supply a separate, human-authored decision record that binds to the profile's id
# and version. Tests that want the UNGROUNDED branch simply pass `decisions=()`.
CONTRAST_DECISION = os.path.join(ROOT, "examples", "course_family_profile_fixtures", "decisions",
                                 "contrast_family_decision.yml")
CONTRAST_COURSE = "synthetic_contrast_course"


def contrast_decisions(profile=None):
    """The verified decision list that makes the contrast family's required expectations blocking.

    Most tests mutate an in-memory copy of the contrast profile, so the committed decision is re-bound to
    whatever id/version the profile under test carries. That keeps the SHAPE of the decision canonical
    while letting a test vary the profile; the binding rules themselves are exercised directly by the
    negatives, which construct their mismatches explicitly rather than relying on this helper.
    """
    d = yaml.safe_load(io.open(CONTRAST_DECISION, encoding="utf-8").read())
    prof = profile if profile is not None else load(CONTRAST_PROFILE)
    d["profile_ref"] = pev.profile_id(prof)
    d["profile_version"] = prof.get("version")
    accepted, rejected = pev.verify_profile_decisions([d], prof, CONTRAST_COURSE)
    if rejected:                                     # a fixture that stops binding is a real failure
        raise AssertionError("the contrast decision fixture no longer binds: %s"
                             % rejected[0]["problems"])
    return accepted


def evaluate_text(text, profile, rel="pages/p.qmd", grounded=GROUNDED, decisions=None):
    trusted = set(profile.get("trusted_metadata_fields") or [])
    fm, _, _ = pa.split_front_matter(text)
    obs = pa.observe(rel, text, profile_scope=pev.profile_id(profile),
                     variant_evidence={"metadata": {k: v for k, v in fm.items() if k in trusted}})
    if decisions is None:
        decisions = contrast_decisions(profile)
    return obs, pev.evaluate_page(obs, profile, rel, grounded, decisions)


def evaluate_fixture(name, profile, grounded=GROUNDED, decisions=None):
    path = os.path.join(FIXTURE_DIR, "course", "pages", name)
    return evaluate_text(io.open(path, encoding="utf-8").read(), profile, "pages/" + name, grounded,
                         decisions)


# ============================ in-memory profile shapes ==========================================
# Built by MUTATING the committed contrast profile, so every synthetic profile stays a real, well-formed
# course-family profile and the tests exercise the same code path a shipped profile would.
def contrast():
    return copy.deepcopy(load(CONTRAST_PROFILE))


def yaml_title_family():
    """A family whose title comes from YAML front matter and whose Markdown H1 is a forbidden duplicate —
    the OPPOSITE title model to the contrast family, proving the engine prohibits neither universally."""
    d = contrast()
    d["id"] = "template_profile:course_family_page_anatomy_yaml_title_shape"
    d["title_policy"] = {"yaml_title": "required", "markdown_h1": "prohibited_as_duplicate",
                         "permitted_title_source_combinations": [["yaml_title"]],
                         "expectation_group": "unit_structural_spine",
                         "authority_basis": {"kind": "human_profile_decision",
                                             "evidence": "synthetic in-memory shape for the validator"}}
    return d


PAGE_YAML_TITLE_OK = """---
title: "The title lives in the front matter"
lesson_kind: standard
---

## Why this matters

Orientation.

## How it works

Method.

## Wrap-up

Closing.
"""

PAGE_DUPLICATE_TITLE = """---
title: "The title lives in the front matter"
lesson_kind: standard
---

# The title lives in the front matter

## Why this matters

Orientation.

## How it works

Method.

## Wrap-up

Closing.
"""

PAGE_MISSING_REQUIRED_ROLE = """# A page with no closing section

## Why this matters

Orientation.

## How it works

Method.
"""

PAGE_ORDER_VIOLATION = """# A page whose roles appear out of order

## Why this matters

Orientation.

## Wrap-up

Closing, far too early.

## How it works

Method, after the closing.
"""

PAGE_DUPLICATE_ROLE = """# A page that repeats one role

## Why this matters

Orientation.

## How it works

Method.

## How it works

Method again — beyond the declared cardinality.

## Wrap-up

Closing.
"""

PAGE_NO_H1 = """## Why this matters

Orientation.

## How it works

Method.

## Wrap-up

Closing.
"""

PAGE_AMBIGUOUS = """# A page whose heading matches two declared roles

## Why this matters

Orientation.

## How it works

Method.

## Wrap-up {#closing_anchor}

Closing — its LABEL matches one role and its ANCHOR matches another.
"""


# ============================ POSITIVES =========================================================
@positive("P01 yaml-title/no-H1 family accepted under its own profile")
def p01():
    p = yaml_title_family()
    obs, res = evaluate_text(PAGE_YAML_TITLE_OK, p)
    probs = []
    if obs["title"]["markdown_h1_count"] != 0:
        probs.append("the fixture page should have no H1")
    bad = finding_outcomes(res)
    if bad:
        probs.append("a conforming yaml-title page produced finding-bearing outcomes: %s"
                     % [(e["outcome"], e.get("mismatch_kind")) for e in bad])
    return probs


@positive("P02 visible-H1 family accepted under the contrasting profile")
def p02():
    obs, res = evaluate_fixture("page-01-preferred-labels.qmd", contrast())
    probs = []
    if obs["title"]["markdown_h1_count"] != 1:
        probs.append("the contrast fixture page should carry exactly one H1")
    bad = finding_outcomes(res)
    if bad:
        probs.append("a conforming H1 page produced finding-bearing outcomes: %s"
                     % [(e["outcome"], e.get("mismatch_kind")) for e in bad])
    return probs


@positive("P03 semantic role recognized through an accepted alias")
def p03():
    _obs, res = evaluate_fixture("page-02-accepted-aliases.qmd", contrast())
    probs = []
    orient = outcomes(res, role="orientation")
    if not orient or orient[0]["outcome"] != "conforms":
        probs.append("an aliases_equal role matched by alias should CONFORM, got %s"
                     % [e["outcome"] for e in orient])
    if outcomes(res, kind="missing_required_role", role="orientation"):
        probs.append("an aliased role was wrongly reported missing")
    return probs


@positive("P04 preferred-label difference is a style finding, not a missing role")
def p04():
    _obs, res = evaluate_fixture("page-02-accepted-aliases.qmd", contrast())
    probs = []
    if outcomes(res, kind="missing_required_role", role="method"):
        probs.append("the method role was reported MISSING although its alias is present")
    lab = outcomes(res, kind="preferred_label_difference", role="method")
    if len(lab) != 1:
        probs.append("expected exactly one preferred-label difference for `method`, got %d" % len(lab))
    elif lab[0]["outcome"] != "probable_inconsistency":
        probs.append("preferred-label difference should be a probable_inconsistency, got %s" % lab[0]["outcome"])
    elif lab[0]["severity"] != "low":
        probs.append("preferred-label difference should be LOW severity, got %r" % lab[0]["severity"])
    elif lab[0]["finding_class"] != "mechanical":
        probs.append("preferred-label difference should be mechanical, got %r" % lab[0]["finding_class"])
    return probs


@positive("P05 a declared variant resolves from durable profile rules")
def p05():
    p = contrast()
    # a path-pattern variant: the trusted, profile-declared selector
    p["variants"].append({"variant_id": "appendix", "title": "Appendix",
                          "selection_rules": [{"source": "profile_declared_path_pattern",
                                               "pattern": "pages/appendix-*.qmd", "role": "decisive"}],
                          "evidence": "synthetic"})
    obs = pa.observe("pages/appendix-a.qmd", PAGE_YAML_TITLE_OK)
    v = pev.resolve_variant(p, "pages/appendix-a.qmd", obs)
    probs = []
    if v["variant_id"] != "appendix" or v["resolution"] != "selected":
        probs.append("path-pattern variant did not resolve: %s" % v)
    if not any(d["source"] == "profile_declared_path_pattern"
               for d in (v["evidence"]["appendix"]["decisive"])):
        probs.append("variant resolution carries no decisive profile-declared evidence")
    # and the metadata-selected NON-relaxing variant still works
    _o2, res2 = evaluate_fixture("page-04-capstone.qmd", contrast())
    if res2["variant"]["variant_id"] != "capstone_lesson":
        probs.append("the non-relaxing metadata-selected variant did not resolve: %s" % res2["variant"])
    return probs


@positive("P06 an optional section's absence is not a failure")
def p06():
    _obs, res = evaluate_fixture("page-02-accepted-aliases.qmd", contrast())
    probs = []
    prac = outcomes(res, role="practice")
    if not prac:
        probs.append("the optional role produced no evaluation at all (evidence lost)")
    elif prac[0]["outcome"] != "conforms":
        probs.append("an absent OPTIONAL role should conform, got %s" % prac[0]["outcome"])
    if any(e.get("role_id") == "practice" for e in finding_outcomes(res)):
        probs.append("an absent optional role produced a finding")
    return probs


@positive("P07 a topic-dependent section is evaluated only where it applies")
def p07():
    probs = []
    _o1, r1 = evaluate_fixture("page-03-topic-dependent.qmd", contrast())
    present = outcomes(r1, role="data_note")
    if not present or present[0]["outcome"] != "conforms":
        probs.append("a PRESENT topic-dependent role should conform, got %s" % [e["outcome"] for e in present])
    _o2, r2 = evaluate_fixture("page-01-preferred-labels.qmd", contrast())
    absent = outcomes(r2, role="data_note")
    if not absent or absent[0]["outcome"] != "not_applicable":
        probs.append("an ABSENT topic-dependent role should be not_applicable, got %s"
                     % [e["outcome"] for e in absent])
    if any(e.get("role_id") == "data_note" for e in finding_outcomes(r2)):
        probs.append("an absent topic-dependent role produced a finding")
    # the topic-dependent PATTERN behaves the same way
    if not outcomes(r1, role=None, kind=None):
        probs.append("no evaluations produced")
    pats1 = [e for e in r1["evaluations"] if e.get("pattern_id") == "opt_worked_code"]
    pats2 = [e for e in r2["evaluations"] if e.get("pattern_id") == "opt_worked_code"]
    if not pats1 or pats1[0]["outcome"] != "conforms":
        probs.append("the topic-dependent pattern should conform where present, got %s"
                     % [e["outcome"] for e in pats1])
    if not pats2 or pats2[0]["outcome"] != "not_applicable":
        probs.append("the topic-dependent pattern should be not_applicable where absent, got %s"
                     % [e["outcome"] for e in pats2])
    return probs


@positive("P08 an intentional exception is preserved without a repair finding")
def p08():
    p = contrast()
    p["variants"].append({"variant_id": "brief_note", "title": "Brief note",
                          "selection_rules": [{"source": "profile_declared_path_pattern",
                                               "pattern": "pages/brief-*.qmd", "role": "decisive"}],
                          "evidence": "synthetic"})
    for r in p["structural_roles"]:
        if r["role_id"] == "wrap_up":
            r["applicability"]["brief_note"] = "not_applicable"
    p["permitted_exceptions"] = [{"exception_id": "exc_brief", "scope": "variant", "variant": "brief_note",
                                  "excuses_roles": ["wrap_up"], "allows_unmatched_headings": False,
                                  "inherited": False, "requires_human_confirmation": False,
                                  "rationale": "a brief note deliberately has no closing section",
                                  "evidence": "synthetic fixture"}]
    obs, res = evaluate_text(PAGE_MISSING_REQUIRED_ROLE, p, "pages/brief-a.qmd")
    probs = []
    exc = outcomes(res, outcome="intentional_exception")
    if not exc:
        probs.append("the permitted exception did not fire (got %s)"
                     % [(e["outcome"], e.get("role_id")) for e in res["evaluations"]])
    elif exc[0].get("exception_id") != "exc_brief":
        probs.append("the wrong exception fired: %s" % exc[0].get("exception_id"))
    if finding_outcomes(res):
        probs.append("an excused absence still produced a finding")
    if res.get("applied_exceptions") != ["exc_brief"]:
        probs.append("applied_exceptions not recorded: %s" % res.get("applied_exceptions"))
    # the exception must NOT excuse an unrelated role
    obs2, res2 = evaluate_text(PAGE_NO_H1.replace("## How it works\n\nMethod.\n\n", ""), p, "pages/brief-b.qmd")
    if not outcomes(res2, kind="missing_required_role", role="method"):
        probs.append("the exception suppressed an UNRELATED missing role (method)")
    # and the no-change ledger preserves it
    nc = fc._no_change_ledger([("pages/brief-a.qmd", "working/x", obs, res)], p)
    if not any(e["kind"] == "intentional_exception" for e in nc):
        probs.append("the no-change ledger lost the intentional exception")
    return probs


@positive("P09 an unresolved family decision stays advisory and raises a question")
def p09():
    p = contrast()
    for r in p["structural_roles"]:
        if r["role_id"] == "wrap_up":
            r["applicability"] = {"default": "required"}
    p["unresolved_decisions"] = [{
        "decision_id": "closing_posture", "status": "unresolved",
        "question": "Should the closing section be required or advisory?",
        "affects_roles": ["wrap_up"], "conservative_behavior": "advisory",
        "recommended_option": "b", "decision_options": [
            {"option_id": "a", "label": "Required", "consequence": "an omission is a finding"},
            {"option_id": "b", "label": "Advisory", "consequence": "an omission is recorded only"}]}]
    _obs, res = evaluate_text(PAGE_MISSING_REQUIRED_ROLE, p, "pages/p.qmd")
    probs = []
    if outcomes(res, kind="missing_required_role", role="wrap_up"):
        probs.append("a role affected by an OPEN decision produced a blocking missing-role finding")
    hd = outcomes(res, outcome="human_decision_needed", role="wrap_up")
    if not hd:
        probs.append("no human_decision_needed outcome for the affected role")
    elif hd[0].get("related_decision") != "closing_posture":
        probs.append("the outcome does not name the open decision")
    elif hd[0].get("effective_applicability") != "advisory":
        probs.append("the affected role's effective posture is not advisory: %r"
                     % hd[0].get("effective_applicability"))
    return probs


@positive("P10 findings enter and persist through the Polish workspace")
def p10(state=None):
    probs = []
    with _run_dir("fc_val_workspace") as run:
        op = fc.FormatConsistencyOperation.open(run, ROOT, os.path.join(FIXTURE_DIR,
                                                                        "format_consistency_operation.yml"))
        op.inspect(run)
        for name in (wb.WORKSPACE, wb.LEDGER, wb.BASELINE, wb.SESSION_LOG,
                     wb.SELECTED_CONTROL_SET, wb.RESOLVED_RUN_PLAN):
            if not os.path.exists(wb.sp(run, name)):
                probs.append("durable record missing on disk: %s" % name)
        led = wb.load_ledger(run)
        if not led.get("findings"):
            probs.append("no findings persisted")
        if not led.get("no_change_ledger"):
            probs.append("no preserved negative evidence persisted")
        if not led.get("original_finding_ids"):
            probs.append("original_finding_ids not pinned")
        coh = wb.verify_coherence(run)
        if coh:
            probs.append("workspace is incoherent: %s" % coh)
        # the contrasting family produces exactly the expected single style finding
        kinds = [f["finding_id"].split("-")[1] for f in led["findings"]]
        if kinds != ["preferredl"]:
            probs.append("unexpected finding set for the contrasting family: %s"
                         % [f["finding_id"] for f in led["findings"]])
    return probs


@positive("P11 normal/detailed/audit views derive from one durable state")
def p11():
    probs = []
    with _run_dir("fc_val_views") as run:
        op = fc.FormatConsistencyOperation.open(run, ROOT, os.path.join(FIXTURE_DIR,
                                                                        "format_consistency_operation.yml"))
        op.inspect(run)
        v = op.decision_views(run)
        for lvl in ("normal", "detailed", "audit"):
            if lvl not in v:
                probs.append("view %s missing" % lvl)
        led = wb.load_ledger(run)
        n = v["normal"]
        if n["scope_inspected"]["pages_inspected"] != len(op.corpus):
            probs.append("normal view page count disagrees with the corpus")
        if n["course_files_changed"] != 0 or n["any_write_performed"]:
            probs.append("a read-only inspection reported a write")
        detailed_ids = {r["finding_id"] for rows in v["detailed"]["findings_by_type"].values() for r in rows}
        ledger_ids = {f["finding_id"] for f in led["findings"]}
        if detailed_ids != ledger_ids:
            probs.append("detailed view findings disagree with the ledger: %s vs %s" % (detailed_ids, ledger_ids))
        audit_ids = {f["finding_id"] for f in v["audit"]["finding_lifecycle"]}
        if audit_ids != ledger_ids:
            probs.append("audit view findings disagree with the ledger")
        if len(v["audit"]["corpus"]) != len(op.corpus):
            probs.append("audit view corpus is incomplete")
        if not v["audit"]["preserved_negative_evidence"]:
            probs.append("audit view preserves no negative evidence")
        if v["audit"]["untouched_verification"]["write_path_present"]:
            probs.append("audit view claims a write path exists")
        txt = op.report(run)
        if "0 course file(s) changed" not in txt:
            probs.append("the run report does not state that no course file changed")
    return probs


@positive("P12 a repeated inspection preserves finding identity (no duplicates)")
def p12():
    probs = []
    with _run_dir("fc_val_resume") as run:
        spec = os.path.join(FIXTURE_DIR, "format_consistency_operation.yml")
        op = fc.FormatConsistencyOperation.open(run, ROOT, spec)
        op.inspect(run)
        first = [f["finding_id"] for f in wb.load_ledger(run)["findings"]]
        pinned = wb.load_ledger(run)["original_finding_ids"]
        # a genuinely SEPARATE reconstruction from disk, as a resumed session would do
        op2 = fc.FormatConsistencyOperation.from_workspace(run, ROOT)
        res = op2.run_recheck(run)
        led2 = wb.load_ledger(run)
        second = [f["finding_id"] for f in led2["findings"]]
        if sorted(first) != sorted(second):
            probs.append("finding ids changed across a resumed inspection: %s -> %s" % (first, second))
        if len(second) != len(set(second)):
            probs.append("duplicate finding ids after re-inspection: %s" % second)
        if res["new_finding_ids"]:
            probs.append("re-inspecting unchanged material produced NEW findings: %s" % res["new_finding_ids"])
        if led2["original_finding_ids"] != pinned:
            probs.append("the pinned original finding-id set drifted")
        if not all(f.get("observation_history") for f in led2["findings"]):
            probs.append("a refined finding kept no observation history")
        if wb.verify_coherence(run):
            probs.append("incoherent after resumption: %s" % wb.verify_coherence(run))
    return probs


@positive("P14 an ungrounded `required` expectation is downgraded to advisory and the downgrade is recorded")
def p14():
    """The guard that stops a proposed, unapproved profile from holding blocking authority."""
    probs = []
    # (a) a profile-only basis with NO independent human decision supplied -> downgraded
    p = contrast()
    p["lifecycle"] = "proposed"
    for r in p["structural_roles"]:
        if r["role_id"] == "wrap_up":
            r["authority_basis"] = {"kind": "human_profile_decision", "evidence": "synthetic"}
    _o, res = evaluate_text(PAGE_MISSING_REQUIRED_ROLE, p, decisions=())
    ev = outcomes(res, role="wrap_up")
    if not ev:
        probs.append("(a) the role produced no evaluation")
    elif ev[0]["outcome"] == "probable_inconsistency":
        probs.append("(a) an UNGROUNDED required expectation produced a blocking finding")
    elif ev[0].get("effective_applicability") != "advisory":
        probs.append("(a) posture is %r, expected advisory" % ev[0].get("effective_applicability"))
    elif not ev[0].get("posture_downgrade_reason"):
        probs.append("(a) the downgrade was applied but not RECORDED")

    # (a2) LIFECYCLE AND SELF-RECORDED APPROVAL GROUND NOTHING. The same profile marked `active` with a
    #      well-formed, human-named, reference-bearing approval written into its own file is refused
    #      outright — it never even reaches evaluation, so it cannot acquire authority by self-assertion.
    p2 = contrast()
    p2["lifecycle"] = "active"
    p2["approved_by"] = "Matt Hester"
    p2["approval_ref"] = "recorded elsewhere, allegedly"
    for r in p2["structural_roles"]:
        if r["role_id"] == "wrap_up":
            r["authority_basis"] = {"kind": "human_profile_decision", "evidence": "synthetic"}
    esc = pev.profile_authority_escalations(p2)
    if not any("approved_by" in e for e in esc):
        probs.append("(a2) a profile recording its own approval was not refused: %s" % esc)
    sub, _ = expect_raises(lambda: evaluate_text(PAGE_MISSING_REQUIRED_ROLE, p2, decisions=()),
                           pev.ProfileEvalError)
    probs += ["(a2) " + s for s in sub]

    # (b) an inherited_control basis is grounded ONLY when the run actually exercises that control.
    #     `method` is the role whose basis is inherited_control (`wrap_up`'s is human_profile_decision).
    page_no_method = "# T\n\n## Why this matters\n\no\n\n## Wrap-up\n\nc\n"
    _o, res2 = evaluate_text(page_no_method, contrast(), grounded=set())
    ev2 = outcomes(res2, role="method")
    if ev2 and ev2[0]["outcome"] == "probable_inconsistency":
        probs.append("(b) an expectation was blocking with NO control exercised by the run")
    elif ev2 and ev2[0].get("effective_applicability") != "advisory":
        probs.append("(b) posture is %r, expected advisory" % ev2[0].get("effective_applicability"))
    # ...and grounded again once the control IS exercised
    _o, res3 = evaluate_text(page_no_method, contrast())
    if not outcomes(res3, kind="missing_required_role", role="method"):
        probs.append("(b) a properly grounded expectation stopped being blocking (the guard over-fires)")

    # (c) the real Integral Transforms profile has no independent human decision recorded for it, so its
    #     profile-only required roles are downgraded -- the acceptance case depends on this, assert it
    itx = load(ITX_PROFILE)
    for f in ("approved_by", "approval_ref", "human_approved", "profile_approved", "selected_for_course"):
        if f in itx:
            probs.append("(c) the first real profile records its own approval via %r" % f)
    spine = next(r for r in itx["structural_roles"] if r["role_id"] == "learning_goals")
    posture, reason = pev.effective_posture(itx, spine, "instructional_unit", GROUNDED, ())
    if posture != "advisory" or not reason:
        probs.append("(c) an unapproved profile's required role was not downgraded: %r / %r" % (posture, reason))
    return probs


@positive("P15 an inspection ledger is held to the inspection invariants, not the repair ones")
def p15():
    """The new ledger_mode branch: an inspection ledger has no batch and resolves nothing."""
    import check_polish_findings_ledger as cpfl
    probs = []
    with _run_dir("fc_val_ledgermode") as run:
        op = fc.FormatConsistencyOperation.open(run, ROOT, os.path.join(FIXTURE_DIR,
                                                                        "format_consistency_operation.yml"))
        op.inspect(run)
        path = wb.sp(run, wb.LEDGER)
        errs = cpfl.validate(path)
        if errs:
            probs.append("a real inspection ledger was rejected: %s" % errs)
        led = wb.load_ledger(run)
        if led.get("ledger_mode") != "inspection":
            probs.append("the produced ledger does not declare ledger_mode: inspection")
        # the mode is not a free pass: an inspection ledger claiming a batch or a resolution is refused
        bad = dict(led)
        bad["findings"] = [dict(f) for f in led["findings"]]
        bad["findings"][0]["change_batch_refs"] = ["B-x"]
        tmp = wb.sp(run, "tampered_ledger.yml")
        wb.dump_yaml(bad, tmp)
        if not any("change batch" in e for e in cpfl.validate(tmp)):
            probs.append("an INSPECTION ledger claiming a change batch was accepted")
        bad2 = dict(led)
        bad2["findings"] = [dict(f) for f in led["findings"]]
        bad2["findings"][0]["disposition"] = "resolved"
        wb.dump_yaml(bad2, tmp)
        if not any("resolved in an INSPECTION ledger" in e for e in cpfl.validate(tmp)):
            probs.append("an INSPECTION ledger resolving a finding was accepted")
        # and a REPAIR ledger (mode absent) is still judged exactly as before
        legacy = dict(led)
        legacy.pop("ledger_mode", None)
        wb.dump_yaml(legacy, tmp)
        if not any("applied change batch" in e for e in cpfl.validate(tmp)):
            probs.append("a repair-mode ledger no longer requires an applied change batch (regression)")
    return probs


@positive("P13 real read-only Integral Transforms acceptance run")
def p13():
    spec = load(ITX_SPEC)
    aroot = os.path.join(ROOT, spec["artifact_root"])
    if not os.path.isdir(aroot):
        SKIPPED.append("SKIPPED[P13]: real Integral Transforms run — the course tree is not present at %s" % aroot)
        return []
    probs = []
    before = _hash_tree(aroot, spec["readable_scope"])
    with _run_dir("fc_val_itx") as run:
        op = fc.FormatConsistencyOperation.open(run, ROOT, ITX_SPEC)
        op.inspect(run)
        v = op.decision_views(run)
        n = v["normal"]
        if n["scope_inspected"]["pages_inspected"] != 15:
            probs.append("expected 15 lesson pages, inspected %d" % n["scope_inspected"]["pages_inspected"])
        if sorted(n["variants_recognized"]) != ["instructional_unit", "orientation_unit"]:
            probs.append("expected 2 variants, got %s" % n["variants_recognized"])
        # The course is a LIVE tree that authorized repairs legitimately change, so this case asserts the
        # STABLE acceptance properties and never pins a count a lawful repair would move. What must hold
        # either way: at most one probable inconsistency, and if one exists it is the week-15 LABEL issue
        # (never a missing role); if none exists, the role must be present and CONFORMING — i.e. the
        # finding went away because the page was repaired, not because the analyzer stopped looking.
        if n["probable_inconsistencies"] > 1:
            probs.append("expected at most 1 probable inconsistency, got %d" % n["probable_inconsistencies"])
        if n["intentional_exceptions"] != 1:
            probs.append("expected exactly 1 intentional exception, got %d" % n["intentional_exceptions"])
        if n["course_files_changed"] != 0:
            probs.append("a read-only run reported %d changed course files" % n["course_files_changed"])
        summary = op._summary(run)
        led = wb.load_ledger(run)
        style = [f for f in led["findings"] if "preferredl" in f["finding_id"]]
        if len(style) > 1:
            probs.append("more than one preferred-label finding: %s" % [f["finding_id"] for f in style])
        elif len(style) == 1 and "week-15" not in str(style[0].get("evidence")):
            probs.append("the preferred-label finding is not the expected week-15 one: %s"
                         % style[0]["finding_id"])
        # whichever side of the repair the tree is on, the ROLE must be recognized as present
        w15 = [r for r in (summary.get("corpus") or []) if "week-15" in r]
        if not w15:
            probs.append("week-15 is not in the inspected corpus")
        else:
            obs = load(os.path.join(run, "observations", w15[0].replace("/", "_") + ".yml"))
            audit = [e for e in (obs.get("evaluations") or [])
                     if e.get("role_id") == "convention_verification_audit"]
            roles = [e for e in (obs.get("evaluations") or []) if e.get("mismatch_kind") == "missing_required_role"]
            if roles:
                probs.append("week-15 produced a missing-role finding: %s" % [e.get("role_id") for e in roles])
            if not any(e.get("outcome") in ("conforms", "probable_inconsistency") for e in audit):
                probs.append("the convention/verification role is no longer recognized on week-15: %s"
                             % [(e.get("outcome"), e.get("mismatch_kind")) for e in audit])
        for f in led["findings"]:
            ev = str(f.get("evidence"))
            if "missing required role" in ev:
                probs.append("a FALSE missing-role finding was produced: %s" % f["finding_id"])
            if "title policy" in ev or "duplicate visible title" in ev:
                probs.append("a FALSE title/H1 finding was produced: %s" % f["finding_id"])
        for cand in ("Overview", "Practice", "Worked Example"):
            if any(cand in str(f.get("evidence")) for f in led["findings"]):
                probs.append("a generic-vocabulary section %r leaked into a finding" % cand)
        if summary.get("course_files_written"):
            probs.append("the run recorded written course files")
        # every write verb refuses
        for verb, call in (("preview", lambda: op.preview(run)), ("approve", lambda: op.approve(run, "x")),
                           ("apply", lambda: op.apply(run))):
            p, _ = expect_raises(call, fc.FormatConsistencyError)
            if p:
                probs.append("%s on the real course did not fail closed: %s" % (verb, p))
    after = _hash_tree(aroot, spec["readable_scope"])
    if before != after:
        probs.append("THE REAL COURSE CHANGED during a read-only run: %s"
                     % sorted(set(before.items()) ^ set(after.items())))
    return probs


# ============================ NEGATIVES =========================================================
@negative("N01 an operation with no course-family profile selected fails closed")
def n01():
    req = load(os.path.join(FIXTURE_DIR, "selection_request.yml"))
    req.pop("template_profile_selection", None)
    with _temp_selection(req) as rel:
        probs, _ = expect_raises(lambda: wb.resolve_plan(tempfile.mkdtemp(), ROOT, rel, persist=False,
                                                         template_kind=fc.TEMPLATE_KIND),
                                 wb.WorkbenchError, pr.ResolverError)
    return probs


@negative("N02 an unknown profile id fails closed")
def n02():
    req = load(os.path.join(FIXTURE_DIR, "selection_request.yml"))
    req["template_profile_selection"][0]["template_profile"] = "template_profile:does_not_exist"
    with _temp_selection(req) as rel:
        probs, _ = expect_raises(lambda: wb.resolve_plan(tempfile.mkdtemp(), ROOT, rel, persist=False,
                                                         template_kind=fc.TEMPLATE_KIND),
                                 wb.WorkbenchError, pr.ResolverError)
    return probs


@negative("N03 a profile of the wrong family/kind is not applicable and fails closed")
def n03():
    req = load(os.path.join(FIXTURE_DIR, "selection_request.yml"))
    # the GENERIC public page profile: a real, registered, authority-safe profile of a DIFFERENT kind
    req["template_profile_selection"][0]["template_profile"] = "template_profile:page_anatomy_public_course_page"
    with _temp_selection(req) as rel:
        probs, _ = expect_raises(lambda: wb.resolve_plan(tempfile.mkdtemp(), ROOT, rel, persist=False,
                                                         template_kind=fc.TEMPLATE_KIND),
                                 wb.WorkbenchError, pr.ResolverError)
    # and asking for the right kind while naming the generic profile also fails
    req2 = load(os.path.join(FIXTURE_DIR, "selection_request.yml"))
    req2["template_profile_selection"][0]["template_profile"] = "template_profile:page_anatomy_public_course_page"
    req2["template_profile_selection"][0]["expected_kind"] = "course_family_page_anatomy"
    with _temp_selection(req2) as rel2:
        p2, _ = expect_raises(lambda: wb.resolve_plan(tempfile.mkdtemp(), ROOT, rel2, persist=False,
                                                      template_kind=fc.TEMPLATE_KIND),
                              wb.WorkbenchError, pr.ResolverError)
    return probs + p2


@negative("N04-N06,N10-N12 malformed/colliding/authority-grabbing profiles are all rejected")
def n04():
    """The static profile checker's own fail-closed set, asserted case by case so a fixture that stops
    being rejected for its OWN reason is caught (not merely 'something errored')."""
    want = {
        "duplicate_role_ids": "duplicate semantic role_id",
        "alias_collision": "alias collision",
        "anchor_collision": "anchor collision",
        "grants_write_authority": "write_authorization",
        "certifies_and_gates": "certifies_accessibility",
        "missing_grants_no_authority": "grants_no_authority: missing",
        "required_without_authority_basis": "authority_basis.kind",
        "authority_basis_not_inherited": "does not list in inherited_controls",
        # a profile may not authorize itself, in ANY of the shapes that attempt it
        "profile_marks_itself_human_approved": "may not carry 'human_approved'",
        "profile_records_its_own_approver": "may not carry 'approval_ref'",
        "profile_selects_itself_for_course": "may not carry 'selected_for_course'",
        "variant_named_default": "is reserved",
        "variant_reads_untrusted_metadata": "trusted_metadata_fields",
        "ungoverned_variant_selector": "ungoverned source",
        "severity_above_engine_ceiling": "exceeds the engine ceiling",
        "profile_sets_finding_class": "engine-owned",
        "optional_pattern_marked_required": "may never be required",
        "ungoverned_applicability_mode": "not a governed applicability mode",
        "exception_excuses_unknown_role": "excuses unknown role",
        "unresolved_decision_conservatively_blocking": "never be conservatively blocking",
        "decision_carries_prebaked_human_answer": "never pre-baked",
        "carries_private_field": "private field name",
        "carries_generic_page_anatomy_fields": "generic page_anatomy field",
        "ungoverned_match_mode": "not governed",
        "overrides_controls": "overrides_controls must be",
    }
    probs = []
    found = {os.path.basename(p)[:-len(".bad.yml")]
             for p in glob.glob(os.path.join(ROOT, "examples", "course_family_profile_fixtures", "*.bad.yml"))}
    missing = sorted(set(want) - found)
    if missing:
        probs.append("bad-profile fixture(s) missing from the repository: %s" % missing)
    for name, needle in sorted(want.items()):
        path = os.path.join(ROOT, "examples", "course_family_profile_fixtures", "%s.bad.yml" % name)
        if not os.path.exists(path):
            continue
        errs = ccfp.validate(path)
        if not errs:
            probs.append("%s was NOT rejected" % name)
        elif not any(needle in e for e in errs):
            probs.append("%s was rejected for the WRONG reason (wanted %r): %s" % (name, needle, errs))
    # every canonical profile must still pass
    for p in ccfp._family_profiles():
        e = ccfp.validate(p)
        if e:
            probs.append("a canonical profile was rejected: %s" % e)
    return probs


@negative("N07 an ambiguous role match is reported, never silently resolved")
def n07():
    p = contrast()
    for r in p["structural_roles"]:
        if r["role_id"] == "practice":
            r["accepted_anchors"] = ["closing_anchor"]      # matches by ANCHOR what wrap_up matches by LABEL
    _obs, res = evaluate_text(PAGE_AMBIGUOUS, p, "pages/p.qmd")
    probs = []
    heading_amb = [e for e in outcomes(res, outcome="insufficient_evidence", kind="ambiguous_role_match")
                   if e.get("candidate_roles")]
    if not heading_amb:
        probs.append("an ambiguous heading did not produce insufficient_evidence: %s"
                     % [(e["outcome"], e.get("mismatch_kind")) for e in res["evaluations"]])
    elif sorted(heading_amb[0]["candidate_roles"]) != ["practice", "wrap_up"]:
        probs.append("the ambiguity does not name both candidate roles: %s" % heading_amb[0]["candidate_roles"])
    binding = [b for b in res["role_bindings"] if b["confidence"] == "ambiguous"]
    if not binding:
        probs.append("no ambiguous binding recorded")
    elif binding[0]["normalized_role"] is not None:
        probs.append("the engine SILENTLY chose a role for an ambiguous heading: %s" % binding[0])
    # ...and neither candidate role may be reported ABSENT: the label is literally on the page, so a
    # missing-role finding would be false. Each candidate gets insufficient_evidence instead.
    for rid in ("wrap_up", "practice"):
        if outcomes(res, kind="missing_required_role", role=rid):
            probs.append("candidate role %s of an ambiguous heading was reported MISSING (false finding)" % rid)
        role_amb = [e for e in outcomes(res, outcome="insufficient_evidence", role=rid) if e.get("candidate_of")]
        if not role_amb:
            probs.append("candidate role %s produced no insufficient_evidence record" % rid)
    return probs


@negative("N08 a variant that cannot be resolved fails closed for review")
def n08():
    p = contrast()
    for v in p["variants"]:
        v.pop("default", None)
        v["selection_rules"] = [{"source": "profile_declared_path_pattern",
                                 "pattern": "pages/never-matches-*.qmd", "role": "decisive"}]
    _obs, res = evaluate_text(PAGE_YAML_TITLE_OK, p, "pages/p.qmd")
    probs = []
    if res["variant"]["variant_id"] is not None:
        probs.append("a page with no resolvable variant was assigned %r" % res["variant"]["variant_id"])
    unres = outcomes(res, outcome="insufficient_evidence", kind="unresolved_variant")
    if not unres:
        probs.append("no unresolved_variant outcome produced")
    if len(res["evaluations"]) != 1:
        probs.append("the page was evaluated against role expectations despite an unresolved variant")
    # two matching variants are ambiguous, not "pick one"
    p2 = contrast()
    for v in p2["variants"]:
        v.pop("default", None)
        v["selection_rules"] = [{"source": "profile_declared_path_pattern", "pattern": "pages/*.qmd",
                                 "role": "decisive"}]
    _o2, r2 = evaluate_text(PAGE_YAML_TITLE_OK, p2, "pages/p.qmd")
    if r2["variant"]["resolution"] != "unresolved_ambiguous":
        probs.append("two matching variants did not produce an ambiguity: %s" % r2["variant"]["resolution"])
    return probs


@negative("N09 a page may not self-select a RELAXING variant through its own metadata")
def n09():
    p = contrast()
    p["trusted_metadata_fields"] = ["lesson_kind"]
    # make the metadata-selected variant genuinely EASIER than the default
    for r in p["structural_roles"]:
        if r["role_id"] in ("method", "wrap_up"):
            r["applicability"]["capstone_lesson"] = "not_applicable"
    probs = []
    if not pev.variant_relaxes(p, "capstone_lesson"):
        probs.append("the engine failed to notice the variant relaxes expectations")
    obs, res = evaluate_fixture("page-04-capstone.qmd", p)
    v = res["variant"]
    if v["variant_id"] == "capstone_lesson":
        probs.append("a page selected a RELAXING variant using its own metadata")
    if "capstone_lesson" not in (v.get("refused_variants") or []):
        probs.append("the refusal was not recorded as evidence: %s" % v)
    if v["variant_id"] != pev.default_variant(p):
        probs.append("the refused page did not fall back to the non-relaxing default: %s" % v["variant_id"])
    # the page is then held to the FULL default expectations, not the easier ones it asked for
    for rid in ("method", "wrap_up"):
        ev = outcomes(res, role=rid)
        if not ev:
            probs.append("role %s was not evaluated at all after the refusal" % rid)
        elif ev[0].get("effective_applicability") == "not_applicable":
            probs.append("role %s was evaluated at the RELAXED posture the page asked for" % rid)
    # ...and a page that is genuinely short is now caught by those full expectations
    _o2, res2 = evaluate_text("---\nlesson_kind: capstone\n---\n\n# Short capstone\n\n"
                              "## Why this matters\n\nOrientation only.\n", contrast_with_relaxing_capstone(),
                              "pages/page-04-capstone.qmd")
    if not outcomes(res2, kind="missing_required_role"):
        probs.append("after refusing the downgrade, the full expectations were not enforced")
    return probs


def contrast_with_relaxing_capstone():
    p = contrast()
    p["trusted_metadata_fields"] = ["lesson_kind"]
    for r in p["structural_roles"]:
        if r["role_id"] in ("method", "wrap_up"):
            r["applicability"]["capstone_lesson"] = "not_applicable"
    return p


@negative("N13 private content can neither be observed nor leak into an observation")
def n13():
    probs = []
    # the refusal must be the PRIVATE-PATH one, on a file that genuinely EXISTS — otherwise a generic
    # "artifact not found" would satisfy the test and the guard could be deleted without failing it
    tmp = tempfile.mkdtemp(prefix="fc_obs_")
    try:
        for rel in ("assessment_production/secret.qmd", "notes/unit_key.md", "pages/ok.qmd"):
            full = os.path.join(tmp, *rel.split("/"))
            os.makedirs(os.path.dirname(full), exist_ok=True)
            io.open(full, "w", encoding="utf-8").write("# t\n")
        for rel in ("assessment_production/secret.qmd", "notes/unit_key.md"):
            p, msg = expect_raises(lambda r=rel: pa.observe_file(tmp, r), pa.PageAnatomyError)
            probs += p
            if not p and "private" not in msg.lower():
                probs.append("%s was refused for the wrong reason (%r) — the file exists, so the refusal "
                             "must be the private-path guard" % (rel, msg))
        # ...and a non-private file in the same root IS observable, proving the guard is selective
        try:
            pa.observe_file(tmp, "pages/ok.qmd")
        except pa.PageAnatomyError as e:
            probs.append("a NON-private file in the same root was refused: %s" % e)
        # escape refusal likewise names the escape, on a path that exists outside the root
        p2, msg2 = expect_raises(lambda: pa.observe_file(os.path.join(tmp, "pages"),
                                                         "../assessment_production/secret.qmd"),
                                 pa.PageAnatomyError)
        probs += p2
        if not p2 and not any(w in msg2.lower() for w in ("private", "escape")):
            probs.append("a path escaping the artifact root was refused for the wrong reason: %r" % msg2)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    tainted = pa.observe("pages/p.qmd", "# T\n\n[key](../assessment_production/item_key.qmd)\n")
    if not pa.observation_private_leaks(tainted):
        probs.append("a private path inside an observation was not detected as a leak")
    tainted2 = {"artifact": {"path": "ok"}, "features": {"rubric": "x"}}
    if not pa.observation_private_leaks(tainted2):
        probs.append("a private FIELD NAME inside an observation was not detected")
    clean = pa.observe("pages/p.qmd", PAGE_YAML_TITLE_OK)
    if pa.observation_private_leaks(clean):
        probs.append("a clean observation was wrongly flagged as leaking")
    return probs


@negative("N14 the generic engine contains no course-specific identifier")
def n14():
    probs = []
    for mod in (pa, pev, fc):
        toks = mod.family_specific_tokens()
        if toks:
            probs.append("%s carries course-family token(s): %s" % (mod.__name__, toks))
    # positive control: the detector must actually detect
    fd, tmp = tempfile.mkstemp(suffix=".py")
    os.close(fd)
    try:
        io.open(tmp, "w", encoding="utf-8").write("X = 'Convention & verification audit'\n")
        if not pa.family_specific_tokens(tmp):
            probs.append("the course-specific-token detector does not detect a planted token")
    finally:
        os.unlink(tmp)
    # the workbench runtime stays pure, and the new adapter does not bypass the runtime
    if wb.runtime_purity_problems():
        probs.append("the shared runtime lost purity: %s" % wb.runtime_purity_problems())
    for driver in ("polish_format_consistency.py", "polish_profile_eval.py", "polish_page_anatomy.py"):
        hits = wb.driver_bypass_problems(os.path.join(ROOT, "scripts", driver))
        if hits:
            probs.append("%s bypasses the runtime: %s" % (driver, hits))
    return probs


@negative("N15-N19 real structural violations ARE reported under a grounded profile")
def n15():
    probs = []
    p = contrast()
    _o, r = evaluate_text(PAGE_MISSING_REQUIRED_ROLE, p)
    miss = outcomes(r, kind="missing_required_role", role="wrap_up")
    if not miss or miss[0]["outcome"] != "probable_inconsistency":
        probs.append("N15 a grounded missing required role was not reported: %s"
                     % [(e["outcome"], e.get("mismatch_kind")) for e in r["evaluations"]])
    elif miss[0].get("effective_applicability") != "required":
        probs.append("N15 the grounded role was not evaluated at required posture")

    _o, r = evaluate_text(PAGE_DUPLICATE_ROLE, p)
    if not outcomes(r, kind="cardinality_violation", role="method"):
        probs.append("N16 a duplicate role beyond cardinality was not reported")

    p_order = contrast()
    p_order["order_policy"] = "strict_relative"
    _o, r = evaluate_text(PAGE_ORDER_VIOLATION, p_order)
    ov = outcomes(r, kind="role_order_violation")
    if not ov or ov[0]["outcome"] != "probable_inconsistency":
        probs.append("N17 a heading-order violation was not reported under strict_relative")
    # ...and stays advisory when the profile's order policy says advisory
    p_advisory = contrast()
    p_advisory["order_policy"] = "advisory"
    _o, r2 = evaluate_text(PAGE_ORDER_VIOLATION, p_advisory)
    ov2 = outcomes(r2, kind="role_order_violation")
    if not ov2 or ov2[0]["outcome"] != "advisory_difference":
        probs.append("N17 an advisory order policy produced a blocking outcome")

    _o, r = evaluate_text(PAGE_DUPLICATE_TITLE, yaml_title_family())
    if not outcomes(r, kind="duplicate_visible_title"):
        probs.append("N18 a duplicate visible title where prohibited was not reported")

    _o, r = evaluate_text(PAGE_NO_H1, p)
    tv = outcomes(r, kind="title_policy_violation")
    if not tv or tv[0]["outcome"] != "probable_inconsistency":
        probs.append("N19 a missing H1 where the contrasting profile REQUIRES one was not reported")
    return probs


@negative("N20-N21 an optional/advisory expectation can never become blocking or move a gate")
def n20():
    probs = []
    # structural invariant over the whole engine: no advisory/no-change outcome is finding-bearing
    for o in ("conforms", "advisory_difference", "intentional_exception", "not_applicable"):
        if o in pev.FINDING_OUTCOMES:
            probs.append("outcome %r is finding-bearing — an advisory/no-change result must never be" % o)
    # a profile cannot raise a severity past the engine ceiling, even by declaring it
    p = contrast()
    p["finding_behavior"] = {"preferred_label_difference": {"severity": "high"},
                             "unmatched_heading": {"severity": "high"}}
    for kind in ("preferred_label_difference", "unmatched_heading"):
        got = pev.severity_for(p, kind)
        ceiling = pev.MISMATCH_KINDS[kind]["ceiling"]
        if pev.SEVERITY_RANK[got] > pev.SEVERITY_RANK[ceiling]:
            probs.append("severity for %s escaped the ceiling: %r > %r" % (kind, got, ceiling))
    # and an inspection asserts only automated gate values, never a human-reserved certification
    with _run_dir("fc_val_gates") as run:
        op = fc.FormatConsistencyOperation.open(run, ROOT, os.path.join(FIXTURE_DIR,
                                                                        "format_consistency_operation.yml"))
        op.inspect(run)
        res = op.run_recheck(run)
        if res["gate_status"] not in wb.AUTOMATED_GATE:
            probs.append("re-inspection asserted a non-automated gate_status %r" % res["gate_status"])
        trace = wb.load_yaml(wb.sp(run, wb.CHECK_RESULT_TRACE))
        for e in trace.get("trace", []):
            if e.get("gate_status") not in wb.AUTOMATED_GATE:
                probs.append("a check-result trace entry claims %r" % e.get("gate_status"))
            if any(w in str(e.get("check")) for w in ("release", "accessibility_conformance", "correctness")):
                probs.append("the inspection asserted a human-reserved gate: %s" % e.get("check"))
        rpt = op.report(run)
        for claim in ("released", "accessible", "verified correct", "release-ready", "publication"):
            if claim in rpt.lower():
                probs.append("the run report claims %r" % claim)
    return probs


@negative("N22 a duplicate finding id is refused by the ledger itself")
def n22():
    led = {"findings": [], "no_change_ledger": []}
    wb.create_finding(led, "FC-x-1", "working/p.qmd", "h", fc.TOOL_FAMILY, "mechanical", "e", "automated",
                      "low", "open")
    probs, _ = expect_raises(
        lambda: wb.create_finding(led, "FC-x-1", "working/p.qmd", "h", fc.TOOL_FAMILY, "mechanical", "e",
                                  "automated", "low", "open"), wb.WorkbenchError)
    # and a finding may never be created without evidence
    p2, _ = expect_raises(
        lambda: wb.create_finding(led, "FC-x-2", "working/p.qmd", "h", fc.TOOL_FAMILY, "mechanical", "  ",
                                  "automated", "low", "open"), wb.WorkbenchError)
    # identity is deterministic and content-independent
    a = pev.finding_identity("tf", "page_anatomy", "prof", "preferred_label_difference", "pages/p.qmd", "r")
    b = pev.finding_identity("tf", "page_anatomy", "prof", "preferred_label_difference", "pages/p.qmd", "r")
    c = pev.finding_identity("tf", "page_anatomy", "prof", "preferred_label_difference", "pages/q.qmd", "r")
    if a != b:
        probs.append("finding identity is not deterministic")
    if a == c:
        probs.append("finding identity does not distinguish artifacts")
    return probs + p2


@negative("N23 every write path on a read-only inspection fails closed")
def n23():
    probs = []
    with _run_dir("fc_val_write") as run:
        op = fc.FormatConsistencyOperation.open(run, ROOT, os.path.join(FIXTURE_DIR,
                                                                        "format_consistency_operation.yml"))
        op.inspect(run)
        for verb, call in (("preview", lambda: op.preview(run, [])),
                           ("approve", lambda: op.approve(run, "Someone")),
                           ("apply", lambda: op.apply(run))):
            p, _ = expect_raises(call, fc.FormatConsistencyError)
            if p:
                probs.append("%s: %s" % (verb, p))
        if os.path.exists(wb.sp(run, wb.CHANGE_BATCH)):
            probs.append("a read-only inspection wrote a change batch")
        if hasattr(op, "rollback"):
            probs.append("a read-only inspection exposes a rollback verb")
        # the spec type itself cannot grow a write path
        spec = load(os.path.join(FIXTURE_DIR, "format_consistency_operation.yml"))
        for field, value in (("writable_scope", ["pages/p.qmd"]), ("write_authorization_ref", "grant.yml"),
                             ("write_authorized", True), ("repair_record", "repair.yml"),
                             ("private_content_grants", ["g"]), ("proof_id", "public_course_repair")):
            bad = dict(spec)
            bad[field] = value
            with _temp_spec(bad) as sp_path:
                if not fc.validate_spec(sp_path, ROOT):
                    probs.append("a spec carrying %r was accepted" % field)
    return probs


@negative("N24 an inspection can neither declare nor enumerate private material")
def n24():
    probs = []
    spec = load(os.path.join(FIXTURE_DIR, "format_consistency_operation.yml"))
    bad = dict(spec)
    bad["readable_scope"] = ["assessment_production/*.qmd"]
    with _temp_spec(bad) as sp_path:
        if not fc.validate_spec(sp_path, ROOT):
            probs.append("a readable_scope reaching assessment_production/ was accepted")
    bad2 = dict(spec)
    bad2["excluded_paths"] = ["private/"]
    with _temp_spec(bad2) as sp_path:
        if not fc.validate_spec(sp_path, ROOT):
            probs.append("a spec that fails to exclude the private markers was accepted")
    # exclusion is CASE-INSENSITIVE: on a case-insensitive filesystem a differently-cased private
    # directory is the SAME directory, so a case-sensitive test would walk straight past it
    for rel in ("Assessment_Production/x.qmd", "ASSESSMENT_PRODUCTION/x.qmd", "notes/Exam_Key.md",
                "HOLDS/h.qmd", "notes/Secure_Exam.qmd"):
        if not fc._excluded(rel, spec["excluded_paths"]):
            probs.append("case-variant private path was NOT excluded: %s" % rel)
        if not pa.is_private_path("Assessment_Production/x.qmd"):
            probs.append("case-variant private path was not recognised by is_private_path")
    # and even a glob that WOULD match private material enumerates nothing private — the walk must not
    # even DESCEND into an excluded directory (listing its names is already absorbing it)
    tmp = tempfile.mkdtemp(prefix="fc_priv_")
    try:
        for rel in ("pages/a.qmd", "assessment_production/item.qmd",
                    "assessment_production/deep/nested/secret.qmd", "Assessment_Production/cased.qmd",
                    "holds/h.qmd", "pages/exam_key.qmd", "lms/x.qmd", "secure/s.qmd"):
            full = os.path.join(tmp, *rel.split("/"))
            os.makedirs(os.path.dirname(full), exist_ok=True)
            io.open(full, "w", encoding="utf-8").write("# t\n")
        got = fc.enumerate_corpus(tmp, ["**/*.qmd", "*/*.qmd", "*/*/*/*.qmd"], spec["excluded_paths"])
        leaked = [g for g in got if g != "pages/a.qmd"]
        if leaked:
            probs.append("the corpus enumerator yielded excluded/private path(s): %s" % leaked)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return probs


@negative("N25 tampered profile-selection provenance fails closed")
def n25():
    probs = []
    with _run_dir("fc_val_tamper") as run:
        spec_path = os.path.join(FIXTURE_DIR, "format_consistency_operation.yml")
        op = fc.FormatConsistencyOperation.open(run, ROOT, spec_path)
        op.inspect(run)
        # (a) tamper the PERSISTED plan: a resumed process must refuse to run against a moved plan
        plan = wb.load_yaml(wb.sp(run, wb.RESOLVED_RUN_PLAN))
        plan["authorization"] = "produce_private"
        wb.dump_yaml(plan, wb.sp(run, wb.RESOLVED_RUN_PLAN))
        p, _ = expect_raises(lambda: fc.FormatConsistencyOperation.from_workspace(run, ROOT).inspect(run),
                             wb.WorkbenchError, fc.FormatConsistencyError)
        probs += ["(a) " + x for x in p]
    # (b) a spec that names a DIFFERENT profile than the resolver pins is refused
    spec = load(os.path.join(FIXTURE_DIR, "format_consistency_operation.yml"))
    spec["course_family_profile"] = "template_profile:course_family_page_anatomy_reading_guide_unit_note"
    with _run_dir("fc_val_mismatch") as run2, _temp_spec(spec, near=FIXTURE_DIR) as sp_path:
        p2, _ = expect_raises(lambda: fc.FormatConsistencyOperation.open(run2, _mroot(), sp_path),
                              fc.FormatConsistencyError)
        probs += ["(b) " + x for x in p2]
    # (c) reopening a run dir with a spec for a different operation is refused
    spec3 = load(os.path.join(FIXTURE_DIR, "format_consistency_operation.yml"))
    spec3["operation_id"] = "fc_someone_elses_operation"
    with _run_dir("fc_val_swap") as run3, _temp_spec(spec3, near=FIXTURE_DIR) as sp3:
        fc.FormatConsistencyOperation.open(run3, ROOT, os.path.join(FIXTURE_DIR,
                                                                    "format_consistency_operation.yml"))
        p3, _ = expect_raises(lambda: fc.FormatConsistencyOperation.open(run3, _mroot(), sp3),
                              fc.FormatConsistencyError)
        probs += ["(c) " + x for x in p3]
    return probs


# ============================ helpers ===========================================================
# WHERE THIS VALIDATOR WRITES (CURR-SUITE-STATE-ISOLATION-V01-001). Every run directory, mutated spec or
# selection request, answer file, and planted decision lives under `<world>/repo/_state/polish/_validation/`,
# where `<world>/repo` is an independent byte copy of the checkout's working files (the committed inputs and
# the code; no `.git`, no `_state`) inside this validator's own `_scratch` allocation. Until 2026-09-19 all of
# it lived under the repository's gitignored `_state/polish/_validation/`, which is why this validator had to
# run alone in the suite. The copy exists because a mutated INPUT must lie under the root an operation is
# opened on: the operation records its spec and selection by paths relative to that root, and the
# decision-ref gate refuses a ref outside it - a directory on another drive can satisfy neither. So the
# cases that open an operation on a mutated input open it on the mirror; every other case still reads the
# committed fixtures and controls from ROOT and resolves against ROOT, exactly as before.
WORLD = rt.ValidationWorld("format-consistency-")


def _mroot():
    """The mirror root (built on first use): the root an operation opened on a mutated input is given."""
    return WORLD.mirror()


def _validation_root():
    p = os.path.join(_mroot(), "_state", "polish", "_validation")
    os.makedirs(p, exist_ok=True)
    return p


class _run_dir:
    def __init__(self, name):
        self.path = os.path.join(_validation_root(), name)

    def __enter__(self):
        shutil.rmtree(self.path, ignore_errors=True)
        os.makedirs(self.path, exist_ok=True)
        return self.path

    def __exit__(self, *a):
        shutil.rmtree(self.path, ignore_errors=True)
        return False


# Mutated specs/requests live under the mirror's `_state/polish/_validation/_scratch` (see the note above).
# A selection request is handed to the resolver as an ABSOLUTE path: `resolve_plan` joins it onto the root
# it is given, and joining an absolute path yields that path, so the resolver still resolves against ROOT's
# canonical records exactly as it did with a ROOT-relative path.
def _scratch():
    p = os.path.join(_validation_root(), "_scratch")
    os.makedirs(p, exist_ok=True)
    return p


class _temp_selection:
    """Write a mutated selection request under the world's scratch; yields its absolute path."""
    def __init__(self, request):
        self.request = request
        self.path = None

    def __enter__(self):
        fd, self.path = tempfile.mkstemp(suffix=".yml", prefix="sel_", dir=_scratch())
        os.close(fd)
        wb.dump_yaml(self.request, self.path)
        return self.path

    def __exit__(self, *a):
        if self.path and os.path.exists(self.path):
            os.unlink(self.path)
        return False


class _temp_spec:
    """A mutated operation spec in the world's scratch. The selection request it names is resolved relative
    to the spec's own directory, so a copy is placed beside it. `validate_spec` may be given ROOT for such
    a spec (it records no path relative to the root); OPENING an operation on it takes `_mroot()`."""
    def __init__(self, spec, near=None):
        self.spec, self.near, self.path = spec, near or FIXTURE_DIR, None
        self.sel_copy = None

    def __enter__(self):
        scratch_dir = _scratch()
        fd, self.path = tempfile.mkstemp(suffix=".yml", prefix="spec_", dir=scratch_dir)
        os.close(fd)
        sel_name = self.spec.get("resolver_selection_request") or "selection_request.yml"
        src = os.path.join(self.near, sel_name)
        if os.path.exists(src):
            self.sel_copy = os.path.join(scratch_dir, os.path.basename(self.path)[:-4] + "_" + sel_name)
            shutil.copyfile(src, self.sel_copy)
            spec = dict(self.spec)
            spec["resolver_selection_request"] = os.path.basename(self.sel_copy)
            # artifact_root was relative to the repo root, and still is — only the spec moved
            wb.dump_yaml(spec, self.path)
        else:
            wb.dump_yaml(self.spec, self.path)
        return self.path

    def __exit__(self, *a):
        for p in (self.path, self.sel_copy):
            if p and os.path.exists(p):
                os.unlink(p)
        return False


def _hash_tree(root, patterns):
    import fnmatch as fnm
    out = {}
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d != ".git"]
        for fn in filenames:
            rel = os.path.relpath(os.path.join(dirpath, fn), root).replace(os.sep, "/")
            if any(fnm.fnmatch(rel, p) for p in patterns):
                out[rel] = pe.sha256_file(os.path.join(dirpath, fn))
    return out


@negative("N26 the observer discriminates an attribute block from ordinary heading braces")
def n26():
    """Regression guard for the anchor channel: a governed anchor must survive a combined attribute block,
    and ordinary braces in a heading must NOT be silently stripped from the label the human is shown."""
    probs = []
    for label, want in (("Goals {#learning_goals}", ("Goals", "learning_goals")),
                        ("Goals {#learning_goals .unnumbered}", ("Goals", "learning_goals")),
                        ("Goals {.unnumbered #learning_goals}", ("Goals", "learning_goals")),
                        ("Goals {#a}{.b}", ("Goals", "a")),
                        ("Goals {.unnumbered}", ("Goals", None)),
                        ("The set {1, 2}", ("The set {1, 2}", None)),
                        ("Goals {not an attribute block}", ("Goals {not an attribute block}", None))):
        got = pa.strip_anchor(label)
        if got != want:
            probs.append("strip_anchor(%r) = %r, expected %r" % (label, got, want))
    # end to end: a role recognized ONLY by its anchor must not be reported missing when the heading
    # carries a combined attribute block
    p = contrast()
    for r in p["structural_roles"]:
        if r["role_id"] == "wrap_up":
            r["accepted_anchors"] = ["closing"]
    page = "# T\n\n## Why this matters\n\no\n\n## How it works\n\nm\n\n## Finale {#closing .unnumbered}\n\nc\n"
    _o, res = evaluate_text(page, p)
    if outcomes(res, kind="missing_required_role", role="wrap_up"):
        probs.append("a role present via its governed anchor was reported MISSING because the heading also "
                     "carried a class")
    # the bare-word div class shorthand is observed too
    obs = pa.observe("p.qmd", "# T\n\n::: callout-note\nx\n:::\n\n::: {.callout-warning}\ny\n:::\n")
    if set(obs["features"]["callout_classes"]) != {"callout-note", "callout-warning"}:
        probs.append("bare-word div class shorthand not observed: %s" % obs["features"]["callout_classes"])
    # an intra-word hyphen is not a prefix separator
    if pa.label_matches("Wrap-up", "Wrap", "normalized_prefix", ["-", ":"]):
        probs.append("an intra-word hyphen was treated as a prefix separator (role `Wrap` matched `Wrap-up`)")
    if not pa.label_matches("Wrap - up", "Wrap", "normalized_prefix", ["-", ":"]):
        probs.append("a genuine dash separator stopped matching")
    return probs


@negative("N27 an exception may not silently excuse a GROUNDED required expectation")
def n27():
    probs = []
    p = contrast()
    p["permitted_exceptions"] = [{"exception_id": "exc_wide", "scope": "course_wide",
                                  "excuses_roles": ["wrap_up"], "inherited": False,
                                  "requires_human_confirmation": False,
                                  "rationale": "a profile-authored blanket waiver",
                                  "evidence": "synthetic"}]
    _o, res = evaluate_text(PAGE_MISSING_REQUIRED_ROLE, p)
    ev = outcomes(res, role="wrap_up")
    if ev and ev[0]["outcome"] == "intentional_exception":
        probs.append("a profile-authored exception SILENTLY waived a grounded required expectation")
    if not outcomes(res, outcome="human_decision_needed", role="wrap_up"):
        probs.append("the blanket waiver was not surfaced as a human decision: %s"
                     % [(e["outcome"], e.get("role_id")) for e in ev])
    # ...and it still may not touch an unrelated role
    if not outcomes(res, kind="missing_required_role", role="method") \
            and not outcomes(res, outcome="conforms", role="method"):
        probs.append("the exception affected the unrelated role `method`")
    return probs


@negative("N28 the spec's private exclusions are checked BEHAVIOURALLY, not textually")
def n28():
    probs = []
    spec = load(os.path.join(FIXTURE_DIR, "format_consistency_operation.yml"))
    # a decoy list that CONTAINS every required marker as text but excludes nothing
    decoy = dict(spec)
    decoy["excluded_paths"] = ["notes/about-assessment_production-and-secure-lms-holds-and-_key.-patterns.qmd"]
    with _temp_spec(decoy) as sp_path:
        if not fc.validate_spec(sp_path, ROOT):
            probs.append("a decoy excluded_paths list that excludes nothing was accepted")
    return probs


# ==================================================================================================
# INDEPENDENT PROFILE DECISIONS (A1) and ADVISORY-GROUNDING AGGREGATION (A2)
#
# The property under test throughout: a profile DEFINES expectations and authorizes nothing about itself.
# Whether it applies to a course, and whether its profile-only expectations are blocking, are separate
# human decisions bound to the course, the profile id, and the profile VERSION.
# ==================================================================================================
def _decision(profile=None, **over):
    """A well-formed independent decision for the contrast family, mutated by keyword."""
    prof = profile if profile is not None else load(CONTRAST_PROFILE)
    d = yaml.safe_load(io.open(CONTRAST_DECISION, encoding="utf-8").read())
    d["profile_ref"] = pev.profile_id(prof)
    d["profile_version"] = prof.get("version")
    d.update(over)
    return d


def _wrap_up_posture(profile, decisions):
    role = next(r for r in profile["structural_roles"] if r["role_id"] == "wrap_up")
    return pev.effective_posture(profile, role, "lesson", GROUNDED, decisions)


@positive("P16 profile selection and profile posture are SEPARATE, independently recorded human decisions")
def p16():
    probs = []
    prof = contrast()
    d = _decision(prof)
    if "selection" not in d or "posture_decisions" not in d:
        probs.append("the decision record does not separate selection from posture")
    # (a) selection alone applies the profile but grounds NO posture
    sel_only = _decision(prof)
    sel_only.pop("posture_decisions", None)
    acc, rej = pev.verify_profile_decisions([sel_only], prof, CONTRAST_COURSE)
    if rej:
        probs.append("(a) a selection-only decision was rejected: %s" % rej[0]["problems"])
    posture, reason = _wrap_up_posture(prof, acc)
    if posture != "advisory":
        probs.append("(a) selection ALONE made a profile-only expectation %r, expected advisory" % posture)
    if not reason:
        probs.append("(a) the downgrade was applied but not recorded")
    # (b) adding the posture decision — and only then — grounds it
    acc2, rej2 = pev.verify_profile_decisions([d], prof, CONTRAST_COURSE)
    if rej2:
        probs.append("(b) the full decision was rejected: %s" % rej2[0]["problems"])
    posture2, _ = _wrap_up_posture(prof, acc2)
    if posture2 != "required":
        probs.append("(b) a posture decision recording `required` did not ground the expectation (%r)" % posture2)
    return probs


@positive("P17 an inherited control stays blocking with no profile decision at all")
def p17():
    """The separation cuts both ways: removing profile self-approval must not weaken a real control."""
    probs = []
    prof = contrast()
    page_no_method = "# T\n\n## Why this matters\n\no\n\n## Wrap-up\n\nc\n"
    _o, res = evaluate_text(page_no_method, prof, decisions=())
    ev = outcomes(res, role="method")
    if not ev or ev[0].get("effective_applicability") != "required":
        probs.append("an inherited-control expectation stopped being required with no profile decision: %s"
                     % [(e.get("effective_applicability"), e["outcome"]) for e in ev])
    if not outcomes(res, kind="missing_required_role", role="method"):
        probs.append("an inherited-control requirement stopped blocking without any profile approval")
    return probs


@positive("P18 a human decision changes ONLY the expectation group it names")
def p18():
    probs = []
    prof = contrast()
    # give wrap_up its own group, distinct from the spine the decision names
    for r in prof["structural_roles"]:
        if r["role_id"] == "wrap_up":
            r["expectation_group"] = "closing_devices"
    acc, rej = pev.verify_profile_decisions([_decision(prof)], prof, CONTRAST_COURSE)
    if rej:
        probs.append("the decision was rejected: %s" % rej[0]["problems"])
    posture, _ = _wrap_up_posture(prof, acc)
    if posture == "required":
        probs.append("a decision naming group 'unit_structural_spine' grounded an expectation in group "
                     "'closing_devices' — the scope leaked")
    # ...and the expectation actually inside the named group is still grounded
    orientation = next(r for r in prof["structural_roles"] if r["role_id"] == "orientation")
    op2, _ = pev.effective_posture(prof, orientation, "lesson", GROUNDED, acc)
    if op2 != "required":
        probs.append("the decision failed to ground the expectation inside the group it DID name (%r)" % op2)
    return probs


@positive("P19 a recorded profile decision persists across a resumed run and is not re-asked")
def p19():
    """A decision recorded through the human-answer path must survive resumption from durable state."""
    spec = load(ITX_SPEC)
    aroot = os.path.join(ROOT, spec["artifact_root"])
    if not os.path.isdir(aroot):
        SKIPPED.append("SKIPPED[P19]: decision persistence — the real course tree is not present")
        return []
    probs = []
    with _run_dir("fc_val_persist") as run:
        op = fc.FormatConsistencyOperation.open(run, ROOT, ITX_SPEC)
        op.inspect(run)
        led = wb.load_ledger(run)
        q = [f for f in led["findings"] if f.get("disposition") == "awaiting_human"]
        if not q:
            probs.append("no open question to answer")
            return probs
        fid = q[0]["finding_id"]
        prof = load(ITX_PROFILE)
        answer = {
            "answer_id": "HA-VAL-1", "finding_ref": fid,
            "question_ref": q[0].get("active_question_ref"),
            "answered_by": "Matt Hester", "date": "2026-07-18",
            "scope": "finding %s only" % fid,
            "answer": "Expected but advisory.",
            "notation": {"profile_decision": {
                "schema_type": pev.PROFILE_DECISION_SCHEMA,
                "decision_type": pev.PROFILE_DECISION_TYPE,
                "decision_source": "direct_human_response",
                "course_identity": op.course_identity,
                "profile_ref": pev.profile_id(prof), "profile_version": prof.get("version"),
                "selection": {"selected": True},
                "posture_decisions": [{"scope_kind": "profile_decision",
                                       "scope_ref": "pedagogical_device_posture",
                                       "selected_option_id": "B_expected_but_advisory",
                                       "posture": "advisory"}]}},
        }
        apath = os.path.join(_scratch(), "val_answer.yml")
        wb.dump_yaml(answer, apath)
        op.record_answer(run, apath)    # absolute: the operation accepts one and joins nothing onto it

        # resume from disk in a FRESH object, exactly as a later session would
        op2 = fc.FormatConsistencyOperation.from_workspace(run, ROOT)
        acc, rej = op2.profile_decisions(run, load(ITX_PROFILE))
        if rej:
            probs.append("the recorded decision no longer binds after resumption: %s" % rej[0]["problems"])
        if not acc:
            probs.append("the recorded decision did not survive resumption")
        op2.inspect(run)
        led2 = wb.load_ledger(run)
        still_asking = [f for f in led2["findings"]
                        if f.get("disposition") == "awaiting_human" and f["finding_id"] == fid]
        if still_asking:
            probs.append("a resumed run RE-ASKED a decision a human had already answered")
        if os.path.exists(apath):
            os.unlink(apath)
    return probs


@positive("P20 the normal view aggregates advisory evaluations; the audit view keeps every event")
def p20():
    spec = load(ITX_SPEC)
    if not os.path.isdir(os.path.join(ROOT, spec["artifact_root"])):
        SKIPPED.append("SKIPPED[P20]: advisory aggregation — the real course tree is not present")
        return []
    probs = []
    with _run_dir("fc_val_agg") as run:
        op = fc.FormatConsistencyOperation.open(run, ROOT, ITX_SPEC)
        op.inspect(run)
        v = op.decision_views(run)
        n, d, a = v["normal"], v["detailed"], v["audit"]
        ag = a.get("advisory_grounding") or {}
        events = ag.get("events") or []
        # (a) the normal view reports a SMALL number of expectations, not one line per page
        adv = n.get("profile_expectations_advisory")
        if not adv:
            probs.append("(a) the normal view reports no advisory-expectation count")
        elif adv >= len(events):
            probs.append("(a) the normal view did not aggregate: %d expectations vs %d events"
                         % (adv, len(events)))
        # (b) the audit view retains EVERY individual evaluation event
        if len(events) != ag.get("downgrade_events"):
            probs.append("(b) the audit event list was truncated: %d retained vs %d counted"
                         % (len(events), ag.get("downgrade_events")))
        if len(events) != op._summary(run).get("posture_downgrades"):
            probs.append("(b) the retained events disagree with the underlying downgrade count")
        # (c) the detailed view groups by expectation, group, variant, and page counts
        rows = d.get("advisory_grounding_by_expectation") or []
        if not rows:
            probs.append("(c) the detailed view carries no per-expectation grouping")
        for r in rows:
            for k in ("expectation", "variant", "expectation_group", "pages_evaluated",
                      "pages_conforming", "pages_differing", "human_decision_status"):
                if k not in r:
                    probs.append("(c) a grouped row is missing %r" % k)
                    break
        if sum(r["pages_downgraded"] for r in rows) != len(events):
            probs.append("(c) the grouped page counts do not reconcile with the event list")
        # (d) an unresolved human decision is never hidden by the aggregate
        if not any(r.get("human_decision_status") == "awaiting_human" for r in rows):
            probs.append("(d) the aggregate hid the expectation awaiting a human decision")
        if n.get("unresolved_human_decisions", 0) < 1:
            probs.append("(d) the normal view hid the unresolved human decision")
    return probs


@negative("N29-N32 a decision that does not BIND to this course/profile/version grounds nothing")
def n29():
    """Each clause is asserted separately, so a decision that stops being refused for its OWN reason is
    caught rather than merely 'something was rejected'."""
    probs = []
    prof = contrast()
    cases = {
        "wrong course": (_decision(prof, course_identity="some_other_course"), "course_identity"),
        "wrong profile": (_decision(prof, profile_ref="template_profile:something_else"), "profile_ref"),
        "stale version": (_decision(prof, profile_version="0.0.9"), "stale"),
        "unnamed scope": (_decision(prof, posture_decisions=[
            {"scope_kind": "expectation_group", "scope_ref": "a_group_the_profile_never_declares",
             "posture": "required"}]), "does not declare"),
        "non-human decider": (_decision(prof, decision_maker="automated harness"), "model-authored"),
        "ungoverned source": (_decision(prof, decision_source="inferred_from_state"), "decision_source"),
        "confers write authority": (_decision(prof, write_authorized=True), "confers no write"),
        "option not offered": (_decision(prof, posture_decisions=[
            {"scope_kind": "profile_decision", "scope_ref": "no_such_decision", "posture": "required"}]),
            "does not declare"),
    }
    for label, (dec, want) in cases.items():
        acc, rej = pev.verify_profile_decisions([dec], prof, CONTRAST_COURSE)
        if acc:
            probs.append("a decision with a %s was ACCEPTED" % label)
            continue
        if not any(want in p for p in rej[0]["problems"]):
            probs.append("a decision with a %s was rejected for the wrong reason: %s"
                         % (label, rej[0]["problems"]))
        # and it grounds nothing
        posture, _ = _wrap_up_posture(prof, acc)
        if posture == "required":
            probs.append("a decision with a %s still grounded a profile-only expectation" % label)
    return probs


@negative("N33 no profile, spec, state, report, or fixture can approve a profile — only a human decision")
def n33():
    probs = []
    prof = contrast()

    # (a) the profile itself, in every shape it might try
    for field, value in (("approved_by", "Matt Hester"), ("approval_ref", "somewhere"),
                         ("human_approved", True), ("profile_approved", True),
                         ("selected_for_course", CONTRAST_COURSE)):
        p = contrast()
        p[field] = value
        if not pev.profile_authority_escalations(p):
            probs.append("(a) a profile carrying %r was treated as authority-safe" % field)
        sub, _ = expect_raises(lambda: pev.evaluate_page({"artifact": {"path": "pages/p.qmd"},
                                                          "headings": [], "title": {}, "features": {}},
                                                         p, "pages/p.qmd", GROUNDED, ()),
                               pev.ProfileEvalError)
        probs += ["(a) %s: %s" % (field, s) for s in sub]

    # (b) the OPERATION SPEC cannot carry a posture decision — an FC spec has no such field, and a spec
    #     that grows one is refused rather than quietly ignored
    spec = load(ITX_SPEC)
    spec["profile_posture"] = {"unit_structural_spine": "required"}
    spec["write_authorized"] = True
    with _temp_spec(spec, near=os.path.dirname(ITX_SPEC)) as sp:
        if not fc.validate_spec(sp, ROOT):
            probs.append("(b) an operation spec claiming write authority was accepted")

    # (c) DURABLE STATE cannot approve: a decision shaped record that never came through the human-answer
    #     path has no answer to attach to, and is re-verified against the profile regardless
    planted = _decision(prof)
    planted["decision_maker"] = "the harness"
    acc, rej = pev.verify_profile_decisions([planted], prof, CONTRAST_COURSE)
    if acc:
        probs.append("(c) a self-recorded state decision naming a non-human decider was accepted")

    # (d) a REPORT/analyzer output cannot: the evaluator reads only what it is handed, and what it is
    #     handed is verified first. A bare posture assertion with no binding is refused.
    bare = {"schema_type": pev.PROFILE_DECISION_SCHEMA, "posture_decisions":
            [{"scope_kind": "expectation_group", "scope_ref": "unit_structural_spine", "posture": "required"}]}
    acc2, _rej2 = pev.verify_profile_decisions([bare], prof, CONTRAST_COURSE)
    if acc2:
        probs.append("(d) an unbound posture assertion was accepted as a human decision")
    return probs


@negative("N34 a profile-only expectation cannot become blocking without independent grounding")
def n34():
    probs = []
    prof = contrast()
    # every declared `required` profile-only expectation, with NO decision supplied
    for r in prof["structural_roles"]:
        if str((r.get("authority_basis") or {}).get("kind")) != "human_profile_decision":
            continue
        posture, reason = pev.effective_posture(prof, r, "lesson", GROUNDED, ())
        if posture == "required":
            probs.append("role %s was blocking with no independent decision" % r["role_id"])
        if not reason:
            probs.append("role %s was downgraded silently, with no recorded reason" % r["role_id"])
    # and a decision that records a posture OTHER than required does not ground it either
    weak = _decision(prof, posture_decisions=[{"scope_kind": "expectation_group",
                                               "scope_ref": "unit_structural_spine", "posture": "advisory"}])
    acc, _ = pev.verify_profile_decisions([weak], prof, CONTRAST_COURSE)
    posture, _ = _wrap_up_posture(prof, acc)
    if posture == "required":
        probs.append("an advisory posture decision produced a BLOCKING expectation")
    # a decision may not invent a requirement the profile never declared for this variant
    for r in prof["structural_roles"]:
        if r["role_id"] == "wrap_up":
            r["applicability"] = dict(r.get("applicability") or {})
            r["applicability"]["lesson"] = "not_applicable"
    acc2, _ = pev.verify_profile_decisions([_decision(prof)], prof, CONTRAST_COURSE)
    posture2, _ = _wrap_up_posture(prof, acc2)
    if posture2 != "not_applicable":
        probs.append("a group-level decision overrode a profile-declared not_applicable (%r)" % posture2)

    # an OPTIONAL PATTERN may never be promoted to `required`, even by a human decision whose scope
    # legitimately covers it: the contract caps a pattern at advisory | topic_dependent
    itx = load(ITX_PROFILE)
    dec = {"schema_type": pev.PROFILE_DECISION_SCHEMA, "decision_type": pev.PROFILE_DECISION_TYPE,
           "decision_source": "direct_human_response", "decision_maker": "Matt Hester", "date": "2026-07-18",
           "course_identity": "c", "profile_ref": pev.profile_id(itx), "profile_version": itx.get("version"),
           "selection": {"selected": True},
           "posture_decisions": [{"scope_kind": "profile_decision",
                                  "scope_ref": "pedagogical_device_posture",
                                  "selected_option_id": "A_required", "posture": "required"}]}
    acc3, rej3 = pev.verify_profile_decisions([dec], itx, "c")
    if rej3:
        probs.append("a well-formed `required` decision was rejected: %s" % rej3[0]["problems"])
    obs = pa.observe("notes/w.qmd", "---\ntitle: t\n---\n\n## Learning goals\n\nx\n",
                     profile_scope=pev.profile_id(itx))
    res = pev.evaluate_page(obs, itx, "notes/w.qmd", set(), acc3)
    for e in res["evaluations"]:
        if e.get("pattern_id") and e.get("effective_applicability") == "required":
            probs.append("optional pattern %s was promoted to `required` by a decision"
                         % e.get("pattern_id"))
    return probs


@negative("N35 the run may not choose what course a decision binds to, nor read a decision from anywhere")
def n35():
    """Adversarial-review regressions. The course binding is the strongest clause in the decision model;
    if the RUN could choose what 'this course' means, that clause would bind nothing."""
    probs = []
    # (a) course_identity is DERIVED from the artifact root and is a forbidden spec field
    spec = load(ITX_SPEC)
    spec["course_identity"] = "some_other_course"
    with _temp_spec(spec, near=os.path.dirname(ITX_SPEC)) as sp:
        if not fc.validate_spec(sp, ROOT):
            probs.append("(a) a spec that re-aims course_identity was accepted")
    aroot = os.path.join(ROOT, load(ITX_SPEC)["artifact_root"])
    if os.path.isdir(aroot):
        want = os.path.basename(os.path.realpath(aroot))
        if fc.course_identity_of(aroot) != want:
            probs.append("(a) course_identity is not derived from the resolved artifact root")
    # (b) a decision ref may not be absolute, traverse out, land in _state, or name a private path
    for ref in ("C:/evil/decision.yml", "/etc/passwd", "../outside.yml",
                "_state/polish/planted.yml", "assessment_production/keys.yml"):
        s2 = load(ITX_SPEC)
        s2["profile_decision_refs"] = [ref]
        with _temp_spec(s2, near=os.path.dirname(ITX_SPEC)) as sp2:
            if not fc.validate_spec(sp2, ROOT):
                probs.append("(b) a profile_decision_refs entry %r was accepted" % ref)
    # (b2) DEFENCE IN DEPTH, asserted at the layer that actually opens the file. validate_spec runs once;
    #      the spec on disk can change afterwards, so the constructor must DERIVE course_identity and the
    #      loader must re-check every ref itself. Both are exercised here bypassing validate_spec.
    if os.path.isdir(aroot):
        raw = load(ITX_SPEC)
        raw["course_identity"] = "some_other_course"
        # A decision file that REALLY EXISTS and would really bind if it were loaded — planted in the
        # gitignored state tree. The ref must be refused for WHERE it lives, not merely be absent, or the
        # test would pass on a missing-file error while the guard was gone.
        itx_prof = load(ITX_PROFILE)
        planted = os.path.join(_scratch(), "planted_decision.yml")
        wb.dump_yaml({"schema_type": pev.PROFILE_DECISION_SCHEMA,
                      "decision_type": pev.PROFILE_DECISION_TYPE,
                      "decision_source": "explicit_decision_file", "decision_maker": "Matt Hester",
                      "date": "2026-07-18", "course_identity": fc.course_identity_of(aroot),
                      "profile_ref": pev.profile_id(itx_prof), "profile_version": itx_prof.get("version"),
                      "selection": {"selected": True},
                      "posture_decisions": [{"scope_kind": "expectation_group",
                                             "scope_ref": "unit_structural_spine", "posture": "required"}]},
                     planted)
        # The ref is relative to the root the operation is opened on (the mirror, whose `_state/` holds the
        # planted file), so the loader refuses it for living under `_state`, exactly as before.
        mroot = _mroot()
        raw["profile_decision_refs"] = [os.path.relpath(planted, mroot).replace(os.sep, "/")]
        mitx_spec = os.path.join(mroot, os.path.relpath(ITX_SPEC, ROOT))
        with _run_dir("fc_val_depth") as run:
            op = fc.FormatConsistencyOperation(run, mroot, raw, mitx_spec)
            if op.course_identity == "some_other_course":
                probs.append("(b2) the constructor honoured a spec-supplied course_identity instead of "
                             "deriving it from the artifact root")
            if op.course_identity != fc.course_identity_of(aroot):
                probs.append("(b2) course_identity %r is not the derived identity" % op.course_identity)
            sub, _ = expect_raises(lambda: op.profile_decisions(run, itx_prof, {"findings": []}),
                                   fc.FormatConsistencyError)
            probs += ["(b2) a decision planted in durable state was loaded: " + s for s in sub]
        if os.path.exists(planted):
            os.unlink(planted)

    # (c) a rejection reason may not republish the contents it rejected
    long_secret = "S3CRET-" + ("x" * 400)
    prof = contrast()
    bad = _decision(prof, decision_source=long_secret)
    _acc, rej = pev.verify_profile_decisions([bad], prof, CONTRAST_COURSE)
    if not rej:
        probs.append("(c) a decision with an ungoverned source was accepted")
    elif any(len(p) > 300 or long_secret in p for p in rej[0]["problems"]):
        probs.append("(c) a rejection reason echoed the whole rejected value back into disclosed output")
    return probs


@negative("N36 a human decision grounds an expectation; it never extends one, nor wins by list order")
def n36():
    probs = []
    itx = load(ITX_PROFILE)

    def dec(posture, option, extra=None):
        d = {"schema_type": pev.PROFILE_DECISION_SCHEMA, "decision_type": pev.PROFILE_DECISION_TYPE,
             "decision_source": "direct_human_response", "decision_maker": "Matt Hester",
             "date": "2026-07-18", "course_identity": "c", "profile_ref": pev.profile_id(itx),
             "profile_version": itx.get("version"), "selection": {"selected": True},
             "posture_decisions": [{"scope_kind": "profile_decision",
                                    "scope_ref": "pedagogical_device_posture",
                                    "selected_option_id": option, "posture": posture}]}
        if extra:
            d["posture_decisions"] = extra + d["posture_decisions"]
        return d

    role = next(r for r in itx["structural_roles"] if r["role_id"] == "convention_warning")
    # (a) answering `required` must NOT create a blocking expectation on the variant the profile excluded
    acc, rej = pev.verify_profile_decisions([dec("required", "A_required")], itx, "c")
    if rej:
        probs.append("(a) a well-formed decision was rejected: %s" % rej[0]["problems"])
    posture, reason = pev.effective_posture(itx, role, "orientation_unit", GROUNDED, acc)
    if posture == "required":
        probs.append("(a) a human answer extended a requirement onto a variant the profile declares "
                     "not_applicable")
    if posture != "not_applicable" or not reason:
        probs.append("(a) the clamp was applied without disclosing it: %r / %r" % (posture, reason))
    # ...and it DOES ground the variant the profile left open
    p2, _ = pev.effective_posture(itx, role, "instructional_unit", GROUNDED, acc)
    if p2 != "required":
        probs.append("(a) the answer failed to ground the variant it legitimately covers (%r)" % p2)

    # (b) precedence is by scope SPECIFICITY, not list order: a broad group entry must not override the
    #     expectation-specific answer regardless of which was written first
    broad = [{"scope_kind": "expectation_group", "scope_ref": "convention_and_recognition_devices",
              "posture": "advisory"}]
    acc2, _ = pev.verify_profile_decisions([dec("required", "A_required", extra=broad)], itx, "c")
    p3, _ = pev.effective_posture(itx, role, "instructional_unit", GROUNDED, acc2)
    if p3 != "required":
        probs.append("(b) a broad group entry listed FIRST overrode the expectation-specific answer (%r)" % p3)

    # (c) two equally-specific decisions that disagree are not silently resolved
    d1 = dec("required", "A_required")
    d2 = dec("advisory", "B_expected_but_advisory")
    acc3, _ = pev.verify_profile_decisions([d1, d2], itx, "c")
    p4, why4 = pev.effective_posture(itx, role, "instructional_unit", GROUNDED, acc3)
    if p4 == "required":
        probs.append("(c) conflicting human decisions silently resolved to the blocking one")
    if not why4 or "conflict" not in str(why4).lower():
        probs.append("(c) a decision conflict was not disclosed: %r / %r" % (p4, why4))
    return probs


@positive("P21 every evaluation carries the variant it was judged under (one expectation, one bucket)")
def p21():
    """A2 regression: a conforming title evaluation that omitted `variant` split one expectation across
    two aggregate buckets and lost its downgrade reason."""
    spec = load(ITX_SPEC)
    if not os.path.isdir(os.path.join(ROOT, spec["artifact_root"])):
        SKIPPED.append("SKIPPED[P21]: aggregation bucketing — the real course tree is not present")
        return []
    probs = []
    _o, res = evaluate_text(PAGE_YAML_TITLE_OK, yaml_title_family(), decisions=())
    for e in res["evaluations"]:
        key = e.get("role_id") or e.get("pattern_id") or e.get("expectation")
        if key and not e.get("variant"):
            probs.append("evaluation for %r carries no variant, so the aggregate would split it" % key)
    return probs


TESTS = [p01, p02, p03, p04, p05, p06, p07, p08, p09, p10, p11, p12, p14, p15,
         p16, p17, p18, p19, p20, p21, p13,
         n35, n36,
         n01, n02, n03, n04, n07, n08, n09, n13, n14, n15, n20, n22, n23, n24, n25, n26, n27, n28,
         n29, n33, n34]


def main(argv):
    for t in TESTS:
        t()
    failed = [r for r in RESULTS if r["problems"]]
    print("validate_v3_format_consistency — Format and Course Consistency (page-anatomy analyzer)")
    print("  %d positive case(s), %d negative case(s)"
          % (sum(1 for r in RESULTS if r["kind"] == "positive"),
             sum(1 for r in RESULTS if r["kind"] == "negative")))
    for r in RESULTS:
        print("  %-4s %-8s %s" % ("FAIL" if r["problems"] else "ok", r["kind"], r["name"]))
        for p in r["problems"]:
            print("        ERROR: %s" % p)
    for s in SKIPPED:
        # GOVERNED SHAPE `SKIPPED[<case_id>]: <reason>` so check:skip_inventory can reconcile it.
        print("  %s" % (s if s.startswith("SKIPPED[") else "SKIPPED: %s" % s))
    print("RESULT: %d ERROR" % len(failed))
    print("VERDICT: %s" % ("OK" if not failed else "FAIL"))
    if not WORLD.discard():
        print("  WARNING: the validation world %s could not be removed (the runner removes the tool's temp world)"
              % WORLD.path)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
