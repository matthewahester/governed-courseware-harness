"""Plan inputs: shell-field hygiene, record and decision loading, the standing defaults read from the governed
decision record, and the plan-resolution helpers (ranges, the baseline scope, credits, source
qualifications and the offering binding).

Moved verbatim from scripts/_course_draft.py (CURR-HARNESS-V1-CODE-CLEANUP-001), which imports every name defined
here back, so callers keep reaching it there.
"""
from __future__ import annotations

import io
import os
import re
import yaml

import authoring_draft_grant as _adg
import check_course_draft_bundle as bundle_check
import check_course_draft_plan_structure as plan_check

from _gch.course_draft.common import file_digest, _refuse


DECISION_ROUTE = "decisions/"
DECISION_SCHEMA = "course_draft_owner_decision"
DEFAULT_SELECTOR = "decisions/authoring/course_draft_current_default.yml"
SELECTOR_SCHEMA = "course_draft_default_selector"

# Bounds on every production-scope range: numeric, ordered, nonnegative, and bounded. A range outside
# these is a recording error, not a plan choice.
RANGE_BOUNDS = {"prose_words": 20000, "meaning_bearing_visuals": 50}
FLOOR_BOUND = 20


def _range_problems(value, what, bound):
    """Everything wrong with one [lo, hi] production-scope range. Empty list = usable."""
    problems = []
    if not isinstance(value, (list, tuple)) or len(value) != 2:
        return ["%s is not a two-element [low, high] range: %r" % (what, value)]
    lo, hi = value
    for edge, name in ((lo, "low"), (hi, "high")):
        if isinstance(edge, bool) or not isinstance(edge, int):
            problems.append("%s %s edge %r is not an integer" % (what, name, edge))
    if problems:
        return problems
    if lo < 0:
        problems.append("%s low edge %d is negative" % (what, lo))
    if hi < lo:
        problems.append("%s is not ordered: [%d, %d]" % (what, lo, hi))
    if hi > bound:
        problems.append("%s high edge %d exceeds the recorded bound %d" % (what, hi, bound))
    return problems


def _floor_problems(value, what):
    if isinstance(value, bool) or not isinstance(value, int):
        return ["%s %r is not an integer" % (what, value)]
    if value < 0 or value > FLOOR_BOUND:
        return ["%s %d is outside 0..%d" % (what, value, FLOOR_BOUND)]
    return []


# =====================================================================================================
# SHELL-FIELD HYGIENE — every plan string a composed public page interpolates is measured first
# =====================================================================================================
def _shell_field_problem(value, what, *, table_or_link=False, max_len=2000):
    """One reason this interpolated value may not reach a composed shell page, or None."""
    text = str(value if value is not None else "")
    if "\r" in text or "\n" in text:
        return "%s carries a line break; interpolated shell fields are single-line" % what
    if len(text) > max_len:
        return "%s exceeds %d characters" % (what, max_len)
    if bundle_check.SHORTCODE_RX.search(text):
        return "%s carries a Quarto shortcode/include directive" % what
    if bundle_check.HTML_COMMENT_RX.search(text):
        return "%s carries an HTML comment" % what
    if bundle_check.AUTOLINK_RX.search(text):
        return "%s carries an autolink" % what
    if bundle_check.REFERENCE_USE_RX.search(text) or bundle_check.REFERENCE_DEF_RX.search(text):
        return "%s carries a reference-style link form" % what
    if re.search(r"</?[A-Za-z][A-Za-z0-9:-]*(?:\s|/?>)", text):
        return "%s carries a raw HTML tag" % what
    # NO interpolated plan string may carry a link seam or a URL token: addresses belong in the
    # structured source records, whose own url field is measured and whose rendering is composed —
    # a link smuggled through free prose would reach a student page outside the approved posture.
    if "](" in text:
        return ("%s carries a markdown link seam '](' — external addresses belong in the plan's "
                "structured sources, never inside free prose" % what)
    if re.search(r"(?i)(?<![\w.-])[a-z][a-z0-9+.-]*://", text):
        return ("%s carries a URL — external addresses belong in the plan's structured sources, "
                "whose access status and licence are measured and shown" % what)
    if table_or_link and re.search(r"[|\[\]]", text):
        return ("%s carries '|', '[', or ']' and is interpolated into a markdown table row or link "
                "label, where those characters change the page structure" % what)
    return None


