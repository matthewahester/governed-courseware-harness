#!/usr/bin/env python3
"""validate_v3_accessibility_readiness — FOCUSED self-tests for the read-only Accessibility Readiness
operation (Tranche II).

It drives the REAL adapter (scripts/polish_accessibility_readiness.py) over a committed, inert, SYNTHETIC
public page set and proves the operation's load-bearing properties:

  * it resolves, opens, inspects supported Markdown/Quarto source, and produces normal / detailed / audit
    reporting and the honest six-section run report;
  * a clean page produces zero findings; each defect page fires exactly the source-level check(s) it is
    built to exercise (all eight of the model's checks are covered across the corpus);
  * the operation is GENUINELY LANE-LESS (lane: none) and still resolves through the bounded resolver;
  * the recorded human technical-target selection GROUNDS the profile's required checks (no downgrade), with
    institutional policy and legal applicability kept separate and unresolved;
  * findings distinguish required-automated (machine-evaluated) conditions, required-ASSISTED reviews
    (awaiting human satisfaction), the deliberately-unsupported source-level constructs, and the
    human-reserved conformance verdict;
  * the boundary_safety leak is an ERROR grounded by the boundary invariant, never weakened to advisory;
  * every check carries its committed non_claim + satisfied_by ceiling, and an assisted check is never
    satisfied by automation;
  * the operation is read-only: preview / approve / apply fail closed, and the tracked corpus is
    byte-identical before and after (we intended not to write, AND we did not write);
  * the profile-activation gate fails closed on a proposed / unbound / stale-version / wrong-target profile;
  * the runbook-required check:accessibility_source_register is INVOKED and its REAL verdict traced — path
    existence is not checker execution, and a missing or structurally-invalid register can never receive an
    unsupported `passed_automated`.

This is the FOCUSED tranche self-test, NOT the full Tranche III fixture corpus (one bad page per check plus
the real acceptance course). All inputs are committed synthetic records, so it runs identically live and in
a cold export. Evidence, not certification. Exit 0 = clean.
"""
import glob
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import yaml  # noqa: E402

import _validator_runtime as rt  # noqa: E402  (the shared validator scaffolding)
import check_accessibility_source_register as regchk  # noqa: E402  (the checker the trace must actually run)
import polish_accessibility_readiness as ar  # noqa: E402
import polish_engine as pe  # noqa: E402
import polish_workbench as wb  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPEC = "examples/accessibility_readiness/synthetic_pages/accessibility_readiness_operation.yml"
COURSE = os.path.join(ROOT, "examples", "accessibility_readiness", "synthetic_pages", "course")
PROFILE_ID = "template_profile:artifact_accessibility_public_markdown_quarto_wcag21aa"
ACT_REF = "decisions/accessibility/wcag_2_1_aa_technical_target_selection.yml"

RESULTS = []   # (name, ok, detail)
# Every run directory lives in this validator's OWN world (a `_scratch` allocation off the repository, removed at
# the end): `<world>/_state/polish/_validation/accessibility_readiness/pid<N>/<name>`. Until 2026-09-19 it was the
# repository's gitignored `_state/polish/_validation/accessibility_readiness`, which is why this validator had to
# run alone in the suite (CURR-SUITE-STATE-ISOLATION-V01-001). The operation reads its spec, course, and
# registers from ROOT exactly as before.
WORLD = rt.ValidationWorld("accessibility-readiness-")
_VALROOT = WORLD.state("polish", "_validation", "accessibility_readiness")


positive, negative = rt.immediate_case_recorders(RESULTS)


def _run_dir(name):
    # A per-process subdir keeps each suite run FRESH (a new pid never reopens a prior run's durable state);
    # the world holding it is discarded when this validator exits.
    d = os.path.join(_VALROOT, "pid%d" % os.getpid(), name)
    os.makedirs(d, exist_ok=True)
    return d


def _hash_tree(root):
    out = {}
    for dp, _dn, fns in os.walk(root):
        for fn in fns:
            full = os.path.join(dp, fn)
            out[os.path.relpath(full, root).replace(os.sep, "/")] = pe.sha256_file(full)
    return out


def _open_inspect(name):
    run = _run_dir(name)
    op = ar.AccessibilityReadinessOperation.open(run, ROOT, SPEC)
    op.inspect(run)
    return op, run


