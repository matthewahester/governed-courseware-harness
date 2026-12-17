#!/usr/bin/env python3
"""check:instructor_guide_control_selection — read-only STRUCTURAL + BINDING check of a recorded human
teaching/presentation selection (`contract:instructor_guide_control_selection`), per
docs/instructor-guide-model.md.

WHY THIS EXISTS. A decision record is harmless while it is staged and dangerous the moment it is signed: at
`selected: true` it ACTIVATES a profile and grounds that profile's required roles. The activation invariant
therefore says no decision record may become operative unless its structure and bindings are covered by a
canonical validator named in the suite's governance-obligation map. This is that validator, and the surface
it covers (`decisions/`) is now named in that map.

WHAT IT ENFORCES. The record shape and the governed vocabularies; that the decider is a named human and not
a model or a process; that a SIGNED record (`selected: true`) binds to a profile that actually exists, at the
EXACT version it was signed against, and whose lifecycle is `active` with a `selection_decision_ref` pointing
back at this record (a two-way binding, so neither side can claim activation alone); that every named control
is governed and in-set; that a meeting-scope control is never selected at term level; and that a selected
value which CONFLICTS with a sealed course document carries an explicit `conflicts_with` block naming the
source, what it records, and that the conflict is unresolved — because a signed selection that quietly
contradicts a sealed syllabus is exactly the failure the disclosure rule exists to prevent.

WHAT IT DOES NOT DO. It does not decide whether a teaching choice is good, does not certify pedagogy or
correctness, does not resolve a recorded conflict, and does not make a staged record operative. Evidence, not
certification. Exit 0 = clean. Writes nothing. With no args it validates every record under decisions/ whose
`schema_type` is `instructor_guide_control_selection`.
"""
import glob
import os
import sys

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from _boundary_terms import PRIVATE_FIELDS  # noqa: E402

SCHEMA_TYPE = "instructor_guide_control_selection"
DECISION_TYPES = ("instructor_guide_control_selection",)
DECISION_SOURCES = ("direct_human_response", "explicit_decision_file")
STATUSES = ("passed_by_human", "ready_for_human_review", "blocked", "deferred_with_reason")
REQUIRED_PER_DECISION = ("decision_id", "decision_type", "decision_maker", "decision_source", "date",
                         "status", "prepared_evidence", "profile_ref", "profile_version",
                         "course_identity", "selection")

TERM_CONTROLS = ("interaction_model", "class_time_stance", "fallback_depth", "site_role")
MEETING_CONTROLS = ("meeting_emphasis", "named_confusion", "scope_boundary")
TEACHING_CONTROLS = TERM_CONTROLS + MEETING_CONTROLS
PRESENTATION_CONTROLS = ("granularity", "audience", "output_extent", "role_set", "register_legend")

# Governed option sets for the enumerated controls. A free-text control (meeting_emphasis, output_extent,
# role_set) has no enumeration and is checked for substance instead.
OPTION_SETS = {
    "interaction_model": ("quiet_class_fallback", "discussion_led", "paired_work", "instructor_worked"),
    "class_time_stance": ("do_not_re_narrate_the_page", "narrate_the_page", "mixed_by_section"),
    "fallback_depth": ("none", "parallel_problem", "extra_practice_by_reference",
                       "embedded_example_plus_reference"),
    "site_role": ("shared_instructional_spine", "instructor_reference_only", "not_used"),
    "granularity": ("one_meeting", "one_week"),
    # `course_version_instructor` is the SECTION-NEUTRAL audience: any instructor teaching a course version,
    # holding no section. It is a third value rather than a relabelling, because the section-variable rule
    # turns on the difference (contract:instructor_guide_profile, governed_vocabularies.audience).
    "audience": ("self", "co_instructor", "course_version_instructor"),
    "register_legend": ("shown", "hidden"),
}

