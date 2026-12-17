#!/usr/bin/env python3
"""check:course_draft_starting_configuration — structural check of the Course Draft starting configurations.

WHAT THIS GOVERNS. The record kind `course_draft_starting_configuration`
(contract:course_draft_starting_configuration, mission CURR-SYLLABUS-TO-PLAN-V01-001, 2026-09-26; lifecycle active
since the ordinary route's owner activation of 2026-09-27): a small, versioned, immutable starting point for ONE
course's Course Draft plan, kept one file per version at starting_configurations/<configuration_id>.<version>.yml. A
course CHOOSES a configuration through a decision in its offering record that names the file by path and raw
SHA-256. A configuration is never a standing
default: no selector, epoch, or profile resolver reads the folder, and a successor is a new file beside the old
one, never an edit.

WHAT THIS CHECK MEASURES (structure only; it reads files, decides nothing, and writes nothing):
  * the CLOSED grammar at every level — the top-level keys, `settings` (instructional baseline and site
    presentation by profile id and exact version, modifiers with a one-slot reason template, the family shape
    with its lab baseline exactly when labs are used, proposed unit-exception kinds, the unit rule),
    `supersedes`, `human_reserved`, `grants_no_authority`, and `provenance`; an unknown key refuses by name;
  * the FORBIDDEN categories — a key naming a syllabus fact, identity, term, section, instructor, calendar date,
    assessment setting or weight, source posture, target or delivery root, or anything for the Assessment
    Program or Instructor Guide workflows refuses with that reason, wherever it appears;
  * `standing: false` and `chosen: per_course` exactly, and every grants_no_authority flag exactly false;
  * reason templates: exactly one {slot} and no other brace (reason_slot), and what counts as a completed
    reason (completes_template) for the modules that bind a configuration to a record;
  * with a repository root: every named profile resolves under control_profiles/ or template_profiles/ at its
    exact version, active or supported, never a synthetic-fixture composition, and of the kind its slot needs;
    every modifier is one the selected baseline records; every proposed exception kind is one it recognizes; a
    lab shape's site presentation carries a navigation section for the instructional_labs family, and a
    notes-only one requires no family;
  * configuration_problems: a governed file's route, path safety (no traversal, absolute or drive path,
    backslash, symlink or junction), raw SHA-256 against a bound digest, UTF-8 LF bytes, and the file name
    <configuration_id>.<version>.yml.

Choosing a configuration in a record, deriving a plan request from it, and re-deriving a bound plan at
resolution, production, revision, and rerender belong to scripts/_course_offering_interpretation.py and the
Course Draft kernel (scripts/_course_draft.py). Evidence, not certification: a clean result says a
configuration is well formed and names profiles that stand at the versions it pins; it says nothing about
whether it suits a course, and choosing one stays a human decision. Exit 0 = clean.
"""
import argparse
import copy
import glob
import hashlib
import io
import os
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import yaml  # noqa: E402

import authoring_draft_grant as _adg  # noqa: E402  (file_digest, _ancestors, _link_like — shared, not rebuilt)
import check_course_draft_plan_structure as _plan  # noqa: E402  (_profile_record, FORBIDDEN_PROFILES, EXCEPTION_KINDS)

ROOT = os.path.dirname(HERE)
CHECK_ID = "check:course_draft_starting_configuration"
SCHEMA = "course_draft_starting_configuration"
CONFIG_ROUTE = "starting_configurations/"
FIXTURES = os.path.join(ROOT, "examples", "course_draft_starting_configuration_fixtures")
BAD_FIXTURES = os.path.join(FIXTURES, "bad")

# The initial set (DESIGN.md section 2(2) of the mission). The self-test requires each of them to stand.
INITIAL_IDS = ("course_draft_p1_lecture_without_labs", "course_draft_p2_lecture_three_credit_hybrid",
               "course_draft_p3_two_credit_hybrid_studio", "course_draft_p4_lab_led",
               "course_draft_p5_lecture_with_companion_labs")
# The neutral v1.0 successors (CURR-HARNESS-V1-AUDIT-FIX-001, decision D1, Matt Hester's approval of 2026-12-12): the
# self-test requires each to stand, sound, and to name a predecessor that stands.
NEUTRAL_V1_CONFIGURATIONS = (
    "starting_configurations/course_draft_p1_lecture_without_labs.0.3.0.yml",
    "starting_configurations/course_draft_p2_lecture_three_credit_hybrid.0.3.0.yml",
    "starting_configurations/course_draft_p3_two_credit_hybrid_studio.0.3.0.yml",
    "starting_configurations/course_draft_p4_lab_led.0.3.0.yml",
    "starting_configurations/course_draft_p5_lecture_with_companion_labs.0.3.0.yml",
    "starting_configurations/course_draft_p1_lecture_without_labs_reference.0.2.0.yml",
    "starting_configurations/course_draft_p4_lab_led_reference.0.2.0.yml",
    "starting_configurations/course_draft_p5_lecture_with_companion_labs_reference.0.2.0.yml",
)

# --- the closed grammar ---------------------------------------------------------------------------------
TOP_LEVEL_KEYS = ("schema_type", "configuration_id", "version", "title", "description", "standing", "chosen",
                  "settings", "supersedes", "human_reserved", "grants_no_authority", "provenance")
SETTINGS_KEYS = ("instructional_baseline", "site_presentation", "modifiers", "family_shape",
                 "proposed_exception_kinds", "unit_rule")
PIN_KEYS = ("profile", "version")
MODIFIER_KEYS = ("modifier_id", "reason_template")
FAMILY_SHAPE_KEYS = ("shape", "lab_baseline")
SUPERSEDES_KEYS = ("path", "sha256")
PROVENANCE_KEYS = ("v2_source", "v3_native", "disposition", "doctrine_source")
CHOSEN = "per_course"

SHAPES = ("notes_only", "lab_led", "notes_with_companion_labs")
LAB_SHAPES = ("lab_led", "notes_with_companion_labs")
LAB_FAMILY = "instructional_labs"
# The artifact families each shape's plans declare (contract:course_draft_instructional_lab, unit_families).
SHAPE_FAMILIES = {"notes_only": ("weekly_notes",), "lab_led": (LAB_FAMILY,),
                  "notes_with_companion_labs": ("weekly_notes", LAB_FAMILY)}
