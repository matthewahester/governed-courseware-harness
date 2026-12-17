#!/usr/bin/env python3
"""check:weekly_instructor_guide_default_authority — the Weekly Instructor Guide DEFAULT AUTHORITY.

WHAT THIS OWNS, AND WHY IT IS ITS OWN FAMILY. Two records govern which content and print profiles a
NEW Weekly Instructor Guide plan resolves from:

  * the IMMUTABLE DATED EPOCH (`weekly_instructor_guide_owner_decision`) — a recorded owner decision
    naming a human, selecting exactly one content profile and exactly one print profile at exact
    versions, and stating the product direction, the evidence posture, and what it does NOT certify.
    The 0.3.0 successor grammar may additionally select the Instructor Guide Program by exact active
    runbook and policy pins;
  * the MUTABLE CURRENT-DEFAULT SELECTOR (`weekly_instructor_guide_default_selector`) — a pointer
    naming which epoch new plans resolve from, pinning it by exact decision id, epoch version,
    governed path, and SHA-256.

This is deliberately NOT folded into check:weekly_instructor_guide_plan_structure the way the Course
Draft and Assessment Draft families fold theirs. Those families have one plan checker and no separate
profile checker; this family already decomposes one-contract-one-checker across eleven records, and
the default authority is not plan grammar — it is the authority the plan CONSUMES, it also governs
both profiles' lifecycle, and the runbook's activation rests on it. Giving it its own contract and
checker keeps each checker's obligations nameable. The count moving from eleven to twelve is a
consequence of that, not a goal; no record was split to reach a number.

THE EXACT STANDING SELECTION (corrected at V01-019A, repair B). The epoch pins each profile by FOUR
facts — id, exact version, governed record path, and RAW SHA-256 — and the digest is verified BEFORE
the record's bytes are parsed. The first form of this contract pinned id and version only, which was
not exact: a same-id, same-version REWRITE of either profile resolved silently as the selected
record. Standing selection now resolves through `load_pinned_profile`, which applies the same
discipline the plan-pin invariant applies — lexical route screens, a per-segment link/junction/
reparse sweep, real-path containment beneath template_profiles/, an ordinary-regular-file kind test,
the digest, and only then identity. `profile_record` still exists, but ONLY for the two-way
back-reference walk; resolving a selection by scanning for a matching id is exactly what the pin
discipline forbids.

BOTH SELECTED PROFILES ARE LF-PINNED. Because their raw digests now appear inside a tracked record,
both are byte-exact in the sense check:fixture_line_endings derives, and `.gitattributes` pins
exactly those two paths `text eol=lf` so the epoch's digests reproduce on every checkout. The pins
are exact-path rules, not a directory rule: template_profiles/ holds many records that are not
byte-exact and carry CRLF, and a broader rule would rewrite their committed bytes.

THE TWO-WAY BINDING. Each pinned profile must be lifecycle `active`, on the private surface, of this
family's own closed template kind, and must name the epoch back in `selection_decision_ref`. Neither
side can claim a selection alone.

WHAT THE DECISION DID, AND WHAT IT DID NOT. The epoch carries TWO closed mappings. `decision_effects`
records what the activation actually did — content-profile selection, print-profile selection,
profile lifecycle activation, runbook activation, normal-private-authoring default selection — and,
at 0.3.0, the four exact Program activation effects. Every value must be exactly True.
`grants_no_authority` records what remains unauthorized, every value exactly False, and is
deliberately NOT the inverse: individual Weekly and Program plan approvals, real-course execution,
any write merely from resolving a default, publication, LMS action, release, correctness, and
accessibility certification all stay outside it. Both mappings refuse an unknown key.

REFUSALS THIS EXISTS FOR: a missing selector or epoch; a REWRITTEN epoch (immutable bytes, so drift
is a defect); a REWRITTEN profile at the same id and version; a LINK-BACKED route to any record; a
MOVED, missing, or wrong-kind selected profile; a STALE pin (decision id, epoch version, path, or
digest that no longer agrees); and a CONFLICTING state (a selector naming one epoch and identifying
another, a profile that does not name the epoch back, a profile at a version the epoch does not
select, or a profile still lifecycle `proposed`).

Evidence, not certification. This checker validates record structure and cross-record agreement. It
certifies no pedagogy, no correctness, no accessibility, and no readiness, and it approves no plan.
Exit 0 = clean; writes nothing.
"""
import argparse
import copy
import hashlib
import io
import os
import pathlib
import re
import shutil
import stat
import sys
import tempfile

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import _authoring_runtime as art  # noqa: E402  (THE canonical link/junction/reparse detector)
import _name_screen  # noqa: E402  (the shared name matcher every name screen applies)


def _is_link_like(path):
    # art._is_link_like takes a pathlib.Path, never a str; passing a str raises AttributeError
    # rather than refusing, which would turn a boundary screen into a traceback.
    return art._is_link_like(pathlib.Path(path))

ROOT = os.path.dirname(HERE)
CHECK_ID = "check:weekly_instructor_guide_default_authority"

DECISION_SCHEMA = "weekly_instructor_guide_owner_decision"
SELECTOR_SCHEMA = "weekly_instructor_guide_default_selector"
SELECTOR_RECORD = "decisions/instructor_guide/weekly_instructor_guide_current_default.yml"
DECISIONS_DIRNAME = "decisions"

CONTENT_TEMPLATE_KIND = "weekly_instructor_guide_profile"
PRINT_TEMPLATE_KIND = "weekly_instructor_guide_print_profile"

DECISION_REQUIRED = ("schema_type", "decision_id", "epoch_version", "decision_maker",
                     "decision_source", "decided_on", "recorded_by", "status", "decision",
                     "standing_defaults", "product_direction", "decision_effects",
                     "evidence_posture", "deferred_hardening_questions", "human_reserved",
                     "grants_no_authority", "provenance", "limitations")

# WHAT THE DECISION DID — closed, and every value must be exactly True (V01-019A, repair C). An
# activation that only ever denies reads as though it changed nothing; these five effects ARE the
# decision, and the mapping cannot quietly grow one or lose one.
DECISION_EFFECT_KEYS = ("content_profile_selection", "print_profile_selection",
                        "profile_lifecycle_activation", "runbook_activation",
                        "normal_private_authoring_default_selection")
PROGRAM_DECISION_EFFECT_KEYS = DECISION_EFFECT_KEYS + (
    "instructor_guide_program_selection",
    "instructor_guide_program_lifecycle_activation",
    "instructor_guide_program_runbook_activation",
    "instructor_guide_program_cli_exposure",
)
# WHAT REMAINS UNAUTHORIZED — closed, every value exactly False. Deliberately NOT the inverse of the
# effects above. `write_from_default_resolution` is the load-bearing one: resolving a default yields
# a PLAN, never a write, and production needs this record AND an exact human-approved plan.
DECISION_GRANT_KEYS = ("weekly_instructor_guide_plan_approval", "real_course_execution",
                       "write_from_default_resolution", "publication", "lms_action", "release",
                       "correctness_certification", "accessibility_certification",
                       "instructor_guide_program")
PROGRAM_DECISION_GRANT_KEYS = (
    "weekly_instructor_guide_plan_approval", "instructor_guide_program_plan_approval",
    "real_course_execution", "write_from_default_resolution", "publication", "lms_action",
    "release", "correctness_certification", "accessibility_certification",
)
PROGRAM_EPOCH_VERSION = "0.3.0"
PROGRAM_AUTHORITY_KEYS = ("program_id", "kernel_version", "validation_scope", "runbook", "policy")
PROGRAM_PIN_KEYS = ("id", "version", "record", "sha256")
PROGRAM_ID = "instructor_guide_program"
PROGRAM_RECORD_SPECS = {
    "runbook": {
        "id": "runbook:authoring:instructor_guide_program",
        "record": "runbooks/authoring/instructor_guide_program.yml",
    },
    "policy": {
        "id": "policy:instructor_guide_program",
        "record": "controls/policy/instructor_guide_program.yml",
    },
}
DECISION_SLOTS = (("content_profile", CONTENT_TEMPLATE_KIND),
                  ("print_profile", PRINT_TEMPLATE_KIND))
# An exact standing selection carries FOUR facts, not two.
DECISION_PIN_KEYS = ("profile", "version", "record", "sha256")
PROFILES_DIRNAME = "template_profiles"

SELECTOR_REQUIRED = ("schema_type", "selector_version", "recorded_by", "recorded_on",
                     "current_epoch", "known_epochs", "human_reserved", "grants_no_authority")
SELECTOR_GRANT_KEYS = ("write_authorization", "correctness_certification",
                       "accessibility_certification", "release_authority",
                       "operating_authorization", "profile_activation")
EPOCH_ENTRY_KEYS = ("decision_id", "epoch_version", "record", "sha256")
EPOCH_STATUSES = ("current", "superseded")
# The one status that earns standing cross-record validation under --live. The vocabulary stays
# exactly two words: there is deliberately no defective, waived, or ignored status.
CURRENT_STATUS = "current"

