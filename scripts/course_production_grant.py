#!/usr/bin/env python3
"""course_production_grant — AW-2: the human-issued grant that makes ONE bounded Course Production run runnable.

WHAT GAP THIS CLOSES. AW-1 authorizes ONE weekly candidate against ONE resolved plan, and the Instructor
Guide path prepares ONE meeting record. Neither can produce a course: a course is many units, in the artifact
families its CLASS STRUCTURE actually has, against a charter a human confirmed. This module is the narrow
seam that a human — and only a human — uses to authorize exactly that: ONE confirmed charter, ONE pinned
composition per named family, ONE enumerated unit list, ONE bounded staging root, ONE use. It is the THIRD
bounded production path, decided by Matt Hester in-session on 2026-08-04 (decision_source:
explicit_decision_in_session), and like the other two it stops at Prepare: the four verbs stop at Prepare,
and nothing here revisits that ceiling.

WHAT IT IS NOT. It is not an authorization service. It has no role model, no scopes, no delegation, no
expiry policy engine, and no ladder of its own: the one authorization it carries is `draft`, which already
exists in the run grammar, and it may never raise it. It grants no write to any accepted course, no apply,
no promotion, no publication, no deployment, no release, no LMS write, and no read of private assessment
material. Holding one lets exactly one bounded course-production run happen, confined to one staging root,
and what that run produces are DRAFT CANDIDATES — never anything reported release-ready.

THE ONE RULE EVERYTHING ELSE SERVES: THE HARNESS MAY NEVER BE THE AUTHOR OF A GRANT.
This module deliberately exposes NO function that mints, issues, forges, upgrades, or self-signs a grant. It
can only LOAD one a human wrote, MEASURE it against a charter, a profile registry, a staging boundary, and a
ledger, and REFUSE. `validate_v3_course_production.py` asserts that absence by source inspection, in the
same style as `validate_v3_authoring_preview.py`, so the property is discharged rather than merely intended.

FOUR THINGS THAT ARE NOT EACH OTHER (the RP-1 sequence, carried to the course level):

    a CONFIRMED CHARTER is not an AUTHORIZATION  (confirming what a course IS grants no production)
    a SELECTION         is not an AUTHORIZATION  (the pinned compositions record decisions, not permission)
    an AUTHORIZATION    is not an EXECUTION      (a valid grant makes ONE run runnable; running it is separate)
    an EXECUTION        is not an ACCEPTANCE     (a produced draft is observed, never declared adequate)

CLASS STRUCTURE DECIDES COMPOSITION, AND THERE IS NO DEFAULT FAMILY. The grant NAMES the course's artifact
families — weekly notes for every course that has them, labs only if the course has labs — and pins, per
family, an explicit composition selection: anatomy profile, control profile, and site layout, each by EXACT
id AND exact version, the same two-way pinning the ratification record uses. The owner answered
`house_default_for_a_new_weekly_page` with option C (no default; every course records a selection) on
2026-07-30 and confirmed on 2026-08-04 that AW-2 carries the same rule at the family level: an empty family
list authorizes nothing, and an omission is a refusal, never an inference. Layout and theme stay swappable
via template profiles and are never hardcoded here.

WHERE AW-2 DELIBERATELY DIFFERS FROM AW-1, STATED RATHER THAN DISCOVERED. Under this grant the operating
assistant IS authorized to draft substantive pedagogical prose, and every produced page's provenance says so
honestly: the label is exactly `model_drafted_under_grant`, never laundered into human authorship and never
omitted. The permission is exactly as wide as the grant and no wider — mathematical and statistical
correctness, pedagogical adequacy, accessibility conformance, and release remain human-reserved. Visual
production is in scope and split along the harness boundary: figures are RENDERED in the authoring session
(outside the harness; the stdlib-only rule is not bent), and the executor only VERIFIES and STAGES what it
can measure.

BINDING, NOT NAMING. A grant that named its charter by id or path alone would still authorize a charter
whose content had been edited afterwards. Where the referent is a FILE the binding is by DIGEST over its
content (the charter, via the single canonical-digest primitive); where the referent is a PROFILE the
binding is by exact id AND exact version. Change any of them and the grant stops matching — fail closed,
never "close enough".

Evidence, not certification. A valid grant is evidence that a named human authorized one bounded
course-production run. It certifies no pedagogy, no correctness, no accessibility, and no readiness.
"""
import argparse
import contextlib
import io
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import yaml  # noqa: E402

import authoring_draft_grant as _adg  # noqa: E402  (AW-1: the shared authorship union and the ledger idiom)
import check_authoring_profile_ratification as _apr  # noqa: E402  (the profile index over the registry-known profiles)
import polish_workbench as wb  # noqa: E402  (the SINGLE canonical-digest primitive)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SCHEMA = "course_production_grant"
GRANT_VERSION = "0.1.0"

# The one authorization this grant may carry. Recorded as a constant so a grant asking for anything else is
# refused by identity rather than by a range check that could quietly widen.
AUTHORIZATION = "draft"
PURPOSE = "author"
LANE = "authoring"
PERMITTED_SURFACES = ("public",)

# How a human's decision reached the record. `explicit_grant_file` is the hand-authored audit path;
# `direct_human_approval` is reserved for an interface that materializes a record behind a plain-language
# approval. Both name a HUMAN as the decider; neither lets the recorder BE the decider.
DECISION_SOURCES = ("explicit_grant_file", "direct_human_approval")

# The charter's confirmation status this grant requires, and the confirmation block's own required naming.
# A provisional charter supports diagnosis only; contract:course_charter blocks large-scale production until
# a human confirms it, and this grant does not substitute for that confirmation — it RESTS on it.
CONFIRMATION_STATUS = "human_confirmed"
CONFIRMATION_FIELDS = ("confirmation_ref", "source", "scope")

# A family's composition has EXACTLY these three slots — the ratification record's own pinning shape — and
# each slot names a profile of the right KIND. `control_profile` selects behavior; the other two are
# template profiles, which is what keeps layout and theme swappable rather than hardcoded.
COMPOSITION_SLOTS = ("anatomy_profile", "control_profile", "site_layout")
SLOT_ID_PREFIX = {
    "anatomy_profile": "template_profile:",
    "control_profile": "control_profile:",
    "site_layout": "template_profile:",
}

# The prose-authority block this grant must carry, and the exact provenance label a produced page records.
# The label is a module constant so the executor cites THIS name rather than restating it: an honest claim
# that drifts in spelling stops being checkable.
PROSE_AUTHORITY = {"model_drafted_under_grant": True, "human_review_reserved": True}
PROVENANCE_LABEL = "model_drafted_under_grant"

# The visual-production split. The session renders; the executor verifies and stages. Anything else is
# either the harness rendering (which the stdlib-only rule forbids) or the harness trusting a claim it
# cannot measure (which the doctrine forbids).
VISUAL_MODE = "session_rendered"
VISUAL_EXECUTOR_ROLE = "verify_and_stage"

# The negative-authority block, required ON the grant record with every value exactly False, so the negative
# space is part of what the human signed rather than an inference from silence.
NO_AUTHORITY_KEYS = ("apply_to_accepted_course", "promotion", "publication", "deployment",
                     "release_authority", "lms_write", "private_assessment_access")

# =====================================================================================================
# THE EXERCISE LEDGER — the AW-1 idiom, carried whole
#
# Use is not a property of the filesystem's final state; it is a property of whether the authorized WRITE
# BOUNDARY was crossed, which is an event. The ledger records events, in order, hash-chained, and
# `write_started` is the boundary: once it is appended, no later event and no filesystem outcome can return
# the grant to unused. The event vocabulary, the terminal rules, and the chain-link computation are AW-1's
# own, aliased rather than re-implemented, so the two ledgers cannot drift apart in meaning.
# =====================================================================================================
E_RESERVED = _adg.E_RESERVED                    # the single use is claimed; nothing has been written
E_WRITE_STARTED = _adg.E_WRITE_STARTED          # THE BOUNDARY. Past this, the grant is spent, whatever follows.
E_SUCCEEDED = _adg.E_SUCCEEDED                  # the authorized write completed
E_FAILED = _adg.E_FAILED                        # the write boundary was crossed and the run did not complete
E_RELEASED = _adg.E_RELEASED                    # the run stopped BEFORE the boundary; the grant is still unused

EVENTS = _adg.EVENTS
TERMINAL_EVENTS = _adg.TERMINAL_EVENTS
POST_BOUNDARY_TERMINALS = _adg.POST_BOUNDARY_TERMINALS

# Exercise DISPOSITIONS — operation outcomes, deliberately NOT gate_status values and not a lifecycle.
NOT_EXERCISED = _adg.NOT_EXERCISED
EXERCISED_SUCCESSFULLY = _adg.EXERCISED_SUCCESSFULLY
EXERCISED_FAILED = _adg.EXERCISED_FAILED
INDETERMINATE = _adg.INDETERMINATE
UNUSED = _adg.UNUSED
RESERVED = _adg.RESERVED

