#!/usr/bin/env python3
"""validate_v3_course_draft_presentation — the offering and reference student presentations of Course Draft.

Evidence, not certification. Mission CURR-COURSE-DRAFT-PRESENTATION-V01-001 (2026-09-29) added four successor site
presentations that declare `student_wording` (offering and reference variants of the standing 0.6.0 shell and of the
0.1.0 lab layout) and eight starting configurations that pin them. This validator proves, on wholly synthetic inputs in
disposable worlds, that the offering wording shows no raw stored value, words dates the way people write them, words
"How the course runs" naturally and states source access and licence separately; that the reference presentation
keeps the term, its dates, the meeting pattern and the calendar year off every student-visible surface and says
plainly that it is a course reference; that the saved-reading route reaches all of it through the new
configurations; and that every EXISTING presentation composes exactly the bytes canonical's kernel composed. The
browser tab title of a lesson page is NOT covered: the mission's return records why it could not be changed within
the harness's constraints.

Corrective 001 of the mission (2026-09-29) adds two proofs. One course site can serve several sections, each meeting on
its own days and times, so under both OFFERING presentations no composed surface, source or rendered, names a meeting
day, a clock time, or the number or length of meetings; each says instead, in its fixed `section_meetings` sentence,
where a student's own section's are (the landing, the schedule and the syllabus summary), while the plan, its private
records and the approval summary keep the meeting pattern. And the four new presentations carry Quarto's contents-rail
setting two levels deep (`toc-expand: 2` in the emitted configuration and `data-toc-expanded="2"` on the rendered rail),
which no existing presentation carries. What that setting changes for a reader needs a browser running Quarto's page
script and is not measured here; the corrective's return records that measurement.

Mission CURR-HARNESS-V1-AUDIT-FIX-001 (decision D1, Matt Hester's approval of 2026-12-12) re-issues the standing 0.6.0
shell and the four worded presentations as neutral v1.0 successors (presentation wording changed only: the family label
"Governed Courseware live course-site family", an offering pointer naming the course's learning management system, and
a stylesheet whose rules are the original's under a neutral header), adds eight starting configurations that pin them,
and records the 2026-12-12 epoch that makes the neutral standing record the standing selection (PR14-PR17).

Production and rerender run in the Course Draft validator's disposable repository MIRROR (imported, not copied),
which carries the committed lab and route owner activations; the real tracked tree is hashed before and after, with
git status (PR13).

COVERAGE:
  PR01  the four successor presentations, their four neutral v1.0 successors and sixteen configurations stand: each
        presentation resolves typed at its exact version, declares valid student wording, is active with synthetic-only
        validation, names no epoch and succeeds a predecessor that stays active; no epoch or selector names any of
        them, and the standing selection is the neutral 0.8.0 record; every configuration is sound, never standing,
        chosen per course, pins the presentation its variant needs, and each successor configuration names its
        predecessor by digest, which still pins the presentation its successor's presentation succeeds (a neutral
        configuration changes nothing else at the top level and cites the 2026-12-12 epoch); each offering words its
        delivery modes with no slot and declares the sentence pointing students to their section's syllabus and
        Blackboard (a neutral offering: exactly the sentence naming the course's learning management system) for its
        meeting days and times, on the landing and the schedule; the five neutral successors carry the neutral family
        label, name neither Blackboard nor the earlier family label, name their predecessors by path and raw digest,
        and pin the v2 stylesheet, whose rules equal the original's once the leading comment is removed; the standing
        one names the 2026-12-12 epoch back; the eight worded presentations declare toc_expand 2, and no other does
  PR02  the student-wording grammar refuses, by name: an unknown presentation or key, a missing key, a slot too many or
        too few, a stray brace, a delivery mode without its sentence or with a sentence carrying the meeting pattern,
        an offering without its pointer sentence or with a landing or schedule line that omits it, an offering fact or
        landing source carrying a section's meeting pattern, fixed offering wording naming a weekday, a clock time, or
        a meeting count or length, a stated licence worded as confirmed, a source status missing a state, governance or
        private wording, and a reference whose fact row, landing source or footer would print the term, a date or the
        year
  PR03  resolution under the offering wording: each of the four worded delivery modes resolves and is lifted as the
        offering presentation with its pointer sentence; an unworded or raw delivery mode, an impossible date, and a
        calendar ending before it starts refuse; re-resolution is idempotent; a plan carrying wording its presentation
        does not declare refuses; the plan's meeting or contact pattern in any printed field, and a weekday or clock
        time in course-level wording, refuse, while content may cite a day or a time; the one summary says the plan is
        the current offering, that students see no meeting days, times or meetings, quotes the pointer, keeps the
        meeting and contact patterns as Matt's record, and states access and licence separately
  PR04  resolution under the reference wording: the plan still carries its term and dates, the summary says it is a
        course reference and quotes the statement; the term, an ISO or written term date, the meeting pattern, a
        weekday, a clock time or the calendar year in course-level wording refuses, as does the term, a term date or
        the meeting pattern in content wording (an outcome, a topic, a source, a lab workload); content may cite a
        year or a day
  PR05  composition of every shell and the emitted configuration for notes-only, lab-led and mixed plans under all
        four presentations and their neutral successors: offering pages carry the worded facts, dates and sources, the pointer sentence on the
        landing, the schedule and the syllabus summary, and no raw value, ISO date, meeting day, clock time, or meeting
        count or length; reference pages carry the statement and no term, date, meeting pattern, delivery mode or year;
        every emitted configuration carries toc-expand 2; the reference composition guard refuses an injected term on a
        page and a year in the footer, and the offering composition guard an injected meeting or contact pattern on a
        page and in the configuration
  PR06  a course reference refuses an authored notes or lab page that names the term, a term date or the meeting
        pattern, before any write, and the same pages pass under the offering presentation
  PR07  a notes-only OFFERING draft end to end (plan, approval, production, idempotent recognition, rerender): the
        staged and rendered site carries no raw stored value and no ISO date, no composed surface (source or rendered)
        names a meeting day, clock time, or meeting count or length, the landing, schedule, syllabus summary and
        footer word the offering and point to the section's syllabus and Blackboard, every source line says exactly
        what was checked, nothing calls a licence confirmed that is not, the rendered lesson pages carry the
        contents-rail setting (data-toc-expanded 2), and the private approved plan and summary keep the meeting pattern
  PR08  a notes-only REFERENCE draft end to end: no term, term date, meeting pattern, delivery mode or year anywhere in
        the staged or rendered site, the statement on the landing and in the syllabus summary, a year-free footer,
        the rendered lesson pages carrying the contents-rail setting, and the term and dates still in the private
        approved plan
  PR09  lab-led drafts end to end under the offering and the reference lab presentations: the lab-aware schedule,
        labs overview, landing and footer as above, with downloads copied and never rendered
  PR10  mixed drafts end to end under both lab presentations, notes and companion labs alike
  PR11  the saved-reading route reaches the new presentations: a synthetic reading that chooses each of the sixteen
        configurations (the eight neutral successors through their predecessors' synthetic route records) derives a request pinning that configuration's presentation, resolves under the actual route
        owner activation, lifts the matching presentation, and yields one summary that names it; under each offering
        configuration (in person, hybrid and studio meeting patterns among them) no composed surface names the
        reading's meeting days, times or meetings, the pointer is on the landing, and every configuration's site
        carries the contents-rail setting
  PR12  every EXISTING presentation composes byte-identically to canonical main c705af0: shells, emitted configuration
        and approval summary for synthetic plans pinning each of them (examples/course_draft_presentation_fixtures/),
        and none of their configurations carries toc-expand (the plans that select a course identity select the
        synthetic Example Course identity since 2026-12-12, and the golden's identity-dependent entries were
        recomputed under it)
  PR13  zero writes: the tracked tree and git status are unchanged
  PR14  the 2026-12-12 epoch: the selector validates and names it current at its raw digest and the 2026-09-10 epoch
        superseded at its unchanged digest; the epoch binds two-way to the neutral standing record, keeps the
        2026-09-10 epoch's fields, baseline, base case, supersession, reservations and six false grants, names its
        predecessor by path and digest, and its decision text names every accepted record at its version and quotes
        exactly the family label and pointer sentence the records declare; in disposable copies a standing record
        naming the earlier epoch back, a drifted selector digest, two current epochs and an unlisted epoch refuse
  PR15  a plan with no site selection resolves the neutral standing record 0.8.0 as the standing default from the
        2026-12-12 epoch, by path and digest, and its summary names the appearance "Governed Courseware live
        course-site family" with no surface carrying the earlier label; an explicit 0.6.0 pin and a plan that recorded
        the 2026-09-10 epoch keep resolving the 0.6.0 record
  PR16  each neutral successor differs from its predecessor, as parsed YAML, only in its identity, version, title,
        succession, provenance text, presentation version, family label, stylesheet pin, the offering pointer and (the
        standing record) its epoch back-reference, each exactly as decided; a changed palette or lifecycle refuses
  PR17  every site presentation, stylesheet, starting configuration and default epoch at a9aff0f is byte-unchanged
        here, and each still has the digest its successor records
"""
import contextlib
import copy
import functools
import hashlib
import html
import inspect
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True

import yaml  # noqa: E402

import _course_draft as cd  # noqa: E402
import _course_draft_labs as labs  # noqa: E402
import _course_offering_interpretation as coi  # noqa: E402
import _scratch as scratch  # noqa: E402
import _validator_runtime as rt  # noqa: E402
import check_course_draft_starting_configuration as cfg_check  # noqa: E402
import validate_v3_course_draft as vcd  # noqa: E402  (the mirror harness and page fabricators, imported)

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FIX = os.path.join(ROOT, "examples", "course_draft_fixtures")
LAB_FIX = os.path.join(ROOT, "examples", "course_draft_lab_fixtures")
ROUTE_REL = "examples/course_offering_interpretation_fixtures/route"
GOLDEN = os.path.join(ROOT, "examples", "course_draft_presentation_fixtures", "existing_presentations.compose.yml")
APPROVER = "Casey Human Owner"

STANDING = ("template_profile:site_layout_course_family_sections_quiet_math_standing", "0.6.0")
LAB_LAYOUT = ("template_profile:site_layout_course_family_instructional_labs", "0.1.0")
OFFERING = ("template_profile:site_layout_course_family_offering", "0.7.0")
REFERENCE = ("template_profile:site_layout_course_family_reference", "0.7.0")
LABS_OFFERING = ("template_profile:site_layout_course_family_instructional_labs_offering", "0.2.0")
LABS_REFERENCE = ("template_profile:site_layout_course_family_instructional_labs_reference", "0.2.0")
# The neutral v1.0 successors (CURR-HARNESS-V1-AUDIT-FIX-001, decision D1, Matt Hester's approval of 2026-12-12): each
# is its predecessor with presentation wording changed only. STANDING_V2 is the standing selection of the 2026-12-12
# epoch, which the current selector names; STANDING stays the 0.6.0 record the first successors and PR12 name.
STANDING_V2 = ("template_profile:site_layout_course_family_sections_quiet_math_standing_v2", "0.8.0")
OFFERING_V2 = ("template_profile:site_layout_course_family_offering_v2", "0.8.0")
REFERENCE_V2 = ("template_profile:site_layout_course_family_reference_v2", "0.8.0")
LABS_OFFERING_V2 = ("template_profile:site_layout_course_family_instructional_labs_offering_v2", "0.3.0")
LABS_REFERENCE_V2 = ("template_profile:site_layout_course_family_instructional_labs_reference_v2", "0.3.0")
CURRENT_EPOCH = "decisions/authoring/course_draft_default_epoch.2026-12-12.yml"
PRIOR_EPOCH = "decisions/authoring/course_draft_default_epoch.2026-09-10.yml"
OLD_FAMILY_LABEL = "Matt Hester live course-site family"
NEUTRAL_FAMILY_LABEL = "Governed Courseware live course-site family"
NEUTRAL_POINTER = ("Your section's meeting days and times are in its syllabus and in your course's learning management "
                   "system.")
LINEAGE_CSS = "template_profiles/style_assets/course_family_sections_quiet_math.css"
NEUTRAL_CSS = "template_profiles/style_assets/course_family_sections_quiet_math_v2.css"
# the commit the neutral successors were cut from; every predecessor must still be its bytes there (PR17)
BASELINE_COMMIT = "a9aff0fd8661be1db670b08a818f629c4357ee70"
SUCCESSORS = {OFFERING: ("offering", STANDING), REFERENCE: ("reference", STANDING),
              LABS_OFFERING: ("offering", LAB_LAYOUT), LABS_REFERENCE: ("reference", LAB_LAYOUT),
              OFFERING_V2: ("offering", OFFERING), REFERENCE_V2: ("reference", REFERENCE),
              LABS_OFFERING_V2: ("offering", LABS_OFFERING), LABS_REFERENCE_V2: ("reference", LABS_REFERENCE)}
# the five neutral successors -> the predecessor each re-issues (the four above, and the standing record)
NEUTRAL_SUCCESSORS = {STANDING_V2: STANDING, OFFERING_V2: OFFERING, REFERENCE_V2: REFERENCE,
                      LABS_OFFERING_V2: LABS_OFFERING, LABS_REFERENCE_V2: LABS_REFERENCE}