# A decision RECORDS a human choice. These field names would make it an authorization, a certification, or a
# self-executing instruction, none of which a decision record may be.
FORBIDDEN_FIELDS = ("write_authorization", "writable_scope", "authorized_preview_id", "grants_write",
                    "private_content_grant", "release_gate", "release_authority", "gate_status",
                    "auto_apply", "certifies", "certifies_correctness", "proof_id", "resolves_conflict",
                    "amends_syllabus", "supersedes_syllabus")
# A named human, not a machine and not a process. Mirrors the operation-grant fabrication guard.
NON_HUMAN_DECIDERS = ("state", "state_claim", "record", "records", "profile", "profiles", "prior_output",
                      "derived", "inferred", "automated", "automation", "self", "system", "agent", "bot",
                      "generated", "computed", "harness", "model", "assistant")


# The mandatory disclaimer block legitimately NAMES the authority keys in order to declare each one
# false — the same carve-out polish_profile_eval makes for a profile. It is exempted from the
# forbidden-field scan and checked on its own terms instead, so "I grant no write authorization" is
# never mistaken for granting one.
NO_AUTHORITY_BLOCK = "grants_no_authority"
REQUIRED_NO_AUTHORITY_KEYS = ("write_authorization", "correctness_certification",
                              "accessibility_certification", "release_authority",
                              "operating_authorization")


def _keys_hit(node, forbidden, path=""):
    hits = []
    if isinstance(node, dict):
        for k, v in node.items():
            if str(k) == NO_AUTHORITY_BLOCK:
                continue
            if str(k).lower() in forbidden:
                hits.append(path + str(k))
            hits += _keys_hit(v, forbidden, path + str(k) + ".")
    elif isinstance(node, list):
        for v in node:
            hits += _keys_hit(v, forbidden, path)
    return hits


def _no_authority_problems(e, tag):
    # The disclaimer block, when present, must declare every key exactly false.
    out = []
    gna = e.get(NO_AUTHORITY_BLOCK)
    if gna is None:
        return out
    if not isinstance(gna, dict):
        return ["%s %s must be a mapping" % (tag, NO_AUTHORITY_BLOCK)]
    for k in REQUIRED_NO_AUTHORITY_KEYS:
        if gna.get(k) is not False:
            out.append("%s %s.%s must be exactly false (found %r)"
                       % (tag, NO_AUTHORITY_BLOCK, k, gna.get(k)))
    return out


def _substantive(v, n=20):
    t = str(v or "").strip()
    return len(t) >= n and len(set(t.split())) >= 4 and not t.startswith("<")


def _load(path):
    try:
        return yaml.safe_load(open(path, encoding="utf-8")), None
    except yaml.YAMLError as e:
        return None, str(e).splitlines()[0]


