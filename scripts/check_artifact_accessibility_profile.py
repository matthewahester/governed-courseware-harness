#!/usr/bin/env python3
"""check:artifact_accessibility_profile — read-only STRUCTURAL + AUTHORITY-SAFETY check of an artifact
accessibility profile (`template_kind: artifact_accessibility_profile`), per
docs/accessibility-readiness-model.md.

A profile is keyed by artifact type + technology + surface + selected technical target (model §3), and
packages the CLOSED eight-check source-level set. Each check carries THREE INDEPENDENT axes: posture
(required | advisory — whether the review must happen), evidence_class (automated | advisory | assisted —
how evidence is produced), and satisfied_by (automation | human — who may satisfy it). An assisted review
may be required or advisory, but automation may NEVER satisfy it.

This checker REUSES the runtime guards rather than re-implementing them: authority-safety comes from
`polish_profile_eval.profile_authority_escalations` (so the static and runtime halves cannot drift) and the
private-path predicate from `polish_page_anatomy.is_private_path`. It also enforces that a `proposed` profile
carries no activation (so it can never be silently treated as active) and that an `active` profile names an
external human selection. Evidence, not certification. Exit 0 = clean. Writes nothing. With no args it
validates every artifact-accessibility profile under template_profiles/.
"""
import glob
import os
import sys

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import polish_page_anatomy as pa  # noqa: E402
import polish_profile_eval as pev  # noqa: E402
from _boundary_terms import PRIVATE_FIELDS  # noqa: E402

TEMPLATE_KIND = "artifact_accessibility_profile"
GOVERNED_TARGETS = ("wcag_2_1_A", "wcag_2_1_AA", "wcag_2_2_A", "wcag_2_2_AA")
EVIDENCE_CLASSES = ("automated", "advisory", "assisted")
POSTURES = ("required", "advisory")
SATISFIED_BY = ("automation", "human")
LIFECYCLES = ("proposed", "active", "deprecated")
PROTECTED = {"boundary", "release", "correctness", "source", "security"}
REQUIRED_INHERITED = ("control:accessibility_rendered_review", "control:boundary_public_private_lms")
CONFORMANCE_AUTHORITY = "control:accessibility_rendered_review"
CONFORMANCE_CEILING = "ready_for_human_review"
# The CLOSED source-level set (model §6). A ninth is a wider claim and belongs in the doctrine control
# before it belongs in a profile, so the check refuses an out-of-set id and a missing member alike.
GOVERNED_CHECK_IDS = ("page_title_present", "document_language_declared", "heading_structure",
                      "image_text_alternative_present", "math_live_text", "boundary_safety",
                      "link_text_discernible", "media_review_routing")
CHECK_FIELDS = ("condition", "wcag_basis", "posture", "evidence_class", "satisfied_by",
                "claim_ceiling", "non_claim")
# Accessibility-specific overclaim field names (beyond pev.FORBIDDEN_PROFILE_FIELDS): a profile prepares
# evidence and may not name a conformance verdict, a legal-applicability decision, or a self-activation.
FORBIDDEN_OVERCLAIM = ("certified_accessible", "conformance_verdict", "is_conformant", "wcag_compliant",
                       "legal_applicability", "legally_covered", "population_tier", "compliance_date_governs")
FORBIDDEN_SELF_ACTIVATION = ("activated", "is_active", "institutional_selection", "confirmed_target",
                             "target_selection", "selected_for_institution")


def _scan_private(node, path=""):
    hits = []
    if isinstance(node, dict):
        for k, v in node.items():
            if str(k).lower() in PRIVATE_FIELDS:
                hits.append(path + str(k))
            hits += _scan_private(v, path + str(k) + ".")
    elif isinstance(node, list):
        for v in node:
            hits += _scan_private(v, path)
    elif isinstance(node, str):
        if pa.is_private_path(node):
            hits.append("%s -> %s (private path)" % (path.rstrip("."), node))
    return hits