UNIT_RULES = ("one_unit_per_syllabus_unit", "one_unit_per_week")
EXCEPTION_KINDS = tuple(_plan.EXCEPTION_KINDS)  # the plan grammar's kinds, reused, not restated
NO_AUTHORITY_KEYS = ("standing_default", "selector_repoint", "course_plan_approval", "real_course_run",
                     "publication", "release")
# Keys a configuration may never carry, anywhere (design 6.4 as amended by the mission's CONTROL.md 3C).
FORBIDDEN_KEYS = ("syllabus_facts", "syllabus", "course", "course_id", "title_override", "identity",
                  "presentation_identity", "term", "section", "offering", "instructor", "calendar", "start_date",
                  "end_date", "dates", "credits", "credit_hours", "delivery_mode", "delivery_pattern",
                  "meeting_pattern", "assessment", "assessments", "weights", "grading", "source_posture",
                  "open_sources", "sources", "target_root", "delivery_root", "assessment_program",
                  "instructor_guide", "outcomes", "units", "audience", "constraints")
FORBIDDEN_REASON = ("a syllabus fact, identity, term, section, instructor, calendar date, assessment setting or "
                    "weight, source posture, target or delivery root, or anything for the Assessment Program or "
                    "Instructor Guide workflows")
# The lifecycles the Course Draft kernel resolves (scripts/_course_draft.py _LIVE_LIFECYCLES holds the same).
ADMITTED_LIFECYCLES = ("active", "supported")

CONFIGURATION_ID_RX = re.compile(r"^[a-z0-9][a-z0-9_]{2,80}$")
VERSION_RX = re.compile(r"^[0-9]+\.[0-9]+\.[0-9]+$")
MODIFIER_ID_RX = re.compile(r"^[a-z][a-z0-9_]{1,63}$")
FILE_NAME_RX = re.compile(r"^[a-z0-9][a-z0-9_]{2,80}\.[0-9]+\.[0-9]+\.[0-9]+\.yml$")
SHA_RX = re.compile(r"^[0-9a-f]{64}$")
SLOT_RX = re.compile(r"\{[^{}]+\}")
DRIVE_RX = re.compile(r"^[A-Za-z]:")
TITLE_MAX = 120
DESCRIPTION_MAX = 800
TEMPLATE_MIN, TEMPLATE_MAX = 12, 300
COMPLETION_MIN = 3
# A fill that completes nothing: a placeholder word, or (checked separately) marks with no letter or digit, or the
# slot's own words copied without their braces.
PLACEHOLDER_FILLS = ("tbd", "tba", "todo", "to do", "to be decided", "to be determined", "xxx", "n/a", "etc")


def load_record(path):
    """One configuration file, parsed (yaml.safe_load, UTF-8). An empty file loads as an empty mapping."""
    with io.open(path, encoding="utf-8") as fh:
        record = yaml.safe_load(fh)
    return {} if record is None else record


# =====================================================================================================
# reason templates
# =====================================================================================================
def _single_line(text):
    return isinstance(text, str) and not any(ord(ch) < 32 for ch in text)


def reason_slot(template):
    """The ONE slot of a reason template, braces included ("{...}"), or None when the template does not hold
    exactly one non-blank slot and no other brace."""
    if not isinstance(template, str):
        return None
    slots = list(SLOT_RX.finditer(template))
    if len(slots) != 1:
        return None
    slot = slots[0]
    rest = template[:slot.start()] + template[slot.end():]
    if "{" in rest or "}" in rest or not slot.group(0)[1:-1].strip():
        return None
    return slot.group(0)


def _collapse(text):
    return " ".join(text.split())


def _plain_words(text):
    return " ".join(re.sub(r"[^\w\s/]", " ", text.casefold()).split())


def completes_template(template, text):
    """True when `text` is the template with its one slot replaced by a completion: at least three characters
    of text with no brace and no line break, holding a letter or digit, and neither a placeholder
    (PLACEHOLDER_FILLS) nor the slot's own words. Both sides are compared with whitespace runs collapsed to one
    space."""
    slot = reason_slot(template)
    if slot is None or not _single_line(template) or not isinstance(text, str):
        return False
    if "\n" in text or "\r" in text or "\x00" in text:
        return False
    start = template.index(slot)
    prefix, suffix = _collapse(template[:start] + "\x00" + template[start + len(slot):]).split("\x00")
    given = _collapse(text)
    if len(given) < len(prefix) + len(suffix) or not given.startswith(prefix) or not given.endswith(suffix):
        return False
    fill = given[len(prefix):len(given) - len(suffix)].strip()
    if len(fill) < COMPLETION_MIN or "{" in fill or "}" in fill or not re.search(r"[^\W_]", fill):
        return False
    return _plain_words(fill) not in PLACEHOLDER_FILLS and _plain_words(fill) != _plain_words(slot[1:-1])


# =====================================================================================================
# the record grammar
# =====================================================================================================
def _closed(mapping, keys, where, errors):
    for key in mapping:
        if key not in keys:
            errors.append("%s carries unknown key %r - the starting-configuration grammar is closed"
                          % (where, key))
    for key in keys:
        if key not in mapping:
            errors.append("%s declares no %s" % (where, key))


def _forbidden(node, where, found):
    if isinstance(node, dict):
        for key, value in node.items():
            here = "%s.%s" % (where, key) if where else str(key)
            if str(key) in FORBIDDEN_KEYS:
                found.append((str(key), here))
            _forbidden(value, here, found)
    elif isinstance(node, list):
        for index, item in enumerate(node):
            _forbidden(item, "%s[%d]" % (where, index), found)