# configuration file -> (presentation it must pin, predecessor it supersedes or None, route record key)
CONFIGS = {
    "course_draft_p1_lecture_without_labs.0.2.0.yml": (OFFERING, "course_draft_p1_lecture_without_labs.0.1.0.yml",
                                                        "syn-4101"),
    "course_draft_p2_lecture_three_credit_hybrid.0.2.0.yml": (
        OFFERING, "course_draft_p2_lecture_three_credit_hybrid.0.1.0.yml", "syn-4102"),
    "course_draft_p3_two_credit_hybrid_studio.0.2.0.yml": (
        OFFERING, "course_draft_p3_two_credit_hybrid_studio.0.1.0.yml", "syn-4103"),
    "course_draft_p4_lab_led.0.2.0.yml": (LABS_OFFERING, "course_draft_p4_lab_led.0.1.0.yml", "syn-1250"),
    "course_draft_p5_lecture_with_companion_labs.0.2.0.yml": (
        LABS_OFFERING, "course_draft_p5_lecture_with_companion_labs.0.1.0.yml", "syn-3350"),
    "course_draft_p1_lecture_without_labs_reference.0.1.0.yml": (REFERENCE, None, "syn-4101"),
    "course_draft_p4_lab_led_reference.0.1.0.yml": (LABS_REFERENCE, None, "syn-1250"),
    "course_draft_p5_lecture_with_companion_labs_reference.0.1.0.yml": (LABS_REFERENCE, None, "syn-3350"),
    # the neutral v1.0 successors, each superseding its predecessor by digest (PR11 reaches each through the same
    # synthetic route record as its predecessor)
    "course_draft_p1_lecture_without_labs.0.3.0.yml": (OFFERING_V2, "course_draft_p1_lecture_without_labs.0.2.0.yml",
                                                        "syn-4101"),
    "course_draft_p2_lecture_three_credit_hybrid.0.3.0.yml": (
        OFFERING_V2, "course_draft_p2_lecture_three_credit_hybrid.0.2.0.yml", "syn-4102"),
    "course_draft_p3_two_credit_hybrid_studio.0.3.0.yml": (
        OFFERING_V2, "course_draft_p3_two_credit_hybrid_studio.0.2.0.yml", "syn-4103"),
    "course_draft_p4_lab_led.0.3.0.yml": (LABS_OFFERING_V2, "course_draft_p4_lab_led.0.2.0.yml", "syn-1250"),
    "course_draft_p5_lecture_with_companion_labs.0.3.0.yml": (
        LABS_OFFERING_V2, "course_draft_p5_lecture_with_companion_labs.0.2.0.yml", "syn-3350"),
    "course_draft_p1_lecture_without_labs_reference.0.2.0.yml": (
        REFERENCE_V2, "course_draft_p1_lecture_without_labs_reference.0.1.0.yml", "syn-4101"),
    "course_draft_p4_lab_led_reference.0.2.0.yml": (LABS_REFERENCE_V2, "course_draft_p4_lab_led_reference.0.1.0.yml",
                                                     "syn-1250"),
    "course_draft_p5_lecture_with_companion_labs_reference.0.2.0.yml": (
        LABS_REFERENCE_V2, "course_draft_p5_lecture_with_companion_labs_reference.0.1.0.yml", "syn-3350"),
}
# stored plan values that must never reach a student page as they are stored
RAW_VALUE_RX = re.compile(r"\b(?:in_person|online_synchronous|online_asynchronous|open_verified|open_unverified|"
                          r"local_only|standard_three_credit|two_hour_hybrid|studio_supported|supplemental_reading|"
                          r"historical_context|zero_cost_required|course_site)\b")
ISO_DATE_RX = re.compile(r"(?<!\d)\d{4}-\d{2}-\d{2}(?!\d)")
STUDENT_SUFFIXES = (".qmd", ".yml", ".html", ".json", ".xml", ".txt", ".R", ".csv", ".tex", ".bib", ".svg")
# corrective 001: what names one section's meetings on a student surface (the proof's own patterns, not the kernel's)
WEEKDAY_RX = re.compile(r"(?i:\b(?:mon|tues|wednes|thurs|fri|satur|sun)days?\b)|\b(?:Mon|Tue|Tues|Wed|Thu|Thur|Thurs|"
                        r"Fri|Sat|Sun)\b")
CLOCK_RX = re.compile(r"\b\d{1,2}:\d{2}\b|\b\d{1,2}\s?(?:am|pm|a\.m\.|p\.m\.)(?!\w)", re.I)
MEETING_LENGTH_RX = re.compile(r"\b\d+(?:\.\d+)?\s*-?\s*(?:minutes?|mins?|hours?|hrs?)\b|"
                               r"\b(?:one|two|three|four|five|six)[- ]hours?\b", re.I)
MEETING_COUNT_RX = re.compile(r"\b(?:per|a|each|every)\s+week\b|\b(?:once|twice|thrice|times)\s+weekly\b", re.I)
# the pages the kernel composes, and the configuration; each composed page also as rendered
COMPOSED = ("index.qmd", "syllabus.qmd", "schedule.qmd", "resources/index.qmd", "notes/index.qmd", "labs/index.qmd",
            "_quarto.yml")
TOC_EXPANDED_RX = re.compile(r"<nav\b[^>]*\bid=\"TOC\"[^>]*>")

ERRORS = []
COUNT = [0]
_cases = rt.PrintingCases(COUNT, ERRORS, detail_excerpt=1200)
_load_yaml = rt.load_yaml
_write_yaml = vcd._write_yaml
_sha = rt.sha256_file
_tree_digest = functools.partial(rt.tree_digest, unreadable=rt.RAISE)
_STATE = {}


class Problems(list):
    def expect(self, condition, message):
        if not condition:
            self.append(message)
        return bool(condition)

    def done(self):
        if self:
            raise AssertionError("; ".join(self[:8]) + ("" if len(self) <= 8 else " (+%d more)" % (len(self) - 8)))


def _scratch_dir(prefix):
    path = str(scratch.new_scratch_dir(prefix=prefix))
    _STATE.setdefault("works", []).append(path)
    return path


def _git_status():
    proc = subprocess.run(["git", "--no-optional-locks", "-C", ROOT, "status", "--porcelain=v1",
                           "--untracked-files=all"], capture_output=True, text=True)
    return proc.stdout if proc.returncode == 0 else "unavailable: %s" % proc.stderr.strip()[:200]


def _kernel_has(name):
    """Whether the checkout's kernel carries one student-wording seam; a kernel without it fails the case at that
    assertion, not with an attribute error (the negative control runs these cases against an earlier kernel)."""
    if not hasattr(cd, name):
        raise AssertionError("the kernel has no %s: it carries no student-wording presentations" % name)
    return getattr(cd, name)


def _declared_wording(record):
    """A presentation record's own student_wording block, read from the record (not through the kernel)."""
    return (record.get("site_presentation") or {}).get("student_wording") or {}


def _site_record(profile, root=None):
    index = cd._profile_index(root or ROOT)
    path, record, _sha256 = cd._resolve_pin(index, profile[0], profile[1], "site_presentation")
    return path, record


def _pres(profile):
    return cd._presentation(_site_record(profile)[1], ROOT)


def _refusal(fn, needles, label, problems):
    try:
        fn()
    except (cd.art.AuthoringRuntimeError, coi.InterpretationError) as exc:
        text = " ".join(str(exc).split())
        problems.expect(any(n in text for n in needles),
                        "%s refused, but not for %r: %s" % (label, needles, text[:400]))
        return text
    problems.append("%s was NOT refused" % label)
    return ""


# =====================================================================================================
# plans
# =====================================================================================================
def notes_plan(profile, *, sources="all_states", target="out/presentation-draft"):
    """The synthetic clean notes plan, pinning `profile` (None: the standing default), with sources in every access
    and licence state the student wording must tell apart."""
    plan = _load_yaml(os.path.join(FIX, "plan.clean.yml"))
    plan.pop("production_scope", None)
    plan["target_root"] = target
    if profile is None:
        plan.pop("site_presentation", None)
        plan.pop("instructional_baseline", None)
    else:
        plan["site_presentation"] = {"profile": profile[0], "version": profile[1], "resolution": "plan_override"}
    if sources == "all_states":
        posture = plan["source_posture"]
        posture["open_sources"][1]["access_status"] = "open_verified"
        posture["open_sources"][1]["license"]["status"] = "declared"
        posture["open_sources"].append({
            "source_id": "synthetic-open-dataset", "title": "A synthetic open dataset",
            "author_or_org": "A synthetic data collective", "role": "dataset", "access_status": "open_unverified",
            "url": "https://example.org/synthetic-open-dataset", "license": {"label": "CC0 1.0", "status": "unverified"}})
        posture["open_sources"].append({
            "source_id": "synthetic-local-reading", "title": "A synthetic course reading",
            "author_or_org": "A synthetic author", "role": "supplemental_reading", "access_status": "local_only",
            "license": {"label": "Used with permission", "status": "declared"}})
    return plan


def lab_plan(shape, profile, target="out/presentation-labs"):
    plan = _load_yaml(os.path.join(LAB_FIX, "plan.%s.yml" % shape))
    plan["target_root"] = target
    plan["site_presentation"] = {"profile": profile[0], "version": profile[1], "resolution": "plan_override"}
    return plan


def resolve(plan, input_root=None):
    input_root = input_root or (LAB_FIX if cd.labs.FAMILY_ID in plan else FIX)
    return cd.resolve_plan(plan, input_root, root=ROOT)


# the expected student wording of each source of notes_plan(..., sources="all_states"), in order
EXPECTED_SOURCE_STATUS = [
    "Openly available (access checked); licence CC BY-SA 4.0, confirmed.",
    "Openly available (access checked); licence stated as CC BY-SA 4.0, not yet confirmed.",
    "Availability not yet checked; licence not yet confirmed.",
    "Provided locally with the course; licence stated as Used with permission, not yet confirmed.",
]


# =====================================================================================================
# composition, exactly as _stage_draft composes (the regression tool's replica, checkout's own kernel)
# =====================================================================================================
def compose(resolved):
    """{relative path: text} for every shell page and the emitted _quarto.yml text of one resolved plan, composed by
    the checkout's kernel in _stage_draft's order, plus the approval summary under "approval_summary"."""
    site = resolved["site_presentation"]
    _path, record = _site_record((site["profile"], site["version"]))
    pres = cd._presentation(record, ROOT)
    identity = None
    if (resolved.get("presentation_identity") or {}).get("profile"):
        block = resolved["presentation_identity"]
        _ip, irecord, _is = cd._resolve_pin(cd._profile_index(ROOT), block["profile"], block.get("version"),
                                            "presentation_identity")
        identity = cd._identity(irecord, ROOT)
    families = [str((f or {}).get("family_id")) for f in resolved.get("artifact_families") or []]
    has_labs = labs.plan_has_labs(resolved)
    if has_labs:
        unit_pages = labs.notes_unit_pages(resolved)
        bundle = _load_yaml(os.path.join(LAB_FIX, "bundle.%s.clean.yml"
                                         % ("lab_led" if not labs.notes_units(resolved) else "mixed")))
        config = cd._quarto_config(resolved, pres, families, unit_pages, identity=identity,
                                   family_pages={"labs": labs.nav_pages(resolved, pres)},
                                   downloads=bool(bundle.get("downloads")))
    else:
        unit_pages = [("notes/%s.qmd" % (u or {}).get("unit_id"), str((u or {}).get("title")))
                      for u in resolved.get("units") or []]
        config = cd._quarto_config(resolved, pres, families, unit_pages, identity=identity)
    out = {}
    with tempfile.TemporaryDirectory(dir=_scratch_dir("pr-cfg-")) as tmp:
        path = os.path.join(tmp, "_quarto.yml")
        cd.art.dump_yaml(config, cd.Path(path))
        with open(path, "rb") as fh:
            out["_quarto.yml"] = fh.read().decode("utf-8")  # the written bytes, no newline translation
    out["_config"] = config
    out["index.qmd"] = cd._landing_page(resolved, pres, labs.start_pages(resolved) if has_labs else unit_pages,
                                        identity=identity)
    # an earlier kernel's syllabus composer takes no presentation (the negative control runs this against one)
    out["syllabus.qmd"] = (cd._syllabus_page(resolved, pres) if "pres" in inspect.signature(cd._syllabus_page).parameters
                           else cd._syllabus_page(resolved))
    if (pres.get("schedule_page") or {}).get("enabled"):
        out["schedule.qmd"] = labs.schedule_page(resolved, pres) if has_labs else cd._schedule_page(resolved, pres)
    if (pres.get("resources_page") or {}).get("enabled"):
        out[cd._resources_route(pres)] = cd._resources_page(resolved, pres)
    if not has_labs:
        out["notes/index.qmd"] = cd._notes_index(resolved)
    else:
        if unit_pages:
            out["notes/index.qmd"] = labs.notes_index_page(resolved)
        out[labs.LABS_INDEX] = labs.labs_index_page(resolved)
    out["approval_summary"] = cd.approval_summary_text(resolved)
    return out


def _reference_leaks(text, facts, content=False):
    """Every term-bearing value of the synthetic plans (Fall 2099, 2099-08-24 to 2099-12-11, the meeting patterns)
    that appears in one student-visible text. A student DOWNLOAD is data (`content`): the kernel does not read it, and
    a year inside it (the lab-led fixture's bibliography cites works of 2099) is content, not the term's year, so only
    the term, its dates and the meeting pattern are sought there."""
    found = []
    candidates = ["Fall 2099", "August 24", "December 11", "Aug 24", "Dec 11",
                  str(facts.get("meeting_pattern") or "")] + ([] if content else ["2099"])
    for needle in [c for c in candidates if c]:
        if needle.casefold() in text.casefold():
            found.append(needle)
    if ISO_DATE_RX.search(text):
        found.append("an ISO date %r" % ISO_DATE_RX.search(text).group(0))
    for token in ("In person", "in person", "in_person"):
        if token in text:
            found.append(token)
    return found


def _visible(text):
    """One student-visible text as a student reads it: a rendered page without its scripts, styles and comments, with
    the entities and typographic apostrophes a renderer writes put back, and whitespace collapsed."""
    text = re.sub(r"(?is)<script\b.*?</script>|<style\b.*?</style>|<!--.*?-->", " ", str(text or ""))
    return " ".join(html.unescape(text).replace("’", "'").split())