def _keys_hit(node, forbidden, path=""):
    hits = []
    if isinstance(node, dict):
        for k, v in node.items():
            if str(k) in forbidden:
                hits.append(path + str(k))
            hits += _keys_hit(v, forbidden, path + str(k) + ".")
    elif isinstance(node, list):
        for v in node:
            hits += _keys_hit(v, forbidden, path)
    return hits


def _tracked_path_problem(ref, label):
    """A repo-relative tracked path, no URL, no traversal, not _state, and it must exist."""
    r = str(ref or "")
    if "://" in r or r.lower().startswith(("http", "ftp")):
        return "%s %r looks like a URL — it must be a tracked repo-relative path, never fetched live" % (label, r)
    norm = r.replace("\\", "/")
    if os.path.isabs(norm) or ".." in norm.split("/"):
        return "%s must be a repo-relative path with no traversal (found %r)" % (label, r)
    if norm.split("/")[0] == "_state":
        return "%s points into _state — tracked evidence is not durable state" % label
    if not os.path.exists(os.path.join(ROOT, norm)):
        return "%s %r does not resolve to a tracked file" % (label, r)
    return None


def validate(path):
    b = os.path.basename(path)
    errs = []

    def err(msg):
        errs.append("%s: %s" % (b, msg))

    try:
        d = yaml.safe_load(open(path, encoding="utf-8"))
    except yaml.YAMLError as e:
        return ["%s: malformed YAML (%s)" % (b, str(e).splitlines()[0])]
    if not isinstance(d, dict):
        return ["%s: profile is not a mapping" % b]

    # --- identity / kind / lifecycle ---
    if not d.get("id"):
        err("missing id")
    if d.get("kind") != "template_profile":
        err("kind must be template_profile (found %r)" % d.get("kind"))
    if d.get("template_kind") != TEMPLATE_KIND:
        err("template_kind must be %s (found %r)" % (TEMPLATE_KIND, d.get("template_kind")))
    for f in ("version", "surface", "title", "intended_artifact_family", "selection_evidence",
              "artifact_type", "technology", "selected_technical_target"):
        if not str(d.get(f) or "").strip():
            err("missing %s" % f)
    if d.get("surface") != "public":
        err("surface must be public — this vertical inspects PUBLIC pages only (found %r)" % d.get("surface"))
    life = d.get("lifecycle")
    if life not in LIFECYCLES:
        err("lifecycle must be one of %s (found %r)" % (list(LIFECYCLES), life))
    pv = d.get("provenance")
    if not (isinstance(pv, dict) and (pv.get("v3_native") or pv.get("v2_source"))):
        err("missing provenance (v2_source or v3_native)")

    # --- lifecycle / activation: a proposed profile can NEVER be silently treated as active ---
    adr = d.get("activation_decision_ref")
    if life == "active":
        if not str(adr or "").strip():
            err("lifecycle is active but no activation_decision_ref — a profile is active ONLY under a "
                "recorded human technical-target selection; lifecycle grounds nothing on its own")
        else:
            p = _tracked_path_problem(adr, "activation_decision_ref")
            if p:
                err(p)
    elif life == "proposed":
        if str(adr or "").strip():
            err("lifecycle is proposed but carries activation_decision_ref — a proposed profile is NOT "
                "selected; activation is a separate human decision that moves it to active")

    # --- authority safety (REUSED runtime guard) + boundary + overclaim / self-activation ---
    if d.get("overrides_controls") is not False:
        err("not authority-safe (overrides_controls must be false)")
    dno = set(d.get("does_not_override") or [])
    if not PROTECTED.issubset(dno):
        err("does_not_override missing %s" % sorted(PROTECTED - dno))
    for e in pev.profile_authority_escalations(d):
        err("authority escalation — %s" % e)
    priv = sorted(set(_scan_private(d)))
    if priv:
        err("carries private field name(s)/path(s): %s" % priv)
    over = sorted(set(_keys_hit(d, FORBIDDEN_OVERCLAIM)))
    if over:
        err("carries conformance/legal-overclaim field(s) %s — a profile prepares evidence and decides no "
            "conformance or legal-applicability question" % over)
    selfact = sorted(set(_keys_hit(d, FORBIDDEN_SELF_ACTIVATION)))
    if selfact:
        err("carries self-activation field(s) %s — a profile may not activate or select itself; activation "
            "is an external human decision (activation_decision_ref)" % selfact)

    # --- selected + forward technical targets (distinct; a forward target is advisory only) ---
    stt = d.get("selected_technical_target")
    if stt not in GOVERNED_TARGETS:
        err("selected_technical_target %r is not a governed target %s" % (stt, list(GOVERNED_TARGETS)))
    ft = d.get("forward_targets")
    if not isinstance(ft, list):
        err("forward_targets must be a list (may be empty)")
        ft = []
    for f in ft:
        if not isinstance(f, dict):
            err("forward_targets entry is not a mapping")
            continue
        if f.get("target") not in GOVERNED_TARGETS:
            err("forward target %r is not a governed target" % f.get("target"))
        if f.get("target") == stt:
            err("forward target %r duplicates the selected technical target" % f.get("target"))
        if f.get("posture") != "advisory":
            err("forward target %r must be advisory (a forward target is never the required baseline)"
                % f.get("target"))

    # --- inherited controls: must defer to the accessibility + boundary controls ---
    inh = list(d.get("inherited_controls") or [])
    for c in REQUIRED_INHERITED:
        if c not in inh:
            err("inherited_controls must include %s (the profile defers to it)" % c)

    # --- OFFLINE source-register pin: a repo-relative PATH, never a live URL ---
    sr = d.get("source_register_ref")
    if not str(sr or "").strip():
        err("source_register_ref is required (the OFFLINE source register this profile pins)")
    else:
        p = _tracked_path_problem(sr, "source_register_ref")
        if p:
            err(p)

    # --- the human-reserved conformance ceiling ---
    conf = d.get("conformance")
    if not isinstance(conf, dict):
        err("conformance block is required and must be a mapping")
        conf = {}
    if conf.get("verdict_authority") != CONFORMANCE_AUTHORITY:
        err("conformance.verdict_authority must be %s (the human-reserved verdict lives there) — found %r"
            % (CONFORMANCE_AUTHORITY, conf.get("verdict_authority")))
    if conf.get("claim_ceiling") != CONFORMANCE_CEILING:
        err("conformance.claim_ceiling must be %s (an operation using this profile may never advance the "
            "conformance decision) — found %r" % (CONFORMANCE_CEILING, conf.get("claim_ceiling")))
    if conf.get("human_review_required") is not True:
        err("conformance.human_review_required must be true")
    if conf.get("assistive_technology_review_required") is not True:
        err("conformance.assistive_technology_review_required must be true (the verdict needs BOTH reviews)")

    # --- the CLOSED source-level check set: three independent axes; automation never satisfies assisted ---
    checks = d.get("checks")
    if not isinstance(checks, list) or not checks:
        err("checks must be a non-empty list")
        checks = []
    seen = []
    for c in checks:
        if not isinstance(c, dict):
            err("checks entry is not a mapping")
            continue
        cid = c.get("check_id")
        if cid not in GOVERNED_CHECK_IDS:
            err("check_id %r is not in the closed governed set %s (a ninth check is a wider claim)"
                % (cid, list(GOVERNED_CHECK_IDS)))
            continue
        seen.append(cid)
        for f in CHECK_FIELDS:
            if not str(c.get(f) or "").strip():
                err("check %s has no %s" % (cid, f))
        if c.get("posture") not in POSTURES:
            err("check %s posture must be one of %s (found %r)" % (cid, list(POSTURES), c.get("posture")))
        if c.get("evidence_class") not in EVIDENCE_CLASSES:
            err("check %s evidence_class must be one of %s (found %r)"
                % (cid, list(EVIDENCE_CLASSES), c.get("evidence_class")))
        if c.get("satisfied_by") not in SATISFIED_BY:
            err("check %s satisfied_by must be one of %s (found %r)"
                % (cid, list(SATISFIED_BY), c.get("satisfied_by")))
        # SATISFACTION rule (model §5; independent of posture): automation satisfies ONLY an `automated`
        # check. An assisted/advisory review is satisfied by a human whether required or advisory —
        # automation never satisfies it, it only prepares evidence.
        ec, sb = c.get("evidence_class"), c.get("satisfied_by")
        if ec == "automated" and sb != "automation":
            err("check %s is evidence_class automated but satisfied_by %r — an automated check is satisfied "
                "by automation" % (cid, sb))
        if ec in ("assisted", "advisory") and sb != "human":
            err("check %s is evidence_class %r but satisfied_by %r — automation may NEVER satisfy an %s "
                "review (whatever its posture); it is satisfied by a human" % (cid, ec, sb, ec))
        # the boundary-safety check is a deterministic boundary guard: automated + satisfied by automation
        if cid == "boundary_safety" and ec != "automated":
            err("check boundary_safety must be evidence_class automated (it is a deterministic boundary guard)")
    dup = sorted({x for x in seen if seen.count(x) > 1})
    if dup:
        err("duplicate check_id(s): %s" % dup)
    missing = [x for x in GOVERNED_CHECK_IDS if x not in seen]
    if missing:
        err("checks is missing governed member(s) %s — the source-level set is CLOSED and complete" % missing)

    # --- excluded checks (optional): each routes to the human-reserved rendered review ---
    for e in (d.get("excluded_checks") or []):
        if not isinstance(e, dict):
            err("excluded_checks entry is not a mapping")
            continue
        if not str(e.get("check_id") or "").strip():
            err("an excluded_checks entry has no check_id")
        if not str(e.get("reason") or "").strip():
            err("excluded check %s has no reason" % e.get("check_id"))
        if e.get("routed_to") != CONFORMANCE_AUTHORITY:
            err("excluded check %s must route_to %s (the human-reserved rendered review)"
                % (e.get("check_id"), CONFORMANCE_AUTHORITY))

    return errs