def _findings(run):
    return wb.load_ledger(run).get("findings", [])


def _checks_on(findings, page):
    return sorted({(f.get("evidence") or {}).get("check_id")
                   for f in findings if str(f.get("artifact_ref") or "").endswith(page)
                   and isinstance(f.get("evidence"), dict)})


def _write_bad_spec(name, mutate):
    d = yaml.safe_load(open(os.path.join(ROOT, SPEC), encoding="utf-8"))
    mutate(d)
    p = os.path.join(_run_dir(name), "bad_operation.yml")
    with open(p, "w", encoding="utf-8") as f:
        yaml.safe_dump(d, f, sort_keys=False)
    return p


def _profile():
    return yaml.safe_load(open(os.path.join(ROOT,
                          "template_profiles", "artifact_accessibility.public_markdown_quarto.wcag21aa.yml"),
                          encoding="utf-8"))


# ============================ positive tests ====================================================
@positive("P01 open/inspect resolves supported source, 0 course files changed")
def _p01():
    op, run = _open_inspect("p01")
    findings = _findings(run)
    assert findings, "the inspection produced no findings"
    s = op._summary(run)
    assert s.get("course_files_written") == [], "a course file was written by a read-only inspection"
    assert (s.get("course_untouched_verification") or {}).get("byte_identical") is True


@positive("P02 the clean page produces zero findings")
def _p02():
    op, run = _open_inspect("p02")
    assert _checks_on(_findings(run), "clean.qmd") == [], "the clean page produced a source-level finding"


@positive("P03 each defect page fires exactly the checks it is built to exercise")
def _p03():
    op, run = _open_inspect("p03")
    f = _findings(run)
    assert _checks_on(f, "structure.bad.qmd") == ["heading_structure", "page_title_present"], \
        _checks_on(f, "structure.bad.qmd")
    # the language item is CORPUS-scoped now (model §6a), so it is not attributed to this page
    assert _checks_on(f, "lang_alt_math.bad.qmd") == \
        ["image_text_alternative_present", "math_live_text"], \
        _checks_on(f, "lang_alt_math.bad.qmd")
    assert _checks_on(f, "boundary_link_media.bad.qmd") == \
        ["boundary_safety", "link_text_discernible", "media_review_routing"], \
        _checks_on(f, "boundary_link_media.bad.qmd")
    assert _checks_on(f, "quarto_title_h1.bad.qmd") == ["heading_structure"], \
        _checks_on(f, "quarto_title_h1.bad.qmd")
    assert _checks_on(f, "inline_code_examples.qmd") == [], _checks_on(f, "inline_code_examples.qmd")
    # every one of the eight governed checks is exercised across the corpus
    fired = {(x.get("evidence") or {}).get("check_id") for x in f if isinstance(x.get("evidence"), dict)}
    missing = set(ar.GOVERNED_CHECK_IDS) - fired
    assert not missing, "these governed checks were never exercised by the corpus: %s" % sorted(missing)


@positive("P04 three reporting modes are produced")
def _p04():
    op, run = _open_inspect("p04")
    v = op.decision_views(run)
    for mode in ("normal", "detailed", "audit"):
        assert isinstance(v.get(mode), dict) and v[mode], "missing/empty %s view" % mode
    assert v["normal"]["course_files_changed"] == 0 and v["normal"]["any_write_performed"] is False


@positive("P05 the run report separates the six sections, each exactly once")
def _p05():
    op, run = _open_inspect("p05")
    text = op.report(run)
    for section in wb.REPORT_SECTIONS:
        assert text.count("## %s" % section) == 1, "section %r not present exactly once" % section
    assert "0 course file(s) changed" in text


@positive("P06 zero-write: the tracked corpus is byte-identical before and after")
def _p06():
    before = _hash_tree(COURSE)
    op, run = _open_inspect("p06")
    op.decision_views(run)
    op.report(run)
    after = _hash_tree(COURSE)
    assert before == after, "the tracked corpus CHANGED during a read-only run: %s" \
        % sorted(set(before.items()) ^ set(after.items()))


