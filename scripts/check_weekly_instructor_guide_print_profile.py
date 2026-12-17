#!/usr/bin/env python3
"""check:weekly_instructor_guide_print_profile — the print-presentation authority.

CANDIDATE checker of the Weekly Instructor Guide kernel (product-reconciliation mission
CURR-WEEKLY-INSTRUCTOR-GUIDE-PRODUCT-RECONCILIATION-V01-003). Validates one
weekly_instructor_guide_print_profile record (contract:weekly_instructor_guide_print_profile): its
own closed template kind, the proposed/synthetic-only posture with no fabricated selection, US
Letter page geometry with printable margins, the closed stone/neutral palette with EXACTLY one
restrained accent, the typography floors (body text no smaller than 9.5 pt; information-bearing
visual text no smaller than 8 pt), the selectable-text and color-independence obligations, the
forbidden external-dependency posture, the closed five-primitive visual vocabulary, the
adapted-visual record rule, the core/appendix extent posture with no dedicated feedback page and no
universal total-page ceiling, and the clean teacher-facing output boundary. Evidence, not
certification. Exit 0 = clean. Writes nothing.
"""
import argparse
import glob
import os
import re
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import _boundary_terms as bt  # noqa: E402
import _weekly_teaching_guide_format as tfmt  # noqa: E402  (the flowing-layout declaration)

ROOT = os.path.dirname(HERE)
CHECK_ID = "check:weekly_instructor_guide_print_profile"
TEMPLATE_KIND = "weekly_instructor_guide_print_profile"
FIXTURES = os.path.join(ROOT, "examples", "weekly_instructor_guide_fixtures")
CANONICAL_PROFILE = os.path.join(ROOT, "template_profiles", "instructor_guide.weekly_guide_print.yml")
# The SECOND format's print profile (CURR-WEEKLY-GUIDE-TEACHING-FORMAT-V01-001): selected and active
# since the 2026-10-02 owner epoch, and read here only for its self-test.
TEACHING_PRINT_PROFILE = os.path.join(ROOT, "template_profiles",
                                      "instructor_guide.weekly_teaching_guide_print.yml")
# The teaching format's SECOND EDITION print profile (0.2.0, the calm layout): active since the
# 2026-12-09 owner epoch, read here only for its self-test.
TEACHING_PRINT_PROFILE_V2 = os.path.join(ROOT, "template_profiles",
                                         "instructor_guide.weekly_teaching_guide_print_v2.yml")

PRIMITIVES = ("ordered_card_flow", "semantic_table", "card_grid", "comparison_plot",
              "reasoning_ladder")
REQUIRED_INHERITED = ("control:boundary_public_private_lms", "control:release_human_authority",
                      "policy:instructor_guide", "policy:weekly_instructor_guide")
PROTECTED = ("boundary", "release", "correctness", "source", "security")
NO_AUTHORITY_KEYS = ("write_authorization", "correctness_certification",
                     "accessibility_certification", "release_authority", "operating_authorization")
NEUTRAL_KEYS = ("paper", "stone_50", "stone_100", "stone_200", "stone_300", "stone_700",
                "stone_900", "muted", "rule_strong", "wash")
# The four declared typography categories. Each carries its own floor, its own sizes, and its own
# SCOPE statement, so no floor can silently stand in for another and prose can never be
# reclassified as chrome to slip under a smaller minimum.
TYPOGRAPHY_KEYS = ("family_stack", "body_pt", "body_min_pt", "prose_scope", "visual_text_min_pt",
                   "visual_label_pt", "visual_value_pt", "visual_title_pt", "visual_lead_pt",
                   "visual_scope", "chrome_min_pt", "chrome_pt", "chrome_scope", "footer_pt",
                   "footer_scope", "heading_h1_pt", "heading_h2_pt", "heading_h3_pt", "caption_pt")
VISUAL_SIZE_KEYS = ("visual_label_pt", "visual_value_pt", "visual_title_pt", "visual_lead_pt")
CARD_FLOW_CARDINALITY = "2-6"
FORBIDDEN_LANGUAGE_NEEDLES = ("agent", "generation", "repository", "schema", "validator",
                              "pipeline", "state", "digest", "path")
HEX_RX = re.compile(r"^#[0-9a-f]{6}$")

BODY_FLOOR_PT = 9.5
VISUAL_FLOOR_PT = 8.0
CHROME_FLOOR_PT = 7.0


