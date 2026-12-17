#!/usr/bin/env python3
"""check:weekly_instructor_guide_plan_structure — the plan's closed grammar.

CANDIDATE checker of the Weekly Instructor Guide kernel v0.1 (operating-session proposal, mission
CURR-WEEKLY-INSTRUCTOR-GUIDE-KERNEL-V01-001). Validates one Weekly Instructor Guide plan record
(contract:weekly_instructor_guide_plan): identity, the closed key set, the five-authority sources
block, schedule-derived meeting instances and drops, the carried-decision index, disclosed conflicts
and omissions, the digest-bound proposed-profile pin, the private target-root text rules, the
all-true privacy ceiling, and the resolved-form resolution block. Structure only: byte verification
against the world is the kernel's plan-resolution seam. Evidence, not certification. Exit 0 = clean.
Writes nothing.
"""
import argparse
import glob
import os
import re
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import authoring_draft_grant as _adg  # noqa: E402
import _weekly_instructor_guide_screens as screens  # noqa: E402
import check_weekly_instructor_guide_instructor_input as input_check  # noqa: E402
import check_weekly_instructor_guide_runtime_records as rr_check  # noqa: E402
import check_weekly_instructor_guide_profile as profile_check  # noqa: E402

ROOT = os.path.dirname(HERE)
CHECK_ID = "check:weekly_instructor_guide_plan_structure"
SCHEMA = "weekly_instructor_guide_plan"
FIXTURES = os.path.join(ROOT, "examples", "weekly_instructor_guide_fixtures")
# ONE definition, imported rather than repeated (V01-005). Holding an independent literal here let
# the plan grammar's version gate and the runtime-record version gate drift apart silently, since
# the kernel imports only the runtime-records copy.
KERNEL_VERSION = rr_check.KERNEL_VERSION

PLAN_KEYS = ("schema_type", "plan_id", "kernel_version", "course", "week", "sources",
             "meeting_instances", "dropped_meetings", "instructor_decisions", "conflicts",
             "omissions", "profile", "print_profile", "default_authority",
             "extra_problem_reserve", "target_root",
             "delivery", "ceiling", "unresolved_blockers", "resolution")
# A REQUEST plan declares the conflicts its author already knows about; the resolver discloses
# exactly those as `conflicts` and claims no general contradiction discovery.
REQUEST_ONLY_KEYS = ("declared_known_conflicts",)
# --- assessment timing (mission CURR-ASSESSMENT-GUIDE-METADATA-V01-001, 2026-09-12; corrected
# at V01-002) --------------------------------------------------------------------------------------
# A request MAY declare `assessment_time_allocations`: for every planning-export entry the program
# plan DECLARED an in-class sitting and the calendar places at a meeting, the minutes this guide
# sets aside for it. Resolution derives `meeting_time_plans` from those allocations, the bound
# export's PLANNED durations, and the schedule's stated meeting spans. V01-002: a date on a
# meeting day is NOT a sitting. Every export entry carries the SETTING its program plan declared
# from the syllabus (in_class, out_of_class) or `undeclared`; only an in-class entry can be
# allocated class time, an out-of-class entry is WORKLOAD that takes no meeting minutes, and an
# undeclared entry stays explicitly undeclared — never silently in-class and never "not
# applicable". Non-in-class entries are derived into `assessment_workload` so the page and the
# approver see them in words. All three keys are OPTIONAL so every historical plan — which
# declares no allocation and binds a 0.1.0 or absent projection — resolves to exactly the record
# it always did; no key is ever added to a plan that declares and binds nothing of the kind.
TIMING_REQUEST_KEY = "assessment_time_allocations"
TIMING_DERIVED_KEY = "meeting_time_plans"
WORKLOAD_DERIVED_KEY = "assessment_workload"
OPTIONAL_KEYS = ("notes_for_reviewer", TIMING_REQUEST_KEY, TIMING_DERIVED_KEY,
                 WORKLOAD_DERIVED_KEY) + REQUEST_ONLY_KEYS
ALLOCATION_KEYS = ("assessment_ref", "meeting_scope", "sitting_minutes", "transition_minutes")
ALLOCATION_REQUIRED = ("assessment_ref", "meeting_scope", "sitting_minutes")
TIME_PLAN_KEYS = ("scope_id", "meeting_minutes", "allocations", "allocated_minutes",
                  "remaining_minutes")
TIME_PLAN_ALLOCATION_KEYS = ("assessment_ref", "public_label", "family",
                             "planned_duration_minutes", "sitting_minutes", "transition_minutes")
WORKLOAD_ROW_KEYS = ("assessment_ref", "public_label", "family", "setting",
                     "planned_duration_minutes", "meeting_hint")
WORKLOAD_SETTINGS = ("out_of_class", "undeclared")
# handing out and collecting: bounded, never a place to hide a longer sitting
TRANSITION_MAX_MINUTES = 15
MEETING_SPAN_MIN, MEETING_SPAN_MAX = 10, 300
# Request-form plans (before resolution) may omit exactly the derived blocks; everything else is
# session-authored and required either way.
# V01-019: `profile`, `print_profile`, and `default_authority` join the DERIVED set. A request may
# now omit BOTH profile pins and inherit the standing pair from the current default epoch; the
# resolver fills all three and the RESOLVED form still requires them. A request naming exactly one
# pin is a half-pair and is refused by the kernel, not silently completed here.
DERIVED_KEYS = ("meeting_instances", "dropped_meetings", "instructor_decisions", "conflicts",
                "omissions", "resolution", "profile", "print_profile", "default_authority")
COURSE_KEYS = ("label", "title", "term", "version", "offering")
COURSE_OPTIONAL_KEYS = ("instructor",)   # optional, EXPLICITLY carried, never inferred
WEEK_KEYS = ("number", "start_date", "end_date", "theme")
SOURCE_KEYS = ("official_syllabus", "schedule_calendar", "public_course", "assessment_projection",
               "instructor_input")
# `learning_outcome` is the OFFICIAL course-level outcome, admitted only where the syllabus
# explicitly evidences it. It is not a week goal (the public course owns those) and not an
# assessment target (the closed projection owns those).
FACT_KINDS = ("obligation", "assessment_inventory", "commitment", "learning_outcome")
ASSESSMENT_FAMILIES = ("exit_ticket", "quiz", "exam", "homework", "worksheet", "project",
                       "review", "final")
# NO second copy of the kind table (V01-006). The plan checker measured `kind` against
# its own literal, which had ALREADY diverged from the instructor-input checker's: it
# enforced "carries no control_ref" and never "carries no typed value", so a frozen
# plan's non-control decision values were neither shape-checked nor privacy-screened
# anywhere. Kinds now come from the pinned profile, exactly as controls do.
MEMBER_ROLES = ("week_page", "index", "support")
PROJECTION_STATUSES = ("available", "not_applicable", "absent")
DECISION_SCOPES = ("term", "week", "meeting")
# NO hard-coded control set lives here (V01-005). The governed control identities are declared by
# the plan's PINNED content profile and are passed in as `controls`; a caller that supplies none
# validates a control_ref's shape but never invents a closed set to measure it against.
CONTROL_REF_RX = re.compile(r"^[a-z][a-z0-9_]{1,60}$")
CONFLICT_DISPOSITION = "disclosed_unresolved"
CEILING_KEYS = ("private_only", "draft_only", "no_publication", "no_lms", "no_release")
# The source-authority hierarchy: a lower authority may supplement but may never silently override
# a higher one; contradictions refuse or become a disclosed unresolved conflict.
AUTHORITY_ORDER = ["official_syllabus", "schedule_calendar", "public_course",
                   "assessment_projection", "instructor_input"]
# CHANGED at V01-019 (normal-path activation). This constant used to hard-code the dormant posture
# — profile_lifecycle "proposed", activation "none_recorded", kernel "synthetic_validation_only" —
# so every resolved plan asserted, as part of its identity, that nothing had been selected and the
# path was not normal. Matt Hester's recorded owner decision of 2026-08-28 selected both profiles
# and authorized the normal private authoring path, so the resolved form now states THAT. The three
# words that did not move are deliberate: `evidence` stays synthetic because selecting a profile is
# not validating it, `authority_order` is the unchanged source hierarchy, and `conflict_detection`
# is the unchanged honest posture (the kernel refuses the contradictions it can measure and
# discloses the ones the request declared; it does not claim to discover others).
RESOLUTION = {"resolved": True, "profile_lifecycle": "active", "activation": "owner_recorded",
              "kernel": "normal_private_authoring_path",
              "evidence": "synthetic_fixture_only",
              "authority_order": list(AUTHORITY_ORDER),
              "conflict_detection": "enumerated_mechanical_refusals_plus_declared_known"}

# The DEFAULT AUTHORITY a resolved plan durably binds. The epoch is bound by decision id, epoch
# version, governed path, AND digest, so an approved plan re-measures against the epoch it actually
# used and later default drift can never silently change it. The selector is bound by IDENTITY only
# — governed path, schema, and selector_version — because binding its BYTES would make every
# repoint invalidate every prior approval, which is the defect the epoch structure exists to prevent.
DEFAULT_AUTHORITY_KEYS = ("selector", "epoch", "content_profile", "print_profile", "pins_supplied")
DA_SELECTOR_KEYS = ("record", "schema_type", "selector_version")
DA_EPOCH_KEYS = ("decision_id", "epoch_version", "record", "sha256")
# V01-019A repair B: a durably bound standing selection is FOUR facts, matching the epoch.
DA_PROFILE_KEYS = ("profile", "version", "record", "sha256")
DA_SELECTOR_SCHEMA = "weekly_instructor_guide_default_selector"
DA_SELECTOR_RECORD = "decisions/instructor_guide/weekly_instructor_guide_current_default.yml"
# How the REQUEST declared its pins. Exactly two states are legal: it named BOTH profile pins or it
# named NEITHER and inherited the standing pair. Naming one is refused by the kernel before this
# record is ever built, and no third word exists for a half-pair to hide in.
PINS_SUPPLIED = ("both", "neither")
IDENTITY_KEYS = ("course_label", "title", "term", "evidence")
WEEKDAYS = ("monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday")
PROFILE_KEYS = ("ref", "template_kind", "version", "record_path", "record_sha256")
PROFILE_TEMPLATE_KIND = "weekly_instructor_guide_profile"
PRINT_PROFILE_TEMPLATE_KIND = "weekly_instructor_guide_print_profile"
RESERVE_KEYS = ("min_per_meeting",)
DELIVERY_KEYS = ("clean_pdf_path",)

PLAN_ID_RX = re.compile(r"^wigp-[a-z0-9][a-z0-9.-]{2,80}$")
SHA256_RX = re.compile(r"^[0-9a-f]{64}$")
DATE_RX = re.compile(r"^\d{4}-\d{2}-\d{2}$")
SCOPE_ID_RX = re.compile(r"^[a-z0-9][a-z0-9-]{0,40}$")
PROFILE_REF_RX = re.compile(r"^template_profile:[a-z0-9_]+$")
# Publication-, LMS-, and render-surface tokens a private guide home may never sit under — plus the
# private ASSESSMENT tokens: an Authoring artifact never lives beside items, keys, or banks.
UNSAFE_TARGET_TOKENS = ("_site", "_book", "public", "lms", "canvas", "blackboard", "moodle",
                        "deploy", "release", "github", "gh-pages", "docs",
                        "assessment", "assessments", "assessment-drafts", "bank", "item_bank",
                        "keys", "rubric", "secure", "companion")