EXERCISE_SCHEMA = "course_production_grant_exercise"
LEDGER_VERSION = "0.1.0"
LEDGER_DIRNAME = os.path.join("_state", "authoring_production", "grant_exercises")

# The union of every authorship gate this repository already has — Polish's `non_human_authorizer`, the
# Authoring runtime's AUTOMATION_MARKERS, and the AP grant-fabrication vocabulary. AW-1 built that union
# once (`authoring_draft_grant.non_human_author`, which matches by the shared word rule and states its limits);
# AW-2 aliases it rather than rebuilding it, so there is ONE implementation and the vocabularies cannot drift.
non_human_author = _adg.non_human_author

# SHA-256 of a file's raw bytes — used to record WHICH grant file a run read. AW-1's, unchanged.
file_digest = _adg.file_digest


_WHEN_FORMATS = ("%Y-%m-%d", "%Y-%m-%dT%H:%M:%S")


def _parse_when(value, label):
    """A struct_time for one unambiguous local timestamp, or a problem STRING. Two shapes only —
    `YYYY-MM-DD` or `YYYY-MM-DDTHH:MM:SS` — because an ambiguous date on an authorization lineage is
    an argument waiting to happen; anything else is refused, never guessed at."""
    text = str(value or "").strip()
    for fmt in _WHEN_FORMATS:
        try:
            return time.strptime(text, fmt)
        except ValueError:
            continue
    return ("%s %r is not an unambiguous timestamp (YYYY-MM-DD or YYYY-MM-DDTHH:MM:SS)"
            % (label, value))


class GrantError(Exception):
    """The grant could not be read, or is structurally not a grant."""


class GrantRefused(GrantError):
    """A well-formed grant does not authorize this charter, composition, unit list, world, or run."""


# =====================================================================================================
# THE CHARTER DIGEST — what "the charter as the human saw it" means
#
# The charter is the governing NARRATIVE of the course, and the grant binds it by digest over its content:
# a charter edited after confirmation stops matching, and the grant fails closed rather than authorizing
# material the human never saw. The digest covers the whole record and excludes only what the LOADER adds
# (its own path and byte digest): unlike a plan, a charter has no volatile counters to carve out, and a
# field left outside the digest would be a field an editor may change without the grant noticing.
# =====================================================================================================
CHARTER_SCHEMA = "course_charter"
CHARTER_DIGEST_EXCLUDED = ("_source_path", "_source_digest")

# A charter may evolve BEFORE grant issuance through an explicit, human-confirmed revision record
# (contract:course_charter_revision): base digest, effective digest, named human, confirmation. The
# grant then binds the EFFECTIVE charter, and the revision record is the recorded lineage between what
# was confirmed first and what the human confirmed instead. There is no interactive intake here and no
# automatic confirmation anywhere: a revision is a record of a human act, exactly like a grant.
CHARTER_REVISION_SCHEMA = "course_charter_revision"


def charter_digest(charter):
    """The immutable identity of ONE course charter, over its full governed content."""
    if not isinstance(charter, dict):
        raise GrantError("a charter digest was requested for something that is not a charter record")
    fields = {k: v for k, v in charter.items() if k not in CHARTER_DIGEST_EXCLUDED}
    return wb.canonical_digest(fields)


def load_charter(path):
    """Read one course charter record from disk. Reading it confirms nothing; confirmation is a human act."""
    if not os.path.isfile(path):
        raise GrantError("no charter record at %s. A grant rests on a charter; it does not conjure one." % path)
    with io.open(path, encoding="utf-8") as fh:
        record = yaml.safe_load(fh) or {}
    if not isinstance(record, dict):
        raise GrantError("the charter record at %s is not a YAML mapping" % path)
    if record.get("schema_type") != CHARTER_SCHEMA:
        raise GrantError("not a %s record: %s (schema_type=%r)"
                         % (CHARTER_SCHEMA, path, record.get("schema_type")))
    record = dict(record)
    record["_source_path"] = os.path.abspath(path).replace("\\", "/")
    record["_source_digest"] = file_digest(path)
    return record


def load_revision(path):
    """Read one charter revision record from disk. Reading it confirms nothing; confirming is human."""
    if not os.path.isfile(path):
        raise GrantError("no charter revision record at %s" % path)
    with io.open(path, encoding="utf-8") as fh:
        record = yaml.safe_load(fh) or {}
    if not isinstance(record, dict):
        raise GrantError("the charter revision record at %s is not a YAML mapping" % path)
    if record.get("schema_type") != CHARTER_REVISION_SCHEMA:
        raise GrantError("not a %s record: %s (schema_type=%r)"
                         % (CHARTER_REVISION_SCHEMA, path, record.get("schema_type")))
    record = dict(record)
    record["_source_path"] = os.path.abspath(path).replace("\\", "/")
    record["_source_digest"] = file_digest(path)
    return record


# =====================================================================================================
# loading — a grant is a FILE a human wrote, never a value a run assembled
# =====================================================================================================
def load(path):
    """Read one grant record from disk. There is deliberately no counterpart that WRITES one."""
    if not os.path.isfile(path):
        raise GrantError("no grant record at %s. A missing grant is not a weaker grant; it is none." % path)
    with io.open(path, encoding="utf-8") as fh:
        record = yaml.safe_load(fh) or {}
    if not isinstance(record, dict):
        raise GrantError("the grant record at %s is not a YAML mapping" % path)
    if record.get("schema_type") != SCHEMA:
        raise GrantError("not a %s record: %s (schema_type=%r)" % (SCHEMA, path, record.get("schema_type")))
    record = dict(record)
    record["_source_path"] = os.path.abspath(path).replace("\\", "/")
    record["_source_digest"] = file_digest(path)
    return record


# =====================================================================================================
# SHAPE — is this a grant at all, and did a human issue it?
# =====================================================================================================
REQUIRED_FIELDS = (
    "schema_type", "grant_id", "authorized_by", "decision_source", "issued_on",
    "course", "charter_ref", "charter_digest", "charter_confirmation",
    "artifact_families", "units", "target_root",
    "prose_authority", "visual_production",
    "purpose", "lane", "target_surface", "authorization",
    "single_use", "grants_no_authority",
)

# Fields a MACHINE legitimately derives at issuance (identities of things that already exist) versus fields
# only a HUMAN may supply. The separation is the point: a fixture may supply the machine-derived binding for
# a synthetic world built moments earlier, and may never supply the authority.
HUMAN_AUTHORITY_FIELDS = ("authorized_by", "decision_maker", "issued_on", "basis", "single_use",
                          "charter_confirmation")