def _num(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _scan_private_keys(node, path=""):
    hits = []
    if isinstance(node, dict):
        for k, v in node.items():
            if str(k).lower() in bt.PRIVATE_FIELDS:
                hits.append(path + str(k))
            hits += _scan_private_keys(v, path + str(k) + ".")
    elif isinstance(node, list):
        for v in node:
            hits += _scan_private_keys(v, path)
    return hits


def validate_record(d):
    errs = []

    def err(msg):
        errs.append(msg)

    if not isinstance(d, dict):
        return ["print profile is not a mapping"]
    if d.get("kind") != "template_profile":
        err("kind must be template_profile (found %r)" % d.get("kind"))
    if d.get("template_kind") != TEMPLATE_KIND:
        err("template_kind must be %s (found %r) — the print-presentation authority is its OWN "
            "closed kind, separate from the content profile" % (TEMPLATE_KIND, d.get("template_kind")))
    for f in ("id", "version", "title", "intended_artifact_family", "artifact_type",
              "selection_evidence", "renderer_reality", "limitations"):
        if not str(d.get(f) or "").strip():
            err("missing %s" % f)
    if d.get("surface") != "private":
        err("surface must be private (found %r)" % d.get("surface"))
    if d.get("lifecycle") not in ("proposed", "active"):
        err("lifecycle must be proposed or active (found %r)" % d.get("lifecycle"))
    if d.get("lifecycle") == "proposed":
        if d.get("validation_scope") != "synthetic_fixture_only":
            err("a proposed profile must declare validation_scope synthetic_fixture_only")
        if d.get("selection_decision_ref") is not None:
            err("lifecycle is proposed but a selection_decision_ref is present — a selection is "
                "never fabricated")
    if d.get("lifecycle") == "active":
        # ADDED V01-019, matching the content profile exactly: a print authority is active ONLY under
        # a recorded owner decision, and check:weekly_instructor_guide_default_authority verifies the
        # other half of that binding from the decision's side.
        sdr = d.get("selection_decision_ref")
        if sdr is None or not str(sdr).strip():
            err("lifecycle is active but no selection_decision_ref — a profile is active ONLY under "
                "a recorded owner decision naming it, and a selection is never fabricated")
        else:
            route = str(sdr).replace("\\", "/")
            if not route.startswith("decisions/") or os.path.isabs(route) \
                    or ".." in [p for p in route.split("/") if p] or "\\" in str(sdr):
                err("selection_decision_ref %r is outside the governed decisions/ route" % sdr)
            elif not route.lower().endswith(".yml"):
                err("selection_decision_ref %r is not a .yml record" % sdr)
        if d.get("validation_scope") != "synthetic_fixture_only":
            err("an active profile must still declare validation_scope synthetic_fixture_only while "
                "its print evidence is synthetic — selecting a profile is not validating it")
    pv = d.get("provenance")
    if not (isinstance(pv, dict) and (pv.get("v3_native") or pv.get("v2_source"))):
        err("missing provenance (v2_source or v3_native)")
    if d.get("overrides_controls") is not False:
        err("overrides_controls must be exactly false")
    dno = set(d.get("does_not_override") or [])
    missing = [p for p in PROTECTED if p not in dno]
    if missing:
        err("does_not_override missing %s" % missing)
    gna = d.get("grants_no_authority")
    if not isinstance(gna, dict):
        err("missing grants_no_authority")
    else:
        for k in NO_AUTHORITY_KEYS:
            if gna.get(k) is not False:
                err("grants_no_authority.%s must be exactly false (found %r)" % (k, gna.get(k)))
    inh = list(d.get("inherited_controls") or [])
    for c in REQUIRED_INHERITED:
        if c not in inh:
            err("inherited_controls must include %s" % c)

    page = d.get("page")
    if not isinstance(page, dict):
        err("missing page geometry")
    else:
        if page.get("size") != "letter":
            err("page.size must be letter — the print model is US Letter (found %r)" % page.get("size"))
        if page.get("width_pt") != 612 or page.get("height_pt") != 792:
            err("page dimensions must be 612 x 792 pt (US Letter)")
        for k in ("margin_vertical_in", "margin_horizontal_in"):
            v = page.get(k)
            if not _num(v) or not (0.3 <= float(v) <= 1.0):
                err("page.%s must be a printable margin between 0.3 and 1.0 inches (found %r)" % (k, v))

    pal = d.get("palette")
    if not isinstance(pal, dict):
        err("missing palette")
    else:
        neutrals = pal.get("neutrals")
        if not isinstance(neutrals, dict):
            err("palette.neutrals must be a mapping")
        else:
            for k in NEUTRAL_KEYS:
                v = str(neutrals.get(k) or "")
                if not HEX_RX.match(v):
                    err("palette.neutrals.%s must be a lowercase #rrggbb value (found %r)" % (k, v))
            for k in neutrals:
                if str(k) not in NEUTRAL_KEYS:
                    err("palette.neutrals carries unknown key %r; the neutral set is closed" % k)
        accent = pal.get("accent")
        if not isinstance(accent, dict) or sorted(accent) != ["name", "value"]:
            err("palette.accent must be exactly {name, value} — one restrained accent, exactly")
        else:
            if not str(accent.get("name") or "").strip():
                err("palette.accent.name is unfilled")
            if not HEX_RX.match(str(accent.get("value") or "")):
                err("palette.accent.value must be a lowercase #rrggbb value")
        for k in pal:
            if str(k) not in ("neutrals", "accent", "accent_rule"):
                err("palette carries unknown key %r — a second accent family cannot arrive by a "
                    "new key" % k)
        rule = " ".join(str(pal.get("accent_rule") or "").lower().split())
        if "one" not in rule or ("hue" not in rule and "grayscale" not in rule):
            err("palette.accent_rule must state the one-accent, never-by-hue-alone discipline")

    ty = d.get("typography")
    if not isinstance(ty, dict):
        err("missing typography")
    else:
        for k in ty:
            if str(k) not in TYPOGRAPHY_KEYS:
                err("typography carries unknown key %r; the category grammar is closed — a size "
                    "that is not declared here does not exist in the output" % k)
        for k in TYPOGRAPHY_KEYS:
            if k not in ty:
                err("typography omits %r — each of the four categories declares its own floor, its "
                    "own sizes, and its own scope" % k)
        body_min = ty.get("body_min_pt")
        body = ty.get("body_pt")
        vis_min = ty.get("visual_text_min_pt")
        chrome_min = ty.get("chrome_min_pt")
        chrome = ty.get("chrome_pt")
        footer = ty.get("footer_pt")
        # (1) PROSE
        if not _num(body_min) or float(body_min) < BODY_FLOOR_PT:
            err("typography.body_min_pt must be at least %.1f pt — prose no smaller than 9.5 pt "
                "(found %r)" % (BODY_FLOOR_PT, body_min))
        if not _num(body) or (_num(body_min) and float(body) < float(body_min)):
            err("typography.body_pt must be at or above body_min_pt (found %r)" % (body,))
        # (2) INFORMATION-BEARING VISUAL TEXT
        if not _num(vis_min) or float(vis_min) < VISUAL_FLOOR_PT:
            err("typography.visual_text_min_pt must be at least %.1f pt — information-bearing "
                "visual text no smaller than 8 pt (found %r)" % (VISUAL_FLOOR_PT, vis_min))
        for k in VISUAL_SIZE_KEYS:
            v = ty.get(k)
            if not _num(v) or (_num(vis_min) and float(v) < float(vis_min)):
                err("typography.%s must be at or above visual_text_min_pt (found %r)" % (k, v))
        # (3) COMPACT CHROME — smaller by definition, and bounded below by its OWN floor
        if not _num(chrome_min) or float(chrome_min) < CHROME_FLOOR_PT:
            err("typography.chrome_min_pt must be at least %.1f pt — compact chrome carries its own "
                "declared floor rather than borrowing another category's (found %r)"
                % (CHROME_FLOOR_PT, chrome_min))
        if not _num(chrome) or (_num(chrome_min) and float(chrome) < float(chrome_min)):
            err("typography.chrome_pt must be at or above chrome_min_pt (found %r)" % (chrome,))
        if _num(chrome_min) and _num(body_min) and float(chrome_min) >= float(body_min):
            err("typography.chrome_min_pt is not below body_min_pt — a chrome category that is not "
                "smaller than prose is not a chrome category, and declaring one would let prose be "
                "reclassified into it")
        # (4) FOOTER
        if not _num(footer) or (_num(chrome_min) and float(footer) < float(chrome_min)):
            err("typography.footer_pt must be at or above chrome_min_pt (found %r)" % (footer,))
        if not _num(ty.get("caption_pt")) or (_num(vis_min)
                                              and float(ty.get("caption_pt")) < float(vis_min)):
            err("typography.caption_pt must be at or above visual_text_min_pt — a figure caption "
                "carries information")
        for k in ("heading_h1_pt", "heading_h2_pt", "heading_h3_pt"):
            if not _num(ty.get(k)) or float(ty.get(k)) <= 0:
                err("typography.%s must be a positive point size" % k)
        for k in ("prose_scope", "visual_scope", "chrome_scope", "footer_scope"):
            if not str(ty.get(k) or "").strip():
                err("typography.%s is unfilled — each category states WHAT it governs, so a "
                    "misclassification is visible rather than implicit" % k)
        prose_scope = " ".join(str(ty.get("prose_scope") or "").lower().split())
        if "prompt" not in prose_scope or "answer cue" not in prose_scope:
            err("typography.prose_scope does not name the extra-practice problem prompt and answer "
                "cue — problem prose is prose and is held to the prose floor, never to chrome")
        chrome_scope = " ".join(str(ty.get("chrome_scope") or "").lower().split())
        if "non-information-bearing" not in chrome_scope:
            err("typography.chrome_scope does not state that chrome is NON-information-bearing")
        if ty.get("family_stack") != "system_sans":
            err("typography.family_stack must be the closed literal system_sans — no external font "
                "arrives by a family name")

    leg = d.get("legibility")
    if not isinstance(leg, dict):
        err("missing legibility")
    else:
        if leg.get("selectable_text") != "required":
            err("legibility.selectable_text must be required — meaning-bearing labels and values "
                "are real text")
        if leg.get("color_independence") != "required":
            err("legibility.color_independence must be required — a distinction carried by hue "
                "alone does not survive grayscale")
        if not str(leg.get("layout_integrity") or "").strip():
            err("legibility.layout_integrity is unfilled")

    dep = d.get("dependencies")
    if not isinstance(dep, dict):
        err("missing dependencies")
    else:
        if dep.get("external_assets") != "forbidden":
            err("dependencies.external_assets must be forbidden — no external font, image, script, "
                "stylesheet, or network dependency")
        if dep.get("scripts") != "forbidden":
            err("dependencies.scripts must be forbidden")
        if dep.get("embedded_fonts") != "renderer_subset":
            err("dependencies.embedded_fonts must be renderer_subset")
        if dep.get("embedded_fonts_verified_at_render") is not True:
            err("dependencies.embedded_fonts_verified_at_render must be exactly true — font "
                "embedding is a runtime invariant of every render, not a one-time observation")
        if not str(dep.get("embedded_fonts_verification") or "").strip():
            err("dependencies.embedded_fonts_verification is unfilled")

    prims = d.get("visual_primitives")
    seen = []
    # (0.2.0) the calm layout's closed vocabulary adds the causal diagram, and only it does
    vocabulary = PRIMITIVES + ((tfmt.CAUSAL_DIAGRAM,) if tfmt.calm_layout_of(d) is not None else ())
    if not isinstance(prims, list) or not prims:
        err("missing visual_primitives")
    else:
        for p in prims:
            if not isinstance(p, dict) or not p.get("primitive_id"):
                err("visual_primitives entry missing primitive_id")
                continue
            pid = p.get("primitive_id")
            if pid not in vocabulary:
                err("visual primitive %r is outside the closed vocabulary %s%s"
                    % (pid, list(vocabulary), " — the causal diagram belongs to the calm layout"
                       if pid == tfmt.CAUSAL_DIAGRAM else ""))
            if pid in seen:
                err("visual primitive %r declared twice" % pid)
            seen.append(pid)
            if not str(p.get("gloss") or "").strip():
                err("visual primitive %r has no gloss" % pid)
            if pid == "ordered_card_flow":
                if str(p.get("cardinality") or "") != CARD_FLOW_CARDINALITY:
                    err("ordered_card_flow must declare its admitted cardinality %r so the composer "
                        "lays out every admitted count rather than only the ones a fixed rule "
                        "covered" % CARD_FLOW_CARDINALITY)
            elif p.get("cardinality") is not None:
                err("visual primitive %r declares a cardinality it does not use" % pid)
            for k in p:
                if str(k) not in ("primitive_id", "gloss", "cardinality"):
                    err("visual primitive %r carries unknown key %r" % (pid, k))
        for pid in vocabulary:
            if pid not in seen:
                err("visual_primitives omits %r — the vocabulary is closed and complete" % pid)

    adapt = d.get("adapted_visual_record")
    if not isinstance(adapt, dict):
        err("missing adapted_visual_record — a source visual is adapted under a stated record, "
            "never blindly shrunk in")
    else:
        req = list(adapt.get("required_fields") or [])
        if sorted(req) != sorted(["source_concept", "preserved_information"]):
            err("adapted_visual_record.required_fields must be exactly source_concept and "
                "preserved_information")
        carried = list(adapt.get("carried_by_every_visual") or [])
        for f in ("primitive", "placement", "description"):
            if f not in carried:
                err("adapted_visual_record.carried_by_every_visual must include %r" % f)
        if not str(adapt.get("rule") or "").strip():
            err("adapted_visual_record.rule is unfilled")

    ext = d.get("extent")
    if not isinstance(ext, dict):
        err("missing extent")
    else:
        core = " ".join(str(ext.get("core_pages") or "").lower().split())
        # (a record declaring a layout states the flowing layout's own core shape, read by
        # tfmt.print_layout_problems below; a record without one is read exactly as before)
        if "layout" not in d and ("one overview page" not in core or "per scheduled meeting" not in core):
            err("extent.core_pages must state the one-overview-plus-one-page-per-meeting preference")
        if "preference" not in core or "ceiling" not in core:
            err("extent.core_pages must state that the core shape is a preference, not a validity "
                "ceiling")
        appendix = " ".join(str(ext.get("appendix_pages") or "").lower().split())
        if "separate" not in appendix or "may add pages" not in appendix:
            err("extent.appendix_pages must state the appendix's separate, variable-length posture")
        if ext.get("no_universal_total_page_ceiling") is not True:
            err("extent.no_universal_total_page_ceiling must be exactly true — no eight-page or "
                "other universal total is imposed")
        if ext.get("no_dedicated_feedback_page") is not True:
            err("extent.no_dedicated_feedback_page must be exactly true — post-use observations "
                "live outside the teacher-facing artifact")

    clean = d.get("clean_output")
    if not isinstance(clean, dict):
        err("missing clean_output")
    else:
        for f in ("identification_strip", "title_rule", "page_number_limitation"):
            if not str(clean.get(f) or "").strip():
                err("clean_output.%s is unfilled" % f)
        if clean.get("footer_disclaimer_required") is not True:
            err("clean_output.footer_disclaimer_required must be exactly true")
        forbidden = " ".join(str(clean.get("forbidden_language") or "").lower().split())
        for needle in FORBIDDEN_LANGUAGE_NEEDLES:
            if needle not in forbidden:
                err("clean_output.forbidden_language does not name %r — the closed "
                    "forbidden-language posture is stated in full" % needle)

    nc = " ".join(str(x) for x in (d.get("non_claims") or [])).lower()
    if not nc.strip():
        err("missing non_claims")
    else:
        if "accessibility" not in nc or "conformance" not in nc:
            err("non_claims must disclaim universal accessibility conformance")
        if "reproducib" not in nc:
            err("non_claims must disclaim cross-machine PDF byte reproducibility")

    # THE FLOWING LAYOUT (CURR-WEEKLY-GUIDE-TEACHING-FORMAT-V01-001) is switched on only by the
    # record's own `layout` declaration; a record without one is read exactly as before.
    if "layout" in d:
        for problem in tfmt.print_layout_problems(d):
            err(problem)

    for h in sorted(set(_scan_private_keys(d))):
        err("carries a PRIVATE field name at %s" % h)
    return errs


def primitive_ids(profile):
    return tuple(p.get("primitive_id") for p in (profile.get("visual_primitives") or [])
                 if isinstance(p, dict))


def validate_path(path):
    try:
        with open(path, encoding="utf-8") as fh:
            d = yaml.safe_load(fh)
    except yaml.YAMLError as e:
        return ["malformed YAML (%s)" % str(e).splitlines()[0]]
    except OSError as e:
        return ["unreadable print profile: %s" % e]
    return validate_record(d)


def load_canonical():
    with open(CANONICAL_PROFILE, encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def self_test():
    import copy
    errs = []
    canonical = load_canonical()
    found = validate_record(canonical)
    if found:
        errs.append("canonical proposed print profile rejected: %s" % found[:3])

    bad = sorted(glob.glob(os.path.join(FIXTURES, "print_profile.*.bad.yml")))
    if not bad:
        errs.append("self-test found no bad print-profile fixtures under %s" % FIXTURES)
    for p in bad:
        b = os.path.basename(p)
        found = validate_path(p)
        if not found:
            errs.append("bad print-profile fixture %s was NOT rejected" % b)
            continue
        try:
            with open(p, encoding="utf-8") as fh:
                dd = yaml.safe_load(fh) or {}
        except yaml.YAMLError:
            dd = {}
        want = str((dd or {}).get("expect_error_contains") or "").strip() if isinstance(dd, dict) else ""
        if not want:
            errs.append("bad fixture %s declares no expect_error_contains" % b)
        elif not any(want in e for e in found):
            errs.append("bad fixture %s was rejected for the wrong reason: wanted %r, got %r"
                        % (b, want, found[:3]))

    mutations = {
        "legacy kind": lambda m: m.update({"template_kind": "instructor_guide_profile"}),
        "content kind": lambda m: m.update({"template_kind": "weekly_instructor_guide_profile"}),
        "proposed without synthetic scope": lambda m: m.update({"validation_scope": "real_course"}),
        # V01-019: the canonical record is now ACTIVE AND SELECTED, so the proposed-branch negative
        # reaches its branch only by demoting the lifecycle first.
        "fabricated selection on a proposed profile": lambda m: m.update(
            {"lifecycle": "proposed", "selection_decision_ref": "decisions/x.yml"}),
        # V01-019: the ACTIVE branch, matching the content profile's mutations exactly.
        "active without any selection": lambda m: m.pop("selection_decision_ref"),
        "active with an empty selection": lambda m: m.update({"selection_decision_ref": "   "}),
        "active selecting outside the governed route": lambda m: m.update(
            {"selection_decision_ref": "template_profiles/instructor_guide.weekly_guide_print.yml"}),
        "active selecting an escaping route": lambda m: m.update(
            {"selection_decision_ref": "decisions/../scripts/x.yml"}),
        "active selecting through a backslash route": lambda m: m.update(
            {"selection_decision_ref": "decisions\\instructor_guide\\epoch.yml"}),
        "active relabelling synthetic evidence": lambda m: m.update(
            {"validation_scope": "real_course"}),
        "a4 page": lambda m: m["page"].update({"size": "a4"}),
        "wrong page points": lambda m: m["page"].update({"width_pt": 595}),
        "margin escape": lambda m: m["page"].update({"margin_vertical_in": 0.1}),
        "sub-floor body text": lambda m: m["typography"].update({"body_min_pt": 9.0, "body_pt": 9.0}),
        "sub-floor visual text": lambda m: m["typography"].update(
            {"visual_text_min_pt": 7.0, "visual_label_pt": 7.0}),
        "body below its own floor": lambda m: m["typography"].update({"body_pt": 9.6, "body_min_pt": 9.7}),
        "sub-floor chrome": lambda m: m["typography"].update({"chrome_min_pt": 5.0}),
        "chrome not below prose": lambda m: m["typography"].update({"chrome_min_pt": 9.6}),
        "chrome below its own floor": lambda m: m["typography"].update({"chrome_pt": 6.5}),
        "visual value below the visual floor": lambda m: m["typography"].update(
            {"visual_value_pt": 7.5}),
        "caption below the visual floor": lambda m: m["typography"].update({"caption_pt": 7.2}),
        "footer below the chrome floor": lambda m: m["typography"].update({"footer_pt": 6.0}),
        "undeclared typography token": lambda m: m["typography"].update({"problem_pt": 9.0}),
        "typography category dropped": lambda m: m["typography"].pop("chrome_scope"),
        "prose scope drops problem prose": lambda m: m["typography"].update(
            {"prose_scope": "ordinary prose and list items"}),
        "chrome scope loses its non-information rule": lambda m: m["typography"].update(
            {"chrome_scope": "small labels"}),
        "card cardinality undeclared": lambda m: [
            x.pop("cardinality") for x in m["visual_primitives"]
            if x.get("primitive_id") == "ordered_card_flow"],
        "font verification demoted": lambda m: m["dependencies"].update(
            {"embedded_fonts_verified_at_render": False}),
        "palette colour removed": lambda m: m["palette"]["neutrals"].pop("wash"),
        "external font family": lambda m: m["typography"].update({"family_stack": "Inter (CDN)"}),
        "second accent": lambda m: m["palette"].update({"accent_2": {"name": "crystal", "value": "#5b7a8c"}}),
        "unselectable visuals": lambda m: m["legibility"].update({"selectable_text": "preferred"}),
        "hue-carried distinctions": lambda m: m["legibility"].update({"color_independence": "optional"}),
        "external assets allowed": lambda m: m["dependencies"].update({"external_assets": "allowed"}),
        "script dependency": lambda m: m["dependencies"].update({"scripts": "allowed"}),
        "primitive removed": lambda m: m.update({"visual_primitives": m["visual_primitives"][:-1]}),
        "primitive outside vocabulary": lambda m: m["visual_primitives"].append(
            {"primitive_id": "raw_svg_embed", "gloss": "x"}),
        "feedback page enabled": lambda m: m["extent"].update({"no_dedicated_feedback_page": False}),
        "universal page ceiling": lambda m: m["extent"].update(
            {"no_universal_total_page_ceiling": False}),
        "adaptation rule dropped": lambda m: m.pop("adapted_visual_record"),
        "footer made optional": lambda m: m["clean_output"].update({"footer_disclaimer_required": False}),
        "forbidden-language weakened": lambda m: m["clean_output"].update(
            {"forbidden_language": "no internal words"}),
    }
    for name, mutate in mutations.items():
        m = copy.deepcopy(canonical)
        try:
            mutate(m)
        except Exception as e:
            errs.append("mutation %s failed to apply: %s" % (name, e))
            continue
        if not validate_record(m):
            errs.append("mutation not caught: %s" % name)
    errs.extend(_flowing_layout_self_test(canonical))
    errs.extend(_calm_layout_self_test())
    return errs


def load_teaching():
    with open(TEACHING_PRINT_PROFILE, encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def _flowing_layout_self_test(canonical):
    """The SECOND format's print profile: it validates, its layout declaration is material, and the
    first print profile declares no layout."""
    import copy
    errs = []
    try:
        teaching = load_teaching()
    except (OSError, yaml.YAMLError) as e:
        return ["the teaching-format print profile cannot be read: %s" % e]
    found = validate_record(teaching)
    if found:
        errs.append("the teaching-format print profile is rejected: %s" % found[:3])
    # (2026-10-02 activation) re-aimed from "stays proposed and unselected" at the actual activation,
    # with the same two facts: the record is ACTIVE and names back the owner epoch that selected it
    selected_by = "decisions/instructor_guide/weekly_instructor_guide_default_epoch.2026-10-02.yml"
    if teaching.get("lifecycle") != "active" or teaching.get("selection_decision_ref") != selected_by:
        errs.append("the teaching-format print profile is not active under the 2026-10-02 owner epoch "
                    "(lifecycle %r, selection_decision_ref %r)"
                    % (teaching.get("lifecycle"), teaching.get("selection_decision_ref")))
    if tfmt.flowing_layout_of(teaching) is None:
        errs.append("the teaching-format print profile does not switch the flowing layout on")
    if "layout" in canonical:
        errs.append("the standing first print profile declares a layout")
    layout_mutations = {
        "an unknown flow": lambda m: m["layout"].update({"flow": "two_columns"}),
        "objectives no longer follow the overview": lambda m: m["layout"].update(
            {"objectives_follow_overview": False}),
        "the earlier forced page before the objectives": lambda m: m["layout"].update(
            {"objectives_begin_new_page": True}),
        "the week map allowed to split": lambda m: m["layout"].update(
            {"week_map_kept_on_one_page": False}),
        "a solution parted from its wrong turn": lambda m: m["layout"].pop(
            "solution_kept_with_wrong_turn"),
        "objective sections no longer flow": lambda m: m["layout"].update(
            {"objective_sections_flow": False}),
        "cells no longer wrap": lambda m: m["layout"].update({"table_cells_wrap": False}),
        "extra problems not after the objectives": lambda m: m["layout"].update(
            {"extra_problems_follow_objectives": False}),
        "the first layout's per-meeting page word": lambda m: m["layout"].update(
            {"meeting_starts_new_page": True}),
        "the core shape back to one page per meeting": lambda m: m["extent"].update(
            {"core_pages": "one overview page, then one page per scheduled meeting - a preference, "
                           "not a validity ceiling"}),
        "a strip that names the section": lambda m: m["clean_output"].update(
            {"identification_strip": "each block opens with the course offering, term, and week"}),
        "an unknown layout key": lambda m: m["layout"].update({"columns": 2}),
        "a line height out of range": lambda m: m["layout"].update({"body_line_height": 3}),
        "body type back at the first format's size": lambda m: m["typography"].update(
            {"body_min_pt": 9.5, "body_pt": 9.8}),
    }
    for name, mutate in layout_mutations.items():
        m = copy.deepcopy(teaching)
        try:
            mutate(m)
        except Exception as e:  # noqa: BLE001
            errs.append("layout mutation %s failed to apply: %s" % (name, e))
            continue
        if not validate_record(m):
            errs.append("layout mutation not caught: %s" % name)
    return errs


def _calm_layout_self_test():
    """The SECOND EDITION's print profile (0.2.0): it validates, is active under the 2026-12-09 owner
    epoch and names it back, its calm
    layout and its 9.5 pt floor are material, the causal diagram belongs to it alone, and the first
    edition's print profile is still held to its own 10.5 pt floor."""
    import copy
    errs = []
    try:
        with open(TEACHING_PRINT_PROFILE_V2, encoding="utf-8") as fh:
            calm = yaml.safe_load(fh)
        first = load_teaching()
    except (OSError, yaml.YAMLError) as e:
        return ["the calm-layout print profile cannot be read: %s" % e]
    found = validate_record(calm)
    if found:
        errs.append("the calm-layout print profile is rejected: %s" % found[:3])
    # (2026-12-09 activation) re-aimed from "stays proposed and unselected" at the actual activation
    selected_by = "decisions/instructor_guide/weekly_instructor_guide_default_epoch.2026-12-09.yml"
    if calm.get("lifecycle") != "active" or calm.get("selection_decision_ref") != selected_by:
        errs.append("the calm-layout print profile is not active under the 2026-12-09 owner epoch "
                    "(lifecycle %r, selection_decision_ref %r)" % (calm.get("lifecycle"),
                                                                   calm.get("selection_decision_ref")))
    if tfmt.calm_layout_of(calm) is None:
        errs.append("the calm-layout print profile does not switch the calm layout on")
    if tfmt.calm_layout_of(first) is not None:
        errs.append("the first edition's print profile switches the calm layout on")
    mutations = {
        "an unknown presentation": lambda m: m["layout"].update({"presentation": "calm_v3"}),
        "the week map no longer a table": lambda m: m["layout"].update({"week_map_table": False}),
        "no running header": lambda m: m["layout"].update({"running_header": False}),
        "no page numbers": lambda m: m["layout"].pop("page_x_of_y"),
        "cards allowed to split": lambda m: m["layout"].update({"cards_kept_whole": False}),
        "example breaking that is not a switch": lambda m: m["layout"].update(
            {"examples_break_between_steps": "when needed"}),
        "example breaking left undeclared": lambda m: m["layout"].pop("examples_break_between_steps"),
        "a notes sheet that is not a switch": lambda m: m["layout"].update(
            {"trailing_notes_sheet": "sometimes"}),
        "body type under the calm floor": lambda m: m["typography"].update(
            {"body_min_pt": 9.0, "body_pt": 9.2}),
        "the causal diagram dropped from the vocabulary": lambda m: m.update(
            {"visual_primitives": [p for p in m["visual_primitives"]
                                   if p.get("primitive_id") != tfmt.CAUSAL_DIAGRAM]}),
        "the calm layout switched off with its causal diagram kept": lambda m: m["layout"].pop(
            "presentation"),
        "a calm key without the calm layout": lambda m: (m["layout"].pop("presentation"),
                                                         m.update({"visual_primitives": [
                                                             p for p in m["visual_primitives"]
                                                             if p.get("primitive_id")
                                                             != tfmt.CAUSAL_DIAGRAM]})),
        "a proposed lifecycle still naming a selection": lambda m: m.update({"lifecycle": "proposed"}),
        "active with no selection named": lambda m: m.pop("selection_decision_ref"),
    }
    for name, mutate in mutations.items():
        m = copy.deepcopy(calm)
        try:
            mutate(m)
        except Exception as e:  # noqa: BLE001
            errs.append("calm-layout mutation %s failed to apply: %s" % (name, e))
            continue
        if not validate_record(m):
            errs.append("calm-layout mutation not caught: %s" % name)
    # the first edition's floor is its own: 9.5 pt stays refused there
    m = copy.deepcopy(first)
    m["typography"].update({"body_min_pt": 9.5, "body_pt": 9.8})
    if not validate_record(m):
        errs.append("the first edition's print profile accepts the calm layout's 9.5 pt floor")
    # and a causal diagram on the first edition is refused
    m = copy.deepcopy(first)
    m["visual_primitives"].append({"primitive_id": tfmt.CAUSAL_DIAGRAM, "gloss": "boxes and arrows"})
    if not validate_record(m):
        errs.append("the first edition's print profile accepts the causal diagram")
    return errs


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--path", help="a weekly_instructor_guide_print_profile YAML to validate")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args(argv)
    if args.self_test:
        errs = self_test()
        for e in errs:
            print("SELF-TEST FAIL: %s" % e)
        print("check_weekly_instructor_guide_print_profile self-test: %s" % ("FAIL" if errs else "OK"))
        return 1 if errs else 0
    if args.path:
        errs = validate_path(args.path)
        print(CHECK_ID)
        for e in errs:
            print("  ERROR: %s" % e)
        print("RESULT: %d ERROR" % len(errs))
        return 1 if errs else 0
    parser.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
