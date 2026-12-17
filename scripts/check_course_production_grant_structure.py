#!/usr/bin/env python3
"""curriculum-agent-v3 — read-only STRUCTURAL check of a Course Production grant (AW-2). Evidence, not
certification. Exit 0 = clean. Writes nothing. BLOCKING: a malformed grant record gates the RUN it would
authorize (never release); whether the candidates are any good stays human-reserved.

Verifies the record shape of contract:course_production_grant: every required field present; authorized_by
(and decision_maker, and the charter confirmer) passes the repository's single human-authorship gate —
reused from AW-1 (`authoring_draft_grant.non_human_author`), never re-implemented; recorded_by never equals
authorized_by; charter_digest is a well-formed 64-hex canonical digest; every artifact family pins all
three composition slots at exact id AND exact version (no default family, per the ratified C_no_default
rule); units are enumerated and name declared families only; target_root is ONE root; prose_authority
states the model_drafted_under_grant claim with human review reserved; visual_production declares the
session_rendered / verify_and_stage split; run attributes are exactly author/authoring/public/draft,
single-use; the grants_no_authority block is complete with every value false; and the record carries no
self-reported spend claim. With no args it self-tests over examples/course_production_fixtures/.
"""
import glob
import os
import re
import sys

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# THE SINGLE AUTHORSHIP GATE, REUSED NOT RE-IMPLEMENTED. AW-1's `non_human_author` is already the union of
# the three vocabularies this repository has for "did a machine write this name?"
# (check_polish_external_operation_structure.non_human_authorizer + _authoring_runtime.AUTOMATION_MARKERS +
# check_ap_operation_grant.FABRICATION_SOURCES), matched by the word rule of scripts/_name_screen.py
# (CURR-AUTHORSHIP-NAME-SCREEN-V01-001) with the known limits its docstring states. Importing it keeps
# one gate; a fourth vocabulary would drift from the three it duplicates.
import authoring_draft_grant as _adg  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIXDIR = os.path.join(ROOT, "examples", "course_production_fixtures")
CHECK_KEY = "course_production_grant_structure"
SCHEMA = "course_production_grant"

# The one run this grant may describe. Identity checks, never ranges: a grant asking for anything else is
# refused by name rather than by a comparison that could quietly widen.
PURPOSE = "author"
LANE = "authoring"
TARGET_SURFACE = "public"
AUTHORIZATION = "draft"
DECISION_SOURCES = ("explicit_grant_file", "direct_human_approval")

REQUIRED_FIELDS = (
    "schema_type", "grant_id", "authorized_by", "decision_source", "issued_on",
    "course", "charter_ref", "charter_digest", "charter_confirmation",
    "artifact_families", "units", "target_root",
    "prose_authority", "visual_production",
    "purpose", "lane", "target_surface", "authorization",
    "single_use", "grants_no_authority",
)

# The ratification-record pinning shape: each slot is {profile: <exact id>, version: "<exact>"}, and the
# contract fixes which namespace each slot draws from. All three slots, every family, no default.
COMPOSITION_SLOTS = ("anatomy_profile", "control_profile", "site_layout")
SLOT_NAMESPACE = {"anatomy_profile": "template_profile:",
                  "control_profile": "control_profile:",
                  "site_layout": "template_profile:"}

NO_AUTHORITY_KEYS = ("apply_to_accepted_course", "promotion", "publication", "deployment",
                     "release_authority", "lms_write", "private_assessment_access")

# Fields whose PRESENCE on a grant record is the defect: the human's record is never edited to say it was
# used. Use is recorded in the hash-chained exercise ledger
# (_state/authoring_production/grant_exercises/<grant_id>.yml), and a self-reported spend claim collapses
# what was AUTHORIZED into what HAPPENED — the two facts the two files exist to keep apart.
SELF_SPEND_FIELDS = ("exercised", "exercised_on", "exercise", "exercise_state", "exercise_status",
                     "exercise_history", "events", "chain_head", "chain_sha256", "spent", "spent_on",
                     "used", "used_on", "uses_remaining", "remaining_uses", "write_started", "status")

