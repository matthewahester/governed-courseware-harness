#!/usr/bin/env python3
"""check:assessment_program_plan_structure — read-only structural check of an Assessment Program
plan.

ONE program plan carries the complete assessment program of ONE course: the byte-bound official
syllabus and its deterministic text extraction; the syllabus-DECLARED assessment families with
their weights, cadence, dates, resource conditions, and mandatory verbatim evidence quotes; the
declared course calendar, quote-evidenced at its boundaries and arithmetically consistent inside
them; the byte-bound public alignment sources; and the COMPLETE artifact inventory — every
planned assessment either expanded for production, held with a reason, or deferred with a reason,
and every declared family either expanded into artifacts or carrying an explicit no-artifacts
note, so nothing is ever silently dropped.

Source roles are structurally separated: assessment authority (families, weights, cadence, dates,
resource conditions) exists ONLY inside syllabus_declarations, whose every fact carries evidence
the kernel verifies against the extracted syllabus bytes; public sources carry alignment roles
only, and no field exists by which a public source, a profile record, or anything else can declare
an assessment family, weight, cadence, or date. Presentation pins select structure and appearance
records and nothing more.

Evidence, not certification. Exit 0 = clean. Writes nothing.
"""
from __future__ import annotations

import datetime
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import yaml  # noqa: E402

import check_assessment_draft_plan_structure as plan_check  # noqa: E402
import _assessment_program_cadence as cadence_model  # noqa: E402
import _assessment_program_doctrine as doctrine_model  # noqa: E402
import check_assessment_program_approval_structure as appr_check  # noqa: E402
import _assessment_visual as vis  # noqa: E402

SCHEMA = "assessment_program_plan"
KERNEL_VERSION = "0.1.0"

PLAN_ID_RX = re.compile(r"^app-[a-z0-9][a-z0-9-]{2,60}$")
SHA256_RX = re.compile(r"^[0-9a-f]{64}$")
ARTIFACT_ID_RX = appr_check.ARTIFACT_ID_RX
FAMILY_KEY_RX = re.compile(r"^[a-z0-9][a-z0-9_-]{1,40}$")
CHILD_RESOLVED_RX = re.compile(r"^children/([a-z0-9-]+)\.plan\.resolved\.([0-9a-f]{12})\.yml$")

PLAN_KEYS = ("schema_type", "plan_id", "kernel_version", "course", "syllabus",
             "syllabus_declarations", "doctrine", "public_sources", "program", "artifacts",
             "assumptions", "ambiguities", "target_root", "ceiling", "resolution",
             "unresolved_blockers", "visual_contract")

SYLLABUS_KEYS = ("path", "sha256", "status", "extraction")
SYLLABUS_STATUSES = ("syllabus", "syllabus_like")
EXTRACTION_KEYS = ("method", "text_sha256")
EXTRACTION_METHODS = ("pdf_text", "plain_text")

DECLARATION_KEYS = ("families", "calendar")
# A family declares STRUCTURED facts, each carrying its own evidence: a weight block, a closed
# cadence block (see _assessment_program_cadence), and optional policy notes. The free-text-only
# cadence_note / declared_dates / whole-family evidence list of the first draft is gone: a quote
# that merely appears somewhere in the syllabus proved nothing about any particular field.
FAMILY_REQUIRED = ("family_key", "syllabus_name", "document_family", "weight", "cadence",
                   "allowed_resources")
FAMILY_OPTIONAL = ("drop_policy_note", "make_up_note", "setting")
FAMILY_NOTE_KEYS = ("drop_policy_note", "make_up_note")
WEIGHT_KEYS = ("percent", "evidence")
# WHERE a family's graded work happens (mission CURR-ASSESSMENT-GUIDE-METADATA-V01-002): an
# OPTIONAL declaration with its own syllabus quote, exactly like a weight or a cadence. A family
# that declares none is UNDECLARED downstream — never inferred from a date, a meeting, or a
# family word. `in_class` is a sitting that takes class time; `out_of_class` is workload.
SETTING_KEYS = ("value", "evidence")
SETTING_VALUES = ("in_class", "out_of_class")
CALENDAR_KEYS = ("term_start", "term_end", "term_evidence", "weeks", "no_class_dates")
WEEK_KEYS = ("week", "start_date", "label")
NO_CLASS_KEYS = ("date", "note", "evidence")

DISPOSITIONS = ("produce", "hold", "defer")
ARTIFACT_COMMON = ("artifact_id", "family_key", "occurrence_id", "title", "disposition")
ARTIFACT_PRODUCE_REQUIRED = ARTIFACT_COMMON + ("purpose", "coverage",
                                               "alignment_source_ids", "expectations", "balance",
                                               "allowed_resources", "response")
ARTIFACT_PRODUCE_OPTIONAL = ("document_structure", "pdf_appearance", "child_plan", "occurrence",
                             "visual_stimuli", "visual_waiver")
ARTIFACT_HOLD_REQUIRED = ARTIFACT_COMMON + ("hold_reason",)
ARTIFACT_DEFER_REQUIRED = ARTIFACT_COMMON + ("defer_reason",)
ARTIFACT_HELD_OPTIONAL = ("occurrence",)
CHILD_PLAN_KEYS = ("ref", "resolved_ref", "plan_digest")

COVERAGE_KEYS = ("units", "topics", "outcomes")
RESPONSE_KEYS = ("medium", "response_space_policy", "location")

# The resolution block carries TWO closed shapes: the epoch-recording grammar (since the
# 2026-08-20 standing-visual epoch, a resolved program records the exact epoch it measured, so
# repointing the mutable selector can never invalidate its approval) and the recorded pre-epoch
# shape (the produced 2026-08-18 program), whose epoch is recovered from its bound children and
# corroborated against the checker's CLOSED pre-visual list at resolution time. Partial epoch
# fields refuse on every shape.
RESOLUTION_KEYS = ("children_resolved", "note", "standing_defaults_source",
                   "decision_record_sha256")
LEGACY_RESOLUTION_KEYS = ("children_resolved", "note")

# An artifact id becomes the folder its child draft lands in, so it is screened against
# answer-material tokens (substring, the package-check discipline) and publication-surface
# segments (hyphen-delimited, the target-root discipline).
ANSWER_TOKENS = ("key", "solution", "rubric", "answer", "score")
UNSAFE_ID_SEGMENTS = ("site", "book", "public", "lms", "canvas", "blackboard", "moodle",
                      "deploy", "release", "github", "docs")


def _keys(mapping):
    """Sorted key names of one mapping, as TEXT. YAML admits non-string and mixed-type keys, and
    a bare sorted() over them raises TypeError — a crash where a named refusal belongs."""
    return sorted(str(key) for key in mapping)


# Assessment-authority claims — a weight, a point value, a due date, a grade share — belong in the
# quote-verified declarations, never in free text that rides into a student-visible title or
# direction line. These shapes refuse in every authored program string.
AUTHORITY_CLAIM_RX = re.compile(
    r"(\d+(?:\.\d+)?\s*(?:%|percent|points?|pts?\b)"
    r"|\bworth\s+\d"
    r"|\bdue\b\s*(?::|\bon\b|\bby\b|\d)"
    r"|\bcounts?\s+(?:for|as)\s+\d"
    r"|\bweigh(?:s|ted)?\s+\d)", re.IGNORECASE)


def _no_authority_claim(value, what, problems):
    hit = AUTHORITY_CLAIM_RX.search(str(value or ""))
    if hit:
        problems.append("%s carries what reads as a grading or scheduling claim (%r); weights, "
                        "point values, and due dates live only in the quote-verified syllabus "
                        "declarations, never in authored text that reaches a page"
                        % (what, hit.group(0)))


def _date(value, what, problems):
    try:
        return datetime.datetime.strptime(str(value or ""), "%Y-%m-%d").date()
    except ValueError:
        problems.append("%s %r is not a YYYY-MM-DD date" % (what, value))
        return None


def _quote_list(value, what, lo, hi, problems):
    if not isinstance(value, list) or not (lo <= len(value) <= hi):
        problems.append("%s must be a list of %d..%d verbatim quotes" % (what, lo, hi))
        return
    for n, item in enumerate(value, 1):
        if not isinstance(item, str) or not (8 <= len(item.strip()) <= 400):
            problems.append("%s quote %d must be verbatim text of 8..400 characters" % (what, n))


def _artifact_id_problems(artifact_id):
    problems = []
    text = str(artifact_id or "")
    if not ARTIFACT_ID_RX.fullmatch(text):
        problems.append("artifact id %r is outside the safe vocabulary" % artifact_id)
        return problems
    for token in ANSWER_TOKENS:
        if token in text:
            problems.append("artifact id %r resembles answer material (%r); it names a draft "
                            "folder and stays clean" % (artifact_id, token))
    for segment in text.split("-"):
        if segment in UNSAFE_ID_SEGMENTS:
            problems.append("artifact id %r carries the publication-surface segment %r; a draft "
                            "folder is private" % (artifact_id, segment))
    return problems


