#!/usr/bin/env python3
"""check:course_draft_plan_structure — structural check of ONE Course Draft plan record.

The plan (contract:course_draft_plan) is the governed record of what one Course Draft would produce:
syllabus identity and digest, course facts, resolved unit inventory, selected site presentation and
instructional baseline, resolved production-scope ranges with every adjustment visible, source and
student-access posture, target root, local-preview intent, and the explicit draft-only ceiling. This
check validates the RECORD'S STRUCTURE; syllabus digest verification, standing-default resolution,
silent-weakening refusal, and profile re-resolution are the Course Draft kernel's world measurements
(scripts/_course_draft.py), not this checker's.

Evidence, not certification. Exit 0 = clean. Writes nothing.
"""
import argparse
import glob
import hashlib
import io
import os
import re
import sys

import yaml

import _name_screen  # the shared name matcher every name screen applies

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHECK_ID = "check:course_draft_plan_structure"
SCHEMA = "course_draft_plan"
FIXTURES = os.path.join(ROOT, "examples", "course_draft_fixtures")

REQUIRED_FIELDS = ("schema_type", "plan_id", "kernel_version", "course", "syllabus", "syllabus_facts",
                   "course_intent", "audience", "outcomes", "constraints", "units", "artifact_families",
                   "site_presentation", "instructional_baseline", "production_scope", "source_posture",
                   "target_root", "local_preview", "ceiling", "unresolved_blockers")
# THE PLAN GRAMMAR IS CLOSED (CURR-HARNESS-V1-AUDIT-FIX-001): a top-level key outside the required fields and these
# is refused by name, as the Assessment Draft plan checker refuses one. These are the contract's optional_fields
# (contracts/authoring/course_draft_plan.yml) plus the two blocks this checker and the kernel's resolver read without
# the contract listing them (presentation_identity, public_site). Every key the resolver writes into a resolved plan
# is one of the two sets. A `_`-prefixed key is a session annotation the kernel strips before it checks a plan, and
# is skipped here as the Assessment Draft checker skips one.
OPTIONAL_FIELDS = ("resolution", "calendar_notes", "logo_note", "instructional_labs", "offering_binding",
                   "presentation_identity", "public_site")
COURSE_FIELDS = ("title", "course_id", "credits", "contact_pattern", "delivery_mode")
SYLLABUS_FIELDS = ("path", "sha256", "status")
SYLLABUS_STATUSES = ("syllabus", "syllabus_like")
FACT_FIELDS = ("credit_hours", "delivery_pattern", "meeting_pattern", "term", "calendar")
CALENDAR_FIELDS = ("start_date", "end_date", "unit_count")
DELIVERY_PATTERNS = ("standard_three_credit", "two_hour_hybrid", "studio_supported", "other")
SELECTION_FIELDS = ("profile", "version", "resolution")
RESOLUTIONS = ("standing_default", "plan_override")
CEILING_KEYS = ("draft_only", "no_publish", "no_lms", "no_release")
EXCEPTION_KINDS = ("orientation", "exam", "review", "bridge", "capstone")
SLUG_RX = re.compile(r"^[a-z0-9][a-z0-9-]{0,63}$")
SHA_RX = re.compile(r"^[0-9a-f]{64}$")

# Structured open-source evidence (Course Draft corrective 002): title-only declarations are refused.
SOURCE_REQUIRED = ("source_id", "title", "author_or_org", "role", "access_status", "license")
ACCESS_STATUSES = ("open_verified", "open_unverified", "local_only")
LICENSE_STATUSES = ("verified", "unverified", "declared")

# Every production-scope range is numeric, ordered, nonnegative, and bounded.
RANGE_BOUNDS = {"prose_words": 20000, "meaning_bearing_visuals": 50}
FLOOR_BOUND = 20


# Active Quarto syntax has no business inside a plan string a composed shell page interpolates. The
# kernel's resolver applies the full Course Draft-safe grammar; this checker refuses the structural
# core (shortcodes/includes, HTML comments, raw HTML tags, line breaks) standalone.
_ACTIVE_FIELD_RX = re.compile(r"\{\{<|<!--|</?[A-Za-z][A-Za-z0-9:-]*(?:\s|/?>)")


def _interpolated_field_errors(value, what, errors):
    text = str(value if value is not None else "")
    if "\n" in text or "\r" in text:
        errors.append("%s carries a line break; interpolated shell fields are single-line" % what)
    if _ACTIVE_FIELD_RX.search(text):
        errors.append("%s carries active Quarto/HTML syntax %r — a plan string a composed page "
                      "interpolates admits none" % (what, _ACTIVE_FIELD_RX.search(text).group(0)))


def _scope_range_errors(value, what, bound, errors):
    if not isinstance(value, (list, tuple)) or len(value) != 2:
        errors.append("%s is not a two-element [low, high] range" % what)
        return
    lo, hi = value
    if any(isinstance(v, bool) or not isinstance(v, int) for v in (lo, hi)):
        errors.append("%s carries a non-integer edge" % what)
        return
    if lo < 0 or hi < lo or hi > bound:
        errors.append("%s [%s, %s] is not ordered, nonnegative, and within the bound %d"
                      % (what, lo, hi, bound))