def _int_minutes(value):
    return isinstance(value, int) and not isinstance(value, bool)


def parse_meeting_span_minutes(time_text):
    """The length in minutes of a schedule meeting span written as H:MM-H:MM AM|PM (the canonical
    schedule grammar). The one meridiem qualifies the END; the start shares it unless that would
    put the start after the end, in which case the start is the other half of the day (11:30-12:20
    PM is 50 minutes). Returns None when the span cannot be measured — a caller that needs the
    number fails closed rather than guessing."""
    m = re.match(r"^(\d{1,2}):(\d{2})\s*[–-]\s*(\d{1,2}):(\d{2})\s*(AM|PM)$", str(time_text or ""))
    if not m:
        return None
    sh, sm, eh, em, meridiem = int(m.group(1)), int(m.group(2)), int(m.group(3)), int(m.group(4)), m.group(5)
    if not (1 <= sh <= 12 and 1 <= eh <= 12 and 0 <= sm < 60 and 0 <= em < 60):
        return None

    def to24(hour, half):
        hour = hour % 12
        return hour + (12 if half == "PM" else 0)

    end = to24(eh, meridiem) * 60 + em
    start = to24(sh, meridiem) * 60 + sm
    if start >= end:
        start = to24(sh, "AM" if meridiem == "PM" else "PM") * 60 + sm
    if start >= end:
        return None
    minutes = end - start
    if minutes < MEETING_SPAN_MIN or minutes > MEETING_SPAN_MAX:
        return None
    return minutes


class TimingProblem(Exception):
    """A named timing refusal; the kernel re-raises it as its own controlled refusal."""


def _export_grammar(projection):
    if projection is None:
        return None
    import check_weekly_instructor_guide_assessment_projection as proj_check
    return proj_check.record_grammar(projection), proj_check.GRAMMAR_EXPORT


def derive_assessment_workload(projection):
    """THE ONE derivation of the week's non-in-class graded work (V01-002, finding 2): every
    planning-export entry whose declared setting is out_of_class (workload that takes no class
    time) or undeclared (the program plan does not say, so nothing is set aside and nothing is
    assumed), in the export's own order. None when the bound record is not an export or carries
    no such entry, so a historical plan gains no key."""
    grammar = _export_grammar(projection)
    if grammar is None or grammar[0] != grammar[1]:
        return None
    rows = []
    for e in projection.get("entries") or []:
        if not isinstance(e, dict) or e.get("setting") not in WORKLOAD_SETTINGS:
            continue
        rows.append({
            "assessment_ref": str(e.get("assessment_ref")),
            "public_label": str(e.get("public_label")),
            "family": str(e.get("family")),
            "setting": str(e.get("setting")),
            "planned_duration_minutes": e.get("planned_duration_minutes"),
            "meeting_hint": str(e.get("meeting_hint") or "unscheduled"),
        })
    return rows or None


def derive_meeting_time_plans(allocations, projection, meeting_instances):
    """THE ONE derivation of the per-meeting time plans, shared by the kernel (resolution and
    every re-measurement) and by no second table anywhere.

    Inputs: the request's `assessment_time_allocations` (a list, possibly empty or None), the
    bound projection record (a planning export required whenever an allocation exists), and the
    plan's schedule-derived meeting instances. Output: the `meeting_time_plans` list, or None when
    there is nothing to derive. Every disagreement is a NAMED refusal and never an adjustment:

      * TIMING CONFLICT — sitting_minutes differs from the entry's PLANNED duration (12 set aside
        for a planned 15 refuses; so does 20 — a wider setting-aside lives only in the bounded
        transition_minutes);
      * OVERFILLED MEETING — the meeting's allocations exceed the schedule's stated span;
      * UNMEASURABLE MEETING — an allocation names a meeting whose span the schedule does not
        state, so overfill cannot be checked (fail closed, never "unchecked");
      * UNALLOCATED ASSESSMENT — an IN-CLASS export entry the calendar places at a meeting has no
        allocation, so its planned minutes would silently vanish from the pacing;
      * WORKLOAD, NOT CLASS TIME — an allocation names an out-of-class entry (V01-002: an
        80-minute homework associated with Friday never consumes 80 minutes of the class);
      * SETTING UNDECLARED — an allocation names an entry whose setting the program plan does
        not declare; class time is set aside only for an assessment the plan establishes as an
        in-class sitting, and the entry stays explicitly undeclared on the page;
      * an allocation naming an entry the projection lacks, a meeting other than the entry's
        placement, a duplicate, or an allocation against a 0.1.0 or absent projection.
    """
    allocations = list(allocations or [])
    entries = {str(e.get("assessment_ref")): e
               for e in ((projection or {}).get("entries") or []) if isinstance(e, dict)}
    grammar = _export_grammar(projection)
    is_export = grammar is not None and grammar[0] == grammar[1]
    placed = {ref: e for ref, e in entries.items()
              if is_export and e.get("setting") == "in_class"
              and e.get("meeting_hint") not in (None, "unscheduled")}
    if not allocations and not placed:
        return None
    if allocations and not is_export:
        raise TimingProblem(
            "the plan declares assessment time allocations but binds %s — planned durations exist "
            "only on a planning export, so there is nothing for an allocation to agree with; drop "
            "the allocations or bind the export"
            % ("no available projection" if projection is None
               else "a grammar %s projection" % grammar[0]))
    by_scope = {str(m.get("scope_id")): m for m in (meeting_instances or []) if isinstance(m, dict)}
    weekday_by_scope = {sid: str(m.get("weekday")) for sid, m in by_scope.items()}
    seen = set()
    per_scope = {}
    for i, a in enumerate(allocations):
        tag = "assessment_time_allocations[%d]" % i
        if not isinstance(a, dict):
            raise TimingProblem("%s is not a mapping" % tag)
        ref = str(a.get("assessment_ref") or "")
        scope = str(a.get("meeting_scope") or "")
        entry = entries.get(ref)
        if entry is None:
            raise TimingProblem("%s names %r, which the bound planning export does not carry — an "
                                "allocation is made for a planned assessment, never for one the "
                                "program did not plan" % (tag, ref))
        if ref in seen:
            raise TimingProblem("%s allocates %r a second time; one sitting, one allocation"
                                % (tag, ref))
        seen.add(ref)
        setting = entry.get("setting")
        if setting == "out_of_class":
            raise TimingProblem("WORKLOAD, NOT CLASS TIME: %s sets class time aside for %r, which "
                                "the assessment plan declares as work done outside class (%s "
                                "planned minutes of workload, associated with %s); out-of-class "
                                "work takes no meeting minutes, and its date landing on a class "
                                "day does not make it a sitting"
                                % (tag, ref, entry.get("planned_duration_minutes"),
                                   entry.get("meeting_hint")))
        if setting != "in_class":
            raise TimingProblem("SETTING UNDECLARED: %s sets class time aside for %r, but the "
                                "assessment plan does not declare whether it is an in-class "
                                "sitting; class time is set aside only for an assessment the "
                                "plan establishes as in-class — declare the setting in a revised "
                                "assessment plan, and until then the guide names it as "
                                "undeclared and assumes nothing" % (tag, ref))
        if scope not in by_scope:
            raise TimingProblem("%s names meeting %r, which this week's schedule does not carry"
                                % (tag, scope))
        hint = entry.get("meeting_hint")
        if hint in (None, "unscheduled"):
            raise TimingProblem("%s allocates class time to %r, which the planning export places "
                                "outside any class meeting (unscheduled); an out-of-meeting "
                                "assessment takes no meeting minutes" % (tag, ref))
        if weekday_by_scope.get(scope) != hint:
            raise TimingProblem("%s allocates %r at meeting %r but the planning export places it "
                                "on %s — meeting-scoped time agrees with the placement or refuses"
                                % (tag, ref, scope, hint))
        sitting = a.get("sitting_minutes")
        planned = entry.get("planned_duration_minutes")
        if not _int_minutes(sitting) or sitting < 1:
            raise TimingProblem("%s.sitting_minutes must be a positive whole number of minutes"
                                % tag)
        if sitting != planned:
            raise TimingProblem("TIMING CONFLICT: %s sets aside %s minute(s) for %r, whose planned "
                                "duration in the approved assessment plan is %s minute(s); the guide "
                                "does not shorten or lengthen a planned sitting and the assessment "
                                "plan is not changed here — revise one plan or the other and "
                                "re-approve" % (tag, sitting, ref, planned))
        transition = a.get("transition_minutes", 0)
        if not _int_minutes(transition) or transition < 0 or transition > TRANSITION_MAX_MINUTES:
            raise TimingProblem("%s.transition_minutes must be a whole number of minutes in 0..%d "
                                "(handing out and collecting), found %r"
                                % (tag, TRANSITION_MAX_MINUTES, transition))
        per_scope.setdefault(scope, []).append({
            "assessment_ref": ref,
            "public_label": str(entry.get("public_label")),
            "family": str(entry.get("family")),
            "planned_duration_minutes": planned,
            "sitting_minutes": sitting,
            "transition_minutes": transition,
        })
    missing = sorted(ref for ref in placed if ref not in seen)
    if missing:
        raise TimingProblem("UNALLOCATED ASSESSMENT: the planning export places %s at a class "
                            "meeting as a declared in-class sitting with a planned duration, and "
                            "the plan sets no time aside for it; every in-class planned "
                            "assessment is allocated, or the guide's pacing silently loses it"
                            % ", ".join(repr(r) for r in missing))
    plans = []
    for m in meeting_instances or []:
        sid = str(m.get("scope_id"))
        if sid not in per_scope:
            continue
        span = parse_meeting_span_minutes(m.get("time")) if m.get("time") is not None else None
        if span is None:
            raise TimingProblem("UNMEASURABLE MEETING: %s carries an assessment allocation but the "
                                "schedule states no measurable meeting span for it (%r); whether "
                                "the meeting is overfilled cannot be checked, so the allocation "
                                "refuses rather than standing unchecked" % (sid, m.get("time")))
        rows = per_scope[sid]
        allocated = sum(r["sitting_minutes"] + r["transition_minutes"] for r in rows)
        if allocated > span:
            raise TimingProblem("OVERFILLED MEETING: %s is a %d-minute meeting and its assessment "
                                "allocations total %d minute(s) (%s); nothing is trimmed to fit — "
                                "revise the allocations, the schedule, or the assessment plan"
                                % (sid, span, allocated,
                                   ", ".join("%s %d+%d" % (r["assessment_ref"], r["sitting_minutes"],
                                                            r["transition_minutes"]) for r in rows)))
        plans.append({"scope_id": sid, "meeting_minutes": span, "allocations": rows,
                      "allocated_minutes": allocated, "remaining_minutes": span - allocated})
    return plans


TIME_PLAN_LABEL = "Time set aside for graded work"
WORKLOAD_LABEL = "Graded work not scheduled into class time"