def _pin_errors(where, pin, id_prefix, errors):
    """Structural errors of one {profile, version} selection; True when it can be resolved."""
    if not isinstance(pin, dict):
        errors.append("%s is not a mapping {profile, version}" % where)
        return False
    before = len(errors)
    _closed(pin, PIN_KEYS, where, errors)
    profile, version = pin.get("profile"), pin.get("version")
    if profile in _plan.FORBIDDEN_PROFILES:
        errors.append("%s selects %s, a synthetic-fixture composition a real-course Course Draft may never "
                      "select (check_course_draft_plan_structure.FORBIDDEN_PROFILES)" % (where, profile))
    if not isinstance(profile, str) or not profile.startswith(id_prefix) or len(profile) <= len(id_prefix):
        errors.append("%s.profile %r is not a %s id" % (where, profile, id_prefix.rstrip(":")))
    if not isinstance(version, str) or not VERSION_RX.match(version):
        errors.append("%s.version %r is not an exact version string N.N.N (quoted)" % (where, version))
    return len(errors) == before


def _route_problems(rel_path, what):
    """Why `rel_path` is not a safe path to one configuration file ([] when it is)."""
    if not isinstance(rel_path, str) or not rel_path.strip():
        return ["%s %r is not a path" % (what, rel_path)]
    problems = []
    if "\\" in rel_path:
        problems.append("%s %r uses a backslash; configuration paths are forward-slash and repository-relative"
                        % (what, rel_path))
    if rel_path.startswith("/") or DRIVE_RX.match(rel_path) or os.path.isabs(rel_path):
        problems.append("%s %r is absolute or drive-qualified; configuration paths are repository-relative"
                        % (what, rel_path))
    parts = rel_path.split("/")
    if any(part in ("", ".", "..") for part in parts):
        problems.append("%s %r carries a traversal or empty segment" % (what, rel_path))
    if not rel_path.startswith(CONFIG_ROUTE) or len(parts) != 2:
        problems.append("%s %r is not a file directly under %s" % (what, rel_path, CONFIG_ROUTE))
    elif not FILE_NAME_RX.match(parts[1]):
        problems.append("%s %r is not named <configuration_id>.<version>.yml" % (what, rel_path))
    return problems


def _version_tuple(version):
    return tuple(int(part) for part in version.split("."))


def validate_configuration(record, root=None, _lookup=None):
    """Everything wrong with one starting configuration. Empty list = sound.

    With `root` (a repository root), every named profile is resolved on disk and judged for its slot, and a
    predecessor named by `supersedes` is re-measured. `_lookup` is a private memo of profile lookups, shared by
    the self-test only (the disk does not change while it runs); every other caller reads afresh.
    """
    if not isinstance(record, dict):
        return ["the starting configuration is not a mapping"]
    errors = []
    _closed(record, TOP_LEVEL_KEYS, "the configuration", errors)
    found = []
    _forbidden(record, "", found)
    for key, where in found:
        errors.append("a starting configuration may never set %s (%s) - found at %s" % (key, FORBIDDEN_REASON, where))

    if "schema_type" in record and record.get("schema_type") != SCHEMA:
        errors.append("schema_type %r is not %r" % (record.get("schema_type"), SCHEMA))
    cid = record.get("configuration_id")
    if "configuration_id" in record and (not isinstance(cid, str) or not CONFIGURATION_ID_RX.match(cid)):
        errors.append("configuration_id %r is not a slug of 3 to 81 lowercase letters, digits, and underscores"
                      % (cid,))
    version = record.get("version")
    if "version" in record and (not isinstance(version, str) or not VERSION_RX.match(version)):
        errors.append("version %r is not an exact version string N.N.N (quoted)" % (version,))
    title = record.get("title")
    if "title" in record and (not _single_line(title) or not title.strip() or len(title) > TITLE_MAX):
        errors.append("title is not one line of 1 to %d characters" % TITLE_MAX)
    description = record.get("description")
    if "description" in record and (not isinstance(description, str) or not description.strip()
                                    or len(description.strip()) > DESCRIPTION_MAX):
        errors.append("description is not text of 1 to %d characters" % DESCRIPTION_MAX)
    if "standing" in record and record.get("standing") is not False:
        errors.append("standing is %r, not false - a starting configuration is chosen for each course and never "
                      "becomes a standing default" % (record.get("standing"),))
    if "chosen" in record and record.get("chosen") != CHOSEN:
        errors.append("chosen is %r, not %r - a starting configuration is chosen for one course at a time"
                      % (record.get("chosen"), CHOSEN))

    reserved = record.get("human_reserved")
    if "human_reserved" in record and (not isinstance(reserved, list) or not reserved
                                       or not all(isinstance(r, str) and r.strip() for r in reserved)):
        errors.append("human_reserved is not a non-empty list of statements")

    negative = record.get("grants_no_authority")
    if "grants_no_authority" in record:
        if not isinstance(negative, dict):
            errors.append("grants_no_authority is not a mapping")
        else:
            _closed(negative, NO_AUTHORITY_KEYS, "grants_no_authority", errors)
            for key in NO_AUTHORITY_KEYS:
                if key in negative and negative.get(key) is not False:
                    errors.append("grants_no_authority.%s is %r, not false - a starting configuration grants "
                                  "no authority" % (key, negative.get(key)))

    provenance = record.get("provenance")
    if "provenance" in record:
        if not isinstance(provenance, dict):
            errors.append("provenance is not a mapping")
        else:
            _closed(provenance, PROVENANCE_KEYS, "provenance", errors)
            if "v3_native" in provenance and not isinstance(provenance.get("v3_native"), bool):
                errors.append("provenance.v3_native is not a boolean")
            for key in ("v2_source", "disposition", "doctrine_source"):
                if key in provenance and not (isinstance(provenance.get(key), str) and provenance.get(key).strip()):
                    errors.append("provenance.%s is not a non-empty statement" % key)

    supersedes = record.get("supersedes")
    predecessor_ok = False
    if "supersedes" in record and supersedes is not None:
        if not isinstance(supersedes, dict):
            errors.append("supersedes is neither null nor a mapping {path, sha256}")
        else:
            before = len(errors)
            _closed(supersedes, SUPERSEDES_KEYS, "supersedes", errors)
            if "path" in supersedes:
                errors.extend(_route_problems(supersedes.get("path"), "supersedes.path"))
            if "sha256" in supersedes and not (isinstance(supersedes.get("sha256"), str)
                                               and SHA_RX.match(supersedes.get("sha256"))):
                errors.append("supersedes.sha256 is not a 64-character lowercase hexadecimal digest")
            predecessor_ok = len(errors) == before

    settings = record.get("settings")
    pins = {}
    shape = None
    if "settings" in record:
        if not isinstance(settings, dict):
            errors.append("settings is not a mapping")
            settings = None
        else:
            _closed(settings, SETTINGS_KEYS, "settings", errors)
            for slot, prefix in (("instructional_baseline", "control_profile:"),
                                 ("site_presentation", "template_profile:")):
                if slot in settings and _pin_errors("settings.%s" % slot, settings.get(slot), prefix, errors):
                    pins[slot] = settings.get(slot)
            _modifier_errors(settings, errors)
            shape = _family_shape_errors(settings, pins, errors)
            kinds = settings.get("proposed_exception_kinds")
            if "proposed_exception_kinds" in settings:
                if not isinstance(kinds, list):
                    errors.append("settings.proposed_exception_kinds is not a list")
                else:
                    for kind in kinds:
                        if kind not in EXCEPTION_KINDS:
                            errors.append("settings.proposed_exception_kinds names %r, which is not one of %s"
                                          % (kind, list(EXCEPTION_KINDS)))
                    for kind in sorted({str(k) for k in kinds if kinds.count(k) > 1}):
                        errors.append("settings.proposed_exception_kinds names %r twice" % kind)
            if "unit_rule" in settings and settings.get("unit_rule") not in UNIT_RULES:
                errors.append("settings.unit_rule %r is not one of %s" % (settings.get("unit_rule"), list(UNIT_RULES)))

    if root is not None:
        lookup = {} if _lookup is None else _lookup
        if isinstance(settings, dict):
            _repository_errors(root, lookup, settings, pins, shape, errors)
        if predecessor_ok:
            _predecessor_errors(root, record, supersedes, errors)
    return errors