def _floor_errors(value, what, errors):
    if isinstance(value, bool) or not isinstance(value, int) or value < 0 or value > FLOOR_BOUND:
        errors.append("%s %r is not an integer in 0..%d" % (what, value, FLOOR_BOUND))

# The synthetic-fixture compositions a real-course plan may never select (Course Draft kernel v0.2,
# owner decision 2026-08-05): the generated-draft control profile and the synthetic parity anatomy.
FORBIDDEN_PROFILES = ("control_profile:authoring_weekly_course_page_v3_generated_draft",
                      "template_profile:page_anatomy_rich_course_notes_labs")


def _selection_errors(label, block, errors):
    if not isinstance(block, dict):
        errors.append("%s is not a mapping" % label)
        return
    for field in SELECTION_FIELDS:
        if not str(block.get(field) or "").strip():
            errors.append("%s declares no %s" % (label, field))
    if block.get("resolution") and block.get("resolution") not in RESOLUTIONS:
        errors.append("%s.resolution %r is not one of %s" % (label, block.get("resolution"), list(RESOLUTIONS)))
    profile = str(block.get("profile") or "")
    if profile in FORBIDDEN_PROFILES:
        errors.append("%s selects %s — the generated-draft and synthetic-fixture compositions exist for "
                      "the old flat compiler's regression fixtures, and a real-course Course Draft under "
                      "either is refused before any target or lifecycle-state mutation" % (label, profile))