# Capability claims AW-2 has no path to honour (the AW-1 refusal list, carried whole).
FORBIDDEN_CAPABILITY_FIELDS = ("may_apply", "may_promote", "may_publish", "may_deploy", "may_release",
                               "may_write_lms", "may_read_private_assessment_content", "reusable",
                               "authorization_ceiling_override")

_HEX64 = re.compile(r"^[0-9a-f]{64}$")
_SAFE_TOKEN = re.compile(r"^[A-Za-z0-9_.\-]+$")
_EXACT_VERSION = re.compile(r"^\d+(\.\d+)+$")


def _s(v):
    return str(v if v is not None else "").strip()


def _slot_problems(fid, slot_name, slot):
    """Everything wrong with one composition slot. The shape is the ratification record's own pinning."""
    if not isinstance(slot, dict):
        return ["family %s composition.%s is %r, not a {profile, version} pin — a slot is pinned "
                "explicitly at exact id and version; there is no default family and no default "
                "composition (C_no_default, ratified 2026-07-30)" % (fid, slot_name, slot)]
    errs = []
    ns = SLOT_NAMESPACE[slot_name]
    prof = slot.get("profile")
    if not isinstance(prof, str) or not prof.strip():
        errs.append("family %s composition.%s pins no profile id" % (fid, slot_name))
    elif not (prof.startswith(ns) and _SAFE_TOKEN.match(prof[len(ns):] or "")):
        errs.append("family %s composition.%s profile %r is not an exact %s<id>" % (fid, slot_name, prof, ns))
    ver = slot.get("version")
    if not isinstance(ver, str) or not ver.strip():
        errs.append("family %s composition.%s pins no exact version — the pin is a quoted string like "
                    "\"0.1.0\"; naming a profile without its version is naming, not binding, and a stale "
                    "grant is never silently re-pointed at what the world has become" % (fid, slot_name))
    elif not _EXACT_VERSION.match(ver.strip()):
        errs.append("family %s composition.%s version %r is not an exact dotted version — 'latest', a "
                    "range, or a wildcard would re-point the human's selection at whatever the world "
                    "becomes" % (fid, slot_name, ver))
    return errs