# The accepted product direction, as an owner recorded it. These are closed vocabularies, not prose:
# a later epoch that means something different says so in a different word, and this checker refuses
# a word it does not govern rather than letting an unknown posture read as the accepted one.
PRODUCT_DIRECTION_KEYS = ("product", "layers", "appendix", "audience_posture", "extent_posture")
# ADDITIVE words (CURR-WEEKLY-GUIDE-TEACHING-FORMAT-V01-001, its layers word revised by corrective
# 001 before any epoch used it): the second words name the TEACHING FORMAT's direction — one guide for
# the whole week, a week overview and then one section per learning objective, written to be taught
# from as written rather than condensed. The first words keep exactly their meaning, and no epoch
# carries a new word yet; an owner epoch that selects the teaching format would.
LAYERS_VOCAB = ("one_week_overview_then_one_page_per_scheduled_meeting",
                "one_week_overview_then_one_section_per_learning_objective")
EXTENT_VOCAB = ("condensation_over_exhaustiveness",
                "teachable_as_written_over_condensation")
EVIDENCE_KEYS = ("synthetic_kernel_evidence", "human_product_evidence", "no_real_course_run")

NON_HUMAN_DECIDERS = ("harness", "runtime", "assistant", "model", "agent", "automation", "script",
                      "kernel", "operation", "system", "bot", "pipeline")

SHA_RX = re.compile(r"^[0-9a-f]{64}$")
DATE_RX = re.compile(r"^\d{4}-\d{2}-\d{2}$")
VERSION_RX = re.compile(r"^\d+\.\d+\.\d+$")
PROFILE_REF_RX = re.compile(r"^template_profile:[a-z0-9_]+$")
DECISION_ID_RX = re.compile(r"^[a-z][a-z0-9_]{2,80}$")
ROUTE_COMPONENT_RX = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")


# ---------------------------------------------------------------------------------------------------
# the governed decision route — lexical screens, then a per-segment link sweep, then containment
# ---------------------------------------------------------------------------------------------------

def decision_route_problems(rel, where):
    """Everything lexically wrong with a `decisions/...` reference. No filesystem touch."""
    problems = []
    if not isinstance(rel, str) or not rel.strip():
        return ["%s names no record path" % where]
    if "\\" in rel:
        return ["%s names %r, which carries a backslash — references record forward-slash "
                "repository-relative paths, and a separator is refused rather than normalized"
                % (where, rel)]
    if os.path.isabs(rel):
        return ["%s names %r, which is absolute — only repository-relative routes resolve"
                % (where, rel)]
    parts = rel.split("/")
    if parts[0] != DECISIONS_DIRNAME or len(parts) < 2:
        return ["%s names %r, which is outside the governed %s/ route"
                % (where, rel, DECISIONS_DIRNAME)]
    for seg in parts:
        if not ROUTE_COMPONENT_RX.match(seg):
            return ["%s names %r, whose component %r is not a plain repository name — this one rule "
                    "refuses an empty, dot, dot-dot, drive-qualified, colon-bearing, or otherwise "
                    "escaping component" % (where, rel, seg)]
    if not rel.lower().endswith(".yml"):
        problems.append("%s names %r, which is not a .yml record" % (where, rel))
    return problems


def resolve_decision_path(rel, root, where):
    """(abs_path_or_None, problems). Link sweep and REAL-PATH containment beneath decisions/."""
    problems = list(decision_route_problems(rel, where))
    if problems:
        return None, problems
    parts = rel.split("/")
    walked = root
    for seg in parts:
        walked = os.path.join(walked, seg)
        if _is_link_like(walked):
            return None, problems + [
                "%s traverses %r, which is a link, junction, or reparse point — it is never "
                "followed, opened, or hashed" % (where, seg)]
    candidate = os.path.join(root, *parts)
    try:
        resolved = os.path.realpath(candidate)
        base = os.path.realpath(os.path.join(root, DECISIONS_DIRNAME))
    except OSError as e:
        return None, problems + ["%s could not be resolved (%s)" % (where, e)]
    if os.path.normcase(resolved) != os.path.normcase(base) and \
            not os.path.normcase(resolved).startswith(os.path.normcase(base) + os.sep):
        return None, problems + [
            "%s resolves outside the repository's %s directory — nothing outside it is opened or "
            "hashed" % (where, DECISIONS_DIRNAME)]
    if not os.path.isfile(resolved):
        return None, problems + ["%s names no regular decision record" % where]
    return resolved, problems