def _modifier_errors(settings, errors):
    if "modifiers" not in settings:
        return
    modifiers = settings.get("modifiers")
    if not isinstance(modifiers, list):
        errors.append("settings.modifiers is not a list")
        return
    seen = set()
    for index, item in enumerate(modifiers):
        where = "settings.modifiers[%d]" % index
        if not isinstance(item, dict):
            errors.append("%s is not a mapping {modifier_id, reason_template}" % where)
            continue
        _closed(item, MODIFIER_KEYS, where, errors)
        mid = item.get("modifier_id")
        if "modifier_id" in item:
            if not isinstance(mid, str) or not MODIFIER_ID_RX.match(mid):
                errors.append("%s.modifier_id %r is not a modifier id" % (where, mid))
            elif mid in seen:
                errors.append("%s names modifier %s twice" % (where, mid))
            else:
                seen.add(mid)
        if "reason_template" in item:
            _template_errors(where + ".reason_template", item.get("reason_template"), errors)


def _template_errors(where, template, errors):
    if not _single_line(template):
        errors.append("%s is not one line of text" % where)
        return
    if not TEMPLATE_MIN <= len(template) <= TEMPLATE_MAX:
        errors.append("%s is %d characters; a reason template is %d to %d"
                      % (where, len(template), TEMPLATE_MIN, TEMPLATE_MAX))
    count = len(SLOT_RX.findall(template))
    if count != 1:
        errors.append("%s holds %d slots; a reason template holds exactly one {slot} the session completes"
                      % (where, count))
    elif reason_slot(template) is None:
        errors.append("%s holds a blank slot or a brace outside its one {slot}" % where)


def _family_shape_errors(settings, pins, errors):
    """Structural errors of settings.family_shape; returns the shape when it is one of SHAPES."""
    if "family_shape" not in settings:
        return None
    block = settings.get("family_shape")
    if not isinstance(block, dict):
        errors.append("settings.family_shape is not a mapping {shape, lab_baseline}")
        return None
    for key in block:
        if key not in FAMILY_SHAPE_KEYS:
            errors.append("settings.family_shape carries unknown key %r - the starting-configuration grammar is "
                          "closed" % (key,))
    shape = block.get("shape")
    if shape not in SHAPES:
        errors.append("settings.family_shape.shape %r is not one of %s" % (shape, list(SHAPES)))
        return None
    if shape in LAB_SHAPES:
        if "lab_baseline" not in block:
            errors.append("settings.family_shape.shape %s uses labs and names no lab_baseline - the lab baseline "
                          "is always an explicit selection where labs are used" % shape)
        elif _pin_errors("settings.family_shape.lab_baseline", block.get("lab_baseline"), "control_profile:",
                         errors):
            pins["lab_baseline"] = block.get("lab_baseline")
    elif "lab_baseline" in block:
        errors.append("settings.family_shape.shape notes_only uses no labs, so it names no lab_baseline")
    return shape


# =====================================================================================================
# against the repository
# =====================================================================================================
def _resolve_pin(root, lookup, where, pin, errors):
    profile, version = pin["profile"], pin["version"]
    key = (os.path.abspath(root), profile)
    if key not in lookup:
        lookup[key] = _plan._profile_record(root, profile)
    rel, record = lookup[key]
    if record is None:
        errors.append("%s names %s, which no profile record under control_profiles/ or template_profiles/ carries"
                      % (where, profile))
        return None
    if str(record.get("version") or "") != version:
        errors.append("%s pins %s at version %s; the record (%s) is at %r - a stale-version pin binds nothing"
                      % (where, profile, version, rel, record.get("version")))
        return None
    if str(record.get("lifecycle") or "") not in ADMITTED_LIFECYCLES:
        errors.append("%s pins %s, whose lifecycle is %r - only an active or supported profile resolves"
                      % (where, profile, record.get("lifecycle")))
    return record


def _site_sections(site):
    presentation = site.get("site_presentation") if isinstance(site.get("site_presentation"), dict) else {}
    sections = []
    for place in ("navbar", "sidebar"):
        block = presentation.get(place)
        if isinstance(block, dict) and isinstance(block.get("sections"), list):
            sections.extend(entry for entry in block["sections"] if isinstance(entry, dict))
    return presentation, sections