def validate_course_production_grant(d):
    """Every structural reason this record is not a well-formed Course Production grant. [] = well formed.

    Structure ONLY, never quality: it resolves no profile, opens no charter, measures no staging lineage,
    and reads no ledger — those are scripts/course_production_grant.py's to measure against the world.
    """
    if not isinstance(d, dict):
        return ["the grant is not a mapping"]
    errs = []
    if d.get("schema_type") != SCHEMA:
        errs.append("schema_type %r is not %r" % (d.get("schema_type"), SCHEMA))
    for f in REQUIRED_FIELDS:
        if d.get(f) in (None, "", [], {}):
            errs.append("the grant declares no %s" % f)

    gid = _s(d.get("grant_id"))
    if gid and not _SAFE_TOKEN.match(gid):
        errs.append("grant_id %r is not a safe token — it names the exercise-ledger file at "
                    "_state/authoring_production/grant_exercises/<grant_id>.yml" % d.get("grant_id"))

    # --- human authority (the shared gate union; policy attribution, not identity authentication) ----
    who = _s(d.get("authorized_by"))
    if who and _adg.non_human_author(who, gid):
        errs.append("authorized_by %r is not a named human. A grant records HUMAN authority; a harness, a "
                    "model, a runtime, a state file, a report or the operation itself may materialize a "
                    "record but may never be the one who decided." % (d.get("authorized_by"),))
    decider = d.get("decision_maker")
    if decider is not None and _adg.non_human_author(_s(decider), gid):
        errs.append("decision_maker %r is not a named human" % (decider,))
    if decider is not None and _s(decider) and _s(decider) != who:
        errs.append("decision_maker %r disagrees with authorized_by %r — one grant, one decider"
                    % (decider, d.get("authorized_by")))
    if d.get("decision_source") not in DECISION_SOURCES:
        errs.append("decision_source %r is not one of %s" % (d.get("decision_source"), list(DECISION_SOURCES)))
    recorded_by = d.get("recorded_by")
    if recorded_by is not None and _s(recorded_by) and _s(recorded_by) == who:
        errs.append("recorded_by equals authorized_by. The interface that WROTE the file and the human who "
                    "DECIDED are different roles, and collapsing them is how a machine-written record "
                    "acquires human provenance.")

    # --- charter binding: digest, not name ----------------------------------------------------------
    dig = d.get("charter_digest")
    if dig not in (None, "") and not (isinstance(dig, str) and _HEX64.match(dig.strip())):
        errs.append("charter_digest %r is not a 64-hex canonical digest — the grant binds the charter by "
                    "DIGEST over its content (polish_workbench.canonical_digest), and a malformed digest "
                    "binds nothing" % (dig,))
    cc = d.get("charter_confirmation")
    if cc not in (None, "", {}, []):
        if not isinstance(cc, dict):
            errs.append("charter_confirmation must be a mapping recording the human confirmation")
        else:
            if cc.get("value") != "human_confirmed":
                errs.append("charter_confirmation.value %r is not human_confirmed — a provisional or "
                            "unstated confirmation supports diagnosis only, never production"
                            % (cc.get("value"),))
            for rf in ("confirmation_ref", "source", "scope", "confirmed_by"):
                if not _s(cc.get(rf)):
                    errs.append("charter_confirmation.%s is required (a confirmation NAMES its record, "
                                "source, scope, and confirmer)" % rf)
            confirmer = _s(cc.get("confirmed_by"))
            if confirmer and _adg.non_human_author(confirmer, gid):
                errs.append("charter_confirmation.confirmed_by %r is not a named human"
                            % (cc.get("confirmed_by"),))

    # --- artifact families: from class structure, each pinned, no default ---------------------------
    declared = []
    fams = d.get("artifact_families")
    if fams == []:
        errs.append("artifact_families is empty — an empty family list authorizes NOTHING, and there is no "
                    "default family to fall back to (house_default_for_a_new_weekly_page = C_no_default, "
                    "ratified 2026-07-30; carried to the family level 2026-08-04)")
    elif fams not in (None, "") and not isinstance(fams, list):
        errs.append("artifact_families must be a list of family entries")
    for i, fam in enumerate(fams if isinstance(fams, list) else [], start=1):
        if not isinstance(fam, dict):
            errs.append("artifact_families entry %d is not a mapping" % i)
            continue
        fid = _s(fam.get("family_id")) or ("<entry %d>" % i)
        if not _s(fam.get("family_id")):
            errs.append("artifact_families entry %d names no family_id" % i)
        elif not _SAFE_TOKEN.match(fid):
            errs.append("family_id %r is not a safe token" % (fam.get("family_id"),))
        elif fid in declared:
            errs.append("family_id %s is declared twice" % fid)
        declared.append(fid)
        if not _s(fam.get("class_structure_basis")):
            errs.append("family %s records no class_structure_basis — a family exists because the course's "
                        "class structure has it, and the grant states why rather than guesses" % fid)
        comp = fam.get("composition")
        if not isinstance(comp, dict):
            errs.append("family %s pins no composition (%r) — page composition is determined by class "
                        "structure and pinned explicitly, all three slots at exact id and version; there "
                        "is no default family and no default composition (C_no_default, ratified "
                        "2026-07-30)" % (fid, comp))
        else:
            for slot_name in COMPOSITION_SLOTS:
                if slot_name not in comp:
                    errs.append("family %s composition is missing the %s slot — a family entry missing any "
                                "of the three slots is a refusal, never an inference" % (fid, slot_name))
                else:
                    errs.extend(_slot_problems(fid, slot_name, comp.get(slot_name)))
            for extra in comp:
                if extra not in COMPOSITION_SLOTS:
                    errs.append("family %s composition carries an unknown slot %r — the composition is "
                                "EXACTLY anatomy_profile, control_profile, site_layout" % (fid, extra))

    # --- units: enumerated, each naming declared families only --------------------------------------
    units = d.get("units")
    if units not in (None, "", []) and not isinstance(units, list):
        errs.append("units must be the enumerated week/unit list")
    seen_units = set()
    for i, unit in enumerate(units if isinstance(units, list) else [], start=1):
        if not isinstance(unit, dict):
            errs.append("units entry %d is not a mapping" % i)
            continue
        uid = _s(unit.get("unit_id")) or ("<entry %d>" % i)
        if not _s(unit.get("unit_id")):
            errs.append("units entry %d names no unit_id" % i)
        elif not _SAFE_TOKEN.match(uid):
            errs.append("unit_id %r is not a safe token" % (unit.get("unit_id"),))
        elif uid in seen_units:
            errs.append("unit %s is enumerated twice" % uid)
        seen_units.add(uid)
        unit_fams = unit.get("families")
        if not isinstance(unit_fams, list) or not unit_fams:
            errs.append("unit %s names no families — the subset is REQUIRED and explicit; omission is a "
                        "refusal, never 'all declared families'" % uid)
            continue
        for uf in unit_fams:
            if _s(uf) not in declared:
                errs.append("unit %s names family %r, which artifact_families does not declare — a family "
                            "named on a unit but absent from the declared families is a refusal" % (uid, uf))

    # --- one staging root (shape only; lineage, overlap, and junctions are the executable's) --------
    tr = d.get("target_root")
    if tr not in (None, "", [], {}):
        if not isinstance(tr, str):
            errs.append("target_root %r is not ONE staging root — a grant confines all output to a single "
                        "root, never a list of places" % (tr,))
        elif ".." in [seg for seg in tr.replace("\\", "/").split("/") if seg]:
            errs.append("target_root contains a traversal segment: %r" % (tr,))
    sp = d.get("staging_parent")
    if sp is not None and not _s(sp):
        errs.append("staging_parent is present but names nothing")

    # --- prose authority: model-drafted, honestly labelled ------------------------------------------
    pa = d.get("prose_authority")
    if pa not in (None, "", {}, []):
        if not isinstance(pa, dict):
            errs.append("prose_authority must be a mapping")
        else:
            if pa.get("model_drafted_under_grant") is not True:
                errs.append("prose_authority.model_drafted_under_grant is %r, not true — the grant states "
                            "the model-drafted claim explicitly, and produced-page provenance records "
                            "model_drafted_under_grant honestly; a grant that does not say so authorizes "
                            "no model-drafted prose" % (pa.get("model_drafted_under_grant"),))
            if pa.get("human_review_reserved") is not True:
                errs.append("prose_authority.human_review_reserved is %r, not true — correctness, "
                            "pedagogy, accessibility conformance, and release stay human-reserved, and "
                            "the grant says so on its face" % (pa.get("human_review_reserved"),))

    # --- visual production: rendered in-session, verified by the executor ---------------------------
    vp = d.get("visual_production")
    if vp not in (None, "", {}, []):
        if not isinstance(vp, dict):
            errs.append("visual_production must be a mapping")
        else:
            if vp.get("mode") != "session_rendered":
                errs.append("visual_production.mode %r is not session_rendered — figures are rendered in "
                            "the authoring session, outside the stdlib-only harness" % (vp.get("mode"),))
            if vp.get("executor_role") != "verify_and_stage":
                errs.append("visual_production.executor_role %r is not verify_and_stage — the executor "
                            "renders nothing; an asset is staged because it exists and hashes, not "
                            "because the session says it was made" % (vp.get("executor_role"),))

    # --- the operation this grant authorizes --------------------------------------------------------
    if d.get("purpose") != PURPOSE:
        errs.append("purpose %r is not %r — this grant authorizes Course Production drafting and nothing "
                    "else" % (d.get("purpose"), PURPOSE))
    if d.get("lane") != LANE:
        errs.append("lane %r is not %r" % (d.get("lane"), LANE))
    if d.get("target_surface") != TARGET_SURFACE:
        errs.append("target_surface %r is not %r — AW-2 is public-surface bounded"
                    % (d.get("target_surface"), TARGET_SURFACE))
    if d.get("authorization") != AUTHORIZATION:
        errs.append("authorization %r is not %r. This grant carries exactly one authorization and may "
                    "never raise it: apply, promotion, publication, deployment, release, and LMS write "
                    "are other authorities entirely and are not reachable from here."
                    % (d.get("authorization"), AUTHORIZATION))
    if d.get("single_use") is not True:
        errs.append("single_use is %r, not true. One human approval, one bounded production run; a "
                    "reusable production grant is a standing write authorization, which is not what this "
                    "seam is." % (d.get("single_use"),))

    # --- negative authority, complete and all false -------------------------------------------------
    gna = d.get("grants_no_authority")
    if gna not in (None, "", {}, []):
        if not isinstance(gna, dict):
            errs.append("grants_no_authority must be a mapping of the seven denials, each false")
        else:
            for k in NO_AUTHORITY_KEYS:
                if k not in gna:
                    errs.append("grants_no_authority omits %s — the negative space is part of what the "
                                "human signed, and an omitted denial is not a denial" % k)
                elif gna.get(k) is not False:
                    errs.append("grants_no_authority.%s is %r, not false — a grant asserting any of these "
                                "is malformed; there is no path from this record to apply, promotion, "
                                "publication, deployment, release, LMS write, or private assessment "
                                "access, and the four verbs stop at Prepare" % (k, gna.get(k)))
            for k, v in gna.items():
                if k not in NO_AUTHORITY_KEYS and v is not False:
                    errs.append("grants_no_authority carries %s: %r — every value in the negative-"
                                "authority block is false; a true value would be a grant of authority "
                                "smuggled into the block that exists to deny it" % (k, v))

    # --- revocation ---------------------------------------------------------------------------------
    if d.get("revoked") is True:
        rec = d.get("revocation") or {}
        if not _s(rec.get("revoked_by")) or not _s(rec.get("revoked_on")):
            errs.append("the grant is revoked but the revocation names no revoked_by/revoked_on")
    elif d.get("revoked") not in (None, False):
        errs.append("revoked %r is neither True nor False" % (d.get("revoked"),))

    # --- no self-reported spend, no capability claims -----------------------------------------------
    for f in SELF_SPEND_FIELDS:
        if f in d:
            errs.append("the grant record carries %r — a grant is NEVER edited to say it was used. Use is "
                        "recorded in the hash-chained exercise ledger "
                        "(_state/authoring_production/grant_exercises/<grant_id>.yml); a self-reported "
                        "spend claim collapses what was AUTHORIZED into what HAPPENED" % f)
    for f in FORBIDDEN_CAPABILITY_FIELDS:
        if d.get(f):
            errs.append("the grant asserts %s, which AW-2 has no path to honour and refuses rather than "
                        "silently ignores" % f)
    return errs