def _workloads(resolved):
    """Each lab's recorded workload: the lab's own time on task, which the labs overview prints as the plan records
    it (for example "about 75 minutes in the studio session"). It is not a section's meeting length."""
    return [" ".join(str((lab or {}).get("workload") or "").split()).rstrip(".")
            for lab in ((resolved.get(labs.FAMILY_ID) or {}).get("labs") or []) if (lab or {}).get("workload")]


def _meeting_leaks(text, resolved):
    """Every meeting detail of one section that one student-visible text carries: the plan's meeting pattern or contact
    pattern, a weekday, a clock time, or a count or length of meetings. The labs' recorded workloads are taken out
    before the count-and-length scan only; the pattern, weekday and clock scans read them too."""
    visible = _visible(text)
    found = []
    for label, value in (("the meeting pattern", (resolved.get("syllabus_facts") or {}).get("meeting_pattern")),
                         ("the contact pattern", (resolved.get("course") or {}).get("contact_pattern"))):
        needle = " ".join(str(value or "").split()).rstrip(" .")
        if needle and needle.casefold() in visible.casefold():
            found.append("%s %r" % (label, needle))
    for label, rx in (("a weekday", WEEKDAY_RX), ("a clock time", CLOCK_RX)):
        hit = rx.search(visible)
        if hit:
            found.append("%s %r" % (label, hit.group(0)))
    rest = visible
    for workload in _workloads(resolved):
        rest = rest.replace(workload, " ")
    for rx in (MEETING_LENGTH_RX, MEETING_COUNT_RX):
        hit = rx.search(rest)
        if hit:
            found.append("a meeting count or length %r" % hit.group(0))
    return found


def _pointer(profile):
    """An offering presentation's own sentence saying where a student's section's meeting days and times are, as its
    record declares it ("" when it declares none, which every check below treats as absent, never as present)."""
    return " ".join(str(_declared_wording(_site_record(profile)[1]).get("section_meetings") or "").split())


def _has(needle, text):
    """A non-empty needle inside one text as a student reads it; an empty needle is never found."""
    return bool(needle) and needle in _visible(text)


def _rail_depth(text):
    """The contents-rail setting a rendered page carries (its TOC's data-toc-expanded, which Quarto's page script
    reads at load), "unset" when the rail carries none, or None for a page with no rail."""
    tag = TOC_EXPANDED_RX.search(str(text or ""))
    if not tag:
        return None
    depth = re.search(r'data-toc-expanded="([^"]*)"', tag.group(0))
    return depth.group(1) if depth else "unset"


def _css_rules(rel, root=None):
    """A stylesheet's rules: its text after the first comment that opens it (its header). None when the file does not
    open with a comment, which every check below treats as a failure, never as equal rules."""
    with open(os.path.join(root or ROOT, *rel.split("/")), "rb") as fh:
        text = fh.read().decode("utf-8")
    if not text.startswith("/*") or "*/" not in text:
        return None
    return text[text.index("*/") + 2:]


def _neutral_css_problems(profile, record, precord):
    """The neutral v1.0 stylesheet rule: a neutral successor pins course_family_sections_quiet_math_v2.css by its raw
    digest, its predecessor pins the original course_family_sections_quiet_math.css, and the two stylesheets' rules
    (all but the leading header comment) are byte for byte equal, so the v2 file changes no rule."""
    found = []
    css = (record.get("site_presentation") or {}).get("css_asset") or {}
    pcss = (precord.get("site_presentation") or {}).get("css_asset") or {}
    if css.get("path") != NEUTRAL_CSS or css.get("sha256") != _sha(os.path.join(ROOT, *NEUTRAL_CSS.split("/"))):
        found.append("%s does not pin %s by its digest: %s" % (profile[0], NEUTRAL_CSS, css))
    if pcss.get("path") != LINEAGE_CSS:
        found.append("the predecessor of %s no longer pins %s" % (profile[0], LINEAGE_CSS))
    if {k: v for k, v in css.items() if k not in ("path", "sha256")} != \
            {k: v for k, v in pcss.items() if k not in ("path", "sha256")}:
        found.append("%s stages its stylesheet differently from its predecessor" % profile[0])
    new_rules, old_rules = _css_rules(NEUTRAL_CSS), _css_rules(LINEAGE_CSS)
    if new_rules is None or old_rules is None or new_rules != old_rules:
        found.append("the rules of %s differ from those of %s once the leading comment is removed"
                     % (NEUTRAL_CSS, LINEAGE_CSS))
    return found


# =====================================================================================================
# PR01 — the records stand
# =====================================================================================================
def pr01():
    p = Problems()
    selector = _load_yaml(os.path.join(ROOT, *cd.DEFAULT_SELECTOR.split("/")))
    selector_text = yaml.safe_dump(selector)
    decisions = []
    for dirpath, _dirs, files in os.walk(os.path.join(ROOT, "decisions")):
        for name in files:
            if name.endswith(".yml"):
                with io.open(os.path.join(dirpath, name), encoding="utf-8") as fh:
                    decisions.append((name, fh.read()))
    defaults, _conditions, _ref, _sha256 = cd._standing_defaults(ROOT)
    p.expect((defaults["site_presentation"]["profile"], str(defaults["site_presentation"]["version"])) == STANDING_V2,
             "the standing site presentation is not %s %s" % STANDING_V2)
    for profile, (kind, predecessor) in SUCCESSORS.items():
        neutral = profile in NEUTRAL_SUCCESSORS
        path, record = _site_record(profile)
        pres = record.get("site_presentation") or {}
        p.expect(_declared_wording(record).get("presentation") == kind,
                 "%s does not declare %s wording" % (profile[0], kind))
        if p.expect(hasattr(cd, "_student_wording"), "the kernel cannot read %s's student wording" % profile[0]):
            wording = cd._student_wording(pres)
            p.expect(wording and wording["presentation"] == kind,
                     "the kernel does not read %s as %s wording" % (profile[0], kind))
        p.expect(record.get("lifecycle") == "active" and record.get("validation_scope") == "synthetic_fixture_only",
                 "%s is not active with synthetic-only validation" % profile[0])
        p.expect("selection_decision_ref" not in record and "selected_by_decision" not in record,
                 "%s names an epoch" % profile[0])
        succeeds = record.get("succeeds") or {}
        p.expect((succeeds.get("profile"), str(succeeds.get("version"))) == predecessor,
                 "%s does not succeed %s %s" % (profile[0], predecessor[0], predecessor[1]))
        _ppath, precord = _site_record(predecessor)
        if neutral:
            # a neutral v1.0 successor re-issues a worded presentation: its predecessor keeps the same wording kind
            p.expect(precord.get("lifecycle") == "active" and _declared_wording(precord).get("presentation") == kind,
                     "the predecessor %s is not active with %s wording" % (predecessor[0], kind))
            for problem in _neutral_css_problems(profile, record, precord):
                p.append(problem)
        else:
            p.expect(precord.get("lifecycle") == "active" and "student_wording" not in (precord.get("site_presentation")
                                                                                           or {}),
                     "the predecessor %s is not active and wording-free" % predecessor[0])
            p.expect(pres.get("css_asset") == (precord.get("site_presentation") or {}).get("css_asset"),
                     "%s does not pin its predecessor's stylesheet unchanged" % profile[0])
        p.expect(profile[0] not in selector_text, "the selector names %s" % profile[0])
        for name, text in decisions:
            p.expect(profile[0] not in text, "the decision record %s names %s" % (name, profile[0]))
    for name, (profile, predecessor, _key) in CONFIGS.items():
        rel = "starting_configurations/" + name
        record, problems = cfg_check.configuration_problems(ROOT, rel)
        p.expect(record is not None and not problems, "%s: %s" % (rel, problems[:2]))
        if record is None:
            continue
        p.expect(record.get("standing") is False and record.get("chosen") == "per_course",
                 "%s is not chosen per course and never standing" % name)
        site = (record.get("settings") or {}).get("site_presentation") or {}
        p.expect((site.get("profile"), str(site.get("version"))) == profile,
                 "%s pins %s, not %s %s" % (name, site, profile[0], profile[1]))
        if predecessor:
            pred_rel = "starting_configurations/" + predecessor
            p.expect(record.get("supersedes") == {"path": pred_rel,
                                                  "sha256": _sha(os.path.join(ROOT, *pred_rel.split("/")))},
                     "%s does not supersede %s by its digest" % (name, predecessor))
            old = _load_yaml(os.path.join(ROOT, *pred_rel.split("/")))
            old_site = (old.get("settings") or {}).get("site_presentation") or {}
            p.expect((old_site.get("profile"), str(old_site.get("version"))) == SUCCESSORS[profile][1],
                     "the predecessor %s no longer pins %s %s" % ((predecessor,) + SUCCESSORS[profile][1]))
            p.expect({k: v for k, v in (record.get("settings") or {}).items() if k != "site_presentation"}
                     == {k: v for k, v in (old.get("settings") or {}).items() if k != "site_presentation"},
                     "%s changes more than its predecessor's site presentation" % name)
            if profile in NEUTRAL_SUCCESSORS:
                # a neutral v1.0 configuration changes nothing at the top level but its version, its settings' site
                # presentation, its supersedes link and its provenance, which cites the 2026-12-12 epoch
                allowed = ("version", "settings", "supersedes", "provenance")
                p.expect({k: v for k, v in record.items() if k not in allowed}
                         == {k: v for k, v in old.items() if k not in allowed},
                         "%s changes more than the neutral successor's permitted fields" % name)
                p.expect(CURRENT_EPOCH in " ".join(str((record.get("provenance") or {}).get("doctrine_source")).split()),
                         "%s does not cite %s" % (name, CURRENT_EPOCH))
        else:
            p.expect(record.get("supersedes") is None, "the variant %s supersedes something" % name)
    # corrective 001: an offering words no section's meetings and says where a student's own section's are; the
    # neutral v1.0 offerings point to the course's learning management system and name no product
    for profile in (OFFERING, LABS_OFFERING, OFFERING_V2, LABS_OFFERING_V2):
        _path, record = _site_record(profile)
        wording = _declared_wording(record)
        pointer = _pointer(profile)
        if profile in NEUTRAL_SUCCESSORS:
            p.expect(pointer == NEUTRAL_POINTER, "%s does not declare the neutral pointer sentence %r: %r"
                     % (profile[0], NEUTRAL_POINTER, pointer))
        else:
            p.expect(all(w in pointer for w in ("section", "meeting days and times", "syllabus", "Blackboard")),
                     "%s declares no sentence pointing students to their section's syllabus and Blackboard for its "
                     "meeting days and times: %r" % (profile[0], pointer))
        for mode, entry in sorted((wording.get("delivery_modes") or {}).items()):
            sentence = (entry or {}).get("sentence")
            p.expect("{" not in str(sentence), "%s words the delivery mode %s with a slot: %r"
                     % (profile[0], mode, sentence))
        for key in ("course_runs", "schedule_lead"):
            p.expect("{section_meetings}" in str(wording.get(key)),
                     "%s's %s does not carry the pointer sentence" % (profile[0], key))
        hero = ((record.get("site_presentation") or {}).get("landing") or {}).get("hero") or {}
        p.expect("meeting_pattern" not in [str(k) for k in hero.get("fact_row") or []],
                 "%s's fact row names the meeting pattern" % profile[0])
    # the neutral v1.0 successors (2026-12-12): each carries the neutral family label, names no product and no earlier
    # family label anywhere in its bytes, names the record it succeeds by path and raw digest, and the standing one
    # names the 2026-12-12 epoch back
    for profile, predecessor in NEUTRAL_SUCCESSORS.items():
        path, record = _site_record(profile)
        ppath, precord = _site_record(predecessor)
        with io.open(path, encoding="utf-8") as fh:
            text = fh.read()
        for needle in ("Blackboard", OLD_FAMILY_LABEL):
            p.expect(needle not in text, "the neutral successor %s carries %r" % (profile[0], needle))
        # the title and style label open with the family label, a variant's qualifier after it ("..., with labs")
        p.expect(str(record.get("title")).startswith(NEUTRAL_FAMILY_LABEL + " ")
                 or str(record.get("title")).startswith(NEUTRAL_FAMILY_LABEL + ",")
                 and str(((record.get("site_presentation") or {}).get("style_reference") or {}).get("label"))
                 .startswith(NEUTRAL_FAMILY_LABEL), "%s does not carry the family label %r in its title and style "
                 "label" % (profile[0], NEUTRAL_FAMILY_LABEL))
        succeeds = record.get("succeeds") or {}
        prel = os.path.relpath(ppath, ROOT).replace(os.sep, "/")
        p.expect((succeeds.get("profile"), str(succeeds.get("version"))) == predecessor
                 and succeeds.get("record") == prel and succeeds.get("sha256") == _sha(ppath),
                 "%s does not name %s %s by path and raw digest" % ((profile[0],) + predecessor))
        p.expect(record.get("lifecycle") == "active", "%s is not active" % profile[0])
        if profile == STANDING_V2:
            p.expect(record.get("selection_decision_ref") == CURRENT_EPOCH
                     and record.get("selected_by_decision") == "course_draft_default_epoch_2026_12_12",
                     "%s does not name the 2026-12-12 epoch back" % profile[0])
            p.expect(precord.get("selection_decision_ref") == PRIOR_EPOCH,
                     "the predecessor %s no longer names the 2026-09-10 epoch" % predecessor[0])
            for problem in _neutral_css_problems(profile, record, precord):
                p.append(problem)
    # corrective 001: the four new presentations and their four neutral successors, and no other, declare the
    # contents-rail setting two levels deep
    new_files = set()
    for profile in SUCCESSORS:
        path, record = _site_record(profile)
        new_files.add(os.path.basename(path))
        page_options = (record.get("site_presentation") or {}).get("page_options") or {}
        p.expect(page_options.get("toc_expand") == 2,
                 "%s does not declare the contents-rail setting two levels deep: toc_expand %r"
                 % (profile[0], page_options.get("toc_expand")))
    for name in sorted(os.listdir(os.path.join(ROOT, "template_profiles"))):
        if name.endswith(".yml") and name not in new_files:
            other = _load_yaml(os.path.join(ROOT, "template_profiles", name))
            options = ((other or {}).get("site_presentation") or {}).get("page_options") or {} \
                if isinstance(other, dict) else {}
            p.expect("toc_expand" not in options, "the existing presentation %s declares toc_expand" % name)
    p.done()