def shape_problems(grant):
    """Everything structurally wrong with a grant, independent of any world. Empty list = well formed."""
    problems = []
    if not isinstance(grant, dict):
        return ["the grant is not a mapping"]
    for field in REQUIRED_FIELDS:
        value = grant.get(field)
        if value is None or (isinstance(value, str) and not value.strip()):
            problems.append("the grant declares no %s" % field)
    if grant.get("schema_type") not in (None, SCHEMA):
        problems.append("schema_type %r is not %r" % (grant.get("schema_type"), SCHEMA))

    gid = str(grant.get("grant_id") or "")

    # --- human authority ---------------------------------------------------------------------------
    who = str(grant.get("authorized_by") or "")
    if non_human_author(who, gid):
        problems.append(
            "authorized_by %r is not a named human. A grant records HUMAN authority; a harness, a model, a "
            "runtime, a state file, a report or the operation itself may materialize a record but may never "
            "be the one who decided (OPERATING_RULES.md section 5)." % (grant.get("authorized_by"),))
    decider = grant.get("decision_maker")
    if decider is not None and non_human_author(str(decider), gid):
        problems.append("decision_maker %r is not a named human" % (decider,))
    if decider is not None and str(decider).strip() and str(decider).strip() != who.strip():
        problems.append("decision_maker %r disagrees with authorized_by %r — one grant, one decider"
                        % (decider, grant.get("authorized_by")))
    source = grant.get("decision_source")
    if source not in DECISION_SOURCES:
        problems.append("decision_source %r is not one of %s" % (source, list(DECISION_SOURCES)))
    recorded_by = grant.get("recorded_by")
    if recorded_by is not None and str(recorded_by).strip() and str(recorded_by).strip() == who.strip():
        problems.append(
            "recorded_by equals authorized_by. The interface that WROTE the file and the human who DECIDED "
            "are different roles, and collapsing them is how a machine-written record acquires human "
            "provenance.")

    # --- the operation this grant authorizes -------------------------------------------------------
    if grant.get("purpose") != PURPOSE:
        problems.append("purpose %r is not %r — this grant authorizes bounded Course Production and nothing "
                        "else" % (grant.get("purpose"), PURPOSE))
    if grant.get("lane") != LANE:
        problems.append("lane %r is not %r" % (grant.get("lane"), LANE))
    if grant.get("target_surface") not in PERMITTED_SURFACES:
        problems.append("target_surface %r is not one of %s — AW-2 is public-surface bounded"
                        % (grant.get("target_surface"), list(PERMITTED_SURFACES)))
    if grant.get("authorization") != AUTHORIZATION:
        problems.append(
            "authorization %r is not %r. This grant carries exactly one authorization and may never raise "
            "it: `produce_private`, `promote_public` and release are other authorities entirely and are not "
            "reachable from here." % (grant.get("authorization"), AUTHORIZATION))

    # --- single use --------------------------------------------------------------------------------
    if grant.get("single_use") is not True:
        problems.append(
            "single_use is %r, not True. AW-2 issues one bounded course-production run per grant; a "
            "reusable production grant is a standing write authorization, which is not what this seam is."
            % (grant.get("single_use"),))

    # --- the charter confirmation the grant RESTS on -----------------------------------------------
    conf = grant.get("charter_confirmation")
    if conf is not None and not isinstance(conf, dict):
        problems.append("charter_confirmation is not a mapping")
    elif isinstance(conf, dict):
        if str(conf.get("value") or "").strip() != CONFIRMATION_STATUS:
            problems.append(
                "charter_confirmation.value %r is not %r. A provisional charter supports diagnosis only; "
                "this grant does not substitute for the human confirmation it rests on."
                % (conf.get("value"), CONFIRMATION_STATUS))
        for field in CONFIRMATION_FIELDS:
            if not str(conf.get(field) or "").strip():
                problems.append("charter_confirmation names no %s — a confirmation nobody can trace to its "
                                "source, scope, and record is a status field, not a confirmation" % field)
        confirmer = conf.get("confirmed_by")
        if non_human_author(str(confirmer or ""), gid):
            problems.append("charter_confirmation.confirmed_by %r is not a named human — confirming a "
                            "charter is a human-reserved act" % (confirmer,))

    # --- artifact families: named from class structure, each with a fully pinned composition -------
    families = grant.get("artifact_families")
    declared_ids = []
    if families is not None and not isinstance(families, list):
        problems.append("artifact_families is not a list")
    elif isinstance(families, list) and not families:
        problems.append(
            "artifact_families is empty, and an empty family list authorizes NOTHING. There is no default "
            "family, by ratified decision (house_default_for_a_new_weekly_page = C_no_default, 2026-07-30, "
            "carried to the family level 2026-08-04): an omission is a refusal, never an inference.")
    elif isinstance(families, list):
        for index, family in enumerate(families, start=1):
            if not isinstance(family, dict):
                problems.append("artifact_families entry %d is not a mapping" % index)
                continue
            fid = str(family.get("family_id") or "").strip()
            if not fid:
                problems.append("artifact_families entry %d declares no family_id" % index)
            elif fid in declared_ids:
                problems.append("family_id %r is declared twice — one family, one entry, one composition" % fid)
            else:
                declared_ids.append(fid)
            if not str(family.get("class_structure_basis") or "").strip():
                problems.append(
                    "family %s carries no class_structure_basis. The family list comes from what the "
                    "course's CLASS STRUCTURE actually has, and a family with no stated basis is a guess "
                    "wearing a field name." % (fid or "entry %d" % index))
            comp = family.get("composition")
            if not isinstance(comp, dict):
                problems.append("family %s declares no composition mapping" % (fid or "entry %d" % index))
                continue
            for slot in COMPOSITION_SLOTS:
                pin = comp.get(slot)
                if not isinstance(pin, dict):
                    problems.append("family %s's composition is missing the %s slot — all three slots, "
                                    "exact ids AND versions; a partial pin is a refusal"
                                    % (fid or "entry %d" % index, slot))
                    continue
                pid = str(pin.get("profile") or "").strip()
                version = str(pin.get("version") or "").strip()
                if not pid:
                    problems.append("family %s's %s pins no profile id" % (fid or "entry %d" % index, slot))
                elif not pid.startswith(SLOT_ID_PREFIX[slot]):
                    problems.append("family %s's %s names %r, which is not a %s* id — the slot kinds are "
                                    "what keep layout and theme swappable rather than hardcoded"
                                    % (fid or "entry %d" % index, slot, pid, SLOT_ID_PREFIX[slot]))
                if not version:
                    problems.append("family %s's %s pins no exact version — a versionless pin would keep "
                                    "matching a profile whose content moved, which is naming, not binding"
                                    % (fid or "entry %d" % index, slot))
            for slot in sorted(set(comp) - set(COMPOSITION_SLOTS)):
                problems.append("family %s's composition carries an undeclared slot %r — EXACTLY three "
                                "slots, so an extra one is a claim nothing resolves"
                                % (fid or "entry %d" % index, slot))

    # --- units: enumerated, each naming its families explicitly -----------------------------------
    units = grant.get("units")
    if units is not None and not isinstance(units, list):
        problems.append("units is not a list")
    elif isinstance(units, list) and not units:
        problems.append("units is empty — every week or unit the run may touch is listed, and an empty "
                        "list authorizes no unit at all")
    elif isinstance(units, list):
        seen_units = set()
        for index, unit in enumerate(units, start=1):
            if not isinstance(unit, dict):
                problems.append("units entry %d is not a mapping" % index)
                continue
            uid = str(unit.get("unit_id") or "").strip()
            if not uid:
                problems.append("units entry %d declares no unit_id" % index)
            elif uid in seen_units:
                problems.append("unit_id %r is declared twice" % uid)
            seen_units.add(uid)
            unit_families = unit.get("families")
            if not isinstance(unit_families, list) or not unit_families:
                problems.append(
                    "unit %s names no families. Each unit names its families explicitly rather than "
                    "inheriting \"all of them\" silently — explicit over convenient, for the same reason "
                    "there is no default family; an omission is a refusal, not \"all\"."
                    % (uid or "entry %d" % index))
                continue
            for name in unit_families:
                if str(name) not in declared_ids:
                    problems.append("unit %s names family %r, which artifact_families does not declare — a "
                                    "family named on a unit and absent from the declared list is a refusal"
                                    % (uid or "entry %d" % index, name))

    # --- prose authority: model-drafted, honestly labelled -----------------------------------------
    prose = grant.get("prose_authority")
    if prose is not None and not isinstance(prose, dict):
        problems.append("prose_authority is not a mapping")
    elif isinstance(prose, dict):
        for key, expected in sorted(PROSE_AUTHORITY.items()):
            if prose.get(key) is not expected:
                problems.append(
                    "prose_authority.%s is %r, not %r. The model-drafted permission and the human-review "
                    "reservation are ONE decision stated in two halves; a grant carrying either half alone "
                    "is not the decision Matt made (2026-08-04)." % (key, prose.get(key), expected))
        for key in sorted(set(prose) - set(PROSE_AUTHORITY)):
            if prose.get(key):
                problems.append("prose_authority asserts %r, which this grant has no path to honour and "
                                "refuses rather than silently ignores" % key)

    # --- visual production: rendered in-session, verified by the executor --------------------------
    visual = grant.get("visual_production")
    if visual is not None and not isinstance(visual, dict):
        problems.append("visual_production is not a mapping")
    elif isinstance(visual, dict):
        if visual.get("mode") != VISUAL_MODE:
            problems.append(
                "visual_production.mode %r is not %r — figures are rendered in the authoring session, "
                "outside the harness; a grant claiming any other mode asks the stdlib-only executor to "
                "render, which it will never do" % (visual.get("mode"), VISUAL_MODE))
        if visual.get("executor_role") != VISUAL_EXECUTOR_ROLE:
            problems.append(
                "visual_production.executor_role %r is not %r — the executor verifies and stages what it "
                "can measure, and trusts no session claim it cannot"
                % (visual.get("executor_role"), VISUAL_EXECUTOR_ROLE))

    # --- negative authority, signed rather than inferred from silence ------------------------------
    negative = grant.get("grants_no_authority")
    if negative is not None and not isinstance(negative, dict):
        problems.append("grants_no_authority is not a mapping")
    elif isinstance(negative, dict):
        for key in NO_AUTHORITY_KEYS:
            if key not in negative:
                problems.append("grants_no_authority omits %s — the negative space is part of what the "
                                "human signed, and an absent denial is not a denial" % key)
            elif negative.get(key) is not False:
                problems.append(
                    "grants_no_authority.%s is %r, not False. There is no path from this record to that "
                    "authority — the four verbs stop at Prepare — so a grant asserting it is malformed and "
                    "refused rather than partially honoured." % (key, negative.get(key)))
        for key in sorted(set(negative) - set(NO_AUTHORITY_KEYS)):
            if negative.get(key):
                problems.append("grants_no_authority asserts %r as true, which reads as an authority claim "
                                "hiding inside the denial block" % key)

    # --- revocation --------------------------------------------------------------------------------
    if grant.get("revoked") is True:
        rec = grant.get("revocation") or {}
        if not str(rec.get("revoked_by") or "").strip() or not str(rec.get("revoked_on") or "").strip():
            problems.append("the grant is revoked but the revocation names no revoked_by/revoked_on")
    elif grant.get("revoked") not in (None, False):
        problems.append("revoked %r is neither True nor False" % (grant.get("revoked"),))

    # --- staging boundary shape --------------------------------------------------------------------
    if str(grant.get("target_root") or "").strip():
        try:
            _resolve_target_root(grant)
        except GrantError as e:
            problems.append(str(e))

    # --- nothing here may claim a capability AW-2 does not have ------------------------------------
    for forbidden in ("may_apply", "may_promote", "may_publish", "may_deploy", "may_release",
                      "may_write_lms", "may_read_private_assessment_content", "reusable",
                      "authorization_ceiling_override"):
        if grant.get(forbidden):
            problems.append("the grant asserts %s, which AW-2 has no path to honour and refuses rather than "
                            "silently ignores" % forbidden)
    return problems