def _repository_errors(root, lookup, settings, pins, shape, errors):
    baseline = site = lab = None
    if "instructional_baseline" in pins:
        where = "settings.instructional_baseline"
        baseline = _resolve_pin(root, lookup, where, pins["instructional_baseline"], errors)
        if baseline is not None:
            if baseline.get("kind") != "control_profile" or baseline.get("owner") != "authoring" \
                    or not isinstance((baseline.get("settings") or {}).get("production_scope"), dict):
                errors.append("%s names %s, which is not an Authoring control profile carrying "
                              "settings.production_scope - the instructional baseline slot takes a Course Draft "
                              "notes baseline" % (where, baseline.get("id")))
                baseline = None
    if "site_presentation" in pins:
        where = "settings.site_presentation"
        site = _resolve_pin(root, lookup, where, pins["site_presentation"], errors)
        if site is not None:
            if site.get("kind") != "template_profile" or site.get("template_kind") != "site_layout" \
                    or site.get("surface") != "public" or not isinstance(site.get("site_presentation"), dict):
                errors.append("%s names %s, which is not a public site_layout template profile carrying a "
                              "site_presentation block" % (where, site.get("id")))
                site = None
    if "lab_baseline" in pins:
        where = "settings.family_shape.lab_baseline"
        lab = _resolve_pin(root, lookup, where, pins["lab_baseline"], errors)
        if lab is not None and (lab.get("kind") != "control_profile"
                                or not isinstance((lab.get("settings") or {}).get("lab_production_scope"), dict)):
            errors.append("%s names %s, which is not a control profile carrying settings.lab_production_scope - "
                          "the lab baseline slot takes an instructional-lab baseline" % (where, lab.get("id")))

    if baseline is not None:
        recorded = baseline.get("settings") or {}
        modifiers = settings.get("modifiers") if isinstance(settings.get("modifiers"), list) else []
        for index, item in enumerate(modifiers):
            mid = item.get("modifier_id") if isinstance(item, dict) else None
            if isinstance(mid, str) and MODIFIER_ID_RX.match(mid) \
                    and not isinstance(recorded.get("modifier_%s" % mid), dict):
                errors.append("settings.modifiers[%d] names modifier %s, which %s does not record (no "
                              "settings.modifier_%s)" % (index, mid, baseline.get("id"), mid))
        recognized = ((recorded.get("unit_exceptions") or {}).get("recognized_kinds")) or []
        kinds = settings.get("proposed_exception_kinds") if isinstance(settings.get("proposed_exception_kinds"),
                                                                        list) else []
        for kind in kinds:
            if kind in EXCEPTION_KINDS and kind not in recognized:
                errors.append("settings.proposed_exception_kinds names %r, which %s does not recognize"
                              % (kind, baseline.get("id")))

    if site is not None and shape in SHAPES:
        presentation, sections = _site_sections(site)
        required = str(presentation.get("requires_family") or "").strip()
        if shape not in LAB_SHAPES:
            if required:
                errors.append("settings.site_presentation %s requires the %s family, and a notes-only "
                              "configuration takes a presentation that requires no family"
                              % (site.get("id"), required))
            return
        if required and required not in SHAPE_FAMILIES[shape]:
            errors.append("settings.site_presentation %s requires the %s family, which a %s plan does not declare"
                          % (site.get("id"), required, shape))
        if not any(str(entry.get("conditional_on_family") or "") == LAB_FAMILY for entry in sections):
            errors.append("settings.site_presentation %s carries no navigation section for the instructional_labs "
                          "family, which a %s configuration needs (a Labs section held ready for another family "
                          "is never borrowed)" % (site.get("id"), shape))
        if shape == "lab_led" and any(str(entry.get("section")) == "notes" and not entry.get("conditional_on_family")
                                      for entry in sections):
            errors.append("settings.site_presentation %s always shows a Notes section, and a lab-led course has no "
                          "notes pages" % site.get("id"))


def _predecessor_errors(root, record, supersedes, errors):
    rel, sha = supersedes["path"], supersedes["sha256"]
    path, problems = _safe_file(root, rel, "supersedes.path")
    if problems:
        errors.extend(problems)
        return
    if _adg.file_digest(path) != sha:
        errors.append("supersedes names %s at %s..., and the file hashes otherwise - a predecessor is named by its "
                      "exact bytes" % (rel, sha[:12]))
        return
    try:
        predecessor = load_record(path)
    except (OSError, UnicodeDecodeError, yaml.YAMLError) as exc:
        errors.append("supersedes names %s, which does not parse (%s)" % (rel, " ".join(str(exc).split())[:160]))
        return
    if not isinstance(predecessor, dict) or predecessor.get("configuration_id") != record.get("configuration_id"):
        errors.append("supersedes names %s, which is not an earlier version of %s"
                      % (rel, record.get("configuration_id")))
        return
    mine, theirs = record.get("version"), predecessor.get("version")
    if not (isinstance(mine, str) and VERSION_RX.match(mine) and isinstance(theirs, str)
            and VERSION_RX.match(theirs)) or _version_tuple(theirs) >= _version_tuple(mine):
        errors.append("supersedes names %s at version %r, which does not precede version %r"
                      % (rel, theirs, mine))


def _safe_file(root, rel_path, what):
    """(absolute path, problems) for a configuration route path under `root`: route-safe, reached through no
    symlink or junction, and a regular file."""
    problems = _route_problems(rel_path, what)
    if problems:
        return None, problems
    path = os.path.abspath(os.path.join(root, *rel_path.split("/")))
    for ancestor in _adg._ancestors(path):
        if os.path.exists(ancestor) and _adg._link_like(ancestor):
            return None, ["%s %s reaches through a symlink or junction at %s" % (what, rel_path, ancestor)]
    if not os.path.isfile(path):
        return None, ["%s %s is not a regular file in the repository" % (what, rel_path)]
    return path, []