def workload_display_lines(workload):
    """The DISPLAYED lines for the week's non-in-class graded work — the one projection the
    composers print on the overview page and the document checker requires there. An
    out-of-class entry is named as workload that takes no class time; an undeclared entry is
    named as undeclared, with nothing set aside and nothing assumed."""
    lines = []
    for row in workload or []:
        where = ("associated with %s" % str(row.get("meeting_hint")).capitalize()
                 if row.get("meeting_hint") not in (None, "unscheduled")
                 else "not tied to a class meeting")
        family = str(row.get("family")).replace("_", " ")
        if row.get("setting") == "out_of_class":
            lines.append("%s (%s): planned for %d minutes of work outside class, %s; it takes no "
                         "class time." % (row.get("public_label"), family,
                                          row.get("planned_duration_minutes"), where))
        else:
            lines.append("%s (%s): planned for %d minutes, %s; the assessment plan does not say "
                         "whether this is an in-class sitting, so no class time is set aside for "
                         "it here and the flow does not assume it."
                         % (row.get("public_label"), family,
                            row.get("planned_duration_minutes"), where))
    lines.append("Planned lengths from the assessment plan, not measured times.")
    return lines


def time_plan_display_lines(time_plan):
    """The DISPLAYED pacing lines for one meeting's time plan — the one projection the composers
    print and the document checker requires on the rendered page. Every number is a planned
    length and the last line says so."""
    lines = []
    for a in time_plan.get("allocations") or []:
        extra = (", plus %d for handing out and collecting" % a.get("transition_minutes")
                 if a.get("transition_minutes") else "")
        lines.append("%s (%s): planned for %d minutes; %d minutes set aside%s."
                     % (a.get("public_label"), str(a.get("family")).replace("_", " "),
                        a.get("planned_duration_minutes"), a.get("sitting_minutes"), extra))
    lines.append("%d of this meeting's %d minutes remain for teaching. Planned lengths, not "
                 "measured times; the flow around them stays flexible."
                 % (time_plan.get("remaining_minutes"), time_plan.get("meeting_minutes")))
    return lines


def allocation_list_problems(allocations, errs, where=TIMING_REQUEST_KEY):
    """THE ONE shape grammar of a declared `assessment_time_allocations` list, shared by this
    checker and — since CURR-ASSESSMENT-GUIDE-PROGRAM-TIMING-V01-001 — by the Instructor Guide
    Program plan checker, which carries the same list per week and must never keep a second copy
    of this vocabulary. Appends to `errs` and returns the list to keep measuring (empty when the
    value is not a non-empty list). With the default `where`, every message is exactly the one
    this checker has always emitted. Agreement with a bound export, a meeting, and a schedule span
    is the weekly kernel's derivation, never this shape check."""
    if not isinstance(allocations, list) or not allocations:
        errs.append("%s must be a non-empty list when declared — a plan that sets no time "
                    "aside omits the key" % where)
        return []
    seen = set()
    for i, a in enumerate(allocations):
        tag = "%s[%d]" % (where, i)
        if not isinstance(a, dict):
            errs.append("%s is not a mapping" % tag)
            continue
        _closed(a, ALLOCATION_KEYS, tag, errs)
        for k in ALLOCATION_REQUIRED:
            if k not in a:
                errs.append("%s missing required field %s" % (tag, k))
        ref = str(a.get("assessment_ref") or "")
        if ref and not re.match(r"^[a-z0-9][a-z0-9-]{1,60}$", ref):
            errs.append("%s.assessment_ref %r is not an opaque lowercase identity" % (tag, ref))
        if ref in seen:
            errs.append("%s.assessment_ref %r repeats" % (tag, ref))
        seen.add(ref)
        if not SCOPE_ID_RX.match(str(a.get("meeting_scope") or "")):
            errs.append("%s.meeting_scope %r is not a meeting scope slug" % (tag, a.get("meeting_scope")))
        if "sitting_minutes" in a and (not _int_minutes(a.get("sitting_minutes"))
                                       or a.get("sitting_minutes") < 1):
            errs.append("%s.sitting_minutes must be a positive whole number of minutes" % tag)
        if "transition_minutes" in a and (not _int_minutes(a.get("transition_minutes"))
                                          or not 0 <= a.get("transition_minutes")
                                          <= TRANSITION_MAX_MINUTES):
            errs.append("%s.transition_minutes must be a whole number in 0..%d"
                        % (tag, TRANSITION_MAX_MINUTES))
    return allocations


def _timing_block_problems(d, errs):
    """Shape of the two OPTIONAL timing keys. Agreement with the bound projection is the
    kernel's (it holds the projection); internal arithmetic and the schedule span are checked
    here from the plan alone."""
    allocations = d.get(TIMING_REQUEST_KEY)
    if allocations is not None:
        allocations = allocation_list_problems(allocations, errs)
    plans = d.get(TIMING_DERIVED_KEY)
    if plans is None:
        return
    if not isinstance(plans, list) or not plans:
        errs.append("%s must be a non-empty list when present — nothing derives an empty time plan"
                    % TIMING_DERIVED_KEY)
        return
    if allocations is None:
        errs.append("%s is present but the plan declares no %s — a time plan is derived from "
                    "declared allocations, never asserted" % (TIMING_DERIVED_KEY, TIMING_REQUEST_KEY))
    spans = {}
    for m in d.get("meeting_instances") or []:
        if isinstance(m, dict):
            spans[str(m.get("scope_id"))] = parse_meeting_span_minutes(m.get("time")) \
                if m.get("time") is not None else None
    declared_refs = {(str(a.get("assessment_ref")), str(a.get("meeting_scope")))
                     for a in (allocations or []) if isinstance(a, dict)}
    plan_refs = set()
    seen_scopes = set()
    for i, tp in enumerate(plans):
        tag = "%s[%d]" % (TIMING_DERIVED_KEY, i)
        if not isinstance(tp, dict):
            errs.append("%s is not a mapping" % tag)
            continue
        _closed(tp, TIME_PLAN_KEYS, tag, errs)
        for k in TIME_PLAN_KEYS:
            if k not in tp:
                errs.append("%s missing required field %s" % (tag, k))
        sid = str(tp.get("scope_id") or "")
        if sid in seen_scopes:
            errs.append("%s repeats meeting %r" % (tag, sid))
        seen_scopes.add(sid)
        if d.get("meeting_instances") is not None and sid not in spans:
            errs.append("%s names meeting %r, which the plan's meeting inventory does not carry"
                        % (tag, sid))
        span = tp.get("meeting_minutes")
        if not _int_minutes(span):
            errs.append("%s.meeting_minutes must be a whole number of minutes" % tag)
        elif sid in spans and spans[sid] != span:
            errs.append("%s.meeting_minutes %r does not equal the schedule's stated span for %r "
                        "(%r) — the meeting length is the schedule's, never asserted"
                        % (tag, span, sid, spans[sid]))
        rows = tp.get("allocations")
        if not isinstance(rows, list) or not rows:
            errs.append("%s.allocations must be a non-empty list" % tag)
            rows = []
        total = 0
        for j, r in enumerate(rows):
            rtag = "%s.allocations[%d]" % (tag, j)
            if not isinstance(r, dict):
                errs.append("%s is not a mapping" % rtag)
                continue
            _closed(r, TIME_PLAN_ALLOCATION_KEYS, rtag, errs)
            for k in TIME_PLAN_ALLOCATION_KEYS:
                if k not in r:
                    errs.append("%s missing required field %s" % (rtag, k))
            for k in ("planned_duration_minutes", "sitting_minutes", "transition_minutes"):
                if k in r and not _int_minutes(r.get(k)):
                    errs.append("%s.%s must be a whole number of minutes" % (rtag, k))
            if _int_minutes(r.get("sitting_minutes")) and _int_minutes(r.get("planned_duration_minutes")) \
                    and r.get("sitting_minutes") != r.get("planned_duration_minutes"):
                errs.append("TIMING CONFLICT: %s sets aside %s minute(s) for %r, whose planned "
                            "duration is %s minute(s); a time plan never shortens or lengthens a "
                            "planned sitting" % (rtag, r.get("sitting_minutes"),
                                                 r.get("assessment_ref"),
                                                 r.get("planned_duration_minutes")))
            if _int_minutes(r.get("sitting_minutes")) and _int_minutes(r.get("transition_minutes")):
                total += r["sitting_minutes"] + r["transition_minutes"]
            plan_refs.add((str(r.get("assessment_ref")), sid))
            for k in ("public_label", "family"):
                if not str(r.get(k) or "").strip():
                    errs.append("%s.%s is unfilled" % (rtag, k))
        if _int_minutes(tp.get("allocated_minutes")) and tp.get("allocated_minutes") != total:
            errs.append("%s.allocated_minutes %r does not equal the sum of its allocations (%d)"
                        % (tag, tp.get("allocated_minutes"), total))
        if _int_minutes(span) and _int_minutes(tp.get("remaining_minutes")):
            if tp.get("remaining_minutes") != span - total:
                errs.append("%s.remaining_minutes %r does not equal meeting minus allocated (%d)"
                            % (tag, tp.get("remaining_minutes"), span - total))
            if total > span:
                errs.append("OVERFILLED MEETING: %s allocates %d minute(s) in a %d-minute meeting"
                            % (tag, total, span))
    if allocations is not None and declared_refs != plan_refs:
        errs.append("%s does not cover exactly the declared %s (declared %s, planned %s) — the "
                    "time plan is the derivation of the allocations and nothing else"
                    % (TIMING_DERIVED_KEY, TIMING_REQUEST_KEY, sorted(declared_refs),
                       sorted(plan_refs)))


def _workload_block_problems(d, errs):
    """Shape of the OPTIONAL derived workload block. Agreement with the bound export is the
    kernel's; the closed row shape, the closed settings, and the disjointness from the time
    plans are checked here from the plan alone."""
    rows = d.get(WORKLOAD_DERIVED_KEY)
    if rows is None:
        return
    if not isinstance(rows, list) or not rows:
        errs.append("%s must be a non-empty list when present — nothing derives an empty "
                    "workload block" % WORKLOAD_DERIVED_KEY)
        return
    allocated = {str(r.get("assessment_ref")) for tp in (d.get(TIMING_DERIVED_KEY) or [])
                 if isinstance(tp, dict) for r in (tp.get("allocations") or [])
                 if isinstance(r, dict)}
    seen = set()
    for i, row in enumerate(rows):
        tag = "%s[%d]" % (WORKLOAD_DERIVED_KEY, i)
        if not isinstance(row, dict):
            errs.append("%s is not a mapping" % tag)
            continue
        _closed(row, WORKLOAD_ROW_KEYS, tag, errs)
        for k in WORKLOAD_ROW_KEYS:
            if k not in row:
                errs.append("%s missing required field %s" % (tag, k))
        ref = str(row.get("assessment_ref") or "")
        if ref in seen:
            errs.append("%s repeats %r" % (tag, ref))
        seen.add(ref)
        if ref in allocated:
            errs.append("%s names %r, which also holds a class-time allocation — an assessment "
                        "is workload or an in-class sitting, never both" % (tag, ref))
        if row.get("setting") not in WORKLOAD_SETTINGS:
            errs.append("%s.setting %r is not one of %s — an in-class sitting belongs in the "
                        "time plans, not here" % (tag, row.get("setting"), list(WORKLOAD_SETTINGS)))
        if not _int_minutes(row.get("planned_duration_minutes")):
            errs.append("%s.planned_duration_minutes must be a whole number of minutes" % tag)
        hint = row.get("meeting_hint")
        if hint != "unscheduled" and not re.match(r"^[a-z]+$", str(hint or "")):
            errs.append("%s.meeting_hint %r must be a weekday word or 'unscheduled'" % (tag, hint))
        for k in ("public_label", "family"):
            if not str(row.get(k) or "").strip():
                errs.append("%s.%s is unfilled" % (tag, k))