@positive("P07 boundary_safety is a grounded, required ERROR (never advisory)")
def _p07():
    op, run = _open_inspect("p07")
    b = [f for f in _findings(run) if (f.get("evidence") or {}).get("check_id") == "boundary_safety"]
    assert b, "no boundary_safety finding"
    ev = b[0]["evidence"]
    assert b[0]["finding_class"] == "human_reserved"
    assert ev["effective_posture"] == "required", "boundary_safety was downgraded to %r" % ev["effective_posture"]
    assert ev["posture_downgrade_reason"] is None
    assert str(ev["message"]).startswith("ERROR:")


@positive("P08 the human technical-target selection GROUNDS the profile's required checks (no downgrade); "
          "institutional policy and legal applicability remain separate and unresolved")
def _p08():
    op, run = _open_inspect("p08")
    s = op._summary(run)
    assert s.get("required_checks_grounded_by_selection") is True, "the selection did not ground the required posture"
    assert s.get("posture_downgrades", 0) == 0, "a required check was downgraded despite an active selection"
    # every FIRED finding whose check the profile marks required is evaluated at required posture, no downgrade
    prof = {c["check_id"]: c for c in _profile().get("checks", [])}
    for f in _findings(run):
        ev = f.get("evidence") or {}
        cid = ev.get("check_id")
        if cid in prof and prof[cid].get("posture") == "required":
            assert ev.get("effective_posture") == "required", "%s not grounded required: %r" % (cid, ev.get("effective_posture"))
            assert ev.get("posture_downgrade_reason") is None
    # the whole 8-check posture map is grounded required (6 automated + 2 assisted); institutional/legal separate
    cp = s.get("check_posture") or {}
    assert all(p.get("effective_posture") == "required" for p in cp.values()), \
        {k: v.get("effective_posture") for k, v in cp.items()}
    assert sorted(s.get("required_automated_checks") or []) == \
        ["boundary_safety", "document_language_declared", "heading_structure", "image_text_alternative_present",
         "math_live_text", "page_title_present"], s.get("required_automated_checks")
    assert sorted(s.get("required_assisted_checks") or []) == ["link_text_discernible", "media_review_routing"]
    assert "separate" in str(s.get("institutional_policy")).lower()
    assert "unresolved" in str(s.get("legal_applicability")).lower()


@positive("P09 required ASSISTED reviews stay required, awaiting human satisfaction (never automation-satisfied)")
def _p09():
    op, run = _open_inspect("p09")
    ws = wb.load_workspace(run)
    q_finding_refs = {q.get("finding_ref") for q in (ws.get("active_questions") or [])}
    for f in _findings(run):
        ev = f.get("evidence") or {}
        if ev.get("check_id") in ar.ASSISTED_CHECKS:
            assert ev.get("evidence_class") == "assisted" and ev.get("satisfied_by") == "human"
            assert ev.get("effective_posture") == "required", "an assisted review lost its required posture"
            assert f.get("disposition") == "awaiting_human"
            assert f["finding_id"] in q_finding_refs, "assisted finding %s has no targeted question" % f["finding_id"]
    # the report names the required assisted reviews as required + awaiting human satisfaction
    text = op.report(run)
    assert "REQUIRED assisted reviews" in text and "awaiting human satisfaction" in text


@positive("P10 the conformance verdict is prepared, never finalized (capped at ready_for_human_review)")
def _p10():
    op, run = _open_inspect("p10")
    conf = [f for f in _findings(run)
            if (f.get("evidence") or {}).get("check_id") == "accessibility_conformance"]
    assert conf, "no standing conformance-routing finding"
    ev = conf[0]["evidence"]
    assert conf[0]["finding_class"] == "human_reserved" and conf[0]["disposition"] == "deferred"
    assert ev["verdict_authority"] == ar.CONFORMANCE_AUTHORITY
    assert ev["claim_ceiling"] == ar.CONFORMANCE_CEILING
    trace = wb.load_yaml(wb.sp(run, wb.HUMAN_DECISION_TRACE))
    dec = [d for d in trace.get("decisions", []) if d.get("decision_type") == "accessibility_conformance"]
    assert dec and dec[0].get("status") == "ready_for_human_review", "conformance not left ready_for_human_review"
    # the verdict is NEVER finalized by automation: no conformance decision is passed_by_human / passed_automated
    assert all(d.get("status") == "ready_for_human_review" for d in dec), "a conformance verdict was finalized"
    # the report ROUTES the verdict to the human-reserved control and does not close a gate
    text = op.report(run)
    assert "reserved to %s" % ar.CONFORMANCE_AUTHORITY in text
    assert "caps at %s" % ar.CONFORMANCE_CEILING in text