def configuration_problems(root, rel_path, expected_sha256=None, _lookup=None):
    """(record or None, problems) for the governed configuration at `rel_path` under `root`.

    The path is a forward-slash path directly under starting_configurations/, with no traversal, absolute or
    drive form, or backslash; the file is a regular file reached through no symlink or junction; its raw
    SHA-256 equals `expected_sha256` when one is bound; its bytes are UTF-8 with no byte-order mark and no
    carriage return; its name is <configuration_id>.<version>.yml; and it validates against `root`. The record
    is None when the file cannot be read as the bound configuration.
    """
    path, problems = _safe_file(root, rel_path, "the configuration")
    if problems:
        return None, problems
    digest = _adg.file_digest(path)
    if expected_sha256 is not None and digest != str(expected_sha256):
        return None, ["STARTING CONFIGURATION DRIFT: %s hashes to %s..., and the binding names %s... - a changed "
                      "configuration is a new version beside the old one, never an edit"
                      % (rel_path, digest[:12], str(expected_sha256)[:12])]
    with io.open(path, "rb") as fh:
        raw = fh.read()
    if hashlib.sha256(raw).hexdigest() != digest:
        return None, ["%s changed while it was being read" % rel_path]
    if raw.startswith(b"\xef\xbb\xbf") or b"\r" in raw:
        return None, ["%s carries a byte-order mark or a carriage return; a configuration is UTF-8 with LF line "
                      "endings only" % rel_path]
    try:
        record = yaml.safe_load(raw.decode("utf-8"))
    except (UnicodeDecodeError, yaml.YAMLError) as exc:
        return None, ["%s is not UTF-8 YAML (%s)" % (rel_path, " ".join(str(exc).split())[:160])]
    if not isinstance(record, dict):
        return None, ["%s is not a mapping" % rel_path]
    problems = []
    expected_name = "%s.%s.yml" % (record.get("configuration_id"), record.get("version"))
    if rel_path.split("/")[-1] != expected_name:
        problems.append("%s is not named after its configuration_id and version (%s)" % (rel_path, expected_name))
    problems.extend(validate_configuration(record, root=root, _lookup=_lookup))
    return record, problems


# =====================================================================================================
# self-test
# =====================================================================================================
def _expectation(path):
    """The refusal a committed bad fixture declares on its first line: '# expect: <text>'."""
    with io.open(path, encoding="utf-8") as fh:
        first = fh.readline().strip()
    return first[len("# expect:"):].strip() if first.startswith("# expect:") else ""


def _set(dotted, value):
    def mutate(record):
        node = record
        parts = dotted.split(".")
        for part in parts[:-1]:
            node = node[int(part)] if isinstance(node, list) else node[part]
        node[parts[-1]] = value
    return mutate


def _delete(dotted):
    def mutate(record):
        node = record
        parts = dotted.split(".")
        for part in parts[:-1]:
            node = node[part]
        del node[parts[-1]]
    return mutate