# =====================================================================================================
# THE STAGING BOUNDARY — where draft candidates may be written, measured rather than promised
#
# `target_root` carries the SAME staging semantics as the bounded execution request's target: one new root,
# disjoint from every governed tree, lineage-checked, resolved and then MEASURED. The vocabulary is the
# Authoring runtime's own, reused rather than restated. A production run that writes inside an accepted or
# public tree is not producing draft candidates; it is applying, and this grant grants no apply.
# =====================================================================================================
def _resolve_target_root(grant, preflight=True):
    """The ONE directory this grant permits output in, resolved and boundary-checked.

    Returns the absolute, real path. Raises rather than returning a fallback: a target root that cannot be
    established is not a reason to pick a safer-looking one, because the human authorized a place, not a
    policy.

    `preflight` gates the SUITABILITY checks — the unsafe-surface segment vocabulary and the
    inside-an-existing-public-course-tree markers. Those are questions about the world BEFORE the run may
    start, when the authorized root is required not to exist. Once the authorized run is staging, the root
    legitimately BECOMES a course tree: its own freshly written `_quarto.yml` is the run's output, not
    evidence that the human authorized the wrong place. Mid-run containment (`within_target_root`) therefore
    re-measures IDENTITY and LINEAGE on every write and does not re-ask the preflight question the run's own
    first staged record would answer wrongly — a false mid-run refusal there is not conservative, because it
    fires past the write boundary and spends the grant on a run its own output vetoed.
    """
    import _authoring_runtime as art  # imported here so the grant model stays importable on its own
    from pathlib import Path

    declared = str(grant.get("target_root") or "").strip()
    if not declared:
        raise GrantError("the grant declares no target_root")
    raw = declared.replace("\\", "/")
    if ".." in [p for p in raw.split("/") if p]:
        raise GrantError("target_root contains a traversal segment: %s" % declared)

    parent = str(grant.get("staging_parent") or "").strip()
    if parent:
        parent_abs = os.path.abspath(parent if os.path.isabs(parent) else os.path.join(ROOT, parent))
        target_abs = os.path.abspath(raw if os.path.isabs(raw) else os.path.join(ROOT, raw))
        try:
            Path(target_abs).relative_to(Path(parent_abs))
        except ValueError:
            raise GrantError("target_root %s is not inside the declared staging_parent %s"
                             % (declared, parent))
    target_abs = os.path.abspath(raw if os.path.isabs(raw) else os.path.join(ROOT, raw))

    # A symlink or junction ANYWHERE in the lineage can redirect a lexically-safe path elsewhere. The
    # existing ancestors are checked (a not-yet-created leaf cannot be a link), and the resolved real path
    # must still equal the lexical one.
    for anc in _adg._ancestors(target_abs):
        if os.path.exists(anc) and _adg._link_like(anc) and os.path.realpath(anc) != anc:
            raise GrantError(
                "target_root reaches its destination through a symlink/junction at %s. A redirected write "
                "root is refused: the human authorized a path, and a reparse point can make that path mean "
                "somewhere else." % anc)
    real = os.path.realpath(target_abs)
    if os.path.normcase(real) != os.path.normcase(target_abs):
        raise GrantError("target_root %s resolves to a different real path %s" % (target_abs, real))

    # The charter's home tree is the course's governing surface. The portfolio registry is deliberately
    # machine-independent (no local checkout paths), so THIS is the accepted-course surface a grant can
    # actually name — and the target root may not overlap it, in either direction.
    charter_ref = str(grant.get("charter_ref") or "").strip()
    if charter_ref:
        charter_abs = os.path.abspath(charter_ref if os.path.isabs(charter_ref)
                                      else os.path.join(ROOT, charter_ref))
        if os.path.isfile(charter_abs):
            course_tree = os.path.realpath(os.path.dirname(charter_abs))
            if art._paths_overlap(Path(real), Path(course_tree)):
                raise GrantError(
                    "target_root %s overlaps the charter's own tree %s. A production run that writes where "
                    "the governing records live is not staging draft candidates; the whole point of AW-2 is "
                    "that every governed surface is byte-identical afterwards." % (real, course_tree))

    if preflight:
        # Reuse the runtime's own unsafe-target vocabulary rather than inventing a second one.
        if art._unsafe_authoring_target(Path(real)):
            raise GrantError("target_root %s names a publication, render-output, LMS, or private-production "
                             "surface segment" % real)
        # The full EXISTING ancestry decides, whether or not the leaf or its immediate parent exists
        # yet: a target nested two levels below a public course tree is not made safe by the missing
        # directory in between. The scan itself reads only what exists, so calling it unconditionally
        # examines exactly the ancestors that are there to examine — and nothing else.
        markers = art._public_project_markers_in_lineage(Path(real))
        if markers:
            raise GrantError(
                "target_root %s sits inside a public course/site tree (%s). A candidate written there would "
                "mix staged draft output with an operational public surface." % (real, ", ".join(markers[:3])))
    return real


def target_root(grant):
    """The authorized target root, or a refusal that says why."""
    return _resolve_target_root(grant)


def within_target_root(grant, path):
    """True only if `path` is inside the authorized target root, after link resolution.

    Containment and lineage only (`preflight=False`): this is the per-write boundary question, asked while
    the authorized run is filling the root, so the root's own staged records must not read as a refusal.
    """
    from pathlib import Path
    root = _resolve_target_root(grant, preflight=False)
    target = os.path.abspath(path)
    for anc in _adg._ancestors(target):
        if os.path.exists(anc) and _adg._link_like(anc) and os.path.realpath(anc) != anc:
            return False
    try:
        Path(os.path.realpath(target)).relative_to(Path(root))
        return True
    except ValueError:
        return False