def _printed_plan_fields(resolved):
    """Every free-text plan string a composed page or config interpolates: (the string, the field's name, whether
    it sits in a table row or a link label)."""
    course = resolved.get("course") or {}
    facts = resolved.get("syllabus_facts") or {}
    fields = [
        (course.get("title"), "course.title", True),
        (course.get("course_id"), "course.course_id", True),
        (course.get("contact_pattern"), "course.contact_pattern", False),
        (course.get("delivery_mode"), "course.delivery_mode", True),
        (facts.get("meeting_pattern"), "syllabus_facts.meeting_pattern", False),
        (facts.get("term"), "syllabus_facts.term", True),
        # course_intent is interpolated inside the landing hero's bracketed span, where '[' or ']'
        # would change the page structure — measured with the table/link character rule
        (" ".join(str(resolved.get("course_intent") or "").split()), "course_intent", True),
        (" ".join(str(resolved.get("audience") or "").split()), "audience", False),
        (" ".join(str(resolved.get("constraints") or "").split()), "constraints", False),
    ]
    for unit in resolved.get("units") or []:
        fields.append(((unit or {}).get("title"), "unit %s title" % (unit or {}).get("unit_id"), True))
        for topic in (unit or {}).get("topics") or []:
            fields.append((topic, "unit %s topic" % (unit or {}).get("unit_id"), True))
    for outcome in resolved.get("outcomes") or []:
        fields.append(((outcome or {}).get("outcome"), "outcome %s" % (outcome or {}).get("id"), False))
    posture = resolved.get("source_posture") or {}
    for source in posture.get("open_sources") or []:
        for key in ("title", "author_or_org", "role"):
            fields.append(((source or {}).get(key), "open source %s %s"
                           % ((source or {}).get("source_id"), key), True))
    fields.append((" ".join(str(posture.get("supplements_note") or "").split()),
                   "source_posture.supplements_note", False))
    return fields


def _plan_field_problems(resolved):
    """Shell-injection hygiene over every plan string a composed page or config interpolates."""
    problems = []
    calendar = (resolved.get("syllabus_facts") or {}).get("calendar") or {}
    for key in ("start_date", "end_date"):
        value = str(calendar.get(key) or "")
        if value and not re.match(r"^\d{4}-\d{2}-\d{2}$", value):
            problems.append("syllabus_facts.calendar.%s %r is not a plain YYYY-MM-DD date — calendar "
                            "values are interpolated into composed pages and admit nothing else"
                            % (key, value))
    for source in (resolved.get("source_posture") or {}).get("open_sources") or []:
        # the url is interpolated as a markdown LINK TARGET on two student-visible pages: it must be
        # a single-line https URL with no space, parenthesis, or bracket that would break or escape
        # the link syntax
        url = str((source or {}).get("url") or "")
        if url:
            if "\n" in url or "\r" in url:
                problems.append("open source %s url carries a line break" % (source or {}).get("source_id"))
            elif not url.lower().startswith("https://"):
                problems.append("open source %s url %r is not https" % ((source or {}).get("source_id"), url))
            elif re.search(r"[()<>\[\] ]", url):
                problems.append("open source %s url %r carries a space, bracket, or parenthesis, "
                                "which would break the markdown link target it is interpolated into"
                                % ((source or {}).get("source_id"), url))
    for value, what, in_table in _printed_plan_fields(resolved):
        problem = _shell_field_problem(value, what, table_or_link=in_table)
        if problem:
            problems.append(problem)
    return problems