# =====================================================================================================
# PR02 — the student-wording grammar
# =====================================================================================================
def pr02():
    p = Problems()
    _kernel_has("_student_wording")
    offering = _pres(OFFERING)
    reference = _pres(REFERENCE)

    def degraded(base, mutate):
        pres = copy.deepcopy(base)
        mutate(pres)
        return pres

    def w(pres):
        return pres["student_wording"]

    cases = [
        ("an unknown presentation", offering, lambda s: w(s).update(presentation="current"), "is not one of"),
        ("an unknown key", offering, lambda s: w(s).update(tagline="x"), "does not admit"),
        ("a missing key", offering, lambda s: w(s).pop("schedule_lead"), "declares no schedule_lead"),
        ("a missing slot", offering, lambda s: w(s).update(course_runs="{course} runs in {term}. {delivery} {units}."),
         "takes exactly"),
        ("an extra slot", offering, lambda s: w(s).update(schedule_lead="{term} runs from {dates} in {room}."),
         "takes exactly"),
        ("a stray brace", reference, lambda s: w(s).update(schedule_lead="The units {in order."), "brace"),
        ("a delivery mode without its sentence", offering,
         lambda s: w(s)["delivery_modes"].update(in_person={"label": "In person"}), "exactly {label, sentence}"),
        # corrective 001: one course site can serve several sections, so an offering prints no section's meetings
        ("a delivery sentence carrying the meeting pattern", offering,
         lambda s: w(s)["delivery_modes"]["in_person"].update(sentence="Classes meet in person: {meeting_pattern}."),
         "takes exactly []"),
        ("an offering without its pointer sentence", offering, lambda s: w(s).pop("section_meetings", None),
         "declares no section_meetings"),
        ("a landing line without the pointer", offering,
         lambda s: w(s).update(course_runs="{course} runs in {term}, from {dates}. {delivery} It is organized in "
                                           "{units}."), "takes exactly"),
        ("a schedule line without the pointer", offering, lambda s: w(s).update(schedule_lead="{term} runs from "
                                                                                              "{dates}."),
         "takes exactly"),
        ("an offering fact row with the meeting pattern", offering,
         lambda s: s["landing"]["hero"].update(fact_row=["credits", "delivery_mode", "term", "meeting_pattern"]),
         "landing fact 'meeting_pattern', which carries one section's meeting days"),
        ("an offering landing source with the syllabus facts", offering,
         lambda s: s["landing"]["sections"].append({"section": "x", "heading": "X", "source": "syllabus_facts"}),
         "landing source 'syllabus_facts', which carries one section's meeting days"),
        ("an offering sentence naming a weekday", offering,
         lambda s: w(s)["delivery_modes"]["in_person"].update(sentence="Classes meet in person on Mondays."),
         "names a weekday"),
        ("an offering pointer naming a clock time", offering,
         lambda s: w(s).update(section_meetings="Every section meets at 9:00; its syllabus and Blackboard say where."),
         "names a clock time"),
        ("an offering sentence naming a meeting length", offering,
         lambda s: w(s)["delivery_modes"]["hybrid"].update(sentence="Classes meet for 75 minutes, partly in person "
                                                                    "and partly online."),
         "names a meeting count or length"),
        ("an offering sentence naming a meeting count", offering,
         lambda s: w(s)["delivery_modes"]["in_person"].update(sentence="Classes meet in person twice a week."),
         "names a meeting count or length"),
        ("a stated licence called confirmed", offering,
         lambda s: w(s)["source_status"]["licence"].update(declared="licence {label}, confirmed"),
         "would call a stated licence confirmed"),
        ("a source status missing a state", offering,
         lambda s: w(s)["source_status"]["access"].pop("local_only"), "does not word exactly"),
        ("governance wording", reference,
         lambda s: w(s).update(statement="This reference was drafted under approval; its approval receipt says so."),
         "receipt terminology"),
        ("private wording", reference,
         lambda s: w(s).update(statement="This reference lists every due date for the course, and the answer key is "
                                         "in the LMS."), "private/graded"),
        ("a reference fact row with the term", reference,
         lambda s: s["landing"]["hero"].update(fact_row=["credits", "term"]), "landing fact 'term'"),
        ("a reference landing source with the syllabus facts", reference,
         lambda s: s["landing"]["sections"].append({"section": "x", "heading": "X", "source": "syllabus_facts"}),
         "landing source 'syllabus_facts'"),
        ("a reference footer with the year", reference,
         lambda s: s["footer"].update(left_template_no_identity="© {year} {course}"), "prints the calendar year"),
        ("an offering naming a reference source", offering,
         lambda s: s["landing"]["sections"].append({"section": "x", "heading": "X", "source": "reference_statement"}),
         "reference-only landing source"),
    ]
    for label, base, mutate, needle in cases:
        pres = degraded(base, mutate)
        _refusal(lambda pres=pres: cd._student_wording(pres), [needle], label, p)
    p.expect(cd._student_wording({"landing": {}}) is None, "a presentation without wording was not read as none")
    p.done()


# =====================================================================================================
# PR03 — resolution under the offering wording
# =====================================================================================================
def pr03():
    p = Problems()
    pointer = _pointer(OFFERING)
    for mode, label in (("in_person", "In person"), ("hybrid", "Hybrid"),
                        ("online_synchronous", "Online, live sessions"),
                        ("online_asynchronous", "Online, self-paced")):
        plan = notes_plan(OFFERING)
        plan["course"]["delivery_mode"] = mode
        resolved = resolve(plan)
        p.expect(bool(pointer) and resolved["site_presentation"].get("student_wording")
                 == {"presentation": "offering", "section_meetings": pointer},
                 "%s: the offering presentation was not lifted with its pointer sentence: %s"
                 % (mode, resolved["site_presentation"].get("student_wording")))
        pages = compose(resolved)
        p.expect("3 credits · %s · Fall 2099" % label in pages["index.qmd"],
                 "%s: the fact row does not read '%s'" % (mode, label))
        p.expect(cd.plan_digest(resolve(resolved)) == cd.plan_digest(resolved), "%s: re-resolution drifted" % mode)
    for value, label in (("blended_learning", "an unworded stored value"), ("in person", "free text")):
        plan = notes_plan(OFFERING)
        plan["course"]["delivery_mode"] = value
        _refusal(lambda plan=plan: resolve(plan), ["has no student wording in this presentation"], label, p)
    plan = notes_plan(OFFERING)
    plan["syllabus_facts"]["calendar"]["end_date"] = "2099-02-30"
    _refusal(lambda: resolve(plan), ["is not a real calendar date"], "an impossible date", p)
    plan = notes_plan(OFFERING)
    plan["syllabus_facts"]["calendar"].update(start_date="2099-12-11", end_date="2099-08-24")
    _refusal(lambda: resolve(plan), ["ends (2099-08-24) before it starts"], "a calendar ending before it starts", p)
    plan = notes_plan(STANDING)
    plan["site_presentation"]["student_wording"] = {"presentation": "reference", "statement": "x"}
    _refusal(lambda: resolve(plan), ["declares none"], "stray wording on the standing presentation", p)
    summary = compose(resolve(notes_plan(OFFERING)))["approval_summary"]
    p.expect("- Presentation: the current offering." in summary, "the summary does not name the offering")
    p.expect("Presented as the current offering" in summary, "the site-presentation section does not name it")
    p.expect("access checked as openly available; licence stated as CC BY-SA 4.0, not yet confirmed" in summary,
             "the summary does not state a stated licence behind checked access")
    p.expect("availability and licence not yet" not in summary, "the summary conflates access and licence")
    p.expect(summary.count("?") >= 1 and summary.rstrip().endswith(cd.APPROVAL_QUESTION),
             "the summary does not end on the one question")
    # corrective 001: the summary says truthfully what students see, quotes the pointer, and keeps Matt's record
    p.expect("but no meeting days, times, or number or length of meetings" in summary
             and "no meeting days, times, or number or length of meetings appear anywhere" in summary,
             "the summary does not say that students see no meeting days, times or meetings")
    p.expect(bool(pointer) and ("the site says: \"%s\"" % pointer) in summary,
             "the summary does not quote the pointer sentence")
    p.expect("and the meeting pattern" not in summary, "the summary still says students see the meeting pattern")
    p.expect("- Meeting pattern: Monday/Wednesday/Friday, 50 minutes." in summary
             and "meeting as three 50-minute lectures per week" in summary,
             "the private summary no longer keeps the meeting and contact patterns")

    def refused(label, needles, mutate, shape=None):
        plan = lab_plan(shape, LABS_OFFERING) if shape else notes_plan(OFFERING)
        mutate(plan)
        _refusal(lambda: resolve(plan), needles, label, p)

    refused("the meeting pattern in the constraints", ["constraints names the meeting pattern"],
            lambda pl: pl.update(constraints=pl["constraints"] + " Classes: Monday/Wednesday/Friday, 50 minutes."))
    refused("the contact pattern in the audience", ["audience names the contact pattern"],
            lambda pl: pl.update(audience=pl["audience"] + "; three 50-minute lectures per week"))
    refused("a weekday in the purpose", ["course_intent names a weekday"],
            lambda pl: pl.update(course_intent=pl["course_intent"] + " Office hours run on Tuesdays."))
    refused("a weekday abbreviation in the constraints", ["constraints names a weekday"],
            lambda pl: pl.update(constraints=pl["constraints"] + " Quizzes on Fri."))
    refused("a clock time in the constraints", ["constraints names a clock time"],
            lambda pl: pl.update(constraints=pl["constraints"] + " Sessions start at 10:30."))
    refused("the meeting pattern in a unit topic", ["unit unit-01 topic names the meeting pattern"],
            lambda pl: pl["units"][0]["topics"].append("Monday/Wednesday/Friday, 50 minutes"))
    refused("a weekday in a lab workload", ["lab unit-01 workload names a weekday"],
            lambda pl: pl["instructional_labs"]["labs"][0].update(workload="about 75 minutes in Tuesday's studio"),
            shape="lab_led")
    plan = notes_plan(OFFERING)
    plan["units"][0]["topics"].append("Monday effects in retail data, and the 10:30 rush")
    try:
        resolve(plan)
    except cd.art.AuthoringRuntimeError as exc:
        p.append("content citing a day and a time was refused: %s" % " ".join(str(exc).split())[:300])
    p.done()


# =====================================================================================================
# PR04 — resolution under the reference wording
# =====================================================================================================
def pr04():
    p = Problems()
    resolved = resolve(notes_plan(REFERENCE))
    lifted = resolved["site_presentation"].get("student_wording") or {}
    statement = " ".join(str(_pres(REFERENCE)["student_wording"]["statement"]).split())
    p.expect(lifted == {"presentation": "reference", "statement": statement},
             "the reference presentation was not lifted with its statement: %s" % lifted)
    p.expect(resolved["syllabus_facts"]["term"] == "Fall 2099"
             and resolved["syllabus_facts"]["calendar"]["start_date"] == "2099-08-24",
             "the plan no longer carries its term and dates")
    summary = compose(resolved)["approval_summary"]
    p.expect("- Presentation: a course reference, not a current offering." in summary and statement in summary,
             "the summary does not name the reference and quote its statement")
    p.expect("2 units, Fall 2099, running 2099-08-24 to 2099-12-11." in summary,
             "the summary no longer shows the plan's own term and dates")
    p.expect("Presented as a course reference rather than a current offering" in summary,
             "the site-presentation section does not name the reference")

    def leak(label, needles, mutate, shape=None):
        plan = lab_plan(shape, LABS_REFERENCE) if shape else notes_plan(REFERENCE)
        mutate(plan)
        _refusal(lambda: resolve(plan), needles, label, p)

    course_level = [
        ("the term in the constraints", ["constraints names the term 'Fall 2099'"],
         lambda pl: pl.update(constraints=pl["constraints"] + " Offered in Fall 2099.")),
        ("an ISO term date in the purpose", ["course_intent names the term date 2099-08-24"],
         lambda pl: pl.update(course_intent=pl["course_intent"] + " Classes begin 2099-08-24.")),
        ("a written term date in the audience", ["audience names the term date 2099-12-11"],
         lambda pl: pl.update(audience=pl["audience"] + "; the last class is December 11")),
        ("the meeting pattern in the constraints", ["the meeting pattern"],
         lambda pl: pl.update(constraints=pl["constraints"] + " Monday/Wednesday/Friday, 50 minutes.")),
        ("the calendar year in the title", ["the calendar year 2099"],
         lambda pl: pl["course"].update(title="Foundations of Statistical Reasoning 2099")),
        ("a weekday in the constraints", ["a weekday"],
         lambda pl: pl.update(constraints=pl["constraints"] + " Office hours run on Tuesdays.")),
        ("a weekday abbreviation in the purpose", ["a weekday"],
         lambda pl: pl.update(course_intent=pl["course_intent"] + " Labs meet Thu.")),
        ("a clock time in the constraints", ["a clock time"],
         lambda pl: pl.update(constraints=pl["constraints"] + " Sessions start at 10:30.")),
    ]
    for label, needles, mutate in course_level:
        leak(label, needles, mutate)
    content = [
        ("the term in an outcome", ["outcome OUT_01 names the term 'Fall 2099'"],
         lambda pl: pl["outcomes"][0].update(outcome="By Fall 2099, describe variability in a dataset.")),
        ("a term date in a topic", ["unit unit-01 topic names the term date 2099-08-24"],
         lambda pl: pl["units"][0]["topics"].append("the first class on August 24")),
        ("the meeting pattern in a source title", ["open source openintro-style-text title names the meeting"],
         lambda pl: pl["source_posture"]["open_sources"][0].update(
             title="Readings for Monday/Wednesday/Friday, 50 minutes")),
    ]
    for label, needles, mutate in content:
        leak(label, needles, mutate)
    leak("a weekday in a lab workload", ["lab unit-01 workload names a weekday"],
         lambda pl: pl["instructional_labs"]["labs"][0].update(workload="about 75 minutes in Tuesday's studio"),
         shape="lab_led")
    plan = notes_plan(REFERENCE)
    plan["units"][0]["topics"].append("the 2099 census and Monday effects at 10:30")
    try:
        resolve(plan)
    except cd.art.AuthoringRuntimeError as exc:
        p.append("content citing a year, a day and a time was refused: %s" % " ".join(str(exc).split())[:300])
    p.done()