def _load(p):
    with open(p, encoding="utf-8") as f:
        return yaml.safe_load(f)


def self_test():
    errs = []
    fx = [p for p in sorted(glob.glob(os.path.join(FIXDIR, "*.yml")))
          if (_load(p) or {}).get("schema_type") == SCHEMA]
    if not fx:
        return ["self-test found no course_production_grant fixtures"]
    for p in fx:
        d = _load(p)
        found = validate_course_production_grant(d)
        b = os.path.basename(p)
        bad = CHECK_KEY in (d.get("bad_for") or [])
        want = d.get("expect_error_contains")
        if bad and not found:
            errs.append("bad fixture %s was NOT rejected" % b)
        if bad and want and not any(want in x for x in found):
            errs.append("bad fixture %s did not raise the expected error containing %r (errors=%s)"
                        % (b, want, found))
        if not bad and found:
            errs.append("clean fixture %s rejected: %s" % (b, found))
    return errs


def main(argv):
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--path")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args(argv)
    print("check:course_production_grant_structure (human-issued, single-use, composition-pinned; "
          "structure only)")
    errs = validate_course_production_grant(_load(a.path)) if a.path else self_test()
    for e in errs:
        print("  ERROR:", e)
    print("RESULT: %d ERROR" % len(errs))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