def _rel_path_problem(value, label):
    v = str(value or "")
    if not v.strip():
        return "%s is unfilled" % label
    norm = v.replace("\\", "/")
    if "\\" in v:
        return "%s carries a backslash (%r) — plans record forward-slash relative paths" % (label, v)
    if os.path.isabs(norm) or re.match(r"^[A-Za-z]:", norm) or norm.startswith("//"):
        return "%s must be input-root-relative, not absolute (%r)" % (label, v)
    if ".." in norm.split("/"):
        return "%s traverses outside its root (%r)" % (label, v)
    return None


def _digest_problem(value, label):
    if not SHA256_RX.match(str(value or "")):
        return "%s must be 64 lowercase hex (found %r)" % (label, value)
    return None


def _closed(mapping, allowed, where, errs, metadata_ok=()):
    for k in mapping:
        key = str(k)
        if key.startswith("_"):
            continue  # loader annotations never join the grammar or the identity
        if key not in allowed and key not in metadata_ok:
            errs.append("%s carries unknown field %r; the grammar is closed" % (where, key))


def validate_record(d, resolved=True, controls=None, kinds=None):
    """`controls` is the normalized control authority read from the plan's PINNED content profile.
    Supplied, it is what a carried decision's control_ref is measured against; absent, this checker
    validates the reference's shape and declines to invent a closed set of its own."""
    errs = []

    def err(msg):
        errs.append(msg)

    if not isinstance(d, dict):
        return ["plan is not a mapping"]
    _closed(d, PLAN_KEYS + OPTIONAL_KEYS, "plan", errs, metadata_ok=("expect_error_contains",))
    if d.get("schema_type") != SCHEMA:
        err("schema_type must be %s (found %r)" % (SCHEMA, d.get("schema_type")))
    required = [k for k in PLAN_KEYS if resolved or k not in DERIVED_KEYS]
    for f in required:
        if f not in d:
            err("missing required field %s" % f)
    pid = str(d.get("plan_id") or "")
    if pid and not PLAN_ID_RX.match(pid):
        err("plan_id %r is outside the wigp- vocabulary" % pid)
    if d.get("kernel_version") is not None and str(d.get("kernel_version")) != KERNEL_VERSION:
        err("kernel_version must be %r (found %r)" % (KERNEL_VERSION, d.get("kernel_version")))

    course = d.get("course")
    if course is not None:
        if not isinstance(course, dict):
            err("course must be a mapping")
        else:
            _closed(course, COURSE_KEYS + COURSE_OPTIONAL_KEYS, "course", errs)
            for k in COURSE_KEYS:
                if not str(course.get(k) or "").strip():
                    err("course.%s is unfilled — course, offering, and term identity are bound, "
                        "never implied" % k)
            if "instructor" in course:
                who = str(course.get("instructor") or "")
                if not who.strip():
                    err("course.instructor is present but unfilled — the instructor name is "
                        "optional and, when carried, explicit")
                else:
                    if _adg.non_human_author(who):
                        err("course.instructor %r is not a named human — it reads as a harness, a "
                            "model, a runtime, or another machine, and an instructor name is "
                            "explicitly carried, never inferred or machine-attributed" % (who,))

    week = d.get("week")
    if week is not None:
        if not isinstance(week, dict):
            err("week must be a mapping")
        else:
            _closed(week, WEEK_KEYS, "week", errs)
            n = week.get("number")
            if not isinstance(n, int) or isinstance(n, bool) or n < 1 or n > 30:
                err("week.number must be an integer between 1 and 30 (found %r)" % (n,))
            for k in ("start_date", "end_date"):
                if not DATE_RX.match(str(week.get(k) or "")):
                    err("week.%s must be YYYY-MM-DD (found %r)" % (k, week.get(k)))

    sources = d.get("sources")
    if sources is not None:
        if not isinstance(sources, dict):
            err("sources must be a mapping")
            sources = {}
        _closed(sources, SOURCE_KEYS, "sources", errs)
        for k in SOURCE_KEYS:
            if k not in sources:
                err("sources missing %s — every authority is named even when it is honestly absent" % k)

        syl = sources.get("official_syllabus")
        if isinstance(syl, dict):
            _closed(syl, ("path", "sha256", "identity", "facts"), "sources.official_syllabus", errs)
            ident = syl.get("identity")
            if ident is None:
                err("sources.official_syllabus carries no identity block — the official syllabus is "
                    "the COURSE-LEVEL identity authority, and its label, title, and term rest on "
                    "words the syllabus actually says")
            elif not isinstance(ident, dict):
                err("sources.official_syllabus.identity must be a mapping")
            else:
                _closed(ident, IDENTITY_KEYS, "sources.official_syllabus.identity", errs)
                for k in IDENTITY_KEYS:
                    if not str(ident.get(k) or "").strip():
                        err("sources.official_syllabus.identity.%s is unfilled — course identity is "
                            "evidence-bound, never implied" % k)
                if "offering" in ident or "section" in ident:
                    err("sources.official_syllabus.identity names an offering or section — the "
                        "syllabus is course-level and the canonical schedule owns the offering")
            p = _rel_path_problem(syl.get("path"), "sources.official_syllabus.path")
            if p:
                err(p)
            p = _digest_problem(syl.get("sha256"), "sources.official_syllabus.sha256")
            if p:
                err(p)
            facts = syl.get("facts")
            if not isinstance(facts, list) or not facts:
                err("sources.official_syllabus.facts must be a non-empty list — a plan that relies on "
                    "no syllabus fact has no obligations to bind")
            else:
                seen = []
                for i, fact in enumerate(facts):
                    tag = "sources.official_syllabus.facts[%d]" % i
                    if not isinstance(fact, dict):
                        err("%s is not a mapping" % tag)
                        continue
                    _closed(fact, ("fact_id", "kind", "family", "statement", "evidence"),
                            tag, errs)
                    fid = str(fact.get("fact_id") or "")
                    if not fid:
                        err("%s missing fact_id" % tag)
                    elif fid in seen:
                        err("%s repeats fact_id %r" % (tag, fid))
                    seen.append(fid)
                    if fact.get("kind") not in FACT_KINDS:
                        err("%s.kind %r is outside %s" % (tag, fact.get("kind"), list(FACT_KINDS)))
                    if fact.get("kind") == "assessment_inventory":
                        if fact.get("family") not in ASSESSMENT_FAMILIES:
                            err("%s is an assessment_inventory fact but names no closed family "
                                "from %s — the syllabus inventory is what every projected "
                                "assessment must map to" % (tag, list(ASSESSMENT_FAMILIES)))
                    elif fact.get("family") is not None:
                        err("%s names a family but is not an assessment_inventory fact" % tag)
                    for k in ("statement", "evidence"):
                        if not str(fact.get(k) or "").strip():
                            err("%s.%s is unfilled — every relied-on fact carries its verbatim "
                                "evidence passage" % (tag, k))
        elif syl is not None:
            err("sources.official_syllabus must be a mapping")

        sched = sources.get("schedule_calendar")
        if isinstance(sched, dict):
            _closed(sched, ("path", "sha256"), "sources.schedule_calendar", errs)
            p = _rel_path_problem(sched.get("path"), "sources.schedule_calendar.path")
            if p:
                err(p)
            p = _digest_problem(sched.get("sha256"), "sources.schedule_calendar.sha256")
            if p:
                err(p)
        elif sched is not None:
            err("sources.schedule_calendar must be a mapping")

        pub = sources.get("public_course")
        if isinstance(pub, dict):
            _closed(pub, ("members",), "sources.public_course", errs)
            members = pub.get("members")
            if not isinstance(members, list) or not members:
                err("sources.public_course.members must be a non-empty list")
            else:
                roles = []
                for i, m in enumerate(members):
                    tag = "sources.public_course.members[%d]" % i
                    if not isinstance(m, dict):
                        err("%s is not a mapping" % tag)
                        continue
                    _closed(m, ("path", "sha256", "role"), tag, errs)
                    p = _rel_path_problem(m.get("path"), tag + ".path")
                    if p:
                        err(p)
                    p = _digest_problem(m.get("sha256"), tag + ".sha256")
                    if p:
                        err(p)
                    if m.get("role") not in MEMBER_ROLES:
                        err("%s.role %r is outside %s" % (tag, m.get("role"), list(MEMBER_ROLES)))
                    roles.append(m.get("role"))
                if "week_page" not in roles:
                    err("sources.public_course carries no week_page member — a weekly guide derives "
                        "from the week's own public material")
        elif pub is not None:
            err("sources.public_course must be a mapping")

        proj = sources.get("assessment_projection")
        if isinstance(proj, dict):
            status = proj.get("status")
            if status not in PROJECTION_STATUSES:
                err("sources.assessment_projection.status %r is outside %s"
                    % (status, list(PROJECTION_STATUSES)))
            elif status == "available":
                _closed(proj, ("status", "path", "sha256"), "sources.assessment_projection", errs)
                p = _rel_path_problem(proj.get("path"), "sources.assessment_projection.path")
                if p:
                    err(p)
                p = _digest_problem(proj.get("sha256"), "sources.assessment_projection.sha256")
                if p:
                    err(p)
            elif status == "not_applicable":
                _closed(proj, ("status", "reason"), "sources.assessment_projection", errs)
                if not str(proj.get("reason") or "").strip():
                    err("sources.assessment_projection is not_applicable but states no reason")
            else:  # absent
                _closed(proj, ("status", "reason", "essential"), "sources.assessment_projection", errs)
                if not str(proj.get("reason") or "").strip():
                    err("sources.assessment_projection is absent but states no reason — a missing "
                        "optional projection is represented honestly, never silently")
                if not isinstance(proj.get("essential"), bool):
                    err("sources.assessment_projection.essential must be a boolean — the plan says "
                        "whether the metadata is essential to the requested guide")
        elif proj is not None:
            err("sources.assessment_projection must be a mapping")

        instr = sources.get("instructor_input")
        if isinstance(instr, dict):
            _closed(instr, ("path", "sha256"), "sources.instructor_input", errs)
            p = _rel_path_problem(instr.get("path"), "sources.instructor_input.path")
            if p:
                err(p)
            p = _digest_problem(instr.get("sha256"), "sources.instructor_input.sha256")
            if p:
                err(p)
        elif instr is not None:
            err("sources.instructor_input must be a mapping")

    instances = d.get("meeting_instances")
    if instances is not None:
        if not isinstance(instances, list) or not instances:
            err("meeting_instances must be a non-empty list — a week with no meeting is not a week "
                "this kernel can describe")
        else:
            seen_ids, last_date = [], None
            for i, m in enumerate(instances):
                tag = "meeting_instances[%d]" % i
                if not isinstance(m, dict):
                    err("%s is not a mapping" % tag)
                    continue
                _closed(m, ("scope_id", "weekday", "date", "order_index", "label", "slot", "time"),
                        tag, errs)
                if "time" in m:
                    import check_weekly_instructor_guide_schedule as sched_check
                    if not sched_check.TIME_RX.match(str(m.get("time") or "")):
                        err("%s.time %r is not an H:MM-H:MM AM/PM span — meeting times are the "
                            "schedule's, carried exactly" % (tag, m.get("time")))
                if "slot" in m and not str(m.get("slot") or "").strip():
                    err("%s.slot is present but unfilled" % tag)
                sid = str(m.get("scope_id") or "")
                if not SCOPE_ID_RX.match(sid):
                    err("%s.scope_id %r is not a lowercase slug" % (tag, sid))
                if sid in seen_ids:
                    err("%s.scope_id %r repeats — the meeting axis must be total" % (tag, sid))
                seen_ids.append(sid)
                if m.get("weekday") not in WEEKDAYS:
                    err("%s.weekday %r is outside the weekday vocabulary" % (tag, m.get("weekday")))
                if not DATE_RX.match(str(m.get("date") or "")):
                    err("%s.date must be YYYY-MM-DD (found %r)" % (tag, m.get("date")))
                else:
                    if last_date is not None and str(m.get("date")) < last_date:
                        err("%s is out of schedule order — meeting order within the week is the "
                            "schedule's, never rearranged" % tag)
                    last_date = str(m.get("date"))
                if m.get("order_index") != i + 1:
                    err("%s.order_index must be %d (found %r) — the derived order is contiguous "
                        "from 1" % (tag, i + 1, m.get("order_index")))
                if not str(m.get("label") or "").strip():
                    err("%s.label is unfilled" % tag)

    _timing_block_problems(d, errs)
    _workload_block_problems(d, errs)

    drops = d.get("dropped_meetings")
    if drops is not None:
        if not isinstance(drops, list):
            err("dropped_meetings must be a list (empty when the schedule drops nothing)")
        else:
            for i, m in enumerate(drops):
                tag = "dropped_meetings[%d]" % i
                if not isinstance(m, dict):
                    err("%s is not a mapping" % tag)
                    continue
                _closed(m, ("weekday", "date", "reason"), tag, errs)
                if m.get("weekday") not in WEEKDAYS:
                    err("%s.weekday %r is outside the weekday vocabulary" % (tag, m.get("weekday")))
                if not DATE_RX.match(str(m.get("date") or "")):
                    err("%s.date must be YYYY-MM-DD (found %r)" % (tag, m.get("date")))
                if not str(m.get("reason") or "").strip():
                    err("%s states no reason — a dropped meeting names why, or it is "
                        "indistinguishable from a derivation that failed" % tag)

    decisions = d.get("instructor_decisions")
    if decisions is not None:
        if not isinstance(decisions, list):
            err("instructor_decisions must be a list (empty when nothing is carried)")
        else:
            seen = []
            for i, dec in enumerate(decisions):
                tag = "instructor_decisions[%d]" % i
                if not isinstance(dec, dict):
                    err("%s is not a mapping" % tag)
                    continue
                _closed(dec, ("decision_id", "kind", "scope", "week", "meeting_scope",
                              "control_ref", "value", "decided_by", "statement"), tag, errs)
                dkind = dec.get("kind")
                if kinds is not None and dkind not in kinds:
                    err("%s.kind %r is not a decision kind the pinned content profile declares (%s)"
                        % (tag, dkind, sorted(kinds)))
                elif kinds is None and not input_check.KIND_RX.match(str(dkind or "")):
                    err("%s.kind %r is not a decision-kind identifier" % (tag, dkind))
                kind_spec = (kinds or {}).get(dkind) or {}
                if kind_spec.get("carrier") == "control_ref" and \
                        not CONTROL_REF_RX.match(str(dec.get("control_ref") or "")):
                    # NAMED FROM THE PINNED PROFILE, not from a literal (V01-008).
                    err("%s is a %r decision — this profile's control-bearing kind — but names no "
                        "governed control" % (tag, dkind))
                if kind_spec.get("carrier") == "none":
                    if dec.get("control_ref") is not None:
                        err("%s is %r, whose declared carrier is `none`, but names a control_ref"
                            % (tag, dkind))
                    # THE CARRIED VALUE OF A NON-CONTROL KIND is shape-checked and screened HERE
                    # too — the gap the diverged literal left open in the frozen plan, where a
                    # non-control decision's value reached a governed record unvalidated.
                    shape = kind_spec.get("value_shape")
                    if shape is None:
                        if dec.get("value") is not None:
                            err("%s is %r, which its profile declares types no value, but carries "
                                "one" % (tag, dkind))
                    else:
                        for e in input_check.VALUE_SHAPES[shape](dec.get("value"), tag, dkind):
                            err(e)
                    for label, text in screens.string_leaves(dec.get("value"), "%s.value" % tag):
                        for e in screens.instructor_text_problems([(label, text)]):
                            err(e)
                    scopes = kind_spec.get("selection_scopes") or ()
                    if scopes and dec.get("scope") not in scopes:
                        err("%s is %r-scoped and its profile declares kind %r admissible only at %s"
                            % (tag, dec.get("scope"), dkind, list(scopes)))
                did = str(dec.get("decision_id") or "")
                if not did:
                    err("%s missing decision_id" % tag)
                elif did in seen:
                    err("%s repeats decision_id %r" % (tag, did))
                seen.append(did)
                if dec.get("scope") not in DECISION_SCOPES:
                    err("%s.scope %r is outside %s — an unscoped decision is exactly the one that "
                        "gets carried forward by accident" % (tag, dec.get("scope"), list(DECISION_SCOPES)))
                if dec.get("scope") in ("week", "meeting"):
                    w = dec.get("week")
                    if not isinstance(w, int) or isinstance(w, bool):
                        err("%s is %s-scoped but names no integer week — such a decision is never "
                            "carried across weeks" % (tag, dec.get("scope")))
                if dec.get("scope") == "meeting":
                    ms = dec.get("meeting_scope")
                    if not isinstance(ms, str) or not SCOPE_ID_RX.match(ms or ""):
                        err("%s is meeting-scoped but names no meeting_scope slug — the carried "
                            "index PRESERVES the exact meeting a decision was made for" % tag)
                    if instances is not None:
                        known = [str(m.get("scope_id")) for m in instances if isinstance(m, dict)]
                        if known and ms not in known:
                            err("%s binds meeting %r, which the plan's schedule-derived meetings do "
                                "not declare" % (tag, ms))
                elif dec.get("meeting_scope") is not None:
                    err("%s is %s-scoped but names a meeting_scope" % (tag, dec.get("scope")))
                cr = dec.get("control_ref")
                if cr is not None and not CONTROL_REF_RX.match(str(cr)):
                    err("%s.control_ref %r is not a control identifier" % (tag, cr))
                elif cr is not None and controls is not None and cr not in controls:
                    err("%s.control_ref %r is not a control the pinned content profile declares "
                        "(%s) — the profile is the control authority, and a plan may not carry a "
                        "decision citing one it never declared" % (tag, cr, sorted(controls)))
                elif cr is not None and controls is not None:
                    # THE CARRIED VALUE IS VALIDATED AND SCREENED HERE TOO (V01-005). The frozen
                    # plan is a governed record that a produced package carries, and its typed
                    # values were previously neither shape-checked nor privacy-screened anywhere:
                    # `carried_decisions` copies them verbatim out of the instructor-input record.
                    # These are the SAME functions the instructor-input checker calls — one shape
                    # table, one screen — never a fork of them.
                    for problem in input_check.value_problems(cr, dec.get("value"), tag, controls):
                        err(problem)
                    control_scope = (controls.get(cr) or {}).get("selection_scope")
                    if control_scope == "meeting" and dec.get("scope") != "meeting":
                        err("%s cites the MEETING-scoped control %s but is %r-scoped — a carried "
                            "decision keeps the scope chain its instructor bound"
                            % (tag, cr, dec.get("scope")))
                    if control_scope == "term" and dec.get("scope") != "term":
                        err("%s cites the TERM-scoped control %s but is %r-scoped"
                            % (tag, cr, dec.get("scope")))
                for problem in screens.instructor_text_problems(
                        [("%s.statement" % tag, dec.get("statement"))]):
                    err(problem)
                decider = str(dec.get("decided_by") or "")
                if not decider.strip():
                    err("%s.decided_by is unfilled — every carried decision names a human source" % tag)
                else:
                    if _adg.non_human_author(decider):
                        err("%s.decided_by %r is not a named human — a harness, a model, or a runtime "
                            "may carry a decision but never be the one who made it; the kernel "
                            "organizes human decisions and never invents one" % (tag, decider))
                if not str(dec.get("statement") or "").strip():
                    err("%s.statement is unfilled" % tag)

    declared = d.get("declared_known_conflicts")
    if declared is not None and d.get("conflicts") is not None:
        err("a plan carries declared_known_conflicts (the request form) OR conflicts (the resolved "
            "form), never both — the resolved list is exactly what the request declared")
    conflicts = d.get("conflicts") if d.get("conflicts") is not None else declared
    if conflicts is not None:
        if not isinstance(conflicts, list):
            err("conflicts must be a list (empty when nothing conflicts)")
        else:
            for i, c in enumerate(conflicts):
                tag = "conflicts[%d]" % i
                if not isinstance(c, dict):
                    err("%s is not a mapping" % tag)
                    continue
                _closed(c, ("between", "statement", "disposition"), tag, errs)
                between = c.get("between")
                if (not isinstance(between, list) or len(between) != 2
                        or any(b not in SOURCE_KEYS for b in between)):
                    err("%s.between must name exactly two of %s" % (tag, list(SOURCE_KEYS)))
                if not str(c.get("statement") or "").strip():
                    err("%s.statement is unfilled — a conflict is visible or it is resolved by "
                        "silence" % tag)
                if c.get("disposition") != CONFLICT_DISPOSITION:
                    err("%s.disposition must be %r — the harness resolves a conflict in neither "
                        "direction" % (tag, CONFLICT_DISPOSITION))

    omissions = d.get("omissions")
    if omissions is not None:
        if not isinstance(omissions, list):
            err("omissions must be a list (empty when nothing is omitted)")
        else:
            for i, o in enumerate(omissions):
                tag = "omissions[%d]" % i
                if not isinstance(o, dict):
                    err("%s is not a mapping" % tag)
                    continue
                _closed(o, ("what", "reason"), tag, errs)
                for k in ("what", "reason"):
                    if not str(o.get(k) or "").strip():
                        err("%s.%s is unfilled" % (tag, k))

    def _pin_problems(pin, where, expected_kind):
        if pin is None:
            return
        # THE SHARED, FILESYSTEM-FREE HALF OF THE ONE PIN INVARIANT (V01-006). A structural
        # checker must not touch the filesystem, so it runs exactly the lexical screens the kernel
        # and the package checker run before THEY touch it: all five keys REQUIRED (they were
        # merely closed here, so an omitted record_path or record_sha256 produced no error at all),
        # closed grammar, slot kind, and a record_path every component of which is a plain
        # repository name beneath template_profiles/.
        for e in profile_check.pin_syntax_problems(pin, expected_kind, where):
            err(e)

    _pin_problems(d.get("profile"), "profile", PROFILE_TEMPLATE_KIND)
    _pin_problems(d.get("print_profile"), "print_profile", PRINT_PROFILE_TEMPLATE_KIND)

    # --- the durable DEFAULT AUTHORITY binding (V01-019) -------------------------------------------
    # Filesystem-free, like every other screen here: this asserts the SHAPE and the internal
    # agreement of what the plan recorded. Whether those records still stand, still hash to what the
    # plan bound, and still select these profiles is the kernel's re-measurement and
    # check:weekly_instructor_guide_default_authority's job.
    da = d.get("default_authority")
    if da is not None:
        if not isinstance(da, dict):
            err("default_authority must be a mapping")
        else:
            _closed(da, DEFAULT_AUTHORITY_KEYS, "default_authority", errs)
            for k in DEFAULT_AUTHORITY_KEYS:
                if k not in da:
                    err("default_authority declares no %s" % k)
            sel = da.get("selector")
            if sel is not None:
                if not isinstance(sel, dict):
                    err("default_authority.selector must be a mapping")
                else:
                    _closed(sel, DA_SELECTOR_KEYS, "default_authority.selector", errs)
                    if str(sel.get("schema_type") or "") != DA_SELECTOR_SCHEMA:
                        err("default_authority.selector.schema_type must be %s (found %r)"
                            % (DA_SELECTOR_SCHEMA, sel.get("schema_type")))
                    if str(sel.get("record") or "") != DA_SELECTOR_RECORD:
                        err("default_authority.selector.record must be %s (found %r) — one family, "
                            "one selector" % (DA_SELECTOR_RECORD, sel.get("record")))
                    if not str(sel.get("selector_version") or "").strip():
                        err("default_authority.selector.selector_version is unfilled — the selector "
                            "is bound by IDENTITY, and an unversioned identity binds nothing")
                    if "sha256" in sel:
                        err("default_authority.selector carries a sha256 — the selector's BYTES are "
                            "deliberately never bound into a plan, because repointing the default "
                            "would then invalidate every prior approval")
            ep = da.get("epoch")
            if ep is not None:
                if not isinstance(ep, dict):
                    err("default_authority.epoch must be a mapping")
                else:
                    _closed(ep, DA_EPOCH_KEYS, "default_authority.epoch", errs)
                    for k in DA_EPOCH_KEYS:
                        if not str(ep.get(k) or "").strip():
                            err("default_authority.epoch.%s is unfilled — the epoch is bound by "
                                "exact identity, version, path, AND digest" % k)
                    rel = str(ep.get("record") or "").replace("\\", "/")
                    if rel and (not rel.startswith("decisions/") or ".." in
                                [p for p in rel.split("/") if p] or os.path.isabs(rel)):
                        err("default_authority.epoch.record %r is outside the governed decisions/ "
                            "route" % ep.get("record"))
                    sha = str(ep.get("sha256") or "")
                    if sha and not SHA256_RX.match(sha):
                        err("default_authority.epoch.sha256 must be 64 lowercase hex (found %r)"
                            % ep.get("sha256"))
            # The two standing selections, and their exact agreement with the pins this plan carries.
            for slot, pin_key, kind in (("content_profile", "profile", PROFILE_TEMPLATE_KIND),
                                        ("print_profile", "print_profile",
                                         PRINT_PROFILE_TEMPLATE_KIND)):
                sel_pin = da.get(slot)
                if sel_pin is None:
                    continue
                if not isinstance(sel_pin, dict):
                    err("default_authority.%s must be a mapping" % slot)
                    continue
                _closed(sel_pin, DA_PROFILE_KEYS, "default_authority.%s" % slot, errs)
                ref = str(sel_pin.get("profile") or "")
                ver = str(sel_pin.get("version") or "")
                rec = str(sel_pin.get("record") or "")
                dig = str(sel_pin.get("sha256") or "")
                if not ref or not ver or not rec or not dig:
                    err("default_authority.%s pins no exact standing selection — id, exact version, "
                        "governed record path, AND raw SHA-256 are all required" % slot)
                    continue
                if not PROFILE_REF_RX.match(ref):
                    err("default_authority.%s pins %r, which is not a template_profile id"
                        % (slot, ref))
                if not SHA256_RX.match(dig):
                    err("default_authority.%s.sha256 must be 64 lowercase hex (found %r)"
                        % (slot, sel_pin.get("sha256")))
                if rec and (not rec.startswith("template_profiles/") or "\\" in rec
                            or ".." in [p for p in rec.split("/") if p] or os.path.isabs(rec)):
                    err("default_authority.%s.record %r is outside the governed template_profiles/ "
                        "route" % (slot, sel_pin.get("record")))
                # PIN AGREEMENT IS A RESOLVED-FORM OBLIGATION ONLY (V01-019). In the REQUEST form the
                # pin has not been resolved yet, and the far more specific refusals belong to the one
                # pin invariant that runs next in the kernel — wrong template kind ("a legacy
                # Instructor Guide profile can never satisfy this kernel"), wrong version ("PROFILE
                # DRIFT"), wrong surface, unverified digest. Cross-checking here first would answer a
                # bad pin with a vaguer message about standing selections and hide which invariant
                # actually caught it. On the RESOLVED form the pins are already resolved, so this is
                # the check that catches a tampered default_authority in a frozen package.
                pin = d.get(pin_key) if resolved else None
                if isinstance(pin, dict):
                    if str(pin.get("ref") or "") != ref:
                        err("default_authority.%s selects %r but the plan's %s pin binds %r — a "
                            "plan may not resolve one profile and record another as standing"
                            % (slot, ref, pin_key, pin.get("ref")))
                    if str(pin.get("version") or "") != ver:
                        err("default_authority.%s selects %s at version %s but the plan's %s pin "
                            "binds version %r — a stale standing version binds nothing"
                            % (slot, ref, ver, pin_key, pin.get("version")))
                    if str(pin.get("template_kind") or "") != kind:
                        err("default_authority.%s corresponds to the %s pin, whose template_kind "
                            "must be %s" % (slot, pin_key, kind))
                    if str(pin.get("record_path") or "") != rec:
                        err("default_authority.%s selects the record at %s but the plan's %s pin "
                            "binds %r — one selection, one governed path"
                            % (slot, rec, pin_key, pin.get("record_path")))
                    if str(pin.get("record_sha256") or "") != dig:
                        err("default_authority.%s selects digest %s.. but the plan's %s pin binds "
                            "%s.. — a plan may not resolve one set of bytes and record another as "
                            "standing" % (slot, dig[:12], pin_key,
                                          str(pin.get("record_sha256") or "")[:12]))
            supplied = da.get("pins_supplied")
            if supplied is not None and supplied not in PINS_SUPPLIED:
                err("default_authority.pins_supplied %r is outside the closed set %s — a request "
                    "either named both profile pins or named neither; there is no third state for "
                    "a half-pair to hide in" % (supplied, list(PINS_SUPPLIED)))

    reserve = d.get("extra_problem_reserve")
    if reserve is not None:
        if not isinstance(reserve, dict):
            err("extra_problem_reserve must be a mapping")
        else:
            _closed(reserve, RESERVE_KEYS, "extra_problem_reserve", errs)
            # OPTIONAL HERE, REQUIRED BY FORMAT (CURR-HARNESS-V1-AUDIT-FIX-001): a teaching-format plan may leave
            # min_per_meeting out (its floors are per objective and per week), and the kernel still requires it
            # of a first-format plan, where the pinned profile is known. When it is present it is held to the
            # same rule as before, so a plan that carries it keeps its verdict.
            mpm = reserve.get("min_per_meeting")
            if "min_per_meeting" in reserve and (not isinstance(mpm, int) or isinstance(mpm, bool) or mpm < 1):
                err("extra_problem_reserve.min_per_meeting must be a positive integer — the plan "
                    "DECLARES its reserve target, and the resolver verifies it against the "
                    "profile's floor")

    target = str(d.get("target_root") or "")
    if target:
        norm = target.replace("\\", "/")
        if not (norm.startswith("/") or re.match(r"^[A-Za-z]:/", norm)):
            err("target_root must be an absolute path (found %r) — the approved place is the place "
                "that gets written" % target)
        segments = [s.lower() for s in norm.split("/") if s]
        for tok in UNSAFE_TARGET_TOKENS:
            if tok in segments:
                err("target_root carries the unsafe segment %r — a Weekly Instructor Guide home is "
                    "private, never a publication, LMS, render, or private-assessment surface" % tok)
                break

    delivery = d.get("delivery")
    if delivery is not None:
        if not isinstance(delivery, dict):
            err("delivery must be a mapping")
        else:
            _closed(delivery, DELIVERY_KEYS, "delivery", errs)
            clean = str(delivery.get("clean_pdf_path") or "")
            if not clean.strip():
                err("delivery.clean_pdf_path is unfilled — the plan distinguishes the internal "
                    "governed package root from the private clean-PDF target")
            else:
                cnorm = clean.replace("\\", "/")
                if not (cnorm.startswith("/") or re.match(r"^[A-Za-z]:/", cnorm)):
                    err("delivery.clean_pdf_path must be an absolute path (found %r)" % clean)
                if not cnorm.lower().endswith(".pdf"):
                    err("delivery.clean_pdf_path must name a .pdf file — the teacher-facing "
                        "delivery surface receives ONLY the clean PDF")
                csegs = [s.lower() for s in cnorm.split("/") if s]
                for tok in UNSAFE_TARGET_TOKENS:
                    if tok in csegs:
                        err("delivery.clean_pdf_path carries the unsafe segment %r — a public, "
                            "LMS, assessment-bank, key, rubric, or student-data path is refused "
                            "as a delivery target" % tok)
                        break
                if target:
                    tnorm = target.replace("\\", "/").rstrip("/").lower()
                    if cnorm.lower() == tnorm or cnorm.lower().startswith(tnorm + "/"):
                        err("delivery.clean_pdf_path sits inside the internal package root — the "
                            "delivery surface is separate and receives only the clean PDF")

    ceiling = d.get("ceiling")
    if ceiling is not None:
        if not isinstance(ceiling, dict):
            err("ceiling must be a mapping")
        else:
            _closed(ceiling, CEILING_KEYS, "ceiling", errs)
            for k in CEILING_KEYS:
                if ceiling.get(k) is not True:
                    err("ceiling.%s must be exactly true (found %r) — the privacy ceiling is part of "
                        "the identity the human approves" % (k, ceiling.get(k)))

    blockers = d.get("unresolved_blockers")
    if blockers is not None and not isinstance(blockers, list):
        err("unresolved_blockers must be a list (empty when nothing blocks)")
    elif isinstance(blockers, list):
        for i, b in enumerate(blockers):
            if not isinstance(b, str) or not b.strip():
                err("unresolved_blockers[%d] must be a non-empty string" % i)

    res = d.get("resolution")
    if res is not None:
        if not isinstance(res, dict) or res != RESOLUTION:
            err("resolution must be exactly %r — the resolved form says what the kernel is and is "
                "not, and drift here is drift in the identity" % (RESOLUTION,))
    return errs