# =====================================================================================================
# PR05 — composition of every shell and the configuration under all four presentations
# =====================================================================================================
def _student_texts(pages):
    return {k: v for k, v in pages.items() if not k.startswith("_") and k != "approval_summary"} \
        | {"_quarto.yml": pages["_quarto.yml"]}


def _rail_checks(pages, p, where):
    """Corrective 001: the emitted configuration carries the contents-rail setting (toc-expand 2)."""
    p.expect((pages["_config"].get("format") or {}).get("html", {}).get("toc-expand") == 2
             and "toc-expand: 2" in pages["_quarto.yml"],
             "%s the emitted configuration does not carry the contents-rail setting (toc-expand 2)" % where)


def _offering_checks(pages, resolved, p, where, profile):
    pointer = _pointer(profile)
    p.expect(bool(pointer), "%s the presentation declares no sentence saying where a section's meetings are" % where)
    for rel, text in _student_texts(pages).items():
        raw = RAW_VALUE_RX.search(text)
        p.expect(not raw, "%s %s shows the stored value %r" % (where, rel, raw.group(0) if raw else ""))
        iso = ISO_DATE_RX.search(text)
        p.expect(not iso, "%s %s shows an ISO date %r" % (where, rel, iso.group(0) if iso else ""))
        leaks = _meeting_leaks(text, resolved)
        p.expect(not leaks, "%s %s names one section's meetings: %s" % (where, rel, leaks))
    title = resolved["course"]["title"]
    p.expect(_has("%s runs in Fall 2099, from August 24 to December 11, 2099. Classes meet in person. %s It is "
                  "organized in %d unit" % (title, pointer, len(resolved["units"])), pages["index.qmd"])
             if pointer else False, "%s the landing's 'How the course runs' is not the worded sentence" % where)
    p.expect("3 credits · In person · Fall 2099" in pages["index.qmd"], "%s the fact row is not worded" % where)
    p.expect(_has("Fall 2099 runs from August 24 to December 11, 2099. %s" % pointer, pages["schedule.qmd"])
             if pointer else False, "%s the schedule's term line is not worded with the pointer" % where)
    p.expect("\n%s (%s) — 3 credits.\n" % (title, resolved["course"]["course_id"]) in pages["syllabus.qmd"],
             "%s the syllabus summary's course identity names more than the credits" % where)
    p.expect(_has(pointer, pages["syllabus.qmd"]),
             "%s the syllabus summary does not say where a section's meeting days and times are" % where)
    p.expect("© 2099 %s" % title in pages["_quarto.yml"], "%s the offering footer lost its year" % where)
    _rail_checks(pages, p, where)
    for rel in ("syllabus.qmd", "resources/index.qmd"):
        p.expect("availability and licence not yet confirmed" not in pages[rel],
                 "%s %s still conflates access and licence" % (where, rel))


def _reference_checks(pages, resolved, p, where, profile=REFERENCE):
    statement = " ".join(str(_pres(profile)["student_wording"]["statement"]).split())
    for rel, text in _student_texts(pages).items():
        leaks = _reference_leaks(text, resolved["syllabus_facts"])
        p.expect(not leaks, "%s %s shows %s" % (where, rel, leaks))
        raw = RAW_VALUE_RX.search(text)
        p.expect(not raw, "%s %s shows the stored value %r" % (where, rel, raw.group(0) if raw else ""))
    p.expect(statement in pages["index.qmd"] and statement in pages["syllabus.qmd"],
             "%s the statement is not on the landing and in the syllabus summary" % where)
    p.expect("## How the course runs" not in pages["index.qmd"] and "## How the course is organized"
             in pages["index.qmd"], "%s the landing still runs the offering section" % where)
    p.expect("This reference follows no term calendar, so it gives no dates." in pages["schedule.qmd"],
             "%s the schedule lead is not the reference's" % where)
    footer = pages["_config"]["website"]["page-footer"]
    p.expect(footer.get("left") == resolved["course"]["title"]
             and str(footer.get("right", "")).startswith("Draft course reference ·"),
             "%s the footer is not the reference's: %s" % (where, footer))
    _rail_checks(pages, p, where)


def pr05():
    p = Problems()
    worlds = [("notes", None), ("lab_led", "lab_led"), ("mixed", "mixed")]
    for label, shape in worlds:
        # the four worded presentations and their neutral v1.0 successors alike
        for profile in ((LABS_OFFERING, LABS_REFERENCE, LABS_OFFERING_V2, LABS_REFERENCE_V2) if shape
                        else (OFFERING, REFERENCE, OFFERING_V2, REFERENCE_V2)):
            resolved = resolve(lab_plan(shape, profile) if shape else notes_plan(profile))
            pages = compose(resolved)
            where = "%s under %s %s:" % (label, profile[0].split(":", 1)[-1], profile[1])
            if SUCCESSORS[profile][0] == "offering":
                _offering_checks(pages, resolved, p, where, profile)
            else:
                _reference_checks(pages, resolved, p, where, profile)
            if not shape:
                for rel in ("syllabus.qmd", "resources/index.qmd"):
                    lines = [ln for ln in pages[rel].splitlines() if ln.startswith("- [") or ln.startswith("- A ")]
                    tails = [ln.split(". ", 1)[-1] for ln in lines]
                    for expected in EXPECTED_SOURCE_STATUS:
                        p.expect(any(t.endswith(expected) for t in tails),
                                 "%s %s has no source line ending %r" % (where, rel, expected))
                    for ln in lines:
                        confirmed = re.sub(r"not yet confirmed", "", ln)
                        if "confirmed" in confirmed:
                            p.expect("OpenIntro-style" in ln, "%s %s calls an unverified licence confirmed: %s"
                                     % (where, rel, ln))
    # the reference composition guard itself: an injected term on a page, a year in the footer
    if not p.expect(hasattr(cd, "_reference_guard"), "the kernel has no reference composition guard"):
        p.done()
    resolved = resolve(notes_plan(REFERENCE))
    guard = cd._reference_guard(resolved, _pres(REFERENCE))
    target = os.path.join(_scratch_dir("pr-guard-"), "page.qmd")
    _refusal(lambda: cd._write_public_text("# Page\n\nThis course runs in Fall 2099.\n", target, "page.qmd",
                                           guard=guard), ["names the term 'Fall 2099'"], "an injected term", p)
    p.expect(not os.path.exists(target), "the guarded page was written")
    config = compose(resolved)["_config"]
    config["website"]["page-footer"]["left"] = "© 2099 Foundations"
    p.expect(any("calendar year 2099" in x for x in cd._reference_config_problems(config, guard)),
             "a year in a reference footer was not refused")
    p.expect(cd._reference_guard(resolved, _pres(OFFERING)) is None, "the offering carries a reference guard")
    # corrective 001: the offering composition guard, an injected meeting or contact pattern on a page and in the
    # configuration
    if not p.expect(hasattr(cd, "_offering_guard"), "the kernel has no offering composition guard"):
        p.done()
    resolved = resolve(notes_plan(OFFERING))
    meetings = cd._offering_guard(resolved, _pres(OFFERING))
    for label, page, needle in (("an injected meeting pattern", "Classes meet Monday/Wednesday/Friday, 50 minutes.",
                                 "names the meeting pattern"),
                                ("an injected contact pattern", "There are three 50-minute lectures per week.",
                                 "names the contact pattern")):
        target = os.path.join(_scratch_dir("pr-meet-"), "page.qmd")
        _refusal(lambda page=page, target=target: cd._write_public_text("# Page\n\n%s\n" % page, target, "page.qmd",
                                                                        meetings=meetings), [needle], label, p)
        p.expect(not os.path.exists(target), "%s: the guarded page was written" % label)
    config = compose(resolved)["_config"]
    config["website"]["page-footer"]["right"] = "Three 50-minute lectures per week"
    p.expect(any("contact pattern" in x for x in cd._offering_config_problems(config, meetings)),
             "a contact pattern in an offering's configuration was not refused")
    p.expect(cd._offering_guard(resolve(notes_plan(REFERENCE)), _pres(REFERENCE)) is None
             and cd._offering_guard(resolve(notes_plan(STANDING)), _pres(STANDING)) is None,
             "a presentation other than the offering carries the offering guard")
    p.done()