def validate(path):
    b = os.path.basename(path)
    errs = []

    def err(msg):
        errs.append("%s: %s" % (b, msg))

    d, bad = _load(path)
    if bad:
        return ["%s: malformed YAML (%s)" % (b, bad)]
    if not isinstance(d, dict):
        return ["%s: record is not a mapping" % b]

    if d.get("schema_type") != SCHEMA_TYPE:
        err("schema_type must be %s (found %r)" % (SCHEMA_TYPE, d.get("schema_type")))
    decisions = d.get("decisions")
    if not isinstance(decisions, list) or not decisions:
        err("decisions must be a non-empty list")
        return errs

    for h in _keys_hit(d, FORBIDDEN_FIELDS):
        err("carries %r — a decision RECORDS a human choice; it confers no authorization, certifies nothing, "
            "and may not declare a conflict resolved or a sealed document amended" % h)
    for h in sorted({k for k in _keys_hit(d, PRIVATE_FIELDS)}):
        err("carries private assessment content field %r" % h)

    for i, e in enumerate(decisions):
        tag = "decision[%d]" % i
        if not isinstance(e, dict):
            err("%s is not a mapping" % tag)
            continue
        for f in REQUIRED_PER_DECISION:
            if e.get(f) in (None, "") or (isinstance(e.get(f), str) and not e.get(f).strip()):
                err("%s missing %s" % (tag, f))
        if e.get("decision_type") not in DECISION_TYPES:
            err("%s decision_type must be one of %s (found %r)"
                % (tag, list(DECISION_TYPES), e.get("decision_type")))
        if e.get("decision_source") not in DECISION_SOURCES:
            err("%s decision_source must be one of %s (found %r)"
                % (tag, list(DECISION_SOURCES), e.get("decision_source")))
        status = e.get("status")
        if status not in STATUSES:
            err("%s status must be one of %s (found %r)" % (tag, list(STATUSES), status))

        maker = str(e.get("decision_maker") or "").strip()
        if maker and maker.lower() in NON_HUMAN_DECIDERS:
            err("%s decision_maker %r is not a named human — a teaching selection is a professional judgment "
                "and a machine may not be recorded as having made one" % (tag, maker))
        for m in _no_authority_problems(e, tag):
            err(m)
        if not _substantive(e.get("prepared_evidence")):
            err("%s prepared_evidence is not substantive — a signature with no stated basis is a signature "
                "nobody can audit" % tag)

        sel = e.get("selection")
        if not isinstance(sel, dict):
            err("%s selection must be a mapping" % tag)
            continue
        selected = sel.get("selected")
        if selected not in (True, False):
            err("%s selection.selected must be exactly true or false (found %r)" % (tag, selected))

        # ---- the vocabularies, checked whether signed or staged --------------------------------------
        tc = sel.get("teaching_controls") or {}
        pc = sel.get("presentation_controls") or {}
        if not isinstance(tc, dict) or not isinstance(pc, dict):
            err("%s teaching_controls and presentation_controls must be mappings" % tag)
            continue
        for cid, body in list(tc.items()) + list(pc.items()):
            governed = TEACHING_CONTROLS if cid in tc else PRESENTATION_CONTROLS
            if cid not in governed:
                err("%s names control %r, which is outside the governed set %s — a selection may not invent "
                    "a control the profile does not declare" % (tag, cid, list(governed)))
                continue
            if not isinstance(body, dict) or "proposed_value" not in body:
                err("%s control %r carries no proposed_value" % (tag, cid))
                continue
            val = body.get("proposed_value")
            opts = OPTION_SETS.get(cid)
            if opts and str(val) not in opts:
                err("%s control %r has value %r, outside its governed option set %s"
                    % (tag, cid, val, list(opts)))
            if not _substantive(body.get("evidence_basis")):
                err("%s control %r has no substantive evidence_basis — every selected value states where it "
                    "came from, or it is a preference with no provenance" % (tag, cid))
            # A meeting-scope control may not be fixed at term level: doing so would carry one meeting's
            # choice into every other meeting, which is the harness inventing a teaching decision.
            if cid in MEETING_CONTROLS:
                err("%s selects meeting-scope control %r at term level — meeting controls are optional, "
                    "meeting-specific, and NON-INHERITING; a term-level value would be carried into meetings "
                    "it was never chosen for" % (tag, cid))
            # A value that contradicts a sealed course document must disclose the contradiction.
            cw = body.get("conflicts_with")
            if cw is not None:
                if not isinstance(cw, dict):
                    err("%s control %r conflicts_with must be a mapping" % (tag, cid))
                else:
                    for f in ("source", "what_the_source_records", "status"):
                        if not str(cw.get(f) or "").strip():
                            err("%s control %r conflicts_with missing %s" % (tag, cid, f))
                    if cw.get("status") != "unresolved":
                        err("%s control %r declares conflicts_with status %r — this record may only RECORD a "
                            "conflict, never resolve one; resolution is a human act elsewhere"
                            % (tag, cid, cw.get("status")))

        for u in (e.get("unselected_controls") or []):
            if not isinstance(u, dict) or u.get("control_id") not in TEACHING_CONTROLS:
                err("%s unselected_controls entry names no governed control_id" % tag)
            elif not _substantive(u.get("reason")):
                err("%s unselected control %r gives no substantive reason — silence is not the honest way to "
                    "leave a control open" % (tag, u.get("control_id")))

        # ---- the binding, enforced only when the record is SIGNED ------------------------------------
        if status == "passed_by_human" and selected is True:
            if not maker or maker.lower() in NON_HUMAN_DECIDERS:
                err("%s is signed but names no human decision_maker" % tag)
            ref, ver = e.get("profile_ref"), str(e.get("profile_version") or "")
            prof, prof_path = _find_profile(ref)
            if prof is None:
                err("%s is signed but profile_ref %r resolves to no canonical profile" % (tag, ref))
            else:
                if str(prof.get("version")) != ver:
                    err("%s is signed against profile version %r but the canonical profile is at %r — a "
                        "stale-version signature binds NOTHING, because the record was approved against a "
                        "document that has since moved" % (tag, ver, prof.get("version")))
                if prof.get("lifecycle") != "active":
                    err("%s is signed but profile %s is lifecycle %r — a signed selection and an inactive "
                        "profile is a half-completed activation" % (tag, ref, prof.get("lifecycle")))
                back = str(prof.get("selection_decision_ref") or "").replace("\\", "/")
                here = os.path.relpath(path, ROOT).replace("\\", "/")
                if back != here:
                    err("%s is signed but profile %s points its selection_decision_ref at %r, not at this "
                        "record (%r) — activation is a TWO-WAY binding and neither side may claim it alone"
                        % (tag, ref, back, here))
        elif selected is True:
            err("%s has selection.selected true but status %r — `selected: true` is what makes a record "
                "operative and it is legitimate only under status passed_by_human" % (tag, status))
    return errs