# =====================================================================================================
# MATCHING — does this grant authorize production against THIS world, right now?
# =====================================================================================================
def match_problems(grant, root=None):
    """Every reason this grant does not authorize a production run against the world. Empty list = it does.

    Deliberately re-derives rather than trusting: the charter is RE-READ from disk and re-digested, and
    every composition pin is re-resolved against the registry-known profiles. A grant issued against
    material that has since moved does not authorize the material it now points at.
    """
    problems = []
    if not isinstance(grant, dict):
        return ["the grant is not a grant record"]
    base = root or ROOT

    # (1) the charter — the ONE governing narrative, by content
    ref = str(grant.get("charter_ref") or "").strip()
    charter = None
    if not ref:
        problems.append("the grant names no charter_ref, so there is nothing to authorize production of")
    else:
        charter_path = ref if os.path.isabs(ref) else os.path.join(base, *ref.split("/"))
        try:
            charter = load_charter(charter_path)
        except GrantError as e:
            problems.append(str(e))
    if charter is not None:
        grant_course = str(grant.get("course") or "").strip()
        charter_course = str(charter.get("course") or "").strip()
        if grant_course != charter_course:
            problems.append("the grant names course %r; the charter at %s charters %r"
                            % (grant.get("course"), ref, charter.get("course")))
        bound = str(grant.get("charter_digest") or "")
        now = charter_digest(charter)
        if bound != now:
            problems.append(
                "CHARTER DRIFT: the charter digests to %s now and the grant was issued against %s. The "
                "human authorized production of the course as the charter described it. Re-read, "
                "re-confirm, and re-issue; a grant is never silently re-pointed."
                % (now[:12], bound[:12] or "<none>"))
        status = str(charter.get("human_confirmed_authority_status") or "").strip()
        if not status.lower().startswith(CONFIRMATION_STATUS):
            problems.append(
                "the charter's human_confirmed_authority_status is %r, not %s. A provisional charter "
                "supports diagnosis only; large-scale production stays blocked until a human confirms it, "
                "and a grant does not substitute for that confirmation." % (status or None, CONFIRMATION_STATUS))

    # (1b) the charter revision, when the grant names one: the recorded lineage from the base charter a
    # human confirmed first to the EFFECTIVE charter this grant binds. The effective digest is the
    # load-bearing bond; the base digest is lineage evidence and is verified whenever the base record is
    # still on disk. Nothing here confirms anything — every confirmation named was a human act already.
    rev_ref = str(grant.get("charter_revision_ref") or "").strip()
    if rev_ref:
        rev_path = rev_ref if os.path.isabs(rev_ref) else os.path.join(base, *rev_ref.split("/"))
        revision = None
        try:
            revision = load_revision(rev_path)
        except GrantError as e:
            problems.append(str(e))
        if revision is not None:
            gid = str(grant.get("grant_id") or "")
            # The contract's required fields are REQUIRED — enforced here, not merely documented.
            for field in ("revision_id", "revised_by", "revised_on", "rationale",
                          "base_charter_ref", "base_charter_digest",
                          "effective_charter_ref", "effective_charter_digest"):
                if not str(revision.get(field) or "").strip():
                    problems.append("the charter revision declares no %s — every field of "
                                    "contract:course_charter_revision is load-bearing, and a revision "
                                    "with a hole in its lineage is an assertion, not a record" % field)
            revised_on = _parse_when(str(revision.get("revised_on") or ""), "revision revised_on")
            issued_on = _parse_when(str(grant.get("issued_on") or ""), "grant issued_on")
            if isinstance(revised_on, str):
                problems.append(revised_on)
            if isinstance(issued_on, str):
                problems.append(issued_on)
            if not isinstance(revised_on, str) and not isinstance(issued_on, str):
                # The chronology claim is EXACT: the revision must DEMONSTRABLY precede issuance.
                # A strictly earlier calendar day proves it at any precision. On the same day, only a
                # pair of full timestamps with revised strictly earlier proves it — equal timestamps,
                # or same-day date-only values, leave the order unprovable, and an unprovable order on
                # an authorization lineage is refused, never presumed.
                r_text = str(revision.get("revised_on") or "").strip()
                i_text = str(grant.get("issued_on") or "").strip()
                r_day, i_day = tuple(revised_on)[:3], tuple(issued_on)[:3]
                if r_day > i_day:
                    problems.append(
                        "the charter revision is dated %s, AFTER the grant's issuance on %s. A charter "
                        "may evolve only BEFORE grant issuance; a later revision under an earlier grant "
                        "is a post-grant override wearing a lineage record, and it refuses."
                        % (r_text, i_text))
                elif r_day == i_day:
                    if "T" not in r_text or "T" not in i_text:
                        problems.append(
                            "the charter revision (%s) and the grant's issuance (%s) fall on the same "
                            "day without full timestamps on both, so the revision cannot be PROVEN to "
                            "precede issuance — and an unprovable order on an authorization lineage is "
                            "refused, never presumed. Record both as YYYY-MM-DDTHH:MM:SS, or date the "
                            "revision a strictly earlier day." % (r_text, i_text))
                    elif revised_on >= issued_on:
                        problems.append(
                            "the charter revision's timestamp %s does not strictly precede the grant's "
                            "issuance %s — an equal or later moment proves nothing about which record "
                            "the human confirmed first, and it refuses." % (r_text, i_text))
            reviser = str(revision.get("revised_by") or "")
            if non_human_author(reviser, gid):
                problems.append("the charter revision's revised_by %r is not a named human — revising "
                                "a charter is a human-reserved act" % (revision.get("revised_by"),))
            conf = revision.get("confirmation")
            if not isinstance(conf, dict):
                problems.append("the charter revision carries no confirmation mapping — a revision "
                                "nobody confirmed supports diagnosis only, never a grant")
            else:
                if str(conf.get("value") or "").strip() != CONFIRMATION_STATUS:
                    problems.append("the charter revision's confirmation.value %r is not %r"
                                    % (conf.get("value"), CONFIRMATION_STATUS))
                for field in CONFIRMATION_FIELDS:
                    if not str(conf.get(field) or "").strip():
                        problems.append("the charter revision's confirmation names no %s" % field)
                if non_human_author(str(conf.get("confirmed_by") or ""), gid):
                    problems.append("the charter revision's confirmation.confirmed_by %r is not a "
                                    "named human" % (conf.get("confirmed_by"),))
            eff_digest = str(revision.get("effective_charter_digest") or "").strip()
            if eff_digest != str(grant.get("charter_digest") or "").strip():
                problems.append(
                    "the grant binds charter digest %s and the named revision confirmed effective "
                    "digest %s. A grant issued over a revision binds the revision's EFFECTIVE charter, "
                    "exactly; anything else re-points the human's confirmation."
                    % (str(grant.get("charter_digest") or "<none>")[:12], (eff_digest or "<none>")[:12]))
            eff_ref = str(revision.get("effective_charter_ref") or "").strip()
            if eff_ref:  # absence already refused above; presence must RESOLVE to the grant's charter
                eff_abs = eff_ref if os.path.isabs(eff_ref) else os.path.join(base, *eff_ref.split("/"))
                grant_ref = str(grant.get("charter_ref") or "").strip()
                grant_abs = grant_ref if os.path.isabs(grant_ref) else os.path.join(base, *grant_ref.split("/"))
                if os.path.normcase(os.path.abspath(eff_abs)) != os.path.normcase(os.path.abspath(grant_abs)):
                    problems.append("the revision names effective charter %s and the grant binds %s — "
                                    "one revision, one effective charter, one grant" % (eff_ref, grant_ref))
            base_ref = str(revision.get("base_charter_ref") or "").strip()
            base_digest = str(revision.get("base_charter_digest") or "").strip()
            if not base_ref or not base_digest:
                problems.append("the charter revision records no base_charter_ref/base_charter_digest — "
                                "a revision with no recorded base is an assertion, not a lineage")
            else:
                base_abs = base_ref if os.path.isabs(base_ref) else os.path.join(base, *base_ref.split("/"))
                if os.path.isfile(base_abs):
                    try:
                        base_now = charter_digest(load_charter(base_abs))
                    except GrantError as e:
                        problems.append("the revision's base charter could not be re-read: %s" % e)
                    else:
                        if base_now != base_digest:
                            problems.append(
                                "REVISION LINEAGE DRIFT: the revision recorded base digest %s and the "
                                "base charter at %s digests to %s now. The lineage the human confirmed "
                                "no longer describes the records on disk; re-run the revision rather "
                                "than trusting a stale one." % (base_digest[:12], base_ref, base_now[:12]))
                # An absent base file is recorded circumstance, not drift: a superseded base may be
                # archived. The EFFECTIVE binding above is the load-bearing bond either way.

    # (2) the composition pins — every slot, exact id AND exact version, against the registry-known profiles
    index = _apr._profile_index(base)
    families = grant.get("artifact_families")
    if isinstance(families, list):
        for family in families:
            if not isinstance(family, dict):
                continue
            fid = str(family.get("family_id") or "?")
            comp = family.get("composition")
            if not isinstance(comp, dict):
                continue
            for slot in COMPOSITION_SLOTS:
                pin = comp.get(slot)
                if not isinstance(pin, dict):
                    continue
                pid = str(pin.get("profile") or "").strip()
                version = str(pin.get("version") or "").strip()
                if not pid or not version:
                    continue  # shape_problems already refused the partial pin
                known = index.get(pid)
                if known is None:
                    problems.append(
                        "family %s pins %s %r, which no profile record under control_profiles/ or "
                        "template_profiles/ carries. A pin that resolves to nothing authorizes nothing."
                        % (fid, slot, pid))
                elif str((known[1] or {}).get("version") or "") != version:
                    problems.append(
                        "family %s pins %s %s at version %s; the registry-known profile (%s) is at version "
                        "%r. A stale-version pin binds nothing: the human selected the profile as it was, "
                        "and re-pointing the selection at what it has become is not this module's call."
                        % (fid, slot, pid, version, known[0], (known[1] or {}).get("version")))

    # (3) revocation
    if grant.get("revoked") is True:
        rec = grant.get("revocation") or {}
        problems.append("the grant was REVOKED by %s on %s (%s)"
                        % (rec.get("revoked_by"), rec.get("revoked_on"),
                           rec.get("reason") or "no reason recorded"))
    return problems


# =====================================================================================================
# SINGLE USE — durable exercise evidence, kept OUTSIDE the human's record
# =====================================================================================================
def ledger_path(grant, root=None):
    base = root or ROOT
    gid = str(grant.get("grant_id") or "").strip()
    safe = "".join(c if (c.isalnum() or c in "-_.") else "_" for c in gid) or "unnamed"
    return os.path.join(base, LEDGER_DIRNAME, "%s.yml" % safe)


_CHAIN_SEED = "course_production_grant_exercise/0.1.0"
# The per-link computation is AW-1's own (`chain_sha256` covers every event field except itself, plus the
# previous link); only the SEED differs, so the two ledgers stay distinguishable while the chain's meaning
# cannot drift between them.
_chain_link = _adg._chain_link


LOCK_SUFFIX = ".lock"
WITNESS_SUFFIX = ".witness.yml"
WITNESS_SCHEMA = "course_production_boundary_witness"