# =====================================================================================================
# PR06 — a course reference refuses authored pages naming the term
# =====================================================================================================
def _notes_bundle(inroot, resolved, page_mutate=None):
    broot = os.path.join(inroot, "bundle")
    if os.path.isdir(broot):
        rt.force_writable(broot)
        shutil.rmtree(broot)
    os.makedirs(broot)
    pages, assets = [], []
    for index, unit in enumerate(resolved["units"]):
        uid = str(unit["unit_id"])
        text = vcd._unit_page(uid, str(unit["title"]), seed=index * 3, figures=2)
        if page_mutate:
            text = page_mutate(uid, text)
        rel = "bundle/page-%s.qmd" % uid
        with io.open(os.path.join(inroot, *rel.split("/")), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
        pages.append({"unit_id": uid, "dest": "notes/%s.qmd" % uid, "source": rel,
                      "sha256": cd.file_digest(os.path.join(inroot, *rel.split("/"))), "title": str(unit["title"]),
                      "role_evidence": dict(vcd.ROLE_EVIDENCE)})
        for f in range(2):
            arel = "bundle/%s-fig-%d.svg" % (uid, f + 1)
            with io.open(os.path.join(inroot, *arel.split("/")), "w", encoding="utf-8", newline="\n") as fh:
                fh.write(vcd._svg("%s figure %d" % (uid, f + 1)))
            assets.append({"unit_id": uid, "dest": "assets/figures/%s/fig-%d.svg" % (uid, f + 1), "source": arel,
                           "sha256": cd.file_digest(os.path.join(inroot, *arel.split("/"))),
                           "alt_text": "A synthetic diagram supporting this unit's central idea (%d)." % (f + 1),
                           "caption": "Synthetic figure %d for this unit" % (f + 1),
                           "purpose": "Grounds this unit's central idea in one synthetic diagram (%d)." % (f + 1)})
    return {"schema_type": "course_draft_bundle", "bundle_id": "cdb-presentation", "plan_ref": "plan.resolved.yml",
            "plan_digest": cd.plan_digest(resolved), "bundle_root": "bundle", "pages": pages, "assets": assets}


def _lab_bundle(inroot, shape, resolved, lab_mutate=None):
    manifest = _load_yaml(os.path.join(LAB_FIX, "bundle.%s.clean.yml" % shape))
    dest = os.path.join(inroot, manifest["bundle_root"])
    if os.path.isdir(dest):
        rt.force_writable(dest)
        shutil.rmtree(dest)
    shutil.copytree(os.path.join(LAB_FIX, manifest["bundle_root"]), dest)
    rt.force_writable(dest)
    if lab_mutate:
        entry = manifest["labs"][0]
        path = os.path.join(inroot, *str(entry["source"]).split("/"))
        with io.open(path, encoding="utf-8") as fh:
            text = fh.read()
        with io.open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(lab_mutate(text))
        entry["sha256"] = cd.file_digest(path)
        entry["bytes"] = os.path.getsize(path)
    manifest["plan_ref"] = "plan.resolved.yml"
    manifest["plan_digest"] = cd.plan_digest(resolved)
    return manifest


def pr06():
    p = Problems()
    work = _scratch_dir("pr-bundle-")
    inroot = os.path.join(work, "inputs")
    os.makedirs(inroot)
    shutil.copyfile(os.path.join(FIX, "syllabus.standard_three_credit.md"),
                    os.path.join(inroot, "syllabus.standard_three_credit.md"))

    def naming(needle):
        return lambda uid, text: text.replace("## Where this goes next\n\n",
                                              "## Where this goes next\n\nWe meet again on %s. " % needle, 1)
    for profile, refused in ((REFERENCE, True), (OFFERING, False)):
        resolved = cd.resolve_plan(notes_plan(profile), inroot, root=ROOT)
        for needle, what in (("Fall 2099", "the term 'Fall 2099'"), ("December 11, 2099", "the term date"),
                             ("Monday/Wednesday/Friday, 50 minutes", "the meeting pattern")):
            bundle = _notes_bundle(inroot, resolved, page_mutate=naming(needle))
            problems, _adv, _meas = cd.bundle_problems(bundle, resolved, inroot)
            hits = [x for x in problems if "keeps off every student page" in x]
            if refused:
                p.expect(any(what in x and "authored page" in x for x in hits),
                         "a reference page naming %r was not refused: %s" % (needle, problems[:2]))
            else:
                p.expect(not hits and not problems, "an offering page naming %r was refused: %s"
                         % (needle, problems[:2]))
        clean = _notes_bundle(inroot, resolved)
        p.expect(not cd.bundle_problems(clean, resolved, inroot)[0], "a clean bundle was refused under %s" % profile[0])
    lab_in = os.path.join(work, "lab-inputs")
    os.makedirs(lab_in)
    plan = lab_plan("lab_led", LABS_REFERENCE)
    shutil.copyfile(os.path.join(LAB_FIX, plan["syllabus"]["path"]), os.path.join(lab_in, plan["syllabus"]["path"]))
    resolved = cd.resolve_plan(plan, lab_in, root=ROOT)
    bundle = _lab_bundle(lab_in, "lab_led", resolved,
                         lab_mutate=lambda text: text.rstrip("\n") + "\n\nThis lab runs on 2099-08-24.\n")
    problems, _adv, _meas = cd.bundle_problems(bundle, resolved, lab_in)
    p.expect(any("authored lab page names the term date 2099-08-24" in x for x in problems),
             "a reference lab page naming a term date was not refused: %s" % problems[:3])
    clean = _lab_bundle(lab_in, "lab_led", resolved)
    p.expect(not cd.bundle_problems(clean, resolved, lab_in)[0], "the clean reference lab bundle was refused")
    p.done()


# =====================================================================================================
# end-to-end worlds in the Course Draft validator's mirror (committed owner activations)
# =====================================================================================================
def _world(tag, plan, syllabus_dir):
    work = _scratch_dir("pr-%s-" % tag)
    inroot = os.path.join(work, "inputs")
    os.makedirs(inroot)
    shutil.copyfile(os.path.join(syllabus_dir, plan["syllabus"]["path"]),
                    os.path.join(inroot, plan["syllabus"]["path"]))
    target = os.path.join(work, "out", "draft").replace("\\", "/")
    plan["target_root"] = target
    _write_yaml(os.path.join(inroot, "plan.yml"), plan)
    return {"work": work, "input_root": inroot, "target": target, "plan_path": "plan.yml"}


def _produced(tag, plan, shape=None):
    key = "produced-" + tag
    if key in _STATE:
        return _STATE[key]
    world = _world(tag, plan, LAB_FIX if shape else FIX)
    vcd.plan_step(world)
    world["approval"] = vcd.approve_step(world, approver=APPROVER, approved_on="2099-08-20")
    resolved = _load_yaml(world["resolved_plan"])
    if shape:
        manifest = _lab_bundle(world["input_root"], shape, resolved)
    else:
        manifest = _notes_bundle(world["input_root"], resolved)
    manifest["plan_ref"] = os.path.basename(world["resolved_plan"])
    manifest["plan_digest"] = world["plan_digest"]
    _write_yaml(os.path.join(world["input_root"], "bundle.yml"), manifest)
    proc = vcd.produce_step(world)
    if proc.returncode != 0:
        raise AssertionError("the %s world did not produce: %s %s" % (tag, proc.stdout[-1500:], proc.stderr[-1500:]))
    world["resolved"] = resolved
    with io.open(world["approval_summary"], encoding="utf-8") as fh:
        world["summary_text"] = fh.read()
    world["first_files"] = _public_files(world["target"])
    again = vcd.produce_step(world)
    world["recognized"] = again.returncode == 0 and \
        (vcd._ledger_events(world["approval"]["approval_id"]) or [None])[-1] == "recognized_prior_success"
    rerender = vcd.render_step(world)
    world["rerendered"] = rerender.returncode == 0 and \
        (vcd._ledger_events(world["approval"]["approval_id"]) or [None])[-1] == "rerendered"
    world["rerender_detail"] = (rerender.stdout + rerender.stderr)[-600:]
    _STATE[key] = world
    return world


def _public_files(target):
    """{relative path: text} of every student-visible text file of a produced draft (its private _state excluded)."""
    out = {}
    for dirpath, dirnames, filenames in os.walk(target):
        rel_dir = os.path.relpath(dirpath, target).replace("\\", "/")
        if rel_dir.split("/")[0] in ("_state", ".quarto"):
            dirnames[:] = []
            continue
        if rel_dir.split("/")[0] == "_site" and "site_libs" in rel_dir.split("/"):
            dirnames[:] = []
            continue
        for name in filenames:
            if name.endswith(STUDENT_SUFFIXES) and name != ".gitignore":
                rel = name if rel_dir == "." else rel_dir + "/" + name
                with io.open(os.path.join(dirpath, name), encoding="utf-8", errors="replace") as fh:
                    out[rel] = fh.read()
    return out


def _lifecycle_checks(world, p, where):
    p.expect(world["recognized"], "%s a second production was not recognized idempotently" % where)
    p.expect(world["rerendered"], "%s the rerender did not complete: %s" % (where, world["rerender_detail"]))
    after = _public_files(world["target"])
    p.expect({k: v for k, v in after.items() if not k.startswith("_site/")}
             == {k: v for k, v in world["first_files"].items() if not k.startswith("_site/")},
             "%s the staged source changed across recognition and rerender" % where)


def _composed_surfaces(files):
    """{relative path: text} of every surface the kernel composes in one produced draft: its composed pages, each also
    as rendered, and the emitted configuration."""
    out = {}
    for rel in COMPOSED:
        if rel in files:
            out[rel] = files[rel]
        rendered = "_site/%s.html" % rel[:-len(".qmd")] if rel.endswith(".qmd") else None
        if rendered and rendered in files:
            out[rendered] = files[rendered]
    return out


def _rendered_rail_checks(world, p, where):
    """Corrective 001: every rendered lesson and lab page's rail carries the setting (data-toc-expanded 2)."""
    files = world["first_files"]
    lessons = sorted(k for k in files if re.match(r"^_site/(?:notes|labs)/(?!index\.html$)[^/]+\.html$", k))
    p.expect(bool(lessons), "%s no rendered lesson or lab page was found" % where)
    for rel in lessons:
        p.expect(_rail_depth(files[rel]) == "2", "%s %s's rendered rail carries data-toc-expanded %r, not 2"
                 % (where, rel, _rail_depth(files[rel])))


def _e2e_offering(world, p, where, profile):
    files = world["first_files"]
    resolved = world["resolved"]
    pointer = _pointer(profile)
    for rel, text in files.items():
        raw = RAW_VALUE_RX.search(text)
        p.expect(not raw, "%s %s shows the stored value %r" % (where, rel, raw.group(0) if raw else ""))
        if not rel.startswith("downloads/") and not rel.startswith("_site/downloads/"):
            iso = ISO_DATE_RX.search(text)
            p.expect(not iso, "%s %s shows an ISO date %r" % (where, rel, iso.group(0) if iso else ""))
    # corrective 001: no composed surface, source or rendered, names a section's meetings (authored notes and lab
    # pages are the author's text, which the presentation does not compose)
    surfaces = _composed_surfaces(files)
    p.expect(len(surfaces) >= 8, "%s too few composed surfaces were found: %s" % (where, sorted(surfaces)))
    for rel, text in sorted(surfaces.items()):
        leaks = _meeting_leaks(text, resolved)
        p.expect(not leaks, "%s %s names one section's meetings: %s" % (where, rel, leaks))
    landing = files.get("index.qmd", "") + files.get("_site/index.html", "")
    for fragment in ("runs in Fall 2099, from August 24 to December 11, 2099.", "Classes meet in person.", "In person",
                     pointer):
        p.expect(_has(fragment, files.get("index.qmd", "")) and _has(fragment, files.get("_site/index.html", "")),
                 "%s the landing (source and rendered) lacks %s"
                 % (where, repr(fragment) if fragment else "the pointer sentence (the presentation declares none)"))
    for rel in ("schedule.qmd", "_site/schedule.html"):
        p.expect(_has("Fall 2099 runs from August 24 to December 11, 2099. %s" % pointer, files.get(rel, ""))
                 if pointer else False, "%s %s's term line is not worded with the pointer" % (where, rel))
    for rel in ("syllabus.qmd", "_site/syllabus.html"):
        p.expect(_has(pointer, files.get(rel, "")),
                 "%s %s does not say where a section's meeting days and times are" % (where, rel))
    p.expect("2099" in files.get("_quarto.yml", "") and "© 2099" in landing,
             "%s the offering footer lost its year" % where)
    p.expect("- Presentation: the current offering." in world["summary_text"],
             "%s the approval summary does not name the offering" % where)
    meeting = " ".join(str(resolved["syllabus_facts"]["meeting_pattern"]).split())
    private = io.open(os.path.join(world["target"], "_state", "course_draft", "approved_plan.yml"),
                      encoding="utf-8").read()
    p.expect(meeting in world["summary_text"] and meeting in " ".join(private.split()),
             "%s the private summary and approved plan no longer keep the meeting pattern" % where)
    _rendered_rail_checks(world, p, where)
    _lifecycle_checks(world, p, where)


def _e2e_reference(world, p, where, profile=None):
    files = world["first_files"]
    resolved = world["resolved"]
    statement = " ".join(str(_pres(REFERENCE)["student_wording"]["statement"]).split())
    for rel, text in files.items():
        download = rel.startswith(("downloads/", "_site/downloads/"))
        leaks = _reference_leaks(text, resolved["syllabus_facts"], content=download)
        p.expect(not leaks, "%s %s shows %s" % (where, rel, leaks))
        raw = RAW_VALUE_RX.search(text)
        p.expect(not raw, "%s %s shows the stored value %r" % (where, rel, raw.group(0) if raw else ""))
    for rel in ("index.qmd", "_site/index.html", "syllabus.qmd", "_site/syllabus.html"):
        p.expect(statement in " ".join(files.get(rel, "").split()).replace("&#39;", "'").replace("’", "'"),
                 "%s %s does not carry the reference statement" % (where, rel))
    private = io.open(os.path.join(world["target"], "_state", "course_draft", "approved_plan.yml"),
                      encoding="utf-8").read()
    p.expect("Fall 2099" in private and "2099-08-24" in private,
             "%s the private approved plan no longer carries the term and dates" % where)
    p.expect("- Presentation: a course reference, not a current offering." in world["summary_text"],
             "%s the approval summary does not name the reference" % where)
    _rendered_rail_checks(world, p, where)
    _lifecycle_checks(world, p, where)


def pr07():
    p = Problems()
    world = _produced("notes-offering", notes_plan(OFFERING))
    _e2e_offering(world, p, "notes offering:", OFFERING)
    files = world["first_files"]
    for rel in ("syllabus.qmd", "_site/syllabus.html", "resources/index.qmd", "_site/resources/index.html"):
        text = " ".join(files.get(rel, "").split())
        for expected in EXPECTED_SOURCE_STATUS:
            p.expect(expected in text, "notes offering: %s does not say %r" % (rel, expected))
        p.expect("availability and licence not yet confirmed" not in text,
                 "notes offering: %s conflates access and licence" % rel)
        p.expect(len(re.findall(r"(?<!not yet )confirmed", text)) == 1,
                 "notes offering: %s calls more than the one verified licence confirmed" % rel)
    p.done()


def pr08():
    p = Problems()
    world = _produced("notes-reference", notes_plan(REFERENCE))
    _e2e_reference(world, p, "notes reference:")
    files = world["first_files"]
    p.expect("## About this site" in files.get("index.qmd", ""), "notes reference: the landing has no 'About this site'")
    p.done()


def pr09():
    p = Problems()
    for profile, check in ((LABS_OFFERING, _e2e_offering), (LABS_REFERENCE, _e2e_reference)):
        kind = SUCCESSORS[profile][0]
        world = _produced("lab-led-" + kind, lab_plan("lab_led", profile), shape="lab_led")
        check(world, p, "lab-led %s:" % kind, profile)
        files = world["first_files"]
        p.expect("labs/index.qmd" in files and not any(k.startswith("notes/") for k in files),
                 "lab-led %s: the lab-led shape changed" % kind)
        p.expect(not any(k.startswith("_site/downloads/") and k.endswith(".html") for k in files),
                 "lab-led %s: a download was rendered" % kind)
    p.done()


def pr10():
    p = Problems()
    for profile, check in ((LABS_OFFERING, _e2e_offering), (LABS_REFERENCE, _e2e_reference)):
        kind = SUCCESSORS[profile][0]
        world = _produced("mixed-" + kind, lab_plan("mixed", profile), shape="mixed")
        check(world, p, "mixed %s:" % kind, profile)
        files = world["first_files"]
        p.expect("labs/index.qmd" in files and "notes/index.qmd" in files, "mixed %s: the mixed shape changed" % kind)
    p.done()


# =====================================================================================================
# PR11 — the saved-reading route reaches the new presentations
# =====================================================================================================
def _route_inputs(key, config_name):
    work = _scratch_dir("pr-route-%s-" % key)
    inroot = os.path.join(work, "inputs")
    record_rel = "%s/records/%s.r1.yml" % (ROUTE_REL, key)
    record = _load_yaml(os.path.join(ROOT, *record_rel.split("/")))
    syllabus = record["sources"]["syllabus"]["path"]
    os.makedirs(os.path.dirname(os.path.join(inroot, *syllabus.split("/"))), exist_ok=True)
    shutil.copyfile(os.path.join(ROOT, *syllabus.split("/")), os.path.join(inroot, *syllabus.split("/")))
    config_rel = "starting_configurations/" + config_name
    for decision in record["decisions"]:
        if decision.get("field") == "course_draft.starting_configuration":
            decision["value"]["configuration"] = config_rel
            decision["value"]["sha256"] = _sha(os.path.join(ROOT, *config_rel.split("/")))
    dest = os.path.join(inroot, *record_rel.split("/"))
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    _write_yaml(dest, record)
    choices = _load_yaml(os.path.join(ROOT, *ROUTE_REL.split("/"), "run_choices", "%s.yml" % key))
    choices["target_root"] = os.path.join(work, "out", "draft").replace("\\", "/")
    return record_rel, inroot, choices


def pr11():
    p = Problems()
    for name, (profile, _predecessor, key) in sorted(CONFIGS.items()):
        record_rel, inroot, choices = _route_inputs(key, name)
        result = coi.derive_course_draft_plan(record_rel, input_root=inroot, repo_root=ROOT, run_choices=choices)
        if not p.expect(result["status"] == "derived", "%s did not derive: %s" % (name, result["blockers"][:3])):
            continue
        request = result["request"]
        site = request.get("site_presentation") or {}
        p.expect((site.get("profile"), str(site.get("version"))) == profile,
                 "%s derived %s, not %s %s" % (name, site, profile[0], profile[1]))
        try:
            resolved = cd.resolve_plan(request, inroot, root=ROOT)
        except cd.art.AuthoringRuntimeError as exc:
            p.append("%s did not resolve: %s" % (name, " ".join(str(exc).split())[:400]))
            continue
        kind = SUCCESSORS[profile][0]
        p.expect((resolved["site_presentation"].get("student_wording") or {}).get("presentation") == kind,
                 "%s did not lift the %s presentation" % (name, kind))
        p.expect(resolved["offering_binding"]["configuration"]["path"] == "starting_configurations/" + name,
                 "%s: the binding does not name the configuration" % name)
        summary = cd.approval_summary_text(resolved)
        marker = ("- Presentation: the current offering." if kind == "offering"
                  else "- Presentation: a course reference, not a current offering.")
        p.expect(marker in summary, "%s: the summary does not name the %s presentation" % (name, kind))
        p.expect(cd.plan_digest(cd.resolve_plan(resolved, inroot, root=ROOT)) == cd.plan_digest(resolved),
                 "%s: re-resolution drifted" % name)
        # corrective 001: the reading's own meeting days, times and meetings (in person, hybrid and studio patterns
        # among the five readings) reach no composed surface of an offering, which points to the section instead;
        # every configuration's site carries the contents-rail setting
        pages = compose(resolved)
        _rail_checks(pages, p, "%s:" % name)
        if kind == "offering":
            pointer = _pointer(profile)
            p.expect(bool(pointer) and ("the site says: \"%s\"" % pointer) in summary,
                     "%s: the summary does not quote the pointer sentence" % name)
            p.expect(_has(pointer, pages["index.qmd"]), "%s: the landing does not carry the pointer sentence" % name)
            for rel, text in _student_texts(pages).items():
                leaks = _meeting_leaks(text, resolved)
                p.expect(not leaks, "%s: %s names one section's meetings: %s" % (name, rel, leaks))
    p.done()


# =====================================================================================================
# PR12 — every existing presentation composes byte-identically to canonical main c705af0
# =====================================================================================================
REGRESSION_NOTES = [
    ("standing-default", None),
    ("site-standard-0.2.0", ("template_profile:site_layout_course_site_standard", "0.2.0")),
    ("family-live-0.3.0", ("template_profile:site_layout_course_family_live", "0.3.0")),
    ("sections-0.4.0", ("template_profile:site_layout_course_family_sections", "0.4.0")),
    ("quiet-math-0.5.0", ("template_profile:site_layout_course_family_sections_quiet_math", "0.5.0")),
    ("standing-0.6.0", STANDING),
    # CURR-HARNESS-V1-AUDIT-FIX-001 (2026-12-12): the neutral v1.0 standing record pinned explicitly; its 28 entries,
    # and the four standing-default approval summaries the selector move changed, were recomputed into the golden
    ("standing-v2-0.8.0", STANDING_V2),
]


def _regression_plan(profile, identity, declared):
    plan = _load_yaml(os.path.join(FIX, "plan.clean.yml"))
    plan.pop("production_scope", None)
    plan["target_root"] = "out/regression-draft"
    if profile is None:
        plan.pop("site_presentation", None)
        plan.pop("instructional_baseline", None)
    else:
        plan["site_presentation"] = {"profile": profile[0], "version": profile[1], "resolution": "plan_override"}
    if identity:
        # the SYNTHETIC Example Course identity since 2026-12-12 (CURR-HARNESS-V1-AUDIT-FIX-001, decision D7b): it
        # replaced the Intro Statistics identity, which left the public tree, and the golden's identity-dependent
        # entries were recomputed under it; every entry that does not depend on the identity is unchanged
        plan["presentation_identity"] = {"profile": "template_profile:presentation_identity_example_course",
                                         "version": "0.1.0", "resolution": "plan_override"}
    if declared:
        plan["source_posture"]["open_sources"][1]["access_status"] = "open_verified"
        plan["source_posture"]["open_sources"][1]["license"]["status"] = "declared"
    return plan


def pr12():
    p = Problems()
    golden = _load_yaml(GOLDEN)
    expected = golden.get("digests") or {}
    p.expect(len(expected) == golden.get("entries") and expected, "the golden fixture is empty or miscounted")
    observed = {}
    cases = []
    for label, profile in REGRESSION_NOTES:
        for identity in (False, True):
            for declared in (False, True):
                cases.append(("notes/%s/identity=%s/declared=%s" % (label, identity, declared),
                              _regression_plan(profile, identity, declared), FIX))
    for shape in ("lab_led", "mixed"):
        plan = _load_yaml(os.path.join(LAB_FIX, "plan.%s.yml" % shape))
        plan["target_root"] = "out/regression-%s" % shape
        cases.append(("labs/%s/%s" % (shape, LAB_LAYOUT[1]), plan, LAB_FIX))
    for label, plan, input_root in cases:
        resolved = cd.resolve_plan(plan, input_root, root=ROOT)
        for rel, text in compose(resolved).items():
            if rel == "_config":
                # corrective 001: the contents-rail setting is the new presentations' alone
                p.expect("toc-expand" not in ((text.get("format") or {}).get("html") or {}),
                         "%s: an existing presentation's configuration carries toc-expand" % label)
                continue
            observed["%s/%s" % (label, rel)] = hashlib.sha256(text.encode("utf-8")).hexdigest()
    missing = sorted(set(expected) - set(observed))
    extra = sorted(set(observed) - set(expected))
    changed = sorted(k for k in set(expected) & set(observed) if expected[k] != observed[k])
    p.expect(not missing and not extra, "the composed set differs from the golden set: missing %s, extra %s"
             % (missing[:4], extra[:4]))
    p.expect(not changed, "%d composed file(s) differ from the golden digests: %s" % (len(changed), changed[:6]))
    p.done()


# =====================================================================================================
# PR14-PR17 — the neutral v1.0 standing epoch and its successors (CURR-HARNESS-V1-AUDIT-FIX-001, decision D1)
# =====================================================================================================
def _epoch_id(rel):
    return "course_draft_default_epoch_" + rel.rsplit(".", 2)[-2].replace("-", "_")


def pr14():
    """The 2026-12-12 epoch binds two-way, the selector names it current and the 2026-09-10 epoch superseded, and the
    decision text it records quotes exactly the family label and the pointer sentence the records declare."""
    p = Problems()
    current_path, prior_path = (os.path.join(ROOT, *rel.split("/")) for rel in (CURRENT_EPOCH, PRIOR_EPOCH))
    epoch, prior = _load_yaml(current_path), _load_yaml(prior_path)
    selector = _load_yaml(os.path.join(ROOT, *cd.DEFAULT_SELECTOR.split("/")))
    p.expect(not cd.plan_check.validate_default_selector(selector, root=ROOT),
             "the selector does not validate: %s" % cd.plan_check.validate_default_selector(selector, root=ROOT)[:3])
    p.expect(selector.get("current_epoch") == {"decision_id": _epoch_id(CURRENT_EPOCH), "record": CURRENT_EPOCH,
                                               "sha256": _sha(current_path)},
             "the selector's current epoch is not %s at its raw digest: %s" % (CURRENT_EPOCH, selector.get("current_epoch")))
    status = {str((e or {}).get("record")): ((e or {}).get("status"), (e or {}).get("sha256"))
              for e in selector.get("known_epochs") or []}
    p.expect(status.get(CURRENT_EPOCH) == ("current", _sha(current_path)),
             "the selector does not list %s as current: %s" % (CURRENT_EPOCH, status.get(CURRENT_EPOCH)))
    p.expect(status.get(PRIOR_EPOCH) == ("superseded", _sha(prior_path)),
             "the selector does not list %s as superseded at its unchanged digest: %s"
             % (PRIOR_EPOCH, status.get(PRIOR_EPOCH)))
    _defaults, _conditions, ref, digest = cd._standing_defaults(ROOT)
    p.expect((ref, digest) == (CURRENT_EPOCH, _sha(current_path)),
             "a new plan does not resolve from %s: %s" % (CURRENT_EPOCH, (ref, digest)))
    # the epoch itself: sound, two-way bound, the 2026-09-10 epoch's schema and field order, only the site changed
    findings = cd.plan_check.validate_owner_decision(epoch, root=ROOT)
    p.expect(not findings, "the 2026-12-12 epoch does not bind two-way: %s" % findings[:3])
    p.expect(list(epoch) == list(prior), "the 2026-12-12 epoch's fields differ from the 2026-09-10 epoch's: %s"
             % list(epoch))
    p.expect(epoch.get("decision_id") == _epoch_id(CURRENT_EPOCH) and epoch.get("decision_maker") == "Matt Hester"
             and str(epoch.get("decided_on")) == "2026-12-12" and epoch.get("status") == "recorded",
             "the 2026-12-12 epoch's identity, decision maker, date or status is wrong")
    p.expect(epoch.get("succeeds_epoch") == {"decision_id": _epoch_id(PRIOR_EPOCH), "record": PRIOR_EPOCH,
                                             "sha256": _sha(prior_path)},
             "the 2026-12-12 epoch does not name %s by path and raw digest" % PRIOR_EPOCH)
    site = (epoch.get("standing_defaults") or {}).get("site_presentation") or {}
    p.expect((site.get("profile"), str(site.get("version"))) == STANDING_V2,
             "the 2026-12-12 epoch's standing site presentation is not %s %s" % STANDING_V2)
    for key in ("instructional_baseline", "base_case_conditions"):
        p.expect(epoch["standing_defaults"].get(key) == prior["standing_defaults"].get(key),
                 "the 2026-12-12 epoch changes the standing %s" % key)
    for key in ("supersession", "human_reserved", "grants_no_authority"):
        p.expect(epoch.get(key) == prior.get(key), "the 2026-12-12 epoch changes %s" % key)
    p.expect(sorted((epoch.get("grants_no_authority") or {}).values(), key=str) == [False] * 6,
             "the 2026-12-12 epoch grants an authority")
    # the decision text names every record it accepts, at its version, and quotes what the records declare
    source = str(epoch.get("decision_source") or "")
    for profile in NEUTRAL_SUCCESSORS:
        p.expect("`%s` %s" % (profile[0].split(":", 1)[1], profile[1]) in source,
                 "the decision text does not name %s %s" % profile)
    p.expect("`%s`" % NEUTRAL_CSS.rsplit("/", 1)[-1] in source, "the decision text does not name the v2 stylesheet")
    label = re.search(r'the family label "([^"]+)"', source)
    pointer = re.search(r'the meeting pointer "([^"]+)"', source)
    p.expect(bool(label) and label.group(1) == NEUTRAL_FAMILY_LABEL,
             "the decision text does not quote the family label %r" % NEUTRAL_FAMILY_LABEL)
    p.expect(bool(pointer) and pointer.group(1) == NEUTRAL_POINTER,
             "the decision text does not quote the pointer sentence %r" % NEUTRAL_POINTER)
    for profile in NEUTRAL_SUCCESSORS:
        record = _site_record(profile)[1]
        declared = ((record.get("site_presentation") or {}).get("style_reference") or {}).get("label")
        p.expect(bool(label) and str(declared).split(",", 1)[0] == label.group(1),
                 "%s declares the family label %r, not the decided one" % (profile[0], declared))
    for profile in (OFFERING_V2, LABS_OFFERING_V2):
        p.expect(bool(pointer) and _pointer(profile) == pointer.group(1),
                 "%s declares the pointer %r, not the decided one" % (profile[0], _pointer(profile)))
    # negative controls, in disposable copies: the two-way binding refuses a standing record that names the earlier
    # epoch back, and the selector refuses a drifted digest, two current epochs, and an unlisted epoch
    world = _scratch_dir("pr-epoch-")
    for rel in (cd.DEFAULT_SELECTOR, CURRENT_EPOCH, PRIOR_EPOCH, "decisions/authoring/course_draft_kernel_v02.yml",
                "control_profiles/course_draft_baseline.yml"):
        os.makedirs(os.path.dirname(os.path.join(world, *rel.split("/"))), exist_ok=True)
        shutil.copyfile(os.path.join(ROOT, *rel.split("/")), os.path.join(world, *rel.split("/")))
    standing_path = _site_record(STANDING_V2)[0]
    with io.open(standing_path, encoding="utf-8") as fh:
        standing_text = fh.read()
    os.makedirs(os.path.join(world, "template_profiles"))
    with io.open(os.path.join(world, "template_profiles", os.path.basename(standing_path)), "w", encoding="utf-8",
                 newline="\n") as fh:
        fh.write(standing_text.replace("selection_decision_ref: " + CURRENT_EPOCH, "selection_decision_ref: " + PRIOR_EPOCH))
    p.expect(not [f for f in cd.plan_check.validate_owner_decision(epoch, root=world) if "baseline" in f],
             "the disposable world is unsound for the baseline slot")
    p.expect(any("does not pin %s at version %s" % STANDING_V2 in f
                 for f in cd.plan_check.validate_owner_decision(epoch, root=world)),
             "a standing record naming the 2026-09-10 epoch back was not refused by the two-way binding")
    drifted = copy.deepcopy(selector)
    drifted["current_epoch"]["sha256"] = _sha(prior_path)
    p.expect(any("IMMUTABLE" in f for f in cd.plan_check.validate_default_selector(drifted, root=ROOT)),
             "a selector pinning the wrong digest was not refused")
    two = copy.deepcopy(selector)
    for entry in two["known_epochs"]:
        entry["status"] = "current"
    p.expect(any("exactly one is current" in f for f in cd.plan_check.validate_default_selector(two, root=ROOT)),
             "a selector marking every epoch current was not refused")
    unlisted = copy.deepcopy(selector)
    unlisted["known_epochs"] = [e for e in unlisted["known_epochs"] if e.get("record") != CURRENT_EPOCH]
    p.expect(any("does not list it as a known epoch" in f or "not listed among the known epochs" in f
                 for f in cd.plan_check.validate_default_selector(unlisted, root=ROOT)),
             "a selector that does not list the 2026-12-12 epoch was not refused")
    p.done()


def pr15():
    """A plan with no site selection resolves the neutral standing record from the 2026-12-12 epoch, and its one
    summary carries the neutral family label; an explicit 0.6.0 pin and a plan that recorded the 2026-09-10 epoch keep
    resolving exactly as before."""
    p = Problems()
    resolved = resolve(notes_plan(None))
    site = resolved["site_presentation"]
    p.expect((site.get("profile"), str(site.get("version"))) == STANDING_V2 and site.get("resolution") == "standing_default",
             "a plan with no site selection resolved %s, not %s %s as the standing default" % ((site,) + STANDING_V2))
    p.expect((resolved.get("resolution") or {}).get("standing_defaults_source") == CURRENT_EPOCH
             and (resolved.get("resolution") or {}).get("decision_record_sha256")
             == _sha(os.path.join(ROOT, *CURRENT_EPOCH.split("/"))),
             "the plan does not record the 2026-12-12 epoch by path and digest: %s" % resolved.get("resolution"))
    pages = compose(resolved)
    summary = pages["approval_summary"]
    p.expect("- Appearance: **%s**." % NEUTRAL_FAMILY_LABEL in summary,
             "the summary does not name the appearance %r" % NEUTRAL_FAMILY_LABEL)
    for rel, text in pages.items():
        if rel != "_config":
            p.expect(OLD_FAMILY_LABEL not in text, "%s still carries %r" % (rel, OLD_FAMILY_LABEL))
    p.expect(pages["_config"].get("format", {}).get("html", {}).get("css")
             == compose(resolve(notes_plan(STANDING)))["_config"].get("format", {}).get("html", {}).get("css"),
             "the neutral standing record stages its stylesheet under another name")
    p.expect(cd.plan_digest(cd.resolve_plan(resolved, FIX, root=ROOT)) == cd.plan_digest(resolved),
             "re-resolution of the standing-default plan drifted")
    # an explicit pin of the 0.6.0 record still resolves it, with its own label, from the current epoch
    pinned = resolve(notes_plan(STANDING))
    p.expect((pinned["site_presentation"]["profile"], str(pinned["site_presentation"]["version"])) == STANDING
             and "- Appearance: **%s**." % OLD_FAMILY_LABEL in cd.approval_summary_text(pinned),
             "an explicit pin of %s %s no longer resolves it with its own label" % STANDING)
    # a plan that recorded the 2026-09-10 epoch re-measures against it and keeps the 0.6.0 standing record
    earlier = notes_plan(None)
    earlier["resolution"] = {"standing_defaults_source": PRIOR_EPOCH,
                             "decision_record_sha256": _sha(os.path.join(ROOT, *PRIOR_EPOCH.split("/")))}
    try:
        kept = resolve(earlier)
    except cd.art.AuthoringRuntimeError as exc:
        p.append("a plan that recorded %s does not resolve: %s" % (PRIOR_EPOCH, " ".join(str(exc).split())[:300]))
    else:
        p.expect((kept["site_presentation"]["profile"], str(kept["site_presentation"]["version"])) == STANDING
                 and kept["resolution"]["standing_defaults_source"] == PRIOR_EPOCH,
                 "a plan that recorded %s did not keep %s %s" % ((PRIOR_EPOCH,) + STANDING))
    p.done()


# the parsed-YAML fields a neutral successor may change from its predecessor; every other field is equal
NEUTRAL_PERMITTED = {"id", "version", "title", "succeeds", "provenance.doctrine_source",
                     "site_presentation.presentation_version", "site_presentation.style_reference.label",
                     "site_presentation.css_asset.path", "site_presentation.css_asset.sha256"}
NEUTRAL_PERMITTED_OFFERING = {"site_presentation.student_wording.section_meetings"}
NEUTRAL_PERMITTED_STANDING = {"selection_decision_ref", "selected_by_decision"}


def _yaml_diff(old, new, path=""):
    """The dotted paths at which two parsed YAML values differ (a key present on one side only is a difference)."""
    if isinstance(old, dict) and isinstance(new, dict):
        found = []
        for key in sorted(set(old) | set(new), key=str):
            if key not in old or key not in new:
                found.append(path + str(key))
            else:
                found.extend(_yaml_diff(old[key], new[key], path + str(key) + "."))
        return found
    return [] if old == new else [path.rstrip(".")]


def _neutral_diff_problems(profile, predecessor, record, precord):
    permitted = set(NEUTRAL_PERMITTED)
    if profile in (OFFERING_V2, LABS_OFFERING_V2):
        permitted |= NEUTRAL_PERMITTED_OFFERING
    if profile == STANDING_V2:
        permitted |= NEUTRAL_PERMITTED_STANDING
    found = []
    for path in _yaml_diff(precord, record):
        if path not in permitted and path.split(".", 1)[0] != "succeeds":
            found.append("%s changes %s, which a neutral successor may not change" % (profile[0], path))
    if (record.get("id"), str(record.get("version"))) != profile \
            or str((record.get("site_presentation") or {}).get("presentation_version")) != profile[1]:
        found.append("%s does not carry its own id, version and presentation version" % profile[0])
    if record.get("title") != str(precord.get("title")).replace(OLD_FAMILY_LABEL, NEUTRAL_FAMILY_LABEL) \
            or record.get("title") == precord.get("title"):
        found.append("%s's title is not its predecessor's with the family label replaced" % profile[0])
    labels = [str(((r.get("site_presentation") or {}).get("style_reference") or {}).get("label")) for r in (precord, record)]
    if not labels[0].startswith(OLD_FAMILY_LABEL) or labels[1] != labels[0].replace(OLD_FAMILY_LABEL, NEUTRAL_FAMILY_LABEL):
        found.append("%s's style label moves %r, not from %r to %r with its qualifier kept"
                     % (profile[0], labels, OLD_FAMILY_LABEL, NEUTRAL_FAMILY_LABEL))
    if profile in (OFFERING_V2, LABS_OFFERING_V2) and _declared_wording(record).get("section_meetings") != NEUTRAL_POINTER:
        found.append("%s's pointer is not the neutral sentence" % profile[0])
    return found


def pr16():
    """Each of the five neutral successors differs from its predecessor, as parsed YAML, only in the permitted fields,
    and in those exactly as decided; a successor changing any other field is refused (negative control)."""
    p = Problems()
    for profile, predecessor in NEUTRAL_SUCCESSORS.items():
        _path, record = _site_record(profile)
        _ppath, precord = _site_record(predecessor)
        for problem in _neutral_diff_problems(profile, predecessor, record, precord):
            p.append(problem)
        # negative controls: a changed palette and a changed navigation entry are both refused
        for mutate, what in ((lambda r: r["site_presentation"]["style_reference"].__setitem__("palette_summary", "x"),
                              "site_presentation.style_reference.palette_summary"),
                             (lambda r: r.__setitem__("lifecycle", "retired"), "lifecycle")):
            mutated = copy.deepcopy(record)
            mutate(mutated)
            p.expect(any(what in f for f in _neutral_diff_problems(profile, predecessor, mutated, precord)),
                     "a neutral successor %s changing %s was not refused" % (profile[0], what))
    p.done()


def _baseline_paths():
    """Every site presentation, stylesheet, starting configuration and Course Draft default epoch at BASELINE_COMMIT, or
    None when the commit is not available (a cold export)."""
    proc = subprocess.run(["git", "--no-optional-locks", "-C", ROOT, "ls-tree", "-r", "--name-only", BASELINE_COMMIT,
                           "--", "template_profiles", "starting_configurations", "decisions/authoring"],
                          capture_output=True)
    if proc.returncode != 0:
        return None
    keep = re.compile(r"^(?:template_profiles/site_layout\.[^/]+\.yml|template_profiles/style_assets/[^/]+\.css|"
                      r"starting_configurations/[^/]+\.yml|decisions/authoring/course_draft_default_epoch\.[^/]+\.yml)$")
    return [rel for rel in proc.stdout.decode("utf-8").splitlines() if keep.match(rel)]


def pr17():
    """Every earlier site presentation, stylesheet, starting configuration and default epoch is byte-unchanged against
    the commit the neutral successors were cut from; without that commit, against the digests the successors record."""
    p = Problems()
    paths = _baseline_paths()
    recorded = {}
    for profile, predecessor in NEUTRAL_SUCCESSORS.items():
        succeeds = _site_record(profile)[1].get("succeeds") or {}
        recorded[str(succeeds.get("record"))] = str(succeeds.get("sha256"))
    for name, (_profile, predecessor, _key) in CONFIGS.items():
        record = _load_yaml(os.path.join(ROOT, "starting_configurations", name))
        if predecessor and record.get("supersedes"):
            recorded[record["supersedes"]["path"]] = record["supersedes"]["sha256"]
    succeeds_epoch = _load_yaml(os.path.join(ROOT, *CURRENT_EPOCH.split("/"))).get("succeeds_epoch") or {}
    recorded[str(succeeds_epoch.get("record"))] = str(succeeds_epoch.get("sha256"))
    recorded[LINEAGE_CSS] = (_site_record(STANDING)[1].get("site_presentation") or {}).get("css_asset", {}).get("sha256")
    if paths is None:
        print("        note: %s is not available; PR17 compares against the recorded digests only" % BASELINE_COMMIT[:7])
    else:
        p.expect(len(paths) >= 25 and set(recorded) <= set(paths),
                 "the baseline file set is incomplete: %d paths, missing %s" % (len(paths), sorted(set(recorded) - set(paths))))
        for rel in paths:
            blob = subprocess.run(["git", "--no-optional-locks", "-C", ROOT, "show", "%s:%s" % (BASELINE_COMMIT, rel)],
                                  capture_output=True)
            here = os.path.join(ROOT, *rel.split("/"))
            if not p.expect(blob.returncode == 0 and os.path.isfile(here), "%s is missing here or at %s"
                            % (rel, BASELINE_COMMIT[:7])):
                continue
            with open(here, "rb") as fh:
                data = fh.read()
            # a record with no line-ending pin is checked out with the platform's line endings (git status calls it
            # unchanged); every digest-bound record is pinned to LF, and the recorded digests below hold it to its
            # raw bytes
            p.expect(data == blob.stdout or (b"\r\n" not in blob.stdout and data.replace(b"\r\n", b"\n") == blob.stdout),
                     "%s changed since %s" % (rel, BASELINE_COMMIT[:7]))
    for rel, sha in sorted(recorded.items()):
        here = os.path.join(ROOT, *rel.split("/"))
        p.expect(os.path.isfile(here) and _sha(here) == sha, "%s no longer has the digest its successor records" % rel)
    p.done()


TESTS = [
    ("PR01", "the successor presentations and configurations stand, beside unchanged predecessors", pr01),
    ("PR02", "the student-wording grammar refuses malformed wording by name", pr02),
    ("PR03", "resolution under the offering wording: worded delivery modes, real dates, no section's meetings, an "
             "honest summary", pr03),
    ("PR04", "resolution under the reference wording: the plan keeps its term; the site's wording carries none", pr04),
    ("PR05", "composition under all four presentations and their neutral successors: worded offering with no "
             "section's meetings, term-free reference, the contents rail, guards", pr05),
    ("PR06", "a course reference refuses authored pages naming the term, a term date or the meeting pattern", pr06),
    ("PR07", "a notes-only offering draft end to end: no raw value, no ISO date, no section's meetings, honest "
             "sources, the rail setting", pr07),
    ("PR08", "a notes-only reference draft end to end: no term, date, meeting or year; the statement present", pr08),
    ("PR09", "lab-led drafts end to end under both lab presentations", pr09),
    ("PR10", "mixed drafts end to end under both lab presentations", pr10),
    ("PR11", "the saved-reading route reaches all sixteen configurations and names the presentation", pr11),
    ("PR12", "every existing presentation composes byte-identically to its golden digests", pr12),
    ("PR14", "the 2026-12-12 epoch binds two-way, the selector names it current, and its decision text quotes what the "
             "records declare", pr14),
    ("PR15", "a plan with no site selection resolves the neutral standing record and its summary carries the neutral "
             "family label; earlier pins and epochs keep resolving", pr15),
    ("PR16", "each neutral successor differs from its predecessor only in the permitted fields", pr16),
    ("PR17", "every earlier presentation, stylesheet, configuration and epoch is byte-unchanged against a9aff0f", pr17),
]


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    known = {cid for cid, _n, _f in TESTS}
    unknown = sorted(set(argv) - known - {"PR13"})
    if unknown:
        print("unknown case id(s): %s" % unknown)
        return 2
    selected = [t for t in TESTS if not argv or t[0] in argv]
    before_tree, before_status = _tree_digest(ROOT), _git_status()
    try:
        for cid, name, fn in selected:
            _cases.positive(cid, name, fn)
    finally:
        vcd.discard_mirror()
        for work in _STATE.get("works", []):
            rt.force_writable(work)
            scratch.discard(work)
    after_tree, after_status = _tree_digest(ROOT), _git_status()
    if before_tree == after_tree and before_status == after_status:
        _cases.ok("PR13", "zero writes: the repository tree digest and git status are unchanged")
    else:
        changed = sorted(set(before_tree.items()) ^ set(after_tree.items()))[:6]
        _cases.fail("PR13", "zero writes", "the repository changed: %s; status %r -> %r"
                    % (changed, before_status[:200], after_status[:200]))
    print("cases: %d" % COUNT[0])
    for e in ERRORS:
        print("  ERROR: %s" % e[:900])
    print("RESULT: %d ERROR" % len(ERRORS))
    print("VERDICT: %s" % ("OK (evidence, not certification; the lesson-page tab title is not covered)"
                           if not ERRORS else "FAIL"))
    return 1 if ERRORS else 0


if __name__ == "__main__":
    sys.exit(main())