def _find_profile(ref):
    for p in sorted(glob.glob(os.path.join(ROOT, "template_profiles", "**", "*.yml"), recursive=True)):
        d, bad = _load(p)
        if bad or not isinstance(d, dict):
            continue
        if d.get("id") == ref:
            return d, p
    return None, None


def _records():
    out = []
    for p in sorted(glob.glob(os.path.join(ROOT, "decisions", "**", "*.yml"), recursive=True)):
        d, bad = _load(p)
        if bad or not isinstance(d, dict):
            continue
        if d.get("schema_type") == SCHEMA_TYPE:
            out.append(p)
    return out


def self_test():
    errs = []
    canon = _records()
    if not canon:
        errs.append("self-test found no instructor-guide control-selection records under decisions/")
    for p in canon:
        e = validate(p)
        if e:
            errs.append("clean control-selection record rejected: %s" % e)
    bad = sorted(glob.glob(os.path.join(ROOT, "examples", "instructor_guide_selection_fixtures", "*.bad.yml")))
    if not bad:
        errs.append("self-test found no control-selection bad fixtures")
    for p in bad:
        b = os.path.basename(p)
        found = validate(p)
        if not found:
            errs.append("bad control-selection fixture %s was NOT rejected" % b)
            continue
        d, _ = _load(p)
        want = str((d or {}).get("expect_error_contains") or "").strip()
        if not want:
            errs.append("bad fixture %s declares no expect_error_contains" % b)
        elif not any(want in x for x in found):
            errs.append("bad fixture %s was rejected for the wrong reason: expected %r; got %r"
                        % (b, want, found))
    return errs


def main(argv):
    import argparse
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--record")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args(argv)
    errs = []
    if a.self_test:
        errs += self_test()
    elif a.record:
        errs += validate(a.record)
    else:
        for p in _records():
            errs += validate(p)
    print("check:instructor_guide_control_selection")
    for e in errs:
        print("  ERROR:", e)
    print("RESULT: %d ERROR" % len(errs))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