def _source_entry_problems(source, n, seen_ids, problems):
    what = "public source %d" % n
    if not isinstance(source, dict):
        problems.append("%s is not a mapping" % what)
        return
    access = source.get("access")
    if access not in plan_check.SOURCE_ACCESS:
        problems.append("%s access %r is not one of %s" % (what, access,
                                                           list(plan_check.SOURCE_ACCESS)))
        return
    required, _optional = plan_check.SOURCE_FIELDS[access]
    have = set(source) - {"verification"}
    want = set(required)
    if have != want:
        problems.append("%s key set mismatch for access %s (missing %s, unknown %s)"
                        % (what, access, sorted(want - have), sorted(have - want)))
        return
    if not plan_check.SLUG_RX.fullmatch(str(source.get("source_id") or "")):
        problems.append("%s source_id is not a slug" % what)
    key = str(source.get("source_id") or "")
    if key in seen_ids:
        problems.append("%s repeats source_id %r" % (what, key))
    seen_ids.add(key)
    plan_check._text(source.get("title"), "%s title" % what, 1, 160, problems)
    role = source.get("role")
    if role not in plan_check.SOURCE_ROLES:
        problems.append("%s role %r is not one of %s" % (what, role,
                                                         list(plan_check.SOURCE_ROLES)))
    if role in plan_check.ALIGNMENT_ROLES and access not in plan_check.BYTE_BOUND_ACCESS:
        problems.append("%s claims the alignment role %s without byte-bound access; a coverage "
                        "claim rests only on bytes actually read" % (what, role))
    if access == plan_check.ACCESS_LOCAL_FILE:
        problems += ["%s path %s" % (what, p)
                     for p in plan_check._safe_relative_problems(source.get("path"))]
        if not SHA256_RX.fullmatch(str(source.get("sha256") or "")):
            problems.append("%s sha256 is not a 64-hex digest" % what)
    elif access == plan_check.ACCESS_LOCAL_MANIFEST:
        problems += ["%s manifest_path %s" % (what, p)
                     for p in plan_check._safe_relative_problems(source.get("manifest_path"))]
        if not SHA256_RX.fullmatch(str(source.get("manifest_sha256") or "")):
            problems.append("%s manifest_sha256 is not a 64-hex digest" % what)
    elif access == plan_check.ACCESS_URL_REFERENCE:
        if not plan_check.URL_RX.fullmatch(str(source.get("url") or "")):
            problems.append("%s url is not a plain https reference" % what)
    verification = source.get("verification")
    if verification is not None and verification not in plan_check.VERIFICATIONS:
        problems.append("%s verification %r is not one of %s"
                        % (what, verification, list(plan_check.VERIFICATIONS)))


def _family_problems(entry, n, seen_keys, problems):
    what = "declared family %d" % n
    if not isinstance(entry, dict):
        problems.append("%s is not a mapping" % what)
        return None
    have = set(entry)
    want = set(FAMILY_REQUIRED)
    allowed = want | set(FAMILY_OPTIONAL)
    missing = sorted(want - have)
    unknown = sorted(have - allowed)
    if missing or unknown:
        problems.append("%s key set mismatch (missing %s, unknown %s); the family grammar is "
                        "closed" % (what, missing, unknown))
        return None
    key = str(entry.get("family_key") or "")
    if not FAMILY_KEY_RX.fullmatch(key):
        problems.append("%s family_key %r is outside the safe vocabulary" % (what, key))
    if key in seen_keys:
        problems.append("%s repeats family_key %r" % (what, key))
    seen_keys.add(key)
    what = "declared family %r" % key if key else what
    plan_check._text(entry.get("syllabus_name"), "%s syllabus_name" % what, 1, 120, problems)
    if entry.get("document_family") not in plan_check.FAMILIES:
        problems.append("%s document_family %r is not one of %s"
                        % (what, entry.get("document_family"), list(plan_check.FAMILIES)))

    # --- the weight is a FACT with its own quote, and the quote must name the number ----------
    weight = entry.get("weight")
    if not isinstance(weight, dict) or _keys(weight) != sorted(WEIGHT_KEYS):
        problems.append("%s weight must carry exactly %s" % (what, list(WEIGHT_KEYS)))
    else:
        percent = weight.get("percent")
        if not isinstance(percent, (int, float)) or isinstance(percent, bool) or \
                not (0 < float(percent) <= 100):
            problems.append("%s weight.percent must be a number in (0, 100]" % what)
        elif not str(weight.get("evidence") or "").strip():
            problems.append("%s weight carries no evidence quote" % what)
        elif not cadence_model.weight_tokens_present(percent, weight.get("evidence")):
            # weights are MECHANICALLY corroborated or refused: there is no human-interpreted
            # escape for a number, because a grade share a human merely believes is not a fact
            problems.append("%s weight claims %s percent but its evidence quote does not name "
                            "that number; a weight is corroborated against its own cited text or "
                            "it is not declared" % (what, percent))

    problems += cadence_model.cadence_problems(entry.get("cadence"), what)
    plan_check._string_list(entry.get("allowed_resources"), "%s allowed_resources" % what,
                            0, 10, 120, problems)
    for optional in FAMILY_NOTE_KEYS:
        if optional in entry:
            plan_check._text(entry.get(optional), "%s %s" % (what, optional), 1, 400, problems)
    # --- the setting is a declared FACT with its own quote (closed block, closed values) ----------
    if "setting" in entry:
        setting = entry.get("setting")
        if not isinstance(setting, dict) or _keys(setting) != sorted(SETTING_KEYS):
            problems.append("%s setting must carry exactly %s — where graded work happens is "
                            "declared with the syllabus passage it rests on, or not declared"
                            % (what, list(SETTING_KEYS)))
        else:
            if setting.get("value") not in SETTING_VALUES:
                problems.append("%s setting.value %r is not one of %s"
                                % (what, setting.get("value"), list(SETTING_VALUES)))
            plan_check._text(setting.get("evidence"), "%s setting evidence" % what, 1, 400,
                             problems)
    return entry


def _calendar_problems(calendar, problems):
    if not isinstance(calendar, dict):
        problems.append("syllabus_declarations.calendar is not a mapping")
        return {}
    have, want = set(calendar), set(CALENDAR_KEYS)
    if have != want:
        problems.append("calendar key set mismatch (missing %s, unknown %s); the calendar "
                        "grammar is closed" % (sorted(want - have), sorted(have - want)))
        return {}
    start = _date(calendar.get("term_start"), "calendar term_start", problems)
    end = _date(calendar.get("term_end"), "calendar term_end", problems)
    if start and end and end < start:
        problems.append("calendar term_end precedes term_start")
    _quote_list(calendar.get("term_evidence"), "calendar term_evidence", 1, 8, problems)
    # the term boundaries are DATES, so they are mechanically corroborated like every other date:
    # at least one cited passage must name each boundary it claims
    quotes = calendar.get("term_evidence") if isinstance(calendar.get("term_evidence"), list)         else []
    for label, boundary in (("term_start", start), ("term_end", end)):
        if boundary is None:
            continue
        if not any(cadence_model.date_tokens_present(boundary, q) for q in quotes):
            problems.append("calendar %s %s is not named by any cited passage; a term boundary "
                            "is corroborated against its own text or it is not declared"
                            % (label, boundary.isoformat()))
    weeks = calendar.get("weeks")
    declared_weeks = {}
    if not isinstance(weeks, list) or not (1 <= len(weeks) <= 20):
        problems.append("calendar must declare 1..20 weeks")
        weeks = []
    for n, entry in enumerate(weeks, 1):
        what = "calendar week %d" % n
        if not isinstance(entry, dict) or _keys(entry) != sorted(WEEK_KEYS):
            problems.append("%s must carry exactly %s" % (what, list(WEEK_KEYS)))
            continue
        number = entry.get("week")
        if not isinstance(number, int) or isinstance(number, bool) or number != n:
            problems.append("%s must be numbered %d; weeks are consecutive from 1 so the "
                            "expansion is deterministic" % (what, n))
        week_start = _date(entry.get("start_date"), "%s start_date" % what, problems)
        # THE ARITHMETIC RULE that keeps the calendar syllabus-derived: every week start is
        # exactly term_start + 7*(week-1) days. A calendar that cannot be derived from the
        # quote-evidenced term boundaries refuses rather than being taken on faith from any
        # other source.
        if start and week_start and \
                week_start != start + datetime.timedelta(days=7 * (n - 1)):
            problems.append("%s start_date %s is not term_start plus %d week(s); the calendar "
                            "derives arithmetically from the quote-evidenced term boundaries"
                            % (what, entry.get("start_date"), n - 1))
        plan_check._text(entry.get("label"), "%s label" % what, 1, 120, problems)
        if isinstance(number, int) and not isinstance(number, bool):
            declared_weeks[number] = entry
    if start and weeks and isinstance(weeks[-1], dict):
        last = _date(weeks[-1].get("start_date"), "calendar final week start", [])
        if last and end and end < last:
            problems.append("calendar term_end precedes the final declared week")
    # NO-CLASS EXCEPTIONS ARE DATED, not prose: the expansion must be able to remove exactly the
    # right occurrence, and a human must be able to see which date was removed and on what words.
    notes = calendar.get("no_class_dates")
    if not isinstance(notes, list) or len(notes) > 20:
        problems.append("calendar no_class_dates must be a list of at most 20 entries")
    else:
        seen_dates = set()
        for n, entry in enumerate(notes, 1):
            what = "no-class date %d" % n
            if not isinstance(entry, dict) or _keys(entry) != sorted(NO_CLASS_KEYS):
                problems.append("%s must carry exactly %s" % (what, list(NO_CLASS_KEYS)))
                continue
            excluded = _date(entry.get("date"), "%s date" % what, problems)
            if excluded is not None:
                iso = excluded.isoformat()
                if iso in seen_dates:
                    problems.append("%s repeats the date %s" % (what, iso))
                seen_dates.add(iso)
                if start and end and not (start <= excluded <= end):
                    problems.append("%s %s falls outside the declared term" % (what, iso))
                if not cadence_model.date_tokens_present(excluded, entry.get("evidence")):
                    problems.append("%s %s is not named by its cited passage; an excluded date "
                                    "is corroborated against its own text" % (what, iso))
            plan_check._text(entry.get("note"), "%s note" % what, 1, 240, problems)
            if not str(entry.get("evidence") or "").strip():
                problems.append("%s carries no evidence quote" % what)
    return declared_weeks