def validate_plan(plan):
    """Everything structurally wrong with a plan record. Empty list = well formed."""
    errors = []
    if not isinstance(plan, dict):
        return ["the plan is not a mapping"]
    for key in plan:
        if str(key).startswith("_"):
            continue
        if key not in REQUIRED_FIELDS and key not in OPTIONAL_FIELDS:
            errors.append("the plan carries unknown field %r; the plan grammar is closed" % key)
    if plan.get("schema_type") != SCHEMA:
        errors.append("schema_type %r is not %r" % (plan.get("schema_type"), SCHEMA))
    for field in REQUIRED_FIELDS:
        if plan.get(field) is None or (isinstance(plan.get(field), str) and not plan.get(field).strip()):
            errors.append("the plan declares no %s" % field)

    course = plan.get("course")
    if isinstance(course, dict):
        for field in COURSE_FIELDS:
            if not str(course.get(field) or "").strip():
                errors.append("course declares no %s" % field)
        _interpolated_field_errors(course.get("title"), "course.title", errors)
    elif course is not None:
        errors.append("course is not a mapping")

    syllabus = plan.get("syllabus")
    if isinstance(syllabus, dict):
        for field in SYLLABUS_FIELDS:
            if not str(syllabus.get(field) or "").strip():
                errors.append("syllabus declares no %s" % field)
        if syllabus.get("sha256") and not SHA_RX.match(str(syllabus.get("sha256"))):
            errors.append("syllabus.sha256 is not 64-hex")
        if syllabus.get("status") and syllabus.get("status") not in SYLLABUS_STATUSES:
            errors.append("syllabus.status %r is not one of %s" % (syllabus.get("status"), list(SYLLABUS_STATUSES)))
    elif syllabus is not None:
        errors.append("syllabus is not a mapping")

    facts = plan.get("syllabus_facts")
    if isinstance(facts, dict):
        for field in FACT_FIELDS:
            if facts.get(field) in (None, "", {}):
                errors.append("syllabus_facts declares no %s" % field)
        if facts.get("delivery_pattern") and facts.get("delivery_pattern") not in DELIVERY_PATTERNS:
            errors.append("syllabus_facts.delivery_pattern %r is not one of %s"
                          % (facts.get("delivery_pattern"), list(DELIVERY_PATTERNS)))
        calendar = facts.get("calendar")
        if isinstance(calendar, dict):
            for field in CALENDAR_FIELDS:
                if calendar.get(field) in (None, ""):
                    errors.append("syllabus_facts.calendar declares no %s" % field)
        elif calendar is not None:
            errors.append("syllabus_facts.calendar is not a mapping")
        # course.credits and syllabus_facts.credit_hours state the SAME syllabus fact and must agree
        # numerically, end to end — a two-credit syllabus is never quietly re-credited to three.
        if isinstance(course, dict) and course.get("credits") is not None \
                and facts.get("credit_hours") is not None:
            try:
                if float(str(course.get("credits"))) != float(str(facts.get("credit_hours"))):
                    errors.append("course.credits %r and syllabus_facts.credit_hours %r disagree — "
                                  "the two state the same syllabus fact"
                                  % (course.get("credits"), facts.get("credit_hours")))
            except (TypeError, ValueError):
                errors.append("course.credits %r or syllabus_facts.credit_hours %r is not numeric"
                              % (course.get("credits"), facts.get("credit_hours")))
    elif facts is not None:
        errors.append("syllabus_facts is not a mapping")

    outcomes = plan.get("outcomes")
    if isinstance(outcomes, list):
        for index, item in enumerate(outcomes, start=1):
            if not isinstance(item, dict) or not str(item.get("outcome") or "").strip():
                errors.append("outcomes[%d] declares no outcome text" % index)
    elif outcomes is not None:
        errors.append("outcomes is not a list")

    families = plan.get("artifact_families")
    declared_families = []
    if isinstance(families, list):
        if not families:
            errors.append("artifact_families is empty — the families the course ACTUALLY has are listed, "
                          "and an empty list plans nothing")
        for index, family in enumerate(families, start=1):
            if not isinstance(family, dict) or not str(family.get("family_id") or "").strip():
                errors.append("artifact_families[%d] declares no family_id" % index)
                continue
            declared_families.append(str(family.get("family_id")))
            if not str(family.get("basis") or "").strip():
                errors.append("artifact family %s carries no basis" % family.get("family_id"))
    elif families is not None:
        errors.append("artifact_families is not a list")

    units = plan.get("units")
    if isinstance(units, list):
        if not units:
            errors.append("units is empty — the syllabus determines the unit inventory, and an empty "
                          "inventory plans nothing")
        seen = set()
        for index, unit in enumerate(units, start=1):
            label = "units[%d]" % index
            if not isinstance(unit, dict):
                errors.append("%s is not a mapping" % label)
                continue
            uid = str(unit.get("unit_id") or "")
            if not SLUG_RX.match(uid):
                errors.append("%s unit_id %r is not in slug form" % (label, uid))
            if uid in seen:
                errors.append("unit_id %r is declared twice" % uid)
            seen.add(uid)
            if not str(unit.get("title") or "").strip():
                errors.append("%s declares no title" % label)
            _interpolated_field_errors(unit.get("title"), "%s title" % label, errors)
            if not unit.get("topics"):
                errors.append("%s declares no topics" % label)
            for topic in (unit.get("topics") or []) if isinstance(unit.get("topics"), list) else []:
                _interpolated_field_errors(topic, "%s topic" % label, errors)
            unit_families = unit.get("families")
            if not isinstance(unit_families, list) or not unit_families:
                errors.append("%s names no families" % label)
            else:
                for name in unit_families:
                    if declared_families and str(name) not in declared_families:
                        errors.append("%s names family %r, which artifact_families does not declare"
                                      % (label, name))
            exception = unit.get("exception")
            if exception not in (None,) and not isinstance(exception, dict):
                errors.append("%s exception is not a mapping" % label)
            elif isinstance(exception, dict):
                if exception.get("kind") not in EXCEPTION_KINDS:
                    errors.append("%s exception kind %r is not one of %s"
                                  % (label, exception.get("kind"), list(EXCEPTION_KINDS)))
                if not str(exception.get("reason") or "").strip():
                    errors.append("%s exception carries no reason — orientation, exam, review, bridge, "
                                  "and capstone units may differ only when the plan records why" % label)
    elif units is not None:
        errors.append("units is not a list")

    _selection_errors("site_presentation", plan.get("site_presentation"), errors)
    # COURSE IDENTITY (contract:presentation_identity) — OPTIONAL and never a standing default, but when
    # present it is a typed, versioned, digest-bound selection like every other one. Half-selecting it
    # (a block naming no profile) is a recording error, not an absence.
    identity = plan.get("presentation_identity")
    if identity not in (None, "", {}):
        _selection_errors("presentation_identity", identity, errors)
    public_site = plan.get("public_site")
    if public_site not in (None, "", {}):
        if not isinstance(public_site, dict):
            errors.append("public_site is not a mapping")
        else:
            url = str(public_site.get("url") or "").strip()
            if not url:
                errors.append("public_site records no url — open-graph metadata is emitted only where a "
                              "real public address is recorded")
            elif not url.lower().startswith("https://"):
                errors.append("public_site.url %r is not https" % url)
            _interpolated_field_errors(public_site.get("description"), "public_site.description", errors)
    baseline = plan.get("instructional_baseline")
    _selection_errors("instructional_baseline", baseline, errors)
    if isinstance(baseline, dict):
        modifiers = baseline.get("modifiers")
        if modifiers is not None and not isinstance(modifiers, list):
            errors.append("instructional_baseline.modifiers is not a list")
        for index, modifier in enumerate(modifiers or [], start=1):
            if not isinstance(modifier, dict) or not str(modifier.get("modifier_id") or "").strip():
                errors.append("instructional_baseline.modifiers[%d] declares no modifier_id" % index)
            elif not str(modifier.get("reason") or "").strip():
                errors.append("baseline modifier %s carries no reason — any material adjustment is "
                              "visible in the pre-approval plan, with why" % modifier.get("modifier_id"))

    scope = plan.get("production_scope")
    if isinstance(scope, dict):
        default = scope.get("default")
        if not isinstance(default, dict):
            errors.append("production_scope declares no default ranges")
        else:
            for field in ("prose_words", "meaning_bearing_visuals", "worked_examples_floor"):
                if default.get(field) in (None, "", []):
                    errors.append("production_scope.default declares no %s" % field)
            for field, bound in RANGE_BOUNDS.items():
                if default.get(field) not in (None, "", []):
                    _scope_range_errors(default.get(field), "production_scope.default.%s" % field,
                                        bound, errors)
            if default.get("worked_examples_floor") not in (None, "", []):
                _floor_errors(default.get("worked_examples_floor"),
                              "production_scope.default.worked_examples_floor", errors)
        per_unit = scope.get("per_unit_exceptions")
        if isinstance(per_unit, dict):
            for uid, adjusted in sorted(per_unit.items()):
                if not isinstance(adjusted, dict):
                    errors.append("production_scope.per_unit_exceptions.%s is not a mapping" % uid)
                    continue
                for field, bound in RANGE_BOUNDS.items():
                    if adjusted.get(field) not in (None, "", []):
                        _scope_range_errors(adjusted.get(field),
                                            "per_unit_exceptions.%s.%s" % (uid, field), bound, errors)
                if adjusted.get("worked_examples_floor") not in (None, "", []):
                    _floor_errors(adjusted.get("worked_examples_floor"),
                                  "per_unit_exceptions.%s.worked_examples_floor" % uid, errors)
        elif per_unit is not None:
            errors.append("production_scope.per_unit_exceptions is not a mapping")
    elif scope is not None:
        errors.append("production_scope is not a mapping")

    posture = plan.get("source_posture")
    if isinstance(posture, dict):
        if str(posture.get("student_cost") or "") != "zero_cost_required":
            errors.append("source_posture.student_cost %r is not zero_cost_required — the course site "
                          "requires zero student cost" % (posture.get("student_cost"),))
        if str(posture.get("primary_source_of_truth") or "") != "course_site":
            errors.append("source_posture.primary_source_of_truth %r is not course_site"
                          % (posture.get("primary_source_of_truth"),))
        sources = posture.get("open_sources")
        if sources is not None and not isinstance(sources, list):
            errors.append("source_posture.open_sources is not a list")
        for index, source in enumerate(sources or [], start=1):
            label = "open_sources[%d]" % index
            if not isinstance(source, dict):
                errors.append("%s is not a mapping — a title-only string is not structured source "
                              "evidence" % label)
                continue
            for field in SOURCE_REQUIRED:
                if source.get(field) in (None, "", {}):
                    errors.append("%s declares no %s" % (label, field))
            sid = str(source.get("source_id") or "")
            if sid and not SLUG_RX.match(sid):
                errors.append("%s source_id %r is not in slug form" % (label, sid))
            access = str(source.get("access_status") or "")
            if access and access not in ACCESS_STATUSES:
                errors.append("%s access_status %r is not one of %s" % (label, access,
                                                                        list(ACCESS_STATUSES)))
            url = str(source.get("url") or "").strip()
            if access in ("open_verified", "open_unverified") and not url:
                errors.append("%s claims %s access and records no public URL — an open source states "
                              "where it is open" % (label, access))
            if url and not url.lower().startswith("https://"):
                errors.append("%s url %r is not https" % (label, url))
            license_block = source.get("license")
            if isinstance(license_block, dict):
                if not str(license_block.get("label") or "").strip():
                    errors.append("%s license declares no label" % label)
                status = str(license_block.get("status") or "")
                if status not in LICENSE_STATUSES:
                    errors.append("%s license.status %r is not one of %s"
                                  % (label, status, list(LICENSE_STATUSES)))
                if status == "verified" and not str(license_block.get("verified_on") or "").strip():
                    errors.append("%s license claims verified with no verification date — a verified "
                                  "fact says when it was checked" % label)
            elif license_block is not None:
                errors.append("%s license is not a mapping" % label)
    elif posture is not None:
        errors.append("source_posture is not a mapping")

    preview = plan.get("local_preview")
    if isinstance(preview, dict):
        if preview.get("intent") is not True:
            errors.append("local_preview.intent is %r, not true" % (preview.get("intent"),))
        if str(preview.get("mode") or "") != "disabled_execution_quarto":
            errors.append("local_preview.mode %r is not disabled_execution_quarto" % (preview.get("mode"),))
    elif preview is not None:
        errors.append("local_preview is not a mapping")

    ceiling = plan.get("ceiling")
    if isinstance(ceiling, dict):
        for field in CEILING_KEYS:
            if ceiling.get(field) is not True:
                errors.append("ceiling.%s is %r, not true — the draft-only/no-publish/no-LMS/no-release "
                              "ceiling is part of the plan the human approves" % (field, ceiling.get(field)))
    elif ceiling is not None:
        errors.append("ceiling is not a mapping")

    blockers = plan.get("unresolved_blockers")
    if blockers is not None and not isinstance(blockers, list):
        errors.append("unresolved_blockers is not a list")

    target = str(plan.get("target_root") or "").replace("\\", "/")
    if target and ".." in [p for p in target.split("/") if p]:
        errors.append("target_root contains a traversal segment")
    # The instructional-lab block (check:course_draft_instructional_lab owns its closed grammar).
    # Reached only when a plan declares the family or carries the block, so every other plan is measured
    # exactly as before; the import is lazy for the same reason.
    if "instructional_labs" in declared_families or "instructional_labs" in plan:
        import check_course_draft_lab as lab_check
        errors.extend(lab_check.validate_lab_plan_block(plan))
    # The optional binding to a saved syllabus reading (CURR-SYLLABUS-TO-PLAN-V01-001). Only its shape is checked
    # here; whether the record, its configuration and the route's authority support the plan is the kernel's world
    # measurement. A plan without the field is measured exactly as before.
    if "offering_binding" in plan:
        errors.extend(offering_binding_problems(plan.get("offering_binding")))
    return errors