# =====================================================================================================
# loading — records are FILES; loading one decides nothing
# =====================================================================================================
def _load_record(path, schema, what):
    if not os.path.isfile(path):
        _refuse("no %s record at %s" % (what, path))
    with io.open(path, encoding="utf-8") as fh:
        try:
            record = yaml.safe_load(fh) or {}
        except yaml.YAMLError as exc:
            _refuse("the %s record at %s is not parseable YAML (%s)"
                    % (what, path, " ".join(str(exc).split())[:160]))
    if not isinstance(record, dict):
        _refuse("the %s record at %s is not a YAML mapping" % (what, path))
    if record.get("schema_type") != schema:
        _refuse("not a %s record: %s (schema_type=%r)" % (schema, path, record.get("schema_type")))
    record = dict(record)
    record["_source_path"] = os.path.abspath(path).replace("\\", "/")
    record["_source_digest"] = file_digest(path)
    return record


# =====================================================================================================
# standing defaults — read from the governed decision record, never hardcoded
# =====================================================================================================
def _decision_reference(rel, base, what):
    """Resolve ONE historical decision reference SAFELY, or refuse.

    A resolved plan records the decision record it resolved from as a repository-relative path, and the
    kernel re-reads that record at every later seam. The reference is therefore measured with the same
    suspicion as any other path that reaches the filesystem: it must be relative, non-traversing, inside
    the governed decision route, free of symlinks and junctions in its lineage, and an existing regular
    file. A reference that leaves DECISION_ROUTE is refused outright rather than followed.
    """
    raw = str(rel or "").replace("\\", "/")
    if not raw:
        _refuse("%s names no decision record" % what)
    if os.path.isabs(raw) or raw.startswith("//") or (len(raw) > 1 and raw[1] == ":"):
        _refuse("%s is absolute, drive-qualified, or a UNC path: %s" % (what, rel))
    parts = [p for p in raw.split("/") if p]
    if any(p in (".", "..") for p in parts):
        _refuse("%s contains a traversal segment: %s" % (what, rel))
    if not raw.startswith(DECISION_ROUTE):
        _refuse("%s points outside the governed decision route %r: %s" % (what, DECISION_ROUTE, rel))
    path = os.path.abspath(os.path.join(base, *parts))
    try:
        inside = os.path.commonpath([os.path.realpath(path), os.path.realpath(base)]) \
            == os.path.realpath(base)
    except ValueError:
        inside = False
    if not inside:
        _refuse("%s escapes this repository: %s" % (what, rel))
    for anc in _adg._ancestors(path):
        if os.path.exists(anc) and _adg._link_like(anc):
            _refuse("%s reaches its decision record through a symlink or junction at %s" % (what, anc))
    if not os.path.isfile(path):
        _refuse("%s names a decision record that does not exist: %s" % (what, rel))
    return path, raw


def _load_decision(rel, base, what, expected_sha=None):
    """Load one governed decision record, verifying its path safety and (when given) its exact bytes."""
    path, normalized = _decision_reference(rel, base, what)
    actual = file_digest(path)
    if expected_sha is not None and actual != str(expected_sha):
        _refuse("DECISION DRIFT: %s hashes to %s… and the approved plan binds %s… — standing-default "
                "decisions are IMMUTABLE and versioned, so a plan always re-measures against the exact "
                "epoch it resolved from. Restore that record, or resolve a revised plan against the "
                "current epoch and record a fresh approval."
                % (normalized, actual[:12], str(expected_sha)[:12]))
    with io.open(path, encoding="utf-8") as fh:
        try:
            record = yaml.safe_load(fh) or {}
        except yaml.YAMLError as exc:
            _refuse("%s is not parseable YAML (%s)" % (normalized, " ".join(str(exc).split())[:160]))
    if not isinstance(record, dict) or record.get("schema_type") != DECISION_SCHEMA:
        _refuse("%s is not a %s record" % (normalized, DECISION_SCHEMA))
    return record, normalized, actual