@positive("P11 the deliberately-excluded source-level constructs are recorded as NOT evaluated")
def _p11():
    op, run = _open_inspect("p11")
    excl = {e.get("check_id") for e in (op._summary(run).get("excluded_source_level_checks") or [])}
    assert {"contrast_minimum", "use_of_color", "data_table_semantics"} <= excl, excl
    assert "Not evaluated at source level" in op.report(run)


@positive("P12 every finding carries its committed non_claim + satisfied_by ceiling")
def _p12():
    op, run = _open_inspect("p12")
    prof_checks = {c["check_id"]: c for c in _profile().get("checks", [])}
    for f in _findings(run):
        ev = f.get("evidence") or {}
        cid = ev.get("check_id")
        if cid in prof_checks:
            assert ev.get("non_claim") == prof_checks[cid]["non_claim"], "non_claim drift on %s" % cid
            assert ev.get("claim_ceiling") == prof_checks[cid]["claim_ceiling"], "ceiling drift on %s" % cid
            assert ev.get("satisfied_by") == prof_checks[cid]["satisfied_by"], "satisfied_by drift on %s" % cid
            # the committed satisfaction rule: automation satisfies ONLY an automated check
            if ev.get("evidence_class") == "assisted":
                assert ev.get("satisfied_by") == "human"


@positive("P13 the active profile is bound only under a verified human activation decision")
def _p13():
    run = _run_dir("p13")
    op = ar.AccessibilityReadinessOperation.open(run, ROOT, SPEC)
    v = op.verify()
    act = v.get("activation") or {}
    assert act.get("decision_maker") and act.get("selected_technical_target") == "wcag_2_1_AA"


@positive("P16 the operation is GENUINELY lane-less (lane: none) and resolves through the bounded resolver")
def _p16():
    op, run = _open_inspect("p16")
    assert op.owner_lane in (None, "none"), "the operation carries an owner lane: %r" % op.owner_lane
    plan = op._summary(run)
    assert plan.get("lane") in (None, "none"), "the resolved plan carries an owner lane: %r" % plan.get("lane")
    # the run report names it lane-less and no owner lane leaked into a target-artifact owner
    text = op.report(run)
    assert "LANE-LESS" in text
    for t in (wb.load_workspace(run).get("target_artifacts") or []):
        assert t.get("owner") in (None, "none"), "a target artifact declares an owner lane: %r" % t.get("owner")


@positive("P17 output surface (private, findings/state) is DECOUPLED from the inspected surface (public pages)")
def _p17():
    op, run = _open_inspect("p17")
    # the OPERATION's output surface is private (findings/state under _state/)
    assert op.target_surface == "private", "operation output target_surface is not private: %r" % op.target_surface
    assert op._summary(run).get("target_surface") == "private"
    # the selected PROFILE's inspected surface stays public (it reads public pages), and it still resolved
    prof = _profile()
    assert prof.get("surface") == "public", "the selected profile surface is not public: %r" % prof.get("surface")
    v = op.verify()
    assert v.get("profile", {}).get("surface") == "public"
    # the report names both surfaces distinctly
    text = op.report(run)
    assert "output surface private" in text and "inspected surface public" in text


@positive("P14 re-inspection is stable (no new or duplicated finding ids) and writes nothing")
def _p14():
    op, run = _open_inspect("p14")
    before = _hash_tree(COURSE)
    r = op.run_recheck(run)
    assert r["gate_status"] == "passed_automated", r
    assert not r["new_finding_ids"] and not r["duplicated_finding_ids"], r
    assert _hash_tree(COURSE) == before, "re-inspection wrote to the tracked corpus"


@positive("P15 extraction edge cases: currency is not math, a filename is not math, reference links and "
          "decorative alt are handled")