def _degradations():
    """(label, base, mutation, expected refusal text) - in-memory degradations of the committed P1 and P4."""
    standing_site = {"profile": "template_profile:site_layout_course_family_sections_quiet_math_standing",
                     "version": "0.6.0"}
    lab_site = {"profile": "template_profile:site_layout_course_family_instructional_labs", "version": "0.1.0"}
    # the neutral v1.0 standing record (the 2026-12-12 epoch's selection) and lab offering successor
    standing_site_v2 = {"profile": "template_profile:site_layout_course_family_sections_quiet_math_standing_v2",
                        "version": "0.8.0"}
    lab_offering_v2 = {"profile": "template_profile:site_layout_course_family_instructional_labs_offering_v2",
                       "version": "0.3.0"}
    lab_baseline = {"profile": "control_profile:course_draft_instructional_lab_baseline", "version": "0.1.0"}
    template = "Quantitative course taught through data displays and graphs: {what this course's units show}"
    out = []
    for base in ("p1", "p4"):
        out += [
            ("%s standing true" % base, base, _set("standing", True), "standing is True"),
            ("%s standing as text" % base, base, _set("standing", "false"), "standing is 'false'"),
            ("%s chosen other" % base, base, _set("chosen", "standing_default"), "chosen is 'standing_default'"),
            ("%s extra top-level key" % base, base, _set("notes", "carried along"), "unknown key 'notes'"),
            ("%s extra settings key" % base, base, _set("settings.page_anatomy", "x"), "unknown key 'page_anatomy'"),
            ("%s missing human_reserved" % base, base, _delete("human_reserved"), "declares no human_reserved"),
            ("%s unquoted version" % base, base, _set("version", 0.1), "version 0.1 is not"),
            ("%s unknown shape" % base, base, _set("settings.family_shape.shape", "seminar"), "shape 'seminar'"),
            ("%s unknown unit rule" % base, base, _set("settings.unit_rule", "one_unit_per_topic"), "unit_rule"),
            ("%s supersedes outside the route" % base, base,
             _set("supersedes", {"path": "control_profiles/course_draft_baseline.yml", "sha256": "0" * 64}),
             "is not a file directly under starting_configurations/"),
            ("%s supersedes a missing predecessor" % base, base,
             _set("supersedes", {"path": "starting_configurations/course_draft_missing.0.0.1.yml",
                                 "sha256": "0" * 64}), "is not a regular file"),
            ("%s stale baseline version" % base, base, _set("settings.instructional_baseline.version", "0.1.0"),
             "stale-version pin"),
            ("%s unknown baseline profile" % base, base,
             _set("settings.instructional_baseline.profile", "control_profile:course_draft_baseline_missing"),
             "which no profile record"),
            ("%s forbidden profile" % base, base,
             _set("settings.instructional_baseline.profile",
                  "control_profile:authoring_weekly_course_page_v3_generated_draft"),
             "synthetic-fixture composition"),
            ("%s lab baseline in the notes slot" % base, base, _set("settings.instructional_baseline", lab_baseline),
             "not an Authoring control profile carrying settings.production_scope"),
            ("%s control profile in the site slot" % base, base,
             _set("settings.site_presentation", {"profile": "control_profile:course_draft_baseline",
                                                 "version": "0.2.0"}),
             "is not a template_profile id"),
            ("%s forbidden key nested in family_shape" % base, base,
             _set("settings.family_shape.delivery_mode", "hybrid"), "may never set delivery_mode"),
            ("%s unknown modifier" % base, base,
             _set("settings.modifiers", [{"modifier_id": "writing_intensive",
                                          "reason_template": "Writing-intensive course: {what students write}"}]),
             "does not record (no settings.modifier_writing_intensive)"),
            ("%s template with no slot" % base, base,
             _set("settings.modifiers", [{"modifier_id": "stats_visual_intensive",
                                          "reason_template": "Quantitative course taught through graphs"}]),
             "holds 0 slots"),
            ("%s template with two slots" % base, base,
             _set("settings.modifiers", [{"modifier_id": "stats_visual_intensive",
                                          "reason_template": "Quantitative course: {what} and {why}"}]),
             "holds 2 slots"),
            ("%s template with a stray brace" % base, base,
             _set("settings.modifiers", [{"modifier_id": "stats_visual_intensive",
                                          "reason_template": "Quantitative course } taught: {what it shows}"}]),
             "brace outside its one {slot}"),
            ("%s duplicate modifier" % base, base,
             _set("settings.modifiers", [{"modifier_id": "stats_visual_intensive", "reason_template": template},
                                         {"modifier_id": "stats_visual_intensive", "reason_template": template}]),
             "names modifier stats_visual_intensive twice"),
            ("%s unrecognized exception kind" % base, base,
             _set("settings.proposed_exception_kinds", ["orientation", "holiday"]), "names 'holiday'"),
            ("%s duplicate exception kind" % base, base,
             _set("settings.proposed_exception_kinds", ["review", "review"]), "names 'review' twice"),
        ]
        for key in NO_AUTHORITY_KEYS:
            out.append(("%s grants %s" % (base, key), base, _set("grants_no_authority.%s" % key, True),
                        "grants_no_authority.%s is True" % key))
        for key in FORBIDDEN_KEYS:
            out.append(("%s top-level %s" % (base, key), base, _set(key, "x"),
                        "may never set %s (%s) - found at %s" % (key, FORBIDDEN_REASON, key)))
            out.append(("%s settings.%s" % (base, key), base, _set("settings.%s" % key, "x"),
                        "may never set %s (%s) - found at settings.%s" % (key, FORBIDDEN_REASON, key)))
    out += [
        ("p1 notes_only with a lab baseline", "p1", _set("settings.family_shape.lab_baseline", lab_baseline),
         "notes_only uses no labs, so it names no lab_baseline"),
        ("p1 notes_only with the lab site layout", "p1", _set("settings.site_presentation", lab_site),
         "requires the instructional_labs family, and a notes-only configuration"),
        ("p1 companion labs under the standing site layout", "p1",
         _set("settings.family_shape", {"shape": "notes_with_companion_labs", "lab_baseline": lab_baseline}),
         "carries no navigation section for the instructional_labs family"),
        ("p4 lab_led without a lab baseline", "p4", _delete("settings.family_shape.lab_baseline"),
         "uses labs and names no lab_baseline"),
        ("p4 lab_led with the standing site layout", "p4", _set("settings.site_presentation", standing_site),
         "carries no navigation section for the instructional_labs family"),
        ("p4 lab_led with the neutral standing site layout", "p4",
         _set("settings.site_presentation", standing_site_v2),
         "carries no navigation section for the instructional_labs family"),
        ("p1 notes_only with the neutral lab offering layout", "p1",
         _set("settings.site_presentation", lab_offering_v2),
         "requires the instructional_labs family, and a notes-only configuration"),
        ("p4 stale neutral lab offering version", "p4",
         _set("settings.site_presentation", dict(lab_offering_v2, version="0.2.0")), "stale-version pin"),
        ("p4 stale lab baseline version", "p4", _set("settings.family_shape.lab_baseline.version", "0.0.9"),
         "stale-version pin"),
        ("p4 notes baseline in the lab slot", "p4",
         _set("settings.family_shape.lab_baseline", {"profile": "control_profile:course_draft_baseline",
                                                     "version": "0.2.0"}),
         "not a control profile carrying settings.lab_production_scope"),
        ("p4 lab_led turned notes_only under the lab layout", "p4",
         _set("settings.family_shape", {"shape": "notes_only"}),
         "requires the instructional_labs family, and a notes-only configuration"),
    ]
    return out


def _template_cases():
    t = "Quantitative course taught through data displays and graphs: {what this course's units show with them}"
    slot = "{what this course's units show with them}"
    return [
        ("reason_slot of a one-slot template", reason_slot(t) == slot),
        ("reason_slot of a template with no slot", reason_slot("Quantitative course taught through graphs") is None),
        ("reason_slot of a template with two slots", reason_slot("Course: {what} and {why}") is None),
        ("reason_slot of a template with a stray brace", reason_slot("Course } taught: {what}") is None),
        ("reason_slot of a blank slot", reason_slot("Course taught through graphs: { }") is None),
        ("a completed reason", completes_template(
            t, "Quantitative course taught through data displays and graphs: sampling distributions and residuals")),
        ("a completed reason with loose whitespace", completes_template(
            t, "Quantitative  course taught through data displays and graphs:   sampling distributions ")),
        ("a completion shorter than three characters", not completes_template(
            t, "Quantitative course taught through data displays and graphs: ab")),
        ("a completion carrying a brace", not completes_template(
            t, "Quantitative course taught through data displays and graphs: {sampling}")),
        ("a completion carrying a line break", not completes_template(
            t, "Quantitative course taught through data displays and graphs: sampling\ndistributions")),
        ("the template itself", not completes_template(t, t)),
        ("a completion copying the slot's own words", not completes_template(
            t, "Quantitative course taught through data displays and graphs: what this course's units show with them")),
        ("a placeholder completion", not completes_template(
            t, "Quantitative course taught through data displays and graphs: TBD.")),
        ("a completion of marks only", not completes_template(
            t, "Quantitative course taught through data displays and graphs: ...")),
        ("a completion of changed wording", not completes_template(
            t, "Quantitative course taught through data tables: sampling distributions")),
        ("an empty completion", not completes_template(t, "")),
        ("a completion that is not text", not completes_template(t, None)),
        ("a completion of a template with two slots", not completes_template("Course: {what} and {why}",
                                                                              "Course: this and that")),
    ]