def _coverage_problems(coverage, what, problems):
    if not isinstance(coverage, dict) or _keys(coverage) != sorted(COVERAGE_KEYS):
        problems.append("%s coverage must carry exactly %s" % (what, list(COVERAGE_KEYS)))
        return
    plan_check._string_list(coverage.get("units"), "%s coverage units" % what, 1, 12, 120,
                            problems)
    plan_check._string_list(coverage.get("topics"), "%s coverage topics" % what, 1, 30, 160,
                            problems)
    plan_check._string_list(coverage.get("outcomes"), "%s coverage outcomes" % what, 1, 20, 240,
                            problems)


def _expectation_problems(expectations, what, problems):
    if not isinstance(expectations, dict) or \
            _keys(expectations) != sorted(("student_time_minutes", "item_count", "item_types")):
        problems.append("%s expectations must carry exactly student_time_minutes, item_count, "
                        "and item_types" % what)
        return
    minutes = expectations.get("student_time_minutes")
    if not isinstance(minutes, int) or isinstance(minutes, bool) or not (5 <= minutes <= 600):
        problems.append("%s student_time_minutes must be an integer in 5..600" % what)
    count = expectations.get("item_count")
    if not isinstance(count, int) or isinstance(count, bool) or not (1 <= count <= 60):
        problems.append("%s item_count must be an integer in 1..60" % what)
    plan_check._string_list(expectations.get("item_types"), "%s item_types" % what, 1, 8, 80,
                            problems)


def _balance_problems(balance, what, problems):
    if not isinstance(balance, dict) or _keys(balance) != sorted(plan_check.BALANCE_KEYS):
        problems.append("%s balance must carry exactly %s" % (what,
                                                              list(plan_check.BALANCE_KEYS)))
        return
    for key, value in balance.items():
        if value not in plan_check.BALANCE_LEVELS:
            problems.append("%s balance.%s %r is not one of %s"
                            % (what, key, value, list(plan_check.BALANCE_LEVELS)))


def _response_problems(response, what, problems):
    if not isinstance(response, dict):
        problems.append("%s response is not a mapping" % what)
        return
    unknown = sorted(set(_keys(response)) - set(RESPONSE_KEYS))
    if unknown:
        problems.append("%s response carries unknown field(s) %s" % (what, unknown))
    if response.get("medium") not in plan_check.RESPONSE_MEDIA:
        problems.append("%s response medium %r is not one of %s"
                        % (what, response.get("medium"), list(plan_check.RESPONSE_MEDIA)))
    if response.get("response_space_policy") not in plan_check.RESPONSE_POLICIES:
        problems.append("%s response_space_policy %r is not one of %s"
                        % (what, response.get("response_space_policy"),
                           list(plan_check.RESPONSE_POLICIES)))
    location = response.get("location")
    if location is not None and location not in ("inherit",) + plan_check.RESPONSE_LOCATIONS:
        problems.append("%s response location %r is not inherit, on_handout, or separate_paper"
                        % (what, location))


def _artifact_problems(entry, n, seen_ids, declared_families, declared_weeks, source_ids,
                       problems, *, resolved, plan_contract=None):
    what = "artifact %d" % n
    if not isinstance(entry, dict):
        problems.append("%s is not a mapping" % what)
        return None
    disposition = entry.get("disposition")
    if disposition not in DISPOSITIONS:
        problems.append("%s disposition %r is not one of %s" % (what, disposition,
                                                                list(DISPOSITIONS)))
        return None
    if disposition == "produce":
        required, optional = ARTIFACT_PRODUCE_REQUIRED, ARTIFACT_PRODUCE_OPTIONAL
    elif disposition == "hold":
        required, optional = ARTIFACT_HOLD_REQUIRED, ARTIFACT_HELD_OPTIONAL
    else:
        required, optional = ARTIFACT_DEFER_REQUIRED, ARTIFACT_HELD_OPTIONAL
    have, want = set(entry), set(required)
    allowed = want | set(optional)
    missing = sorted(want - have)
    unknown = sorted(have - allowed)
    if missing or unknown:
        problems.append("%s (%s) key set mismatch (missing %s, unknown %s); the artifact grammar "
                        "is closed per disposition" % (what, disposition, missing, unknown))
        return None
    artifact_id = str(entry.get("artifact_id") or "")
    problems += ["%s %s" % (what, p) for p in _artifact_id_problems(artifact_id)]
    if artifact_id in seen_ids:
        problems.append("%s repeats artifact id %r; each planned assessment is one entry"
                        % (what, artifact_id))
    seen_ids.add(artifact_id)
    what = "artifact %s" % (artifact_id or n)
    family_key = str(entry.get("family_key") or "")
    if family_key not in declared_families:
        problems.append("%s names the undeclared family %r; every artifact expands a declared "
                        "syllabus family" % (what, family_key))
    plan_check._text(entry.get("title"), "%s title" % what, 1, 120, problems)
    _no_authority_claim(entry.get("title"), "%s title" % what, problems)
    if not str(entry.get("occurrence_id") or "").strip():
        problems.append("%s names no occurrence; every artifact fills exactly one slot the "
                        "syllabus and calendar derived" % what)
    # the artifact carries NO hand-written week or date: those are derived fields the resolver
    # stamps from the expansion, so a caller can neither move an assessment nor invent a sitting
    if resolved and "occurrence" in entry:
        occurrence = entry.get("occurrence")
        if not isinstance(occurrence, dict) or                 _keys(occurrence) != sorted(("week", "date", "unresolved")):
            problems.append("%s occurrence must carry exactly week, date, and unresolved on a "
                            "resolved plan" % what)
    if disposition == "hold":
        plan_check._text(entry.get("hold_reason"), "%s hold_reason" % what, 1, 400, problems)
        return entry
    if disposition == "defer":
        plan_check._text(entry.get("defer_reason"), "%s defer_reason" % what, 1, 400, problems)
        return entry
    plan_check._text(entry.get("purpose"), "%s purpose" % what, 1, 240, problems)
    _no_authority_claim(entry.get("purpose"), "%s purpose" % what, problems)
    _coverage_problems(entry.get("coverage"), what, problems)
    align = entry.get("alignment_source_ids")
    if not isinstance(align, list) or not (1 <= len(align) <= 10):
        problems.append("%s alignment_source_ids must name 1..10 declared sources" % what)
    else:
        for source_id in align:
            if source_id not in source_ids:
                problems.append("%s names the undeclared alignment source %r" % (what, source_id))
    _expectation_problems(entry.get("expectations"), what, problems)
    _balance_problems(entry.get("balance"), what, problems)
    plan_check._string_list(entry.get("allowed_resources"), "%s allowed_resources" % what,
                            0, 10, 120, problems)
    _response_problems(entry.get("response"), what, problems)
    problems += vis.visual_plan_problems(
        {"visual_contract": plan_contract,
         "visual_stimuli": entry.get("visual_stimuli"),
         "visual_waiver": entry.get("visual_waiver")},
        balance=entry.get("balance") if isinstance(entry.get("balance"), dict) else {},
        declared_source_ids=source_ids, what=what)
    for slot in ("document_structure", "pdf_appearance"):
        if slot in entry:
            plan_check._pin_problems(entry.get(slot), "%s %s" % (what, slot), problems,
                                     resolved=False)
    child = entry.get("child_plan")
    if resolved:
        if not isinstance(child, dict) or _keys(child) != sorted(CHILD_PLAN_KEYS):
            problems.append("%s child_plan must carry exactly %s on a resolved program plan"
                            % (what, list(CHILD_PLAN_KEYS)))
            return entry
        expected_ref = "children/%s.plan.yml" % artifact_id
        if child.get("ref") != expected_ref:
            problems.append("%s child_plan.ref %r is not %r" % (what, child.get("ref"),
                                                                expected_ref))
        digest = str(child.get("plan_digest") or "")
        if not SHA256_RX.fullmatch(digest):
            problems.append("%s child_plan.plan_digest is not 64-hex" % what)
        match = CHILD_RESOLVED_RX.fullmatch(str(child.get("resolved_ref") or ""))
        if not match:
            problems.append("%s child_plan.resolved_ref %r is not a digest-scoped child plan "
                            "artifact name" % (what, child.get("resolved_ref")))
        else:
            if match.group(1) != artifact_id:
                problems.append("%s child_plan.resolved_ref names another artifact's plan" % what)
            if SHA256_RX.fullmatch(digest) and match.group(2) != digest[:12]:
                problems.append("%s child_plan.resolved_ref is outside its own digest scope"
                                % what)
    elif child is not None:
        # tolerated for idempotence: a request re-validated after resolution keeps its bindings
        if not isinstance(child, dict) or _keys(child) != sorted(CHILD_PLAN_KEYS):
            problems.append("%s child_plan, when present, must carry exactly %s"
                            % (what, list(CHILD_PLAN_KEYS)))
    return entry


DOCTRINE_KEYS = ("ecology", "depth_roles", "coverage", "validity")
ECOLOGY_KEYS = ("mode", "deep_practice_floor", "homework_equivalent_count",
                "consecutive_light_weeks_max", "exam_support", "waivers")