def _current_epoch_reference(base):
    """The epoch NEW plans resolve from, read from the small mutable selector.

    The selector is deliberately NOT bound into any plan: repointing it changes what new plans resolve
    and can never invalidate an existing approval.
    """
    # THE SELECTOR IS MEASURED EXACTLY AS ITS CHECKER MEASURES IT. The runtime used to read it more
    # weakly than check:course_draft_plan_structure validates it, so a selector the checker would
    # reject could still steer a live run. Here the path is resolved through the same safe decision
    # route, read failures become controlled refusals rather than tracebacks, the LIVE BYTES are run
    # through the checker's own validator, and the epoch it names is confirmed to be the epoch that
    # actually loads. Nothing is written on any of these paths.
    path, normalized = _decision_reference(DEFAULT_SELECTOR, base,
                                           "the Course Draft current-default selector")
    try:
        with io.open(path, encoding="utf-8") as fh:
            selector = yaml.safe_load(fh) or {}
    except (OSError, UnicodeDecodeError) as exc:
        _refuse("the current-default selector at %s could not be read (%s)"
                % (normalized, " ".join(str(exc).split())[:160]))
    except yaml.YAMLError as exc:
        _refuse("the current-default selector at %s is not parseable YAML (%s)"
                % (normalized, " ".join(str(exc).split())[:160]))
    if not isinstance(selector, dict):
        _refuse("the current-default selector at %s is not a YAML mapping" % normalized)
    if selector.get("schema_type") != SELECTOR_SCHEMA:
        _refuse("%s is not a %s record (schema_type=%r)"
                % (normalized, SELECTOR_SCHEMA, selector.get("schema_type")))
    findings = plan_check.validate_default_selector(selector, root=base)
    if findings:
        _refuse("the current-default selector does not validate; no plan resolves from an unsound "
                "selector:\n  - " + "\n  - ".join(str(f) for f in findings[:6]))
    current = selector.get("current_epoch") or {}
    rel = str(current.get("record") or "")
    sha = str(current.get("sha256") or "")
    named_id = str(current.get("decision_id") or "")
    if not rel or not sha:
        _refuse("the current-default selector names no epoch record and digest")
    # the epoch it NAMES must be the epoch that actually loads, by identity as well as by digest
    epoch, epoch_rel, _digest = _load_decision(rel, base, "the current-default epoch", expected_sha=sha)
    if named_id and str(epoch.get("decision_id") or "") != named_id:
        _refuse("the current-default selector names epoch %r and %s carries decision_id %r — a "
                "selector that points at one epoch and identifies another steers nothing"
                % (named_id, epoch_rel, epoch.get("decision_id")))
    return rel, sha


# What each selection slot REQUIRES of the record it pins: the right record kind, the right owner or
# template kind and surface, a live lifecycle, and the fields the kernel actually consumes. A pin that
# resolves to a record of the wrong type is a recording error and refuses — never a best-effort read.
_SLOT_EXPECTATIONS = {
    "site_presentation": {
        "kind": "template_profile",
        "template_kind": "site_layout",
        "surface": "public",
        "required_fields": ("id", "kind", "template_kind", "version", "title", "surface", "lifecycle",
                            "site_presentation"),
    },
    "instructional_baseline": {
        "kind": "control_profile",
        "owner": "authoring",
        "required_fields": ("id", "kind", "version", "title", "owner", "lifecycle", "settings"),
    },
    # COURSE-SPECIFIC identity (contract:presentation_identity). Never a standing default: it is
    # selected explicitly by one plan, so the reusable family shell can never carry another course's
    # artwork. Resolved with the same typing, lifecycle, and digest binding as every other selection.
    "presentation_identity": {
        "kind": "template_profile",
        "template_kind": "presentation_identity",
        "surface": "public",
        "required_fields": ("id", "kind", "template_kind", "version", "title", "surface", "lifecycle",
                            "presentation_identity"),
    },
    # The lab baseline slot, reached only by a plan declaring the instructional-lab family: an
    # Authoring control profile recording settings.lab_production_scope (checked by the lab module), never a
    # standing default and never the notes baseline.
    "lab_baseline": {
        "kind": "control_profile",
        "owner": "authoring",
        "required_fields": ("id", "kind", "version", "title", "owner", "lifecycle", "settings"),
    },
}
_LIVE_LIFECYCLES = ("active", "supported")