def _p15():
    import polish_page_anatomy as pa

    def fired(text):
        obs = pa.observe("t.qmd", text)
        rec = ar.observe_accessibility("t.qmd", text, obs, COURSE, ar.TECHNOLOGY_SEMANTICS["markdown_quarto"])
        return {e["check_id"] for e in ar.evaluate_page(rec)}

    # front matter alone supplies the title AND (under Quarto semantics) the effective H1, so the header adds
    # no markdown H1 of its own — that is the shape a real Quarto page has
    hdr = "---\ntitle: T\nlang: en\n---\n\n"
    # currency prose must NOT read as live math, so an image-only equation on the same page STILL fires #5
    currency = hdr + "Homework is worth $10 and the final exam is worth $40.\n\n![y = mx + b](figures/eq.png){.equation}\n"
    assert "math_live_text" in fired(currency), "currency prose suppressed a real image-only-math finding"
    # a math-free page whose image merely has 'math'/'eq' in its NAME must NOT fire #5
    named = hdr + "![Photo of the math lab whiteboard](figures/math-lab.png)\n"
    assert "math_live_text" not in fired(named), "a non-math image name falsely fired image-only math"
    # a reference-style generic link must fire #7
    ref = hdr + "For the assignment [click here][hw].\n\n[hw]: hw1.qmd\n"
    assert "link_text_discernible" in fired(ref), "reference-style generic link text was not caught"
    # an explicitly decorative image must NOT fire #4
    deco = hdr + '![](figures/border.png){fig-alt=""}\n'
    assert "image_text_alternative_present" not in fired(deco), "a decorative image falsely fired missing-alt"
    # genuine live math (MathML source) must still read as live text
    assert "math_live_text" not in fired(hdr + "The mean is $\\bar{x} = \\frac{1}{n}\\sum x_i$.\n")


@positive("P21 Quarto semantics: a front-matter title supplies the effective document H1, so a page whose "
          "only title source is that title fires no heading finding")
def _p21():
    op, run = _open_inspect("p21")
    f = _findings(run)
    for page in ("clean.qmd", "lang_alt_math.bad.qmd", "boundary_link_media.bad.qmd"):
        assert "heading_structure" not in _checks_on(f, page), \
            "%s falsely reported a heading defect: %s" % (page, _checks_on(f, page))
    # the observation records WHY: the front-matter title is the effective H1, and there is exactly one
    obs = wb.load_yaml(os.path.join(run, op._observation_name("pages/clean.qmd")))
    rec = obs["accessibility_observation"]
    assert rec["effective_h1_source"] == "front_matter_title", rec["effective_h1_source"]
    assert rec["effective_h1_count"] == 1, rec["effective_h1_count"]
    # checks #1 and #3 read the SAME title source and may not contradict each other
    assert rec["title_present"] is True and rec["title_sources"]["front_matter_title"] is True
    # the summary records the technology the profile named and the semantics honoured for it
    s = op._summary(run)
    assert s.get("technology") == "markdown_quarto", s.get("technology")
    assert (s.get("technology_semantics") or {}).get("front_matter_title_renders_h1") is True


@positive("P22 a front-matter title PLUS a markdown H1 is still two effective H1s (the genuine defect is "
          "preserved, not suppressed)")
def _p22():
    op, run = _open_inspect("p22")
    f = _findings(run)
    hits = [x for x in f if (x.get("evidence") or {}).get("check_id") == "heading_structure"
            and str(x.get("artifact_ref") or "").endswith("quarto_title_h1.bad.qmd")]
    assert len(hits) == 1, "expected exactly one heading finding on the two-H1 page, got %d" % len(hits)
    msg = str(hits[0]["evidence"]["message"])
    assert "found 2" in msg, "the effective H1 count did not include the front-matter title: %r" % msg
    obs = wb.load_yaml(os.path.join(run, op._observation_name("pages/quarto_title_h1.bad.qmd")))
    assert obs["accessibility_observation"]["effective_h1_count"] == 2