# The optional `offering_binding` field: the saved reading (a record file, relative to the input root) and its
# chosen starting configuration (repository-relative, under its own governed folder), each by path and raw SHA-256,
# plus the resolver-added identity, authority, capability and plain-language provenance.
OFFERING_BINDING_REQUEST_KEYS = ("record", "configuration")
OFFERING_BINDING_RESOLVER_KEYS = ("record_identity", "authority", "capability", "provenance")
OFFERING_CONFIGURATION_ROUTE = "starting_configurations/"


def _relative_path_problem(path):
    raw = str(path or "")
    if not raw.strip():
        return "is empty"
    if "\\" in raw:
        return "uses a backslash; paths are forward-slash relative paths"
    if raw.startswith("/") or (len(raw) > 1 and raw[1] == ":"):
        return "is absolute, drive-qualified, or a UNC path"
    if ":" in raw:
        return "names a drive or a stream inside a segment"
    if any(p in ("", ".", "..") for p in raw.split("/")):
        return "contains an empty, current-directory, or traversal segment"
    return None


def offering_binding_problems(binding):
    """Everything structurally wrong with a plan's `offering_binding`. Empty list = well formed."""
    if not isinstance(binding, dict):
        return ["offering_binding is not a mapping"]
    errors = ["offering_binding carries %r, which its closed shape does not admit" % k
              for k in sorted(set(binding) - set(OFFERING_BINDING_REQUEST_KEYS + OFFERING_BINDING_RESOLVER_KEYS))]
    for key in OFFERING_BINDING_REQUEST_KEYS:
        ref = binding.get(key)
        if not isinstance(ref, dict) or set(ref) != {"path", "sha256"}:
            errors.append("offering_binding.%s is not exactly {path, sha256}" % key)
            continue
        problem = _relative_path_problem(ref.get("path"))
        if problem:
            errors.append("offering_binding.%s.path %s" % (key, problem))
        if not SHA_RX.match(str(ref.get("sha256") or "")):
            errors.append("offering_binding.%s.sha256 is not 64-hex" % key)
    config = binding.get("configuration")
    if isinstance(config, dict) and not str(config.get("path") or "").startswith(OFFERING_CONFIGURATION_ROUTE):
        errors.append("offering_binding.configuration.path is not under %s" % OFFERING_CONFIGURATION_ROUTE)
    for key in ("record_identity", "authority", "capability"):
        if key in binding and not isinstance(binding.get(key), dict):
            errors.append("offering_binding.%s is not a mapping" % key)
    if "provenance" in binding and not (isinstance(binding.get("provenance"), list) and all(
            isinstance(r, dict) and set(r) == {"topic", "text"} for r in binding.get("provenance"))):
        errors.append("offering_binding.provenance is not a list of {topic, text} rows")
    return errors