@contextlib.contextmanager
def grant_lock(grant, root=None):
    """An exclusive LOCAL per-grant lock, held across the check/reserve/write/settle lifecycle.

    This serializes ORDINARY SINGLE-OPERATOR concurrency on one machine — two shells, a retried
    command, an editor task racing a terminal — and claims nothing more. Contention fails closed with
    the holder named; a stale lock is never auto-released, because a lock that can be stolen
    serializes nothing, and the cost of the conservative failure is one human deletion after reading
    what the lock file says. This is not a distributed lock, not a network service, and not a defense
    against an operator who deletes local state."""
    path = ledger_path(grant, root) + LOCK_SUFFIX
    os.makedirs(os.path.dirname(path), exist_ok=True)
    try:
        fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError:
        holder = ""
        with contextlib.suppress(OSError):
            with io.open(path, encoding="utf-8") as fh:
                holder = " ".join(fh.read(400).split())
        raise GrantRefused(
            "grant %s is locked by another invocation (%s%s). A contending, stale, or ambiguous lock "
            "fails closed and is never auto-released: a second run crossing the boundary on one "
            "approval is the exact event the lock exists to prevent. If the holding run is dead, a "
            "human inspects and removes the lock file."
            % (grant.get("grant_id"), path, ("; holder: %s" % holder) if holder else ""))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write("grant_id: %s\npid: %s\nacquired: %s\n"
                     % (grant.get("grant_id"), os.getpid(), time.strftime("%Y-%m-%dT%H:%M:%S")))
        yield path
    finally:
        # Only the invocation that CREATED the lock reaches this finally; removing our own lock is
        # the release. A crash before this line leaves the lock for a human — deliberately.
        with contextlib.suppress(OSError):
            os.unlink(path)


def _witness_path(grant, root=None):
    """PER-GRANT witness file. A single shared witness would be a record two concurrent DISTINCT grants
    race on — each holds only its own grant's lock, so neither lock protects the shared file, and a
    read-modify-replace can lose the other run's row. One witness per grant means the per-grant lock
    that already serializes the ledger serializes its witness too, and no run can delete or overwrite
    another run's witness state."""
    base = os.path.splitext(ledger_path(grant, root))[0]
    return base + WITNESS_SUFFIX


def _witness_state(grant, root=None):
    """(witnessed, problem) — whether the local companion witness records this grant's boundary.

    The witness exists to catch ONE narrow deletion: an individually removed exercise ledger. It is a
    second local file, so deleting ALL local state (ledgers and witness together) defeats it — that is
    the honest local claim ceiling, stated rather than papered over. An unreadable witness is
    ambiguous evidence and fails closed."""
    path = _witness_path(grant, root)
    if not os.path.isfile(path):
        return False, None
    try:
        with io.open(path, encoding="utf-8") as fh:
            record = yaml.safe_load(fh) or {}
    except Exception as exc:  # noqa: BLE001
        return True, "the boundary witness at %s could not be read (%s)" % (path, exc)
    if not isinstance(record, dict) or record.get("schema_type") != WITNESS_SCHEMA:
        return True, "the boundary witness at %s is not a %s record" % (path, WITNESS_SCHEMA)
    gid = str(grant.get("grant_id") or "")
    rows = record.get("rows")
    if not isinstance(rows, list):
        return True, "the boundary witness carries no rows list"
    for row in rows:
        if isinstance(row, dict) and str(row.get("grant_id") or "") == gid:
            return True, None
    return False, None


def _witness_boundary(grant, root, run_id, when):
    """Record the boundary crossing in the companion witness, atomically. Called AT the boundary,
    under the caller's grant lock, alongside the ledger's own write_started event."""
    path = _witness_path(grant, root)
    record = {"schema_type": WITNESS_SCHEMA, "rows": [],
              "meaning": ("one row per grant whose write boundary was crossed on this machine. The "
                          "witness detects deletion of an INDIVIDUAL exercise ledger; it does not "
                          "survive deletion of all local state, and claims nothing beyond the local "
                          "single-operator ceiling.")}
    if os.path.isfile(path):
        try:
            with io.open(path, encoding="utf-8") as fh:
                existing = yaml.safe_load(fh) or {}
        except yaml.YAMLError as exc:
            raise GrantRefused(
                "refusing to cross the write boundary: the boundary witness at %s is not parseable "
                "YAML (%s). The corrupted bytes are left exactly as found — never repaired, deleted, "
                "or overwritten." % (path, " ".join(str(exc).split())[:160]))
        if (not isinstance(existing, dict) or existing.get("schema_type") != WITNESS_SCHEMA
                or not isinstance(existing.get("rows"), list)):
            raise GrantRefused("refusing to extend an unreadable boundary witness at %s" % path)
        record = existing
    record["rows"] = list(record.get("rows") or [])
    record["rows"].append({"grant_id": grant.get("grant_id"), "run_id": run_id, "at": when})
    os.makedirs(os.path.dirname(path), exist_ok=True)
    # The temporary name carries the pid so two processes that somehow both reach here (they cannot,
    # under the per-grant lock, for the SAME grant; distinct grants use distinct files) still never
    # clobber each other's half-written temporary.
    tmp = "%s.tmp.%d" % (path, os.getpid())
    with io.open(tmp, "w", encoding="utf-8", newline="\n") as fh:
        yaml.safe_dump(record, fh, sort_keys=False, allow_unicode=True, width=110)
    os.replace(tmp, path)


def load_ledger(grant, root=None):
    path = ledger_path(grant, root)
    if not os.path.isfile(path):
        return path, {"schema_type": EXERCISE_SCHEMA, "ledger_version": LEDGER_VERSION,
                      "grant_id": grant.get("grant_id"), "events": []}
    try:
        with io.open(path, encoding="utf-8") as fh:
            record = yaml.safe_load(fh) or {}
    except yaml.YAMLError as exc:
        raise GrantError(
            "the exercise ledger at %s is not parseable YAML (%s). Corrupted evidence is reported and "
            "left byte-for-byte intact — never repaired, deleted, or overwritten — and an unreadable "
            "history is read as a spent grant." % (path, " ".join(str(exc).split())[:160]))
    if not isinstance(record, dict):
        raise GrantError("the exercise ledger at %s is not a mapping" % path)
    return path, record


def verify_ledger(record, grant=None):
    """Every way this history could have been edited rather than appended to. Empty list = intact.

    THE CLAIM IS 'APPEND-ONLY', SO THE CLAIM IS DISCHARGED. A file that merely happens to be written by
    append-only code is append-only until somebody opens it in an editor. The chain makes a rewrite,
    a deletion, a reordering, and a duplication all detectable from the file alone.
    """
    findings = []
    if record.get("schema_type") != EXERCISE_SCHEMA:
        findings.append("the ledger has schema_type %r, not %r" % (record.get("schema_type"), EXERCISE_SCHEMA))
    if grant is not None and str(record.get("grant_id") or "") != str(grant.get("grant_id") or ""):
        findings.append("the ledger names grant %r; this grant is %r"
                        % (record.get("grant_id"), grant.get("grant_id")))
    events = record.get("events")
    if events is None:
        findings.append("the ledger carries no `events` history — a status field is not an event history, "
                        "and calling a mutable field append-only is the claim this check exists to refuse")
        return findings
    if not isinstance(events, list):
        findings.append("the ledger's `events` is not a list")
        return findings

    previous = _CHAIN_SEED
    seen_seq = set()
    for index, event in enumerate(events, start=1):
        if not isinstance(event, dict):
            findings.append("event %d is not a mapping" % index)
            return findings
        seq = event.get("seq")
        if seq != index:
            findings.append(
                "event %d carries seq %r. The sequence is contiguous from 1, so a gap means an event was "
                "DELETED and a jump or repeat means the history was REORDERED or DUPLICATED." % (index, seq))
            return findings
        if seq in seen_seq:
            findings.append("event seq %r appears twice" % seq)
            return findings
        seen_seq.add(seq)
        name = event.get("event")
        if name not in EVENTS:
            findings.append("event %d names %r, which is not one of %s" % (index, name, list(EVENTS)))
            return findings
        expected = _chain_link(previous, event)
        if event.get("chain_sha256") != expected:
            findings.append(
                "event %d (%s) breaks the hash chain: recorded %s, recomputed %s. Its own fields, or an "
                "earlier event it is chained to, were REWRITTEN after the fact."
                % (index, name, str(event.get("chain_sha256"))[:12], expected[:12]))
            return findings
        previous = expected
    if record.get("chain_head") not in (None, previous):
        findings.append("the ledger's chain_head does not match its own events — the history was TRUNCATED")

    # Ordering rules, per run. These are what make the terminal interpretation monotonic.
    by_run = {}
    for event in events:
        by_run.setdefault(str(event.get("run_id")), []).append(event.get("event"))
    for run, names in by_run.items():
        if names.count(E_RESERVED) > 1:
            findings.append("run %s reserved the same single-use grant more than once" % run)
        if names and names[0] != E_RESERVED:
            findings.append("run %s has events before its reservation: %s" % (run, names[:3]))
        if names.count(E_WRITE_STARTED) > 1:
            findings.append("run %s crossed the write boundary more than once" % run)
        terminals = [n for n in names if n in TERMINAL_EVENTS]
        if len(terminals) > 1:
            findings.append("run %s recorded %d terminal events (%s); a run settles once"
                            % (run, len(terminals), terminals))
        if E_WRITE_STARTED in names and E_RELEASED in names:
            findings.append(
                "run %s recorded `released` AFTER crossing the write boundary. Release means the grant was "
                "never spent, and the boundary means it was — a rollback that restored the target root does "
                "not un-write the write. This is the rewrite the monotonic rule exists to refuse." % run)
        if E_RELEASED in names and names.index(E_RELEASED) < len(names) - 1:
            findings.append("run %s recorded events after releasing" % run)
    return findings