def _profiles():
    out = []
    for p in sorted(glob.glob(os.path.join(ROOT, "template_profiles", "**", "*.yml"), recursive=True)):
        try:
            d = yaml.safe_load(open(p, encoding="utf-8"))
        except yaml.YAMLError:
            continue
        if isinstance(d, dict) and d.get("template_kind") == TEMPLATE_KIND:
            out.append(p)
    return out


def self_test():
    errs = []
    canon = _profiles()
    if not canon:
        errs.append("self-test found no canonical artifact-accessibility profiles")
    for p in canon:
        e = validate(p)
        if e:
            errs.append("clean artifact-accessibility profile rejected: %s" % e)
    bad = sorted(glob.glob(os.path.join(ROOT, "examples", "artifact_accessibility_profile_fixtures", "*.bad.yml")))
    if not bad:
        errs.append("self-test found no artifact-accessibility-profile bad fixtures")
    for p in bad:
        if not validate(p):
            errs.append("bad artifact-accessibility-profile fixture %s was NOT rejected" % os.path.basename(p))
    return errs


def main(argv):
    import argparse
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--profile")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args(argv)
    errs = []
    if a.self_test:
        errs += self_test()
    elif a.profile:
        errs += validate(a.profile)
    else:
        for p in _profiles():
            errs += validate(p)
    print("check:artifact_accessibility_profile")
    for e in errs:
        print("  ERROR:", e)
    print("RESULT: %d ERROR" % len(errs))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