# =====================================================================================================
# THE OWNER-DECISION RECORD THIS CHECK ALSO OWNS
#
# decisions/authoring/course_draft_kernel_v02.yml is an OPERATIVE runtime input: the kernel reads its
# standing_defaults and base_case_conditions to resolve every base-case plan. The repository's own
# convention is that an operative decision under decisions/ owes an owning structure checker, and the
# plan checker is that owner — the record exists to fill exactly the two plan slots below, and the
# binding is TWO-WAY: the decision pins each profile by exact id AND version, and each pinned profile
# names this record back in selection_decision_ref.
# =====================================================================================================
DECISION_SCHEMA = "course_draft_owner_decision"
DECISION_RECORD = "decisions/authoring/course_draft_kernel_v02.yml"
DECISION_REQUIRED = ("schema_type", "decision_id", "decision_maker", "decision_source", "decided_on",
                     "recorded_by", "status", "decision", "standing_defaults", "supersession",
                     "human_reserved", "grants_no_authority")
DECISION_GRANT_KEYS = ("write_authorization", "correctness_certification", "accessibility_certification",
                       "release_authority", "operating_authorization", "profile_activation")
DECISION_SLOTS = ("site_presentation", "instructional_baseline")
NON_HUMAN_DECIDERS = ("harness", "runtime", "assistant", "model", "agent", "automation", "script",
                      "kernel", "operation", "system", "bot", "pipeline")


def _profile_record(root, profile_id):
    for sub in ("control_profiles", "template_profiles"):
        folder = os.path.join(root, sub)
        for dirpath, _dirnames, filenames in os.walk(folder):
            for name in sorted(filenames):
                if not name.endswith(".yml"):
                    continue
                path = os.path.join(dirpath, name)
                try:
                    with io.open(path, encoding="utf-8") as fh:
                        record = yaml.safe_load(fh) or {}
                except yaml.YAMLError:
                    continue
                if isinstance(record, dict) and str(record.get("id")) == str(profile_id):
                    return os.path.relpath(path, root).replace("\\", "/"), record
    return None, None