ECOLOGY_REQUIRED = ("mode", "deep_practice_floor", "homework_equivalent_count",
                    "consecutive_light_weeks_max", "exam_support", "waivers")
EXAM_SUPPORT_KEYS = ("exam_family", "supported_by_family")
WAIVER_KEYS = ("finding", "rationale")
ROLE_REQUIRED = ("depth_level", "assessment_role", "deep_practice")
ROLE_DEEP_REQUIRED = ("substantive_task_count", "production_mode", "role_signals")
COVERAGE_KEYS_DOCTRINE = ("outcomes", "orphans")
OUTCOME_KEYS = ("outcome_id", "covered_by_family", "evidence_role")
EVIDENCE_ROLES = ("primary", "supporting")
VALIDITY_KEYS = ("mode", "rationale")


def _doctrine_problems(doctrine, declared_families, problems):
    """The closed grammar of the human-declared doctrine block.

    EVERYTHING HERE IS A HUMAN DECLARATION. Values that are mechanically knowable from the
    governed calendar or the approved inventory — course length, produced status, member
    references, coverage status, package accounting — are DERIVED by the projection and may not
    be asserted here, so a caller can never state one that disagrees with what the human
    approved."""
    if not isinstance(doctrine, dict):
        problems.append("doctrine must be a mapping; the retained course-level doctrine is "
                        "declared, never omitted")
        return
    have = sorted(str(k) for k in doctrine)
    if have != sorted(DOCTRINE_KEYS):
        problems.append("doctrine key set mismatch (missing %s, unknown %s); the doctrine "
                        "grammar is closed"
                        % (sorted(set(DOCTRINE_KEYS) - set(have)),
                           sorted(set(have) - set(DOCTRINE_KEYS))))
        return

    # --- ecology --------------------------------------------------------------------------
    ecology = doctrine.get("ecology")
    if not isinstance(ecology, dict) or \
            sorted(str(k) for k in ecology) != sorted(ECOLOGY_KEYS):
        problems.append("doctrine.ecology must carry exactly %s (course length is derived from "
                        "the calendar, never declared)" % list(ECOLOGY_KEYS))
    else:
        if ecology.get("mode") != "full_course":
            problems.append("doctrine.ecology.mode %r is not full_course; a whole-course "
                            "assessment program is judged as a full course"
                            % ecology.get("mode"))
        for key in ("deep_practice_floor", "homework_equivalent_count",
                    "consecutive_light_weeks_max"):
            value = ecology.get(key)
            if not isinstance(value, int) or isinstance(value, bool) or value < 0:
                problems.append("doctrine.ecology.%s must be a whole number" % key)
        support = ecology.get("exam_support")
        if not isinstance(support, list):
            problems.append("doctrine.ecology.exam_support must be a list")
        else:
            for n, entry in enumerate(support, 1):
                what = "doctrine.ecology.exam_support %d" % n
                if not isinstance(entry, dict) or \
                        sorted(str(k) for k in entry) != sorted(EXAM_SUPPORT_KEYS):
                    problems.append("%s must carry exactly %s; whether the support was actually "
                                    "produced is derived, never asserted"
                                    % (what, list(EXAM_SUPPORT_KEYS)))
                    continue
                for key in EXAM_SUPPORT_KEYS:
                    family = str(entry.get(key) or "")
                    if family not in declared_families:
                        problems.append("%s names %r, which this program does not declare as an "
                                        "assessment family" % (what, family))
        waivers = ecology.get("waivers")
        if not isinstance(waivers, list):
            problems.append("doctrine.ecology.waivers must be a list")
        else:
            for n, entry in enumerate(waivers, 1):
                what = "doctrine.ecology.waivers %d" % n
                if not isinstance(entry, dict) or \
                        sorted(str(k) for k in entry) != sorted(WAIVER_KEYS):
                    problems.append("%s must carry exactly %s" % (what, list(WAIVER_KEYS)))
                    continue
                if not doctrine_model.ap.substantive_rationale(entry.get("rationale")):
                    problems.append("%s carries no substantive rationale; a waiver states in "
                                    "specific terms why the shortfall is acceptable, or it is "
                                    "not declared" % what)

    # --- one depth role per declared family -------------------------------------------------
    roles = doctrine.get("depth_roles")
    if not isinstance(roles, dict):
        problems.append("doctrine.depth_roles must be a mapping of family to declared role")
    else:
        missing = sorted(set(declared_families) - {str(k) for k in roles})
        unknown = sorted({str(k) for k in roles} - set(declared_families))
        if missing:
            problems.append("doctrine.depth_roles declares no role for %s; the retained ecology "
                            "doctrine judges every family a program assesses" % missing)
        if unknown:
            problems.append("doctrine.depth_roles names %s, which this program does not declare "
                            "as assessment families" % unknown)
        for family, role in roles.items():
            what = "doctrine.depth_roles %r" % family
            if not isinstance(role, dict):
                problems.append("%s is not a mapping" % what)
                continue
            allowed = set(ROLE_REQUIRED) | set(ROLE_DEEP_REQUIRED)
            extra = sorted({str(k) for k in role} - allowed)
            absent = sorted(set(ROLE_REQUIRED) - {str(k) for k in role})
            if extra or absent:
                problems.append("%s key set mismatch (missing %s, unknown %s)"
                                % (what, absent, extra))
                continue
            depth = str(role.get("depth_level") or "")
            if depth not in doctrine_model.DEPTH_LEVELS:
                problems.append("%s depth_level %r is not one of %s"
                                % (what, depth, list(doctrine_model.DEPTH_LEVELS)))
                continue
            claimed = role.get("deep_practice")
            if claimed not in (True, False):
                problems.append("%s must declare deep_practice as true or false" % what)
                continue
            recomputed = depth in doctrine_model.ap.DEEP_DEPTHS
            if claimed != recomputed:
                problems.append("%s declares deep_practice %r at depth level %r; only %s count "
                                "as deep practice, and the retained doctrine recomputes it — a "
                                "declaration that disagrees with its own depth level is a "
                                "dishonest record"
                                % (what, claimed, depth,
                                   list(doctrine_model.ap.DEEP_DEPTHS)))
                continue
            deep_absent = sorted(set(ROLE_DEEP_REQUIRED) - {str(k) for k in role})
            if recomputed and deep_absent:
                problems.append("%s is deep practice and must also declare %s"
                                % (what, deep_absent))
            if not recomputed and any(k in role for k in ROLE_DEEP_REQUIRED):
                problems.append("%s is not deep practice and may not declare deep-practice "
                                "detail" % what)
            if recomputed:
                count = role.get("substantive_task_count")
                if not isinstance(count, int) or isinstance(count, bool) or count < 1:
                    problems.append("%s substantive_task_count must be a positive whole number"
                                    % what)
                mode = str(role.get("production_mode") or "")
                if mode not in doctrine_model.intensity_check.PRODUCTION_MODES:
                    problems.append("%s production_mode %r is not one of the retained doctrine's "
                                    "modes" % (what, mode))
                signals = role.get("role_signals")
                if not isinstance(signals, list) or not signals or \
                        any(not str(s).strip() for s in signals):
                    problems.append("%s must name at least one role signal" % what)

    # --- coverage intentions ----------------------------------------------------------------
    coverage = doctrine.get("coverage")
    if not isinstance(coverage, dict) or \
            sorted(str(k) for k in coverage) != sorted(COVERAGE_KEYS_DOCTRINE):
        problems.append("doctrine.coverage must carry exactly %s"
                        % list(COVERAGE_KEYS_DOCTRINE))
    else:
        outcomes = coverage.get("outcomes")
        if not isinstance(outcomes, list) or not outcomes:
            problems.append("doctrine.coverage.outcomes must declare at least one outcome")
        else:
            seen = set()
            for n, entry in enumerate(outcomes, 1):
                what = "doctrine.coverage.outcomes %d" % n
                if not isinstance(entry, dict):
                    problems.append("%s is declared as a bare value; the retained ledger carries "
                                    "outcome MAPPINGS (an outcome with the family that covers "
                                    "it)" % what)
                    continue
                if sorted(str(k) for k in entry) != sorted(OUTCOME_KEYS):
                    problems.append("%s must carry exactly %s (whether it ended up covered is "
                                    "derived from what was produced)" % (what, list(OUTCOME_KEYS)))
                    continue
                outcome_id = str(entry.get("outcome_id") or "").strip()
                if not outcome_id:
                    problems.append("%s declares no outcome_id" % what)
                elif outcome_id in seen:
                    problems.append("%s repeats outcome %r; each outcome is declared once"
                                    % (what, outcome_id))
                seen.add(outcome_id)
                family = str(entry.get("covered_by_family") or "")
                if family not in declared_families:
                    problems.append("%s names covering family %r, which this program does not "
                                    "declare" % (what, family))
                if entry.get("evidence_role") not in EVIDENCE_ROLES:
                    problems.append("%s evidence_role %r is not one of %s"
                                    % (what, entry.get("evidence_role"), list(EVIDENCE_ROLES)))
        orphans = coverage.get("orphans")
        if not isinstance(orphans, dict) or \
                sorted(str(k) for k in orphans) != ["outcomes_without_assessment"]:
            problems.append("doctrine.coverage.orphans must carry exactly "
                            "outcomes_without_assessment")
        elif not isinstance(orphans.get("outcomes_without_assessment"), list):
            problems.append("doctrine.coverage.orphans.outcomes_without_assessment must be a "
                            "list")

    # --- the validity disposition -----------------------------------------------------------
    validity = doctrine.get("validity")
    if not isinstance(validity, dict) or \
            sorted(str(k) for k in validity) != sorted(VALIDITY_KEYS):
        problems.append("doctrine.validity must carry exactly %s" % list(VALIDITY_KEYS))
    else:
        mode = str(validity.get("mode") or "")
        if mode in doctrine_model.SUPPRESSING_VALIDITY_MODES:
            problems.append("doctrine.validity.mode %r would make the retained doctrine judge a "
                            "rendered-semantic review — a reviewer's reading of a rendered "
                            "assessment — which this path does not hold and will not "
                            "manufacture; declare %r with a rationale that says so"
                            % (mode, doctrine_model.VALIDITY_DISPOSITION_MODE))
        elif mode != doctrine_model.VALIDITY_DISPOSITION_MODE:
            problems.append("doctrine.validity.mode %r is not the one disposition this path may "
                            "declare (%r)" % (mode, doctrine_model.VALIDITY_DISPOSITION_MODE))
        elif not doctrine_model.ap.substantive_rationale(validity.get("rationale")):
            problems.append("doctrine.validity carries no substantive rationale; work that is "
                            "deliberately not performed says in specific terms why")