# =====================================================================================================
# PLAN RESOLUTION — the syllabus determines the course; adjustments are visible or they are refusals
# =====================================================================================================
def _syllabus_problems(plan, input_root):
    problems = []
    syllabus = plan.get("syllabus") or {}
    rel = str(syllabus.get("path") or "").replace("\\", "/")
    if not rel:
        return ["the plan binds no syllabus path"]
    if os.path.isabs(rel) or ".." in [p for p in rel.split("/") if p]:
        return ["the syllabus path is absolute or traversing: %s" % rel]
    path = os.path.join(str(input_root), *rel.split("/"))
    if not os.path.isfile(path):
        return ["the syllabus file does not exist under the input root: %s" % rel]
    actual = file_digest(path)
    if actual != str(syllabus.get("sha256") or ""):
        problems.append("SYLLABUS DRIFT: the syllabus at %s hashes to %s… and the plan binds %s… — the "
                        "syllabus determines the course, so a plan is never silently re-pointed at a "
                        "changed syllabus; re-derive the plan instead"
                        % (rel, actual[:12], str(syllabus.get("sha256") or "")[:12]))
    return problems


_RANGE_KEYS = (("prose_words", "prose_words_target"),
               ("meaning_bearing_visuals", "meaning_bearing_visuals_target"))


def _validated_range(group, settings_key, what, *, required):
    value = (group or {}).get(settings_key)
    if value in (None, "", []):
        if required:
            _refuse("%s declares no %s — the ranges live on the selected profile record, never as "
                    "silent fallbacks inside this module" % (what, settings_key))
        return None
    scope_key = settings_key.replace("_target", "")
    problems = _range_problems(list(value), "%s %s" % (what, settings_key),
                               RANGE_BOUNDS[scope_key])
    floor = (group or {}).get(settings_key.replace("_target", "_floor"))
    if floor is not None and not problems and floor != value[0]:
        problems.append("%s declares %s %r that does not equal its own target's low edge %r — an "
                        "internally inconsistent profile is a recording error"
                        % (what, settings_key.replace("_target", "_floor"), floor, value[0]))
    if problems:
        _refuse("the selected profile does not validate:\n  - " + "\n  - ".join(problems))
    return list(value)


def _baseline_scope(baseline_record, modifiers):
    """The resolved production scope: the baseline's recorded ranges plus DETERMINISTIC, ORDER-FREE
    modifier composition.

    A range field declared by NO modifier keeps the baseline's value. A field declared by one or more
    modifiers resolves to the INTERSECTION of every declaring modifier's range — [max(lows), min(highs)]
    — which is commutative and associative, so `[stats, hybrid]` and `[hybrid, stats]` resolve
    identically by construction. An empty intersection refuses: two modifiers that genuinely conflict
    are a plan problem to record visibly (a per-unit exception or a recognized combined modifier),
    never a silent last-writer win. There are NO fallback ranges in this module: a baseline record
    missing its production_scope settings refuses by name.
    """
    profile_name = str((baseline_record or {}).get("id") or "the selected baseline")
    settings = (baseline_record or {}).get("settings") or {}
    base = settings.get("production_scope")
    if not isinstance(base, dict) or not base:
        _refuse("%s declares no settings.production_scope — the standing ranges live on the profile "
                "record, and their absence is a refusal, never a hardcoded default" % profile_name)
    scope = {}
    for scope_key, settings_key in _RANGE_KEYS:
        scope[scope_key] = _validated_range(base, settings_key, profile_name, required=True)
    for field in ("worked_examples_floor", "worked_examples_target"):
        value = base.get(field)
        if value is None:
            _refuse("%s declares no production_scope.%s" % (profile_name, field))
        problems = _floor_problems(value, "%s %s" % (profile_name, field))
        if problems:
            _refuse("the selected baseline does not validate:\n  - " + "\n  - ".join(problems))
        scope[field] = int(value)
    if "transfer_example_expected" not in base:
        _refuse("%s declares no production_scope.transfer_example_expected" % profile_name)
    scope["transfer_example_expected"] = bool(base.get("transfer_example_expected"))

    declared = {}
    applied = []
    for modifier in modifiers or []:
        mid = str((modifier or {}).get("modifier_id") or "")
        group = settings.get("modifier_%s" % mid)
        if not isinstance(group, dict):
            _refuse("the plan declares baseline modifier %r, which the selected baseline does not "
                    "recognize — an unrecognized adjustment is a refusal, never a guess" % mid)
        if not str((modifier or {}).get("reason") or "").strip():
            _refuse("baseline modifier %s carries no reason — any material adjustment is visible in the "
                    "pre-approval plan, with why" % mid)
        if mid in applied:
            _refuse("baseline modifier %s is declared twice" % mid)
        for scope_key, settings_key in _RANGE_KEYS:
            value = _validated_range(group, settings_key, "modifier_%s" % mid, required=False)
            if value is not None:
                declared.setdefault(scope_key, []).append((mid, value))
        applied.append(mid)
    for scope_key, contributions in declared.items():
        lo = max(value[0] for _mid, value in contributions)
        hi = min(value[1] for _mid, value in contributions)
        if lo > hi:
            _refuse("modifiers %s jointly resolve %s to an empty range ([%d, %d]) — genuinely "
                    "conflicting adjustments are recorded visibly through a per-unit exception or a "
                    "recognized combined modifier, never resolved by declaration order"
                    % (sorted(m for m, _v in contributions), scope_key, lo, hi))
        scope[scope_key] = [lo, hi]
    return scope, sorted(applied)