def validate_owner_decision(decision, root=None):
    """Everything structurally wrong with the Course Draft owner-decision record. Empty list = sound.

    With `root`, the two-way binding is verified against the profiles on disk: each standing default
    must resolve at its exact pinned version, be lifecycle:active, and name this decision record back.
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
    decider = str(decision.get("decision_maker") or "")
    # rule B (scripts/_name_screen.py): the substring test AND the shared name matcher, so "Jo Agentson" passes
    if any(token in decider.casefold() for token in NON_HUMAN_DECIDERS) \
            and _name_screen.matches(decider, NON_HUMAN_DECIDERS):
        errors.append("decision_maker %r is not a named human — recording an owner decision is a "
                      "human-reserved act (OPERATING_RULES.md section 5)" % decider)
    recorder = str(decision.get("recorded_by") or "")
    if recorder.strip() and recorder.strip() == decider.strip():
        errors.append("recorded_by equals decision_maker; the interface that WROTE the record and the "
                      "human who DECIDED are different roles")
    negative = decision.get("grants_no_authority")
    if not isinstance(negative, dict):
        errors.append("grants_no_authority is not a mapping")
    else:
        for key in DECISION_GRANT_KEYS:
            if key not in negative:
                errors.append("grants_no_authority omits %s" % key)
            elif negative.get(key) is not False:
                errors.append("grants_no_authority.%s is %r, not False — a recorded decision activates "
                              "no profile and grants no authority" % (key, negative.get(key)))
    supersession = decision.get("supersession")
    if not isinstance(supersession, dict):
        errors.append("supersession is not a mapping")
    else:
        for field in ("supersedes", "does_not_generalize_to"):
            if not str(supersession.get(field) or "").strip():
                errors.append("supersession declares no %s — a scoped supersession states BOTH what it "
                              "supersedes and where it stops" % field)
    defaults = decision.get("standing_defaults")
    if not isinstance(defaults, dict):
        errors.append("standing_defaults is not a mapping")
        return errors
    for slot in DECISION_SLOTS:
        pin = defaults.get(slot)
        if not isinstance(pin, dict):
            errors.append("standing_defaults declares no %s pin" % slot)
            continue
        profile = str(pin.get("profile") or "").strip()
        version = str(pin.get("version") or "").strip()
        if not profile or not version:
            errors.append("standing_defaults.%s pins no exact profile id AND version" % slot)
            continue
        if profile in FORBIDDEN_PROFILES:
            errors.append("standing_defaults.%s pins %s, a synthetic-fixture composition" % (slot, profile))
        if root:
            rel, record = _profile_record(root, profile)
            if record is None:
                errors.append("standing_defaults.%s pins %s, which no profile record carries"
                              % (slot, profile))
                continue
            if str(record.get("version") or "") != version:
                errors.append("standing_defaults.%s pins %s at version %s; the record is at %r — a "
                              "stale-version pin binds nothing" % (slot, profile, version,
                                                                   record.get("version")))
            if str(record.get("lifecycle") or "") != "active":
                errors.append("standing_defaults.%s pins %s, whose lifecycle is %r, not active"
                              % (slot, profile, record.get("lifecycle")))
            # THE TWO-WAY BINDING, ACROSS EPOCHS. Standing defaults are versioned: a profile introduced
            # by one epoch keeps naming THAT epoch even when a later epoch also pins it (the Course
            # Draft baseline is pinned by every epoch and was introduced by the first). So the binding
            # is verified against the record the profile actually names: it must live in the governed
            # decision route, exist, be an owner decision, and pin this profile at this exact version.
            # A profile naming nothing, naming something outside the route, or naming a record that
            # does not pin it is still refused.
            back = str(record.get("selection_decision_ref") or "").replace("\\", "/")
            if not back:
                errors.append("%s names no selection_decision_ref — the binding is two-way, so a "
                              "profile a decision pins must point back at a decision that pins it" % rel)
            elif not back.startswith("decisions/") or ".." in [p for p in back.split("/") if p] \
                    or os.path.isabs(back):
                errors.append("%s names selection_decision_ref %r, which is outside the governed "
                              "decision route" % (rel, back))
            else:
                named = os.path.join(root, *back.split("/"))
                if not os.path.isfile(named):
                    errors.append("%s names selection_decision_ref %r, which does not exist"
                                  % (rel, back))
                else:
                    other = load_plan(named)
                    if not isinstance(other, dict) or other.get("schema_type") != DECISION_SCHEMA:
                        errors.append("%s names selection_decision_ref %r, which is not an owner "
                                      "decision record" % (rel, back))
                    else:
                        pinned = ((other.get("standing_defaults") or {}).get(slot) or {})
                        if str(pinned.get("profile") or "") != profile \
                                or str(pinned.get("version") or "") != version:
                            errors.append("%s names selection_decision_ref %r, which does not pin %s at "
                                          "version %s — the binding is two-way, and a back-reference to "
                                          "a decision that does not select this profile binds nothing"
                                          % (rel, back, profile, version))
    conditions = defaults.get("base_case_conditions")
    if not isinstance(conditions, dict) or not conditions.get("credit_hours") \
            or not str(conditions.get("delivery_pattern") or "").strip():
        errors.append("standing_defaults.base_case_conditions does not state the ordinary base case "
                      "(credit_hours and delivery_pattern) the standing defaults resolve for")
    return errors


# =====================================================================================================
# THE CURRENT-DEFAULT SELECTOR
#
# Standing defaults are VERSIONED, not mutated: each epoch is an immutable owner-decision record, and
# this small selector names the epoch a NEW plan resolves from. The selector is deliberately never bound
# into a plan — if it were, moving the default would invalidate every prior approval, which is the whole
# defect the epoch structure exists to prevent.
# =====================================================================================================
SELECTOR_SCHEMA = "course_draft_default_selector"
SELECTOR_RECORD = "decisions/authoring/course_draft_current_default.yml"
SELECTOR_REQUIRED = ("schema_type", "selector_version", "current_epoch", "known_epochs",
                     "human_reserved", "grants_no_authority")
EPOCH_STATUSES = ("current", "superseded")


def _epoch_entry_errors(entry, label, root, errors):
    if not isinstance(entry, dict):
        errors.append("%s is not a mapping" % label)
        return None
    for field in ("decision_id", "record", "sha256"):
        if not str(entry.get(field) or "").strip():
            errors.append("%s declares no %s" % (label, field))
    rel = str(entry.get("record") or "").replace("\\", "/")
    if rel and (os.path.isabs(rel) or not rel.startswith("decisions/")
                or ".." in [p for p in rel.split("/") if p]):
        errors.append("%s names %r, which is outside the governed decision route" % (label, rel))
        return None
    sha = str(entry.get("sha256") or "")
    if sha and not SHA_RX.match(sha):
        errors.append("%s sha256 is not 64-hex" % label)
    if not root or not rel:
        return None
    path = os.path.join(root, *rel.split("/"))
    if not os.path.isfile(path):
        errors.append("%s names %r, which does not exist" % (label, rel))
        return None
    record = load_plan(path)
    if not isinstance(record, dict) or record.get("schema_type") != DECISION_SCHEMA:
        errors.append("%s names %r, which is not an owner decision record" % (label, rel))
        return None
    if str(record.get("decision_id") or "") != str(entry.get("decision_id") or ""):
        errors.append("%s names decision_id %r and the record carries %r"
                      % (label, entry.get("decision_id"), record.get("decision_id")))
    actual = hashlib.sha256(open(path, "rb").read()).hexdigest()
    if sha and actual != sha:
        errors.append("%s pins %s… and %s hashes to %s… — epoch records are IMMUTABLE, so a drifted "
                      "record is a defect, not an update" % (label, sha[:12], rel, actual[:12]))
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
    negative = selector.get("grants_no_authority")
    if isinstance(negative, dict):
        for key, value in sorted(negative.items()):
            if value is not False:
                errors.append("selector grants_no_authority.%s is %r, not False — a pointer grants "
                              "nothing" % (key, value))
    elif negative is not None:
        errors.append("selector grants_no_authority is not a mapping")

    current = selector.get("current_epoch")
    _epoch_entry_errors(current, "current_epoch", root, errors)
    known = selector.get("known_epochs")
    if known is not None and not isinstance(known, list):
        errors.append("known_epochs is not a list")
        known = []
    seen, current_count = set(), 0
    for index, entry in enumerate(known or [], start=1):
        _epoch_entry_errors(entry, "known_epochs[%d]" % index, root, errors)
        if isinstance(entry, dict):
            eid = str(entry.get("decision_id") or "")
            if eid in seen:
                errors.append("known_epochs lists %r twice" % eid)
            seen.add(eid)
            status = str(entry.get("status") or "")
            if status not in EPOCH_STATUSES:
                errors.append("known_epochs[%d] status %r is not one of %s"
                              % (index, status, list(EPOCH_STATUSES)))
            if status == "current":
                current_count += 1
    if current_count != 1:
        errors.append("known_epochs marks %d epoch(s) current; exactly one is current" % current_count)
    if isinstance(current, dict) and seen and str(current.get("decision_id") or "") not in seen:
        errors.append("current_epoch %r is not listed among the known epochs"
                      % current.get("decision_id"))
    # every epoch record ON DISK must be listed: an unlisted epoch is a default nobody can audit
    if root:
        folder = os.path.join(root, "decisions", "authoring")
        for name in sorted(os.listdir(folder)) if os.path.isdir(folder) else []:
            if not name.endswith((".yml", ".yaml")):
                continue
            record = load_plan(os.path.join(folder, name))
            if isinstance(record, dict) and record.get("schema_type") == DECISION_SCHEMA \
                    and (record.get("standing_defaults") or {}) \
                    and str(record.get("decision_id") or "") not in seen:
                errors.append("decisions/authoring/%s records standing defaults but the selector does "
                              "not list it as a known epoch" % name)
    return errors


def load_plan(path):
    with io.open(path, encoding="utf-8") as fh:
        record = yaml.safe_load(fh) or {}
    return record


def self_test():
    errs = []
    clean = os.path.join(FIXTURES, "plan.clean.yml")
    if not os.path.isfile(clean):
        return ["self-test found no clean plan fixture at %s" % clean]
    findings = validate_plan(load_plan(clean))
    if findings:
        errs.append("the clean plan fixture was rejected: %s" % findings[:3])
    bad = sorted(glob.glob(os.path.join(FIXTURES, "plan.*.bad.yml")))
    if not bad:
        errs.append("self-test found no bad plan fixtures")
    for path in bad:
        if not validate_plan(load_plan(path)):
            errs.append("bad plan fixture %s was NOT rejected" % os.path.basename(path))
    # the closed grammar: an unknown top-level key is refused BY NAME; a `_` session annotation is skipped
    stray = dict(load_plan(clean), course_notes="a key the plan grammar does not define")
    if not any("'course_notes'" in f and "grammar is closed" in f for f in validate_plan(stray)):
        errs.append("a plan carrying the unknown top-level key 'course_notes' was not refused by name")
    if validate_plan(dict(load_plan(clean), _session_note="an annotation the kernel strips")):
        errs.append("a plan carrying a `_`-prefixed session annotation was refused")

    # the owner-decision record this check also owns, measured against the real profiles on disk
    decision_path = os.path.join(ROOT, *DECISION_RECORD.split("/"))
    if not os.path.isfile(decision_path):
        errs.append("the Course Draft owner-decision record is missing at %s" % DECISION_RECORD)
    else:
        decision = load_plan(decision_path)
        live = validate_owner_decision(decision, root=ROOT)
        if live:
            errs.append("the committed owner-decision record was rejected: %s" % live[:3])
        degradations = {
            "non-human decider": dict(decision, decision_maker="the course draft kernel"),
            "recorder equals decider": dict(decision, recorded_by=decision.get("decision_maker")),
            "profile activation asserted": dict(
                decision, grants_no_authority=dict(decision.get("grants_no_authority") or {},
                                                   profile_activation=True)),
            "unscoped supersession": dict(decision, supersession={"supersedes": "everything"}),
            "stale version pin": dict(decision, standing_defaults=dict(
                decision.get("standing_defaults") or {},
                site_presentation={"profile": "template_profile:site_layout_course_site_standard",
                                   "version": "9.9.9"})),
            "unresolvable pin": dict(decision, standing_defaults=dict(
                decision.get("standing_defaults") or {},
                instructional_baseline={"profile": "control_profile:no_such_profile",
                                        "version": "0.2.0"})),
        }
        for label, record in degradations.items():
            if not validate_owner_decision(record, root=ROOT):
                errs.append("a degraded owner decision (%s) was NOT rejected" % label)
        if validate_owner_decision({"schema_type": "authoring_profile_ratification_package"},
                                   root=ROOT):
            errs.append("a foreign decision schema_type was not ignored")

    # EVERY recorded epoch must validate, not just the first one
    folder = os.path.join(ROOT, "decisions", "authoring")
    epochs = 0
    for name in sorted(os.listdir(folder)) if os.path.isdir(folder) else []:
        if not name.endswith((".yml", ".yaml")):
            continue
        record = load_plan(os.path.join(folder, name))
        if not isinstance(record, dict) or record.get("schema_type") != DECISION_SCHEMA:
            continue
        epochs += 1
        live = validate_owner_decision(record, root=ROOT)
        if live:
            errs.append("the committed epoch record %s was rejected: %s" % (name, live[:3]))
    if epochs < 2:
        errs.append("self-test found %d epoch record(s); standing defaults are versioned, so the "
                    "original epoch and its successor must both be present" % epochs)

    # the current-default selector
    selector_path = os.path.join(ROOT, *SELECTOR_RECORD.split("/"))
    if not os.path.isfile(selector_path):
        errs.append("the current-default selector is missing at %s" % SELECTOR_RECORD)
    else:
        selector = load_plan(selector_path)
        live = validate_default_selector(selector, root=ROOT)
        if live:
            errs.append("the committed current-default selector was rejected: %s" % live[:3])
        degradations = {
            "current epoch outside the decision route": dict(
                selector, current_epoch=dict(selector.get("current_epoch") or {},
                                             record="../../../etc/passwd")),
            "current epoch digest drift": dict(
                selector, current_epoch=dict(selector.get("current_epoch") or {}, sha256="0" * 64)),
            "no epoch marked current": dict(
                selector, known_epochs=[dict(e, status="superseded")
                                        for e in (selector.get("known_epochs") or [])]),
            "authority asserted": dict(
                selector, grants_no_authority=dict(selector.get("grants_no_authority") or {},
                                                   write_authorization=True)),
        }
        for label, record in degradations.items():
            if not validate_default_selector(record, root=ROOT):
                errs.append("a degraded selector (%s) was NOT rejected" % label)
        if validate_default_selector({"schema_type": "course_draft_owner_decision"}, root=ROOT):
            errs.append("a foreign selector schema_type was not ignored")
    return errs


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--path", help="a course_draft_plan YAML record")
    ap.add_argument("--decision", help="the Course Draft owner-decision record (default: the "
                                       "committed one)", nargs="?", const=DECISION_RECORD)
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args(argv)
    errs = []
    if a.self_test:
        errs += self_test()
    elif a.path:
        errs += validate_plan(load_plan(a.path))
    elif a.decision:
        path = a.decision if os.path.isabs(a.decision) else os.path.join(ROOT, *a.decision.split("/"))
        errs += validate_owner_decision(load_plan(path), root=ROOT)
    else:
        errs.append("nothing to check: pass --path, --decision, or --self-test")
    print(CHECK_ID)
    for e in errs:
        print("  ERROR: %s" % e)
    print("RESULT: %d ERROR" % len(errs))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