def _coverage_binding_problems(doctrine, artifacts, problems):
    """THE COVERAGE BINDING, CHECKED IN THE PLAN (CURR-GUIDE-V02-ASSESSMENT-HARDEN-001). At package
    time the retained coverage checker binds every produced member to the coverage row of its own
    family, and a family that no declared outcome names leaves its members unbound, which refuses
    the whole package after every child was produced. Every produce-disposition artifact must be
    produced, so that outcome is decided here: each family with an artifact to produce names at
    least one outcome in doctrine.coverage.outcomes. Held and deferred artifacts bind nothing. Only a
    well-formed coverage block is read; its own grammar problems are reported above."""
    coverage = doctrine.get("coverage") if isinstance(doctrine, dict) else None
    outcomes = coverage.get("outcomes") if isinstance(coverage, dict) else None
    if not isinstance(outcomes, list) or not outcomes:
        return
    covered = {str(o.get("covered_by_family") or "") for o in outcomes if isinstance(o, dict)}
    counts = {}
    for entry in artifacts or []:
        if isinstance(entry, dict) and entry.get("disposition") == "produce":
            family = str(entry.get("family_key") or "")
            if family:
                counts[family] = counts.get(family, 0) + 1
    for family in sorted(f for f in counts if f not in covered):
        problems.append("doctrine.coverage binds no outcome to family %r, which has %d "
                        "assessment(s) to produce; each produced member is bound to a coverage "
                        "entry of its own family (coverage_entry_ref), so name the family as "
                        "covered_by_family for at least one outcome, or hold or defer its "
                        "assessments" % (family, counts[family]))


def _plan_problems(plan, *, resolved):
    problems = []
    if not isinstance(plan, dict):
        return ["the program plan is not a mapping"]
    # NO UNDERSCORE SIDE-CHANNEL. The single-document kernel tolerates underscore-prefixed keys
    # (they never join its identity), but a program plan is frozen into the produced package where
    # a human reads it: a key outside the digest could sit in that file saying anything at all
    # while the record still hashes to the approved digest. The program grammar admits none.
    hidden = sorted(str(k) for k in plan if str(k).startswith("_"))
    if hidden:
        problems.append("the program plan carries underscore-prefixed key(s) %s; the program "
                        "grammar admits no field outside its own identity, because this record is "
                        "frozen where a human reads it" % hidden)
    have = set(str(k) for k in plan if not str(k).startswith("_"))
    want = set(PLAN_KEYS) - {"resolution", "unresolved_blockers", "assumptions", "ambiguities",
                             "visual_contract"}
    allowed = set(PLAN_KEYS)
    missing = sorted(want - have)
    unknown = sorted(have - allowed)
    if missing or unknown:
        return ["program plan key set mismatch (missing %s, unknown %s); the plan grammar is "
                "closed" % (missing, unknown)]
    if plan.get("schema_type") != SCHEMA:
        problems.append("schema_type %r is not %s" % (plan.get("schema_type"), SCHEMA))
    if not PLAN_ID_RX.fullmatch(str(plan.get("plan_id") or "")):
        problems.append("plan_id is not an app- slug")
    if str(plan.get("kernel_version")) != KERNEL_VERSION:
        problems.append("kernel_version %r is not %s" % (plan.get("kernel_version"),
                                                         KERNEL_VERSION))
    course = plan.get("course")
    if not isinstance(course, dict) or _keys(course) != sorted(("title", "label", "term")):
        problems.append("course must carry exactly title, label, and term")
    else:
        for key in ("title", "label", "term"):
            plan_check._text(course.get(key), "course %s" % key, 1, 120, problems)

    syllabus = plan.get("syllabus")
    if not isinstance(syllabus, dict):
        problems.append("syllabus is not a mapping")
    else:
        have_s = set(syllabus)
        want_s = {"path", "sha256", "status"}
        allowed_s = set(SYLLABUS_KEYS)
        if (want_s - have_s) or (have_s - allowed_s):
            problems.append("syllabus key set mismatch (missing %s, unknown %s)"
                            % (sorted(want_s - have_s), sorted(have_s - allowed_s)))
        else:
            problems += ["syllabus path %s" % p
                         for p in plan_check._safe_relative_problems(syllabus.get("path"))]
            if not SHA256_RX.fullmatch(str(syllabus.get("sha256") or "")):
                problems.append("syllabus sha256 is not a 64-hex digest")
            if syllabus.get("status") not in SYLLABUS_STATUSES:
                problems.append("syllabus status %r is not one of %s"
                                % (syllabus.get("status"), list(SYLLABUS_STATUSES)))
            extraction = syllabus.get("extraction")
            if extraction is None:
                if resolved:
                    problems.append("a resolved program plan records its deterministic syllabus "
                                    "extraction")
            elif not isinstance(extraction, dict) or \
                    _keys(extraction) != sorted(EXTRACTION_KEYS):
                problems.append("syllabus extraction must carry exactly %s"
                                % list(EXTRACTION_KEYS))
            else:
                if extraction.get("method") not in EXTRACTION_METHODS:
                    problems.append("syllabus extraction method %r is not one of %s"
                                    % (extraction.get("method"), list(EXTRACTION_METHODS)))
                if not SHA256_RX.fullmatch(str(extraction.get("text_sha256") or "")):
                    problems.append("syllabus extraction text_sha256 is not a 64-hex digest")

    declared_families = {}
    declared_weeks = {}
    declarations = plan.get("syllabus_declarations")
    if not isinstance(declarations, dict) or _keys(declarations) != sorted(DECLARATION_KEYS):
        problems.append("syllabus_declarations must carry exactly %s" % list(DECLARATION_KEYS))
    else:
        families = declarations.get("families")
        if not isinstance(families, list) or not (1 <= len(families) <= 12):
            problems.append("syllabus_declarations must declare 1..12 families")
        else:
            seen_keys = set()
            total_weight = 0.0
            weights_ok = True
            for n, entry in enumerate(families, 1):
                validated = _family_problems(entry, n, seen_keys, problems)
                if validated is None:
                    weights_ok = False
                    continue
                declared_families[str(validated.get("family_key") or "")] = validated
                weight = (validated.get("weight") or {}).get("percent")                     if isinstance(validated.get("weight"), dict) else None
                if isinstance(weight, (int, float)) and not isinstance(weight, bool):
                    total_weight += float(weight)
                else:
                    weights_ok = False
            if weights_ok and abs(total_weight - 100.0) > 0.01:
                problems.append("declared family weights sum to %s, not 100; the grading "
                                "structure is declared completely or not at all" % total_weight)
        declared_weeks = _calendar_problems(declarations.get("calendar"), problems)

    sources = plan.get("public_sources")
    source_ids = set()
    if not isinstance(sources, list) or not (1 <= len(sources) <= 10):
        problems.append("public_sources must list 1..10 sources")
    else:
        for n, source in enumerate(sources, 1):
            _source_entry_problems(source, n, source_ids, problems)
        byte_bound_alignment = any(
            isinstance(s, dict) and s.get("role") in plan_check.ALIGNMENT_ROLES
            and s.get("access") in plan_check.BYTE_BOUND_ACCESS for s in sources)
        if not byte_bound_alignment:
            problems.append("no byte-bound alignment source is declared; the program's coverage "
                            "claims must rest on course bytes actually read")

    program = plan.get("program")
    if not isinstance(program, dict) or _keys(program) != sorted(("title", "purpose")):
        problems.append("program must carry exactly title and purpose")
    else:
        plan_check._text(program.get("title"), "program title", 1, 120, problems)
        plan_check._text(program.get("purpose"), "program purpose", 1, 400, problems)

    artifacts = plan.get("artifacts")
    produce_count = 0
    if not isinstance(artifacts, list) or not (1 <= len(artifacts) <= 60):
        problems.append("artifacts must list 1..60 planned assessments")
    else:
        seen_ids = set()
        claimed = []
        for n, entry in enumerate(artifacts, 1):
            validated = _artifact_problems(entry, n, seen_ids, declared_families, declared_weeks,
                                           source_ids, problems, resolved=resolved,
                                           plan_contract=plan.get("visual_contract"))
            if validated is None:
                continue
            claimed.append(str(validated.get("occurrence_id") or ""))
            if validated.get("disposition") == "produce":
                produce_count += 1

        # THE COMPLETENESS RULE, stated as an EXACT correspondence. The occurrence universe is
        # DERIVED from the structured declarations and the governed calendar; the inventory must
        # account for exactly that universe, one artifact per occurrence. Deleting a required
        # occurrence, inventing an unsupported one, or quietly re-pointing one all refuse here.
        # The caller chooses each artifact's CONTENT and DISPOSITION; it never chooses which
        # assessments exist.
        _doctrine_problems(plan.get("doctrine"), set(declared_families),
                           problems)
        _coverage_binding_problems(plan.get("doctrine"), artifacts, problems)
        declarations = plan.get("syllabus_declarations")
        if isinstance(declarations, dict) and declared_families and not problems:
            try:
                derived = cadence_model.universe_ids(declarations)
            except (KeyError, TypeError, ValueError) as exc:
                problems.append("the occurrence universe could not be derived from the declared "
                                "cadences and calendar: %s" % exc)
                derived = None
            if derived is not None:
                missing = [oid for oid in derived if oid not in claimed]
                unsupported = [oid for oid in claimed if oid not in derived]
                repeated = sorted({oid for oid in claimed if claimed.count(oid) > 1})
                if missing:
                    problems.append("the inventory omits %d assessment(s) the syllabus and "
                                    "calendar require: %s; an inventory accounts for every "
                                    "derived occurrence or it is not the syllabus's inventory"
                                    % (len(missing), missing[:6]))
                if unsupported:
                    problems.append("the inventory carries %d assessment(s) no declared cadence "
                                    "supports: %s; an artifact exists because the syllabus and "
                                    "calendar derived it, never because the caller wrote one"
                                    % (len(unsupported), unsupported[:6]))
                if repeated:
                    problems.append("occurrence(s) %s are claimed by more than one artifact; "
                                    "each derived sitting is filled exactly once" % repeated)
                unresolved = {o["occurrence_id"] for o in
                              cadence_model.expand_universe(declarations)[0]
                              if o.get("unresolved")}
                for entry in artifacts:
                    if not isinstance(entry, dict):
                        continue
                    if str(entry.get("occurrence_id") or "") in unresolved                             and entry.get("disposition") == "produce":
                        problems.append("artifact %r fills an UNRESOLVED slot and is marked for "
                                        "production; the syllabus does not pin that assessment "
                                        "down, so it is held or deferred with a reason until a "
                                        "human resolves it" % entry.get("artifact_id"))

    for key, lo, hi in (("assumptions", 0, 20), ("ambiguities", 0, 20),
                        ("unresolved_blockers", 0, 10)):
        if key in plan:
            plan_check._string_list(plan.get(key), key, lo, hi, 400, problems)

    target = str(plan.get("target_root") or "").strip()
    if not target:
        problems.append("the plan names no target root")
    elif ".." in target.replace("\\", "/").split("/"):
        problems.append("target_root traverses upward")

    ceiling = plan.get("ceiling")
    if not isinstance(ceiling, dict) or _keys(ceiling) != sorted(plan_check.CEILING_KEYS) or \
            any(ceiling.get(key) is not True for key in plan_check.CEILING_KEYS):
        problems.append("ceiling must assert exactly %s, every one true"
                        % list(plan_check.CEILING_KEYS))

    resolution = plan.get("resolution")
    admitted_shapes = (sorted(RESOLUTION_KEYS), sorted(LEGACY_RESOLUTION_KEYS))
    if resolved:
        if not isinstance(resolution, dict) or _keys(resolution) not in admitted_shapes:
            problems.append("a resolved program plan records resolution with exactly %s, or the "
                            "recorded pre-epoch shape %s"
                            % (list(RESOLUTION_KEYS), list(LEGACY_RESOLUTION_KEYS)))
        else:
            if resolution.get("children_resolved") != produce_count:
                problems.append("resolution.children_resolved %r does not equal the %d artifacts "
                                "planned for production" % (resolution.get("children_resolved"),
                                                            produce_count))
            plan_check._text(resolution.get("note"), "resolution note", 1, 400, problems)
            if _keys(resolution) == sorted(RESOLUTION_KEYS):
                source_ref = str(resolution.get("standing_defaults_source") or "")
                if not source_ref.replace("\\", "/").startswith("decisions/"):
                    problems.append("resolution.standing_defaults_source is outside decisions/")
                if not plan_check.SHA256_RX.fullmatch(
                        str(resolution.get("decision_record_sha256") or "")):
                    problems.append("resolution binds no 64-hex decision record digest")
                # THE STANDING VISUAL ARRANGEMENT: a program resolved from any epoch OUTSIDE
                # the closed pre-visual list carries the visual-contract pair — the resolver
                # fills it when the request omits it, so a resolved program without one was
                # stripped or forged, never legitimately resolved.
                if not plan_check.is_pre_visual_epoch(
                        resolution.get("standing_defaults_source"),
                        resolution.get("decision_record_sha256")) \
                        and plan.get("visual_contract") is None:
                    problems.append("this program resolved from an epoch that binds the "
                                    "standing visual arrangement but carries no "
                                    "visual_contract; the standing arrangement is inherited, "
                                    "never silently omitted")
    elif resolution is not None:
        if not isinstance(resolution, dict) or _keys(resolution) not in admitted_shapes:
            problems.append("resolution, when present, must carry exactly %s, or the recorded "
                            "pre-epoch shape %s"
                            % (list(RESOLUTION_KEYS), list(LEGACY_RESOLUTION_KEYS)))
    return problems