def validate_path(path, resolved=True):
    try:
        with open(path, encoding="utf-8") as fh:
            d = yaml.safe_load(fh)
    except yaml.YAMLError as e:
        return ["malformed YAML (%s)" % str(e).splitlines()[0]]
    except OSError as e:
        return ["unreadable plan: %s" % e]
    return validate_record(d, resolved=resolved)


def _clean_fixture():
    h = lambda c: c * 64  # noqa: E731 — structural placeholders; world binding is the kernel's seam
    return {
        "schema_type": SCHEMA,
        "plan_id": "wigp-selftest-week05",
        "kernel_version": KERNEL_VERSION,
        "course": {"label": "STAT 20100", "title": "Foundations of Statistical Reasoning",
                   "term": "Fall 2099", "version": "course-version-2099", "offering": "02"},
        "week": {"number": 5, "start_date": "2099-09-21", "end_date": "2099-09-25",
                 "theme": "Comparing two groups"},
        "sources": {
            "official_syllabus": {
                "path": "course_sources/syllabus.md", "sha256": h("a"),
                "identity": {
                    "course_label": "STAT 20100",
                    "title": "Foundations of Statistical Reasoning",
                    "term": "Fall 2099",
                    "evidence": "Course: STAT 20100 - Foundations of Statistical Reasoning",
                },
                "facts": [
                    {"fact_id": "grading-quizzes", "kind": "assessment_inventory",
                     "family": "quiz",
                     "statement": "Quizzes are part of the graded work.",
                     "evidence": "Graded work includes short quizzes in most weeks."},
                    {"fact_id": "exit-tickets", "kind": "assessment_inventory",
                     "family": "exit_ticket",
                     "statement": "Brief exit tickets close many workshop meetings.",
                     "evidence": "Brief exit tickets close many workshop meetings and are read "
                                 "for participation."},
                    {"fact_id": "weights-quizzes", "kind": "assessment_inventory",
                     "family": "quiz",
                     "statement": "Quizzes together carry twenty percent of the course grade.",
                     "evidence": "Quizzes together count for twenty percent of the course grade."},
                    {"fact_id": "outcome-compare", "kind": "learning_outcome",
                     "statement": "Compare two groups with appropriate displays and honest language.",
                     "evidence": "Compare two groups with appropriate displays and honest language."},
                    {"fact_id": "materials-open", "kind": "commitment",
                     "statement": "All course materials are provided at no cost.",
                     "evidence": "All course materials are provided on the public course site at no cost."},
                ],
            },
            "schedule_calendar": {"path": "course_sources/schedule.yml", "sha256": h("b")},
            "public_course": {"members": [
                {"path": "public_course/week05-comparing-groups.md", "sha256": h("c"),
                 "role": "week_page"},
                {"path": "public_course/index.md", "sha256": h("d"), "role": "index"},
            ]},
            "assessment_projection": {"status": "available",
                                      "path": "projections/projection.week05.yml", "sha256": h("e")},
            "instructor_input": {"path": "instructor_input/teaching_decisions.yml", "sha256": h("f")},
        },
        "meeting_instances": [
            {"scope_id": "monday", "weekday": "monday", "date": "2099-09-21",
             "order_index": 1, "label": "Monday", "slot": "morning block",
             "time": "9:05-9:55 AM"},
            {"scope_id": "wednesday", "weekday": "wednesday", "date": "2099-09-23",
             "order_index": 2, "label": "Wednesday", "slot": "morning block",
             "time": "9:05-9:55 AM"},
            {"scope_id": "friday", "weekday": "friday", "date": "2099-09-25",
             "order_index": 3, "label": "Friday", "slot": "morning block",
             "time": "9:05-9:55 AM"},
        ],
        "dropped_meetings": [],
        "instructor_decisions": [
            {"decision_id": "term-interaction", "kind": "teaching_control", "scope": "term",
             "control_ref": "interaction_model", "value": "quiet_class_fallback",
             "decided_by": "Casey Quill",
             "statement": "Plan for a quiet room; structure tasks around individual work first."},
            {"decision_id": "term-access-prep", "kind": "accessibility_planning", "scope": "term",
             "decided_by": "Casey Quill",
             "statement": "Bring large-print copies of any handout and read every display aloud "
                          "when it first appears."},
            {"decision_id": "wk05-mon-emphasis", "kind": "teaching_control", "scope": "meeting",
             "week": 5, "meeting_scope": "monday", "control_ref": "meeting_emphasis",
             "value": "A comparison starts with both groups on the same scale, or it is not yet a "
                      "comparison.",
             "decided_by": "Casey Quill",
             "statement": "A comparison starts with both groups on the same scale, or it is not "
                          "yet a comparison."},
            {"decision_id": "wk05-wed-confusion", "kind": "teaching_control", "scope": "meeting",
             "week": 5, "meeting_scope": "wednesday", "control_ref": "named_confusion",
             "value": [{"confusion": "Reading a difference in middles as a difference in "
                                     "individuals.",
                        "one_line_fix": "Re-read one dot before any comparison."}],
             "decided_by": "Casey Quill",
             "statement": "Expect the middles-versus-individuals confusion; fix it by re-reading "
                          "one dot before any comparison."},
            {"decision_id": "wk05-fri-scope", "kind": "teaching_control", "scope": "meeting",
             "week": 5, "meeting_scope": "friday", "control_ref": "scope_boundary",
             "value": {"in_scope": ["Honest language about a difference.",
                                    "The claim-to-evidence ladder."],
                       "explicitly_out": ["Naming formal designs.", "Uncertainty machinery."]},
             "decided_by": "Casey Quill",
             "statement": "Honest language and the ladder are in; naming formal designs or "
                          "uncertainty machinery is next week's material."},
        ],
        "conflicts": [],
        "omissions": [],
        "profile": {"ref": "template_profile:instructor_guide_weekly_guide",
                    "template_kind": "weekly_instructor_guide_profile", "version": "0.4.0",
                    "record_path": "template_profiles/instructor_guide.weekly_guide.yml",
                    "record_sha256": h("9")},
        "print_profile": {"ref": "template_profile:instructor_guide_weekly_guide_print",
                          "template_kind": "weekly_instructor_guide_print_profile",
                          "version": "0.2.0",
                          "record_path": "template_profiles/instructor_guide.weekly_guide_print.yml",
                          "record_sha256": h("8")},
        # V01-019. Structural placeholders, exactly like the digests above: this fixture proves the
        # SHAPE and the pin-to-selection agreement, never that these records stand on disk.
        "default_authority": {
            "selector": {"record": DA_SELECTOR_RECORD, "schema_type": DA_SELECTOR_SCHEMA,
                         "selector_version": "0.1.0"},
            "epoch": {"decision_id": "weekly_instructor_guide_default_epoch_2026_08_28",
                      "epoch_version": "0.1.0",
                      "record": "decisions/instructor_guide/"
                                "weekly_instructor_guide_default_epoch.2026-08-28.yml",
                      "sha256": h("7")},
            "content_profile": {"profile": "template_profile:instructor_guide_weekly_guide",
                                "version": "0.4.0",
                                "record": "template_profiles/instructor_guide.weekly_guide.yml",
                                "sha256": h("9")},
            "print_profile": {"profile": "template_profile:instructor_guide_weekly_guide_print",
                              "version": "0.2.0",
                              "record": "template_profiles/instructor_guide.weekly_guide_print.yml",
                              "sha256": h("8")},
            "pins_supplied": "neither",
        },
        "extra_problem_reserve": {"min_per_meeting": 2},
        "target_root": "D:/synthetic-wig-home/week05-guide",
        "delivery": {"clean_pdf_path": "D:/synthetic-wig-home/STAT_20100_Week_05_Instructor_Guide.pdf"},
        "ceiling": {k: True for k in CEILING_KEYS},
        "unresolved_blockers": [],
        "resolution": dict(RESOLUTION),
    }


