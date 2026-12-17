#!/usr/bin/env python3
"""check:course_family_page_profile — read-only STRUCTURAL + AUTHORITY-SAFETY check of a course-family
page-anatomy profile (`template_kind: course_family_page_anatomy`).

A course-family profile packages a title policy, semantic structural roles with their labels/aliases,
applicability, variants, advisory expectations, and permitted exceptions. It packages NO authority: no
write authorization, no correctness/accessibility certification, no release authority, no operating
authorization. This checker is the STATIC half of that guarantee (the runtime half is
`polish_profile_eval.profile_authority_escalations`, which shares this module's vocabulary so the two
cannot drift).

Evidence, not certification. Exit 0 = clean. Writes nothing. With no args it validates every course-family
profile under template_profiles/.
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

TEMPLATE_KIND = "course_family_page_anatomy"
PROTECTED = {"boundary", "release", "correctness", "source", "security"}
LIFECYCLES = ("proposed", "active", "deprecated")
LABEL_POLICIES = ("preferred_enforced", "aliases_equal")
ORDER_POLICIES = ("strict_relative", "advisory", "none")
EXCEPTION_SCOPES = ("variant", "course_wide", "page_specific")
PATTERN_POSTURES = ("advisory", "topic_dependent")
PATTERN_KINDS = ("callout_class", "internal_link", "code_block", "table", "figure", "front_matter_field")
RESERVED_VARIANT_IDS = ("default",)   # `default` is the applicability fallback KEY; a variant may not shadow it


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

    # --- identity / inheritance / lifecycle ---
    if not d.get("id"):
        err("missing id")
    if d.get("kind") != "template_profile":
        err("kind must be template_profile (found %r)" % d.get("kind"))
    if d.get("template_kind") != TEMPLATE_KIND:
        err("template_kind must be %s (found %r)" % (TEMPLATE_KIND, d.get("template_kind")))
    for f in ("version", "surface", "title", "intended_artifact_family", "selection_evidence"):
        if not str(d.get(f) or "").strip():
            err("missing %s" % f)
    if d.get("lifecycle") not in LIFECYCLES:
        err("lifecycle must be one of %s (found %r)" % (list(LIFECYCLES), d.get("lifecycle")))
    pv = d.get("provenance")
    if not (isinstance(pv, dict) and (pv.get("v3_native") or pv.get("v2_source"))):
        err("missing provenance (v2_source or v3_native)")
    if not isinstance(d.get("inherited_controls"), list) or not d.get("inherited_controls"):
        err("inherited_controls must be a non-empty list (a family profile defers to department controls)")

    # A course-family profile must NOT also carry the flat generic page_anatomy expectation — one record,
    # one consuming engine (otherwise it is ambiguous which checker owns it).
    for legacy in ("title_level", "required_sections"):
        if legacy in d:
            err("carries the generic page_anatomy field %r; a course-family profile expresses its expectations "
                "through title_policy + structural_roles" % legacy)

    # --- authority safety (static half; the runtime half is polish_profile_eval) ---
    if d.get("overrides_controls") is not False:
        err("not authority-safe (overrides_controls must be false)")
    dno = set(d.get("does_not_override") or [])
    if not PROTECTED.issubset(dno):
        err("does_not_override missing %s" % sorted(PROTECTED - dno))
    for e in pev.profile_authority_escalations(d):
        err("authority escalation — %s" % e)

    # --- boundary: a public page profile never carries private field names or private paths ---
    priv = sorted(set(_scan_private(d)))
    if priv:
        err("carries private field name(s)/path(s): %s" % priv)

    # --- title policy ---
    tp = d.get("title_policy")
    if not isinstance(tp, dict):
        err("title_policy is required and must be a mapping")
        tp = {}
    for field, allowed in pev.TITLE_POLICY_VALUES.items():
        if tp.get(field) not in allowed:
            err("title_policy.%s must be one of %s (found %r)" % (field, list(allowed), tp.get(field)))
    # a title expectation is blocking only when grounded — the profile must state its basis
    tab = tp.get("authority_basis") or {}
    if tab.get("kind") not in pev.AUTHORITY_BASIS_KINDS:
        err("title_policy.authority_basis.kind %r is not one of %s — a profile may not make its own title "
            "preference blocking" % (tab.get("kind"), list(pev.AUTHORITY_BASIS_KINDS)))
    elif tab["kind"] in ("inherited_control", "department_invariant"):
        if not tab.get("ref"):
            err("title_policy.authority_basis.kind=%s but names no control ref" % tab["kind"])
        elif tab["ref"] not in (d.get("inherited_controls") or []):
            err("title_policy.authority_basis names %r, which the profile does not list in inherited_controls"
                % tab["ref"])
    elif tab["kind"] == "human_profile_decision":
        # Same dead-end rule the roles are held to: a profile-only title requirement with no declared
        # scope anchor could never be grounded by any legitimate human decision.
        if not str(tp.get("expectation_group") or "").strip():
            err("title_policy declares a blocking expectation grounded in human_profile_decision but names "
                "no expectation_group — no independent human decision could ever ground it, so the "
                "requirement could never legitimately become blocking")
    if not str(tab.get("evidence") or "").strip():
        err("title_policy.authority_basis carries no evidence")

    # A profile may not record its own approval. Selection ("this profile applies to this course") and
    # posture ("these profile-only expectations are blocking") are INDEPENDENT human decisions recorded
    # outside the profile, bound to the course, the profile id, and the profile VERSION. A field the
    # approved thing writes about itself is not an independent authority, so these are refused outright
    # rather than merely audited. (pev.FORBIDDEN_PROFILE_FIELDS enforces the same thing at runtime.)
    for f in ("approved_by", "approval_ref", "human_approved", "profile_approved", "selected_for_course"):
        if f in d:
            err("carries %r — a profile may not approve or select itself. Profile selection and profile "
                "posture are separate human decisions recorded as %s, bound to the course, the profile id, "
                "and the profile version." % (f, pev.PROFILE_DECISION_SCHEMA))

    combos = tp.get("permitted_title_source_combinations")
    if combos is not None:
        if not isinstance(combos, list) or not all(isinstance(c, list) for c in combos):
            err("title_policy.permitted_title_source_combinations must be a list of lists")
        else:
            for c in combos:
                for src in c:
                    if src not in ("yaml_title", "markdown_h1"):
                        err("unknown title source %r in permitted_title_source_combinations" % src)

    # --- match policy ---
    mp = d.get("match_policy") or {}
    if mp.get("default_mode") and mp["default_mode"] not in pa.MATCH_MODES:
        err("match_policy.default_mode %r is not a governed match mode %s" % (mp["default_mode"], list(pa.MATCH_MODES)))
    for sep in (mp.get("prefix_separators") or []):
        if pa.normalize_separator(sep) not in pa.KNOWN_SEPARATORS:
            err("match_policy prefix separator %r normalizes to %r, which is not a governed separator %s"
                % (sep, pa.normalize_separator(sep), list(pa.KNOWN_SEPARATORS)))

    # --- variants ---
    variants = d.get("variants") or []
    if not isinstance(variants, list) or not variants:
        err("variants must be a non-empty list")
        variants = []
    vids, defaults = [], []
    trusted_fields = set(d.get("trusted_metadata_fields") or [])
    for v in variants:
        if not isinstance(v, dict):
            err("variant entry is not a mapping")
            continue
        vid = v.get("variant_id")
        if not vid:
            err("variant entry missing variant_id")
            continue
        if vid in RESERVED_VARIANT_IDS:
            err("variant_id %r is reserved (it would shadow the applicability fallback key)" % vid)
        vids.append(vid)
        if v.get("default"):
            defaults.append(vid)
        for rule in (v.get("selection_rules") or []):
            src = rule.get("source")
            if src not in pev.VARIANT_SOURCES:
                err("variant %s selection rule has ungoverned source %r (governed: %s)"
                    % (vid, src, list(pev.VARIANT_SOURCES)))
            elif src == "profile_declared_path_pattern" and not rule.get("pattern"):
                err("variant %s profile_declared_path_pattern rule carries no pattern" % vid)
            elif src == "artifact_metadata":
                if not rule.get("field"):
                    err("variant %s artifact_metadata rule carries no field" % vid)
                elif rule.get("field") not in trusted_fields:
                    err("variant %s reads metadata field %r that is not declared in trusted_metadata_fields "
                        "(page content may not steer variant selection)" % (vid, rule.get("field")))
    dup_v = sorted({x for x in vids if vids.count(x) > 1})
    if dup_v:
        err("duplicate variant_id(s): %s" % dup_v)
    if len(defaults) > 1:
        err("more than one variant declares default: %s" % defaults)
    uvb = d.get("unresolved_variant_behavior", "review_required")
    if uvb not in ("review_required", "default_variant"):
        err("unresolved_variant_behavior must be review_required or default_variant (found %r)" % uvb)

    # --- structural roles ---
    roles = d.get("structural_roles") or []
    if not isinstance(roles, list) or not roles:
        err("structural_roles must be a non-empty list")
        roles = []
    rids = []
    alias_owner = {}
    for r in roles:
        if not isinstance(r, dict):
            err("structural_roles entry is not a mapping")
            continue
        rid = r.get("role_id")
        if not rid:
            err("structural role missing role_id")
            continue
        rids.append(rid)
        if not str(r.get("preferred_label") or "").strip():
            err("role %s has no preferred_label" % rid)
        labels = list(r.get("accepted_labels") or [])
        if r.get("preferred_label") and r["preferred_label"] not in labels:
            labels.append(r["preferred_label"])
        if not labels and not (r.get("accepted_anchors") or []):
            err("role %s declares neither an accepted label nor an accepted anchor (it can never match)" % rid)
        lvl = r.get("expected_level")
        if lvl is not None and (not isinstance(lvl, int) or not 1 <= lvl <= 6):
            err("role %s expected_level must be an int 1-6 (found %r)" % (rid, lvl))
        mode = r.get("match_mode")
        if mode is not None and mode not in pa.MATCH_MODES:
            err("role %s match_mode %r is not governed %s" % (rid, mode, list(pa.MATCH_MODES)))
        lp = r.get("label_policy", "preferred_enforced")
        if lp not in LABEL_POLICIES:
            err("role %s label_policy must be one of %s (found %r)" % (rid, list(LABEL_POLICIES), lp))
        card = r.get("cardinality") or {}
        if card and not isinstance(card, dict):
            err("role %s cardinality must be a mapping {min, max}" % rid)
        else:
            for k in ("min", "max"):
                if k in card and card[k] is not None and not isinstance(card[k], int):
                    err("role %s cardinality.%s must be an int or null" % (rid, k))
        oi = r.get("order_index")
        if oi is not None and not isinstance(oi, int):
            err("role %s order_index must be an int" % rid)
        if not str(r.get("rationale") or "").strip():
            err("role %s has no rationale" % rid)
        if not str(r.get("evidence") or "").strip():
            err("role %s has no evidence basis" % rid)

        app = r.get("applicability")
        if not isinstance(app, dict) or not app:
            err("role %s applicability must be a mapping (at least {default: <mode>})" % rid)
            app = {}
        if "default" not in app:
            err("role %s applicability has no `default` fallback" % rid)
        for key, val in app.items():
            if val not in pev.APPLICABILITY:
                err("role %s applicability[%s]=%r is not a governed applicability mode %s"
                    % (rid, key, val, list(pev.APPLICABILITY)))
            if key != "default" and key not in vids:
                err("role %s applicability names unknown variant %r" % (rid, key))
        # a REQUIRED expectation must name a valid authority basis — a profile may not make itself blocking
        if "required" in [v for v in app.values()]:
            ab = r.get("authority_basis") or {}
            if ab.get("kind") not in pev.AUTHORITY_BASIS_KINDS:
                err("role %s declares `required` but its authority_basis.kind %r is not one of %s — a profile "
                    "may not elevate a preference into a blocking expectation on its own say-so"
                    % (rid, ab.get("kind"), list(pev.AUTHORITY_BASIS_KINDS)))
            elif ab["kind"] in ("inherited_control", "department_invariant"):
                if not ab.get("ref"):
                    err("role %s authority_basis.kind=%s but names no control ref" % (rid, ab["kind"]))
                elif ab["ref"] not in (d.get("inherited_controls") or []):
                    err("role %s authority_basis names %r, which the profile does not list in inherited_controls"
                        % (rid, ab["ref"]))
            elif ab["kind"] == "human_profile_decision":
                # A profile-only requirement is grounded only by an INDEPENDENT human decision, and such a
                # decision may name only a scope the profile declares. A role that offers no scope anchor
                # is therefore permanently un-groundable — it would advertise a `required` expectation that
                # no legitimate human decision could ever make blocking. Refuse the dead end.
                covered_by_decision = any(rid in (q.get("affects_roles") or [])
                                          for q in (d.get("unresolved_decisions") or []))
                if not str(r.get("expectation_group") or "").strip() and not covered_by_decision:
                    err("role %s declares `required` grounded in %s but names no expectation_group and is not "
                        "covered by any declared decision — no independent human decision could ever ground "
                        "it, so the requirement could never legitimately become blocking"
                        % (rid, ab["kind"]))
            if not str(ab.get("evidence") or "").strip():
                err("role %s authority_basis carries no evidence" % rid)

        # alias collision: one normalized label may not belong to two roles in the same profile
        for lab in labels:
            key = pa.normalize_label(lab)
            if key in alias_owner and alias_owner[key] != rid:
                err("alias collision: %r normalizes to %r for BOTH role %s and role %s (one label may not "
                    "map to two semantic roles)" % (lab, key, alias_owner[key], rid))
            else:
                alias_owner[key] = rid
        for anc in (r.get("accepted_anchors") or []):
            key = "anchor:" + str(anc)
            if key in alias_owner and alias_owner[key] != rid:
                err("anchor collision: %r is accepted by BOTH role %s and role %s" % (anc, alias_owner[key], rid))
            else:
                alias_owner[key] = rid
    dup_r = sorted({x for x in rids if rids.count(x) > 1})
    if dup_r:
        err("duplicate semantic role_id(s): %s" % dup_r)

    op = d.get("order_policy", "advisory")
    if op not in ORDER_POLICIES:
        err("order_policy must be one of %s (found %r)" % (list(ORDER_POLICIES), op))

    # --- optional patterns ---
    pids = []
    for p in (d.get("optional_patterns") or []):
        if not isinstance(p, dict):
            err("optional_patterns entry is not a mapping")
            continue
        pid = p.get("pattern_id")
        if not pid:
            err("optional pattern missing pattern_id")
            continue
        pids.append(pid)
        if p.get("kind") not in PATTERN_KINDS:
            err("pattern %s kind %r is not governed %s" % (pid, p.get("kind"), list(PATTERN_KINDS)))
        if p.get("posture", "advisory") not in PATTERN_POSTURES:
            err("pattern %s posture must be one of %s (an optional pattern may never be required)"
                % (pid, list(PATTERN_POSTURES)))
        for vv in (p.get("applies_to_variants") or []):
            if vv not in vids:
                err("pattern %s applies_to_variants names unknown variant %r" % (pid, vv))
        if not str(p.get("evidence") or "").strip():
            err("pattern %s has no evidence basis" % pid)
    dup_p = sorted({x for x in pids if pids.count(x) > 1})
    if dup_p:
        err("duplicate pattern_id(s): %s" % dup_p)

    # --- permitted exceptions ---
    eids = []
    for e in (d.get("permitted_exceptions") or []):
        if not isinstance(e, dict):
            err("permitted_exceptions entry is not a mapping")
            continue
        eid = e.get("exception_id")
        if not eid:
            err("permitted exception missing exception_id")
            continue
        eids.append(eid)
        scope = e.get("scope")
        if scope not in EXCEPTION_SCOPES:
            err("exception %s scope must be one of %s (found %r)" % (eid, list(EXCEPTION_SCOPES), scope))
        if scope == "variant" and e.get("variant") not in vids:
            err("exception %s is variant-scoped but names unknown variant %r" % (eid, e.get("variant")))
        if scope == "page_specific" and not (e.get("path_patterns") or []):
            err("exception %s is page-specific but names no path_patterns" % eid)
        for rr in (e.get("excuses_roles") or []):
            if rr not in rids:
                err("exception %s excuses unknown role %r" % (eid, rr))
        if not (e.get("excuses_roles") or e.get("allows_unmatched_headings")):
            err("exception %s excuses nothing (it would silently widen scope)" % eid)
        for f in ("rationale", "evidence"):
            if not str(e.get(f) or "").strip():
                err("exception %s has no %s" % (eid, f))
        if e.get("requires_human_confirmation") not in (True, False):
            err("exception %s must state requires_human_confirmation explicitly (true/false)" % eid)
        if e.get("inherited") not in (True, False):
            err("exception %s must state inherited explicitly (true/false)" % eid)
    dup_e = sorted({x for x in eids if eids.count(x) > 1})
    if dup_e:
        err("duplicate exception_id(s): %s" % dup_e)

    # --- unresolved human decisions ---
    dids = []
    for q in (d.get("unresolved_decisions") or []):
        if not isinstance(q, dict):
            err("unresolved_decisions entry is not a mapping")
            continue
        did = q.get("decision_id")
        if not did:
            err("unresolved decision missing decision_id")
            continue
        dids.append(did)
        for f in ("question", "recommended_option", "conservative_behavior"):
            if not str(q.get(f) or "").strip():
                err("decision %s has no %s" % (did, f))
        if q.get("conservative_behavior") not in pev.APPLICABILITY:
            err("decision %s conservative_behavior %r is not a governed applicability mode"
                % (did, q.get("conservative_behavior")))
        if q.get("conservative_behavior") == "required":
            err("decision %s declares a `required` conservative behavior — an UNRESOLVED decision may never "
                "be conservatively blocking" % did)
        opts = q.get("decision_options") or []
        if len(opts) < 2:
            err("decision %s offers fewer than two decision_options" % did)
        oids = []
        for o in opts:
            if not isinstance(o, dict) or not o.get("option_id"):
                err("decision %s has a malformed option" % did)
                continue
            oids.append(o["option_id"])
            for f in ("label", "consequence"):
                if not str(o.get(f) or "").strip():
                    err("decision %s option %s has no %s" % (did, o["option_id"], f))
        if q.get("recommended_option") and q["recommended_option"] not in oids:
            err("decision %s recommends unknown option %r" % (did, q["recommended_option"]))
        if q.get("human_answer") not in (None, "", False):
            err("decision %s carries a human_answer while still status=%r — an answer is recorded by the "
                "workbench as a human decision, never pre-baked into the profile" % (did, q.get("status")))
        if not (q.get("affects_roles") or q.get("affects_patterns")):
            err("decision %s affects nothing" % did)
        for rr in (q.get("affects_roles") or []):
            if rr not in rids:
                err("decision %s affects unknown role %r" % (did, rr))
        for pp in (q.get("affects_patterns") or []):
            if pp not in pids:
                err("decision %s affects unknown pattern %r" % (did, pp))
        if str(q.get("status") or "unresolved") not in ("unresolved", "answered"):
            err("decision %s status must be unresolved or answered (found %r)" % (did, q.get("status")))
    dup_d = sorted({x for x in dids if dids.count(x) > 1})
    if dup_d:
        err("duplicate decision_id(s): %s" % dup_d)

    # --- finding behaviour: severity only, within the engine ceiling; class is never profile-set ---
    for kind, spec in (d.get("finding_behavior") or {}).items():
        if kind not in pev.MISMATCH_KINDS:
            err("finding_behavior names unknown mismatch kind %r" % kind)
            continue
        if not isinstance(spec, dict):
            err("finding_behavior[%s] must be a mapping" % kind)
            continue
        extra = set(spec) - {"severity", "note"}
        if extra:
            err("finding_behavior[%s] may only tune `severity` (found %s) — the outcome class and the "
                "finding class are engine-owned" % (kind, sorted(extra)))
        sev = spec.get("severity")
        if sev is not None and sev not in pev.SEVERITIES:
            err("finding_behavior[%s].severity %r is not one of %s" % (kind, sev, list(pev.SEVERITIES)))
        elif sev is not None and pev.SEVERITY_RANK[sev] > pev.SEVERITY_RANK[pev.MISMATCH_KINDS[kind]["ceiling"]]:
            err("finding_behavior[%s].severity %r exceeds the engine ceiling %r"
                % (kind, sev, pev.MISMATCH_KINDS[kind]["ceiling"]))

    return errs


def _family_profiles():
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
    canon = _family_profiles()
    if not canon:
        errs.append("self-test found no canonical course-family page profiles")
    for p in canon:
        e = validate(p)
        if e:
            errs.append("clean course-family profile rejected: %s" % e)
    bad = sorted(glob.glob(os.path.join(ROOT, "examples", "course_family_profile_fixtures", "*.bad.yml")))
    if not bad:
        errs.append("self-test found no course-family-profile bad fixtures")
    for p in bad:
        if not validate(p):
            errs.append("bad course-family-profile fixture %s was NOT rejected" % os.path.basename(p))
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
        for p in _family_profiles():
            errs += validate(p)
    print("check:course_family_page_profile")
    for e in errs:
        print("  ERROR:", e)
    print("RESULT: %d ERROR" % len(errs))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