def pre_resolution_problems(plan):
    """Structural validation of a REQUEST program plan (resolution-computed fields tolerated when
    present and well-formed, for idempotence)."""
    return _plan_problems(plan, resolved=False)


def validate_plan(plan):
    """Structural validation of a RESOLVED program plan."""
    return _plan_problems(plan, resolved=True)


# The fixture's structured declarations, defined ONCE so the artifact list below is EXPANDED
# from exactly the declarations the fixture plan carries — the fixture can never drift out of
# correspondence with the model it exercises.
_FIXTURE_DECLARATIONS = {
    "families": [
        {"family_key": "exit_tickets", "syllabus_name": "Exit tickets",
         "document_family": "exit_ticket",
         "weight": {"percent": 20,
                    "evidence": "Exit tickets are worth 20 percent of the grade."},
         "cadence": {"kind": "recurring_weekdays", "weekdays": ["monday", "wednesday"],
                     "weeks": "all",
                     "evidence": "Exit tickets are collected each Monday and Wednesday.",
                     "corroboration": "mechanical"},
         "allowed_resources": [], "drop_policy_note": "lowest two dropped"},
        {"family_key": "weekly_quizzes", "syllabus_name": "Weekly quizzes",
         "document_family": "quiz_exam",
         "weight": {"percent": 30,
                    "evidence": "Weekly quizzes are worth 30 percent of the grade."},
         "cadence": {"kind": "weekly", "weekday": "friday", "weeks": "all",
                     "evidence": "A quiz closes each week on Friday.",
                     "corroboration": "mechanical"},
         "allowed_resources": ["a basic calculator"]},
        {"family_key": "homework", "syllabus_name": "Homework",
         "document_family": "problem_set",
         "weight": {"percent": 40,
                    "evidence": "Homework is worth 40 percent of the grade."},
         "cadence": {"kind": "approximately_biweekly", "weekday": "thursday",
                     "interval_weeks": 2, "start_week": 2,
                     "evidence": "Homework is assigned every two weeks.",
                     "corroboration": "mechanical"},
         "allowed_resources": []},
        {"family_key": "project", "syllabus_name": "Course project",
         "document_family": "analytic_project_brief",
         "weight": {"percent": 10,
                    "evidence": "The project is worth 10 percent of the grade."},
         "cadence": {"kind": "ambiguous",
                     "unresolved_reason": "check-point dates are posted later",
                     "evidence": "Project check-points will be posted in the course space.",
                     "corroboration": "human_interpreted",
                     "interpretation_note": "Project check-points will be posted in the course "
                                            "space."},
         "allowed_resources": []},
    ],
    "calendar": {
        "term_start": "2099-08-24", "term_end": "2099-09-18",
        "term_evidence": ["Classes begin 2099-08-24.", "Classes end 2099-09-18."],
        "weeks": [
            {"week": 1, "start_date": "2099-08-24", "label": "Data and evidence"},
            {"week": 2, "start_date": "2099-08-31", "label": "Study design"},
            {"week": 3, "start_date": "2099-09-07", "label": "Summaries"},
            {"week": 4, "start_date": "2099-09-14", "label": "Comparisons"},
        ],
        "no_class_dates": [
            {"date": "2099-09-07", "note": "no class on the first Monday of September",
             "evidence": "There is no class on 2099-09-07."},
        ],
    },
}