@positive("P23 an undeclared language is ONE corpus-scoped implicit-default item, never one defect per page")
def _p23():
    op, run = _open_inspect("p23")
    f = _findings(run)
    lang = [x for x in f if (x.get("evidence") or {}).get("check_id") == "document_language_declared"]
    assert len(lang) == 1, "expected exactly 1 language item for the corpus, got %d" % len(lang)
    ev = lang[0]["evidence"]
    assert lang[0]["artifact_ref"] == op.corpus_scope_ref, \
        "the language item is page-scoped, not corpus-scoped: %r" % lang[0]["artifact_ref"]
    assert ev.get("scope") == "corpus"
    # it NAMES the affected page(s) rather than hiding them, and only the page(s) that fall through
    assert ev.get("pages_affected") == ["pages/lang_alt_math.bad.qmd"], ev.get("pages_affected")
    assert ev.get("implicit_document_language") == "en"
    # no page-scoped language finding survives anywhere
    for page in ("clean.qmd", "lang_alt_math.bad.qmd", "structure.bad.qmd"):
        assert "document_language_declared" not in _checks_on(f, page), page
    # the resolution is recorded per scope, so a reader can see which pages resolved where
    lr = op._summary(run).get("language_resolution") or {}
    assert lr.get("counts", {}).get("technology_default") == 1, lr
    assert lr.get("counts", {}).get("page") == len(op.corpus) - 1, lr


@positive("P24 language resolves from PROJECT configuration when a page declares none")
def _p24():
    import polish_page_anatomy as pa
    proj = os.path.join(ROOT, "examples", "accessibility_readiness", "project_lang_fixture")
    text = "---\ntitle: T\n---\n\n## Section\n\nProse.\n"
    obs = pa.observe("t.qmd", text)
    rec = ar.observe_accessibility("t.qmd", text, obs, proj, ar.TECHNOLOGY_SEMANTICS["markdown_quarto"])
    assert rec["language_scope"] == "project", rec["language_scope"]
    assert rec["lang_declared"] is True
    assert rec["lang_sources"]["quarto_project_lang"] is True
    # a project declaration is an EXPLICIT one, so it raises no implicit-default item and no page defect
    assert "document_language_declared" not in {e["check_id"] for e in ar.evaluate_page(rec)}


@positive("P25 inline-code examples are excluded from image / link / media observation")
def _p25():
    import polish_page_anatomy as pa
    sem = ar.TECHNOLOGY_SEMANTICS["markdown_quarto"]

    def observe(text):
        obs = pa.observe("t.qmd", text)
        return ar.observe_accessibility("t.qmd", text, obs, COURSE, sem)

    hdr = "---\ntitle: T\nlang: en\n---\n\n"
    # the SAME constructs, shown as literal inline examples: none of them is page content
    doc = hdr + ("Write an image as `![](figure.png)` and a link as `[click here](target.qmd)`; embed media "
                 "with `<video src=\"lecture.mp4\" controls></video>`.\n")
    rec = observe(doc)
    assert rec["figures"] == [], "an inline-code image example was observed as a figure: %s" % rec["figures"]
    assert rec["links"] == [], "an inline-code link example was observed as a link: %s" % rec["links"]
    assert rec["media"] == [], "an inline-code media example was observed as media: %s" % rec["media"]
    assert {e["check_id"] for e in ar.evaluate_page(rec)} == set(), "an inline-code example produced a finding"
    # and the same constructs OUTSIDE code still fire — the exclusion is scoped to code, not a blanket mute
    real = hdr + ("![](figure.png)\n\nFor the assignment [click here](target.qmd).\n\n"
                  "<video src=\"lecture.mp4\" controls></video>\n")
    assert {e["check_id"] for e in ar.evaluate_page(observe(real))} == \
        {"image_text_alternative_present", "link_text_discernible", "media_review_routing"}


@positive("P26 an unmodelled technology gets conservative semantics (nothing is synthesized or assumed)")
def _p26():
    import polish_page_anatomy as pa
    sem = ar.technology_semantics({"technology": "rendered_html"})
    assert sem == ar.DEFAULT_TECHNOLOGY_SEMANTICS, sem
    assert sem["front_matter_title_renders_h1"] is False and sem["implicit_document_language"] is None
    text = "---\ntitle: T\n---\n\n## Section\n\nProse.\n"
    obs = pa.observe("t.qmd", text)
    rec = ar.observe_accessibility("t.qmd", text, obs, COURSE, sem)
    # no H1 is synthesized from the title, and no language default is assumed, so BOTH conditions still fire
    assert rec["effective_h1_count"] == 0 and rec["effective_h1_source"] == "markdown_heading"
    assert rec["language_scope"] == "none"
    assert {"heading_structure", "document_language_declared"} <= {e["check_id"] for e in ar.evaluate_page(rec)}
    # the profile the operation actually pins DOES name a modelled technology
    assert _profile().get("technology") in ar.TECHNOLOGY_SEMANTICS