def _file_digest(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        h.update(fh.read())
    return h.hexdigest()


def _load_yaml(path):
    with io.open(path, encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def load_epoch(rel, root, where, expected_sha=None):
    """(record_or_None, problems). DIGEST BEFORE CONTENT: unverified bytes are never parsed."""
    path, problems = resolve_decision_path(rel, root, where)
    if path is None:
        return None, problems
    digest = _file_digest(path)
    if expected_sha and digest != str(expected_sha):
        return None, problems + [
            "%s pins %s… and %s hashes to %s… — epoch records are IMMUTABLE, so a drifted record is "
            "a defect, not an update" % (where, str(expected_sha)[:12], rel, digest[:12])]
    try:
        record = _load_yaml(path)
    except yaml.YAMLError as e:
        return None, problems + ["%s is not parseable YAML (%s)" % (where, str(e).splitlines()[0])]
    except (OSError, UnicodeDecodeError) as e:
        return None, problems + ["%s could not be read (%s)" % (where, e)]
    if not isinstance(record, dict):
        return None, problems + ["%s is not a YAML mapping" % where]
    if record.get("schema_type") != DECISION_SCHEMA:
        return None, problems + ["%s is not a %s record (schema_type=%r)"
                                 % (where, DECISION_SCHEMA, record.get("schema_type"))]
    return record, problems


# ---------------------------------------------------------------------------------------------------
# profile resolution, for the two-way binding only
# ---------------------------------------------------------------------------------------------------

def profile_record(root, profile_id):
    """(rel, record) for the template profile carrying `profile_id`, or (None, None).

    A SEARCH, retained only for the two-way back-reference walk. Standing selection resolution does
    NOT go through here — it goes through `load_pinned_profile` below, which resolves the epoch's
    exact governed path and verifies its digest before parsing. Finding a record by scanning for a
    matching id is exactly the "resolve by searching for an identity" the pin discipline forbids.
    """
    folder = os.path.join(root, PROFILES_DIRNAME)
    for dirpath, dirnames, filenames in os.walk(folder):
        dirnames[:] = [d for d in dirnames if d != "__pycache__"]
        for name in sorted(filenames):
            if not name.endswith(".yml"):
                continue
            path = os.path.join(dirpath, name)
            try:
                record = _load_yaml(path) or {}
            except (yaml.YAMLError, OSError, UnicodeDecodeError):
                continue
            if isinstance(record, dict) and str(record.get("id")) == str(profile_id):
                return os.path.relpath(path, root).replace(os.sep, "/"), record
    return None, None


def profile_route_problems(rel, where):
    """Everything lexically wrong with a `template_profiles/...` reference. No filesystem touch."""
    if not isinstance(rel, str) or not rel.strip():
        return ["%s names no record path" % where]
    if "\\" in rel:
        return ["%s names %r, which carries a backslash — pins record forward-slash "
                "repository-relative paths" % (where, rel)]
    if os.path.isabs(rel):
        return ["%s names %r, which is absolute" % (where, rel)]
    parts = rel.split("/")
    if parts[0] != PROFILES_DIRNAME or len(parts) < 2:
        return ["%s names %r, which is outside the governed %s/ route"
                % (where, rel, PROFILES_DIRNAME)]
    for seg in parts:
        if not ROUTE_COMPONENT_RX.match(seg):
            return ["%s names %r, whose component %r is not a plain repository name — this one rule "
                    "refuses an empty, dot, dot-dot, drive-qualified, colon-bearing, or otherwise "
                    "escaping component" % (where, rel, seg)]
    if not rel.lower().endswith(".yml"):
        return ["%s names %r, which is not a .yml record" % (where, rel)]
    return []


def load_pinned_profile(pin, root, where):
    """THE exact standing-selection resolver: route, ancestry, kind, DIGEST, then content.

    ADDED at V01-019A (repair B). The epoch previously pinned a profile by id and version only, so a
    same-id, same-version REWRITE resolved silently as the selected record. Order is the whole point,
    and it mirrors the plan-pin invariant exactly:

      1. lexical screens on the governed template_profiles/ route, with no filesystem touch;
      2. a per-SEGMENT link/junction/reparse sweep, outermost first, so an intermediate junction is
         never followed by a final-component test alone;
      3. REAL-PATH containment beneath this repository's own template_profiles directory;
      4. an ordinary-regular-file kind test;
      5. the exact SHA-256 compared BEFORE the bytes are parsed, so a substituted record never
         reaches the YAML loader and no refusal is derived from unverified bytes;
      6. only then identity and version.

    Returns (record_or_None, problems).
    """
    problems = list(profile_route_problems(pin.get("record"), where))
    if problems:
        return None, problems
    rel = str(pin.get("record"))
    sha = str(pin.get("sha256") or "")
    if not SHA_RX.match(sha):
        return None, ["%s.sha256 must be 64 lowercase hex (found %r) — a profile this decision "
                      "SELECTS is bound by exact digest, never resolved by searching for a matching "
                      "identity" % (where, pin.get("sha256"))]
    walked = root
    for seg in rel.split("/"):
        walked = os.path.join(walked, seg)
        if _is_link_like(walked):
            return None, problems + [
                "%s traverses %r, which is a link, junction, or reparse point — it is never "
                "followed, opened, or hashed" % (where, seg)]
    candidate = os.path.join(root, *rel.split("/"))
    try:
        resolved = os.path.realpath(candidate)
        base = os.path.realpath(os.path.join(root, PROFILES_DIRNAME))
    except OSError as e:
        return None, problems + ["%s could not be resolved (%s)" % (where, e)]
    if os.path.normcase(resolved) != os.path.normcase(base) and \
            not os.path.normcase(resolved).startswith(os.path.normcase(base) + os.sep):
        return None, problems + [
            "%s resolves outside the repository's %s directory" % (where, PROFILES_DIRNAME)]
    if not os.path.isfile(resolved) or os.path.islink(resolved):
        return None, problems + ["%s names no regular template profile record — a moved or removed "
                                 "selected profile refuses rather than being searched for" % where]
    actual = _file_digest(resolved)
    if actual != sha:
        return None, problems + [
            "PROFILE REWRITE: %s pins %s.. and %s hashes to %s.. — a selected profile is bound by "
            "exact bytes, so a same-id, same-version rewrite is a DEFECT, not an update, and its "
            "bytes are never parsed" % (where, sha[:12], rel, actual[:12])]
    try:
        record = _load_yaml(resolved)
    except yaml.YAMLError as e:
        return None, problems + ["%s is not parseable YAML (%s)" % (where, str(e).splitlines()[0])]
    except (OSError, UnicodeDecodeError) as e:
        return None, problems + ["%s could not be read (%s)" % (where, e)]
    if not isinstance(record, dict):
        return None, problems + ["%s is not a YAML mapping" % where]
    return record, problems


def validate_program_authority(authority, root=None):
    """Validate the exact Program selection carried only by the successor owner epoch.

    The runbook and policy are fixed governed paths and are digest-checked before parsing. The
    Program kernel separately requires the selected kernel_version to equal its live version before
    resolving a plan, avoiding an import cycle between the two checker families.
    """
    errors = []
    if not isinstance(authority, dict):
        return ["program_authority is not a mapping"]
    for key in PROGRAM_AUTHORITY_KEYS:
        value = authority.get(key)
        if value is None or (isinstance(value, str) and not value.strip()):
            errors.append("program_authority declares no %s" % key)
    for key in sorted(authority):
        if key not in PROGRAM_AUTHORITY_KEYS:
            errors.append("program_authority carries unknown field %r; the mapping is closed" % key)
    if authority.get("program_id") != PROGRAM_ID:
        errors.append("program_authority.program_id is %r, not %r"
                      % (authority.get("program_id"), PROGRAM_ID))
    if not VERSION_RX.match(str(authority.get("kernel_version") or "")):
        errors.append("program_authority.kernel_version %r is not exact"
                      % authority.get("kernel_version"))
    if authority.get("validation_scope") != "synthetic_fixture_only":
        errors.append("program_authority.validation_scope is %r, not synthetic_fixture_only — "
                      "selection is not validation" % authority.get("validation_scope"))

    for slot, spec in PROGRAM_RECORD_SPECS.items():
        pin = authority.get(slot)
        where = "program_authority.%s" % slot
        if not isinstance(pin, dict):
            errors.append("%s is not an exact record pin" % where)
            continue
        for key in PROGRAM_PIN_KEYS:
            if not str(pin.get(key) or "").strip():
                errors.append("%s declares no %s" % (where, key))
        for key in sorted(pin):
            if key not in PROGRAM_PIN_KEYS:
                errors.append("%s carries unknown field %r; the pin grammar is closed" % (where, key))
        if str(pin.get("id") or "") != spec["id"]:
            errors.append("%s pins id %r, not %r" % (where, pin.get("id"), spec["id"]))
        if str(pin.get("record") or "") != spec["record"]:
            errors.append("%s pins record %r, not the governed path %r"
                          % (where, pin.get("record"), spec["record"]))
        if not VERSION_RX.match(str(pin.get("version") or "")):
            errors.append("%s.version %r is not exact" % (where, pin.get("version")))
        sha = str(pin.get("sha256") or "")
        if not SHA_RX.match(sha):
            errors.append("%s.sha256 must be 64 lowercase hex" % where)
        if not root or str(pin.get("record") or "") != spec["record"] or not SHA_RX.match(sha):
            continue
        walked = root
        for seg in spec["record"].split("/"):
            walked = os.path.join(walked, seg)
            if _is_link_like(walked):
                errors.append("%s traverses %r, which is link, junction, or reparse-backed"
                              % (where, seg))
                walked = None
                break
        if walked is None:
            continue
        path = os.path.join(root, *spec["record"].split("/"))
        if not os.path.isfile(path) or os.path.islink(path):
            errors.append("%s names no ordinary regular record" % where)
            continue
        actual = _file_digest(path)
        if actual != sha:
            errors.append("%s pins %s.. and the governed record hashes to %s.. — selected bytes "
                          "drifted" % (where, sha[:12], actual[:12]))
            continue
        try:
            record = _load_yaml(path) or {}
        except (yaml.YAMLError, OSError, UnicodeDecodeError) as exc:
            errors.append("%s is not readable YAML (%s)" % (where, str(exc).splitlines()[0]))
            continue
        if str(record.get("id") or "") != spec["id"]:
            errors.append("%s pins %r but the record carries id %r"
                          % (where, spec["id"], record.get("id")))
        if str(record.get("version") or "") != str(pin.get("version") or ""):
            errors.append("%s pins version %r but the record carries %r"
                          % (where, pin.get("version"), record.get("version")))
        if slot == "runbook":
            if record.get("runnable") is not True or record.get("lifecycle") != "active":
                errors.append("%s does not name an active runnable runbook" % where)
            if record.get("execution_classification") != "operator_guided":
                errors.append("%s is not operator_guided" % where)
        elif record.get("lifecycle") != "active":
            errors.append("%s does not name an active policy record" % where)
    return errors


# ---------------------------------------------------------------------------------------------------
# the epoch
# ---------------------------------------------------------------------------------------------------

def validate_owner_decision(decision, root=None, self_rel=None):
    """Everything structurally wrong with a Weekly Instructor Guide epoch. Empty list = sound.

    With `root`, the TWO-WAY binding is verified against the profiles on disk: each selected profile
    must resolve at its exact pinned version, be of this family's own closed template kind, be on the
    private surface, be lifecycle `active`, and name a decision record back that pins it at exactly
    that version. `self_rel` is this record's own governed path when it is known, so a profile that
    names a DIFFERENT epoch which also pins it is accepted (standing defaults are versioned and a
    profile keeps naming the epoch that introduced it) while a profile naming a record that does not
    pin it at all is refused.
    """
    errors = []
    if not isinstance(decision, dict):
        return ["the owner decision is not a mapping"]
    if decision.get("schema_type") != DECISION_SCHEMA:
        return []  # not ours; other decision schema_types are owned by their own checkers

    for field in DECISION_REQUIRED:
        value = decision.get(field)
        if value is None or (isinstance(value, str) and not value.strip()):
            errors.append("the owner decision declares no %s" % field)

    did = str(decision.get("decision_id") or "")
    if did and not DECISION_ID_RX.match(did):
        errors.append("decision_id %r is not a plain lowercase identifier" % did)
    ev = str(decision.get("epoch_version") or "")
    if ev and not VERSION_RX.match(ev):
        errors.append("epoch_version %r is not an exact major.minor.patch version" % ev)
    when = str(decision.get("decided_on") or "")
    if when and not DATE_RX.match(when):
        errors.append("decided_on %r is not an ISO date" % when)
    if decision.get("status") != "recorded":
        errors.append("status is %r, not 'recorded' — an epoch records a decision already made"
                      % decision.get("status"))

    decider = str(decision.get("decision_maker") or "")
    # rule B (scripts/_name_screen.py): the substring test AND the shared name matcher, so "Jo Agentson" passes
    if any(token in decider.casefold() for token in NON_HUMAN_DECIDERS) \
            and _name_screen.matches(decider, NON_HUMAN_DECIDERS):
        errors.append("decision_maker %r is not a named human — recording an owner decision is a "
                      "human-reserved act (OPERATING_RULES.md section 5)" % decider)
    recorder = str(decision.get("recorded_by") or "")
    if recorder.strip() and recorder.strip() == decider.strip():
        errors.append("recorded_by equals decision_maker; the interface that WROTE the record and "
                      "the human who DECIDED are different roles")

    program_epoch = ev == PROGRAM_EPOCH_VERSION
    effect_keys = PROGRAM_DECISION_EFFECT_KEYS if program_epoch else DECISION_EFFECT_KEYS
    grant_keys = PROGRAM_DECISION_GRANT_KEYS if program_epoch else DECISION_GRANT_KEYS
    if program_epoch:
        errors += validate_program_authority(decision.get("program_authority"), root=root)
    elif decision.get("program_authority") is not None:
        errors.append("epoch_version %s cannot carry program_authority — Program selection begins "
                      "at epoch grammar %s" % (ev, PROGRAM_EPOCH_VERSION))

    # --- WHAT THE DECISION DID: closed, every value exactly True ------------------------------------
    effects = decision.get("decision_effects")
    if not isinstance(effects, dict):
        errors.append("decision_effects is not a mapping — an activation must record what it DID, "
                      "not only what it withheld")
    else:
        for key in effect_keys:
            if key not in effects:
                errors.append("decision_effects omits %s" % key)
            elif effects.get(key) is not True:
                errors.append("decision_effects.%s is %r, not True — this mapping is the durable "
                              "record of the activation, and a false or absent effect would make it "
                              "describe a decision that was not taken" % (key, effects.get(key)))
        for key in sorted(effects):
            if key not in effect_keys:
                errors.append("decision_effects carries unknown effect %r; the mapping is closed so "
                              "an activation cannot quietly grow an effect nobody governs" % key)
    # --- WHAT REMAINS UNAUTHORIZED: closed, every value exactly False -------------------------------
    negative = decision.get("grants_no_authority")
    if not isinstance(negative, dict):
        errors.append("grants_no_authority is not a mapping")
    else:
        for key in grant_keys:
            if key not in negative:
                errors.append("grants_no_authority omits %s" % key)
            elif negative.get(key) is not False:
                errors.append("grants_no_authority.%s is %r, not False — selecting the standing "
                              "profiles certifies nothing and authorizes no run" % (key, negative.get(key)))
        for key in sorted(negative):
            if key not in grant_keys:
                errors.append("grants_no_authority carries unknown key %r; the mapping is closed so "
                              "a withheld authority cannot be silently dropped or renamed" % key)

    # --- the accepted product direction, as closed vocabulary --------------------------------------
    direction = decision.get("product_direction")
    if not isinstance(direction, dict):
        errors.append("product_direction is not a mapping")
    else:
        for key in PRODUCT_DIRECTION_KEYS:
            if not str(direction.get(key) or "").strip():
                errors.append("product_direction declares no %s" % key)
        layers = str(direction.get("layers") or "")
        if layers and layers not in LAYERS_VOCAB:
            errors.append("product_direction.layers %r is outside the governed vocabulary %s — an "
                          "ungoverned word is refused rather than read as the accepted direction"
                          % (layers, list(LAYERS_VOCAB)))
        extent = str(direction.get("extent_posture") or "")
        if extent and extent not in EXTENT_VOCAB:
            errors.append("product_direction.extent_posture %r is outside the governed vocabulary %s"
                          % (extent, list(EXTENT_VOCAB)))

    # --- the evidence posture: honest labels, mechanically required --------------------------------
    evidence = decision.get("evidence_posture")
    if not isinstance(evidence, dict):
        errors.append("evidence_posture is not a mapping")
    else:
        for key in EVIDENCE_KEYS:
            if not str(evidence.get(key) or "").strip():
                errors.append("evidence_posture declares no %s" % key)
        synthetic = str(evidence.get("synthetic_kernel_evidence") or "").casefold()
        if synthetic and "synthetic" not in synthetic:
            errors.append("evidence_posture.synthetic_kernel_evidence does not describe the "
                          "validator evidence as SYNTHETIC — this kernel's lifecycle evidence is "
                          "synthetic-fixture evidence and is never relabelled")
        pilot = str(evidence.get("human_product_evidence") or "").casefold()
        if pilot:
            if "product evidence" not in pilot:
                errors.append("evidence_posture.human_product_evidence does not name itself product "
                              "evidence — the product pilot is human product evidence and nothing else")
            if "not validation evidence" not in pilot:
                errors.append("evidence_posture.human_product_evidence does not state that it is NOT "
                              "validation evidence — a product pilot never counts as kernel validation")
        real = str(evidence.get("no_real_course_run") or "").casefold()
        if real and "no real" not in real:
            errors.append("evidence_posture.no_real_course_run does not state that no real-course "
                          "run has occurred")

    deferred = decision.get("deferred_hardening_questions")
    if not isinstance(deferred, list) or not deferred:
        errors.append("deferred_hardening_questions must be a non-empty list — an activation that "
                      "defers nothing has either closed every question or stopped naming them")
    elif any(not isinstance(q, str) or not q.strip() for q in deferred):
        errors.append("every deferred_hardening_questions entry must be a non-empty string")

    reserved = decision.get("human_reserved")
    if not isinstance(reserved, list) or not reserved:
        errors.append("human_reserved must be a non-empty list")

    # --- the standing selections and the TWO-WAY binding --------------------------------------------
    defaults = decision.get("standing_defaults")
    if not isinstance(defaults, dict):
        errors.append("standing_defaults is not a mapping")
        return errors
    for slot, expected_kind in DECISION_SLOTS:
        pin = defaults.get(slot)
        if not isinstance(pin, dict):
            errors.append("standing_defaults declares no %s pin" % slot)
            continue
        for key in DECISION_PIN_KEYS:
            if not str(pin.get(key) or "").strip():
                errors.append("standing_defaults.%s declares no %s — an exact standing selection is "
                              "profile id, exact version, governed record path, AND raw SHA-256"
                              % (slot, key))
        for key in sorted(pin):
            if key not in DECISION_PIN_KEYS:
                errors.append("standing_defaults.%s carries unknown field %r; the pin grammar is "
                              "closed" % (slot, key))
        profile = str(pin.get("profile") or "").strip()
        version = str(pin.get("version") or "").strip()
        if not profile or not version:
            continue
        if not PROFILE_REF_RX.match(profile):
            errors.append("standing_defaults.%s pins %r, which is not a template_profile id"
                          % (slot, profile))
            continue
        if not VERSION_RX.match(version):
            errors.append("standing_defaults.%s pins version %r, which is not exact" % (slot, version))
        if not root:
            continue
        # THE EXACT RESOLVER: governed route, ancestry sweep, containment, regular-file kind, and the
        # DIGEST verified before any byte is parsed. A moved, link-backed, wrong-kind, or rewritten
        # record refuses here and never reaches the identity checks below.
        record, pin_problems = load_pinned_profile(pin, root, "standing_defaults.%s" % slot)
        if pin_problems:
            errors.extend(pin_problems)
            continue
        rel = str(pin.get("record"))
        if str(record.get("template_kind") or "") != expected_kind:
            errors.append("standing_defaults.%s pins %s, whose template_kind is %r, not %s — the "
                          "content and print authorities are separate closed kinds"
                          % (slot, profile, record.get("template_kind"), expected_kind))
        if str(record.get("version") or "") != version:
            errors.append("standing_defaults.%s pins %s at version %s; the record is at %r — a "
                          "stale-version pin binds nothing"
                          % (slot, profile, version, record.get("version")))
        if str(record.get("surface") or "") != "private":
            errors.append("standing_defaults.%s pins %s, which is not on the private surface"
                          % (slot, profile))
        if str(record.get("lifecycle") or "") != "active":
            errors.append("standing_defaults.%s pins %s, whose lifecycle is %r, not active — a "
                          "selected profile and a proposed profile cannot be the same record"
                          % (slot, profile, record.get("lifecycle")))
        back = str(record.get("selection_decision_ref") or "").replace("\\", "/")
        if not back:
            errors.append("%s names no selection_decision_ref — the binding is two-way, so a "
                          "profile a decision selects must point back at a decision that selects it"
                          % rel)
            continue
        route_problems = decision_route_problems(back, "%s selection_decision_ref" % rel)
        if route_problems:
            errors.extend(route_problems)
            continue
        named = os.path.join(root, *back.split("/"))
        if not os.path.isfile(named):
            errors.append("%s names selection_decision_ref %r, which does not exist" % (rel, back))
            continue
        if self_rel and back == self_rel:
            other = decision
        else:
            try:
                other = _load_yaml(named) or {}
            except (yaml.YAMLError, OSError, UnicodeDecodeError):
                errors.append("%s names selection_decision_ref %r, which is not readable YAML"
                              % (rel, back))
                continue
        if not isinstance(other, dict) or other.get("schema_type") != DECISION_SCHEMA:
            errors.append("%s names selection_decision_ref %r, which is not a %s record"
                          % (rel, back, DECISION_SCHEMA))
            continue
        pinned = ((other.get("standing_defaults") or {}).get(slot) or {})
        if str(pinned.get("profile") or "") != profile or str(pinned.get("version") or "") != version:
            errors.append("%s names selection_decision_ref %r, which does not select %s at version "
                          "%s — the binding is two-way, and a back-reference to a decision that does "
                          "not select this profile binds nothing" % (rel, back, profile, version))
    return errors


# ---------------------------------------------------------------------------------------------------
# the selector
# ---------------------------------------------------------------------------------------------------

def _epoch_entry_errors(entry, label, root, errors):
    if not isinstance(entry, dict):
        errors.append("%s is not a mapping" % label)
        return None
    for field in EPOCH_ENTRY_KEYS:
        if not str(entry.get(field) or "").strip():
            errors.append("%s declares no %s" % (label, field))
    rel = str(entry.get("record") or "").replace("\\", "/")
    sha = str(entry.get("sha256") or "")
    if sha and not SHA_RX.match(sha):
        errors.append("%s sha256 is not 64 lowercase hex" % label)
    ver = str(entry.get("epoch_version") or "")
    if ver and not VERSION_RX.match(ver):
        errors.append("%s epoch_version %r is not exact" % (label, ver))
    if not rel:
        return None
    route_problems = decision_route_problems(rel, label)
    if route_problems:
        errors.extend(route_problems)
        return None
    if not root:
        return None
    record, problems = load_epoch(rel, root, label, expected_sha=sha if SHA_RX.match(sha) else None)
    if problems:
        errors.extend(problems)
    if record is None:
        return None
    if str(record.get("decision_id") or "") != str(entry.get("decision_id") or ""):
        errors.append("%s names decision_id %r and the record carries %r — a pointer that names one "
                      "epoch and identifies another steers nothing"
                      % (label, entry.get("decision_id"), record.get("decision_id")))
    if ver and str(record.get("epoch_version") or "") != ver:
        errors.append("%s pins epoch_version %s and the record carries %r"
                      % (label, ver, record.get("epoch_version")))
    return record


def validate_default_selector(selector, root=None):
    """Everything structurally wrong with the current-default selector. Empty list = sound."""
    errors = []
    if not isinstance(selector, dict):
        return ["the current-default selector is not a mapping"]
    if selector.get("schema_type") != SELECTOR_SCHEMA:
        return []  # not ours
    for field in SELECTOR_REQUIRED:
        value = selector.get(field)
        if value is None or (isinstance(value, str) and not value.strip()):
            errors.append("the selector declares no %s" % field)
    sv = str(selector.get("selector_version") or "")
    if sv and not VERSION_RX.match(sv):
        errors.append("selector_version %r is not an exact major.minor.patch version" % sv)
    when = str(selector.get("recorded_on") or "")
    if when and not DATE_RX.match(when):
        errors.append("recorded_on %r is not an ISO date" % when)

    negative = selector.get("grants_no_authority")
    if not isinstance(negative, dict):
        errors.append("selector grants_no_authority is not a mapping")
    else:
        for key in SELECTOR_GRANT_KEYS:
            if key not in negative:
                errors.append("selector grants_no_authority omits %s" % key)
            elif negative.get(key) is not False:
                errors.append("selector grants_no_authority.%s is %r, not False — a pointer grants "
                              "nothing" % (key, negative.get(key)))
    if not isinstance(selector.get("human_reserved"), list) or not selector.get("human_reserved"):
        errors.append("the selector declares no human_reserved list")

    current = selector.get("current_epoch")
    _epoch_entry_errors(current, "current_epoch", root, errors)

    known = selector.get("known_epochs")
    if not isinstance(known, list):
        errors.append("known_epochs is not a list")
        return errors
    if not known:
        errors.append("known_epochs is empty — every recorded epoch stays listed")
        return errors
    seen = set()
    current_count = 0
    for index, entry in enumerate(known):
        _epoch_entry_errors(entry, "known_epochs[%d]" % index, root, errors)
        if not isinstance(entry, dict):
            continue
        eid = str(entry.get("decision_id") or "")
        if eid:
            if eid in seen:
                errors.append("known_epochs lists %r twice" % eid)
            seen.add(eid)
        status = str(entry.get("status") or "")
        if status not in EPOCH_STATUSES:
            errors.append("known_epochs[%d] status %r is not one of %s"
                          % (index, status, list(EPOCH_STATUSES)))
        if status == "current":
            current_count += 1
        if not str(entry.get("note") or "").strip():
            errors.append("known_epochs[%d] carries no note saying what that epoch changed" % index)
    if current_count != 1:
        errors.append("known_epochs marks %d epoch(s) current; exactly one is current" % current_count)
    if isinstance(current, dict):
        cid = str(current.get("decision_id") or "")
        match = [e for e in known if isinstance(e, dict)
                 and str(e.get("decision_id") or "") == cid]
        if not match:
            errors.append("current_epoch %r is not listed among the known epochs" % cid)
        else:
            entry = match[0]
            if str(entry.get("status") or "") != "current":
                errors.append("current_epoch %r is listed with status %r, not current"
                              % (cid, entry.get("status")))
            for field in ("record", "sha256", "epoch_version"):
                if str(entry.get(field) or "") != str(current.get(field) or ""):
                    errors.append("current_epoch %s disagrees with the known_epochs entry for %r — "
                                  "one epoch, one set of facts" % (field, cid))
    return errors


# ---------------------------------------------------------------------------------------------------
# the live pair
# ---------------------------------------------------------------------------------------------------

def validate_live(root=None):
    """Validate the selector and every epoch it lists, each at the depth its STATUS earns.

    ONE RULE, KEYED ON STATUS (V01-005A). Every listed epoch — current or superseded — is loaded
    DIGEST BEFORE CONTENT and held to its immutable identity and its complete internal grammar. What
    differs is whether the epoch's EXTERNAL pins are additionally required to equal the records
    standing in the repository TODAY:

      * the CURRENT default is validated with `root`, so its standing profile pins and, at epoch
        grammar %s, its Program runbook and policy pins must all still resolve and still match. This
        is the binding that decides what a NEW plan inherits, and it must be true now;
      * every SUPERSEDED epoch is validated with `root=None`, so its closed field set, named-human
        decider, closed effect and negative-authority mappings, governed vocabularies, honest
        evidence labels, and exact four-fact pin SHAPES are all still enforced, but its historical
        external pins are not required to equal today's records.

    WHY, stated plainly. An epoch is IMMUTABLE by construction, so a superseded record can never be
    brought back into agreement with a record that has moved on since — the only ways to clear such a
    finding would be to edit an immutable record or to stop listing it, and the selector's whole
    discipline is that a superseded epoch stays listed and stays on disk. Holding history to today's
    bytes therefore converts a permanent, unfixable historical fact into a standing error, which
    trains readers to ignore this check. `--live` answers "is the CURRENT DEFAULT healthy?" It is
    NOT a promise that every historical plan remains executable forever.

    WHAT THIS DOES NOT WEAKEN. A plan that BOUND a historical epoch still re-establishes full
    contextual authority against that exact epoch when it is used: the runtime seam calls
    `validate_owner_decision(record, root=..., self_rel=...)` — the same contextual form used here
    for the current default — so a plan bound to an unsound or drifted epoch still refuses. Nothing
    here is keyed to a decision id, a digest, an error string, a Program epoch, or whether a plan
    ever used the record; the only input is the status the selector records.
    """ % PROGRAM_EPOCH_VERSION
    base = root or ROOT
    errors = []
    path, problems = resolve_decision_path(SELECTOR_RECORD, base,
                                           "the Weekly Instructor Guide current-default selector")
    if problems:
        return problems
    try:
        selector = _load_yaml(path) or {}
    except (yaml.YAMLError, OSError, UnicodeDecodeError) as e:
        return ["the current-default selector is not readable YAML (%s)" % str(e).splitlines()[0]]
    if not isinstance(selector, dict) or selector.get("schema_type") != SELECTOR_SCHEMA:
        return ["%s is not a %s record" % (SELECTOR_RECORD, SELECTOR_SCHEMA)]
    errors += validate_default_selector(selector, root=base)

    # The pointer's own target is standing authority whatever the listing says. Reading BOTH the
    # status and the pointer keeps a mislabelled entry from lowering the bar on the live default;
    # validate_default_selector already refuses a listing and a pointer that disagree.
    pointer = selector.get("current_epoch")
    pointer_rel = ""
    if isinstance(pointer, dict):
        pointer_rel = str(pointer.get("record") or "").replace("\\", "/")

    for entry in (selector.get("known_epochs") or []):
        if not isinstance(entry, dict):
            continue
        rel = str(entry.get("record") or "").replace("\\", "/")
        sha = str(entry.get("sha256") or "")
        record, problems = load_epoch(rel, base, "epoch %s" % rel,
                                      expected_sha=sha if SHA_RX.match(sha) else None)
        if problems:
            errors += problems
        if record is None:
            continue
        standing = str(entry.get("status") or "") == CURRENT_STATUS or (rel and rel == pointer_rel)
        errors += ["epoch %s: %s" % (rel, e)
                   for e in validate_owner_decision(record, root=base if standing else None,
                                                    self_rel=rel)]
    return errors


def validate_path(path, root=None):
    """Validate ONE record, dispatching on its schema_type."""
    try:
        with io.open(path, encoding="utf-8") as fh:
            record = yaml.safe_load(fh)
    except yaml.YAMLError as e:
        return ["malformed YAML (%s)" % str(e).splitlines()[0]]
    except (OSError, UnicodeDecodeError) as e:
        return ["unreadable record: %s" % e]
    if not isinstance(record, dict):
        return ["record is not a mapping"]
    base = root or ROOT
    rel = None
    try:
        rel = os.path.relpath(os.path.abspath(path), base).replace(os.sep, "/")
    except ValueError:
        rel = None
    if record.get("schema_type") == SELECTOR_SCHEMA:
        return validate_default_selector(record, root=base)
    if record.get("schema_type") == DECISION_SCHEMA:
        return validate_owner_decision(record, root=base, self_rel=rel)
    return []


# ---------------------------------------------------------------------------------------------------
# self-test — structural only; the standing pair is measured by --live and by the dedicated validator
# ---------------------------------------------------------------------------------------------------

def _canonical_epoch():
    return {
        "schema_type": DECISION_SCHEMA,
        "decision_id": "weekly_instructor_guide_default_epoch_2099_01_01",
        "epoch_version": "0.1.0",
        "decision_maker": "Robin Vale",
        "decision_source": "explicit_decision_in_session",
        "decided_on": "2099-01-01",
        "recorded_by": "operating assistant session (self-test fixture)",
        "status": "recorded",
        "decision": "A wholly synthetic self-test epoch. It selects nothing on disk.",
        "standing_defaults": {
            "content_profile": {"profile": "template_profile:instructor_guide_weekly_guide",
                                "version": "0.6.0",
                                "record": "template_profiles/instructor_guide.weekly_guide.yml",
                                "sha256": "a" * 64},
            "print_profile": {"profile": "template_profile:instructor_guide_weekly_guide_print",
                              "version": "0.3.0",
                              "record": "template_profiles/instructor_guide.weekly_guide_print.yml",
                              "sha256": "b" * 64},
        },
        "decision_effects": {k: True for k in DECISION_EFFECT_KEYS},
        "product_direction": {
            "product": "One private instructor-facing weekly guide and its clean teacher PDF.",
            "layers": "one_week_overview_then_one_page_per_scheduled_meeting",
            "appendix": "A variable instructor-only extra-practice appendix with a per-meeting floor.",
            "audience_posture": "Instructors are expert reviewers.",
            "extent_posture": "condensation_over_exhaustiveness",
        },
        "evidence_posture": {
            "synthetic_kernel_evidence": "Every case behind this kernel is synthetic-fixture evidence.",
            "human_product_evidence": "A private pilot read as human product evidence; it is not "
                                      "validation evidence and certifies nothing.",
            "no_real_course_run": "There has been no real-course run of this path.",
        },
        "deferred_hardening_questions": ["approval attribution stays policy-attributed"],
        "human_reserved": ["approving each plan"],
        "grants_no_authority": {k: False for k in DECISION_GRANT_KEYS},
        "provenance": {"v2_source": "none", "v3_native": True, "disposition": "v3_native"},
        "limitations": "A recorded decision, not an authorization. It certifies nothing.",
    }


def _canonical_program_epoch():
    epoch = _canonical_epoch()
    epoch["decision_id"] = "weekly_instructor_guide_default_epoch_2099_01_02"
    epoch["epoch_version"] = PROGRAM_EPOCH_VERSION
    epoch["program_authority"] = {
        "program_id": PROGRAM_ID,
        "kernel_version": "0.3.0",
        "validation_scope": "synthetic_fixture_only",
        "runbook": {
            "id": PROGRAM_RECORD_SPECS["runbook"]["id"],
            "version": "0.3.0",
            "record": PROGRAM_RECORD_SPECS["runbook"]["record"],
            "sha256": "c" * 64,
        },
        "policy": {
            "id": PROGRAM_RECORD_SPECS["policy"]["id"],
            "version": "0.3.0",
            "record": PROGRAM_RECORD_SPECS["policy"]["record"],
            "sha256": "d" * 64,
        },
    }
    epoch["decision_effects"] = {k: True for k in PROGRAM_DECISION_EFFECT_KEYS}
    epoch["grants_no_authority"] = {k: False for k in PROGRAM_DECISION_GRANT_KEYS}
    return epoch


def _canonical_selector():
    entry = {
        "decision_id": "weekly_instructor_guide_default_epoch_2099_01_01",
        "epoch_version": "0.1.0",
        "record": "decisions/instructor_guide/weekly_instructor_guide_default_epoch.2099-01-01.yml",
        "sha256": "a" * 64,
    }
    return {
        "schema_type": SELECTOR_SCHEMA,
        "selector_version": "0.1.0",
        "recorded_by": "operating assistant session (self-test fixture)",
        "recorded_on": "2099-01-01",
        "current_epoch": dict(entry),
        "known_epochs": [dict(entry, status="current", note="the self-test epoch")],
        "human_reserved": ["opening a new default epoch"],
        "grants_no_authority": {k: False for k in SELECTOR_GRANT_KEYS},
        "limitations": "A pointer, not a decision.",
    }


# ---------------------------------------------------------------------------------------------------
# the live-scope regression — a wholly synthetic world in a temporary directory, removed on exit
# ---------------------------------------------------------------------------------------------------

_RG_CUR_REL = "decisions/instructor_guide/epoch_current.yml"
_RG_OLD_REL = "decisions/instructor_guide/epoch_historical.yml"
_RG_CONTENT_REL = "template_profiles/instructor_guide.weekly_guide.yml"
_RG_PRINT_REL = "template_profiles/instructor_guide.weekly_guide_print.yml"


def _rg_write(root, rel, textual):
    path = os.path.join(root, *rel.split("/"))
    folder = os.path.dirname(path)
    if folder and not os.path.isdir(folder):
        os.makedirs(folder)
    with io.open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(textual)
    return path


def _rg_digest(root, rel):
    return _file_digest(os.path.join(root, *rel.split("/")))


def _rg_seed(root):
    """The four records an epoch pins: both profiles and both Program authority records."""
    _rg_write(root, _RG_CONTENT_REL,
              "id: template_profile:instructor_guide_weekly_guide\n"
              "template_kind: " + CONTENT_TEMPLATE_KIND + "\n"
              'version: "0.6.0"\n'
              "surface: private\n"
              "lifecycle: active\n"
              "selection_decision_ref: " + _RG_CUR_REL + "\n")
    _rg_write(root, _RG_PRINT_REL,
              "id: template_profile:instructor_guide_weekly_guide_print\n"
              "template_kind: " + PRINT_TEMPLATE_KIND + "\n"
              'version: "0.3.0"\n'
              "surface: private\n"
              "lifecycle: active\n"
              "selection_decision_ref: " + _RG_CUR_REL + "\n")
    _rg_write(root, PROGRAM_RECORD_SPECS["runbook"]["record"],
              "id: " + PROGRAM_RECORD_SPECS["runbook"]["id"] + "\n"
              'version: "0.3.0"\n'
              "runnable: true\n"
              "lifecycle: active\n"
              "execution_classification: operator_guided\n")
    _rg_write(root, PROGRAM_RECORD_SPECS["policy"]["record"],
              "id: " + PROGRAM_RECORD_SPECS["policy"]["id"] + "\n"
              'version: "0.3.0"\n'
              "lifecycle: active\n")


def _rg_pair(root, program=True):
    """(current, historical) epoch mappings. The historical one's EXTERNAL pins are already stale."""
    if program:
        current = copy.deepcopy(_canonical_program_epoch())
    else:
        current = copy.deepcopy(_canonical_epoch())
    current["decision_id"] = "weekly_instructor_guide_default_epoch_2099_02_02"
    current["standing_defaults"]["content_profile"]["sha256"] = _rg_digest(root, _RG_CONTENT_REL)
    current["standing_defaults"]["print_profile"]["sha256"] = _rg_digest(root, _RG_PRINT_REL)
    if program:
        pa = current["program_authority"]
        pa["runbook"]["sha256"] = _rg_digest(root, PROGRAM_RECORD_SPECS["runbook"]["record"])
        pa["policy"]["sha256"] = _rg_digest(root, PROGRAM_RECORD_SPECS["policy"]["record"])
    historical = copy.deepcopy(current)
    historical["decision_id"] = "weekly_instructor_guide_default_epoch_2099_02_01"
    # exactly the shape of the real defect: sound identity and grammar, external pins that no
    # longer equal today's records and, the record being immutable, never can again.
    historical["standing_defaults"]["content_profile"]["sha256"] = "a" * 64
    if program:
        historical["program_authority"]["runbook"]["sha256"] = "e" * 64
        historical["program_authority"]["policy"]["sha256"] = "f" * 64
    return current, historical


def _rg_lay(root, current, historical, cur_over=None, old_over=None):
    """Write both epochs and the selector that lists them. Returns the selector mapping."""
    _rg_write(root, _RG_CUR_REL, yaml.safe_dump(current, sort_keys=True, allow_unicode=True))
    _rg_write(root, _RG_OLD_REL, yaml.safe_dump(historical, sort_keys=True, allow_unicode=True))
    cur_entry = {"decision_id": current["decision_id"],
                 "epoch_version": current["epoch_version"],
                 "record": _RG_CUR_REL,
                 "sha256": _rg_digest(root, _RG_CUR_REL)}
    old_entry = {"decision_id": historical["decision_id"],
                 "epoch_version": historical["epoch_version"],
                 "record": _RG_OLD_REL,
                 "sha256": _rg_digest(root, _RG_OLD_REL)}
    if cur_over:
        cur_entry.update(cur_over)
    if old_over:
        old_entry.update(old_over)
    selector = {
        "schema_type": SELECTOR_SCHEMA,
        "selector_version": "0.1.0",
        "recorded_by": "operating assistant session (live-scope regression fixture)",
        "recorded_on": "2099-01-01",
        "current_epoch": dict(cur_entry),
        "known_epochs": [dict(cur_entry, status=CURRENT_STATUS, note="the live default"),
                         dict(old_entry, status="superseded", note="immutable history")],
        "human_reserved": ["opening a new default epoch"],
        "grants_no_authority": {k: False for k in SELECTOR_GRANT_KEYS},
    }
    _rg_write(root, SELECTOR_RECORD, yaml.safe_dump(selector, sort_keys=True, allow_unicode=True))
    return selector


def _rg_remove(root):
    def _force(func, path, _exc):
        try:
            os.chmod(path, stat.S_IWRITE)
            func(path)
        except OSError:
            pass
    shutil.rmtree(root, onerror=_force)


def live_scope_regression():
    """Prove the status-scoped rule, in a temp world this checker builds and removes itself."""
    errs = []
    root = tempfile.mkdtemp(prefix="wig_da_scope_")
    try:
        _rg_seed(root)
        current, historical = _rg_pair(root)

        # 1. THE POINT: a superseded epoch whose external pins no longer match today's records is
        #    sound history, and must not make the current default read as unhealthy.
        _rg_lay(root, current, historical)
        found = validate_live(root)
        if found:
            errs.append("live-scope: a superseded epoch with stale external pins failed --live: %r"
                        % found[:3])

        # 2. ...and the rule is not keyed to Program epochs: the same holds at epoch grammar 0.1.0.
        plain_cur, plain_old = _rg_pair(root, program=False)
        _rg_lay(root, plain_cur, plain_old)
        found = validate_live(root)
        if found:
            errs.append("live-scope: the rule is Program-specific; a 0.1.0 historical epoch failed "
                        "--live: %r" % found[:3])

        # 3. The CURRENT default is still held to today's records — both pin families.
        broken = copy.deepcopy(current)
        broken["standing_defaults"]["content_profile"]["sha256"] = "a" * 64
        _rg_lay(root, broken, historical)
        if not validate_live(root):
            errs.append("live-scope: a current epoch with a stale standing PROFILE pin passed")
        broken = copy.deepcopy(current)
        broken["program_authority"]["policy"]["sha256"] = "e" * 64
        _rg_lay(root, broken, historical)
        if not validate_live(root):
            errs.append("live-scope: a current epoch with a stale PROGRAM POLICY pin passed")

        # 4. A superseded epoch still fails on immutable identity and on internal grammar.
        _rg_lay(root, current, historical)
        with io.open(os.path.join(root, *_RG_OLD_REL.split("/")), "a", encoding="utf-8",
                     newline="\n") as fh:
            fh.write("\n# a byte that drifted after the selector pinned it\n")
        if not validate_live(root):
            errs.append("live-scope: a superseded epoch whose immutable bytes drifted passed")

        _rg_lay(root, current, historical,
                old_over={"decision_id": "weekly_instructor_guide_default_epoch_2099_12_31"})
        if not validate_live(root):
            errs.append("live-scope: a superseded epoch listed under the wrong identity passed")

        _rg_lay(root, current, historical, old_over={"epoch_version": "0.9.9"})
        if not validate_live(root):
            errs.append("live-scope: a superseded epoch listed at the wrong grammar version passed")

        for label, mutate in (
                ("nothing human-reserved", lambda m: m.update({"human_reserved": []})),
                ("an effect recorded as false",
                 lambda m: m["decision_effects"].update({"runbook_activation": False})),
                ("a machine decider",
                 lambda m: m.update({"decision_maker": "operating assistant session"})),
                ("an ungoverned extent posture",
                 lambda m: m["product_direction"].update({"extent_posture": "exhaustive"})),
                ("synthetic evidence relabelled",
                 lambda m: m["evidence_posture"].update(
                     {"synthetic_kernel_evidence": "proven against live courses"})),
                ("a pin without a digest",
                 lambda m: m["standing_defaults"]["content_profile"].pop("sha256")),
                ("an unknown Program effect",
                 lambda m: m["decision_effects"].update({"automatic_execution": True}))):
            malformed = copy.deepcopy(historical)
            mutate(malformed)
            _rg_lay(root, current, malformed)
            if not validate_live(root):
                errs.append("live-scope: a superseded epoch with %s passed" % label)

        _rg_lay(root, current, historical,
                old_over={"record": "decisions/../scripts/_weekly_instructor_guide.py"})
        if not validate_live(root):
            errs.append("live-scope: a superseded epoch on an escaping route passed")

        # 5. THE SEAM: the historical epoch --live tolerates is still fully contextually validated
        #    by the exact call a bound plan makes, so such a plan still refuses.
        _rg_lay(root, current, historical)
        record, problems = load_epoch(_RG_OLD_REL, root, "the bound historical epoch")
        if problems or record is None:
            errs.append("live-scope: the historical epoch did not load for the seam case: %r"
                        % problems[:2])
        else:
            if not validate_owner_decision(record, root=root, self_rel=_RG_OLD_REL):
                errs.append("live-scope: a plan bound to the stale historical epoch would NOT "
                            "refuse — contextual validation was weakened, not scoped")
        record, problems = load_epoch(_RG_CUR_REL, root, "the current epoch")
        if problems or record is None:
            errs.append("live-scope: the current epoch did not load: %r" % problems[:2])
        elif validate_owner_decision(record, root=root, self_rel=_RG_CUR_REL):
            errs.append("live-scope: the sound current epoch failed contextual validation")

        # 6. The status vocabulary stays exactly two words.
        if EPOCH_STATUSES != ("current", "superseded"):
            errs.append("live-scope: the epoch status vocabulary grew beyond current/superseded")
    finally:
        _rg_remove(root)
    return errs


def self_test():
    errs = []

    epoch = _canonical_epoch()
    findings = validate_owner_decision(epoch)        # root=None: structure only, no disk binding
    if findings:
        errs.append("the canonical self-test epoch does not validate: %r" % findings[:3])
    program_epoch = _canonical_program_epoch()
    findings = validate_owner_decision(program_epoch)
    if findings:
        errs.append("the canonical Program-selection epoch does not validate: %r" % findings[:3])
    selector = _canonical_selector()
    findings = validate_default_selector(selector)   # root=None: structure only
    if findings:
        errs.append("the canonical self-test selector does not validate: %r" % findings[:3])
    # The two ADDITIVE direction words (CURR-WEEKLY-GUIDE-TEACHING-FORMAT-V01-001) are governed words
    # an epoch may carry; the first words still validate, and an ungoverned word still refuses.
    teaching_epoch = _canonical_epoch()
    teaching_epoch["product_direction"] = dict(
        teaching_epoch["product_direction"],
        layers="one_week_overview_then_one_section_per_learning_objective",
        extent_posture="teachable_as_written_over_condensation")
    findings = validate_owner_decision(teaching_epoch)
    if findings:
        errs.append("an epoch carrying the teaching format's direction words does not validate: %r"
                    % findings[:3])
    for key, word in (("layers", "one_week_overview_then_one_section_per_scheduled_meeting"),
                      ("extent_posture", "teachable_as_written")):
        probe = _canonical_epoch()
        probe["product_direction"] = dict(probe["product_direction"], **{key: word})
        if not validate_owner_decision(probe):
            errs.append("an ungoverned %s word %r was admitted" % (key, word))

    epoch_mutations = {
        "a machine decider": lambda m: m.update({"decision_maker": "operating assistant session"}),
        "recorder is the decider": lambda m: m.update({"recorded_by": m["decision_maker"]}),
        "a status other than recorded": lambda m: m.update({"status": "proposed"}),
        "a non-exact epoch_version": lambda m: m.update({"epoch_version": "0.1"}),
        "a malformed decided_on": lambda m: m.update({"decided_on": "January 2099"}),
        "a decision_id outside the vocabulary": lambda m: m.update({"decision_id": "Epoch One!"}),
        "an authority granted": lambda m: m["grants_no_authority"].update({"real_course_run": True}),
        "a missing negative-authority key": lambda m: m["grants_no_authority"].pop(
            "instructor_guide_program"),
        "the whole-course program authority granted": lambda m: m["grants_no_authority"].update(
            {"instructor_guide_program": True}),
        "no content profile selected": lambda m: m["standing_defaults"].pop("content_profile"),
        "no print profile selected": lambda m: m["standing_defaults"].pop("print_profile"),
        "half a pair selected": lambda m: m["standing_defaults"].update({"print_profile": {}}),
        "a profile pinned without a version": lambda m: m["standing_defaults"]["content_profile"].pop(
            "version"),
        # --- V01-019A repair B: the pin is FOUR facts, and its grammar is closed ------------------
        "a profile pinned without a record path": lambda m: m["standing_defaults"]
        ["content_profile"].pop("record"),
        "a profile pinned without a digest": lambda m: m["standing_defaults"]["content_profile"].pop(
            "sha256"),
        "a print profile pinned without a digest": lambda m: m["standing_defaults"]
        ["print_profile"].pop("sha256"),
        "an unknown field on a standing pin": lambda m: m["standing_defaults"]["content_profile"]
        .update({"mood": "hopeful"}),
        # --- V01-019A repair C: both closed mappings ---------------------------------------------
        "no decision_effects at all": lambda m: m.pop("decision_effects"),
        "decision_effects not a mapping": lambda m: m.update({"decision_effects": "activated"}),
        "an effect recorded as false": lambda m: m["decision_effects"].update(
            {"runbook_activation": False}),
        "an effect dropped": lambda m: m["decision_effects"].pop("content_profile_selection"),
        "an ungoverned effect added": lambda m: m["decision_effects"].update(
            {"real_course_execution": True}),
        "an ungoverned withheld authority": lambda m: m["grants_no_authority"].update(
            {"something_else": False}),
        "the plan-approval authority granted": lambda m: m["grants_no_authority"].update(
            {"weekly_instructor_guide_plan_approval": True}),
        "a write granted from default resolution": lambda m: m["grants_no_authority"].update(
            {"write_from_default_resolution": True}),
        "the LMS authority granted": lambda m: m["grants_no_authority"].update(
            {"lms_action": True}),
        "a non-exact profile version": lambda m: m["standing_defaults"]["content_profile"].update(
            {"version": "0.6"}),
        "a profile id outside the vocabulary": lambda m: m["standing_defaults"]["content_profile"]
        .update({"profile": "instructor_guide_weekly_guide"}),
        "an ungoverned layer direction": lambda m: m["product_direction"].update(
            {"layers": "one_page_per_week"}),
        "an ungoverned extent posture": lambda m: m["product_direction"].update(
            {"extent_posture": "exhaustive_coverage"}),
        "no audience posture": lambda m: m["product_direction"].pop("audience_posture"),
        "no appendix posture": lambda m: m["product_direction"].pop("appendix"),
        "synthetic evidence relabelled": lambda m: m["evidence_posture"].update(
            {"synthetic_kernel_evidence": "The kernel is fully proven against live courses."}),
        "the product pilot promoted to validation": lambda m: m["evidence_posture"].update(
            {"human_product_evidence": "The pilot validates the kernel end to end."}),
        "the pilot not named product evidence": lambda m: m["evidence_posture"].update(
            {"human_product_evidence": "A pilot was read; it is not validation evidence."}),
        "a real-course run implied": lambda m: m["evidence_posture"].update(
            {"no_real_course_run": "The path has been exercised on a live course."}),
        "an evidence key dropped": lambda m: m["evidence_posture"].pop("no_real_course_run"),
        "nothing deferred": lambda m: m.update({"deferred_hardening_questions": []}),
        "a blank deferred question": lambda m: m.update({"deferred_hardening_questions": ["  "]}),
        "nothing human-reserved": lambda m: m.update({"human_reserved": []}),
        "no limitations": lambda m: m.pop("limitations"),
        "no provenance": lambda m: m.pop("provenance"),
        "no decision prose": lambda m: m.pop("decision"),
    }
    for name, mutate in epoch_mutations.items():
        m = copy.deepcopy(epoch)
        try:
            mutate(m)
        except Exception as e:  # noqa: BLE001
            errs.append("epoch mutation %s failed to apply: %s" % (name, e))
            continue
        if not validate_owner_decision(m):
            errs.append("epoch mutation not caught: %s" % name)

    program_epoch_mutations = {
        "missing Program authority": lambda m: m.pop("program_authority"),
        "wrong Program id": lambda m: m["program_authority"].update({"program_id": "another"}),
        "non-synthetic evidence relabel": lambda m: m["program_authority"].update(
            {"validation_scope": "real_course_validated"}),
        "missing Program effect": lambda m: m["decision_effects"].pop(
            "instructor_guide_program_selection"),
        "unknown Program effect": lambda m: m["decision_effects"].update(
            {"automatic_program_execution": True}),
        "missing Program-plan denial": lambda m: m["grants_no_authority"].pop(
            "instructor_guide_program_plan_approval"),
        "wrong runbook path": lambda m: m["program_authority"]["runbook"].update(
            {"record": "runbooks/authoring/weekly_instructor_guide.yml"}),
        "missing policy digest": lambda m: m["program_authority"]["policy"].pop("sha256"),
    }
    for name, mutate in program_epoch_mutations.items():
        m = copy.deepcopy(program_epoch)
        try:
            mutate(m)
        except Exception as e:  # noqa: BLE001
            errs.append("Program epoch mutation %s failed to apply: %s" % (name, e))
            continue
        if not validate_owner_decision(m):
            errs.append("Program epoch mutation not caught: %s" % name)

    selector_mutations = {
        "an empty known_epochs": lambda m: m.update({"known_epochs": []}),
        "known_epochs is not a list": lambda m: m.update({"known_epochs": "an epoch"}),
        "no current epoch": lambda m: m.pop("current_epoch"),
        "two current epochs": lambda m: m["known_epochs"].append(
            dict(m["known_epochs"][0], decision_id="another_epoch", status="current")),
        "no epoch marked current": lambda m: m["known_epochs"].__setitem__(
            0, dict(m["known_epochs"][0], status="superseded")),
        "a duplicate epoch id": lambda m: m["known_epochs"].append(
            dict(m["known_epochs"][0], status="superseded")),
        "an unknown epoch status": lambda m: m["known_epochs"].__setitem__(
            0, dict(m["known_epochs"][0], status="retired")),
        "an epoch listed with no note": lambda m: m["known_epochs"][0].pop("note"),
        "a current epoch absent from known_epochs": lambda m: m["current_epoch"].update(
            {"decision_id": "an_epoch_nobody_lists"}),
        "a current epoch whose digest disagrees": lambda m: m["current_epoch"].update(
            {"sha256": "b" * 64}),
        "a current epoch whose path disagrees": lambda m: m["current_epoch"].update(
            {"record": "decisions/instructor_guide/somewhere_else.yml"}),
        "a current epoch whose version disagrees": lambda m: m["current_epoch"].update(
            {"epoch_version": "0.2.0"}),
        "a short digest": lambda m: m["current_epoch"].update({"sha256": "abc"}),
        "an uppercase digest": lambda m: m["current_epoch"].update({"sha256": "A" * 64}),
        "an epoch outside the governed route": lambda m: m["current_epoch"].update(
            {"record": "template_profiles/instructor_guide.weekly_guide.yml"}),
        "an escaping epoch route": lambda m: m["current_epoch"].update(
            {"record": "decisions/../scripts/_weekly_instructor_guide.py"}),
        "a backslash epoch route": lambda m: m["current_epoch"].update(
            {"record": "decisions\\instructor_guide\\epoch.yml"}),
        "an absolute epoch route": lambda m: m["current_epoch"].update(
            {"record": "/etc/epoch.yml"}),
        "an epoch route that is not YAML": lambda m: m["current_epoch"].update(
            {"record": "decisions/instructor_guide/epoch.txt"}),
        "an authority granted": lambda m: m["grants_no_authority"].update(
            {"profile_activation": True}),
        "a missing negative-authority key": lambda m: m["grants_no_authority"].pop(
            "operating_authorization"),
        "a non-exact selector_version": lambda m: m.update({"selector_version": "0.1"}),
        "a malformed recorded_on": lambda m: m.update({"recorded_on": "yesterday"}),
        "nothing human-reserved": lambda m: m.update({"human_reserved": []}),
    }
    for name, mutate in selector_mutations.items():
        m = copy.deepcopy(selector)
        try:
            mutate(m)
        except Exception as e:  # noqa: BLE001
            errs.append("selector mutation %s failed to apply: %s" % (name, e))
            continue
        if not validate_default_selector(m):
            errs.append("selector mutation not caught: %s" % name)

    # A record of another family's schema is not ours and must be passed over, not judged.
    if validate_owner_decision({"schema_type": "course_draft_owner_decision"}):
        errs.append("a foreign decision schema was judged rather than passed over")
    if validate_default_selector({"schema_type": "course_draft_default_selector"}):
        errs.append("a foreign selector schema was judged rather than passed over")

    # The governed route refuses lexically, before any filesystem touch.
    for bad in ("template_profiles/x.yml", "decisions/../x.yml", "/decisions/x.yml",
                "decisions\\x.yml", "decisions", ""):
        if not decision_route_problems(bad, "a route"):
            errs.append("the governed decision route accepted %r" % bad)
    if decision_route_problems("decisions/instructor_guide/epoch.yml", "a route"):
        errs.append("the governed decision route refused a plain in-route record")

    errs += live_scope_regression()
    return errs


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--path", help="an epoch or current-default selector YAML to validate")
    parser.add_argument("--live", action="store_true",
                        help="validate the repository's standing selector and every epoch it lists")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args(argv)
    if args.self_test:
        errs = self_test()
        for e in errs:
            print("SELF-TEST FAIL: %s" % e)
        print("check_weekly_instructor_guide_default_authority self-test: %s"
              % ("FAIL" if errs else "OK"))
        return 1 if errs else 0
    if args.live:
        errs = validate_live()
        print(CHECK_ID)
        for e in errs:
            print("  ERROR: %s" % e)
        print("RESULT: %d ERROR" % len(errs))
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