def _route_cases():
    missing = CONFIG_ROUTE + "course_draft_p9_missing.0.1.0.yml"
    return [
        ("traversal", CONFIG_ROUTE + "../control_profiles/course_draft_baseline.yml", None, "traversal"),
        ("backslash", "starting_configurations\\course_draft_p1_lecture_without_labs.0.1.0.yml", None, "backslash"),
        ("absolute", "/starting_configurations/course_draft_p1_lecture_without_labs.0.1.0.yml", None, "absolute"),
        ("drive-qualified", "D:/starting_configurations/course_draft_p1_lecture_without_labs.0.1.0.yml", None,
         "drive-qualified"),
        ("a drive inside a segment", CONFIG_ROUTE + "C:course_draft_p1_lecture_without_labs.0.1.0.yml", None,
         "is not named"),
        ("outside the route", "control_profiles/course_draft_baseline.yml", None, "directly under"),
        ("nested under the route", CONFIG_ROUTE + "nested/course_draft_p1_lecture_without_labs.0.1.0.yml", None,
         "directly under"),
        ("a missing file", missing, None, "not a regular file"),
        ("a drifted digest", CONFIG_ROUTE + "course_draft_p1_lecture_without_labs.0.1.0.yml", "0" * 64,
         "STARTING CONFIGURATION DRIFT"),
    ]


def self_test():
    """Every committed configuration validates; the initial set stands; every committed bad fixture and every
    in-memory degradation is refused for its declared reason. Writes nothing."""
    errors = []
    lookup = {}
    committed = {}
    folder = os.path.join(ROOT, CONFIG_ROUTE.rstrip("/"))
    paths = sorted(glob.glob(os.path.join(folder, "**", "*.yml"), recursive=True))
    if not paths:
        errors.append("no starting configuration stands under %s" % CONFIG_ROUTE)
    for path in paths:
        rel = os.path.relpath(path, ROOT).replace("\\", "/")
        record, problems = configuration_problems(ROOT, rel, _lookup=lookup)
        errors.extend("%s: %s" % (rel, problem) for problem in problems)
        if isinstance(record, dict) and not problems:
            committed.setdefault(str(record.get("configuration_id")), []).append((rel, record))
    for cid, versions in sorted(committed.items()):
        # the file name already makes (configuration_id, version) unique; a successor stands BESIDE its
        # predecessor and names it in supersedes, which configuration_problems has verified
        versions.sort(key=lambda item: _version_tuple(str(item[1].get("version"))))
        for rel, record in versions[1:]:
            if not record.get("supersedes"):
                errors.append("%s: a later version of %s names no predecessor in supersedes" % (rel, cid))
    for cid in INITIAL_IDS:
        if cid not in committed:
            errors.append("the initial configuration %s does not stand (sound) under %s" % (cid, CONFIG_ROUTE))
    sound = {rel: record for versions in committed.values() for rel, record in versions}
    for rel in NEUTRAL_V1_CONFIGURATIONS:
        record = sound.get(rel)
        if record is None:
            errors.append("the neutral v1.0 configuration %s does not stand (sound)" % rel)
        elif str((record.get("supersedes") or {}).get("path")) not in sound:
            errors.append("the neutral v1.0 configuration %s names no predecessor that stands" % rel)

    bad = sorted(glob.glob(os.path.join(BAD_FIXTURES, "*.yml")))
    if not bad:
        errors.append("no committed bad fixture under examples/course_draft_starting_configuration_fixtures/bad/")
    for path in bad:
        name = os.path.basename(path)
        expect = _expectation(path)
        if not expect:
            errors.append("bad fixture %s declares no '# expect:' first line" % name)
        try:
            record = load_record(path)
        except (OSError, UnicodeDecodeError, yaml.YAMLError) as exc:
            errors.append("bad fixture %s does not parse (%s)" % (name, " ".join(str(exc).split())[:160]))
            continue
        problems = validate_configuration(record, root=ROOT, _lookup=lookup)
        if not problems:
            errors.append("bad fixture %s was NOT refused" % name)
        elif expect and not any(expect in problem for problem in problems):
            errors.append("bad fixture %s was refused, but not for its declared reason %r: %s"
                          % (name, expect, problems))

    bases = {}
    for key, cid in (("p1", INITIAL_IDS[0]), ("p4", INITIAL_IDS[3])):
        if cid in committed:
            bases[key] = committed[cid][0][1]
        else:
            errors.append("the degradations need %s, which does not stand" % cid)
    for label, base, mutate, expect in _degradations():
        if base not in bases:
            continue
        record = copy.deepcopy(bases[base])
        mutate(record)
        problems = validate_configuration(record, root=ROOT, _lookup=lookup)
        if not problems:
            errors.append("degradation %r was NOT refused" % label)
        elif not any(expect in problem for problem in problems):
            errors.append("degradation %r was refused, but not for %r: %s" % (label, expect, problems))

    for label, passed in _template_cases():
        if not passed:
            errors.append("reason template case failed: %s" % label)
    for label, rel, sha, reason in _route_cases():
        record, problems = configuration_problems(ROOT, rel, expected_sha256=sha, _lookup=lookup)
        if record is not None or not problems:
            errors.append("configuration path case %r was NOT refused" % label)
        elif not any(reason in problem for problem in problems):
            errors.append("configuration path case %r was refused, but not for %r: %s" % (label, reason, problems))
    return errors


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--path", help="one starting configuration file to check against this repository")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args(argv)
    errs = []
    if a.self_test:
        errs += self_test()
    if a.path:
        path = os.path.abspath(a.path)
        rel = os.path.relpath(path, ROOT).replace("\\", "/") if os.path.splitdrive(path)[0].lower() == \
            os.path.splitdrive(ROOT)[0].lower() else None
        if rel and rel.startswith(CONFIG_ROUTE):
            errs += configuration_problems(ROOT, rel)[1]
        else:
            try:
                errs += validate_configuration(load_record(path), root=ROOT)
            except (OSError, UnicodeDecodeError, yaml.YAMLError) as exc:
                errs.append("%s could not be read as YAML (%s)" % (a.path, " ".join(str(exc).split())[:160]))
    if not (a.self_test or a.path):
        errs.append("nothing to check: pass --path or --self-test")
    print(CHECK_ID)
    for e in errs:
        print("  ERROR: %s" % e)
    print("RESULT: %d ERROR" % len(errs))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