def exercise_state(grant, root=None):
    """What the durable history says about this grant's one permitted use. FAIL-CLOSED on any doubt.

    The human's grant record is NEVER edited to say "used". Rewriting the record of a decision to carry the
    consequence of that decision destroys the ability to tell what was authorized from what happened.

    The disposition is derived from EVENTS and is MONOTONIC at the write boundary:

        no events                                   -> not_exercised
        reserved, then released                     -> not_exercised   (the boundary was never crossed)
        reserved, unsettled                         -> reserved_unsettled  (fails closed)
        write_started reached, whatever follows     -> exercised_*     (never returns to unused)
        any integrity finding                       -> indeterminate   (fails closed)
    """
    try:
        path, record = load_ledger(grant, root)
    except GrantError as exc:
        return {"ledger": ledger_path(grant, root).replace("\\", "/"), "events": [],
                "integrity": [str(exc)], "state": INDETERMINATE,
                "note": ("the exercise ledger could not be read at all, so nothing can be concluded "
                         "from it; ambiguous evidence is read as a spent grant, and the corrupted "
                         "bytes are left exactly as found for the human to inspect")}
    events = [e for e in (record.get("events") or []) if isinstance(e, dict)]
    out = {"ledger": path.replace("\\", "/"), "events": events,
           "integrity": verify_ledger(record, grant)}
    if out["integrity"]:
        return dict(out, state=INDETERMINATE,
                    note=("the exercise history does not verify, so nothing can be concluded from it. An "
                          "unverifiable ledger is read as a spent grant, because the alternative is handing "
                          "out an approval on the strength of a record somebody may have edited."))
    names = [e.get("event") for e in events]
    witnessed, witness_problem = _witness_state(grant, root)
    if witness_problem:
        return dict(out, state=INDETERMINATE,
                    note=("the boundary witness is ambiguous and nothing can be concluded from it: %s. "
                          "Ambiguous local evidence is read as a spent grant." % witness_problem))
    if witnessed and E_WRITE_STARTED not in names:
        return dict(out, state=INDETERMINATE,
                    note=("the local boundary witness records that this grant crossed the write "
                          "boundary, and its exercise ledger does not — a missing, emptied, or "
                          "truncated individual ledger. It fails closed: the grant reads as spent. "
                          "(Deleting ALL local state, witness included, is beyond what local files "
                          "can detect — that is the honest local single-operator ceiling.)"))
    if not names:
        return dict(out, state=NOT_EXERCISED)

    # MONOTONIC. The boundary decides, and nothing after it can undo it.
    if E_WRITE_STARTED in names:
        if E_FAILED in names:
            return dict(out, state=EXERCISED_FAILED,
                        note="the authorized write began and the run did not complete; the grant is spent")
        if E_SUCCEEDED in names:
            return dict(out, state=EXERCISED_SUCCESSFULLY)
        return dict(out, state=EXERCISED_FAILED,
                    note=("the authorized write began and no terminal event followed — a crash, a kill, or a "
                          "power loss. Crossing the boundary spends the grant; an unsettled crossing is "
                          "read as a failed exercise, never as an unused grant."))

    open_runs = [str(e.get("run_id")) for e in events if e.get("event") == E_RESERVED]
    closed = {str(e.get("run_id")) for e in events if e.get("event") in TERMINAL_EVENTS}
    dangling = [r for r in open_runs if r not in closed]
    if dangling:
        return dict(out, state=RESERVED, dangling_runs=dangling,
                    note=("a reservation was opened and never settled. It fails closed: a run that claimed "
                          "the single use and cannot say what it did must not be given the grant again. "
                          "There is deliberately no command to release one — such a command is exactly what "
                          "would let a second run claim a spent grant. Re-issuing is a human act."))
    return dict(out, state=NOT_EXERCISED,
                released_runs=[str(e.get("run_id")) for e in events if e.get("event") == E_RELEASED],
                note=("a run claimed the single use and stopped BEFORE the authorized write boundary, so "
                      "nothing was written and the grant was never spent."))


def _append_event(grant, root, name, run_id, **fields):
    """Append ONE chained event. Never rewrites an existing one, and re-verifies before extending."""
    if name not in EVENTS:
        raise GrantError("%r is not a governed exercise event" % name)
    path, record = load_ledger(grant, root)
    findings = verify_ledger(record, grant)
    if findings:
        raise GrantRefused("refusing to extend a ledger that does not verify: %s" % findings[0])
    record.setdefault("schema_type", EXERCISE_SCHEMA)
    record["ledger_version"] = LEDGER_VERSION
    record["grant_id"] = grant.get("grant_id")
    events = list(record.get("events") or [])
    previous = events[-1]["chain_sha256"] if events else _CHAIN_SEED
    event = dict(fields)
    event.update({"seq": len(events) + 1, "event": name, "run_id": run_id})
    event["chain_sha256"] = _chain_link(previous, event)
    events.append(event)
    record["events"] = events
    record["chain_head"] = event["chain_sha256"]
    record["history_is_chained"] = (
        "Each event's chain_sha256 covers every one of its own fields and the previous link. A deleted, "
        "reordered, duplicated, or rewritten event breaks the chain and is reported rather than obeyed. The "
        "human's grant record is untouched: what was AUTHORIZED and what HAPPENED are different facts kept "
        "in different files.")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    # Crash-safe replacement: the ledger is either its previous whole content or its new whole content,
    # never a torn write. (The lock serializes writers; this handles the crash mid-write.)
    tmp = path + ".tmp"
    with io.open(tmp, "w", encoding="utf-8", newline="\n") as fh:
        yaml.safe_dump(record, fh, sort_keys=False, allow_unicode=True, width=110)
    os.replace(tmp, path)
    return event


def reserve(grant, run_id, digest, target, root=None, when=None):
    """Claim the single permitted use. Refuses if the grant is spent, dangling, or unverifiable."""
    state = exercise_state(grant, root)
    if grant.get("single_use") is not False and state["state"] != NOT_EXERCISED:
        raise GrantRefused(
            "grant %s is single-use and its durable exercise history reports %s. A second bounded run on one "
            "approval is exactly what single-use means it must not get. Ledger: %s"
            % (grant.get("grant_id"), state["state"], state["ledger"]))
    if any(e.get("event") == E_RESERVED and str(e.get("run_id")) == str(run_id)
           for e in state["events"]):
        raise GrantRefused("run %s already holds a reservation on grant %s; a concurrent second reservation "
                           "is refused" % (run_id, grant.get("grant_id")))
    _append_event(grant, root, E_RESERVED, run_id, grant_digest=digest,
                  target_root=str(target).replace("\\", "/"), at=when,
                  meaning="the single use is claimed; nothing has been written")
    return state


def write_boundary(grant, run_id, root=None, when=None, detail=None):
    """THE WRITE BOUNDARY. Appending this event spends the grant — permanently, whatever happens next.

    It is recorded BEFORE the first authorized write is attempted, so a crash between this event and the
    write still leaves a spent grant. That direction is deliberate: the cost of being wrong here is one
    re-issued grant, and the cost of being wrong the other way is two runs on one approval.
    """
    _witness_boundary(grant, root, run_id, when)
    return _append_event(grant, root, E_WRITE_STARTED, run_id, at=when, detail=detail,
                         meaning=("the authorized write is beginning. From this event the grant is SPENT: no "
                                  "later event, exception, cleanup, or byte-for-byte rollback returns it to "
                                  "unused, because use is crossing this boundary and not the state the "
                                  "filesystem happens to end in"))


def settle(grant, run_id, outcome, root=None, detail=None, when=None):
    """Record the run's terminal event. Refuses an outcome that contradicts the boundary."""
    if outcome not in TERMINAL_EVENTS:
        raise GrantError("an exercise may settle only as one of %s" % list(TERMINAL_EVENTS))
    _path, record = load_ledger(grant, root)
    crossed = any(e.get("event") == E_WRITE_STARTED and str(e.get("run_id")) == str(run_id)
                  for e in (record.get("events") or []) if isinstance(e, dict))
    if outcome == E_RELEASED and crossed:
        raise GrantError(
            "run %s crossed the write boundary and may not settle as `released`. Release asserts the grant "
            "was never spent; the boundary asserts it was. A rollback that restored the target root does "
            "not un-write the write." % run_id)
    if outcome in POST_BOUNDARY_TERMINALS and not crossed:
        raise GrantError("run %s never crossed the write boundary and may not settle as %r" % (run_id, outcome))
    _append_event(grant, root, outcome, run_id, at=when, detail=detail,
                  meaning=({E_SUCCEEDED: "the authorized write completed; the grant is spent",
                            E_FAILED: ("the authorized write began and the run did not complete; the grant "
                                       "is spent whether or not anything survives on disk"),
                            E_RELEASED: ("the run stopped BEFORE the write boundary; nothing was written and "
                                         "the grant was never spent")})[outcome])
    return outcome