# The fixture's human-declared doctrine. Course length, produced status, member references,
# coverage status, and package accounting are all DERIVED elsewhere and deliberately absent here.
_FIXTURE_DOCTRINE = {
    "ecology": {"mode": "full_course", "deep_practice_floor": 1,
                "homework_equivalent_count": 1, "consecutive_light_weeks_max": 3,
                "exam_support": [], "waivers": []},
    "depth_roles": {
        "exit_tickets": {"depth_level": "light", "assessment_role": "formative_check",
                         "deep_practice": False},
        "weekly_quizzes": {"depth_level": "moderate", "assessment_role": "formative_check",
                           "deep_practice": False},
        "homework": {"depth_level": "deep", "assessment_role": "homework_problem_set",
                     "deep_practice": True, "substantive_task_count": 4,
                     "production_mode": "multi_step_computation",
                     "role_signals": ["multi_step_computation", "evidence_based_argument"]},
        "project": {"depth_level": "cumulative", "assessment_role": "project",
                    "deep_practice": True, "substantive_task_count": 4,
                    "production_mode": "synthesis_project",
                    "role_signals": ["generated_artifact", "claim_limits_or_reflection"]},
    },
    "coverage": {"outcomes": [
        {"outcome_id": "o1", "covered_by_family": "homework", "evidence_role": "primary"},
        {"outcome_id": "o2", "covered_by_family": "exit_tickets",
         "evidence_role": "supporting"},
        {"outcome_id": "o3", "covered_by_family": "weekly_quizzes",
         "evidence_role": "supporting"},
        {"outcome_id": "o4", "covered_by_family": "project", "evidence_role": "primary"}],
        "orphans": {"outcomes_without_assessment": []}},
    "validity": {"mode": "intentionally_absent",
                 "rationale": "this drafting path holds no rendered semantic review because a "
                              "reviewer must read each rendered assessment, so the retained "
                              "validity doctrine is deliberately not performed here"},
}


def _fixture_artifacts():
    """One artifact per DERIVED occurrence, so the fixture exercises the exact correspondence the
    checker enforces."""
    universe, _exclusions = cadence_model.expand_universe(_FIXTURE_DECLARATIONS)
    artifacts = []
    for n, occurrence in enumerate(universe, 1):
        key = occurrence["family_key"]
        artifact_id = occurrence["occurrence_id"].replace("_", "-")
        if occurrence.get("unresolved"):
            artifacts.append({
                "artifact_id": artifact_id, "family_key": key,
                "occurrence_id": occurrence["occurrence_id"],
                "title": "Project brief", "disposition": "defer",
                "defer_reason": "the syllabus declares check-points but does not date them"})
            continue
        artifacts.append({
            "artifact_id": artifact_id, "family_key": key,
            "occurrence_id": occurrence["occurrence_id"],
            "title": "%s sitting %d" % (key.replace("_", " ").title(), n),
            "disposition": "produce",
            "purpose": "a synthetic check of the week's idea",
            "coverage": {"units": ["Week %s" % occurrence["week"]], "topics": ["a topic"],
                         "outcomes": ["state an outcome"]},
            "alignment_source_ids": ["site-notes"],
            "expectations": {"student_time_minutes": 10, "item_count": 1,
                             "item_types": ["short_written"]},
            "balance": {"interpretation": "heavy", "computation": "none",
                        "visual_reasoning": "none", "explanation": "light", "transfer": "none"},
            "allowed_resources": [],
            "response": {"medium": "on_paper", "response_space_policy": "inherit"}})
    return artifacts


def _valid_plan_fixture():
    import copy as _copy
    return {
        "schema_type": SCHEMA, "plan_id": "app-synthetic-check",
        "kernel_version": KERNEL_VERSION,
        "course": {"title": "Introductory Statistics (synthetic)", "label": "SYN 101",
                   "term": "Fall 2099"},
        "syllabus": {"path": "syllabus.md", "sha256": "cd" * 32, "status": "syllabus"},
        "syllabus_declarations": _copy.deepcopy(_FIXTURE_DECLARATIONS),
        "doctrine": _copy.deepcopy(_FIXTURE_DOCTRINE),
        "public_sources": [
            {"source_id": "site-notes", "title": "Synthetic course notes",
             "role": "coverage_basis", "access": "local_file", "path": "notes.md",
             "sha256": "ab" * 32},
        ],
        "program": {"title": "Synthetic course assessment program",
                    "purpose": "a complete first-half assessment set for the synthetic course"},
        "artifacts": _fixture_artifacts(),
        "assumptions": ["quiz timing was read from the weekly rhythm section"],
        "ambiguities": ["the final week carries no quiz day"],
        "target_root": "D:/synthetic-program-home/fall",
        "ceiling": {"draft_only": True, "no_publication": True, "no_lms": True,
                    "no_release": True, "no_answer_material": True},
    }