# ============================ negative tests ====================================================
@negative("N01 preview fails closed")
def _n01():
    op, run = _open_inspect("n01")
    op.preview(run)


@negative("N02 approve fails closed")
def _n02():
    op, run = _open_inspect("n02")
    op.approve(run)


@negative("N03 apply fails closed")
def _n03():
    op, run = _open_inspect("n03")
    op.apply(run)


@negative("N04 a spec carrying writable_scope is refused")
def _n04():
    p = _write_bad_spec("n04", lambda d: d.__setitem__("writable_scope", ["pages/*.qmd"]))
    ar.load_spec(p, ROOT)


@negative("N14 a spec declaring an owner lane (not lane-less) is refused")
def _n14():
    def m(d):
        d["operation"]["owner_lane"] = "authoring"
    p = _write_bad_spec("n14", m)
    ar.load_spec(p, ROOT)


@negative("N15 a spec whose output target_surface is public (not private) is refused")
def _n15():
    def m(d):
        d["operation"]["target_surface"] = "public"
    p = _write_bad_spec("n15", m)
    ar.load_spec(p, ROOT)


@negative("N05 a spec carrying a proof_id is refused")
def _n05():
    p = _write_bad_spec("n05", lambda d: d.__setitem__("proof_id", "ap_polish_proof_2"))
    ar.load_spec(p, ROOT)


@negative("N06 a spec naming a course_family_profile (the sibling FC kind) is refused")
def _n06():
    p = _write_bad_spec("n06", lambda d: d.__setitem__("course_family_profile", "template_profile:whatever"))
    ar.load_spec(p, ROOT)


@negative("N07 a readable_scope reaching a private path is refused")
def _n07():
    p = _write_bad_spec("n07", lambda d: d.__setitem__("readable_scope", ["../assessment_production/*.qmd"]))
    ar.load_spec(p, ROOT)


@negative("N08 an excluded_paths list that omits a private marker is refused")
def _n08():
    p = _write_bad_spec("n08", lambda d: d.__setitem__("excluded_paths", ["private/"]))
    ar.load_spec(p, ROOT)


@negative("N09 an unknown analyzer is refused")
def _n09():
    p = _write_bad_spec("n09", lambda d: d.__setitem__("analyzers", ["page_anatomy"]))
    ar.load_spec(p, ROOT)


@negative("N10 an authorization ceiling above diagnose is refused")
def _n10():
    def m(d):
        d["operation"]["authorization_ceiling"] = "produce_private"
    p = _write_bad_spec("n10", m)
    ar.load_spec(p, ROOT)


@negative("N11 a PROPOSED profile is refused (an unselected target is never treated as active)")
def _n11():
    run = _run_dir("n11")
    op = ar.AccessibilityReadinessOperation.open(run, ROOT, SPEC)
    prof = _profile()
    prof["lifecycle"] = "proposed"
    prof.pop("activation_decision_ref", None)
    op._verify_activation(prof)


@negative("N12 an activation bound to a STALE profile version grounds nothing")
def _n12():
    run = _run_dir("n12")
    op = ar.AccessibilityReadinessOperation.open(run, ROOT, SPEC)
    prof = _profile()
    prof["version"] = "9.9.9"        # the activation record binds 0.1.0
    op._verify_activation(prof)


@negative("N13 an activation for a DIFFERENT technical target grounds nothing")
def _n13():
    run = _run_dir("n13")
    op = ar.AccessibilityReadinessOperation.open(run, ROOT, SPEC)
    prof = _profile()
    prof["selected_technical_target"] = "wcag_2_2_AA"   # the activation selected 2.1 AA
    op._verify_activation(prof)


@positive("P18 check:accessibility_source_register is INVOKED and its real verdict traced (execution, not "
          "path existence)")