# =====================================================================================================
# runnable — the joint property of a grant and the world right now
# =====================================================================================================
def registered_check_problems(grant):
    """The registered check:course_production_grant_structure, run for real, as part of preflight.

    One grant grammar, enforced once on each side of the seam: this module refuses operationally, and
    the registered checkable measures the same record independently — but the checkable's verdict is
    PART OF RUNNABILITY, so a grant only the checker would refuse is refused HERE, before any
    reservation, target creation, or ledger write. A receipt may record that check as passed only
    because this call passed; nothing downstream restates the result on the checker's behalf."""
    import check_course_production_grant_structure as _chk
    visible = {k: v for k, v in grant.items() if not str(k).startswith("_")}
    return list(_chk.validate_course_production_grant(visible))


def runnable_verdict(grant, root=None, ledger_root=None):
    """Why one bounded course-production run is or is not runnable. Never mutates the grant, the charter,
    or the ledger.

    Runnability is a joint property of a grant and the world — never a field on any record. Evaluating it
    performs no write and does not spend the grant.
    """
    verdict = {
        "runnable": False,
        "grant_present": grant is not None,
        "grant_shape_problems": [],
        "grant_match_problems": [],
        "exercise_state": None,
        "target_root": None,
        "reasons": [],
    }
    if grant is None:
        verdict["reasons"].append(
            "no human-issued course production grant was supplied. A confirmed charter is a recorded "
            "decision about what the course IS; it is not permission to produce it. A charter is not an "
            "authorization.")
        verdict["effective_run_authorization"] = effective_run_authorization(None, verdict)
        return verdict

    verdict["grant_shape_problems"] = shape_problems(grant)
    verdict["grant_match_problems"] = match_problems(grant, root=root)
    try:
        checker_errors = registered_check_problems(grant)
    except Exception as exc:  # noqa: BLE001 — a checkable that cannot run is a refusal, never a pass
        checker_errors = ["the registered grant-structure check could not run: %s: %s"
                          % (type(exc).__name__, exc)]
    verdict["registered_check"] = {
        "check": "check:course_production_grant_structure",
        "errors": checker_errors,
        "status": "passed_automated" if not checker_errors else "blocked",
        "ran": "in preflight, before any reservation, target creation, or ledger write",
    }
    for problem in checker_errors:
        if problem not in verdict["grant_shape_problems"]:
            verdict["reasons"].append("check:course_production_grant_structure: %s" % problem)
    try:
        verdict["target_root"] = target_root(grant).replace("\\", "/")
    except GrantError as e:
        verdict["reasons"].append("the authorized target root is unusable: %s" % e)
    state = exercise_state(grant, ledger_root or root)
    verdict["exercise_state"] = state
    if state.get("integrity"):
        verdict["reasons"].append("the grant's exercise history does not verify: %s" % state["integrity"][0])
    if grant.get("single_use") is not False and state["state"] != NOT_EXERCISED:
        verdict["reasons"].append("the single-use grant is already %s" % state["state"])

    verdict["reasons"].extend(verdict["grant_shape_problems"])
    verdict["reasons"].extend(verdict["grant_match_problems"])
    verdict["runnable"] = not verdict["reasons"]
    verdict["effective_run_authorization"] = effective_run_authorization(grant, verdict)
    verdict["what_runnable_does_not_mean"] = (
        "Runnable means one bounded course-production run may proceed, confined to one staging root, "
        "producing DRAFT candidates whose prose is honestly labelled model_drafted_under_grant. It does not "
        "mean any candidate is adequate, correct, pedagogically sound, or accessible, and it does not mean "
        "anything may be applied to an accepted course, promoted, published, deployed, released, or written "
        "to an LMS. A draft is never reported release-ready.")
    return verdict


def effective_run_authorization(grant, verdict):
    """The AW-2 OPERATION's authorization gate, derived from a validated human grant.

    This gate lives only on the operation's own verdict and receipt — nothing writes an authorization
    status into the charter, the profiles, or the grant itself. A record that CLAIMS its authorization was
    granted is still not runnable; a claim is a field in a record, and a grant is a human act recorded in a
    separate one.

    `passed_by_human` is the only passing value, and only a validated human grant produces it. Nothing here
    can close it automatically, and a passed gate says the operation MAY run — never that it did, never that
    what it produced is any good.
    """
    if grant is None:
        return {"required": AUTHORIZATION, "grant_id": None, "authorized_by": None,
                "status": "not_started",
                "basis": "no human grant was supplied, so the question has not been asked",
                "recorded_on_the_charter": False}
    blocked = (verdict.get("grant_shape_problems") or []) + (verdict.get("grant_match_problems") or [])
    if blocked or verdict.get("reasons"):
        return {"required": AUTHORIZATION, "grant_id": grant.get("grant_id"),
                "authorized_by": grant.get("authorized_by"),
                "status": "blocked",
                "basis": ("a grant was supplied and did not validate against this charter, composition, "
                          "unit list, staging boundary, or ledger"),
                "problems": (blocked or verdict.get("reasons") or [])[:8],
                "recorded_on_the_charter": False}
    return {"required": AUTHORIZATION, "grant_id": grant.get("grant_id"),
            "authorized_by": grant.get("authorized_by"),
            "status": "passed_by_human",
            "decision_source": grant.get("decision_source"),
            "issued_on": grant.get("issued_on"),
            "basis": ("a named human issued a grant that binds this exact charter digest, one pinned "
                      "composition per named family, one enumerated unit list, and one staging root"),
            "authorization_is_not_execution": (
                "This gate says the operation MAY run. It does not say it ran, that it succeeded, or that "
                "anything it produced is adequate."),
            "recorded_on_the_charter": False}


# =====================================================================================================
# human-facing surface
# =====================================================================================================
def render(verdict, grant=None):
    L = []
    L.append("COURSE PRODUCTION AUTHORIZATION  (one charter · one composition per family · one unit list · "
             "one staging root · one run)")
    if grant is not None:
        L.append("  grant     : %s" % grant.get("grant_id"))
        L.append("  issued by : %s on %s  [%s]"
                 % (grant.get("authorized_by"), grant.get("issued_on"), grant.get("decision_source")))
        L.append("  authorizes: purpose=%s lane=%s surface=%s authorization=%s"
                 % (grant.get("purpose"), grant.get("lane"), grant.get("target_surface"),
                    grant.get("authorization")))
        families = [str((f or {}).get("family_id")) for f in (grant.get("artifact_families") or [])
                    if isinstance(f, dict)]
        units = [str((u or {}).get("unit_id")) for u in (grant.get("units") or []) if isinstance(u, dict)]
        L.append("  bound to  : course %s · charter %s @ %s…"
                 % (grant.get("course"), grant.get("charter_ref"), str(grant.get("charter_digest"))[:12]))
        L.append("  families  : %s   units: %d (%s%s)"
                 % (", ".join(families) or "<none>", len(units), ", ".join(units[:4]),
                    "…" if len(units) > 4 else ""))
        L.append("  prose     : model_drafted_under_grant (human review reserved; never release-ready)")
        L.append("  visuals   : session_rendered; the executor verifies and stages, and renders nothing")
        L.append("  output in : %s" % (verdict.get("target_root") or grant.get("target_root")))
        L.append("  single use: %s   (durable ledger state: %s)"
                 % (grant.get("single_use"), (verdict.get("exercise_state") or {}).get("state")))
    L.append("")
    L.append("RUNNABLE: %s" % ("YES — one bounded production run may proceed" if verdict.get("runnable")
                               else "NO"))
    for reason in verdict.get("reasons") or []:
        L.append("  - %s" % " ".join(str(reason).split()))
    L.append("")
    L.append("  a CONFIRMED CHARTER is not an AUTHORIZATION. an AUTHORIZATION is not an EXECUTION.")
    L.append("  an EXECUTION is not an ACCEPTANCE. a DRAFT is never a RELEASE.")
    L.append("")
    L.append("THIS GRANT WILL NOT: apply a candidate to any accepted course · promote it · change a release")
    L.append("gate · publish, deploy or write LMS · permit reading private assessment content · report any")
    L.append("draft release-ready.")
    return "\n".join(L)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--grant", required=True, help="a course_production_grant YAML file")
    ap.add_argument("--measure", action="store_true",
                    help="measure the grant against the charter, the profile registry, the staging "
                         "boundary, and the exercise ledger (default: structural read only)")
    a = ap.parse_args(argv)
    try:
        grant = load(a.grant)
    except GrantError as e:
        print("GRANT REFUSED: %s" % e, file=sys.stderr)
        return 2
    if not a.measure:
        problems = shape_problems(grant)
        print("Course Production grant — structural read of %s" % a.grant)
        for p in problems:
            print("  ERROR: %s" % p)
        print("RESULT: %d ERROR" % len(problems))
        return 1 if problems else 0
    verdict = runnable_verdict(grant)
    print(render(verdict, grant))
    return 0 if verdict["runnable"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