def self_test():
    import copy
    errs = []
    clean = _valid_plan_fixture()
    found = pre_resolution_problems(clean)
    if found:
        errs.append("clean request plan rejected: %s" % found)
    if not validate_plan(clean):
        errs.append("an unresolved plan must not validate as resolved (no extraction, no "
                    "child bindings)")
    # --- the occurrence-universe mutations item 1 requires --------------------------------
    occurrence_mutations = (
        ("a required occurrence deleted", lambda p: p["artifacts"].pop(3)),
        ("an unsupported occurrence invented", lambda p: p["artifacts"].append(
            dict(p["artifacts"][0], artifact_id="wk09-invented",
                 occurrence_id="exit_tickets-w09-mon"))),
        ("an occurrence claimed twice", lambda p: p["artifacts"].__setitem__(
            2, dict(p["artifacts"][2],
                    occurrence_id=p["artifacts"][1]["occurrence_id"]))),
        ("cadence changed while the old quote is retained", lambda p:
            p["syllabus_declarations"]["families"][0]["cadence"].update(
                {"weekdays": ["tuesday", "thursday"]})),
        ("a weekly cadence silently narrowed to fewer weeks", lambda p:
            p["syllabus_declarations"]["families"][1]["cadence"].update({"weeks": [1, 2]})),
        ("an unresolved slot claimed for production", lambda p: p["artifacts"].__setitem__(
            -1, dict(p["artifacts"][0],
                     artifact_id="project-forced",
                     occurrence_id="project-unresolved"))),
        ("a weight whose quote does not name its number", lambda p:
            p["syllabus_declarations"]["families"][0]["weight"].update({"percent": 25})),
        ("an excluded date whose quote does not name it", lambda p:
            p["syllabus_declarations"]["calendar"]["no_class_dates"][0].update(
                {"date": "2099-09-14"})),
        ("a term boundary no cited passage names", lambda p:
            p["syllabus_declarations"]["calendar"].update({"term_end": "2099-09-25"})),
        ("a mechanical claim the quote cannot support", lambda p:
            p["syllabus_declarations"]["families"][3]["cadence"].update(
                {"corroboration": "mechanical"})),
        ("a human-interpreted cadence with no passage", lambda p:
            p["syllabus_declarations"]["families"][3]["cadence"].pop("interpretation_note")),
    )
    for label, mutate in occurrence_mutations:
        candidate = copy.deepcopy(clean)
        mutate(candidate)
        if not pre_resolution_problems(candidate):
            errs.append("occurrence/evidence mutation not caught: %s" % label)

    # --- the doctrine grammar: human declarations only, closed, and self-consistent --------
    doctrine_mutations = (
        ("doctrine missing", lambda p: p.pop("doctrine")),
        ("unknown doctrine key", lambda p: p["doctrine"].update({"scoring": {}})),
        ("course length asserted", lambda p:
            p["doctrine"]["ecology"].update({"course_length_weeks": 4})),
        ("ecology mode not full_course", lambda p:
            p["doctrine"]["ecology"].update({"mode": "unit"})),
        ("missing family role", lambda p: p["doctrine"]["depth_roles"].pop("homework")),
        ("unknown family role", lambda p:
            p["doctrine"]["depth_roles"].update({"ghost": {
                "depth_level": "light", "assessment_role": "formative_check",
                "deep_practice": False}})),
        ("depth contradiction", lambda p:
            p["doctrine"]["depth_roles"]["exit_tickets"].update({"deep_practice": True})),
        ("stale deep flag", lambda p:
            p["doctrine"]["depth_roles"]["homework"].update({"deep_practice": False})),
        ("deep role without task count", lambda p:
            p["doctrine"]["depth_roles"]["homework"].pop("substantive_task_count")),
        ("unknown production mode", lambda p:
            p["doctrine"]["depth_roles"]["homework"].update({"production_mode": "hand_waving"})),
        ("exam support naming an undeclared family", lambda p:
            p["doctrine"]["ecology"].update({"exam_support": [
                {"exam_family": "midterm", "supported_by_family": "homework"}]})),
        ("exam support asserting the answer", lambda p:
            p["doctrine"]["ecology"].update({"exam_support": [
                {"exam_family": "project", "supported_by_family": "homework",
                 "supported_by_practice": True}]})),
        ("waiver without substantive rationale", lambda p:
            p["doctrine"]["ecology"].update({"waivers": [
                {"finding": "deep_practice_floor", "rationale": "fine"}]})),
        ("bare coverage outcome", lambda p:
            p["doctrine"]["coverage"].update({"outcomes": ["o1"]})),
        ("duplicate coverage outcome", lambda p:
            p["doctrine"]["coverage"]["outcomes"].append(
                dict(p["doctrine"]["coverage"]["outcomes"][0]))),
        ("coverage outcome without family", lambda p:
            p["doctrine"]["coverage"]["outcomes"][0].update({"covered_by_family": ""})),
        ("coverage outcome naming an undeclared family", lambda p:
            p["doctrine"]["coverage"]["outcomes"][0].update({"covered_by_family": "midterm"})),
        ("coverage status asserted", lambda p:
            p["doctrine"]["coverage"]["outcomes"][0].update({"coverage_status": "covered"})),
        ("validity required", lambda p: p["doctrine"]["validity"].update({"mode": "required"})),
        ("validity optional", lambda p: p["doctrine"]["validity"].update({"mode": "optional"})),
        ("validity rationale generic", lambda p:
            p["doctrine"]["validity"].update({"rationale": "not done"})),
        # (CURR-GUIDE-V02-ASSESSMENT-HARDEN-001) the Spring 2027 v02 shape: a family with
        # assessments to produce that no outcome names, refused in the plan, not at the package
        ("a produced family no outcome covers", lambda p:
            p["doctrine"]["coverage"]["outcomes"][2].update({"covered_by_family": "homework"})),
    )
    for label, mutate in doctrine_mutations:
        candidate = copy.deepcopy(clean)
        mutate(candidate)
        if not pre_resolution_problems(candidate):
            errs.append("doctrine mutation not caught: %s" % label)
    # ...and the other side: a family whose only assessment is deferred binds nothing, so leaving
    # it out of the coverage map is not refused by the coverage-binding rule
    candidate = copy.deepcopy(clean)
    candidate["doctrine"]["coverage"]["outcomes"] = [
        o for o in candidate["doctrine"]["coverage"]["outcomes"]
        if o.get("covered_by_family") != "project"]
    candidate["doctrine"]["coverage"]["orphans"]["outcomes_without_assessment"] = []
    unbound = [m for m in pre_resolution_problems(candidate) if "binds no outcome to family" in m]
    if unbound:
        errs.append("a deferred-only family was refused by the coverage-binding rule: %s"
                    % unbound[0])

    mutations = (
        ("unknown top-level key", lambda p: p.update({"grading_export": True})),
        ("bad plan id", lambda p: p.update({"plan_id": "adp-not-a-program"})),
        ("missing course term", lambda p: p["course"].pop("term")),
        ("bad syllabus digest", lambda p: p["syllabus"].update({"sha256": "zz"})),
        ("absolute syllabus path", lambda p: p["syllabus"].update({"path": "D:/etc/s.pdf"})),
        ("bad syllabus status", lambda p: p["syllabus"].update({"status": "webpage"})),
        ("weights not 100", lambda p: p["syllabus_declarations"]["families"][0]["weight"].update(
            {"percent": 15, "evidence": "Exit tickets are worth 15 percent of the grade."})),
        ("weight without evidence", lambda p:
            p["syllabus_declarations"]["families"][0]["weight"].update({"evidence": ""})),
        ("unknown document family", lambda p: p["syllabus_declarations"]["families"][0].update(
            {"document_family": "oral_exam"})),
        ("duplicate family key", lambda p: p["syllabus_declarations"]["families"][1].update(
            {"family_key": "exit_tickets"})),
        ("calendar week out of rhythm", lambda p:
            p["syllabus_declarations"]["calendar"]["weeks"][1].update(
                {"start_date": "2099-09-01"})),
        ("duplicate artifact id", lambda p: p["artifacts"][1].update(
            {"artifact_id": p["artifacts"][0]["artifact_id"]})),
        ("calendar without term evidence", lambda p:
            p["syllabus_declarations"]["calendar"].update({"term_evidence": []})),
        ("no-class date without evidence", lambda p:
            p["syllabus_declarations"]["calendar"]["no_class_dates"][0].update({"evidence": ""})),
        ("artifact for undeclared family", lambda p: p["artifacts"][0].update(
            {"family_key": "participation"})),
        ("artifact naming no occurrence", lambda p: p["artifacts"][0].update(
            {"occurrence_id": ""})),
        ("answer token in artifact id", lambda p: p["artifacts"][1].update(
            {"artifact_id": "wk02-answer-quiz"})),
        ("publication segment in artifact id", lambda p: p["artifacts"][1].update(
            {"artifact_id": "wk02-public-quiz"})),
        ("produce without coverage", lambda p: p["artifacts"][0].pop("coverage")),
        ("undeclared alignment source", lambda p: p["artifacts"][0].update(
            {"alignment_source_ids": ["ghost"]})),
        ("an artifact silently dropped", lambda p: p["artifacts"].pop(2)),
        ("an unknown family field", lambda p:
            p["syllabus_declarations"]["families"][0].update({"no_artifacts_note": "x"})),
        ("setting outside the closed values", lambda p:
            p["syllabus_declarations"]["families"][0].update(
                {"setting": {"value": "in-class", "evidence": "Exit tickets are done in class."}})),
        ("setting without evidence", lambda p:
            p["syllabus_declarations"]["families"][0].update(
                {"setting": {"value": "in_class", "evidence": ""}})),
        ("setting as a bare word", lambda p:
            p["syllabus_declarations"]["families"][0].update({"setting": "in_class"})),
        ("setting with an extra key", lambda p:
            p["syllabus_declarations"]["families"][0].update(
                {"setting": {"value": "in_class", "evidence": "x", "minutes": 10}})),
        ("alignment role on unverified source", lambda p: p["public_sources"].__setitem__(0,
            {"source_id": "site-notes", "title": "Synthetic course notes",
             "role": "coverage_basis", "access": "described_only"})),
        ("weight smuggled as text", lambda p:
            p["syllabus_declarations"]["families"][0]["weight"].update({"percent": "ten"})),
        ("bad ceiling", lambda p: p["ceiling"].update({"no_lms": False})),
        ("traversing target", lambda p: p.update({"target_root": "D:/a/../b"})),
        ("blocker over limit", lambda p: p.update({"unresolved_blockers": ["x" * 500]})),
    )
    for label, mutate in mutations:
        candidate = copy.deepcopy(clean)
        mutate(candidate)
        if not pre_resolution_problems(candidate):
            errs.append("mutation not caught: %s" % label)
    # a well-formed setting declaration validates on either closed value; absence still validates
    for value in SETTING_VALUES:
        candidate = copy.deepcopy(clean)
        candidate["syllabus_declarations"]["families"][0]["setting"] = {
            "value": value, "evidence": "Exit tickets are completed in class."}
        found = pre_resolution_problems(candidate)
        if found:
            errs.append("a declared %s setting was rejected: %s" % (value, found))

    resolved = copy.deepcopy(clean)
    resolved["syllabus"]["extraction"] = {"method": "plain_text", "text_sha256": "ef" * 32}
    digest = "12" * 32
    for artifact in resolved["artifacts"]:
        if artifact["disposition"] == "produce":
            artifact["child_plan"] = {
                "ref": "children/%s.plan.yml" % artifact["artifact_id"],
                "resolved_ref": "children/%s.plan.resolved.%s.yml" % (artifact["artifact_id"],
                                                                      digest[:12]),
                "plan_digest": digest}
    resolved["resolution"] = {"children_resolved": sum(
        1 for a in resolved["artifacts"] if a["disposition"] == "produce"),
                              "note": "children resolved against the recorded standing epoch"}
    found = validate_plan(resolved)
    if found:
        errs.append("clean resolved plan rejected: %s" % found)
    resolved_mutations = (
        ("missing extraction", lambda p: p["syllabus"].pop("extraction")),
        ("child binding for the wrong artifact", lambda p: p["artifacts"][0]["child_plan"].update(
            {"resolved_ref": "children/wk02-quiz.plan.resolved.%s.yml" % ("12" * 6)})),
        ("child binding outside its digest scope", lambda p:
            p["artifacts"][0]["child_plan"].update(
                {"resolved_ref": "children/wk01-exit-ticket-a.plan.resolved.%s.yml"
                                 % ("9" * 12)})),
        ("children_resolved wrong", lambda p: p["resolution"].update({"children_resolved": 1})),
    )
    for label, mutate in resolved_mutations:
        candidate = copy.deepcopy(resolved)
        mutate(candidate)
        if not validate_plan(candidate):
            errs.append("resolved mutation not caught: %s" % label)

    # --- the epoch-recording resolution grammar and the standing visual arrangement --------
    epoch_resolved = copy.deepcopy(resolved)
    epoch_resolved["resolution"] = dict(
        resolved["resolution"],
        standing_defaults_source="decisions/synthetic/epoch.yml",
        decision_record_sha256="ab" * 32)
    epoch_resolved["visual_contract"] = {
        "version": "0.2.0",
        "contract_record": "decisions/synthetic/visual_contract_proposal.yml",
        "contract_sha256": "ab" * 32,
        "activation_record": "decisions/synthetic/visual_contract_activation.yml",
        "activation_sha256": "cd" * 32}
    found = validate_plan(epoch_resolved)
    if found:
        errs.append("clean epoch-recording resolved plan rejected: %s" % found)
    epoch_mutations = (
        ("stripped standing visual contract", lambda p: p.pop("visual_contract")),
        ("partial epoch fields", lambda p: p["resolution"].pop("decision_record_sha256")),
        ("epoch source outside decisions", lambda p: p["resolution"].update(
            {"standing_defaults_source": "elsewhere/epoch.yml"})),
        ("epoch digest not hex", lambda p: p["resolution"].update(
            {"decision_record_sha256": "nope"})),
    )
    for label, mutate in epoch_mutations:
        candidate = copy.deepcopy(epoch_resolved)
        mutate(candidate)
        if not validate_plan(candidate):
            errs.append("epoch-resolution mutation not caught: %s" % label)
    return errs


def main(argv=None):
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--path", help="a program plan YAML to validate as a resolved plan")
    args = parser.parse_args(argv)
    if args.self_test:
        errs = self_test()
        for err in errs:
            print("SELF-TEST FAIL: %s" % err)
        print("check_assessment_program_plan_structure self-test: %s"
              % ("FAIL" if errs else "OK"))
        return 1 if errs else 0
    if args.path:
        record = yaml.safe_load(open(args.path, encoding="utf-8"))
        problems = validate_plan(record)
        for problem in problems:
            print("FINDING: %s" % problem)
        print("program plan: %s" % ("FAIL" if problems else "OK"))
        return 1 if problems else 0
    parser.print_help()
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