# The baseline variant that serves genuine two-credit hybrid / studio-supported courses. Selecting it
# is an explicit plan choice (never a standing default), and its own recorded ranges already carry the
# hybrid scale — so the hybrid_studio_supported modifier is neither required nor meaningful on it.
HYBRID_BASELINE_PROFILE = "control_profile:course_draft_baseline_two_credit_hybrid"
HYBRID_DELIVERY_PATTERNS = ("two_hour_hybrid", "studio_supported")


def _credits_problems(resolved):
    """course.credits and syllabus_facts.credit_hours must agree numerically, end to end."""
    course = resolved.get("course") or {}
    facts = resolved.get("syllabus_facts") or {}
    try:
        credits = float(str(course.get("credits")))
        hours = float(str(facts.get("credit_hours")))
    except (TypeError, ValueError):
        return ["course.credits %r or syllabus_facts.credit_hours %r is not numeric"
                % (course.get("credits"), facts.get("credit_hours"))]
    if credits != hours:
        return ["course.credits is %s and syllabus_facts.credit_hours is %s — the two state the same "
                "syllabus fact and must agree; a plan is never quietly re-credited"
                % (course.get("credits"), facts.get("credit_hours"))]
    return []


def _source_qualifications(resolved):
    """Plain-language qualifications for every source fact a human has NOT verified. These are shown in
    the approval summary; approving with them visible is the human's call, and nothing downstream ever
    restates an unverified fact as verified, open, or release-ready."""
    notes = []
    posture = resolved.get("source_posture") or {}
    for source in posture.get("open_sources") or []:
        title = str((source or {}).get("title") or "an open source")
        access = str((source or {}).get("access_status") or "")
        license_block = (source or {}).get("license") or {}
        if access == "open_unverified":
            notes.append("%s: its public availability has not been verified" % title)
        if str(license_block.get("status") or "") != "verified":
            notes.append("%s: its licence (%s) is %s, not verified"
                         % (title, license_block.get("label") or "unstated",
                            license_block.get("status") or "unstated"))
    return notes


def _offering_binding_block(plan, input_root, base):
    """The resolved `offering_binding` block of ONE plan that binds a saved syllabus reading, or a refusal.

    The offering record module does the measuring (scripts/_course_offering_interpretation.py, plan_binding): it
    re-reads the record and its chosen starting configuration by raw digest, reads the route's owner activation first
    (an ordinary record needs it; nothing falls through), re-checks the record and so the syllabus, re-derives the
    record-backed fields with the plan's own run choices, and refuses any disagreement. Read-only. Imported here, and
    only here, so a plan without the field never loads it."""
    import _course_offering_interpretation as coi
    try:
        return coi.plan_binding(plan, str(input_root), repo_root=base)
    except coi.InterpretationError as exc:
        _refuse("the plan's saved syllabus reading does not support it, so nothing was resolved or written:\n  - %s"
                % "\n    ".join(str(exc).splitlines()))