def self_test():
    import copy
    errs = []
    # EXPLICIT, never a fallback: a standalone self-test names the canonical synthetic profile it
    # reads its control authority from. A governed act reads the plan's pinned, digest-verified one.
    try:
        controls = input_check.canonical_controls()
    except (OSError, ValueError) as e:
        return ["the canonical content profile's controls could not be read: %s" % e]
    clean = _clean_fixture()
    found = validate_record(clean, controls=controls)
    if found:
        errs.append("clean in-memory plan rejected: %s" % found)
    req = copy.deepcopy(clean)
    for k in DERIVED_KEYS:
        req.pop(k, None)
    found = validate_record(req, resolved=False)
    if found:
        errs.append("clean request-form plan rejected: %s" % found)

    bad = sorted(glob.glob(os.path.join(FIXTURES, "plan.*.bad.yml")))
    if not bad:
        errs.append("self-test found no bad plan fixtures under %s" % FIXTURES)
    for p in bad:
        b = os.path.basename(p)
        found = validate_path(p)
        if not found:
            errs.append("bad plan fixture %s was NOT rejected" % b)
            continue
        try:
            with open(p, encoding="utf-8") as fh:
                d = yaml.safe_load(fh) or {}
        except yaml.YAMLError:
            d = {}
        want = str((d or {}).get("expect_error_contains") or "").strip() if isinstance(d, dict) else ""
        if not want:
            errs.append("bad fixture %s declares no expect_error_contains — a fixture that does not "
                        "say WHICH defect it proves cannot detect a checker that drifted" % b)
        elif not any(want in e for e in found):
            errs.append("bad fixture %s was rejected, but for the wrong reason: expected an error "
                        "containing %r; got %r" % (b, want, found))

    mutations = {
        "unknown key": lambda d: d.update({"grant": "x"}),
        "missing source": lambda d: d["sources"].pop("schedule_calendar"),
        "traversal member path": lambda d: d["sources"]["public_course"]["members"][0].update(
            {"path": "../outside.md"}),
        "absolute syllabus path": lambda d: d["sources"]["official_syllabus"].update(
            {"path": "C:/syllabus.md"}),
        "fact without evidence": lambda d: d["sources"]["official_syllabus"]["facts"][0].update(
            {"evidence": ""}),
        "fact kind outside set": lambda d: d["sources"]["official_syllabus"]["facts"][0].update(
            {"kind": "preference"}),
        "no week_page member": lambda d: d["sources"]["public_course"]["members"][0].update(
            {"role": "support"}),
        "projection status outside set": lambda d: d["sources"].update(
            {"assessment_projection": {"status": "inferred"}}),
        "absent projection without essential": lambda d: d["sources"].update(
            {"assessment_projection": {"status": "absent", "reason": "not produced"}}),
        "empty meeting_instances": lambda d: d.update({"meeting_instances": []}),
        "weekday outside vocabulary": lambda d: d["meeting_instances"][0].update({"weekday": "tues"}),
        "order gap": lambda d: d["meeting_instances"][1].update({"order_index": 3}),
        "duplicate scope_id": lambda d: d["meeting_instances"][1].update({"scope_id": "monday"}),
        "drop without reason": lambda d: d["dropped_meetings"].append(
            {"weekday": "friday", "date": "2099-09-25", "reason": ""}),
        "machine decider": lambda d: d["instructor_decisions"][0].update(
            {"decided_by": "planning assistant bot"}),
        "inventory fact without family": lambda d: d["sources"]["official_syllabus"]["facts"][0].pop(
            "family"),
        "decision without kind": lambda d: d["instructor_decisions"][0].pop("kind"),
        "accessibility with control": lambda d: d["instructor_decisions"][1].update(
            {"control_ref": "interaction_model"}),
        "legacy profile kind pinned": lambda d: d["profile"].update(
            {"template_kind": "instructor_guide_profile"}),
        "unscoped decision": lambda d: d["instructor_decisions"][0].update({"scope": "always"}),
        "meeting decision without a meeting": lambda d: d["instructor_decisions"][2].pop(
            "meeting_scope"),
        "meeting decision naming an undeclared meeting": lambda d: d["instructor_decisions"][2]
        .update({"meeting_scope": "saturday"}),
        "term decision carrying a meeting": lambda d: d["instructor_decisions"][0].update(
            {"meeting_scope": "monday"}),
        "control_ref outside set": lambda d: d["instructor_decisions"][0].update(
            {"control_ref": "grading_policy"}),
        "conflict auto-resolved": lambda d: d.update({"conflicts": [
            {"between": ["official_syllabus", "public_course"], "statement": "they disagree",
             "disposition": "public_course_wins"}]}),
        "both conflict forms at once": lambda d: d.update(
            {"declared_known_conflicts": [], "conflicts": []}),
        "syllabus identity missing": lambda d: d["sources"]["official_syllabus"].pop("identity"),
        "syllabus identity unevidenced": lambda d: d["sources"]["official_syllabus"]["identity"]
        .update({"evidence": ""}),
        "syllabus inventing an offering": lambda d: d["sources"]["official_syllabus"]["identity"]
        .update({"offering": "02"}),
        "conflict detection overclaimed": lambda d: d["resolution"].update(
            {"conflict_detection": "all_contradictions_detected"}),
        "ceiling weakened": lambda d: d["ceiling"].update({"no_release": False}),
        "ceiling key missing": lambda d: d["ceiling"].pop("no_lms"),
        "resolution drifted": lambda d: d["resolution"].update({"kernel": "normal_path"}),
        "profile ref not a profile": lambda d: d["profile"].update({"ref": "control:base"}),
        "profile record outside template_profiles": lambda d: d["profile"].update(
            {"record_path": "controls/policy/weekly_instructor_guide.yml"}),
        "relative target": lambda d: d.update({"target_root": "out/guide"}),
        "publication target token": lambda d: d.update({"target_root": "D:/things/_site/guide"}),
        "assessment target token": lambda d: d.update(
            {"target_root": "D:/assessment-drafts/wig/guide"}),
        "bool week number": lambda d: d["week"].update({"number": True}),
        "missing offering": lambda d: d["course"].pop("offering"),
        "machine instructor": lambda d: d["course"].update(
            {"instructor": "teaching assistant bot"}),
        "unknown course key": lambda d: d["course"].update({"room": "B-214"}),
        "reserve floor zero": lambda d: d["extra_problem_reserve"].update({"min_per_meeting": 0}),
        "reserve missing": lambda d: d.pop("extra_problem_reserve"),
        "legacy print kind": lambda d: d["print_profile"].update(
            {"template_kind": "instructor_guide_profile"}),
        "print pin missing": lambda d: d.pop("print_profile"),
        # --- V01-019: the durable default-authority binding -----------------------------------
        "default authority missing": lambda d: d.pop("default_authority"),
        "default authority not a mapping": lambda d: d.update({"default_authority": "the epoch"}),
        "default authority unknown field": lambda d: d["default_authority"].update({"mood": "ok"}),
        "selector identity missing": lambda d: d["default_authority"].pop("selector"),
        "selector version unfilled": lambda d: d["default_authority"]["selector"].update(
            {"selector_version": "  "}),
        "selector schema wrong": lambda d: d["default_authority"]["selector"].update(
            {"schema_type": "course_draft_default_selector"}),
        "a second selector record": lambda d: d["default_authority"]["selector"].update(
            {"record": "decisions/authoring/course_draft_current_default.yml"}),
        "selector bytes bound into the plan": lambda d: d["default_authority"]["selector"].update(
            {"sha256": "a" * 64}),
        "epoch binding missing": lambda d: d["default_authority"].pop("epoch"),
        "epoch digest missing": lambda d: d["default_authority"]["epoch"].update({"sha256": ""}),
        "epoch digest not 64-hex": lambda d: d["default_authority"]["epoch"].update(
            {"sha256": "abc"}),
        "epoch version missing": lambda d: d["default_authority"]["epoch"].update(
            {"epoch_version": ""}),
        "epoch outside the governed route": lambda d: d["default_authority"]["epoch"].update(
            {"record": "template_profiles/instructor_guide.weekly_guide.yml"}),
        "epoch escaping the route": lambda d: d["default_authority"]["epoch"].update(
            {"record": "decisions/../scripts/_weekly_instructor_guide.py"}),
        "standing content selection missing": lambda d: d["default_authority"].pop(
            "content_profile"),
        "standing print selection missing": lambda d: d["default_authority"].pop("print_profile"),
        "standing content id disagrees with the pin": lambda d: d["default_authority"]
        ["content_profile"].update({"profile": "template_profile:instructor_guide_weekly_packet"}),
        "standing content version disagrees with the pin": lambda d: d["default_authority"]
        ["content_profile"].update({"version": "0.9.9"}),
        "standing print version disagrees with the pin": lambda d: d["default_authority"]
        ["print_profile"].update({"version": "0.9.9"}),
        "standing selection is not a profile id": lambda d: d["default_authority"]
        ["content_profile"].update({"profile": "instructor_guide_weekly_guide"}),
        "a half-pair posture word": lambda d: d["default_authority"].update(
            {"pins_supplied": "content_only"}),
        "pins_supplied missing": lambda d: d["default_authority"].pop("pins_supplied"),
        "content kind on print pin": lambda d: d["print_profile"].update(
            {"template_kind": "weekly_instructor_guide_profile"}),
        "delivery missing": lambda d: d.pop("delivery"),
        "delivery not a pdf": lambda d: d["delivery"].update(
            {"clean_pdf_path": "D:/synthetic-wig-home/guide-notes.md"}),
        "delivery public token": lambda d: d["delivery"].update(
            {"clean_pdf_path": "D:/things/_site/guide.pdf"}),
        "delivery lms token": lambda d: d["delivery"].update(
            {"clean_pdf_path": "D:/blackboard/upload/guide.pdf"}),
        "delivery inside package": lambda d: d["delivery"].update(
            {"clean_pdf_path": d["target_root"] + "/clean.pdf"}),
        "malformed meeting time": lambda d: d["meeting_instances"][0].update({"time": "morning"}),
        "authority order drifted": lambda d: d["resolution"].update(
            {"authority_order": ["public_course", "official_syllabus", "schedule_calendar",
                                 "assessment_projection", "instructor_input"]}),
    }
    for name, mutate in mutations.items():
        m = copy.deepcopy(clean)
        try:
            mutate(m)
        except Exception as e:
            errs.append("mutation %s failed to apply: %s" % (name, e))
            continue
        if not validate_record(m, controls=controls):
            errs.append("mutation not caught: %s" % name)
    # The pinned profile IS the authority here too: a control_ref the profile does not declare is
    # refused, and the SAME plan passes once the profile declares it.
    m = copy.deepcopy(clean)
    m["instructor_decisions"][0]["control_ref"] = "room_tone"
    if not validate_record(m, controls=controls):
        errs.append("a decision citing an undeclared control was admitted")
    widened = dict(controls)
    # Declared with the scope and option set the carried decision actually uses, so the ONLY thing
    # that changed between the refusal above and the acceptance below is the profile declaration.
    widened["room_tone"] = {"selection_scope": controls["interaction_model"]["selection_scope"],
                            "option_set": controls["interaction_model"]["option_set"],
                            "value_shape": None, "gloss": ""}
    if validate_record(m, controls=widened):
        errs.append("declaring the control in the profile did NOT admit the decision citing it — "
                    "the plan check is not actually reading the pinned authority")

    # --- the settings-aware derivations (V01-002): workload versus classroom allocation --------
    import check_weekly_instructor_guide_assessment_projection as proj_check
    export = proj_check._clean_fixture_v2()  # a 15-minute in-class quiz + an 80-minute homework
    instances = [{"scope_id": "friday", "weekday": "friday", "time": "9:05-9:55 AM"}]
    quiz = {"assessment_ref": "weekly-quizzes-w05-fri", "meeting_scope": "friday",
            "sitting_minutes": 15, "transition_minutes": 3}
    try:
        plans = derive_meeting_time_plans([quiz], export, instances)
        if [tp["scope_id"] for tp in plans] != ["friday"] or plans[0]["allocated_minutes"] != 18                 or plans[0]["remaining_minutes"] != 32:
            errs.append("the in-class quiz did not derive its 15+3 Friday time plan: %s" % plans)
    except TimingProblem as e:
        errs.append("the in-class quiz allocation refused: %s" % e)
    workload = derive_assessment_workload(export)
    if workload != [{"assessment_ref": "homework-w05-fri", "public_label": "Homework set 5",
                     "family": "homework", "setting": "out_of_class",
                     "planned_duration_minutes": 80, "meeting_hint": "friday"}]:
        errs.append("the out-of-class homework did not derive as workload: %s" % workload)
    if derive_assessment_workload(_clean_fixture().get("_no_projection")) is not None:
        errs.append("an absent projection derived a workload block")
    for name, allocations, needle in (
            ("class time for out-of-class homework",
             [quiz, {"assessment_ref": "homework-w05-fri", "meeting_scope": "friday",
                     "sitting_minutes": 80}], "WORKLOAD, NOT CLASS TIME"),
            ("the 12-for-15 conflict survives", [dict(quiz, sitting_minutes=12)],
             "TIMING CONFLICT")):
        try:
            derive_meeting_time_plans(allocations, export, instances)
            errs.append("%s was admitted" % name)
        except TimingProblem as e:
            if needle not in str(e):
                errs.append("%s refused for the wrong reason: %s" % (name, e))
    undeclared = copy.deepcopy(export)
    undeclared["entries"][0]["setting"] = "undeclared"
    try:
        derive_meeting_time_plans([quiz], undeclared, instances)
        errs.append("class time for an undeclared-setting quiz was admitted")
    except TimingProblem as e:
        if "SETTING UNDECLARED" not in str(e):
            errs.append("undeclared-setting allocation refused for the wrong reason: %s" % e)
    if derive_meeting_time_plans(None, undeclared, instances) is not None:
        errs.append("an undeclared entry demanded an allocation; it must stay explicitly undeclared")
    rows = derive_assessment_workload(undeclared)
    if not rows or rows[0]["setting"] != "undeclared" or rows[1]["setting"] != "out_of_class":
        errs.append("the undeclared entry did not surface explicitly in the workload block: %s" % rows)
    lines = workload_display_lines(rows)
    if not any("does not say whether this is an in-class sitting" in ln for ln in lines) or             not any("takes no class time" in ln for ln in lines):
        errs.append("the workload display lines do not say what they must: %s" % lines)
    # the derived block validates in shape; a row that is also allocated refuses
    timed = copy.deepcopy(clean)
    timed[WORKLOAD_DERIVED_KEY] = [dict(rows[1])]
    found = [e for e in validate_record(timed, controls=controls) if WORKLOAD_DERIVED_KEY in e]
    if found:
        errs.append("a well-formed workload block was rejected: %s" % found)
    timed[WORKLOAD_DERIVED_KEY] = [dict(rows[1], setting="in_class")]
    if not any("not one of" in e for e in validate_record(timed, controls=controls)):
        errs.append("an in-class row inside the workload block was admitted")
    return errs


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--path", help="a weekly_instructor_guide_plan YAML to validate as RESOLVED")
    parser.add_argument("--request", action="store_true",
                        help="validate as a request-form plan (derived blocks may be absent)")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args(argv)
    if args.self_test:
        errs = self_test()
        for e in errs:
            print("SELF-TEST FAIL: %s" % e)
        print("check_weekly_instructor_guide_plan_structure self-test: %s" % ("FAIL" if errs else "OK"))
        return 1 if errs else 0
    if args.path:
        errs = validate_path(args.path, resolved=not args.request)
        print(CHECK_ID)
        for e in errs:
            print("  ERROR: %s" % e)
        print("RESULT: %d ERROR" % len(errs))
        return 1 if errs else 0
    parser.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