def _p18():
    op, run = _open_inspect("p18")
    tr = op._trace_entries(run)
    e = tr.get(ar.REGISTER_CHECK_ID)
    assert e, "the runbook-required %s has no check-result trace entry" % ar.REGISTER_CHECK_ID
    # the canonical register is clean, so the checker must have RUN and passed
    assert e["gate_status"] == "passed_automated", e
    assert "WAS RUN" in e["note"], "the trace note does not record that the checker executed: %r" % e["note"]
    # and the status must be the checker's own verdict, not a restatement: it agrees with a direct call
    ref = _profile()["source_register_ref"]
    assert regchk.validate(os.path.join(ROOT, ref)) == [], "the canonical register is not clean"
    assert e["input_artifacts"] == [ref], e
    # the run report's Gates section is DERIVED from that trace, never hard-coded
    gates = op._gates_text(run)
    assert "%s: passed_automated" % ar.REGISTER_CHECK_ID in gates, gates
    assert "WAS RUN" in gates, gates


@positive("P19 a STRUCTURALLY INVALID register cannot receive passed_automated (it is traced as a warning "
          "and surfaced in Warnings)")
def _p19():
    # only the adapter instance is needed (no inspection): these assertions are over the checker verdict
    op = ar.AccessibilityReadinessOperation.open(_run_dir("p19"), ROOT, SPEC)
    bad = sorted(glob.glob(os.path.join(ROOT, "examples", "accessibility_source_register_fixtures",
                                        "*.bad.yml")))
    assert bad, "no bad source-register fixtures are committed"
    for p in bad:
        rel = os.path.relpath(p, ROOT).replace(os.sep, "/")
        e = op._register_check_result({"source_register_ref": rel})
        assert e["gate_status"] == "warning", "bad register %s was traced %r" % (os.path.basename(p),
                                                                                e["gate_status"])
        assert e["gate_status"] != "passed_automated"
        assert "structural problem" in e["note"], e["note"]
        # the checker's own reasons travel with the entry — a warning that says nothing is not evidence
        assert regchk.validate(p) and str(len(regchk.validate(p))) in e["note"], e["note"]
    # a non-passing required check is surfaced in Warnings, not buried in the trace. Written into a BARE
    # dir so no completed inspection's durable trace is overwritten to make a reporting assertion.
    warn_run = _run_dir("p19_warning_surfacing")
    wb.dump_yaml(wb.build_check_result_trace(
        [op._register_check_result({"source_register_ref": os.path.relpath(bad[0], ROOT).replace(os.sep, "/")})],
        "synthetic trace for the warning-surfacing assertion"), wb.sp(warn_run, wb.CHECK_RESULT_TRACE))
    warn = op._register_warning(warn_run)
    assert warn and "did NOT pass" in warn[0], warn
    # and the passing case adds no Warnings line
    ok_run = _run_dir("p19_warning_silent")
    wb.dump_yaml(wb.build_check_result_trace(
        [op._register_check_result({"source_register_ref": _profile()["source_register_ref"]})],
        "synthetic trace for the clean-register assertion"), wb.sp(ok_run, wb.CHECK_RESULT_TRACE))
    assert op._register_warning(ok_run) == [], op._register_warning(ok_run)


@positive("P20 a MISSING or unnamed register is evidence_missing (the checker could not run), never a pass")
def _p20():
    op = ar.AccessibilityReadinessOperation.open(_run_dir("p20"), ROOT, SPEC)
    gone = op._register_check_result({"source_register_ref": "registries/does_not_exist.v3.yml"})
    assert gone["gate_status"] == "evidence_missing", gone
    assert "NOT run" in gone["note"], gone["note"]
    unnamed = op._register_check_result({})
    assert unnamed["gate_status"] == "evidence_missing", unnamed
    assert unnamed["input_artifacts"] == [], unnamed
    # neither may ever read as a pass
    for e in (gone, unnamed):
        assert e["gate_status"] != "passed_automated"


def main():
    npass = sum(1 for _n, ok, _d in RESULTS if ok)
    print("=== validate_v3_accessibility_readiness (read-only; evidence, not certification) ===")
    for name, ok, detail in RESULTS:
        print("  %s %s%s" % ("PASS" if ok else "FAIL", name, "" if ok else "  -> " + detail))
    print("RESULT: %d/%d passed" % (npass, len(RESULTS)))
    ok = npass == len(RESULTS)
    print("VERDICT: %s" % ("OK" if ok else "FAIL"))
    if not WORLD.discard():
        print("  WARNING: the validation world %s could not be removed (the runner removes the tool's temp world)"
              % WORLD.path)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
