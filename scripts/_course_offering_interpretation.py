#!/usr/bin/env python3
"""_course_offering_interpretation - the private course offering interpretation record.

Mission CURR-OFFERING-INTERPRETATION-RECORD-V01-001, revision 1 (2026-09-24), first as a candidate. Governing contract:
contracts/shared/course_offering_interpretation.yml (lifecycle: active, status: active, since 2026-09-27). Registered
checker: scripts/check_course_offering_interpretation.py. Focused proofs:
scripts/validate_v3_course_offering_interpretation.py and scripts/validate_v3_course_draft_offering_route.py. The
Course Draft kernel imports this module lazily, only for a plan that binds a record (O4 below). That route is active
since Matt Hester's owner activation of 2026-09-27 (decisions/authoring/course_draft_offering_route_activation.yml,
mission CURR-SYLLABUS-TO-PLAN-INTEGRATION-ACTIVATION-V01-001), which the gate below reads first.

WHAT THE RECORD IS. One private, immutable reading of ONE syllabus for ONE offering. Every value it holds
is asserted for a NAMED FIELD by one of four kinds of entry - a sourced FACT, an INTERPRETATION, a proposed
DEFAULT, or an approved DECISION - and what is still open is a QUESTION. Capability gaps name syllabus
requirements that a workflow has no route to produce. The record is evidence of a reading. It is not an
approval, an authorization, or an authority over the syllabus, and `grants_no_authority` is all false.

WHAT THIS MODULE DOES. It holds the record's rules and three deterministic, read-only functions that derive a
REQUEST FRAGMENT for Course Draft, Assessment Program, and Instructor Guide Program from a valid record. A fragment
is a partial request in the destination's own grammar plus PRIVATE provenance kept beside it; it is never
labelled an executable plan and never an approval. No consumer reads a fragment in this tranche. Nothing in
this module writes a file.

FOUR SEPARATE LAYERS OF EVIDENCE (amendment B):
  1. BYTE IDENTITY - every bound file is re-measured with authoring_draft_grant.file_digest (in-memory
     bytes, used only by the self-tests, with polish_engine.sha256_bytes).
  2. QUOTE OCCURRENCE - a quote must occur in the bound syllabus text under the EXISTING rule: whitespace
     runs collapsed, case kept, plain substring. The normalizer is the weekly kernel's `_normalize_ws`
     (the Program kernel verifies its quotes with the same function), bound here and never redefined.
  3. TYPED VALUE CORROBORATION - a fact's typed value must be STATED by one of its own quotes under a
     bounded rule for its field type (identity token, section keyword, term token, integer count next to
     its own label, percent next to its component, a complete date with its role cue, verbatim text).
     Substring membership is not typed corroboration: 3 is not corroborated because 13 occurs, a nearby
     date or a partial identifier corroborates nothing, and no suffix is ever stripped.
  4. SEMANTIC INTERPRETATION - anything that needs judgment is an interpretation with a basis and is never
     mechanically "verified". Passing 1-3 is evidence of bounded corroboration, not certification that a
     reading is right, and this is not a syllabus parser.

PRIVACY THROUGH DERIVATION (amendment C). Classification is carried by every entry and PROPAGATED through
every dependency (basis, about, departs_from): an entry may never declare itself less restrictive than
anything it depends on, and a human approval marker is not declassification authority. Classification also
attaches to syllabus TEXT SPANS: two entries whose quotes overlap in the bound text must agree. A derivation
emits a value only when its governing entry's effective classification is within the destination field's
ceiling. None of this is a string scan of the output; it enforces the admitted classifications and
dependencies, not the discovery of every private meaning in prose.

CORRECTIVE CURR-OFFERING-INTERPRETATION-RECORD-V01-002 (2026-09-24), after Codex's review of the first candidate:
  R1. A weight is corroborated only where its percentage is BOUND to its own component - a two-column table row
      whose first cell opens with the component, or a clause that opens with the component and a closed connector
      - and one percentage in the syllabus binds one component (WEIGHT_EVIDENCE_REUSED). The grading scheme counts
      ONE resolved weight per declared component and needs every declared component weighted.
  R2. A decision that confirms an unchanged value still governs, and the FACTS stating that same value stay its
      SOURCE SUPPORT: every place a derivation needs the syllabus's words reads that support, never the governing
      class, and support joins the provenance (so a private supporting fact keeps the value private). A decision
      that changes a value has no support from the fact it departs from. (Its own attached quotes were never source
      evidence here; V01-003 C4 below admits the ones that pass the typed checks.)
  R3. A catalog label is refused as carrying its offering only on EXPLICIT evidence (a section keyword, or another
      recorded catalog label joined to the section); a final component that merely equals the section is admitted
      when the label is exactly SUBJECT NUMBER or a named decision governs it, and is otherwise an unresolved
      ambiguity that blocks the derivations needing the label (LABEL_OFFERING_AMBIGUOUS). Nothing is stripped.

CORRECTIVE CURR-OFFERING-INTERPRETATION-RECORD-V01-003 (2026-09-25), after Codex's review of the V01-002 candidate:
  C1. The ADMITTED SOURCE-SUPPORT RELATION is an entry-level dependency: an interpretation, default, or decision that
      asserts a value is supported by every fact on the same field and `about` stating the same value. Every
      derivation-time closure follows it transitively beside basis, about, and departs_from, so a value reached through
      an intermediate confirmation keeps its supporting facts in its origins and their privacy. A restrictive implicit
      dependency refuses at DERIVATION (PRIVATE_DEPENDENCY); record admission and its explicit downgrade rule are
      unchanged. Facts carry no support edge, so the relation closes no cycle.
  C2. A guide calendar row is built from its RESOLUTION: governing entries, class, and full matching support stay in
      its provenance, and the passage it shows is recorded apart; a private governor or private support refuses the row.
  C3. section_free is affirmative only: the section occurs nowhere in the label, or the label is exactly a SUBJECT NUMBER
      identifier. A combination is recognized from the recorded components (a recorded catalog label as a delimited part
      plus the section as a separate component), whatever punctuation separates them; a named decision settles only a
      genuine ambiguity and is disclosed as a human settlement; anything else stays unresolved and blocks.
  C4. A decision's attached quote may evidence the decision's own value after the same typed corroboration a fact's quote
      passes (occurrence, typed value, date role, weekday). Facts are cited first, the decision still governs, matching
      facts stay support, and provenance records each piece of evidence with its kind.

MISSION CURR-SYLLABUS-TO-PLAN-V01-001 (2026-09-26): the ordinary Course Draft path from a saved syllabus reading.
  O1. GRAMMAR 0.2.0. A second scope, `ordinary`, beside `synthetic_fixture`, and the Course Draft plan fields the
      record now holds (intent, audience, constraints, the unit plan, the source posture, the chosen starting
      configuration and every adjustment to it, a course identity and a public site). `grammar_version` names the
      edition a record NEEDS: 0.1.0 for a record inside the first edition, 0.2.0 for one using the ordinary scope or
      any 0.2.0 field, and any other declaration refuses (GRAMMAR_VERSION), so every 0.1.0 record is unchanged.
  O2. THE ROUTE GATE, following the instructional-lab family's pattern exactly. An `ordinary` record feeds a
      derivation or a plan binding only while the owner activation of the route stands at its one fixed path under
      decisions/ (read first; an invalid one refuses and never falls through). A `synthetic_fixture` record reaches
      the new complete derivation only under the synthetic evaluation authority, present only in disposable
      validation worlds and admitting exact committed synthetic syllabi. The partial derivations of
      `synthetic_fixture` records are untouched. No flag, parameter or environment variable relabels anything.
  O3. THE COMPLETE DERIVATION (derive_course_draft_plan): record + chosen starting configuration + run choices ->
      one complete Course Draft plan request, or a blocked result naming what is open. Production scope is the
      kernel's own resolution, never restated here.
  O4. THE PLAN BINDING (plan_binding): the Course Draft kernel imports this module lazily, only for a plan that
      carries `offering_binding`, and refuses any drift or disagreement between the plan and its re-derivation.

MISSION CURR-STUDIO-SYLLABUS-START-V01-001 (2026-10-25): grammar 0.3.0, the syllabus start's edition. A record declares
it only when it uses what it introduces, and every 0.1.0 and 0.2.0 record, case and derivation keeps its meaning byte for
byte: the closed keys below are chosen by the DECLARED edition, so an earlier record is read exactly as before.
  T1. CONVERTED TEXT AS THE EVIDENCE TEXT (Matt Hester's CF5, 2026-10-24). `sources.syllabus` may carry a closed
      `conversion` block: the original's byte copy (path, SHA-256, size, format), the converter (name, version), the
      output (SHA-256, size), and whether a byte-order mark was removed. The bound path and digest then name the
      converted UTF-8 text, the text the instructor saw and consented to send; quotes are verified against it. A PDF or
      Word file is never itself the evidence text, and in this edition the bound text carries no U+FFFD.
  T2. PROPOSALS AND THEIR DISPOSITIONS (Matt Hester's CF3, 2026-10-24). A `proposal` entry holds a reading's proposed
      answer for a field that admits a decision: its value, the words a card shows, and a basis (one to four syllabus
      quotes, or `absent: true`). A proposal is not a value and nothing resolves from it. A decision may name it in
      `from_proposal` with `proposal_disposition` kept_as_proposed (its value and words equal the proposal's) or
      changed_by_decider. Each proposal is disposed of by exactly one decision before a plan request
      (PROPOSAL_UNDISPOSED, a blocker of the complete derivation).
  T3. THE READING'S PROVENANCE. A record made from a reading carries a closed `reading` block: the consent record by
      path and SHA-256, the attempt, and the route and setting labels.

MISSION CURR-STUDIO-THREE-STEPS-V01-001 (2026-10-28): contract 0.4.0, on Matt Hester's "Three steps v3 mission: T1–T5
as recommended, go, subagent approved" (T1). The third edition's conversion block admits ONE OPTIONAL entry beside its
four keys, `pdf_stand_ins` {u0088_read_as_u2022, u200b_removed}: the PDF stand-ins the Studio Authoring Bridge applied
to a PDF's converted text (each U+0088 read as U+2022, each U+200B removed), with both counts, each a nonnegative
integer, for a PDF original only (CONVERSION_FORM otherwise). The grammar editions are unchanged: a record that uses
the entry still declares 0.3.0, and every record, case and derivation of every edition keeps its bytes, its meaning and
its verdict.

Evidence, not certification (OPERATING_RULES.md section 9).
"""
from __future__ import annotations

import copy
import datetime
import os
import re
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import _assessment_program_cadence as _cadence  # noqa: E402  (MONTHS and WEEKDAYS, the calendar words)
import _weekly_instructor_guide as _wig  # noqa: E402  (the quote-occurrence normalizer)
import authoring_draft_grant as _adg  # noqa: E402  (file_digest; the non-human-author gate)
import check_assessment_program_plan_structure as _ap_plan  # noqa: E402  (receiving grammar keys)
import check_course_draft_plan_structure as _cd_plan  # noqa: E402  (receiving grammar keys)
import check_course_draft_starting_configuration as _cfg_check  # noqa: E402  (the starting-configuration kind)
import check_instructor_guide_program_plan_structure as _igp_plan  # noqa: E402  (keys; NUMBER_WORDS)
import check_weekly_instructor_guide_plan_structure as _wig_plan  # noqa: E402  (guide assessment families)
import check_weekly_instructor_guide_schedule as _schedule_check  # noqa: E402  (the schedule grammar)
import polish_engine as _pe  # noqa: E402  (sha256_bytes, for in-memory byte identity)
import polish_workbench as _wb  # noqa: E402  (canonical_digest)

ROOT = os.path.dirname(HERE)

# =====================================================================================================
# REUSED PRIMITIVES - bound once, never redefined here (the validator proves the identity by object).
# =====================================================================================================
normalize_quote = _wig._normalize_ws
file_digest = _adg.file_digest
bytes_digest = _pe.sha256_bytes
canonical_digest = _wb.canonical_digest
non_human_author = _adg.non_human_author
NUMBER_WORDS = dict(_igp_plan.NUMBER_WORDS)
MONTHS = tuple(_cadence.MONTHS)
WEEKDAYS = tuple(_cadence.WEEKDAYS)


class InterpretationError(RuntimeError):
    """Raised for a refusal that is not a finding about a record (an invalid call, an invalid record handed
    to a derivation). Findings about a record are returned, never raised."""


# =====================================================================================================
# GRAMMAR CONSTANTS
# =====================================================================================================
SCHEMA = "course_offering_interpretation"
GRAMMAR_VERSION = "0.2.0"
# The editions a record may declare; a record declares the one it NEEDS (O1): the first edition for a record inside
# it, the second for one that uses the ordinary scope or a second-edition field.
FIRST_EDITION = "0.1.0"
# The third edition (CURR-STUDIO-SYLLABUS-START-V01-001, T1 to T3). GRAMMAR_VERSION keeps naming the SECOND edition,
# which the ordinary route's records declare and the checker's self-test holds them to.
THIRD_EDITION = "0.3.0"
GRAMMAR_VERSIONS = (FIRST_EDITION, GRAMMAR_VERSION, THIRD_EDITION)
RESULT_SCHEMA = "course_offering_interpretation_derivation"
PLAN_REQUEST_SCHEMA = "course_offering_interpretation_plan_request"
RUN_CHOICES_SCHEMA = "course_draft_offering_run_choices"
CASE_SCHEMA = "course_offering_interpretation_case"
# `synthetic_fixture` records are the committed validation fixtures; `ordinary` records are real offerings' readings,
# which feed a derivation or a plan binding only while the route's owner activation stands (O2).
SCOPES = ("synthetic_fixture", "ordinary")
ORDINARY_SCOPE = "ordinary"

RECORD_ID_RX = re.compile(r"^coi-[a-z0-9][a-z0-9-]{2,78}$")
ENTRY_ID_RX = re.compile(r"^[A-Za-z][A-Za-z0-9._-]{0,63}$")
SHA256_RX = re.compile(r"^[0-9a-f]{64}$")
DATE_RX = re.compile(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}$")
TERM_RX = re.compile(r"^(Fall|Spring|Summer|Winter) [0-9]{4}$")
SECTION_RX = re.compile(r"^[A-Za-z0-9]{1,6}$")
VERSION_RX = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$")
SUBJECT_NUMBER_RX = re.compile(r"^([A-Z]{2,6})([ -])([0-9]{3,5}[A-Z]?)$")
PLACEHOLDER_RX = re.compile(r"[0-9]*[xX]{2,}|(?i:\b(?:tbd|tba|pending|unassigned|unknown)\b)")

TOP_REQUIRED = ("schema_type", "grammar_version", "record_id", "revision", "supersedes", "scope", "sources",
                "facts", "interpretations", "defaults", "decisions", "questions", "capability_gaps",
                "grants_no_authority")
TOP_OPTIONAL = ("notes",)
SUPERSEDES_KEYS = ("record_id", "revision", "path", "record_digest")
SOURCES_KEYS = ("syllabus", "schedule_calendar")
SYLLABUS_KEYS = ("role", "path", "sha256", "encoding")
SYLLABUS_ROLES = ("official", "working")
SCHEDULE_KEYS = ("path", "sha256")
AUTHORITY_KEYS = ("approval", "write_authorization", "private_content_access", "correctness_certification",
                  "accessibility_certification", "release_authority", "declassification")

SECTIONS = (("fact", "facts", "fact_id"), ("interpretation", "interpretations", "interpretation_id"),
            ("default", "defaults", "default_id"), ("decision", "decisions", "decision_id"),
            ("question", "questions", "question_id"), ("gap", "capability_gaps", "gap_id"))
ENTRY_KEYS = {
    "fact": (("fact_id", "field", "value", "classification"),
             ("evidence", "record_field", "about", "conversion", "note")),
    "interpretation": (("interpretation_id", "field", "value", "basis", "mode", "classification"),
                       ("about", "note")),
    "default": (("default_id", "field", "value", "source", "classification"), ("about", "note")),
    "decision": (("decision_id", "statement", "words", "decided_by", "decided_on", "status", "classification"),
                 ("field", "value", "about", "departs_from", "answers", "disposes", "basis", "quotes")),
    "question": (("question_id", "question", "triage", "status", "concerns"), ("blocks", "reason")),
    "gap": (("gap_id", "workflow", "requirement", "harness_rule", "disposition"), ("decision",)),
}
VALUE_CLASSES = ("fact", "interpretation", "default", "decision")
# --- grammar 0.3.0 (T1 to T3): read ONLY for a record that declares the third edition, so an earlier record keeps the
# closed grammar it was written under, key for key. ---
TOP_REQUIRED_THIRD = TOP_REQUIRED + ("proposals",)
TOP_OPTIONAL_THIRD = ("notes", "reading")
SYLLABUS_OPTIONAL_THIRD = ("conversion",)
PROPOSAL_SECTION = ("proposal", "proposals", "proposal_id")
ENTRY_KEYS["proposal"] = (("proposal_id", "field", "value", "words", "basis", "classification"), ("answers",))
DECISION_KEYS_THIRD = ("from_proposal", "proposal_disposition")
PROPOSAL_DISPOSITIONS = ("kept_as_proposed", "changed_by_decider")
PROPOSAL_BASIS_KEYS = ("quotes", "absent")
CONVERSION_KEYS = ("original", "converter", "output", "byte_order_mark_removed")
# Contract 0.4.0 (CURR-STUDIO-THREE-STEPS-V01-001, T1): ONE OPTIONAL entry beside the four, the PDF stand-ins the
# Studio Authoring Bridge applied to a PDF's converted text (each U+0088 read as U+2022, each U+200B removed), with
# both counts. It is admitted for a PDF original only; a block without it reads exactly as before.
CONVERSION_OPTIONAL_KEYS = ("pdf_stand_ins",)
PDF_STAND_INS_KEYS = ("u0088_read_as_u2022", "u200b_removed")
CONVERSION_ORIGINAL_KEYS = ("path", "sha256", "size", "format")
CONVERSION_CONVERTER_KEYS = ("name", "version")
CONVERSION_OUTPUT_KEYS = ("sha256", "size")
CONVERSION_FORMATS = ("pdf", "docx", "tex", "markdown", "plain_text")
READING_KEYS = ("consent", "attempt", "route", "setting")
READING_CONSENT_KEYS = ("path", "sha256")
READING_MAX_ATTEMPTS = 2
WORD_PACKAGE_MAGIC = b"PK\x03\x04"
DEFAULT_SOURCE_KEYS = ("path", "sha256", "key")
DEFAULT_SOURCE_ROUTES = ("template_profiles", "control_profiles", "decisions")
RECORD_FIELD_KEYS = ("source", "field")

CLASSIFICATIONS = ("public_eligible", "private_lms")          # ascending restrictiveness
TRIAGES = ("blocker", "non_blocker", "deferrable")             # the intake triage vocabulary
OPEN_QUESTION_STATUSES = ("ready_for_human_review", "blocked", "deferred_with_reason")
ANSWERED = "passed_by_human"                                   # contract:human_decision_trace
GAP_DISPOSITIONS = ("open", "proceed_without", "deferred")
INTERPRETATION_MODES = ("reading", "proposal", "restatement")
CONVERSIONS = ("subject_number_separator",)
RECORD_FIELD_SOURCES = {"course.label": "course_label", "offering.term": "term",
                        "offering.course_version": "course_version", "offering.section": "offering"}

DESTINATIONS = ("course_draft", "assessment_program", "instructor_guide_program")
DELIVERY_MODES = ("in_person", "hybrid", "online_synchronous", "online_asynchronous")
CD_DELIVERY_PATTERNS = tuple(_cd_plan.DELIVERY_PATTERNS)
GUIDE_FAMILIES = tuple(_wig_plan.ASSESSMENT_FAMILIES)

# =====================================================================================================
# THE NAMED-FIELD VOCABULARY - closed. type, admitted classes, multi-valued, `about` target, inherent class
# =====================================================================================================
# `about` names the field of the FACT an entry is about (a weight is about a component; a guide statement
# or family is about one syllabus statement). `inherent` fields are private by kind: a public assertion of
# one is an inconsistent classification, whatever the author wrote.
_GUIDE_STATEMENT_TARGETS = ("course.outcome", "syllabus.commitment", "syllabus.obligation",
                            "syllabus.assessment_inventory", "calendar.week_count", "calendar.term_start",
                            "calendar.term_end")


def _field(ftype, classes, multi=False, about=None, inherent=None, values=None, never_inferred=False):
    return {"type": ftype, "classes": tuple(classes), "multi": multi, "about": about, "inherent": inherent,
            "values": tuple(values) if values else None, "never_inferred": never_inferred}


FIELDS = {
    # --- catalog course identity (carried across offerings) ---
    "course.label": _field("identity_label", ("fact", "decision"), never_inferred=True),
    "course.title": _field("text", ("fact", "decision"), never_inferred=True),
    "course.description": _field("text", ("fact", "decision")),
    "course.outcome": _field("text", ("fact", "interpretation", "decision"), multi=True),
    # --- ONE offering: one term, one section ---
    "offering.term": _field("term", ("fact", "decision"), never_inferred=True),
    "offering.section": _field("section", ("fact", "decision"), never_inferred=True),
    "offering.course_version": _field("version", ("fact", "decision"), never_inferred=True),
    "offering.instructor": _field("text", ("fact", "decision"), never_inferred=True),
    "offering.credit_hours": _field("credit_hours", ("fact", "decision")),
    "offering.meeting_pattern": _field("text", ("fact", "decision")),
    "offering.delivery_mode": _field("enum", ("interpretation", "decision"), values=DELIVERY_MODES),
    "offering.contact_pattern": _field("free_text", ("interpretation", "decision")),
    "course_draft.delivery_pattern": _field("enum", ("interpretation", "decision"), values=CD_DELIVERY_PATTERNS),
    # --- calendar ---
    "calendar.term_start": _field("date_start", ("fact", "decision")),
    "calendar.term_end": _field("date_end", ("fact", "decision")),
    "calendar.no_class_date": _field("date_no_class", ("fact", "decision"), multi=True),
    "calendar.week_count": _field("week_count", ("fact", "interpretation", "decision")),
    "assessment_program.calendar_end": _field("date_end", ("decision",)),
    # --- verbatim syllabus statements (bases, gap requirements, guide facts) ---
    "syllabus.statement": _field("text", ("fact",), multi=True),
    "syllabus.topic": _field("text", ("fact",), multi=True),
    "syllabus.commitment": _field("text", ("fact",), multi=True),
    "syllabus.obligation": _field("text", ("fact",), multi=True),
    "syllabus.assessment_inventory": _field("text", ("fact",), multi=True),
    # --- the grading scheme: private by kind ---
    "assessment.component": _field("text", ("fact",), multi=True, inherent="private_lms"),
    "assessment.weight": _field("percent", ("fact",), about=("assessment.component",), inherent="private_lms"),
    "assessment.due": _field("text", ("fact",), multi=True, inherent="private_lms"),
    "assessment.grading_policy": _field("text", ("fact",), multi=True, inherent="private_lms"),
    # --- guide-only projections of one syllabus statement ---
    "guide.fact_statement": _field("free_text", ("interpretation", "decision"), about=_GUIDE_STATEMENT_TARGETS),
    "guide.assessment_family": _field("enum", ("interpretation", "decision"),
                                      about=("syllabus.assessment_inventory",), values=GUIDE_FAMILIES),
    # --- production choices the syllabus does not make (the ONLY defaultable field in this tranche) ---
    "guide.extra_problem_reserve_min": _field("positive_int", ("default", "decision")),
    # --- grammar 0.2.0 (O1): the Course Draft plan the record now holds. Public by kind; structured or long values
    # that are readings and decisions, never typed-corroborated facts. Content (pages, lab text, downloads) is never
    # here: it is authored per run. ---
    "course_draft.course_intent": _field("long_text", ("interpretation", "decision")),
    "course_draft.audience": _field("free_text", ("interpretation", "decision")),
    "course_draft.constraints": _field("long_text", ("interpretation", "decision")),
    "course_draft.unit_plan": _field("unit_plan", ("interpretation", "decision")),
    "course_draft.source_posture": _field("source_posture", ("interpretation", "decision")),
    "course_draft.starting_configuration": _field("configuration_choice", ("decision",)),
    "course_draft.configuration_adjustment": _field("configuration_adjustment", ("decision",), multi=True),
    "course_draft.presentation_identity": _field("profile_pin", ("decision",)),
    "course_draft.public_site": _field("public_site", ("decision",)),
}
DEFAULTABLE_FIELDS = tuple(k for k, v in FIELDS.items() if "default" in v["classes"])
TYPED_FIELD_TYPES = ("identity_label", "text", "term", "section", "version", "credit_hours", "week_count",
                     "percent", "date_start", "date_end", "date_no_class", "positive_int")
# The second edition's fields (O1): a record that uses any of them, or the ordinary scope, declares 0.2.0.
SECOND_EDITION_FIELDS = ("course_draft.course_intent", "course_draft.audience", "course_draft.constraints",
                         "course_draft.unit_plan", "course_draft.source_posture",
                         "course_draft.starting_configuration", "course_draft.configuration_adjustment",
                         "course_draft.presentation_identity", "course_draft.public_site")
# The structured and long value types of the second edition: never a fact, never typed-corroborated.
STRUCTURED_TYPES = ("long_text", "unit_plan", "source_posture", "configuration_choice", "configuration_adjustment",
                    "profile_pin", "public_site")
# The interpretation mode each field takes; every other field is a `reading`.
FIELD_MODES = {"course.outcome": "proposal", "guide.fact_statement": "restatement",
               "course_draft.course_intent": "restatement", "course_draft.unit_plan": "proposal"}
# What the COMPLETE Course Draft plan request needs beyond the Course Draft fragment's own requirements. A blocker
# question concerning one of these blocks the Course Draft workflow. The course intent is also met by
# course.description (a verbatim fact), which is why it is not listed here.
PLAN_REQUEST_REQUIRED = ("course_draft.audience", "course_draft.constraints", "course_draft.unit_plan",
                         "course_draft.source_posture", "course_draft.starting_configuration")
PLAN_REQUEST_OPTIONAL = ("course_draft.course_intent", "course_draft.configuration_adjustment",
                         "course_draft.presentation_identity", "course_draft.public_site", "course.outcome")

# Conditions and source slots a destination may require and a question may concern; no entry asserts them.
PSEUDO_FIELDS = {
    "sources.syllabus": "a bound syllabus text (either role)",
    "sources.official_syllabus": "a bound syllabus whose role is official",
    "sources.schedule_calendar": "a bound canonical course schedule record",
    "assessment_program.grading_scheme": "one resolved weight for every declared graded component, the resolved "
                                         "weights summing to 100",
}

# =====================================================================================================
# DESTINATIONS - what each receiving workflow REQUIRES of the record (amendment A), read from its grammar
# =====================================================================================================
# Course Draft: check_course_draft_plan_structure COURSE_FIELDS / SYLLABUS_FIELDS / FACT_FIELDS /
#   CALENDAR_FIELDS (unit_count is the session's unit plan, not a record field). Outcomes may be an empty
#   list there, so they are optional here.
# Assessment Program: check_assessment_program_plan_structure's course block (title, label, term), the
#   official-syllabus requirement of the ordinary path (_assessment_program._syllabus_status_problems), the
#   calendar grammar (quote-evidenced term boundaries), and the families' weights summing to 100.
# Instructor Guide Program: check_instructor_guide_program_plan_structure COURSE_REQUIRED, the official
#   syllabus identity chain, the schedule binding, and the quote-evidenced week count. The instructor is
#   optional and never inferred.
REQUIREMENTS = {
    "course_draft": {
        "required": ("course.title", "course.label", "offering.credit_hours", "offering.contact_pattern",
                     "offering.delivery_mode", "course_draft.delivery_pattern", "offering.meeting_pattern",
                     "offering.term", "calendar.term_start", "calendar.term_end", "sources.syllabus"),
        "optional": ("course.description", "course.outcome"),
        "ceiling": "public_eligible",
    },
    "assessment_program": {
        "required": ("course.title", "course.label", "offering.term", "calendar.term_start",
                     "calendar.term_end", "sources.official_syllabus", "assessment_program.grading_scheme"),
        "optional": ("calendar.no_class_date", "assessment_program.calendar_end"),
        "ceiling": "private_lms",
    },
    "instructor_guide_program": {
        "required": ("course.label", "course.title", "offering.term", "offering.course_version",
                     "offering.section", "calendar.week_count", "sources.official_syllabus",
                     "sources.schedule_calendar"),
        "optional": ("offering.instructor", "course.outcome", "syllabus.commitment", "syllabus.obligation",
                     "syllabus.assessment_inventory", "guide.fact_statement", "guide.assessment_family",
                     "guide.extra_problem_reserve_min", "calendar.term_start", "calendar.term_end"),
        "ceiling": "public_eligible",
    },
}

# The output fields each derivation may write (amendment C allowlist). Anything else is never emitted.
OUTPUT_FIELDS = {
    "course_draft": ("course.title", "course.course_id", "course.credits", "course.contact_pattern",
                     "course.delivery_mode", "syllabus.path", "syllabus.sha256", "syllabus.status",
                     "syllabus_facts.credit_hours", "syllabus_facts.delivery_pattern",
                     "syllabus_facts.meeting_pattern", "syllabus_facts.term",
                     "syllabus_facts.calendar.start_date", "syllabus_facts.calendar.end_date", "course_intent",
                     "outcomes", "unresolved_blockers"),
    "assessment_program": ("course.title", "course.label", "course.term", "syllabus.path", "syllabus.sha256",
                           "syllabus.status", "syllabus_declarations.calendar.term_start",
                           "syllabus_declarations.calendar.term_end", "syllabus_declarations.calendar.term_evidence",
                           "syllabus_declarations.calendar.weeks", "syllabus_declarations.calendar.no_class_dates",
                           "unresolved_blockers"),
    "instructor_guide_program": ("course.label", "course.title", "course.term", "course.version",
                                 "course.offering", "course.instructor", "sources.official_syllabus.path",
                                 "sources.official_syllabus.sha256", "sources.official_syllabus.identity",
                                 "sources.official_syllabus.facts", "sources.schedule_calendar.path",
                                 "sources.schedule_calendar.sha256", "term_calendar.weeks_declared",
                                 "term_calendar.facts", "extra_problem_reserve.min_per_meeting",
                                 "unresolved_blockers"),
}

GUIDE_KIND_BY_FIELD = {"course.outcome": "learning_outcome", "syllabus.commitment": "commitment",
                       "syllabus.obligation": "obligation", "syllabus.assessment_inventory": "assessment_inventory"}
CHOICE_KEYS = {"course_draft": ("syllabus_path",), "assessment_program": ("syllabus_path",),
               "instructor_guide_program": ("syllabus_path", "schedule_path", "guide_facts")}
# The closed vocabularies of NAMED REASONS. A record finding makes the record invalid; a derivation blocker
# leaves a valid record whose destination cannot be served yet. The validator proves every code is exercised.
FINDING_CODES = (
    # the closed grammar
    "NOT_A_RECORD", "SCHEMA", "GRAMMAR_VERSION", "UNKNOWN_KEY", "MISSING_KEY", "RECORD_ID", "REVISION",
    "SCOPE_NOT_ADMITTED", "AUTHORITY_CLAIM", "VALUE_TYPE", "ENTRY_ID", "DUPLICATE_ID", "UNKNOWN_FIELD",
    "CLASS_NOT_ADMITTED_FOR_FIELD", "FACT_NOT_ADMITTED_FOR_FIELD", "FIELD_NEVER_INFERRED", "FIELD_NEVER_DEFAULTED",
    "ABOUT_REQUIRED", "ABOUT_NOT_ADMITTED", "MODE", "BASIS_REQUIRED", "FACT_EVIDENCE_FORM", "DECISION_VALUE_PAIR",
    "DECISION_STATUS", "NON_HUMAN_DECIDER", "DECISION_DATE", "DECISION_EMPTY", "QUESTION_TARGET",
    "QUESTION_REASON_REQUIRED", "GAP_WORKFLOW", "GAP_REQUIREMENT",
    # sources: byte identity
    "SOURCE_PATH", "SOURCE_MISSING", "SOURCE_DIGEST", "SOURCE_NOT_UTF8", "SYLLABUS_ROLE", "SCHEDULE_INVALID",
    # quote occurrence and typed corroboration
    "QUOTE_NOT_FOUND", "TYPED_VALUE_NOT_CORROBORATED", "WEEKDAY_DISAGREES", "RECORD_FIELD_MISMATCH",
    "CONVERSION_NOT_ADMITTED", "DECISION_WORDS_DO_NOT_STATE_VALUE", "PLACEHOLDER_IDENTIFIER", "DEFAULT_SOURCE",
    "WEIGHT_EVIDENCE_REUSED",
    # references and dependencies
    "DANGLING_REFERENCE", "REFERENCE_CLASS_NOT_ADMITTED", "DEPENDENCY_CYCLE",
    # classification
    "CLASSIFICATION_INCONSISTENT", "CLASSIFICATION_DOWNGRADE", "CLASSIFICATION_SPAN_CONFLICT",
    # mechanical precedence and conflicts over named fields
    "FACT_CONFLICT", "INTERPRETATION_CONFLICT", "DECISION_CONFLICT", "DEFAULT_CONFLICT",
    "INTERPRETATION_CONTRADICTS_FACT", "DECISION_CONFLICTS_WITH_FACT", "DEPARTS_FROM_INVALID", "DUPLICATE_VALUE",
    # questions and capability gaps
    "QUESTION_SCOPE_MISMATCH", "QUESTION_BLOCKS_NOTHING", "QUESTION_TRIAGE_UNDERSTATED",
    "ANSWERED_QUESTION_WITHOUT_DECISION", "QUESTION_STATUS_DISAGREES", "ANSWERED_QUESTION_LEAVES_FIELD_UNRESOLVED",
    "GAP_DISPOSITION",
    # identity
    "LABEL_CARRIES_OFFERING",
    # revisions
    "SUPERSEDES_REQUIRED", "SUPERSEDES_NOT_ADMITTED", "PREDECESSOR_MISSING", "PREDECESSOR_IDENTITY",
    "PREDECESSOR_DIGEST", "REVISION_IDENTITY_REUSED",
    # grammar 0.2.0 (O1): the evidence text is never a PDF; the chosen configuration and its adjustments
    "SOURCE_NOT_TEXT", "CONFIGURATION_CHOICE", "CONFIGURATION_ADJUSTMENT",
    # grammar 0.3.0 (T1 to T3): converted text, proposals and their dispositions, and the reading's provenance
    "CONVERSION_FORM", "CONVERSION_ORIGINAL_MISSING", "CONVERSION_ORIGINAL_DIGEST", "CONVERSION_OUTPUT_DIGEST",
    "SOURCE_REPLACEMENT_CHARACTER", "PROPOSAL_BASIS", "PROPOSAL_WORDS_DO_NOT_STATE_VALUE", "PROPOSAL_UNKNOWN",
    "PROPOSAL_DISPOSITION", "PROPOSAL_DISPOSED_TWICE", "READING_PROVENANCE", "READING_CONSENT_MISSING",
    "READING_CONSENT_DIGEST",
)
BLOCKER_CODES = (
    "MISSING_REQUIRED_FIELD", "PRIVATE_DEPENDENCY", "PRIVATE_FACT_EXCLUDED", "NOT_A_GUIDE_FACT",
    "GUIDE_FAMILY_MISSING", "GUIDE_IDENTITY_REQUIRES_SYLLABUS_WORDS", "SCHEDULE_IDENTITY_CONFLICT",
    "QUOTED_WEEK_COUNT_REQUIRED", "AP_CALENDAR_EVIDENCE_MISSING", "AP_CALENDAR_OUT_OF_BOUNDS",
    "EVIDENCE_PASSAGE_PRIVATE", "TOO_MANY_BLOCKERS", "LABEL_OFFERING_AMBIGUOUS",
)
# The COMPLETE derivation's own named reasons (O3), beside the fragment blockers it shares (MISSING_REQUIRED_FIELD,
# PRIVATE_DEPENDENCY, EVIDENCE_PASSAGE_PRIVATE, LABEL_OFFERING_AMBIGUOUS). An open question or an unsettled gap that the
# fragment would only carry blocks a complete plan, because a plan with unresolved blockers is never summarized.
PLAN_REQUEST_BLOCKER_CODES = (
    "OPEN_BLOCKER_QUESTION", "CAPABILITY_GAP_UNSETTLED", "FAMILY_SHAPE_CONFLICT", "LAB_RUN_CHOICE_MISSING",
    "DELIVERY_ADJUSTMENT_REQUIRED", "KERNEL_REFUSAL",
    # grammar 0.3.0 (T2): a proposal no decision has kept or changed
    "PROPOSAL_UNDISPOSED",
)

# =====================================================================================================
# THE ROUTE GATE (O2) - fixed governed paths, exactly as the instructional-lab family's gate
# =====================================================================================================
ROUTE_PROPOSAL_PATH = "decisions/authoring/course_draft_offering_route_v01_proposal.yml"
ROUTE_PROPOSAL_SCHEMA = "authoring_implementation_proposal"
ROUTE_PROPOSAL_ID = "course_draft_offering_route_v01"
ROUTE_AUTHORITY_SCHEMA = "course_draft_offering_route_authority"
ROUTE_AUTHORITY_PATHS = {
    "ordinary_activation": "decisions/authoring/course_draft_offering_route_activation.yml",
    "synthetic_evaluation": "decisions/authoring/course_draft_offering_route_synthetic_evaluation.yml",
}
ROUTE_SYNTHETIC_SOURCE = "examples/course_offering_interpretation_fixtures/route/authority/synthetic_evaluation.yml"
ROUTE_SYNTHETIC_ROUTE = "examples/course_offering_interpretation_fixtures/route/"
ROUTE_SYNTHETIC_MARKER = "# SYNTHETIC SYLLABUS"
ROUTE_SYNTHETIC_LABEL_RX = re.compile(r"^SYN [0-9]{3,5}$")
ROUTE_AUTHORITY_ID_RX = re.compile(r"^cdo-[a-z0-9][a-z0-9-]{2,60}$")
ROUTE_NO_AUTHORITY_KEYS = ("standing_default_epoch", "selector_repoint", "real_course_run", "course_plan_approval",
                           "publication", "release", "correctness_certification", "accessibility_certification")
ROUTE_AUTHORITY_KEYS = {
    "ordinary_activation": ("schema_type", "authority_id", "authority_kind", "status", "decision_maker",
                            "recorded_by", "decision_source", "activated_on", "capability", "grants_no_authority",
                            "meaning"),
    "synthetic_evaluation": ("schema_type", "authority_id", "authority_kind", "status", "recorded_by",
                             "human_decision", "capability", "admits", "grants_no_authority", "meaning"),
}
ROUTE_AUTHORITY_STATUS = {"ordinary_activation": "ratified", "synthetic_evaluation": "synthetic_evaluation_only"}
ROUTE_ADMIT_KEYS = ("syllabus", "syllabus_sha256", "course_label")
ROUTE_PROPOSAL_REQUIRED = ("schema_type", "proposal_id", "route", "owner", "proposed_by", "proposed_on", "status",
                           "ratification", "capability", "exclusions", "activation_requirements",
                           "activation_grammar", "synthetic_evaluation_grammar", "records", "human_reserved",
                           "grants_no_authority", "provenance", "limitations")
ROUTE_NOT_ACTIVATED = (
    "the ordinary Course Draft path from a saved syllabus reading is not activated in this repository: no owner "
    "activation stands at %s. An ordinary offering record feeds a derivation or a plan binding only after its owner "
    "activates the route; nothing here relabels a real offering as synthetic, and nothing was derived or written."
    % ROUTE_AUTHORITY_PATHS["ordinary_activation"])
# The kinds of quote evidence a derived value may rest on (V01-003 C4); private provenance names each by kind and entry.
EVIDENCE_KINDS = ("fact_quote", "decision_attached_quote")
AP_WEEK_LABEL = "Week %d"          # the derivation's week-label convention (the AP full-term fixture's own)
AP_MAX_WEEKS = 20                  # check_assessment_program_plan_structure: 1..20 declared weeks
AP_MAX_BLOCKERS = 10               # check_assessment_program_plan_structure: unresolved_blockers 0..10

LIMITATIONS = (
    "A derivation writes a PARTIAL request fragment in the destination's own grammar and its private "
    "provenance; it is never a complete executable plan, never an approval, and no consumer reads it in "
    "this tranche.",
    "Quote occurrence and typed corroboration are bounded mechanical evidence that the words are in the bound "
    "text and state the value under the named rule; they do not certify that the reading is correct.",
    "Conflict checks cover named fields and the supported conversions only; free-text semantic conflicts are "
    "not discovered.",
    "Privacy enforcement covers the admitted classifications and the recorded dependencies and text spans; it "
    "is not a discovery of every private meaning in prose, and it is not an output string scan.",
)

NO_AUTHORITY = {"approval": False, "write_authorization": False, "executable_plan": False,
                "correctness_certification": False, "accessibility_certification": False,
                "release_authority": False, "private_content_access": False, "declassification": False}


# =====================================================================================================
# SMALL HELPERS
# =====================================================================================================
def _finding(code, where, detail):
    return {"code": code, "where": where, "detail": " ".join(str(detail).split())}


def _is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


def _is_percent(value):
    """A weight value (amended 2026-12-12, D6): an integer 0..100 as before, or a number in 0..100 with one or two
    decimal places (12.5, 33.33). A float's shortest decimal spelling decides its places, so 12.333 is refused."""
    if _is_int(value):
        return 0 <= value <= 100
    if not isinstance(value, float) or value != value or not 0 <= value <= 100:
        return False
    return len(repr(value).partition(".")[2]) <= 2 and "e" not in repr(value)


def _hundredths(value):
    """A weight in hundredths of a percent, exactly, for sums: 12.1 -> 1210 (never 1209.999...)."""
    return int(round(value * 100))


def _third(record):
    """True when a record DECLARES the third edition (T1 to T3). Only such a record is read with its closed keys."""
    return isinstance(record, dict) and str(record.get("grammar_version")) == THIRD_EDITION


def _sections(record):
    """The entry sections a record's declared edition has: the six, and in the third edition the proposals."""
    return SECTIONS + (PROPOSAL_SECTION,) if _third(record) else SECTIONS


def _text(value, lo=1, hi=600):
    return isinstance(value, str) and lo <= len(value) <= hi and value == normalize_quote(value)


def _safe_rel(path):
    """None when `path` is a safe, relative, forward-slash path with no traversal; otherwise the reason."""
    raw = str(path or "")
    if not raw.strip():
        return "is empty"
    if "\\" in raw:
        return "uses a backslash; paths are forward-slash relative paths"
    if raw.startswith("/") or raw.startswith("//") or (len(raw) > 1 and raw[1] == ":"):
        return "is absolute, drive-qualified, or a UNC path"
    if ":" in raw:
        return "names a drive or a stream inside a segment, which on Windows leaves the root it is joined to"
    parts = raw.split("/")
    if any(p in ("", ".", "..") for p in parts):
        return "contains an empty, current-directory, or traversal segment"
    return None


def _date(value):
    if not isinstance(value, str) or not DATE_RX.match(value):
        return None
    try:
        return datetime.date.fromisoformat(value)
    except ValueError:
        return None


def _rank(classification):
    return CLASSIFICATIONS.index(classification) if classification in CLASSIFICATIONS else len(CLASSIFICATIONS)


def _max_class(*classes):
    ranked = [c for c in classes if c in CLASSIFICATIONS]
    return max(ranked, key=_rank) if ranked else CLASSIFICATIONS[0]


def record_identity(record):
    """The immutable identity of ONE record revision: its id, its revision, and the canonical digest of
    everything it says (the same canonicalization every plan identity in this repository uses)."""
    body = {k: v for k, v in (record or {}).items() if not str(k).startswith("_")}
    return {"record_id": body.get("record_id"), "revision": body.get("revision"),
            "record_digest": canonical_digest(body)}


# =====================================================================================================
# LAYER 2 AND 3 - quote occurrence (reused rule) and bounded typed corroboration (new rules)
# =====================================================================================================
_JOINERS = "-./"


def _bounded(text, i, j):
    """True when text[i:j] is not part of a longer word or identifier on either side: no letter or digit
    touches it, and no joiner (hyphen, period, slash) links it to one."""
    if i > 0 and text[i - 1].isalnum() and text[i:i + 1].isalnum():
        return False
    if i > 1 and text[i - 1] in _JOINERS and text[i - 2].isalnum() and text[i:i + 1].isalnum():
        return False
    if j < len(text) and text[j].isalnum() and text[j - 1:j].isalnum():
        return False
    if j + 1 < len(text) and text[j] in _JOINERS and text[j + 1].isalnum() and text[j - 1:j].isalnum():
        return False
    return True


def bounded_spans(passage, value):
    """Every occurrence of `value` in `passage` that stands as a complete word or identifier sequence."""
    out, start = [], 0
    if not value:
        return out
    while True:
        i = passage.find(value, start)
        if i < 0:
            return out
        if _bounded(passage, i, i + len(value)):
            out.append((i, i + len(value)))
        start = i + 1


def quote_spans(text, quote):
    """Every occurrence of a normalized quote in normalized text (plain substring: the occurrence rule)."""
    out, start = [], 0
    if not quote:
        return out
    while True:
        i = text.find(quote, start)
        if i < 0:
            return out
        out.append((i, i + len(quote)))
        start = i + 1


def _number_forms(n):
    """The numeral and (for 1..20) the English word, each only as a COMPLETE token: 3 never inside 13, 3.5,
    or 1,300; "four" never inside "fourteen"; "one" never inside "twenty-one"."""
    forms = [r"(?<![0-9.,])%d(?![0-9]|[.,][0-9])" % n]
    word = NUMBER_WORDS.get(n)
    if word:
        forms.append(r"(?<![A-Za-z-])(?i:%s)(?![A-Za-z])" % re.escape(word))
    return forms


_CREDIT_LABEL = r"(?:credit[- ]hours?|credits?)"
_WEEK_QUALIFIER = r"(?:(?:instructional|teaching|class|calendar|academic)\s+)?"


def _credit_stated(n, passage):
    for form in _number_forms(n):
        if re.search(r"(?i:\b%s)\s*:?\s*%s" % (_CREDIT_LABEL, form), passage):
            return True
        if re.search(r"%s(?:\s+|-)(?i:%s)\b" % (form, _CREDIT_LABEL), passage):
            return True
    return False


def _weeks_stated(n, passage):
    for form in _number_forms(n):
        if re.search(r"%s(?:\s+|-)(?i:%sweeks?)\b" % (form, _WEEK_QUALIFIER), passage):
            return True
    return False


# --- weights: a percentage BOUND to its own component (corrective V01-002, R1) ------------------------------------
# The first candidate accepted a weight when its percentage and its component each occurred somewhere in the
# passage, so "Quizzes 20%; Homework 80%" corroborated Quizzes = 80. A weight is now corroborated only in one of two
# explicit forms, and a passage that binds a component to more than one percentage, or that states a percentage in
# any other shape, corroborates nothing:
#   TABLE - a two-column row: the component's own cell is the FIRST cell of its row and opens with the component as
#           complete words, followed by nothing, a parenthetical, or a comma; the NEXT cell is the LAST cell of the
#           row and holds exactly one percentage. A component that labels two rows of the passage is ambiguous.
#   PROSE - the passage is cut into clauses at a comma or semicolon followed by a space and at a sentence end. A
#           clause binds a component only when it OPENS with the component (after an optional list bullet or "The"),
#           followed directly by one closed connector and the percentage, and carries no other percent sign or
#           "percent". A shared subject, a qualifier between component and connector, or a percentage before its
#           component is not a supported form.
# AMENDED 2026-12-12 (CURR-HARNESS-V1-AUDIT-FIX-001, decision D6), each shape still binding one percentage to its own
# component and nothing by membership:
#   HEADED TABLE - a passage that OPENS with a header row of three or more non-empty cells, exactly one of which names
#           a weight column (_WEIGHT_HEADER_RX: Weight, Percent, Percentage, % of grade, ...), optionally followed by a
#           Markdown delimiter row, and laid out as whole rows of the header's cells: the weight is the cell in the
#           header-named column of the one row whose FIRST cell opens with the component. A three-cell row with no
#           such header ("| X | 15% | 20% |") is read by the two-column rule and refuses as before.
#   DECIMALS - a percentage may carry one or two decimal places ("12.5%"); the value stays within 0..100.
#   A PARENTHETICAL between the component and its connector, as in "Quizzes (drop 2): 15%", up to 40 characters
#           with no parenthesis or percent sign inside, not opening with "and", "or", "plus" or "&".
_WORD_NUMBERS = {word.lower(): n for n, word in NUMBER_WORDS.items()}
_PERCENT_VALUE = (r"(?P<num>(?<![0-9.,])[0-9]{1,3}(?:\.[0-9]{1,2})?(?![0-9]|[.,][0-9])|(?<![A-Za-z-])(?i:%s)"
                  r"(?![A-Za-z]))(?:\s*%%|\s+(?i:percent)\b)" % "|".join(sorted(_WORD_NUMBERS)))
# The parenthetical may not open with a conjunction ("Quizzes (and homework): 20%"): that is a shared subject, which
# binds neither component.
_COMPONENT_PARENTHETICAL = r"(?:\s*\((?!\s*(?:(?:and|or|plus)\b|&))[^()%]{0,40}\))?"
# A header cell that names the weight column of a grading table (matched against the whole stripped cell, any case).
_WEIGHT_HEADER_RX = re.compile(r"(?i)(?:(?:grade|course|final)\s+)?(?:weight(?:ing)?|percent(?:age)?|%)"
                               r"(?:\s*\(\s*%\s*\)|\s+%)?(?:\s+of\s+(?:the\s+)?(?:(?:final|course|total)\s+)?grade)?")
_DELIMITER_CELL_RX = re.compile(r"\s*:?-{3,}:?\s*")
_PERCENT_MARK_RX = re.compile(r"%|(?i:\bpercent\b)")
_CLAUSE_BREAK_RX = re.compile(r"[,;](?=\s)|[.!?](?=\s|$)")
_WEIGHT_LEAD = r"\s*(?:[-*\u2022]\s+)?(?:(?:The|the)\s+)?"
WEIGHT_CONNECTORS = (r"\s*:\s*", r"\s*=\s*", r"\s+[-\u2013\u2014]\s+", r"\s+(?:is|are)\s+worth\s+",
                     r"\s+(?:together\s+)?counts?\s+for\s+", r"\s+(?:is|are)\s+weighted(?:\s+at)?\s+",
                     r"\s+accounts?\s+for\s+", r"\s+makes?\s+up\s+", r"\s+")


def _percent_number(token):
    """A stated percentage as a number: an int for a whole numeral or a number word (exactly as before), a float for a
    numeral with one or two decimal places. A float parsed from "12.5" or "12.50" is the same float YAML loads for a
    record value of 12.5, so the two compare equal."""
    if token.isdigit():
        return int(token)
    if re.fullmatch(r"[0-9]{1,3}\.[0-9]{1,2}", token):
        return float(token)
    return _WORD_NUMBERS[token.lower()]


def _percent_text(value):
    """A percentage for a message: 20 -> "20%", 12.5 -> "12.5%" (a whole value reads exactly as before)."""
    if isinstance(value, float) and value.is_integer():
        value = int(value)
    return ("%d%%" % value) if isinstance(value, int) else ("%g%%" % value)


def _headed_table_weights(component, passage):
    """The HEADED TABLE form (amended 2026-12-12, D6): None when the passage does not open with a header row of three
    or more non-empty cells naming exactly one weight column (the two-column rule then reads it, unchanged); otherwise
    ([(percent, offset)], None) for the one row whose first cell opens with the component, or (None, reason)."""
    cells = passage.split("|")
    if len(cells) < 5 or cells[0].strip():
        return None
    n = 0
    while 1 + n < len(cells) and cells[1 + n].strip():
        n += 1
    if n < 3:
        return None
    header = [c.strip() for c in cells[1:1 + n]]
    named = [j for j, text in enumerate(header) if _WEIGHT_HEADER_RX.fullmatch(text)]
    if not named:
        return None
    if len(named) > 1:
        return None, ("the table's header names a weight column %d times (%s), so the column a weight binds is "
                      "ambiguous" % (len(named), ", ".join(repr(header[j]) for j in named)))
    column = named[0]
    if column == 0:
        return None, "the table's weight column is its first column, which a weight binds only as the component's"
    # whole rows of the header's n cells, each row closed by one blank cell: cells[0], cells[n+1], cells[2(n+1)], ...
    if (len(cells) - 1) % (n + 1) or any(cells[k].strip() for k in range(0, len(cells), n + 1)):
        return None, ("the passage opens with a %d-column header naming the weight column %r but does not lay out as "
                      "whole rows of %d cells" % (n, header[column], n))
    starts, pos = [], 0
    for cell in cells:
        starts.append(pos)
        pos += len(cell) + 1
    rows = [1 + r * (n + 1) for r in range(1, (len(cells) - 1) // (n + 1))]
    if rows and all(_DELIMITER_CELL_RX.fullmatch(cells[rows[0] + j]) for j in range(n)):
        rows = rows[1:]
    labels = []
    for first in rows:
        text = cells[first].strip()
        rest = text[len(component):] if text.startswith(component) else None
        if rest is not None and (rest == "" or rest.startswith(" (") or rest.startswith(",")):
            labels.append(first)
    if not labels:
        return None, ("no row of the table opens with the component %r followed by nothing, a parenthetical, or a "
                      "comma" % component)
    if len(labels) > 1:
        return None, ("the component %r labels %d rows of the table, so the percentage it binds is ambiguous"
                      % (component, len(labels)))
    at = labels[0] + column
    m = re.fullmatch(r"\s*" + _PERCENT_VALUE + r"\s*", cells[at])
    if not m:
        return None, ("the component's cell in the %r column is %r, not one percentage"
                      % (header[column], cells[at].strip()))
    return [(_percent_number(m.group("num")), starts[at] + m.start("num"))], None


def _table_weights(component, passage):
    """([(percent, offset)], None) for the one two-column row whose first cell opens with the component, or
    (None, reason). A passage opening with a header row that names a weight column is read by the headed-table form
    instead (_headed_table_weights); every other table passage is read here exactly as before."""
    headed = _headed_table_weights(component, passage)
    if headed is not None:
        return headed
    cells = passage.split("|")
    starts, pos = [], 0
    for cell in cells:
        starts.append(pos)
        pos += len(cell) + 1
    labels = []
    for i, cell in enumerate(cells):
        text = cell.strip()
        rest = text[len(component):] if text.startswith(component) else None
        if rest is not None and (rest == "" or rest.startswith(" (") or rest.startswith(",")):
            labels.append(i)
    if not labels:
        return None, ("no table cell of the passage opens with the component %r followed by nothing, a "
                      "parenthetical, or a comma" % component)
    if len(labels) > 1:
        return None, ("the component %r labels %d rows of the passage, so the percentage it binds is ambiguous"
                      % (component, len(labels)))
    i = labels[0]
    if i > 0 and cells[i - 1].strip():
        return None, "the component's cell is not the first cell of its row; a weight binds only in a two-column row"
    if i + 1 >= len(cells):
        return None, "no cell follows the component's cell"
    if i + 2 < len(cells) and cells[i + 2].strip():
        return None, "a further cell follows the percentage; a weight binds only in a two-column row"
    m = re.fullmatch(r"\s*" + _PERCENT_VALUE + r"\s*", cells[i + 1])
    if not m:
        return None, "the cell after the component's cell is %r, not one percentage" % cells[i + 1].strip()
    return [(_percent_number(m.group("num")), starts[i + 1] + m.start("num"))], None


def _prose_weights(component, passage):
    """([(percent, offset)], None) for every clause that binds the component, or (None, reason)."""
    binder = re.compile(_WEIGHT_LEAD + re.escape(component) + _COMPONENT_PARENTHETICAL
                        + "(?:%s)" % "|".join(WEIGHT_CONNECTORS) + _PERCENT_VALUE)
    bound, start = [], 0
    clauses = []
    for m in _CLAUSE_BREAK_RX.finditer(passage):
        clauses.append((start, passage[start:m.start()]))
        start = m.end()
    clauses.append((start, passage[start:]))
    for offset, clause in clauses:
        m = binder.match(clause)
        if not m:
            continue
        if len(_PERCENT_MARK_RX.findall(clause)) != 1:
            return None, ("the clause %r binds %r but carries more than one percentage, so the weight is ambiguous"
                          % (clause.strip()[:80], component))
        bound.append((_percent_number(m.group("num")), offset + m.start("num")))
    return bound, None


def weight_binding(value, component, passage):
    """(ok, reason, offsets): whether ONE normalized passage binds `value` percent to `component` under the table or
    prose form, and the offsets (within the passage) of the percentages bound to it."""
    if not component:
        return False, "a weight is corroborated only together with its own component", []
    bound, reason = (_table_weights if "|" in passage else _prose_weights)(component, passage)
    if bound is None:
        return False, reason, []
    if not bound:
        return False, ("no clause of the passage binds %r to a percentage in a supported form (the component, a "
                       "closed connector, then the percentage)" % component), []
    values = sorted({v for v, _o in bound})
    if values != [value]:
        stated = ", ".join(_percent_text(v) for v in values)
        if value in values:
            return False, "the passage binds %r to more than one percentage (%s)" % (component, stated), []
        return False, "the passage binds %r to %s, not %s" % (component, stated, _percent_text(value)), []
    return True, None, [o for _v, o in bound]


def _number_stated(n, passage):
    return any(re.search(form, passage) for form in _number_forms(n))


# Full month names, and (amended 2026-12-12, CURR-HARNESS-V1-AUDIT-FIX-001, decision D6) the standard abbreviations,
# with or without their period: "Jan. 19, 2027", "Sept 3, 2027". The Assessment Program's own date rule
# (_assessment_program_cadence.date_tokens_present) names a month only in full, so a date this rule admits through an
# abbreviation is not one that workflow can cite: its derivation cites only a passage that rule accepts and blocks
# otherwise (_ap_citable), and every full-name or ISO date this rule admits that rule admits too, as before.
_MONTH_INDEX = {_name: _n for _n, _name in enumerate(MONTHS, 1)}
MONTH_ABBREVIATIONS = {"jan": 1, "feb": 2, "mar": 3, "apr": 4, "jun": 6, "jul": 7, "aug": 8, "sep": 9, "sept": 9,
                       "oct": 10, "nov": 11, "dec": 12}
_MONTH_INDEX.update(MONTH_ABBREVIATIONS)
_ISO_DATE_RX = re.compile(r"(?<![0-9A-Za-z])([0-9]{4}-[0-9]{2}-[0-9]{2})(?![0-9A-Za-z])")
_LONG_DATE_RX = re.compile(r"(?<![A-Za-z])([A-Za-z]{3,9})\.?\s+([0-9]{1,2}),\s*([0-9]{4})(?![0-9])")
# A day range within one month (amended 2026-12-12, D6): "March 22-26, 2027" (hyphen or en dash) names its two
# endpoints, and only them; a day inside the range, and a range across months, still name no date.
_DAY_RANGE_RX = re.compile(r"(?<![A-Za-z])([A-Za-z]{3,9})\.?\s+([0-9]{1,2})\s*[-\u2013]\s*([0-9]{1,2}),\s*([0-9]{4})"
                           r"(?![0-9])")
_WEEKDAY_BEFORE_RX = re.compile(r"(?i:\b(%s))\s*,?\s*$" % "|".join(WEEKDAYS))
_SENTENCE_BREAK_RX = re.compile(r"[.;!?](?=\s|$)")
_WORD_RX = re.compile(r"[A-Za-z]+")
START_CUES = ("begin", "begins", "beginning", "start", "starts", "starting", "run", "runs", "from", "opens",
              "first")
END_CUES = ("end", "ends", "ending", "through", "thru", "until", "till", "to", "closes", "last")
_NO_CLASS_RX = re.compile(r"(?i:\bno class(?:es)?\b|\bdoes not meet\b|\bdo not meet\b|\bwill not meet\b"
                          r"|\bno (?:seminar |class )?meetings?\b|\bcancel+ed\b)")


def date_mentions(passage):
    """Every COMPLETE date the passage names in a supported surface form - ISO, or "Month D, YYYY" with the full
    month name or its standard abbreviation - as (start, end, date, weekday word or None). A day range within one
    month ("March 22-26, 2027") names its two endpoints, both with the range's span; a weekday written before the
    range is the first endpoint's. A day inside a range, a range across months, and a date with no year name no
    complete date and yield nothing."""
    found = []
    for m in _ISO_DATE_RX.finditer(passage):
        d = _date(m.group(1))
        if d is not None:
            found.append((m.start(), m.end(), d, _weekday_before(passage, m.start())))
    for m in _LONG_DATE_RX.finditer(passage):
        month = _MONTH_INDEX.get(m.group(1).lower())
        if not month:
            continue
        try:
            d = datetime.date(int(m.group(3)), month, int(m.group(2)))
        except ValueError:
            continue
        found.append((m.start(), m.end(), d, _weekday_before(passage, m.start())))
    for m in _DAY_RANGE_RX.finditer(passage):
        month = _MONTH_INDEX.get(m.group(1).lower())
        if not month:
            continue
        try:
            first = datetime.date(int(m.group(4)), month, int(m.group(2)))
            last = datetime.date(int(m.group(4)), month, int(m.group(3)))
        except ValueError:
            continue
        if last <= first:
            continue
        found.append((m.start(), m.end(), first, _weekday_before(passage, m.start())))
        found.append((m.start(), m.end(), last, None))
    return sorted(found, key=lambda t: (t[0], t[1]))


def _weekday_before(passage, start):
    m = _WEEKDAY_BEFORE_RX.search(passage[:start])
    return m.group(1).lower() if m else None


def _sentence(passage, start, end):
    begin = 0
    for m in _SENTENCE_BREAK_RX.finditer(passage[:start]):
        begin = m.end()
    tail = _SENTENCE_BREAK_RX.search(passage, end)
    return passage[begin:tail.end() if tail else len(passage)], begin


def _role_cue(passage, start):
    """The role of the NEAREST cue word before a date inside its own sentence: start, end, or None."""
    sentence, begin = _sentence(passage, start, start)
    words = _WORD_RX.findall(passage[begin:start])
    for word in reversed(words):
        low = word.lower()
        if low in START_CUES:
            return "start"
        if low in END_CUES:
            return "end"
    return None


def _date_check(value, passage, role):
    """(True, None) when the passage names this complete date in its own role; otherwise (False, reason)."""
    target = _date(value)
    named = [m for m in date_mentions(passage) if m[2] == target]
    if not named:
        return False, "the passage names no complete date equal to %s" % value
    for start, end, _d, weekday in named:
        if weekday and weekday != WEEKDAYS[target.weekday()]:
            return False, "WEEKDAY: the passage calls %s a %s; it is a %s" % (
                value, weekday.capitalize(), WEEKDAYS[target.weekday()].capitalize())
    reasons = []
    for start, end, _d, _weekday in named:
        if role in ("start", "end"):
            cue = _role_cue(passage, start)
            if cue == role:
                return True, None
            reasons.append("the nearest cue before %s marks it as %s, not the term %s"
                           % (value, cue or "nothing", role))
        elif role == "no_class":
            sentence, _begin = _sentence(passage, start, end)
            if _NO_CLASS_RX.search(sentence):
                return True, None
            reasons.append("the sentence naming %s carries no no-class cue" % value)
        else:
            return True, None
    return False, "; ".join(reasons)


def corroborate(field, value, passage, *, conversion=None, component=None):
    """Whether ONE normalized passage states this typed value for this named field. Returns (ok, detail,
    conversion_used). The rules are bounded by type and never treat membership as agreement."""
    ftype = FIELDS[field]["type"]
    if ftype == "identity_label":
        if bounded_spans(passage, value):
            return True, None, None
        if conversion == "subject_number_separator":
            m = SUBJECT_NUMBER_RX.match(value)
            if m:
                alternate = m.group(1) + (" " if m.group(2) == "-" else "-") + m.group(3)
                if bounded_spans(passage, alternate):
                    return True, None, "subject_number_separator"
        return False, "the label %r does not occur as a complete identifier in the passage (no suffix is " \
                      "stripped and no partial identifier counts)" % value, None
    if ftype in ("text", "term", "version"):
        if bounded_spans(passage, value):
            return True, None, None
        return False, "%r does not occur as a complete word sequence in the passage" % value, None
    if ftype == "section":
        rx = r"(?<![A-Za-z])(?:[Ss]ection|SECTION|[Ss]ec\.)\s*:?\s*%s(?![A-Za-z0-9])" % re.escape(value)
        if re.search(rx, passage):
            return True, None, None
        return False, "the passage never names section %r after a section keyword" % value, None
    if ftype == "credit_hours":
        if _credit_stated(value, passage):
            return True, None, None
        return False, "the passage does not state %d next to a credit label" % value, None
    if ftype == "week_count":
        if _weeks_stated(value, passage):
            return True, None, None
        return False, "the passage does not state %d as a count of weeks" % value, None
    if ftype == "percent":
        ok, reason, _offsets = weight_binding(value, component, passage)
        return ok, reason, None
    if ftype in ("date_start", "date_end", "date_no_class"):
        role = {"date_start": "start", "date_end": "end", "date_no_class": "no_class"}[ftype]
        ok, reason = _date_check(value, passage, role)
        return ok, reason, None
    if ftype == "positive_int":
        if _number_stated(value, passage):
            return True, None, None
        return False, "the words never state %d" % value, None
    return True, None, None      # enum and free_text: semantic, never mechanically corroborated


def value_shape_problem(field, value):
    """None when the value has the shape its field type admits; otherwise the reason."""
    spec = FIELDS[field]
    ftype = spec["type"]
    if ftype == "identity_label":
        if not _text(value, 2, 40) or not re.search(r"[A-Za-z0-9]", value):
            return "a label is 2..40 characters of normalized text"
        if PLACEHOLDER_RX.search(value):
            return "PLACEHOLDER"
        return None
    if ftype == "text":
        return None if _text(value) else "a text value is 1..600 characters, whitespace-normalized"
    if ftype == "free_text":
        return None if _text(value, 1, 240) else "a free-text value is 1..240 characters, whitespace-normalized"
    if ftype == "term":
        return None if isinstance(value, str) and TERM_RX.match(value) else "a term is 'Season YYYY'"
    if ftype == "section":
        return None if isinstance(value, str) and SECTION_RX.match(value) else "a section is 1..6 letters/digits"
    if ftype == "version":
        return None if isinstance(value, str) and VERSION_RX.match(value) else "a version is a token"
    if ftype == "credit_hours":
        return None if _is_int(value) and 1 <= value <= 12 else "credit hours are an integer 1..12"
    if ftype == "week_count":
        return None if _is_int(value) and 1 <= value <= 30 else "a week count is an integer 1..30"
    if ftype == "percent":
        return None if _is_percent(value) else \
            "a weight is a percentage 0..100, a whole number or one with one or two decimal places"
    if ftype in ("date_start", "date_end", "date_no_class"):
        return None if _date(value) is not None else "a date is a quoted ISO string YYYY-MM-DD"
    if ftype == "enum":
        return None if value in spec["values"] else "the value must be one of %s" % list(spec["values"])
    if ftype == "positive_int":
        return None if _is_int(value) and 1 <= value <= 20 else "a positive integer 1..20"
    if ftype == "long_text":
        return None if _text(value, 1, 1200) else "a long text value is 1..1200 characters, whitespace-normalized"
    if ftype == "unit_plan":
        return unit_plan_problem(value)
    if ftype == "source_posture":
        return source_posture_problem(value)
    if ftype == "configuration_choice":
        return configuration_choice_problem(value)
    if ftype == "configuration_adjustment":
        return None if isinstance(value, str) and ADJUSTMENT_RX.match(value) else \
            "an adjustment is add_modifier:<modifier id> or remove_modifier:<modifier id>"
    if ftype == "profile_pin":
        return None if isinstance(value, str) and PROFILE_PIN_RX.match(value) else \
            "a course identity is named as template_profile:<id>@<version>"
    if ftype == "public_site":
        return public_site_problem(value)
    return "unknown field type"


# --- the second edition's structured values (O1). Shape only: the kernel's own plan resolution measures every string
# it interpolates, and the derivation's nested resolution reports any refusal by name. ---
ADJUSTMENT_RX = re.compile(r"^(add_modifier|remove_modifier):[a-z0-9_]{1,64}$")
PROFILE_PIN_RX = re.compile(r"^template_profile:[a-z0-9_]{3,80}@[0-9]+\.[0-9]+\.[0-9]+$")
UNIT_REQUIRED = ("unit_id", "title", "topics")
UNIT_OPTIONAL = ("exception", "lab")
UNIT_EXCEPTION_KEYS = ("kind", "reason", "adjusted")
UNIT_ADJUSTED_RANGES = {"prose_words": 20000, "meaning_bearing_visuals": 50}
UNIT_ADJUSTED_KEYS = ("prose_words", "meaning_bearing_visuals", "worked_examples_floor", "transfer_example_expected")
UNIT_LAB_KEYS = ("basis", "basis_note")
UNIT_LAB_BASES = ("syllabus", "curation")
SOURCE_OPTIONAL = ("url", "edition_or_version")
LICENSE_KEYS = ("label", "status", "verified_on")
CHOICE_VALUE_KEYS = ("configuration", "sha256", "modifier_reasons")
PUBLIC_SITE_KEYS = ("url", "description")


def _closed_value(mapping, required, optional, what):
    if not isinstance(mapping, dict):
        return "%s is not a mapping" % what
    extra = sorted(str(k) for k in mapping if k not in required + optional)
    if extra:
        return "%s carries %s, which its closed shape does not admit" % (what, extra)
    missing = [k for k in required if k not in mapping]
    if missing:
        return "%s lacks %s" % (what, missing)
    return None


def _range_value_problem(value, bound, what):
    if not isinstance(value, list) or len(value) != 2 or not all(_is_int(v) for v in value):
        return "%s is a [low, high] pair of integers" % what
    if value[0] < 0 or value[1] < value[0] or value[1] > bound:
        return "%s %s is not ordered, nonnegative, and within %d" % (what, value, bound)
    return None


def unit_plan_problem(value):
    """None when a unit plan has its closed shape: 1..40 units, each {unit_id, title, topics, exception?, lab?}."""
    if not isinstance(value, list) or not 1 <= len(value) <= 40:
        return "a unit plan is a list of 1..40 units"
    seen = set()
    for n, unit in enumerate(value, 1):
        what = "unit %d" % n
        problem = _closed_value(unit, UNIT_REQUIRED, UNIT_OPTIONAL, what)
        if problem:
            return problem
        uid = unit.get("unit_id")
        if not isinstance(uid, str) or not _cd_plan.SLUG_RX.match(uid):
            return "%s unit_id %r is not in slug form" % (what, uid)
        if uid in seen:
            return "unit_id %r is declared twice" % uid
        seen.add(uid)
        if not _text(unit.get("title"), 1, 200):
            return "%s title is 1..200 characters of normalized text" % uid
        topics = unit.get("topics")
        if not isinstance(topics, list) or not 1 <= len(topics) <= 12 or not all(_text(t, 1, 200) for t in topics):
            return "%s topics are a list of 1..12 normalized texts" % uid
        exception = unit.get("exception")
        if exception is not None:
            problem = _closed_value(exception, ("kind", "reason"), ("adjusted",), "%s exception" % uid)
            if problem:
                return problem
            if exception.get("kind") not in _cd_plan.EXCEPTION_KINDS:
                return "%s exception kind %r is not one of %s" % (uid, exception.get("kind"),
                                                                  list(_cd_plan.EXCEPTION_KINDS))
            if not _text(exception.get("reason"), 12, 400):
                return "%s exception reason is 12..400 characters of normalized text" % uid
            adjusted = exception.get("adjusted")
            if adjusted is not None:
                if not isinstance(adjusted, dict) or not adjusted \
                        or any(k not in UNIT_ADJUSTED_KEYS for k in adjusted):
                    return "%s exception adjusted is a non-empty mapping of %s" % (uid, list(UNIT_ADJUSTED_KEYS))
                for key, bound in UNIT_ADJUSTED_RANGES.items():
                    if key in adjusted:
                        problem = _range_value_problem(adjusted[key], bound, "%s adjusted %s" % (uid, key))
                        if problem:
                            return problem
                if "worked_examples_floor" in adjusted and not (_is_int(adjusted["worked_examples_floor"])
                                                                and 0 <= adjusted["worked_examples_floor"] <= 20):
                    return "%s adjusted worked_examples_floor is an integer 0..20" % uid
                if "transfer_example_expected" in adjusted \
                        and not isinstance(adjusted["transfer_example_expected"], bool):
                    return "%s adjusted transfer_example_expected is true or false" % uid
        lab = unit.get("lab")
        if lab is not None:
            problem = _closed_value(lab, UNIT_LAB_KEYS, (), "%s lab" % uid)
            if problem:
                return problem
            if lab.get("basis") not in UNIT_LAB_BASES:
                return "%s lab basis %r is not one of %s" % (uid, lab.get("basis"), list(UNIT_LAB_BASES))
            if not _text(lab.get("basis_note"), 12, 400):
                return "%s lab basis_note is 12..400 characters of normalized text" % uid
    return None


def source_posture_problem(value):
    """None when a source posture has the plan grammar's structured source evidence (corrective 002 of Course
    Draft): {open_sources: [...], supplements_note?}. The student-cost and source-of-truth values are the plan
    grammar's constants and are not the record's to state."""
    problem = _closed_value(value, ("open_sources",), ("supplements_note",), "the source posture")
    if problem:
        return problem
    if "supplements_note" in value and not _text(value.get("supplements_note"), 1, 600):
        return "supplements_note is 1..600 characters of normalized text"
    sources = value.get("open_sources")
    if not isinstance(sources, list) or len(sources) > 30:
        return "open_sources is a list of at most 30 sources"
    seen = set()
    for n, source in enumerate(sources, 1):
        what = "open source %d" % n
        problem = _closed_value(source, tuple(_cd_plan.SOURCE_REQUIRED), SOURCE_OPTIONAL, what)
        if problem:
            return problem
        sid = source.get("source_id")
        if not isinstance(sid, str) or not _cd_plan.SLUG_RX.match(sid) or sid in seen:
            return "%s source_id %r is not a unique slug" % (what, sid)
        seen.add(sid)
        for key in ("title", "author_or_org", "role"):
            if not _text(source.get(key), 1, 300):
                return "%s %s is 1..300 characters of normalized text" % (sid, key)
        if "edition_or_version" in source and not _text(source.get("edition_or_version"), 1, 120):
            return "%s edition_or_version is 1..120 characters of normalized text" % sid
        access = source.get("access_status")
        if access not in _cd_plan.ACCESS_STATUSES:
            return "%s access_status %r is not one of %s" % (sid, access, list(_cd_plan.ACCESS_STATUSES))
        url = source.get("url")
        if url is not None and not (isinstance(url, str) and url.startswith("https://") and " " not in url):
            return "%s url is an https address" % sid
        if access in ("open_verified", "open_unverified") and url is None:
            return "%s claims %s access and records no public url" % (sid, access)
        licence = source.get("license")
        problem = _closed_value(licence, ("label", "status"), ("verified_on",), "%s license" % sid)
        if problem:
            return problem
        if not _text(licence.get("label"), 1, 120) or licence.get("status") not in _cd_plan.LICENSE_STATUSES:
            return "%s license is {label, status in %s}" % (sid, list(_cd_plan.LICENSE_STATUSES))
        if licence.get("status") == "verified" and _date(licence.get("verified_on")) is None:
            return "%s license is verified with no verification date" % sid
        if licence.get("status") != "verified" and "verified_on" in licence:
            return "%s license records a verification date but is not verified" % sid
    return None


def configuration_choice_problem(value):
    """None when a configuration choice names a starting configuration by repository path and raw SHA-256, with one
    completed reason per modifier (the record check re-measures the file and the completions)."""
    problem = _closed_value(value, CHOICE_VALUE_KEYS, (), "the configuration choice")
    if problem:
        return problem
    path = value.get("configuration")
    reason = _safe_rel(path)
    if reason or not str(path).startswith(_cfg_check.CONFIG_ROUTE):
        return "the configuration is a safe relative path under %s" % _cfg_check.CONFIG_ROUTE
    if not SHA256_RX.match(str(value.get("sha256") or "")):
        return "the configuration's sha256 is 64 lowercase hex"
    reasons = value.get("modifier_reasons")
    if not isinstance(reasons, dict) or not all(isinstance(k, str) and _text(v, 12, 400)
                                                for k, v in reasons.items()):
        return "modifier_reasons maps each modifier id to a completed reason of 12..400 characters"
    return None


def public_site_problem(value):
    problem = _closed_value(value, ("url",), ("description",), "the public site")
    if problem:
        return problem
    url = value.get("url")
    if not (isinstance(url, str) and url.startswith("https://") and not re.search(r"[\s()<>\[\]]", url)):
        return "the public site url is an https address with no space, bracket, or parenthesis"
    if "description" in value and not _text(value.get("description"), 1, 240):
        return "the public site description is 1..240 characters of normalized text"
    return None


# =====================================================================================================
# SOURCES - byte identity (layer 1)
# =====================================================================================================
def _read_bound(input_root, rel, override):
    if override is not None:
        return override, bytes_digest(override)
    path = os.path.join(str(input_root), *str(rel).split("/"))
    if not os.path.isfile(path):
        return None, None
    with open(path, "rb") as fh:
        data = fh.read()
    return data, file_digest(path)


def bind_sources(record, input_root, overrides=None):
    """Re-measure every bound source. Returns (sources, findings); sources carries the syllabus text in its
    raw and normalized forms and the parsed schedule record, or None where a binding failed."""
    overrides = overrides or {}
    findings = []
    third = _third(record)
    out = {"syllabus_role": None, "syllabus_path": None, "syllabus_sha256": None, "text": None,
           "normalized": None, "schedule": None, "schedule_path": None, "schedule_sha256": None}
    srcs = record.get("sources")
    if not isinstance(srcs, dict):
        return out, findings          # the grammar stage reports the shape
    syl = srcs.get("syllabus")
    data = actual = None
    if isinstance(syl, dict) and not _safe_rel(syl.get("path")) and SHA256_RX.match(str(syl.get("sha256") or "")):
        data, actual = _read_bound(input_root, syl.get("path"), overrides.get("syllabus"))
        if data is None:
            findings.append(_finding("SOURCE_MISSING", "sources.syllabus.path",
                                     "no syllabus file at %s under the input root" % syl.get("path")))
        elif actual != syl.get("sha256"):
            findings.append(_finding("SOURCE_DIGEST", "sources.syllabus.sha256",
                                     "the syllabus hashes to %s... and the record binds %s...; a changed "
                                     "syllabus is a new revision, never re-hashed into agreement"
                                     % (actual[:12], str(syl.get("sha256"))[:12])))
        elif str(syl.get("path")).lower().endswith(".pdf") or data[:5] == b"%PDF-":
            # O1, default (b): the evidence text is the syllabus's text source (the .tex when both exist). A PDF is
            # never the evidence text, whatever its bytes happen to decode as.
            findings.append(_finding("SOURCE_NOT_TEXT", "sources.syllabus",
                                     "the bound syllabus is a PDF; quotes are verified against the syllabus's text "
                                     "source (its .tex when one exists), never a PDF"))
        elif third and (str(syl.get("path")).lower().endswith(".docx") or data[:4] == WORD_PACKAGE_MAGIC):
            # T1: a Word file is never itself the evidence text either; it enters only through a recorded conversion.
            findings.append(_finding("SOURCE_NOT_TEXT", "sources.syllabus",
                                     "the bound syllabus is a Word package; quotes are verified against its "
                                     "recorded conversion's text, never the Word file"))
        else:
            try:
                text = data.decode("utf-8")
            except UnicodeDecodeError:
                findings.append(_finding("SOURCE_NOT_UTF8", "sources.syllabus",
                                         "the bound syllabus is not strict UTF-8 text, the one representation "
                                         "this grammar admits"))
            else:
                if third and "�" in text:
                    findings.append(_finding("SOURCE_REPLACEMENT_CHARACTER", "sources.syllabus",
                                             "the bound text carries U+FFFD, the mark of a byte its conversion could "
                                             "not read; in this edition the evidence text carries none"))
                out.update(syllabus_role=syl.get("role"), syllabus_path=syl.get("path"),
                           syllabus_sha256=syl.get("sha256"), text=text, normalized=normalize_quote(text))
    if third and isinstance(syl, dict) and isinstance(syl.get("conversion"), dict) \
            and not conversion_problems(syl.get("conversion")):
        findings.extend(_conversion_bytes(syl["conversion"], input_root, data, actual))
    reading = record.get("reading")
    if third and isinstance(reading, dict) and not reading_problems(reading):
        consent = reading["consent"]
        consent_data, consent_digest = _read_bound(input_root, consent.get("path"), None)
        if consent_data is None:
            findings.append(_finding("READING_CONSENT_MISSING", "reading.consent.path",
                                     "no consent record at %s under the input root" % consent.get("path")))
        elif consent_digest != consent.get("sha256"):
            findings.append(_finding("READING_CONSENT_DIGEST", "reading.consent.sha256",
                                     "the consent record hashes to %s... and the record binds %s..."
                                     % (consent_digest[:12], str(consent.get("sha256"))[:12])))
    sched = srcs.get("schedule_calendar")
    if isinstance(sched, dict) and not _safe_rel(sched.get("path")) \
            and SHA256_RX.match(str(sched.get("sha256") or "")):
        data, actual = _read_bound(input_root, sched.get("path"), overrides.get("schedule"))
        if data is None:
            findings.append(_finding("SOURCE_MISSING", "sources.schedule_calendar.path",
                                     "no schedule record at %s under the input root" % sched.get("path")))
        elif actual != sched.get("sha256"):
            findings.append(_finding("SOURCE_DIGEST", "sources.schedule_calendar.sha256",
                                     "the schedule record hashes to %s... and the record binds %s..."
                                     % (actual[:12], str(sched.get("sha256"))[:12])))
        else:
            try:
                parsed = yaml.safe_load(data.decode("utf-8"))
            except (UnicodeDecodeError, yaml.YAMLError) as exc:
                findings.append(_finding("SCHEDULE_INVALID", "sources.schedule_calendar",
                                         "the schedule record does not parse (%s)" % str(exc)[:160]))
            else:
                problems = _schedule_check.validate_record(parsed) if isinstance(parsed, dict) \
                    else ["the schedule record is not a mapping"]
                if problems:
                    findings.append(_finding("SCHEDULE_INVALID", "sources.schedule_calendar",
                                             "the canonical schedule checker refuses it: %s"
                                             % "; ".join(str(p) for p in problems[:3])))
                else:
                    out.update(schedule=parsed, schedule_path=sched.get("path"),
                               schedule_sha256=sched.get("sha256"))
    return out, findings


# --- grammar 0.3.0 (T1, T3): the conversion block and the reading block ---------------------------------------------
def _short_text(value, hi=200):
    return isinstance(value, str) and 1 <= len(value) <= hi and value == normalize_quote(value)


def _size(value, lo=0):
    return _is_int(value) and value >= lo


def conversion_problems(block):
    """Everything wrong with the SHAPE of one `sources.syllabus.conversion` block (T1): closed keys, types and the
    format vocabulary, and since contract 0.4.0 the one optional entry, `pdf_stand_ins`, by its own rule. Empty list =
    sound. The files it names are measured separately (_conversion_bytes)."""
    if not isinstance(block, dict):
        return ["the conversion block is a mapping"]
    problems = []
    extra = sorted(str(k) for k in block if k not in CONVERSION_KEYS + CONVERSION_OPTIONAL_KEYS)
    missing = [k for k in CONVERSION_KEYS if k not in block]
    if extra or missing:
        problems.append("the conversion block's keys are exactly %s, with optionally %s (extra %s, missing %s)"
                        % (list(CONVERSION_KEYS), list(CONVERSION_OPTIONAL_KEYS), extra, missing))
    if "pdf_stand_ins" in block:
        # contract 0.4.0 (T1): the PDF stand-ins' own shape rule, and a PDF original only
        stand_ins = block.get("pdf_stand_ins")
        if not isinstance(stand_ins, dict) or sorted(str(k) for k in stand_ins) != sorted(PDF_STAND_INS_KEYS) \
                or not all(_size(stand_ins.get(k)) for k in PDF_STAND_INS_KEYS):
            problems.append("conversion.pdf_stand_ins is a mapping of exactly %s, each a nonnegative integer"
                            % list(PDF_STAND_INS_KEYS))
        if not (isinstance(block.get("original"), dict) and block["original"].get("format") == "pdf"):
            problems.append("conversion.pdf_stand_ins is recorded for a PDF original only")
    original, converter, output = block.get("original"), block.get("converter"), block.get("output")
    for name, value, keys in (("original", original, CONVERSION_ORIGINAL_KEYS),
                              ("converter", converter, CONVERSION_CONVERTER_KEYS),
                              ("output", output, CONVERSION_OUTPUT_KEYS)):
        if name in block and (not isinstance(value, dict) or sorted(str(k) for k in value) != sorted(keys)):
            problems.append("conversion.%s is a mapping of exactly %s" % (name, list(keys)))
    if isinstance(original, dict):
        if _safe_rel(original.get("path")):
            problems.append("conversion.original.path %s" % _safe_rel(original.get("path")))
        if not SHA256_RX.match(str(original.get("sha256") or "")):
            problems.append("conversion.original.sha256 is 64 lowercase hex")
        if not _size(original.get("size"), 1):
            problems.append("conversion.original.size is a positive integer")
        if original.get("format") not in CONVERSION_FORMATS:
            problems.append("conversion.original.format is one of %s" % list(CONVERSION_FORMATS))
    if isinstance(converter, dict):
        for key in CONVERSION_CONVERTER_KEYS:
            if not _short_text(converter.get(key)):
                problems.append("conversion.converter.%s is 1..200 characters of normalized text" % key)
    if isinstance(output, dict):
        if not SHA256_RX.match(str(output.get("sha256") or "")):
            problems.append("conversion.output.sha256 is 64 lowercase hex")
        if not _size(output.get("size")):
            problems.append("conversion.output.size is a nonnegative integer")
    if "byte_order_mark_removed" in block and not isinstance(block.get("byte_order_mark_removed"), bool):
        problems.append("conversion.byte_order_mark_removed is true or false")
    return problems


def _conversion_bytes(block, input_root, data, actual):
    """T1: the original's byte copy is present with its digest and size, and the output's digest and size are the
    bound text's own (as measured here, so a re-hashed record cannot agree with itself)."""
    findings = []
    original, output = block["original"], block["output"]
    raw, digest = _read_bound(input_root, original["path"], None)
    if raw is None:
        findings.append(_finding("CONVERSION_ORIGINAL_MISSING", "sources.syllabus.conversion.original.path",
                                 "no byte copy of the original at %s under the input root" % original["path"]))
    elif digest != original["sha256"] or len(raw) != original["size"]:
        findings.append(_finding("CONVERSION_ORIGINAL_DIGEST", "sources.syllabus.conversion.original",
                                 "the original's byte copy hashes to %s... (%d bytes) and the record states %s... "
                                 "(%s bytes)" % (digest[:12], len(raw), original["sha256"][:12], original["size"])))
    if data is not None and (output["sha256"] != actual or output["size"] != len(data)):
        findings.append(_finding("CONVERSION_OUTPUT_DIGEST", "sources.syllabus.conversion.output",
                                 "the conversion's output is %s... (%s bytes) and the bound text is %s... (%d bytes); "
                                 "the bound text is the conversion's own output" % (
                                     output["sha256"][:12], output["size"], actual[:12], len(data))))
    return findings


def reading_problems(reading):
    """Everything wrong with the SHAPE of one `reading` block (T3). Empty list = sound."""
    if not isinstance(reading, dict):
        return ["the reading block is a mapping"]
    problems = []
    extra = sorted(str(k) for k in reading if k not in READING_KEYS)
    missing = [k for k in READING_KEYS if k not in reading]
    if extra or missing:
        problems.append("the reading block's keys are exactly %s (extra %s, missing %s)"
                        % (list(READING_KEYS), extra, missing))
    consent = reading.get("consent")
    if not isinstance(consent, dict) or sorted(str(k) for k in consent) != sorted(READING_CONSENT_KEYS):
        problems.append("reading.consent is a mapping of exactly %s" % list(READING_CONSENT_KEYS))
    else:
        if _safe_rel(consent.get("path")):
            problems.append("reading.consent.path %s" % _safe_rel(consent.get("path")))
        if not SHA256_RX.match(str(consent.get("sha256") or "")):
            problems.append("reading.consent.sha256 is 64 lowercase hex")
    if not (_is_int(reading.get("attempt")) and 1 <= reading.get("attempt") <= READING_MAX_ATTEMPTS):
        problems.append("reading.attempt is an integer 1..%d" % READING_MAX_ATTEMPTS)
    for key in ("route", "setting"):
        if not _short_text(reading.get(key)):
            problems.append("reading.%s is 1..200 characters of normalized text" % key)
    return problems


def proposal_basis_problem(basis):
    """None when a proposal's basis is {quotes: [1..4 non-empty quotes of at most 1200 characters]} or {absent: true}
    (the syllabus does not say); otherwise the reason (T2)."""
    if not isinstance(basis, dict) or len(basis) != 1 or next(iter(basis)) not in PROPOSAL_BASIS_KEYS:
        return "a proposal's basis is exactly one of {quotes: [...]} or {absent: true}"
    if "absent" in basis:
        return None if basis["absent"] is True else "basis.absent is true: the syllabus does not say"
    quotes = basis.get("quotes")
    if not isinstance(quotes, list) or not 1 <= len(quotes) <= 4 \
            or not all(isinstance(q, str) and q.strip() and len(q) <= 1200 for q in quotes):
        return "basis.quotes is a list of 1..4 non-empty quotes of at most 1200 characters"
    return None


# =====================================================================================================
# GRAMMAR - the closed record shape
# =====================================================================================================
def _closed(mapping, required, optional, where, findings):
    have = set(str(k) for k in mapping)
    for k in sorted(have - set(required) - set(optional)):
        findings.append(_finding("UNKNOWN_KEY", where, "key %r is not in the closed grammar" % k))
    for k in required:
        if k not in mapping:
            findings.append(_finding("MISSING_KEY", where, "required key %r is absent" % k))


def _grammar(record, findings):
    """The top-level shape. Returns False when the record is not worth reading further."""
    if not isinstance(record, dict):
        findings.append(_finding("NOT_A_RECORD", "record", "the record is not a mapping"))
        return False
    if record.get("schema_type") != SCHEMA:
        findings.append(_finding("SCHEMA", "schema_type", "schema_type %r is not %s"
                                 % (record.get("schema_type"), SCHEMA)))
        return False
    third = _third(record)
    if third:
        _closed(record, TOP_REQUIRED_THIRD, TOP_OPTIONAL_THIRD, "record", findings)
    else:
        _closed(record, TOP_REQUIRED, TOP_OPTIONAL, "record", findings)
    if str(record.get("grammar_version")) not in GRAMMAR_VERSIONS:
        findings.append(_finding("GRAMMAR_VERSION", "grammar_version", "grammar_version %r is not one of %s"
                                 % (record.get("grammar_version"), list(GRAMMAR_VERSIONS))))
    if not RECORD_ID_RX.match(str(record.get("record_id") or "")):
        findings.append(_finding("RECORD_ID", "record_id", "record_id %r is not coi-<slug>" % record.get("record_id")))
    if not _is_int(record.get("revision")) or record.get("revision") < 1:
        findings.append(_finding("REVISION", "revision", "revision must be an integer >= 1"))
    if record.get("scope") not in SCOPES:
        findings.append(_finding("SCOPE_NOT_ADMITTED", "scope",
                                 "scope %r is not admitted; a record is a synthetic_fixture or an ordinary "
                                 "offering's reading" % record.get("scope")))
    authority = record.get("grants_no_authority")
    if not isinstance(authority, dict) or set(authority) != set(AUTHORITY_KEYS) \
            or any(authority.get(k) is not False for k in AUTHORITY_KEYS):
        findings.append(_finding("AUTHORITY_CLAIM", "grants_no_authority",
                                 "grants_no_authority must carry exactly %s, every one false; the record is "
                                 "evidence of a reading and grants nothing" % list(AUTHORITY_KEYS)))
    if "notes" in record and not (isinstance(record.get("notes"), str) and len(record["notes"]) <= 2000):
        findings.append(_finding("VALUE_TYPE", "notes", "notes are one string of at most 2000 characters"))
    for _cls, section, _idk in _sections(record):
        if not isinstance(record.get(section), list):
            findings.append(_finding("VALUE_TYPE", section, "%s must be a list (possibly empty)" % section))
    if third and "reading" in record:
        for problem in reading_problems(record.get("reading")):
            findings.append(_finding("READING_PROVENANCE", "reading", problem))
    srcs = record.get("sources")
    if not isinstance(srcs, dict):
        findings.append(_finding("VALUE_TYPE", "sources", "sources must be a mapping"))
    else:
        _closed(srcs, SOURCES_KEYS, (), "sources", findings)
        syl = srcs.get("syllabus")
        if not isinstance(syl, dict):
            findings.append(_finding("VALUE_TYPE", "sources.syllabus", "the syllabus binding is a mapping"))
        else:
            _closed(syl, SYLLABUS_KEYS, SYLLABUS_OPTIONAL_THIRD if third else (), "sources.syllabus", findings)
            if third and "conversion" in syl:
                for problem in conversion_problems(syl.get("conversion")):
                    findings.append(_finding("CONVERSION_FORM", "sources.syllabus.conversion", problem))
            if syl.get("role") not in SYLLABUS_ROLES:
                findings.append(_finding("SYLLABUS_ROLE", "sources.syllabus.role",
                                         "role %r is not one of %s" % (syl.get("role"), list(SYLLABUS_ROLES))))
            reason = _safe_rel(syl.get("path"))
            if reason:
                findings.append(_finding("SOURCE_PATH", "sources.syllabus.path", "the path %s" % reason))
            if not SHA256_RX.match(str(syl.get("sha256") or "")):
                findings.append(_finding("VALUE_TYPE", "sources.syllabus.sha256", "sha256 is 64 lowercase hex"))
            if syl.get("encoding") != "utf-8":
                findings.append(_finding("VALUE_TYPE", "sources.syllabus.encoding",
                                         "encoding must be utf-8, the one text representation admitted"))
        sched = srcs.get("schedule_calendar")
        if sched is not None:
            if not isinstance(sched, dict):
                findings.append(_finding("VALUE_TYPE", "sources.schedule_calendar", "null or a mapping"))
            else:
                _closed(sched, SCHEDULE_KEYS, (), "sources.schedule_calendar", findings)
                reason = _safe_rel(sched.get("path"))
                if reason:
                    findings.append(_finding("SOURCE_PATH", "sources.schedule_calendar.path", "the path %s" % reason))
                if not SHA256_RX.match(str(sched.get("sha256") or "")):
                    findings.append(_finding("VALUE_TYPE", "sources.schedule_calendar.sha256",
                                             "sha256 is 64 lowercase hex"))
    return True


def _entries(record, findings):
    """{id: (class, entry)} over every section, in record order, refusing duplicates and malformed ids."""
    index, order = {}, []
    for cls, section, idk in _sections(record):
        items = record.get(section) if isinstance(record.get(section), list) else []
        for n, entry in enumerate(items):
            where = "%s[%d]" % (section, n)
            if not isinstance(entry, dict):
                findings.append(_finding("VALUE_TYPE", where, "an entry is a mapping"))
                continue
            eid = entry.get(idk)
            if not isinstance(eid, str) or not ENTRY_ID_RX.match(eid):
                findings.append(_finding("ENTRY_ID", where, "%s %r is not a valid entry id" % (idk, eid)))
                continue
            if eid in index:
                findings.append(_finding("DUPLICATE_ID", eid, "id %r is used twice; ids are unique across all "
                                         "entry kinds" % eid))
                continue
            index[eid] = (cls, entry)
            order.append(eid)
    return index, order


def _admission_code(cls, field):
    spec = FIELDS[field]
    if cls == "default":
        return "FIELD_NEVER_DEFAULTED"
    if cls == "interpretation" and spec["never_inferred"]:
        return "FIELD_NEVER_INFERRED"
    if cls == "fact" and spec["type"] in ("enum", "free_text", "positive_int") + STRUCTURED_TYPES:
        return "FACT_NOT_ADMITTED_FOR_FIELD"
    return "CLASS_NOT_ADMITTED_FOR_FIELD"


def _proposal_grammar(eid, e, findings):
    """T2: one proposal's closed shape. A proposal names a field a decision may set without an `about`, holds a value
    of that field's shape and the words a card shows, and rests on syllabus quotes or on the syllabus's silence."""
    if e.get("classification") not in CLASSIFICATIONS:
        findings.append(_finding("VALUE_TYPE", eid, "classification %r is not one of %s"
                                 % (e.get("classification"), list(CLASSIFICATIONS))))
    field = e.get("field")
    if field not in FIELDS:
        findings.append(_finding("UNKNOWN_FIELD", eid, "field %r is not in the named-field vocabulary" % field))
    else:
        spec = FIELDS[field]
        if "decision" not in spec["classes"] or spec["about"]:
            findings.append(_finding("CLASS_NOT_ADMITTED_FOR_FIELD", eid,
                                     "a proposal may name only a field a decision sets without an about; %s admits %s"
                                     "%s" % (field, list(spec["classes"]), " and is about another entry"
                                             if spec["about"] else "")))
        shape = value_shape_problem(field, e.get("value"))
        if shape == "PLACEHOLDER":
            findings.append(_finding("PLACEHOLDER_IDENTIFIER", eid,
                                     "%r carries a placeholder; a missing or pending catalog number is an open "
                                     "question, never a value" % e.get("value")))
        elif shape:
            findings.append(_finding("VALUE_TYPE", eid, "%s: %s" % (field, shape)))
    if not (isinstance(e.get("words"), str) and e["words"].strip() and len(e["words"]) <= 1200):
        findings.append(_finding("VALUE_TYPE", eid, "words are the words a card shows, 1..1200 characters"))
    problem = proposal_basis_problem(e.get("basis"))
    if problem:
        findings.append(_finding("PROPOSAL_BASIS", eid, problem))
    if "answers" in e and not (isinstance(e.get("answers"), str) and e["answers"].strip()):
        findings.append(_finding("VALUE_TYPE", eid, "answers names one question id"))


def _entry_grammar(index, order, findings, third=False):
    """Per-entry closed keys, fields, classes, value shapes, and modes. Returns the ids safe to read on. `third` is
    whether the record declares the third edition, whose decisions may also name a proposal they dispose of."""
    sound = set()
    for eid in order:
        cls, e = index[eid]
        required, optional = ENTRY_KEYS[cls]
        if third and cls == "decision":
            optional = optional + DECISION_KEYS_THIRD
        before = len(findings)
        _closed(e, required, optional, eid, findings)
        if cls in VALUE_CLASSES:
            if e.get("classification") not in CLASSIFICATIONS:
                findings.append(_finding("VALUE_TYPE", eid, "classification %r is not one of %s"
                                         % (e.get("classification"), list(CLASSIFICATIONS))))
            field = e.get("field")
            if cls == "decision" and field is None:
                if "value" in e:
                    findings.append(_finding("DECISION_VALUE_PAIR", eid, "a decision stating a value names its "
                                             "field"))
            elif field not in FIELDS:
                findings.append(_finding("UNKNOWN_FIELD", eid, "field %r is not in the named-field vocabulary"
                                         % field))
            else:
                spec = FIELDS[field]
                if cls not in spec["classes"]:
                    findings.append(_finding(_admission_code(cls, field), eid,
                                             "a %s may not assert %s (admitted: %s)"
                                             % (cls, field, list(spec["classes"]))))
                if cls == "decision" and "value" not in e:
                    findings.append(_finding("DECISION_VALUE_PAIR", eid, "a decision naming a field states its "
                                             "value, and one stating a value names its field"))
                else:
                    shape = value_shape_problem(field, e.get("value"))
                    if shape == "PLACEHOLDER":
                        findings.append(_finding("PLACEHOLDER_IDENTIFIER", eid,
                                                 "%r carries a placeholder; a missing or pending catalog number "
                                                 "is an open question, never a value" % e.get("value")))
                    elif shape:
                        findings.append(_finding("VALUE_TYPE", eid, "%s: %s" % (field, shape)))
                if spec["about"]:
                    if "about" not in e:
                        findings.append(_finding("ABOUT_REQUIRED", eid, "%s names the fact it is about" % field))
                elif "about" in e:
                    findings.append(_finding("ABOUT_NOT_ADMITTED", eid, "%s is not about another entry" % field))
            if cls == "interpretation":
                mode = e.get("mode")
                want = FIELD_MODES.get(field, "reading")
                if mode not in INTERPRETATION_MODES or mode != want:
                    findings.append(_finding("MODE", eid, "an interpretation of %s is mode %r (found %r)"
                                             % (field, want, mode)))
                basis = e.get("basis")
                if not isinstance(basis, list) or not basis:
                    findings.append(_finding("BASIS_REQUIRED", eid, "an interpretation names a non-empty basis"))
            if cls == "fact":
                has_ev, has_rf = "evidence" in e, "record_field" in e
                if has_ev == has_rf:
                    findings.append(_finding("FACT_EVIDENCE_FORM", eid, "a fact carries exactly one of evidence "
                                             "(syllabus quotes) or record_field (a bound schedule field)"))
                if has_ev:
                    ev = e.get("evidence")
                    if not isinstance(ev, list) or not (1 <= len(ev) <= 4) \
                            or not all(isinstance(q, str) and q.strip() and len(q) <= 1200 for q in ev):
                        findings.append(_finding("VALUE_TYPE", eid, "evidence is a list of 1..4 non-empty quotes"))
                if has_rf:
                    rf = e.get("record_field")
                    if not isinstance(rf, dict) or set(rf) != set(RECORD_FIELD_KEYS) \
                            or rf.get("source") != "schedule_calendar" \
                            or RECORD_FIELD_SOURCES.get(field) != rf.get("field"):
                        findings.append(_finding("RECORD_FIELD_MISMATCH", eid,
                                                 "record_field is {source: schedule_calendar, field: %r} for %s"
                                                 % (RECORD_FIELD_SOURCES.get(field), field)))
                if "conversion" in e and (field != "course.label" or e.get("conversion") not in CONVERSIONS):
                    findings.append(_finding("CONVERSION_NOT_ADMITTED", eid,
                                             "the only permitted conversion is subject_number_separator, and only "
                                             "for course.label"))
                if "conversion" in e and field == "course.label" and not SUBJECT_NUMBER_RX.match(str(e.get("value"))):
                    findings.append(_finding("CONVERSION_NOT_ADMITTED", eid,
                                             "the separator conversion admits only SUBJECT<space or hyphen>NUMBER"))
            if cls == "default":
                src = e.get("source")
                if not isinstance(src, dict) or set(src) != set(DEFAULT_SOURCE_KEYS):
                    findings.append(_finding("DEFAULT_SOURCE", eid, "source is {path, sha256, key}"))
            if cls == "decision":
                if e.get("status") != ANSWERED:
                    findings.append(_finding("DECISION_STATUS", eid, "a recorded decision has status %s; anything "
                                             "not yet decided is a question" % ANSWERED))
                if non_human_author(e.get("decided_by")):
                    findings.append(_finding("NON_HUMAN_DECIDER", eid, "decided_by %r is not a named human "
                                             "(authoring_draft_grant.non_human_author)" % e.get("decided_by")))
                if _date(e.get("decided_on")) is None:
                    findings.append(_finding("DECISION_DATE", eid, "decided_on is a quoted ISO date"))
                if not _text(e.get("statement"), 1, 400):
                    findings.append(_finding("VALUE_TYPE", eid, "statement is 1..400 characters of normalized text"))
                if not (isinstance(e.get("words"), str) and e["words"].strip() and len(e["words"]) <= 1200):
                    findings.append(_finding("VALUE_TYPE", eid, "words are the decider's verbatim words"))
                for key in ("departs_from", "answers", "disposes", "basis", "quotes"):
                    if key in e and not (isinstance(e.get(key), list) and e[key]
                                         and all(isinstance(x, str) and x.strip() for x in e[key])):
                        findings.append(_finding("VALUE_TYPE", eid, "%s is a non-empty list of strings" % key))
                if field is None and not e.get("answers") and not e.get("disposes"):
                    findings.append(_finding("DECISION_EMPTY", eid, "a decision sets a field, answers a question, "
                                             "or disposes of a gap"))
                if third and ("from_proposal" in e or "proposal_disposition" in e):
                    # T2: a decision that disposes of a proposal names it, says how, and sets the proposal's field
                    if "from_proposal" not in e or "proposal_disposition" not in e:
                        findings.append(_finding("PROPOSAL_DISPOSITION", eid, "a decision names its proposal in "
                                                 "from_proposal together with its proposal_disposition"))
                    if "from_proposal" in e and not (isinstance(e.get("from_proposal"), str)
                                                     and e["from_proposal"].strip()):
                        findings.append(_finding("VALUE_TYPE", eid, "from_proposal names one proposal id"))
                    if "proposal_disposition" in e and e.get("proposal_disposition") not in PROPOSAL_DISPOSITIONS:
                        findings.append(_finding("PROPOSAL_DISPOSITION", eid, "proposal_disposition is one of %s"
                                                 % list(PROPOSAL_DISPOSITIONS)))
                    if field is None:
                        findings.append(_finding("PROPOSAL_DISPOSITION", eid, "a decision that disposes of a "
                                                 "proposal sets the proposal's field"))
        if cls == "proposal":
            _proposal_grammar(eid, e, findings)
        if cls == "question":
            if e.get("triage") not in TRIAGES:
                findings.append(_finding("VALUE_TYPE", eid, "triage is one of %s" % list(TRIAGES)))
            if e.get("status") not in OPEN_QUESTION_STATUSES + (ANSWERED,):
                findings.append(_finding("VALUE_TYPE", eid, "status is a human_decision_trace status"))
            if not _text(e.get("question"), 1, 400):
                findings.append(_finding("VALUE_TYPE", eid, "question is 1..400 characters of normalized text"))
            concerns = e.get("concerns")
            if not isinstance(concerns, dict) or len(concerns) != 1 or \
                    not (isinstance(concerns.get("fields"), list) and concerns["fields"]) and \
                    not isinstance(concerns.get("gap"), str):
                findings.append(_finding("QUESTION_TARGET", eid, "concerns is {fields: [...]} or {gap: <gap id>}"))
            elif "fields" in concerns:
                for f in concerns["fields"]:
                    if f not in FIELDS and f not in PSEUDO_FIELDS:
                        findings.append(_finding("QUESTION_TARGET", eid, "concerns an unknown field %r" % f))
            if "blocks" in e and not (isinstance(e["blocks"], list) and all(b in DESTINATIONS for b in e["blocks"])):
                findings.append(_finding("VALUE_TYPE", eid, "blocks lists destinations from %s" % list(DESTINATIONS)))
            if e.get("status") == "deferred_with_reason" and not _text(e.get("reason"), 1, 400):
                findings.append(_finding("QUESTION_REASON_REQUIRED", eid, "a deferred question states its reason"))
        if cls == "gap":
            if e.get("workflow") not in DESTINATIONS:
                findings.append(_finding("GAP_WORKFLOW", eid, "workflow is one of %s" % list(DESTINATIONS)))
            if e.get("disposition") not in GAP_DISPOSITIONS:
                findings.append(_finding("VALUE_TYPE", eid, "disposition is one of %s" % list(GAP_DISPOSITIONS)))
            if not _text(e.get("harness_rule"), 1, 400):
                findings.append(_finding("VALUE_TYPE", eid, "harness_rule names the rule that refuses it"))
            req = e.get("requirement")
            if not isinstance(req, list) or not req or not all(isinstance(x, str) for x in req):
                findings.append(_finding("GAP_REQUIREMENT", eid, "requirement lists the facts the syllabus states"))
        if len(findings) == before:
            sound.add(eid)
    return sound


# =====================================================================================================
# REFERENCES, CYCLES, CLASSIFICATION
# =====================================================================================================
def _ref_rules(cls, e):
    """[(key, ids, admitted target classes, target field filter or None)] for one entry's references."""
    field = e.get("field")
    about_fields = FIELDS.get(field, {}).get("about") if field in FIELDS else None
    rules = []
    if "about" in e and about_fields:
        rules.append(("about", [e.get("about")], ("fact",), about_fields))
    if cls == "interpretation":
        rules.append(("basis", e.get("basis") or [], ("fact", "interpretation", "decision"), None))
    if cls == "decision":
        rules.append(("basis", e.get("basis") or [], ("fact", "interpretation", "decision"), None))
        rules.append(("departs_from", e.get("departs_from") or [], ("fact",), None))
        rules.append(("answers", e.get("answers") or [], ("question",), None))
        rules.append(("disposes", e.get("disposes") or [], ("gap",), None))
    if cls == "question" and isinstance(e.get("concerns"), dict) and "gap" in e["concerns"]:
        rules.append(("concerns.gap", [e["concerns"]["gap"]], ("gap",), None))
    if cls == "proposal" and isinstance(e.get("answers"), str):
        rules.append(("answers", [e.get("answers")], ("question",), None))
    if cls == "gap":
        rules.append(("requirement", e.get("requirement") or [], ("fact",), None))
        if e.get("decision") is not None:
            rules.append(("decision", [e.get("decision")], ("decision",), None))
    return rules


def _references(index, order, sound, findings):
    for eid in order:
        if eid not in sound:
            continue
        cls, e = index[eid]
        for key, ids, admitted, field_filter in _ref_rules(cls, e):
            for rid in ids:
                if rid not in index:
                    findings.append(_finding("DANGLING_REFERENCE", eid, "%s names %r, which no entry in this "
                                             "record carries" % (key, rid)))
                    continue
                rcls, rentry = index[rid]
                if rcls not in admitted or (field_filter and rentry.get("field") not in field_filter):
                    findings.append(_finding("REFERENCE_CLASS_NOT_ADMITTED", eid,
                                             "%s names %r, a %s%s; admitted: %s%s"
                                             % (key, rid, rcls, (" of %s" % rentry.get("field"))
                                                if rentry.get("field") else "", list(admitted),
                                                (" of %s" % list(field_filter)) if field_filter else "")))
                if rid == eid:
                    findings.append(_finding("DEPENDENCY_CYCLE", eid, "an entry cannot depend on itself"))


def value_dependencies(index, eid):
    """The value dependencies of one entry: basis, about, and departs_from (what its value rests on)."""
    cls, e = index[eid]
    deps = []
    if cls in ("interpretation", "decision"):
        deps += list(e.get("basis") or [])
    if e.get("about") is not None:
        deps.append(e.get("about"))
    if cls == "decision":
        deps += list(e.get("departs_from") or [])
    return [d for d in deps if isinstance(d, str) and d in index and index[d][0] in VALUE_CLASSES]


def _cycles(index, order, findings):
    state, found = {}, []

    def visit(node, path):
        state[node] = 1
        for dep in value_dependencies(index, node):
            if state.get(dep) == 1:
                cyc = path[path.index(dep):] + [dep] if dep in path else [node, dep]
                found.append(cyc)
            elif state.get(dep) is None:
                visit(dep, path + [dep])
        state[node] = 2

    for eid in order:
        if index[eid][0] in VALUE_CLASSES and state.get(eid) is None:
            visit(eid, [eid])
    for cyc in found:
        findings.append(_finding("DEPENDENCY_CYCLE", cyc[0], "the dependencies form a cycle: %s" % " -> ".join(cyc)))
    return bool(found)


def closure(index, ids, support=None):
    """Every entry reachable from `ids` through value dependencies, the ids themselves included, sorted. With `support`
    (the admitted source-support relation, V01-003 C1) the walk also follows each entry's supporting facts, so a value
    reached through an intermediate confirmation keeps the facts that support it."""
    seen, stack = set(), [i for i in ids if i in index]
    while stack:
        node = stack.pop()
        if node in seen:
            continue
        seen.add(node)
        stack.extend(value_dependencies(index, node))
        if support:
            stack.extend(support.get(node) or ())
    return sorted(seen)


def entry_support(index, order, sound):
    """V01-003 C1: the ADMITTED SOURCE-SUPPORT RELATION between entries. A sound interpretation, default, or decision
    that asserts a value is supported by every sound FACT on the same named field and the same `about` whose value
    equals its own, in record order - the relation the resolution's `support` already records for the governing
    entries, made an entry-level dependency so that whatever depends on the entry depends on its supporting facts too.
    A fact supports itself and carries no support edge, so the relation adds no cycle (coalesced identical facts are
    peers, not dependencies of each other). An entry of another field or `about` that merely shares a value or words
    is not related. Returns {entry id: [fact ids]} for the entries that have support."""
    facts = {}
    for eid in order:
        cls, e = index[eid]
        if eid in sound and cls == "fact" and e.get("field") in FIELDS and "value" in e:
            facts.setdefault((e["field"], e.get("about")), []).append(eid)
    out = {}
    for eid in order:
        cls, e = index[eid]
        if eid not in sound or cls not in ("interpretation", "default", "decision") \
                or e.get("field") not in FIELDS or "value" not in e:
            continue
        matching = [f for f in facts.get((e["field"], e.get("about")), []) if index[f][1].get("value") == e.get("value")]
        if matching:
            out[eid] = matching
    return out


def _own_class(entry):
    return entry.get("classification") if entry.get("classification") in CLASSIFICATIONS else CLASSIFICATIONS[-1]


def derivation_classes(index, order, support):
    """V01-003 C1: the classification a DERIVATION enforces for every value entry - the most restrictive declared class
    over its whole closure through basis, about, departs_from, and the admitted source-support relation. Record
    admission keeps reading the explicit dependencies alone (CLASSIFICATION_DOWNGRADE, the span rule): the support
    relation is inferred by this module, not asserted by the author, so a restrictive implicit dependency refuses where
    a destination would carry the value (PRIVATE_DEPENDENCY), not at admission."""
    return {eid: _max_class(*[_own_class(index[o][1]) for o in closure(index, [eid], support)])
            for eid in order if index[eid][0] in VALUE_CLASSES}


def _classification(index, order, findings):
    """Effective classification of every value entry: the most restrictive of its own and every dependency's.
    Declaring less than a dependency carries is a downgrade, and an approval status changes nothing."""
    effective = {}

    def eff(node, guard):
        if node in effective:
            return effective[node]
        _cls, e = index[node]
        own = e.get("classification") if e.get("classification") in CLASSIFICATIONS else CLASSIFICATIONS[-1]
        if node in guard:
            # a dependency cycle (already refused as DEPENDENCY_CYCLE) is broken at the repeated entry, so the
            # cycle does not also manufacture classification findings of its own
            return own
        result = _max_class(own, *[eff(d, guard | {node}) for d in value_dependencies(index, node)])
        effective[node] = result
        return result

    for eid in order:
        cls, e = index[eid]
        if cls not in VALUE_CLASSES:
            continue
        field = e.get("field")
        declared = e.get("classification")
        if field in FIELDS and FIELDS[field]["inherent"] and declared in CLASSIFICATIONS \
                and _rank(declared) < _rank(FIELDS[field]["inherent"]):
            findings.append(_finding("CLASSIFICATION_INCONSISTENT", eid,
                                     "%s is %s by kind; this entry declares %s" % (field, FIELDS[field]["inherent"],
                                                                                   declared)))
        if declared in CLASSIFICATIONS:
            strongest = _max_class(*[eff(d, frozenset({eid})) for d in value_dependencies(index, eid)]) \
                if value_dependencies(index, eid) else CLASSIFICATIONS[0]
            if _rank(declared) < _rank(strongest):
                private = [d for d in closure(index, value_dependencies(index, eid))
                           if index[d][1].get("classification") == strongest]
                findings.append(_finding("CLASSIFICATION_DOWNGRADE", eid,
                                         "declares %s but depends on %s material (%s); a paraphrase, a transform, "
                                         "or an approval is not declassification authority"
                                         % (declared, strongest, ", ".join(private[:4]))))
        eff(eid, frozenset())
    return effective


# =====================================================================================================
# EVIDENCE - quote occurrence and typed corroboration per entry
# =====================================================================================================
def _evidence(record, index, order, sound, sources, repo_root, findings):
    """Verify quotes, typed values, schedule fields, decision words, and default sources. Returns
    {entry id: [corroborating normalized quotes]}, {entry id: [(start, end) spans in the syllabus text]}, and
    {decision id: [(attached quote, reason it is not evidence)]}. Identical quotes repeated in one entry coalesce; one
    percentage in the syllabus binds one component. A decision's corroborating quotes are its ELIGIBLE attached quotes
    (V01-003 C4): quotes that occur in the bound text AND pass the same typed rule a fact's quote passes, on the
    decision's own field, value, and context. Its other occurring quotes stay recorded context, with their reasons."""
    corroborating, spans, weight_locations, refusals = {}, {}, {}, {}
    normalized = sources.get("normalized")
    for eid in order:
        if eid not in sound:
            continue
        cls, e = index[eid]
        field = e.get("field")
        if cls == "fact" and field in FIELDS:
            component = None
            if field == "assessment.weight" and e.get("about") in index:
                component = index[e["about"]][1].get("value")
            if "evidence" in e:
                if normalized is None:
                    continue
                quotes = []
                for q in (normalize_quote(q) for q in e.get("evidence") or []):
                    if q not in quotes:
                        quotes.append(q)
                ok_quotes, reasons, located = [], [], []
                for q in quotes:
                    where = quote_spans(normalized, q)
                    if not where:
                        findings.append(_finding("QUOTE_NOT_FOUND", eid, "quote %r does not occur in the bound "
                                                 "syllabus text (whitespace collapsed, case kept)" % q[:120]))
                        continue
                    located.extend(where)
                    if field == "assessment.weight":
                        ok, reason, offsets = weight_binding(e.get("value"), component, q)
                        if ok:
                            weight_locations.setdefault(eid, set()).update(
                                start + o for start, _end in where for o in offsets)
                    else:
                        ok, reason, _conv = corroborate(field, e.get("value"), q, conversion=e.get("conversion"),
                                                        component=component)
                    if ok:
                        ok_quotes.append(q)
                    elif reason:
                        reasons.append(reason)
                spans[eid] = located
                if located and not ok_quotes:
                    weekday = [r for r in reasons if r.startswith("WEEKDAY:")]
                    if weekday:
                        findings.append(_finding("WEEKDAY_DISAGREES", eid, weekday[0][len("WEEKDAY: "):]))
                    else:
                        findings.append(_finding("TYPED_VALUE_NOT_CORROBORATED", eid,
                                                 "%s %r: %s" % (field, e.get("value"),
                                                                "; ".join(reasons) or "no quote states it")))
                corroborating[eid] = ok_quotes
            elif "record_field" in e:
                schedule = sources.get("schedule")
                rf = e.get("record_field") or {}
                if schedule is None:
                    findings.append(_finding("RECORD_FIELD_MISMATCH", eid, "the fact reads the schedule record, "
                                             "and no schedule record is bound"))
                elif str(schedule.get(rf.get("field"))) != str(e.get("value")):
                    findings.append(_finding("RECORD_FIELD_MISMATCH", eid, "the bound schedule names %s %r and the "
                                             "fact says %r" % (rf.get("field"), schedule.get(rf.get("field")),
                                                               e.get("value"))))
                corroborating[eid] = []
        if cls == "decision":
            typed = field in FIELDS and "value" in e and FIELDS[field]["type"] in TYPED_FIELD_TYPES
            component = index[e["about"]][1].get("value") if e.get("about") in index else None
            if typed:
                words = normalize_quote(e.get("words") or "")
                ok, reason, _conv = corroborate(field, e.get("value"), words, component=component)
                if not ok:
                    findings.append(_finding("DECISION_WORDS_DO_NOT_STATE_VALUE", eid,
                                             "the decider's own words do not state %r for %s (%s)"
                                             % (e.get("value"), field, reason)))
            located, eligible, refused = [], [], []
            for q in e.get("quotes") or []:
                nq = normalize_quote(q)
                where = quote_spans(normalized or "", nq) if normalized is not None else []
                if normalized is not None and not where:
                    findings.append(_finding("QUOTE_NOT_FOUND", eid, "quote %r does not occur in the bound "
                                             "syllabus text" % nq[:120]))
                located.extend(where)
                if not where or nq in eligible or nq in [r for r, _why in refused]:
                    continue
                if not typed:
                    refused.append((nq, "an attached quote evidences only a typed value, and %s is not one"
                                    % (field if field in FIELDS else "a decision without a field")))
                    continue
                # C4: the SAME bounded typed rule a fact's quote passes, on the decision's own field, value, and context
                # (dates keep their role cue and weekday check); the decider's words and approval substitute for nothing
                ok, reason, _conv = corroborate(field, e.get("value"), nq, component=component)
                if ok:
                    eligible.append(nq)
                else:
                    reason = reason or "it does not state %r" % (e.get("value"),)
                    refused.append((nq, reason[len("WEEKDAY: "):] if reason.startswith("WEEKDAY: ") else reason))
            spans[eid] = located
            corroborating[eid] = eligible
            refusals[eid] = refused
        if cls == "proposal":
            # T2: a proposal evidences nothing and resolves nothing. Its quotes must occur in the bound text (so the card
            # can say "from the syllabus" truthfully), its text spans carry its class, and for a typed field its words
            # must state its value under the decision-words rule, so that a kept proposal yields valid decision words.
            basis = e.get("basis") if isinstance(e.get("basis"), dict) else {}
            located = []
            for q in basis.get("quotes") or []:
                nq = normalize_quote(q)
                where = quote_spans(normalized or "", nq) if normalized is not None else []
                if normalized is not None and not where:
                    findings.append(_finding("QUOTE_NOT_FOUND", eid, "quote %r does not occur in the bound "
                                             "syllabus text" % nq[:120]))
                located.extend(where)
            spans[eid] = located
            if field in FIELDS and FIELDS[field]["type"] in TYPED_FIELD_TYPES:
                words = normalize_quote(e.get("words") or "")
                ok, reason, _conv = corroborate(field, e.get("value"), words)
                if not ok:
                    findings.append(_finding("PROPOSAL_WORDS_DO_NOT_STATE_VALUE", eid,
                                             "the proposal's words do not state %r for %s (%s), so a kept proposal "
                                             "would not be valid decision words" % (e.get("value"), field, reason)))
        if cls == "default" and isinstance(e.get("source"), dict):
            _default_source(eid, e, repo_root, findings)
    _weight_reuse(index, order, weight_locations, findings)
    return corroborating, spans, refusals


def _weight_reuse(index, order, locations, findings):
    """One percentage in the bound syllabus binds ONE component (R1). Two weights about DIFFERENT components that rest
    on the same percentage occurrence would count it twice, so they refuse by name; weights about one component
    coalesce in the resolution instead."""
    claims = {}
    for eid in order:
        for location in sorted(locations.get(eid) or ()):
            claims.setdefault(location, []).append(eid)
    reported = set()
    for location in sorted(claims):
        ids = claims[location]
        components = sorted({str(index[w][1].get("about")) for w in ids})
        if len(components) > 1 and tuple(ids) not in reported:
            reported.add(tuple(ids))
            findings.append(_finding("WEIGHT_EVIDENCE_REUSED", ids[0],
                                     "%s rest on one and the same percentage in the syllabus text for different "
                                     "components (%s); one percentage binds one component, so the scheme would "
                                     "count it twice" % (", ".join(ids), ", ".join(components))))


def _dotted(mapping, key):
    node = mapping
    for part in str(key).split("."):
        if not isinstance(node, dict) or part not in node:
            return False, None
        node = node[part]
    return True, node


def _default_source(eid, e, repo_root, findings):
    src = e["source"]
    rel = str(src.get("path") or "")
    reason = _safe_rel(rel)
    if reason or rel.split("/")[0] not in DEFAULT_SOURCE_ROUTES:
        findings.append(_finding("DEFAULT_SOURCE", eid, "a default's source is a governed record under %s by a "
                                 "safe relative path" % list(DEFAULT_SOURCE_ROUTES)))
        return
    path = os.path.join(str(repo_root), *rel.split("/"))
    if not os.path.isfile(path):
        findings.append(_finding("DEFAULT_SOURCE", eid, "no governed record at %s" % rel))
        return
    actual = file_digest(path)
    if actual != src.get("sha256"):
        findings.append(_finding("DEFAULT_SOURCE", eid, "%s hashes to %s... and the default binds %s..."
                                 % (rel, actual[:12], str(src.get("sha256"))[:12])))
        return
    with open(path, encoding="utf-8") as fh:
        loaded = yaml.safe_load(fh)
    present, value = _dotted(loaded, src.get("key"))
    if not present or value != e.get("value"):
        findings.append(_finding("DEFAULT_SOURCE", eid, "%s says %r at %s and the default says %r"
                                 % (rel, value, src.get("key"), e.get("value"))))


def _span_conflicts(index, order, spans, effective, findings):
    """Classification attaches to syllabus TEXT: overlapping quotes with different effective classes refuse."""
    carriers = [eid for eid in order if spans.get(eid)]
    for n, a in enumerate(carriers):
        for b in carriers[n + 1:]:
            if effective.get(a) == effective.get(b):
                continue
            if any(s1 < e2 and s2 < e1 for s1, e1 in spans[a] for s2, e2 in spans[b]):
                findings.append(_finding("CLASSIFICATION_SPAN_CONFLICT", a,
                                         "%s (%s) and %s (%s) quote overlapping syllabus text; the same words "
                                         "cannot be both" % (a, effective.get(a), b, effective.get(b))))


# =====================================================================================================
# RESOLUTION - the mechanical precedence and conflict rules over named fields
# =====================================================================================================
def _assertions(index, order, sound):
    grouped = {}
    for eid in order:
        cls, e = index[eid]
        if eid not in sound or cls not in VALUE_CLASSES or e.get("field") not in FIELDS or "value" not in e:
            continue
        grouped.setdefault((e["field"], e.get("about")), []).append((cls, eid, e))
    return grouped


def _resolve(index, order, sound, findings):
    """{(field, about): resolution}. Single-valued: decision, else fact, else interpretation, else default,
    with every incompatible same-field assertion reported by name. Multi-valued: facts then decisions in record
    order; proposals apply only where neither exists."""
    resolution = {}
    for key, items in sorted(_assertions(index, order, sound).items(), key=lambda kv: (kv[0][0], str(kv[0][1]))):
        field, about = key
        spec = FIELDS[field]
        by = {c: [(eid, e) for cls, eid, e in items if cls == c] for c in VALUE_CLASSES}
        res = {"field": field, "about": about, "status": "resolved", "value": None, "governing": [],
               "class": None, "support": [], "displaced_defaults": [], "superseded": [], "not_applied": []}
        where = "%s%s" % (field, ("@" + about) if about else "")
        if spec["multi"]:
            values, seen = [], {}
            for c in ("fact", "decision"):
                for eid, e in by[c]:
                    canon = e.get("value")
                    if canon in seen:
                        findings.append(_finding("DUPLICATE_VALUE", eid, "%s repeats the value of %s"
                                                 % (where, seen[canon])))
                        continue
                    seen[canon] = eid
                    values.append((e.get("value"), eid, c))
            if values:
                res["not_applied"] = [eid for eid, _e in by["interpretation"]]
            else:
                for eid, e in by["interpretation"]:
                    if e.get("value") in seen:
                        findings.append(_finding("DUPLICATE_VALUE", eid, "%s repeats a proposal" % where))
                        continue
                    seen[e.get("value")] = eid
                    values.append((e.get("value"), eid, "interpretation"))
            res.update(value=values, governing=[v[1] for v in values],
                       status="resolved" if values else "unresolved")
            resolution[key] = res
            continue
        for c, code in (("fact", "FACT_CONFLICT"), ("interpretation", "INTERPRETATION_CONFLICT"),
                        ("decision", "DECISION_CONFLICT"), ("default", "DEFAULT_CONFLICT")):
            distinct = sorted({repr(_ordered(e.get("value"))): repr(e.get("value"))
                               for _eid, e in by[c]}.values())
            if len(distinct) > 1:
                findings.append(_finding(code, where, "%s entries assert incompatible values %s (%s)"
                                         % (c, ", ".join(distinct), ", ".join(eid for eid, _e in by[c]))))
        if by["decision"]:
            value = by["decision"][0][1].get("value")
            departed = set()
            for _eid, e in by["decision"]:
                departed.update(e.get("departs_from") or [])
            for eid, e in by["fact"]:
                if e.get("value") != value and eid not in departed:
                    findings.append(_finding("DECISION_CONFLICTS_WITH_FACT", where,
                                             "decision %s says %r and fact %s says %r; a decision departs from a "
                                             "sourced fact only by naming it in departs_from"
                                             % (by["decision"][0][0], value, eid, e.get("value"))))
            res["superseded"] = [eid for eid, e in by["interpretation"] if e.get("value") != value]
            governing, cls = [eid for eid, _e in by["decision"]], "decision"
        elif by["fact"]:
            value = by["fact"][0][1].get("value")
            for eid, e in by["interpretation"]:
                if e.get("value") != value:
                    findings.append(_finding("INTERPRETATION_CONTRADICTS_FACT", where,
                                             "interpretation %s says %r and fact %s says %r; a reading may not "
                                             "contradict what the syllabus states"
                                             % (eid, e.get("value"), by["fact"][0][0], value)))
            governing, cls = [eid for eid, _e in by["fact"]], "fact"
        elif by["interpretation"]:
            value = by["interpretation"][0][1].get("value")
            governing, cls = [eid for eid, _e in by["interpretation"]], "interpretation"
        elif by["default"]:
            value = by["default"][0][1].get("value")
            governing, cls = [eid for eid, _e in by["default"]], "default"
        else:
            continue
        if cls != "default":
            res["displaced_defaults"] = [{"default": eid, "displaced_by": governing[0],
                                          "reason": "a proposed default never replaces a %s" % cls}
                                         for eid, _e in by["default"]]
        res.update(value=value, governing=governing, **{"class": cls})
        resolution[key] = res
    for eid in order:          # departs_from must name a same-field fact that the decision really departs from
        cls, e = index[eid]
        if cls != "decision" or eid not in sound:
            continue
        for fid in e.get("departs_from") or []:
            if fid not in index or index[fid][0] != "fact":
                continue
            f = index[fid][1]
            if f.get("field") != e.get("field") or f.get("about") != e.get("about") or f.get("value") == e.get("value"):
                findings.append(_finding("DEPARTS_FROM_INVALID", eid, "departs_from names %s, which is not a fact "
                                         "on the same field with a different value" % fid))
    return resolution


def _source_support(resolution, index, order, sound):
    """R2: every resolved value records its SOURCE SUPPORT - the sound FACTS on the same named field and the same
    `about` whose value equals the resolved value, in record order. The governing entry still governs (a decision
    that confirms an unchanged value governs it), and these facts stay available as the evidence a derivation needs.
    A fact the decision departs from carries another value and is never support; an interpretation, a default, or a
    decision is never a supporting FACT (V01-003 C4 lets a governing decision's eligible attached quotes evidence the
    value beside this support, never in place of it). For a multi-valued field, each fact-asserted value supports
    itself."""
    for (field, about), res in resolution.items():
        if res["status"] != "resolved":
            continue
        if FIELDS[field]["multi"]:
            res["support"] = [eid for _value, eid, cls in res["value"] if cls == "fact"]
            continue
        res["support"] = [eid for eid in order if eid in sound and index[eid][0] == "fact"
                          and index[eid][1].get("field") == field and index[eid][1].get("about") == about
                          and "value" in index[eid][1] and index[eid][1].get("value") == res["value"]]


def admitted_quotes(ctx, eid):
    """The quotes of ONE entry admitted as source evidence for its OWN value: a fact's typed-corroborated quotes, or
    (V01-003 C4) a decision's attached quotes that passed the same typed checks. An interpretation or a default has
    none, and a quote that merely occurs is not among them."""
    if eid not in ctx["index"] or ctx["index"][eid][0] not in ("fact", "decision"):
        return []
    return list(ctx["corroborating"].get(eid) or [])


def evidence_kind(ctx, eid):
    """How private provenance names one piece of quote evidence (EVIDENCE_KINDS): a decision stays a decision."""
    return "fact_quote" if ctx["index"][eid][0] == "fact" else "decision_attached_quote"


def quote_support(ctx, res):
    """The entries whose admitted quotes evidence one resolution's value, in the order a derivation cites them: its
    supporting FACTS whose quotes passed the typed rule (a schedule-field fact has none), in record order, then
    (V01-003 C4) its GOVERNING decisions with eligible attached quotes. A departed fact states another value and is
    never here; neither is a decision that does not govern the value."""
    res = res or {}
    facts = [s for s in res.get("support") or [] if admitted_quotes(ctx, s)]
    decisions = [g for g in res.get("governing") or [] if res.get("class") == "decision"
                 and ctx["index"][g][0] == "decision" and admitted_quotes(ctx, g)]
    return facts + decisions


def _evidence_items(ctx, ids):
    out = []
    for eid in ids:
        item = (evidence_kind(ctx, eid), eid)
        if item not in out:
            out.append(item)
    return out


def _attached_refusals(ctx, ids):
    """Why no attached quote of these decisions evidences their value, for a blocker's detail (empty when none)."""
    parts = []
    for did in ids:
        if did not in ctx["index"] or ctx["index"][did][0] != "decision":
            continue
        if not ctx["index"][did][1].get("quotes"):
            parts.append("%s attaches no quote" % did)
        for quote, reason in ctx["attached_quote_refusals"].get(did) or []:
            parts.append("%s's attached quote %r is not evidence: %s" % (did, quote[:90], reason))
    return ("; " + "; ".join(parts)) if parts else ""


def grading_scheme(index, order, sound, resolution):
    """R1: the Assessment Program's grading-scheme condition over the RESOLVED weights - one weight per declared
    component however often it is asserted (identical assertions coalesce in the resolution; different ones refuse
    as FACT_CONFLICT). Resolved only when at least one component is declared, every declared component carries a
    resolved weight, and those weights sum to 100."""
    components = [eid for eid in order if eid in sound and index[eid][0] == "fact"
                  and index[eid][1].get("field") == "assessment.component"]
    rows, unweighted = [], []
    for cid in components:
        res = resolution.get(("assessment.weight", cid))
        if res and res["status"] == "resolved" and _is_percent(res["value"]):
            rows.append({"component": cid, "weight": res["value"], "governing": list(res["governing"])})
        else:
            unweighted.append(cid)
    # summed in exact hundredths, so decimal weights (D6) that make 100 sum to 100; whole weights total as before
    total_hundredths = sum(_hundredths(row["weight"]) for row in rows)
    total = total_hundredths // 100 if total_hundredths % 100 == 0 else total_hundredths / 100.0
    if not components:
        status, detail = "unresolved", "the record declares no graded component"
    elif unweighted:
        status, detail = "unresolved", "declared component(s) %s carry no resolved weight" % ", ".join(unweighted)
    elif total_hundredths != 10000:
        status, detail = "unresolved", ("the %d declared components carry one resolved weight each, summing to %s, "
                                        "not 100" % (len(rows), _percent_text(total)[:-1]))
    else:
        status, detail = "resolved", "%d declared components carry one resolved weight each, summing to 100" % len(rows)
    return {"status": status, "detail": detail, "components": rows, "unweighted": unweighted, "total": total}


def _pseudo(record, sources, index, order, sound, resolution):
    """The pseudo-field conditions: source slots and the Assessment Program's grading scheme."""
    srcs = record.get("sources") if isinstance(record.get("sources"), dict) else {}
    syl = srcs.get("syllabus") if isinstance(srcs.get("syllabus"), dict) else {}
    return {
        "sources.syllabus": {"status": "resolved" if sources.get("text") is not None else "unresolved",
                             "detail": "the syllabus is bound" if sources.get("text") is not None
                             else "no readable bound syllabus"},
        "sources.official_syllabus": {"status": "resolved" if syl.get("role") == "official" else "unresolved",
                                      "detail": "the bound syllabus is %s" % syl.get("role")},
        "sources.schedule_calendar": {"status": "resolved" if sources.get("schedule") is not None else "unresolved",
                                      "detail": "a canonical schedule record is bound" if sources.get("schedule")
                                      is not None else "no canonical schedule record is bound"},
        "assessment_program.grading_scheme": grading_scheme(index, order, sound, resolution),
    }


def field_status(resolution, pseudo, field):
    if field in PSEUDO_FIELDS:
        return pseudo[field]["status"]
    res = resolution.get((field, None))
    return res["status"] if res else "unresolved"


# =====================================================================================================
# QUESTIONS, GAPS, IDENTITY, REVISIONS
# =====================================================================================================
def question_blocks(question, index):
    """The destinations an open BLOCKER question blocks: those that REQUIRE a field it concerns, or the
    workflow of the gap it concerns. Everything else it concerns blocks nothing (amendment A)."""
    if question.get("triage") != "blocker":
        return []
    concerns = question.get("concerns") or {}
    if "gap" in concerns:
        gap = index.get(concerns["gap"])
        return [gap[1].get("workflow")] if gap and gap[0] == "gap" else []
    fields = set(concerns.get("fields") or [])
    return [d for d in DESTINATIONS if fields & set(_blocking_fields(d))]


def _blocking_fields(destination):
    """The fields whose open blocker question blocks a destination: its requirements, and for Course Draft also what
    the complete plan request needs (O1). No first-edition record concerns a second-edition field, so the blocking of
    every earlier record is unchanged."""
    required = tuple(REQUIREMENTS[destination]["required"])
    if destination == "course_draft":
        required += PLAN_REQUEST_REQUIRED + ("course_draft.course_intent",)
    return required


def _questions_and_gaps(index, order, sound, resolution, pseudo, findings):
    answered = {}
    for eid in order:
        cls, e = index[eid]
        if cls == "decision" and eid in sound:
            for q in e.get("answers") or []:
                answered.setdefault(q, []).append(eid)
    required_anywhere = {f for d in DESTINATIONS for f in REQUIREMENTS[d]["required"]} | set(PLAN_REQUEST_REQUIRED)
    for eid in order:
        cls, e = index[eid]
        if eid not in sound:
            continue
        if cls == "question":
            is_answered = eid in answered
            if e.get("status") == ANSWERED and not is_answered:
                findings.append(_finding("ANSWERED_QUESTION_WITHOUT_DECISION", eid, "status %s names no decision "
                                         "that answers it" % ANSWERED))
            if is_answered and e.get("status") != ANSWERED:
                findings.append(_finding("QUESTION_STATUS_DISAGREES", eid, "decision %s answers it and its status "
                                         "is still %r" % (answered[eid][0], e.get("status"))))
            computed = question_blocks(e, index)
            fields = (e.get("concerns") or {}).get("fields") or []
            if e.get("triage") == "blocker" and not computed:
                findings.append(_finding("QUESTION_BLOCKS_NOTHING", eid, "a blocker question concerns only %s, which "
                                         "no workflow requires; it would block nothing" % fields))
            if "blocks" in e and sorted(set(e["blocks"])) != sorted(computed):
                findings.append(_finding("QUESTION_SCOPE_MISMATCH", eid, "declares blocks %s; its answer is needed "
                                         "only by %s (a question blocks only the workflows that need its answer)"
                                         % (sorted(set(e["blocks"])), sorted(computed))))
            if not is_answered and e.get("triage") in ("non_blocker", "deferrable"):
                for f in fields:
                    if f in required_anywhere and field_status(resolution, pseudo, f) == "unresolved":
                        findings.append(_finding("QUESTION_TRIAGE_UNDERSTATED", eid,
                                                 "is triaged %s but concerns %s, which a workflow requires and the "
                                                 "record leaves unresolved" % (e.get("triage"), f)))
            if is_answered and fields:
                for f in fields:
                    if field_status(resolution, pseudo, f) == "unresolved":
                        findings.append(_finding("ANSWERED_QUESTION_LEAVES_FIELD_UNRESOLVED", eid,
                                                 "is answered, and %s is still unresolved" % f))
        if cls == "gap":
            decision = e.get("decision")
            if e.get("disposition") == "open":
                if decision is not None:
                    findings.append(_finding("GAP_DISPOSITION", eid, "an open gap names no disposing decision"))
            else:
                if decision is None or decision not in index or index[decision][0] != "decision" \
                        or eid not in (index[decision][1].get("disposes") or []):
                    findings.append(_finding("GAP_DISPOSITION", eid, "disposition %r is recorded only by a decision "
                                             "that names this gap in disposes" % e.get("disposition")))
        if cls == "decision":
            for gid in e.get("disposes") or []:
                if gid in index and index[gid][0] == "gap" and (index[gid][1].get("decision") != eid
                                                                or index[gid][1].get("disposition") == "open"):
                    findings.append(_finding("GAP_DISPOSITION", eid, "disposes %s, which does not record this "
                                             "decision as its disposition" % gid))


LABEL_OFFERING_STATUSES = ("not_applicable", "section_free", "catalog_number_coincidence", "confirmed_by_decision",
                           "ambiguous", "combined")
# What each disclosed relation rests on (V01-003 C3), in the order label_offering tries them.
LABEL_SETTLED_BY = ("nothing_to_compare", "section_keyword", "recorded_components", "section_absent", "catalog_shape",
                    "human_decision", "unresolved")
_LABEL_COMPONENT_RX = re.compile(r"[A-Za-z0-9]+")
_SECTION_KEYWORD = r"(?i:\bsec(?:tion)?\b\.?)\s*[:#]?\s*"


def label_components(label):
    """The alphanumeric components of a label in order: the parts that any punctuation or whitespace separates. No
    component is stripped or rewritten; a finite joiner list plays no part (V01-003 C3)."""
    return _LABEL_COMPONENT_RX.findall(str(label or ""))


def _declared_spellings(catalog):
    """A recorded catalog label as recorded, and its one declared separator alternate (subject_number_separator) when
    it has the SUBJECT NUMBER shape: the only identity-preserving respelling this record admits."""
    m = SUBJECT_NUMBER_RX.match(catalog)
    return [catalog] + ([m.group(1) + (" " if m.group(2) == "-" else "-") + m.group(3)] if m else [])


def _carries_recorded(label, catalog, section):
    """True when the recorded catalog label occurs in `label` as a DELIMITED part (no letter or digit touches it) and,
    outside that part, the section stands as a separate alphanumeric component. Whatever punctuation surrounds them,
    the label is then the recorded catalog identity plus the recorded offering. Every occurrence is tried."""
    if not catalog:
        return False
    start = label.find(catalog)
    while start >= 0:
        end = start + len(catalog)
        delimited = (start == 0 or not (label[start - 1].isalnum() and catalog[0].isalnum())) and \
                    (end == len(label) or not (label[end].isalnum() and catalog[-1].isalnum()))
        if delimited and section in label_components(label[:start] + " " + label[end:]):
            return True
        start = label.find(catalog, start + 1)
    return False


def label_offering(index, order, sound, resolution, sources, findings):
    """NEW behaviour of this record (amendment D), corrected by V01-002 R3 and V01-003 C3: the catalog label is
    section-free, judged from the RECORDED identity components and their provenance. The failure to match a finite list
    of joiners is never evidence of anything. In order:

    COMBINED (finding LABEL_CARRIES_OFFERING, naming the components): the label names the section after a section
    keyword; or it contains ANOTHER recorded catalog label - a course.label fact or decision of this record (a departed
    fact included) or the bound schedule record's own course_label, as recorded or in its declared separator
    spelling - as a delimited part, with the section as a separate component outside it ("MATH 101 (101)", "HIST 3190 -
    01", "HIST 3190-01" beside a recorded "HIST 3190").
    SECTION_FREE, only affirmatively: the section's characters occur nowhere in the label, or the label is exactly a
    catalog identifier SUBJECT<space or hyphen>NUMBER (the declared shape) neither of whose components is the section.
    CATALOG_NUMBER_COINCIDENCE: that shape, its NUMBER equal to the section (MATH 101 with section 101).
    CONFIRMED_BY_DECISION: otherwise, a named decision governing course.label settles the relation. It never overrides a
    combination the record establishes (tried first), and it is disclosed as a human settlement, not as a mechanically
    proved catalog identity.
    AMBIGUOUS: otherwise the record stays valid and every derivation needing the label blocks (LABEL_OFFERING_AMBIGUOUS).
    A section glued to another component with no delimiter is not recognized as a combination; it is never section-free
    either, unless the declared shape settles it. Nothing is stripped, relabelled, or guessed.
    Returns {status, settled_by, entries, detail}; it is disclosed in every derivation result."""
    label = resolution.get(("course.label", None))
    section = resolution.get(("offering.section", None))
    if not label or not section or label["status"] != "resolved" or section["status"] != "resolved":
        return {"status": "not_applicable", "settled_by": "nothing_to_compare", "entries": [],
                "detail": "the record resolves no catalog label and section to compare"}
    lab, sec = str(label["value"]), str(section["value"])
    basis = sorted(set(label["governing"]) | set(section["governing"]))
    if re.search(_SECTION_KEYWORD + re.escape(sec) + r"(?![A-Za-z0-9])", lab):
        detail = ("the label %r names the offering's section %r after a section keyword; the section belongs only to "
                  "the offering" % (lab, sec))
        findings.append(_finding("LABEL_CARRIES_OFFERING", "course.label", detail))
        return {"status": "combined", "settled_by": "section_keyword", "entries": basis, "detail": detail}
    recorded = [(eid, str(index[eid][1].get("value"))) for eid in order
                if eid in sound and index[eid][0] in ("fact", "decision")
                and index[eid][1].get("field") == "course.label" and "value" in index[eid][1]
                and str(index[eid][1].get("value")) != lab]
    schedule = sources.get("schedule")
    if isinstance(schedule, dict) and str(schedule.get("course_label") or "") not in ("", lab):
        recorded.append(("the bound schedule record's course_label", str(schedule.get("course_label"))))
    for where, catalog in recorded:
        for spelling in _declared_spellings(catalog):
            if spelling != lab and _carries_recorded(lab, spelling, sec):
                shown = catalog if spelling == catalog else "%s, in its declared separator spelling %r" % (catalog,
                                                                                                        spelling)
                detail = ("the label %r is the recorded catalog label %r (%s) joined to the offering's section %r; "
                          "the section belongs only to the offering, so a composed guide line would read %r"
                          % (lab, shown, where, sec, lab + "-" + sec))
                findings.append(_finding("LABEL_CARRIES_OFFERING", "course.label", detail))
                entry = [where] if where in index else ["sources.schedule_calendar"]
                return {"status": "combined", "settled_by": "recorded_components",
                        "entries": sorted(set(basis) | set(entry)), "detail": detail}
    if sec.lower() not in lab.lower():
        return {"status": "section_free", "settled_by": "section_absent", "entries": basis,
                "detail": "the offering's section %r occurs nowhere in the label %r, so the label cannot carry it"
                          % (sec, lab)}
    m = SUBJECT_NUMBER_RX.match(lab)
    if m and m.group(3) == sec:
        return {"status": "catalog_number_coincidence", "settled_by": "catalog_shape", "entries": basis,
                "detail": ("the section %r equals the catalog number of %r, a complete SUBJECT NUMBER identifier "
                           "with no further component; the composed guide line %r keeps both"
                           % (sec, lab, lab + "-" + sec))}
    if m and sec.lower() not in (m.group(1).lower(), m.group(3).lower()):
        return {"status": "section_free", "settled_by": "catalog_shape", "entries": basis,
                "detail": ("the label %r is exactly a complete SUBJECT NUMBER catalog identifier, and neither of its "
                           "components is the section %r; it has no further component that could be an offering"
                           % (lab, sec))}
    if label["class"] == "decision":
        return {"status": "confirmed_by_decision", "settled_by": "human_decision", "entries": list(label["governing"]),
                "detail": ("human-confirmed, not mechanically proved: the section %r occurs in the label %r and nothing "
                           "recorded settles whether it is catalog identity or offering; the named decision(s) %s "
                           "governing course.label settle it as the catalog identity"
                           % (sec, lab, ", ".join(label["governing"])))}
    return {"status": "ambiguous", "settled_by": "unresolved", "entries": basis,
            "detail": ("the section %r occurs in the label %r (components %s), and nothing recorded establishes whether "
                       "it is catalog identity or offering: a named decision on course.label confirms the catalog "
                       "identity, and a separately recorded section-free label shows the combination"
                       % (sec, lab, label_components(lab)))}


def _revision(record, input_root, findings):
    revision = record.get("revision")
    sup = record.get("supersedes")
    if not _is_int(revision):
        return None
    if revision == 1:
        if sup is not None:
            findings.append(_finding("SUPERSEDES_NOT_ADMITTED", "supersedes", "revision 1 supersedes nothing"))
        return None
    if not isinstance(sup, dict):
        findings.append(_finding("SUPERSEDES_REQUIRED", "supersedes", "revision %d names the revision it "
                                 "supersedes by record id, revision, path, and record digest" % revision))
        return None
    _closed(sup, SUPERSEDES_KEYS, (), "supersedes", findings)
    if sup.get("record_id") != record.get("record_id") or sup.get("revision") != revision - 1:
        findings.append(_finding("PREDECESSOR_IDENTITY", "supersedes", "a revision supersedes revision %d of the "
                                 "same record id" % (revision - 1)))
        return None
    reason = _safe_rel(sup.get("path"))
    path = os.path.join(str(input_root), *str(sup.get("path")).split("/")) if not reason else None
    if reason or not os.path.isfile(path):
        findings.append(_finding("PREDECESSOR_MISSING", "supersedes.path", "no predecessor record at %r"
                                 % sup.get("path")))
        return None
    with open(path, encoding="utf-8") as fh:
        try:
            predecessor = yaml.safe_load(fh)
        except yaml.YAMLError:
            predecessor = None
    if not isinstance(predecessor, dict) or predecessor.get("schema_type") != SCHEMA \
            or predecessor.get("record_id") != sup.get("record_id") or predecessor.get("revision") != sup.get("revision"):
        findings.append(_finding("PREDECESSOR_IDENTITY", "supersedes.path", "the record at %s is not revision %s "
                                 "of %s" % (sup.get("path"), sup.get("revision"), sup.get("record_id"))))
        return None
    actual = record_identity(predecessor)["record_digest"]
    if actual != sup.get("record_digest"):
        findings.append(_finding("PREDECESSOR_DIGEST", "supersedes.record_digest",
                                 "the predecessor's canonical digest is %s... and this revision names %s...; a "
                                 "revision identity is immutable, so an edited predecessor or a wrong digest refuses"
                                 % (actual[:12], str(sup.get("record_digest"))[:12])))
    return predecessor


def revision_identity_problems(records):
    """Across a set of (name, record) pairs: one record id and revision may carry only ONE content digest."""
    seen, problems = {}, []
    for name, record in records:
        if not isinstance(record, dict):
            continue
        ident = record_identity(record)
        key = (ident["record_id"], ident["revision"])
        if key in seen and seen[key][1] != ident["record_digest"]:
            problems.append(_finding("REVISION_IDENTITY_REUSED", name,
                                     "%s revision %s already has content %s... in %s; an edit is a new revision"
                                     % (key[0], key[1], seen[key][1][:12], seen[key][0])))
        seen.setdefault(key, (name, ident["record_digest"]))
    return problems


# =====================================================================================================
# GRAMMAR 0.2.0 (O1) - the edition a record needs, and its chosen starting configuration
# =====================================================================================================
def _edition(record, index, order, findings):
    """grammar_version names the edition a record NEEDS: the first for a record inside it, the second for one that
    uses the ordinary scope or a second-edition field. Any other declaration refuses, so every first-edition record
    keeps its meaning and a record's declared edition always tells a reader which rules it uses."""
    declared = str(record.get("grammar_version"))
    if declared not in GRAMMAR_VERSIONS:
        return                         # the grammar stage has already refused it
    uses = ["the ordinary scope"] if record.get("scope") == ORDINARY_SCOPE else []
    for eid in order:
        cls, e = index[eid]
        if e.get("field") in SECOND_EDITION_FIELDS:
            uses.append("%s (%s)" % (e.get("field"), eid))
        concerns = e.get("concerns") if cls == "question" else None
        if isinstance(concerns, dict) and isinstance(concerns.get("fields"), list):
            uses.extend("%s (%s)" % (f, eid) for f in concerns["fields"] if f in SECOND_EDITION_FIELDS)
    if declared == THIRD_EDITION:
        # T1 to T3: the third edition is needed by what it introduces; a record that uses none of it declares the
        # edition it does need. Records declaring an earlier edition are read by the unchanged rule below.
        third_uses = third_edition_uses(record, index, order)
        needed = THIRD_EDITION if third_uses else (GRAMMAR_VERSION if uses else FIRST_EDITION)
        if needed != THIRD_EDITION:
            findings.append(_finding("GRAMMAR_VERSION", "grammar_version",
                                     "grammar_version %s declares the third edition, and the record uses nothing it "
                                     "introduced (a recorded conversion, a proposal or its disposition, or a "
                                     "reading's provenance); it declares %s" % (declared, needed)))
        return
    needed = GRAMMAR_VERSION if uses else FIRST_EDITION
    if declared == needed:
        return
    if needed == FIRST_EDITION:
        detail = ("grammar_version %s declares the second edition, and the record uses nothing it introduced; a record "
                  "inside the first edition declares %s" % (declared, FIRST_EDITION))
    else:
        detail = ("grammar_version %s cannot carry %s, which the second edition (%s) introduced"
                  % (declared, ", ".join(uses[:3]), GRAMMAR_VERSION))
    findings.append(_finding("GRAMMAR_VERSION", "grammar_version", detail))


def third_edition_uses(record, index, order):
    """What a record uses of the third edition (T1 to T3), as short labels; empty when nothing."""
    uses = []
    syl = (record.get("sources") or {}).get("syllabus") if isinstance(record.get("sources"), dict) else None
    if isinstance(syl, dict) and "conversion" in syl:
        uses.append("a recorded conversion")
    if isinstance(record.get("proposals"), list) and record["proposals"]:
        uses.append("proposals")
    for eid in order:
        cls, e = index[eid]
        if cls == "decision" and ("from_proposal" in e or "proposal_disposition" in e):
            uses.append("a disposition (%s)" % eid)
    if "reading" in record:
        uses.append("the reading's provenance")
    return uses


def _proposal_dispositions(index, order, sound, findings):
    """T2: every decision that names a proposal names one of this record's proposals, sets its field, and says
    truthfully whether it kept the proposal's value and words; no proposal is disposed of twice. A proposal no decision
    names is not a finding (revision 1 of a reading holds only proposals): it blocks the complete derivation."""
    proposals = {eid: index[eid][1] for eid in order if index[eid][0] == "proposal"}
    named = {}
    for eid in order:
        cls, e = index[eid]
        if cls != "decision" or eid not in sound or "from_proposal" not in e:
            continue
        pid = e.get("from_proposal")
        if pid not in proposals:
            findings.append(_finding("PROPOSAL_UNKNOWN", eid, "from_proposal names %r, which is no proposal of this "
                                     "record" % (pid,)))
            continue
        named.setdefault(pid, []).append(eid)
        proposal = proposals[pid]
        if e.get("field") != proposal.get("field"):
            findings.append(_finding("PROPOSAL_DISPOSITION", eid, "the decision sets %s and its proposal %s is for %s"
                                     % (e.get("field"), pid, proposal.get("field"))))
            continue
        same = (repr(_ordered(e.get("value"))) == repr(_ordered(proposal.get("value")))
                and e.get("words") == proposal.get("words"))
        disposition = e.get("proposal_disposition")
        if disposition == "kept_as_proposed" and not same:
            findings.append(_finding("PROPOSAL_DISPOSITION", eid, "marked kept_as_proposed, and its value or words "
                                     "differ from proposal %s's" % pid))
        elif disposition == "changed_by_decider" and same:
            findings.append(_finding("PROPOSAL_DISPOSITION", eid, "marked changed_by_decider, and its value and words "
                                     "are proposal %s's" % pid))
    for pid, ids in sorted(named.items()):
        if len(ids) > 1:
            findings.append(_finding("PROPOSAL_DISPOSED_TWICE", pid, "decisions %s each dispose of proposal %s; one "
                                     "decision disposes of one proposal" % (", ".join(ids), pid)))


def _proposal_configurations(index, order, sound, repo_root, findings):
    """T2 with CF4: a proposed starting configuration is re-measured as a chosen one is, so that a KEPT proposal
    completes the configuration's templates: the file by path and SHA-256, one reason per modifier, each completing
    its template (CONFIGURATION_CHOICE, named by the proposal)."""
    for eid in order:
        cls, e = index[eid]
        if eid not in sound or cls != "proposal" or e.get("field") != "course_draft.starting_configuration":
            continue
        value = e.get("value") or {}
        config, problems = _cfg_check.configuration_problems(str(repo_root), value.get("configuration"),
                                                             value.get("sha256"))
        if problems:
            findings.append(_finding("CONFIGURATION_CHOICE", eid, "the proposed starting configuration %s does not "
                                     "stand as proposed: %s" % (value.get("configuration"), "; ".join(problems[:3]))))
            continue
        modifiers = [m for m in ((config.get("settings") or {}).get("modifiers") or []) if isinstance(m, dict)]
        reasons = value.get("modifier_reasons") or {}
        wanted = sorted(str(m.get("modifier_id")) for m in modifiers)
        if sorted(reasons) != wanted:
            findings.append(_finding("CONFIGURATION_CHOICE", eid, "the proposal completes reasons for %s; the "
                                     "configuration's modifiers are %s" % (sorted(reasons), wanted)))
            continue
        loose = [str(m.get("modifier_id")) for m in modifiers
                 if not _cfg_check.completes_template(m.get("reason_template"), reasons.get(m.get("modifier_id")))]
        if loose:
            findings.append(_finding("CONFIGURATION_CHOICE", eid, "the proposed reason for %s does not complete the "
                                     "configuration's reason template" % ", ".join(loose)))


def _baseline_modifiers(repo_root, pin):
    """The modifier ids a baseline profile records (settings.modifier_<id>), read from the repository's own record."""
    _rel, profile = _cd_plan._profile_record(str(repo_root), (pin or {}).get("profile"))
    settings = (profile or {}).get("settings") or {}
    return sorted(k[len("modifier_"):] for k in settings if str(k).startswith("modifier_"))


def _configuration(index, order, sound, resolution, repo_root, findings):
    """Re-measure every chosen starting configuration like a default's governed source (CONFIGURATION_CHOICE), and
    check every adjustment against the one that governs (CONFIGURATION_ADJUSTMENT). Returns the governing choice as
    {decision, path, sha256, record, modifier_reasons}, or None."""
    loaded = {}
    for eid in order:
        cls, e = index[eid]
        if eid not in sound or cls != "decision" or e.get("field") != "course_draft.starting_configuration":
            continue
        value = e.get("value") or {}
        config, problems = _cfg_check.configuration_problems(str(repo_root), value.get("configuration"),
                                                             value.get("sha256"))
        if problems:
            findings.append(_finding("CONFIGURATION_CHOICE", eid, "the chosen starting configuration %s does not stand "
                                     "as chosen: %s" % (value.get("configuration"), "; ".join(problems[:3]))))
            continue
        modifiers = [m for m in ((config.get("settings") or {}).get("modifiers") or []) if isinstance(m, dict)]
        reasons = value.get("modifier_reasons") or {}
        wanted = sorted(str(m.get("modifier_id")) for m in modifiers)
        if sorted(reasons) != wanted:
            findings.append(_finding("CONFIGURATION_CHOICE", eid, "the choice completes reasons for %s; the "
                                     "configuration's modifiers are %s" % (sorted(reasons), wanted)))
            continue
        loose = [str(m.get("modifier_id")) for m in modifiers
                 if not _cfg_check.completes_template(m.get("reason_template"), reasons.get(m.get("modifier_id")))]
        if loose:
            findings.append(_finding("CONFIGURATION_CHOICE", eid, "the reason for %s does not complete the "
                                     "configuration's reason template (the session completes the one open slot, "
                                     "and the rest of the template stays as written)" % ", ".join(loose)))
            continue
        loaded[eid] = {"decision": eid, "path": value.get("configuration"), "sha256": value.get("sha256"),
                       "record": config, "modifier_reasons": dict(reasons)}
    res = resolution.get(("course_draft.starting_configuration", None))
    chosen = loaded.get((res.get("governing") or [None])[0]) if res and res["status"] == "resolved" else None
    adjustments = resolution.get(("course_draft.configuration_adjustment", None))
    if not adjustments or adjustments["status"] != "resolved":
        return chosen
    config_mods = [str(m.get("modifier_id")) for m in
                   ((((chosen or {}).get("record") or {}).get("settings") or {}).get("modifiers") or [])]
    recognized = _baseline_modifiers(repo_root, (((chosen or {}).get("record") or {}).get("settings") or {})
                                     .get("instructional_baseline")) if chosen else []
    ops = {}
    for value, eid, _cls in adjustments["value"]:
        op, mid = str(value).split(":", 1)
        ops.setdefault(mid, []).append(op)
        if chosen is None:
            findings.append(_finding("CONFIGURATION_ADJUSTMENT", eid, "%s adjusts no chosen starting configuration; "
                                     "a record adjusts only the configuration its decision chose" % value))
        elif op == "add_modifier" and mid in config_mods:
            findings.append(_finding("CONFIGURATION_ADJUSTMENT", eid, "%s adds a modifier the chosen configuration "
                                     "already sets" % value))
        elif op == "add_modifier" and mid not in recognized:
            findings.append(_finding("CONFIGURATION_ADJUSTMENT", eid, "%s adds a modifier the configuration's "
                                     "baseline does not record (it records %s)" % (value, recognized)))
        elif op == "remove_modifier" and mid not in config_mods:
            findings.append(_finding("CONFIGURATION_ADJUSTMENT", eid, "%s removes a modifier the chosen "
                                     "configuration does not set (it sets %s)" % (value, config_mods)))
    for mid, both in sorted(ops.items()):
        if len(set(both)) > 1:
            findings.append(_finding("CONFIGURATION_ADJUSTMENT", "course_draft.configuration_adjustment",
                                     "the record both adds and removes %s" % mid))
    return chosen


# =====================================================================================================
# ANALYSIS - the whole record check, in order
# =====================================================================================================
def analyze(record, input_root, repo_root=None, overrides=None):
    """Check one record completely. Returns {"findings": [...], ...context}. A record with no findings is
    VALID; validity never depends on an open question or an unresolved field (amendment A)."""
    repo_root = repo_root or ROOT
    findings = []
    context = {"findings": findings, "index": {}, "order": [], "sound": set(), "sources": {}, "resolution": {},
               "pseudo": {}, "effective": {}, "admission_classes": {}, "entry_support": {}, "corroborating": {},
               "attached_quote_refusals": {}, "spans": {}, "identity": None, "configuration": None,
               "label_offering": {"status": "not_applicable", "settled_by": "nothing_to_compare", "entries": [],
                                  "detail": "the record was not read"}}
    if not _grammar(record, findings):
        return context
    index, order = _entries(record, findings)
    _edition(record, index, order, findings)
    third = _third(record)
    sound = _entry_grammar(index, order, findings, third=third)
    sources, source_findings = bind_sources(record, input_root, overrides)
    findings.extend(source_findings)
    _references(index, order, sound, findings)
    _cycles(index, order, findings)
    # admission reads the EXPLICIT dependencies (basis, about, departs_from): downgrades and the span rule
    admission_classes = _classification(index, order, findings)
    if third:
        # T2: a proposal's quoted words carry its own class in the span rule and the passage re-check
        admission_classes.update({eid: _own_class(index[eid][1]) for eid in order if index[eid][0] == "proposal"})
    corroborating, spans, refusals = _evidence(record, index, order, sound, sources, repo_root, findings)
    _span_conflicts(index, order, spans, admission_classes, findings)
    resolution = _resolve(index, order, sound, findings)
    _source_support(resolution, index, order, sound)
    # derivations read the admitted source-support relation as well (V01-003 C1)
    support = entry_support(index, order, sound)
    pseudo = _pseudo(record, sources, index, order, sound, resolution)
    _questions_and_gaps(index, order, sound, resolution, pseudo, findings)
    identity_check = label_offering(index, order, sound, resolution, sources, findings)
    _revision(record, input_root, findings)
    chosen = _configuration(index, order, sound, resolution, repo_root, findings)
    if third:
        _proposal_dispositions(index, order, sound, findings)
        _proposal_configurations(index, order, sound, repo_root, findings)
    context.update(index=index, order=order, sound=sound, sources=sources, resolution=resolution, pseudo=pseudo,
                   effective=derivation_classes(index, order, support), admission_classes=admission_classes,
                   entry_support=support, corroborating=corroborating, attached_quote_refusals=refusals, spans=spans,
                   identity=record_identity(record), label_offering=identity_check, configuration=chosen)
    return context


def validate_record(record, input_root, repo_root=None, overrides=None):
    return analyze(record, input_root, repo_root, overrides)["findings"]


# =====================================================================================================
# DERIVATION - three deterministic, read-only functions from ONE valid record to a partial request fragment
# =====================================================================================================
def _choices(destination, choices):
    choices = dict(choices or {})
    unknown = sorted(set(choices) - set(CHOICE_KEYS[destination]))
    if unknown:
        raise InterpretationError("unknown derivation choice(s) %s for %s; admitted: %s"
                                  % (unknown, destination, list(CHOICE_KEYS[destination])))
    for key in ("syllabus_path", "schedule_path"):
        if key in choices and _safe_rel(choices[key]):
            raise InterpretationError("choice %s %s" % (key, _safe_rel(choices[key])))
    if "guide_facts" in choices and not (isinstance(choices["guide_facts"], list)
                                         and all(isinstance(x, str) for x in choices["guide_facts"])):
        raise InterpretationError("choice guide_facts is a list of fact ids")
    return choices


class _Build:
    """Accumulates one derivation: the fragment, its private provenance, and its blockers."""

    def __init__(self, record, ctx, destination):
        self.record, self.ctx, self.destination = record, ctx, destination
        self.ceiling = REQUIREMENTS[destination]["ceiling"]
        self.blockers, self.provenance, self.carried = [], {}, []
        self.excluded_private, self.omitted = [], []

    def res(self, field, about=None):
        return self.ctx["resolution"].get((field, about))

    def value(self, field, out_path, about=None):
        """The resolved value of a single-valued field, its provenance recorded, its classification enforced."""
        r = self.res(field, about)
        if not r or r["status"] != "resolved":
            return None
        self.note(out_path, r["governing"], r["class"], support=r.get("support") or [])
        return r["value"]

    def note(self, out_path, governing, cls, derived_from=None, support=(), evidence=(), shown=None):
        """Private provenance of one emitted field: the governing entries, the SUPPORTING facts (R2: the source
        evidence a confirming decision keeps), the quote EVIDENCE the value rests on by kind and entry (V01-003 C4), and
        the dependency closure of all of them through basis, about, departs_from, AND the admitted source-support
        relation (V01-003 C1), whose most restrictive class is enforced against the destination's ceiling - so a
        private supporting fact keeps the value private however many entries stand between them."""
        index, effective = self.ctx["index"], self.ctx["effective"]
        evidence = list(evidence or [])
        origins = closure(index, list(governing) + list(support) + [e for _k, e in evidence],
                          self.ctx.get("entry_support"))
        classification = _max_class(*[effective.get(o, CLASSIFICATIONS[0]) for o in origins])
        entry = {"governing": sorted(set(governing)), "class": cls, "support": sorted(set(support)),
                 "origins": origins, "classification": classification}
        if derived_from:
            entry["derived_from"] = derived_from
        if evidence:
            entry["evidence"] = [{"kind": k, "entry": e} for k, e in evidence]
        if shown:
            entry["shown_evidence"] = {"kind": shown[0], "entry": shown[1]}
        self.provenance[out_path] = entry
        if _rank(classification) > _rank(self.ceiling):
            declared = [o for o in origins if _own_class(index[o][1]) == classification]
            self.block("PRIVATE_DEPENDENCY", out_path,
                       "%s would carry a value whose dependency closure (basis, about, departs_from, and source "
                       "support) reaches %s material declared by %s; this destination admits only %s"
                       % (out_path, classification, ", ".join(declared)[:200], self.ceiling))

    def block(self, code, where, detail):
        self.blockers.append(_finding(code, where, detail))

    def passage(self, out_path, quote):
        """A quote an output field carries whole: it must not overlap text any private entry quotes. Text carries the
        classes the record ADMITS for its quotes (the span rule's); a decision whose value is private only through the
        source-support relation does not make its own attached words private text - its value's privacy is enforced
        through the provenance closure of every field that carries the value (V01-003 C1)."""
        if _rank(self.ceiling) >= _rank("private_lms"):
            return quote
        normalized = self.ctx["sources"].get("normalized") or ""
        mine = quote_spans(normalized, quote)
        for eid, located in sorted(self.ctx["spans"].items()):
            if self.ctx["admission_classes"].get(eid) != "private_lms":
                continue
            if any(s1 < e2 and s2 < e1 for s1, e1 in mine for s2, e2 in located):
                self.block("EVIDENCE_PASSAGE_PRIVATE", out_path, "the passage emitted at %s overlaps text that "
                           "private entry %s quotes" % (out_path, eid))
        return quote


def _ordered(value):
    """A structured value with every mapping's keys sorted, so two values that compare equal have one form."""
    if isinstance(value, dict):
        return tuple(sorted((str(k), _ordered(v)) for k, v in value.items()))
    if isinstance(value, list):
        return tuple(_ordered(v) for v in value)
    return value


def _carried_text(ctx, kind, ident, state):
    ident_rec = ctx["identity"]
    return ("offering interpretation %s revision %s: %s %s is %s for this workflow and must be settled before this "
            "plan can be approved" % (ident_rec["record_id"], ident_rec["revision"], kind, ident, state))


def _common_blockers(b):
    """Required fields, open questions, and capability gaps for this destination (amendment A)."""
    ctx, d = b.ctx, b.destination
    index = ctx["index"]
    open_questions = [(eid, index[eid][1]) for eid in ctx["order"]
                      if index[eid][0] == "question" and eid in ctx["sound"] and index[eid][1].get("status") != ANSWERED]
    for field in REQUIREMENTS[d]["required"]:
        if field_status(ctx["resolution"], ctx["pseudo"], field) == "unresolved":
            asking = [eid for eid, q in open_questions if field in ((q.get("concerns") or {}).get("fields") or [])]
            detail = ctx["pseudo"][field]["detail"] if field in PSEUDO_FIELDS else "no entry asserts it"
            b.block("MISSING_REQUIRED_FIELD", field, "%s requires %s: %s%s" % (
                d, field, detail, ("; open question(s) %s concern it" % ", ".join(asking)) if asking else ""))
    if ctx["label_offering"]["status"] == "ambiguous" and "course.label" in REQUIREMENTS[d]["required"]:
        b.block("LABEL_OFFERING_AMBIGUOUS", "course.label", ctx["label_offering"]["detail"])
    not_blocking = []
    for eid, q in open_questions:
        blocks = question_blocks(q, index)
        if d not in blocks:
            not_blocking.append(eid)
            continue
        fields = (q.get("concerns") or {}).get("fields") or []
        unresolved = [f for f in fields if field_status(ctx["resolution"], ctx["pseudo"], f) == "unresolved"]
        if [f for f in unresolved if f in REQUIREMENTS[d]["required"]] \
                or (unresolved and str(b.record.get("grammar_version")) == FIRST_EDITION):
            continue                     # named above as the missing field's open question (a first edition: as before)
        b.carried.append(_carried_text(ctx, "question", eid, "open"))
    accepted = []
    for eid in ctx["order"]:
        cls, g = index[eid]
        if cls != "gap" or g.get("workflow") != d or eid not in ctx["sound"]:
            continue
        if g.get("disposition") == "proceed_without":
            accepted.append({"gap": eid, "decision": g.get("decision"), "requirement": list(g.get("requirement") or [])})
            continue
        private = any(ctx["effective"].get(f) == "private_lms" for f in g.get("requirement") or []) \
            and _rank(b.ceiling) < _rank("private_lms")
        b.carried.append(_carried_text(ctx, "a private capability gap" if private else "capability gap",
                                       "" if private else eid, g.get("disposition")).replace("  ", " "))
    return not_blocking, accepted


def _syllabus_block(b, choices):
    src = b.ctx["sources"]
    path = choices.get("syllabus_path") or str(src.get("syllabus_path") or "").split("/")[-1]
    b.note("syllabus.path" if b.destination != "instructor_guide_program" else "sources.official_syllabus.path",
           [], "source", derived_from="sources.syllabus.path (the destination's input-root copy, a run choice)")
    b.note("syllabus.sha256" if b.destination != "instructor_guide_program" else "sources.official_syllabus.sha256",
           [], "source", derived_from="sources.syllabus.sha256 (re-measured byte identity)")
    return path, src.get("syllabus_sha256")


def _derive_course_draft(b, choices):
    course = {"title": b.value("course.title", "course.title"),
              "course_id": b.value("course.label", "course.course_id"),
              "credits": b.value("offering.credit_hours", "course.credits"),
              "contact_pattern": b.value("offering.contact_pattern", "course.contact_pattern"),
              "delivery_mode": b.value("offering.delivery_mode", "course.delivery_mode")}
    path, sha = _syllabus_block(b, choices)
    role = b.ctx["sources"].get("syllabus_role")
    b.note("syllabus.status", [], "source", derived_from="sources.syllabus.role %r" % role)
    syllabus = {"path": path, "sha256": sha, "status": "syllabus" if role == "official" else "syllabus_like"}
    facts = {"credit_hours": b.value("offering.credit_hours", "syllabus_facts.credit_hours"),
             "delivery_pattern": b.value("course_draft.delivery_pattern", "syllabus_facts.delivery_pattern"),
             "meeting_pattern": b.value("offering.meeting_pattern", "syllabus_facts.meeting_pattern"),
             "term": b.value("offering.term", "syllabus_facts.term"),
             "calendar": {"start_date": b.value("calendar.term_start", "syllabus_facts.calendar.start_date"),
                          "end_date": b.value("calendar.term_end", "syllabus_facts.calendar.end_date")}}
    fragment = {"course": course, "syllabus": syllabus, "syllabus_facts": facts}
    intent = b.value("course.description", "course_intent")
    if intent is not None:
        fragment["course_intent"] = intent
    outcomes = b.res("course.outcome")
    if outcomes and outcomes["status"] == "resolved":
        rows = []
        for n, (value, eid, cls) in enumerate(outcomes["value"], 1):
            b.note("outcomes[%d]" % (n - 1), [eid], "proposal" if cls == "interpretation" else cls,
                   support=[eid] if eid in outcomes["support"] else [])
            rows.append({"id": "OUT_%02d" % n, "outcome": value})
        fragment["outcomes"] = rows
    return fragment


def _quote_for(b, eid):
    """The first ADMITTED quote of an entry: a fact's first typed-corroborated quote, or (V01-003 C4) a decision's first
    attached quote that passed the same typed checks. A quote that merely occurs is never returned as evidence (R2:
    attaching a quote is not proof that it states the decided value), and an interpretation or a default has none."""
    quotes = admitted_quotes(b.ctx, eid)
    return quotes[0] if quotes else None


def _pick(b, ids):
    """The evidence a field SHOWS: the first entry within the destination's ceiling (facts come first in the lists
    quote_support builds), else the first at all. Choosing what to show never narrows provenance: the caller notes the
    whole support and evidence, so a private one still refuses as PRIVATE_DEPENDENCY."""
    within = [s for s in ids if _rank(b.ctx["effective"].get(s, CLASSIFICATIONS[-1])) <= _rank(b.ceiling)]
    return (within or list(ids))[0] if ids else None


def _ap_citable(b, eid, day):
    """The first ADMITTED quote of an entry (as _quote_for gives it) that the Assessment Program's own date rule
    (_assessment_program_cadence.date_tokens_present) also accepts for `day`, or None. That rule names a month only in
    full, so a passage this record admits through a month abbreviation (amended 2026-12-12, D6) is never handed to the
    Assessment Program as calendar evidence its own checker would refuse. Every ISO or full-name passage the record
    admits, that rule accepts, so for such a record this is exactly _quote_for."""
    for quote in admitted_quotes(b.ctx, eid):
        if _cadence.date_tokens_present(day, quote):
            return quote
    return None


def _derive_assessment_program(b, choices):
    ctx = b.ctx
    course = {"title": b.value("course.title", "course.title"), "label": b.value("course.label", "course.label"),
              "term": b.value("offering.term", "course.term")}
    path, sha = _syllabus_block(b, choices)
    b.note("syllabus.status", [], "source", derived_from="sources.syllabus.role official")
    start_res = b.res("calendar.term_start")
    end_res = b.res("assessment_program.calendar_end") or b.res("calendar.term_end")
    if end_res and end_res["field"] == "assessment_program.calendar_end" and end_res["status"] != "resolved":
        end_res = b.res("calendar.term_end")
    calendar = None
    if start_res and end_res and start_res["status"] == "resolved" and end_res["status"] == "resolved":
        start = _date(start_res["value"])
        end = _date(end_res["value"])
        start_ev, end_ev = quote_support(ctx, start_res), quote_support(ctx, end_res)
        boundary_support = start_res["support"] + end_res["support"]
        b.note("syllabus_declarations.calendar.term_start", start_res["governing"], start_res["class"],
               support=start_res["support"], evidence=_evidence_items(ctx, start_ev))
        b.note("syllabus_declarations.calendar.term_end", end_res["governing"], end_res["class"],
               support=end_res["support"], evidence=_evidence_items(ctx, end_ev))
        evidence, used = [], []
        for label, res, supporting in (("term_start", start_res, start_ev), ("term_end", end_res, end_ev)):
            if not supporting:
                b.block("AP_CALENDAR_EVIDENCE_MISSING", label,
                        "the Assessment Program cites a syllabus passage for every term boundary; %s %s is governed by "
                        "%s, no quoted syllabus fact on %s states it (a fact the decision departs from states another "
                        "date), and no attached quote of a governing decision passes the typed date checks%s"
                        % (label, res["value"], ", ".join(res["governing"]), res["field"],
                           _attached_refusals(ctx, res["governing"])))
                continue
            citable = [(s, _ap_citable(b, s, _date(res["value"]))) for s in supporting]
            citable = [(s, q) for s, q in citable if q is not None]
            if not citable:
                b.block("AP_CALENDAR_EVIDENCE_MISSING", label,
                        "the Assessment Program cites, for every term boundary, a syllabus passage its own date rule "
                        "accepts, and that rule names a month only in full; every admitted passage stating %s %s (%s) "
                        "writes its month abbreviated" % (label, res["value"], ", ".join(supporting)))
                continue
            used.append(citable[0][0])
            quote = citable[0][1]
            if quote not in evidence:
                evidence.append(quote)
        b.note("syllabus_declarations.calendar.term_evidence", start_res["governing"] + end_res["governing"],
               "derived", derived_from="for each term boundary, its first admitted passage: a supporting fact's "
                                       "typed-corroborated quote, else a governing decision's eligible attached quote",
               support=boundary_support, evidence=_evidence_items(ctx, used))
        weeks = []
        if end < start:
            b.block("AP_CALENDAR_OUT_OF_BOUNDS", "term_end", "the term end precedes the term start")
        else:
            count = (end - start).days // 7 + 1
            if not 1 <= count <= AP_MAX_WEEKS:
                b.block("AP_CALENDAR_OUT_OF_BOUNDS", "weeks", "the term spans %d arithmetic weeks; the Assessment "
                        "Program admits 1..%d" % (count, AP_MAX_WEEKS))
            weeks = [{"week": n, "start_date": (start + datetime.timedelta(days=7 * (n - 1))).isoformat(),
                      "label": AP_WEEK_LABEL % n} for n in range(1, count + 1)]
            b.note("syllabus_declarations.calendar.weeks", start_res["governing"] + end_res["governing"], "derived",
                   derived_from="arithmetic seven-day weeks from term_start through the week holding term_end; "
                                "labels follow the convention %r" % AP_WEEK_LABEL, support=boundary_support)
        no_class = []
        b.note("syllabus_declarations.calendar.no_class_dates", [], "derived",
               derived_from="every resolved calendar.no_class_date, in record order, each with its own passage")
        nc = b.res("calendar.no_class_date")
        if nc and nc["status"] == "resolved":
            for n, (value, eid, cls) in enumerate(nc["value"]):
                day = _date(value)
                quote = _quote_for(b, eid)
                if quote is None:
                    b.block("AP_CALENDAR_EVIDENCE_MISSING", eid, "no-class date %s is asserted by %s %s; a no-class "
                            "date is evidenced only by a quoted syllabus fact or by a decision's attached quote that "
                            "passes the typed no-class check%s" % (value, cls, eid, _attached_refusals(ctx, [eid])))
                    continue
                cited = _ap_citable(b, eid, day)
                if cited is None:
                    b.block("AP_CALENDAR_EVIDENCE_MISSING", eid, "no-class date %s is asserted by %s %s, and every "
                            "admitted passage stating it writes its month abbreviated; the Assessment Program's own date "
                            "rule names a month only in full and cites no such passage" % (value, cls, eid))
                    continue
                quote = cited
                if not (start <= day <= end):
                    b.block("AP_CALENDAR_OUT_OF_BOUNDS", eid, "no-class date %s falls outside the term" % value)
                    continue
                b.note("syllabus_declarations.calendar.no_class_dates[%d]" % n, [eid], cls,
                       derived_from="note from the date's weekday", support=[eid] if cls == "fact" else [],
                       evidence=_evidence_items(ctx, [eid]))
                no_class.append({"date": value, "note": "no class that %s" % WEEKDAYS[day.weekday()].capitalize(),
                                 "evidence": quote})
        calendar = {"term_start": start_res["value"], "term_end": end_res["value"], "term_evidence": evidence,
                    "weeks": weeks, "no_class_dates": no_class}
    return {"course": course, "syllabus": {"path": path, "sha256": sha, "status": "syllabus"},
            "syllabus_declarations": {"calendar": calendar}}


def _syllabus_support(b, field, what):
    """(resolution, evidence entry ids) for a guide identity field. The guide's identity rests on the syllabus's own
    words (R2): the quoted syllabus FACTS that state the resolved value, and (V01-003 C4) a governing decision's
    attached quotes that pass the same typed check. A decision may govern the value - one that confirms it keeps its
    facts as support - but a decision that changes it, a schedule-only fact, and an attached quote that merely occurs
    cannot stand in for them."""
    r = b.res(field)
    if not r or r["status"] != "resolved":
        return r, None
    supporting = quote_support(b.ctx, r)
    if supporting:
        return r, supporting
    b.block("GUIDE_IDENTITY_REQUIRES_SYLLABUS_WORDS", field,
            "the guide's syllabus identity %s rests on words the official syllabus says; %s %r is governed by %s, no "
            "quoted syllabus fact on %s states it, and no attached quote of a governing decision passes the typed "
            "check%s" % (what, field, r["value"], ", ".join(r["governing"]), field,
                         _attached_refusals(b.ctx, r["governing"])))
    return r, None


def _derive_instructor_guide_program(b, choices):
    ctx = b.ctx
    index = ctx["index"]
    label = b.value("course.label", "course.label")
    title = b.value("course.title", "course.title")
    term = b.value("offering.term", "course.term")
    course = {"label": label, "title": title, "term": term,
              "version": b.value("offering.course_version", "course.version"),
              "offering": b.value("offering.section", "course.offering")}
    instructor = b.value("offering.instructor", "course.instructor")
    if instructor is not None:
        course["instructor"] = instructor
    path, sha = _syllabus_block(b, choices)
    label_res, label_ev = _syllabus_support(b, "course.label", "course label")
    title_res, title_ev = _syllabus_support(b, "course.title", "title")
    term_res, term_ev = _syllabus_support(b, "offering.term", "term")
    identity = None
    if label_ev and title_ev and term_ev:
        shown = _pick(b, label_ev)
        identity = {"course_label": label, "title": title, "term": term,
                    "evidence": b.passage("sources.official_syllabus.identity.evidence", _quote_for(b, shown))}
        governing = label_res["governing"] + title_res["governing"] + term_res["governing"]
        # V01-003 C1 audit: the identity's provenance carries each field's FULL matching support (a schedule-field fact
        # of the same value included), not only the part that is quoted
        b.note("sources.official_syllabus.identity", governing,
               "fact" if all(index[g][0] == "fact" for g in governing) else "decision",
               support=label_res["support"] + title_res["support"] + term_res["support"],
               evidence=_evidence_items(ctx, label_ev + title_ev + term_ev),
               shown=(evidence_kind(ctx, shown), shown))
    schedule = ctx["sources"].get("schedule")
    if schedule is not None:
        for key, value in (("course_label", label), ("term", term), ("course_version", course["version"]),
                           ("offering", course["offering"])):
            if value is not None and str(schedule.get(key)) != str(value):
                b.block("SCHEDULE_IDENTITY_CONFLICT", key, "the bound schedule names %s %r and the derived guide "
                        "identity is %r; the schedule binds by exact equality" % (key, schedule.get(key), value))
        b.note("sources.schedule_calendar.path", [], "source", derived_from="sources.schedule_calendar.path")
        b.note("sources.schedule_calendar.sha256", [], "source", derived_from="sources.schedule_calendar.sha256")
    facts = []
    eligible = [eid for eid in ctx["order"] if index[eid][0] == "fact" and eid in ctx["sound"]
                and index[eid][1].get("field") in GUIDE_KIND_BY_FIELD and _quote_for(b, eid)]
    requested = choices.get("guide_facts")
    if requested is not None:
        for fid in requested:
            if fid not in index or index[fid][0] != "fact" or index[fid][1].get("field") not in GUIDE_KIND_BY_FIELD:
                b.block("NOT_A_GUIDE_FACT", fid, "%s is not a quoted syllabus statement of a guide kind (%s)"
                        % (fid, sorted(GUIDE_KIND_BY_FIELD)))
            elif ctx["effective"].get(fid) == "private_lms":
                b.block("PRIVATE_FACT_EXCLUDED", fid, "%s is private; the guide fragment never carries it" % fid)
        selected = [eid for eid in eligible if eid in requested]
    else:
        selected = eligible
    b.note("sources.official_syllabus.facts", [], "derived",
           derived_from="the quoted public syllabus statements of a guide kind, in record order, optionally narrowed "
                        "by the guide_facts choice; private statements are excluded by rule")
    for eid in eligible:
        if ctx["effective"].get(eid) == "private_lms":
            b.excluded_private.append(eid)
    for eid in selected:
        if ctx["effective"].get(eid) == "private_lms":
            continue
        e = index[eid][1]
        kind = GUIDE_KIND_BY_FIELD[e["field"]]
        n = len(facts)
        statement_res = b.res("guide.fact_statement", eid)
        statement = e.get("value")
        if statement_res and statement_res["status"] == "resolved":
            statement = statement_res["value"]
            b.note("sources.official_syllabus.facts[%d].statement" % n, statement_res["governing"], statement_res["class"])
        row = {"fact_id": eid, "kind": kind, "statement": statement,
               "evidence": b.passage("sources.official_syllabus.facts[%d].evidence" % n, _quote_for(b, eid))}
        if kind == "assessment_inventory":
            fam = b.res("guide.assessment_family", eid)
            if not fam or fam["status"] != "resolved":
                if requested is not None:
                    b.block("GUIDE_FAMILY_MISSING", eid, "the guide admits an assessment_inventory fact only with a "
                            "family from %s" % list(GUIDE_FAMILIES))
                else:
                    b.omitted.append({"fact": eid, "reason": "no guide assessment family is resolved for it"})
                continue
            row["family"] = fam["value"]
            b.note("sources.official_syllabus.facts[%d].family" % n, fam["governing"], fam["class"])
        b.note("sources.official_syllabus.facts[%d]" % n, [eid], "fact", support=[eid])
        facts.append(row)
    week_facts = []
    weeks = b.res("calendar.week_count")
    weeks_declared = None
    if weeks and weeks["status"] == "resolved":
        supporting = quote_support(ctx, weeks)
        if not supporting:
            b.block("QUOTED_WEEK_COUNT_REQUIRED", "calendar.week_count",
                    "the Program's completeness is quote-evidenced; the week count %r is governed by %s, no quoted "
                    "syllabus fact states it, and no attached quote of a governing decision passes the typed "
                    "week-count check%s" % (weeks["value"], ", ".join(weeks["governing"]),
                                            _attached_refusals(ctx, weeks["governing"])))
        else:
            weeks_declared = weeks["value"]
            b.note("term_calendar.weeks_declared", weeks["governing"], weeks["class"], support=weeks["support"],
                   evidence=_evidence_items(ctx, supporting))
            week_facts.append(_guide_calendar_row(b, weeks, supporting, "week_count", len(week_facts)))
    for field in ("calendar.term_start", "calendar.term_end"):
        r = b.res(field)
        if not r or r["status"] != "resolved":
            continue                 # an optional boundary the record does not state carries no row (retained)
        supporting = quote_support(ctx, r)
        if not supporting:           # a changed boundary with no eligible evidence (retained)
            b.omitted.append({"field": field, "reason": "%s %s (governed by %s) has no eligible quoted syllabus "
                                                        "evidence - no quoted fact states it and no attached quote of "
                                                        "a governing decision passes the typed date check - so the "
                                                        "guide carries no term-boundary row for it"
                                                        % (field, r["value"], ", ".join(r["governing"]))})
            continue
        # V01-003 C2: the row carries its resolution's governors and full support; a private one refuses it by name
        week_facts.append(_guide_calendar_row(b, r, supporting, "term_boundary", len(week_facts)))
    fragment = {"course": course,
                "sources": {"official_syllabus": {"path": path, "sha256": sha, "identity": identity, "facts": facts},
                            "schedule_calendar": {"path": choices.get("schedule_path")
                                                  or str(ctx["sources"].get("schedule_path") or "").split("/")[-1],
                                                  "sha256": ctx["sources"].get("schedule_sha256")}},
                "term_calendar": {"weeks_declared": weeks_declared, "facts": week_facts}}
    reserve = b.res("guide.extra_problem_reserve_min")
    if reserve and reserve["status"] == "resolved":
        b.note("extra_problem_reserve.min_per_meeting", reserve["governing"], reserve["class"])
        fragment["extra_problem_reserve"] = {"min_per_meeting": reserve["value"]}
    return fragment


def _guide_calendar_row(b, res, supporting, kind, n):
    """V01-003 C2: one term-calendar row built from its RESOLUTION. Its provenance keeps the resolution's governing
    entries and class and its FULL matching support, with every piece of admitted quote evidence by kind; the passage
    the row SHOWS (the first eligible evidence within the ceiling, facts first) is recorded apart as shown_evidence
    and never narrows that closure. So a private governor, or private matching support in another passage, refuses the
    row as PRIVATE_DEPENDENCY before a fragment is emitted, and a shown passage that is itself private text refuses as
    EVIDENCE_PASSAGE_PRIVATE as well. The row's fact_id names the entry whose passage it shows (a decision's id when the
    passage is that decision's eligible attached quote; provenance keeps its kind)."""
    shown = _pick(b, supporting)
    quote = _quote_for(b, shown)
    statement_res = b.res("guide.fact_statement", shown)
    statement = statement_res["value"] if statement_res and statement_res["status"] == "resolved" else quote
    if statement_res and statement_res["status"] == "resolved":
        b.note("term_calendar.facts[%d].statement" % n, statement_res["governing"], statement_res["class"])
    b.note("term_calendar.facts[%d]" % n, res["governing"], res["class"], support=res["support"],
           evidence=_evidence_items(b.ctx, supporting), shown=(evidence_kind(b.ctx, shown), shown))
    return {"fact_id": shown, "kind": kind, "statement": statement,
            "evidence": b.passage("term_calendar.facts[%d].evidence" % n, quote)}


_BUILDERS = {"course_draft": _derive_course_draft, "assessment_program": _derive_assessment_program,
             "instructor_guide_program": _derive_instructor_guide_program}


def _still_required(destination, fragment):
    if destination == "course_draft":
        keys = [k for k in _cd_plan.REQUIRED_FIELDS if k not in fragment]
        return keys + ["syllabus_facts.calendar.unit_count"]
    if destination == "assessment_program":
        want = [k for k in _ap_plan.PLAN_KEYS
                if k not in ("resolution", "unresolved_blockers", "assumptions", "ambiguities", "visual_contract")]
        return [k for k in want if k not in fragment] + ["syllabus_declarations.families"]
    keys = [k for k in list(_igp_plan.PLAN_KEYS) + list(_igp_plan.REQUEST_KEYS) if k not in fragment]
    return keys + ["sources.public_course"]


def derive(record, destination, *, input_root, repo_root=None, choices=None, overrides=None):
    """Derive ONE destination's partial request fragment from ONE record. A record with findings refuses
    (InterpretationError); a valid record whose destination cannot be served returns status "blocked" with
    named blockers and no fragment. Deterministic: the same record, sources, and choices give the same bytes."""
    if destination not in DESTINATIONS:
        raise InterpretationError("unknown destination %r; one of %s" % (destination, list(DESTINATIONS)))
    choices = _choices(destination, choices)
    if isinstance(record, dict) and record.get("scope") == ORDINARY_SCOPE:
        # O2: an ordinary record feeds a derivation only while the route's owner activation stands (read first; an
        # invalid one refuses). A synthetic_fixture record is derived exactly as before.
        route_authority(record, repo_root)
    ctx = analyze(record, input_root, repo_root, overrides)
    if ctx["findings"]:
        raise InterpretationError("the record does not validate, and nothing is derived from an invalid record: %s"
                                  % "; ".join("%s at %s" % (f["code"], f["where"]) for f in ctx["findings"][:6]))
    b = _Build(record, ctx, destination)
    not_blocking, accepted = _common_blockers(b)
    fragment = _BUILDERS[destination](b, choices)
    carried = list(b.carried)
    if destination == "assessment_program" and len(carried) > AP_MAX_BLOCKERS:
        b.block("TOO_MANY_BLOCKERS", "unresolved_blockers", "%d carried blockers exceed the Assessment Program's %d"
                % (len(carried), AP_MAX_BLOCKERS))
    fragment["unresolved_blockers"] = carried
    b.note("unresolved_blockers", [], "derived", derived_from="open blocking questions and unsettled capability "
                                                              "gaps for this workflow, by id only")
    displaced, superseded = [], []
    for key in sorted(ctx["resolution"], key=lambda k: (k[0], str(k[1]))):
        r = ctx["resolution"][key]
        displaced.extend(r["displaced_defaults"])
        superseded.extend({"interpretation": i, "by": r["governing"][0]} for i in r["superseded"])
        superseded.extend({"interpretation": i, "by": "facts or decisions on %s" % r["field"]} for i in r["not_applied"])
    blocked = bool(b.blockers)
    return {
        "schema_type": RESULT_SCHEMA,
        "grammar_version": str(record.get("grammar_version")),   # the record's own edition (O1)
        "destination": destination,
        "record": dict(ctx["identity"]),
        "status": "blocked" if blocked else "derived",
        "fragment_kind": "partial_request_fragment",
        "executable_plan": False,
        "fragment": None if blocked else fragment,
        "blockers": b.blockers,
        "provenance": {} if blocked else dict(sorted(b.provenance.items())),
        "unresolved_blockers_carried": carried,
        "catalog_identity": dict(ctx["label_offering"]),
        "open_questions_not_blocking": not_blocking,
        "accepted_capability_gaps": accepted,
        "defaults_not_applied": displaced,
        "interpretations_not_applied": superseded,
        "excluded_private_facts": sorted(set(b.excluded_private)),
        "omitted_with_reason": b.omitted,
        "still_required_from_session": [] if blocked else _still_required(destination, fragment),
        "grants_no_authority": dict(NO_AUTHORITY),
        "limitations": list(LIMITATIONS),
    }


def derive_course_draft(record, **kwargs):
    return derive(record, "course_draft", **kwargs)


def derive_assessment_program(record, **kwargs):
    return derive(record, "assessment_program", **kwargs)


def derive_instructor_guide_program(record, **kwargs):
    return derive(record, "instructor_guide_program", **kwargs)


def composed_guide_identity(fragment):
    """The printed guide course line the weekly kernel composes (label, a hyphen, the offering)."""
    course = (fragment or {}).get("course") or {}
    return "%s-%s" % (course.get("label"), course.get("offering"))


# =====================================================================================================
# THE ROUTE GATE (O2): the proposal, the two authority grammars, and the one admission rule
# =====================================================================================================
def _governed_record(repo_root, rel, what, expected_sha=None):
    """(record, raw sha256) for ONE governed record at its FIXED repository path, link-swept; (None, None) when
    absent. A digest disagreement or an unreadable record refuses. A present file whose YAML is empty or null
    returns (None, sha256): presence is the digest, never the parsed value, so its reader validates it and refuses."""
    path = os.path.abspath(os.path.join(str(repo_root), *rel.split("/")))
    for anc in _adg._ancestors(path):
        if os.path.exists(anc) and _adg._link_like(anc):
            raise InterpretationError("%s reaches through a symlink or junction at %s" % (what, anc))
    if not os.path.isfile(path):
        return None, None
    actual = file_digest(path)
    if expected_sha is not None and actual != str(expected_sha):
        raise InterpretationError("ROUTE AUTHORITY DRIFT: %s hashes to %s... and the plan binds %s...; the record the "
                                  "plan was resolved under changed, so resolve a revised plan and record a fresh approval"
                                  % (rel, actual[:12], str(expected_sha)[:12]))
    try:
        with open(path, encoding="utf-8") as fh:
            record = yaml.safe_load(fh)
    except (OSError, UnicodeDecodeError, yaml.YAMLError) as exc:
        raise InterpretationError("%s could not be read as YAML (%s)" % (rel, " ".join(str(exc).split())[:160]))
    return record, actual


def validate_route_proposal(record):
    """Everything wrong with the route's proposal record. Empty list = sound."""
    if not isinstance(record, dict):
        return ["the route proposal is not a mapping"]
    errors = []
    if record.get("schema_type") != ROUTE_PROPOSAL_SCHEMA:
        errors.append("the route proposal's schema_type %r is not %s" % (record.get("schema_type"),
                                                                        ROUTE_PROPOSAL_SCHEMA))
    for key in sorted(set(record) - set(ROUTE_PROPOSAL_REQUIRED)):
        errors.append("the route proposal carries %r, which its closed grammar does not admit" % key)
    for key in ROUTE_PROPOSAL_REQUIRED:
        if record.get(key) in (None, "", [], {}):
            errors.append("the route proposal declares no %s" % key)
    if record.get("proposal_id") != ROUTE_PROPOSAL_ID:
        errors.append("the route proposal's id %r is not %s" % (record.get("proposal_id"), ROUTE_PROPOSAL_ID))
    if record.get("status") != "proposed":
        errors.append("the route proposal's status %r is not proposed; ratifying it is the owner's act, recorded "
                      "elsewhere" % record.get("status"))
    if _date(str(record.get("proposed_on"))) is None:
        errors.append("the route proposal's proposed_on is not a real YYYY-MM-DD date")
    grants = record.get("grants_no_authority")
    if not isinstance(grants, dict) or not grants or any(v is not False for v in grants.values()):
        errors.append("the route proposal's grants_no_authority is not a mapping of flags that are all false")
    if not isinstance(record.get("human_reserved"), list):
        errors.append("the route proposal's human_reserved is not a list")
    return errors


def validate_route_authority(record, root=None, expected_kind=None):
    """Everything wrong with one route authority record, in the closed grammar the proposal describes. Empty list =
    sound. With `root`, the proposal binding and every admitted synthetic syllabus are re-measured on disk."""
    if not isinstance(record, dict):
        return ["the route authority record is not a mapping"]
    if record.get("schema_type") != ROUTE_AUTHORITY_SCHEMA:
        return ["the route authority's schema_type %r is not %s" % (record.get("schema_type"), ROUTE_AUTHORITY_SCHEMA)]
    kind = record.get("authority_kind")
    if kind not in ROUTE_AUTHORITY_KEYS:
        return ["the route authority kind %r is not one of %s" % (kind, sorted(ROUTE_AUTHORITY_KEYS))]
    errors = []
    if expected_kind is not None and kind != expected_kind:
        errors.append("the record at the %s path declares authority_kind %r" % (expected_kind, kind))
    for key in sorted(set(record) - set(ROUTE_AUTHORITY_KEYS[kind])):
        errors.append("the %s record carries %r, which its closed grammar does not admit" % (kind, key))
    for key in ROUTE_AUTHORITY_KEYS[kind]:
        if record.get(key) in (None, "", [], {}):
            errors.append("the %s record declares no %s" % (kind, key))
    if not ROUTE_AUTHORITY_ID_RX.match(str(record.get("authority_id") or "")):
        errors.append("authority_id %r is outside %s" % (record.get("authority_id"), ROUTE_AUTHORITY_ID_RX.pattern))
    if record.get("status") != ROUTE_AUTHORITY_STATUS[kind]:
        errors.append("the %s record's status %r is not %r" % (kind, record.get("status"), ROUTE_AUTHORITY_STATUS[kind]))
    grants = record.get("grants_no_authority")
    if not isinstance(grants, dict) or set(grants) != set(ROUTE_NO_AUTHORITY_KEYS):
        errors.append("grants_no_authority must name exactly %s" % list(ROUTE_NO_AUTHORITY_KEYS))
    elif any(grants.get(k) is not False for k in ROUTE_NO_AUTHORITY_KEYS):
        errors.append("a grants_no_authority flag is not false; a route authority admits records into the route and "
                      "grants nothing else")
    capability = record.get("capability")
    proposal = None
    if not isinstance(capability, dict) or set(capability) != {"record", "sha256"}:
        errors.append("capability is not exactly {record, sha256}")
    elif capability.get("record") != ROUTE_PROPOSAL_PATH:
        errors.append("capability names %r, not the route proposal %s" % (capability.get("record"), ROUTE_PROPOSAL_PATH))
    elif not SHA256_RX.match(str(capability.get("sha256") or "")):
        errors.append("capability.sha256 is not 64 lowercase hex")
    elif root is not None:
        try:
            proposal, actual = _governed_record(root, ROUTE_PROPOSAL_PATH, "the route proposal")
        except InterpretationError as exc:
            errors.append(str(exc))
            actual = None
        if proposal is None and actual is None:
            errors.append("the route proposal %s is not on disk" % ROUTE_PROPOSAL_PATH)
        elif actual != capability.get("sha256"):
            errors.append("capability binds the route proposal at %s... and it hashes to %s...; an authority over a "
                          "changed proposal authorizes nothing" % (str(capability.get("sha256"))[:12], str(actual)[:12]))
        else:
            errors.extend("the route proposal: %s" % e for e in validate_route_proposal(proposal))
    if kind == "ordinary_activation":
        maker = str(record.get("decision_maker") or "")
        # the shared human-authorship screen AND the Course Draft owner-decision screen: its vocabulary and its
        # name matcher (scripts/_name_screen.py), both read through the plan checker
        if maker and (non_human_author(maker, str(record.get("authority_id") or ""))
                      or (any(t in maker.casefold() for t in _cd_plan.NON_HUMAN_DECIDERS)
                          and _cd_plan._name_screen.matches(maker, _cd_plan.NON_HUMAN_DECIDERS))):
            errors.append("decision_maker %r is not a named human; activating the route is the owner's decision" % maker)
        if maker and str(record.get("recorded_by") or "").strip() == maker.strip():
            errors.append("recorded_by equals decision_maker; the interface that wrote the record and the human who "
                          "decided are different roles")
        if record.get("decision_source") != "explicit_decision_in_session":
            errors.append("decision_source %r is not explicit_decision_in_session" % record.get("decision_source"))
        activated = _date(str(record.get("activated_on")))
        if activated is None:
            errors.append("activated_on %r is not a real YYYY-MM-DD date" % record.get("activated_on"))
        elif isinstance(proposal, dict) and _date(str(proposal.get("proposed_on"))) is not None \
                and activated < _date(str(proposal.get("proposed_on"))):
            errors.append("activated_on precedes the route proposal's proposed_on")
    else:
        if record.get("human_decision") != "none":
            errors.append("a synthetic evaluation authority records human_decision %r; it claims no human decision"
                          % record.get("human_decision"))
        admits = record.get("admits")
        if not isinstance(admits, list) or not admits:
            errors.append("a synthetic evaluation authority admits nothing")
            admits = []
        seen = set()
        for n, item in enumerate(admits, 1):
            what = "admits[%d]" % n
            if not isinstance(item, dict) or set(item) != set(ROUTE_ADMIT_KEYS):
                errors.append("%s is not exactly %s" % (what, list(ROUTE_ADMIT_KEYS)))
                continue
            rel = str(item.get("syllabus") or "")
            if _safe_rel(rel) or not rel.startswith(ROUTE_SYNTHETIC_ROUTE) or not rel.endswith(".md"):
                errors.append("%s syllabus %r is not a committed synthetic Markdown fixture under %s"
                              % (what, rel, ROUTE_SYNTHETIC_ROUTE))
                continue
            if not SHA256_RX.match(str(item.get("syllabus_sha256") or "")):
                errors.append("%s syllabus_sha256 is not 64 lowercase hex" % what)
            if not ROUTE_SYNTHETIC_LABEL_RX.match(str(item.get("course_label") or "")):
                errors.append("%s course_label %r is not a synthetic label (SYN <digits>)" % (what, item.get("course_label")))
            pair = (str(item.get("syllabus_sha256")), str(item.get("course_label")))
            if pair in seen:
                errors.append("%s repeats an admitted pair" % what)
            seen.add(pair)
            if root is not None:
                path = os.path.abspath(os.path.join(str(root), *rel.split("/")))
                linked = [anc for anc in _adg._ancestors(path) if os.path.exists(anc) and _adg._link_like(anc)]
                if linked:
                    errors.append("%s syllabus %s reaches through a symlink or junction at %s" % (what, rel, linked[0]))
                    continue
                if not os.path.isfile(path):
                    errors.append("%s syllabus %s is not on disk" % (what, rel))
                    continue
                if file_digest(path) != item.get("syllabus_sha256"):
                    errors.append("%s syllabus %s hashes to %s..., not the admitted %s..."
                                  % (what, rel, file_digest(path)[:12], str(item.get("syllabus_sha256"))[:12]))
                with open(path, encoding="utf-8", errors="replace") as fh:
                    if not fh.readline().startswith(ROUTE_SYNTHETIC_MARKER):
                        errors.append("%s syllabus %s does not open with the %r marker; only a wholly synthetic "
                                      "syllabus is admitted for synthetic evaluation" % (what, rel, ROUTE_SYNTHETIC_MARKER))
    return errors


def route_authority(record, repo_root=None, ctx=None):
    """THE GATE (O2): the authority that admits ONE record into the route, as {kind, record, sha256}. The owner
    activation is read FIRST, always, and an invalid one refuses and never falls through. An ordinary record is
    admitted only by a valid owner activation; a synthetic_fixture record only by the synthetic evaluation authority,
    for its exact committed (syllabus digest, course label) pairs, which needs the record's analysis (`ctx`). No flag,
    parameter or environment variable is read here."""
    base = str(repo_root or ROOT)
    owner_rel = ROUTE_AUTHORITY_PATHS["ordinary_activation"]
    owner, owner_sha = _governed_record(base, owner_rel, "the route's owner activation")
    if owner_sha is not None:
        problems = validate_route_authority(owner, root=base, expected_kind="ordinary_activation")
        if problems:
            raise InterpretationError("the route's owner activation at %s does not validate, and an invalid owner record "
                                      "admits nothing and never falls through:\n  - %s"
                                      % (owner_rel, "\n  - ".join(problems[:6])))
    if (record or {}).get("scope") == ORDINARY_SCOPE:
        if owner_sha is None:
            raise InterpretationError(ROUTE_NOT_ACTIVATED)
        return {"kind": "ordinary_activation", "record": owner_rel, "sha256": owner_sha}
    synth_rel = ROUTE_AUTHORITY_PATHS["synthetic_evaluation"]
    synth, synth_sha = _governed_record(base, synth_rel, "the route's synthetic evaluation authority")
    if synth_sha is None:
        raise InterpretationError("a synthetic_fixture record reaches the ordinary route only under its synthetic "
                                  "evaluation authority, which stands only in disposable validation worlds; none stands "
                                  "at %s, and nothing was derived" % synth_rel)
    problems = validate_route_authority(synth, root=base, expected_kind="synthetic_evaluation")
    if problems:
        raise InterpretationError("the route's synthetic evaluation authority at %s does not validate and admits "
                                  "nothing:\n  - %s" % (synth_rel, "\n  - ".join(problems[:6])))
    if ctx is None:
        raise InterpretationError("a synthetic_fixture record is admitted only after its analysis")
    label = (ctx["resolution"].get(("course.label", None)) or {}).get("value")
    pair = (str(ctx["sources"].get("syllabus_sha256")), str(label))
    admitted = {(str(i.get("syllabus_sha256")), str(i.get("course_label"))) for i in synth.get("admits") or []
                if isinstance(i, dict)}
    if pair not in admitted:
        raise InterpretationError("the route's synthetic evaluation authority admits only its named synthetic syllabi "
                                  "(exact syllabus digest and SYN course label); this record's syllabus and label %r "
                                  "are not among them. Synthetic evaluation never stands in for the owner activation a "
                                  "real offering needs." % label)
    return {"kind": "synthetic_evaluation", "record": synth_rel, "sha256": synth_sha}


def route_capability(repo_root=None):
    """The route proposal's binding {record, sha256}; the gate has already validated it through the authority."""
    _record, actual = _governed_record(str(repo_root or ROOT), ROUTE_PROPOSAL_PATH, "the route proposal")
    if actual is None:
        raise InterpretationError("the route proposal %s is missing; the route has no capability record"
                                  % ROUTE_PROPOSAL_PATH)
    return {"record": ROUTE_PROPOSAL_PATH, "sha256": actual}


# =====================================================================================================
# THE COMPLETE DERIVATION (O3) - record + chosen configuration + run choices -> ONE complete plan request
# =====================================================================================================
PLAN_REQUEST_LIMITATIONS = (
    "The request is complete in the Course Draft plan grammar and resolves under the kernel, but it is not a plan "
    "anyone approved: draft-plan resolves it, the one plain-language approval decides it, and nothing here approves, "
    "produces, or publishes anything.",
    "Record-backed values come from one saved reading of one syllabus; quote occurrence and typed corroboration are "
    "bounded mechanical evidence, not certification that the reading is right.",
    "Pages, lab text, and downloads are never derived: they are authored per run under the approved plan.",
)
PLAN_REQUEST_NO_AUTHORITY = {"approval": False, "write_authorization": False, "correctness_certification": False,
                             "accessibility_certification": False, "release_authority": False,
                             "private_content_access": False, "declassification": False}
RUN_CHOICE_REQUIRED = ("schema_type", "plan_id", "target_root")
RUN_CHOICE_OPTIONAL = ("labs",)
PLAN_ID_RX = re.compile(r"^cdp-[a-z0-9][a-z0-9.-]{2,80}$")
LAB_RUN_REQUIRED = ("title", "purpose", "workload", "setup", "demonstration", "downloads")
LAB_RUN_OPTIONAL = ("demonstration_reason", "adjusted", "adjustment_reason")
NOTES_FAMILY, LAB_FAMILY = "weekly_notes", "instructional_labs"
# The plan grammar's fixed values (check_course_draft_plan_structure refuses anything else), emitted as constants.
FIXED_SOURCE_POSTURE = (("student_cost", "zero_cost_required"), ("primary_source_of_truth", "course_site"))
FIXED_LOCAL_PREVIEW = {"intent": True, "mode": "disabled_execution_quarto"}
FIXED_CEILING = {"draft_only": True, "no_publish": True, "no_lms": True, "no_release": True}
BINDING_REQUEST_KEYS = _cd_plan.OFFERING_BINDING_REQUEST_KEYS
BINDING_RESOLVER_KEYS = _cd_plan.OFFERING_BINDING_RESOLVER_KEYS
SHAPE_PHRASES = {"notes_only": "lecture notes for every unit, no labs",
                 "lab_led": "a lab for every unit, with no lecture-note pages",
                 "notes_with_companion_labs": "lecture notes for every unit, with a companion lab on the units the "
                                              "unit plan chooses"}


def _kernel():
    """The Course Draft kernel, imported lazily: it imports this module lazily too, and only for a bound plan."""
    import _course_draft
    return _course_draft


def load_bound_record(input_root, rel):
    """(record, raw sha256) for ONE record file under an input root: a safe relative path, no link between the input
    root and the file, strict UTF-8 YAML."""
    reason = _safe_rel(rel)
    if reason:
        raise InterpretationError("the offering record path %r %s" % (rel, reason))
    root = os.path.abspath(str(input_root))
    path = os.path.abspath(os.path.join(root, *str(rel).split("/")))
    try:
        inside = os.path.normcase(os.path.commonpath([root, path])) == os.path.normcase(root)
    except ValueError:
        inside = False
    if not inside or os.path.normcase(path) == os.path.normcase(root):
        raise InterpretationError("the offering record path %r leaves the input root" % rel)
    node = os.path.dirname(path)
    while True:
        if os.path.exists(node) and _adg._link_like(node):
            raise InterpretationError("the offering record %s is reached through a symlink or junction at %s" % (rel, node))
        if os.path.normcase(node) == os.path.normcase(root) or os.path.dirname(node) == node:
            break
        node = os.path.dirname(node)
    if _adg._link_like(path) or not os.path.isfile(path):
        raise InterpretationError("no offering record at %s under the input root" % rel)
    actual = file_digest(path)
    try:
        record = load_record(path)
    except (OSError, UnicodeDecodeError, yaml.YAMLError) as exc:
        raise InterpretationError("the offering record %s is not readable YAML (%s)" % (rel, " ".join(str(exc).split())[:160]))
    if not isinstance(record, dict):
        raise InterpretationError("the offering record %s is not a mapping" % rel)
    return record, actual


def run_choice_problems(choices):
    """Everything wrong with one run-choices mapping (closed grammar). Empty list = sound."""
    if not isinstance(choices, dict):
        return ["the run choices are not a mapping"]
    errors = []
    for key in sorted(set(choices) - set(RUN_CHOICE_REQUIRED + RUN_CHOICE_OPTIONAL)):
        errors.append("the run choices carry %r, which their closed grammar does not admit (plan id, target root, "
                      "and the per-lab fields the session supplies)" % key)
    for key in RUN_CHOICE_REQUIRED:
        if key not in choices:
            errors.append("the run choices declare no %s" % key)
    if choices.get("schema_type") != RUN_CHOICES_SCHEMA:
        errors.append("the run choices' schema_type %r is not %s" % (choices.get("schema_type"), RUN_CHOICES_SCHEMA))
    if not PLAN_ID_RX.match(str(choices.get("plan_id") or "")):
        errors.append("plan_id %r is not cdp-<lowercase slug>" % choices.get("plan_id"))
    target = choices.get("target_root")
    if not isinstance(target, str) or not target.strip() or "\n" in target:
        errors.append("target_root is one non-empty path")
    labs = choices.get("labs", {})
    if not isinstance(labs, dict):
        errors.append("labs maps unit ids to the per-lab fields the session supplies")
        labs = {}
    if any(not isinstance(uid, str) for uid in labs):
        errors.append("labs keys are unit ids written as text (quote a numeric id): %s"
                      % sorted(repr(uid) for uid in labs if not isinstance(uid, str)))
        labs = {uid: lab for uid, lab in labs.items() if isinstance(uid, str)}
    for uid, lab in sorted(labs.items()):
        extra = sorted(set(lab or {}) - set(LAB_RUN_REQUIRED + LAB_RUN_OPTIONAL)) if isinstance(lab, dict) else None
        if extra is None:
            errors.append("labs.%s is not a mapping" % uid)
        elif extra:
            errors.append("labs.%s carries %s; a run supplies only %s (which units carry labs, and their basis, come "
                          "from the record)" % (uid, extra, list(LAB_RUN_REQUIRED + LAB_RUN_OPTIONAL)))
        elif [k for k in LAB_RUN_REQUIRED if k not in lab]:
            errors.append("labs.%s lacks %s" % (uid, [k for k in LAB_RUN_REQUIRED if k not in lab]))
    return errors


def _excerpt(text, limit=90):
    words, out = " ".join(str(text or "").split()).split(" "), ""
    for word in words:
        if len(out) + len(word) + 1 > limit:
            return out + " ..."
        out = (out + " " + word).strip()
    return out


def _public_quote(ctx, ids):
    """A short verbatim excerpt of the first admitted quote among these entries that is within the public ceiling."""
    for eid in ids or []:
        if eid in ctx["index"] and _rank(ctx["effective"].get(eid, CLASSIFICATIONS[-1])) <= _rank("public_eligible"):
            quotes = admitted_quotes(ctx, eid)
            if quotes:
                return _excerpt(quotes[0])
    return None


def _origin(ctx, field, about=None):
    """Where one resolved value came from, in plain words (for the approval summary). None when unresolved."""
    res = ctx["resolution"].get((field, about))
    if not res or res["status"] != "resolved":
        return None
    index = ctx["index"]
    if FIELDS[field]["multi"]:
        classes = [cls for _v, _e, cls in res["value"]]
        return ", ".join("%d %s" % (classes.count(c), label) for c, label in
                         (("fact", "from the syllabus"), ("interpretation", "proposed by me from the syllabus"),
                          ("decision", "by your decision")) if classes.count(c))
    cls, governing = res["class"], res["governing"]
    if cls == "fact":
        quote = _public_quote(ctx, res["support"] or governing)
        return "the syllabus" + (' ("%s")' % quote if quote else "")
    if cls == "decision":
        entry = index[governing[0]][1]
        quote = _public_quote(ctx, res["support"])
        return ('your decision of %s ("%s")' % (entry.get("decided_on"), _excerpt(entry.get("words"), 70))
                + ('; the syllabus says "%s"' % quote if quote else ""))
    if cls == "interpretation":
        entry = index[governing[0]][1]
        basis = [x for x in entry.get("basis") or [] if x in index and index[x][0] == "fact"]
        quote = _public_quote(ctx, basis)
        word = {"proposal": "my proposal from", "restatement": "my restatement of"}.get(entry.get("mode"),
                                                                                        "my reading of")
        return "%s the syllabus%s" % (word, (' ("%s")' % quote) if quote else "")
    return None


def _question_private(ctx, question):
    """True when an open question may touch material above the public ceiling: it concerns a field private by kind,
    a field any entry of which is effectively above public_eligible, or a gap whose requirement is (or cannot be
    read). A question's own words are the session's; what it concerns decides whether they may be quoted."""
    index, effective = ctx["index"], ctx["effective"]

    def above(eid):
        return _rank(effective.get(eid, CLASSIFICATIONS[-1])) > _rank("public_eligible")

    concerns = question.get("concerns") or {}
    fields = set(concerns.get("fields") or [])
    if "gap" in concerns:
        gap = index[concerns["gap"]][1] if concerns["gap"] in index else {}
        requirement = list(gap.get("requirement") or [])
        if not requirement or any(f not in index or above(f) for f in requirement):
            return True
        fields |= {index[f][1].get("field") for f in requirement}
    if any(f not in FIELDS or FIELDS[f]["inherent"] == "private_lms" for f in fields):
        return True                      # a pseudo-field (the grading scheme, a bound source) is never quoted
    return any(above(eid) for eid, (_cls, entry) in index.items() if entry.get("field") in fields)


def _modifier_label(mid):
    return _kernel().MODIFIER_LABELS.get(str(mid), "a course-specific adjustment")


def derive_course_draft_plan(record_path, *, input_root, repo_root=None, run_choices=None, with_scope=True):
    """O3: ONE complete Course Draft plan request from ONE saved reading, its chosen starting configuration, and the
    run's own choices - or a blocked result naming everything still open. Deterministic and read-only: the same record,
    sources, configuration, authority and choices give the same bytes, and nothing is written. The gate runs first
    (O2); an invalid record, invalid run choices, or no admitting authority refuses (InterpretationError). Production
    scope is the kernel's own resolution of the request (with_scope), never restated here; the plan binding re-derives
    without it, because the kernel's silent-weakening rule governs the scope at every seam."""
    base = str(repo_root or ROOT)
    record, record_sha = load_bound_record(input_root, record_path)
    authority = route_authority(record, base) if record.get("scope") == ORDINARY_SCOPE else None
    problems = run_choice_problems(run_choices)
    if problems:
        raise InterpretationError("the run choices do not validate:\n  - " + "\n  - ".join(problems[:8]))
    ctx = analyze(record, input_root, base)
    if ctx["findings"]:
        raise InterpretationError("the record does not validate, and nothing is derived from an invalid record: %s"
                                  % "; ".join("%s at %s" % (f["code"], f["where"]) for f in ctx["findings"][:6]))
    if authority is None:
        authority = route_authority(record, base, ctx)
    capability = route_capability(base)
    cd = _kernel()
    b = _Build(record, ctx, "course_draft")
    index, resolution = ctx["index"], ctx["resolution"]
    not_blocking, accepted = _common_blockers(b)
    b.carried = []                      # a complete plan carries no unresolved blocker: each one blocks it below
    for eid in ctx["order"]:
        cls, entry = index[eid]
        if eid not in ctx["sound"]:
            continue
        if cls == "question" and entry.get("status") != ANSWERED and "course_draft" in question_blocks(entry, index):
            concerns = entry.get("concerns") or {}
            b.block("OPEN_BLOCKER_QUESTION", eid, "open question %s (concerning %s) blocks the Course Draft plan"
                    % (eid, ", ".join(concerns.get("fields") or []) or "gap %s" % concerns.get("gap")))
        if cls == "gap" and entry.get("workflow") == "course_draft" and entry.get("disposition") != "proceed_without":
            b.block("CAPABILITY_GAP_UNSETTLED", eid, "capability gap %s is %s for Course Draft; the owner decides to "
                    "proceed without it, defer it, or commission it before a plan is complete"
                    % (eid, entry.get("disposition")))
    if _third(record):
        # T2: each proposal is disposed of by exactly one decision (kept as proposed, or changed by the decider) before
        # a plan request; one that no decision names blocks it.
        disposed = {index[d][1].get("from_proposal") for d in ctx["order"]
                    if index[d][0] == "decision" and d in ctx["sound"]}
        for eid in ctx["order"]:
            if index[eid][0] == "proposal" and eid not in disposed:
                b.block("PROPOSAL_UNDISPOSED", eid, "proposal %s (for %s) is disposed of by no decision; each proposal "
                        "is kept as proposed or changed by the decider before a plan request"
                        % (eid, index[eid][1].get("field")))
    for field in PLAN_REQUEST_REQUIRED:
        if field_status(resolution, ctx["pseudo"], field) == "unresolved":
            b.block("MISSING_REQUIRED_FIELD", field, "a complete Course Draft plan requires %s: no entry asserts it"
                    % field)
    intent_field = "course_draft.course_intent" if field_status(resolution, ctx["pseudo"], "course_draft.course_intent") \
        == "resolved" else "course.description"
    if field_status(resolution, ctx["pseudo"], intent_field) == "unresolved":
        b.block("MISSING_REQUIRED_FIELD", "course_draft.course_intent", "a complete Course Draft plan requires the "
                "course's purpose: course_draft.course_intent, or course.description as a verbatim fact")
    chosen = ctx.get("configuration")
    config = (chosen or {}).get("record") or {}
    settings = config.get("settings") or {}
    shape = str((settings.get("family_shape") or {}).get("shape") or "")

    course = {"title": b.value("course.title", "course.title"),
              "course_id": b.value("course.label", "course.course_id"),
              "credits": b.value("offering.credit_hours", "course.credits"),
              "contact_pattern": b.value("offering.contact_pattern", "course.contact_pattern"),
              "delivery_mode": b.value("offering.delivery_mode", "course.delivery_mode")}
    src = ctx["sources"]
    b.note("syllabus.path", [], "source", derived_from="sources.syllabus.path (the record's own binding, relative to "
                                                       "the same input root)")
    b.note("syllabus.sha256", [], "source", derived_from="sources.syllabus.sha256 (re-measured byte identity)")
    b.note("syllabus.status", [], "source", derived_from="sources.syllabus.role %r" % src.get("syllabus_role"))
    syllabus = {"path": src.get("syllabus_path"), "sha256": src.get("syllabus_sha256"),
                "status": "syllabus" if src.get("syllabus_role") == "official" else "syllabus_like"}
    unit_plan = b.value("course_draft.unit_plan", "units") or []
    delivery_pattern = b.value("course_draft.delivery_pattern", "syllabus_facts.delivery_pattern")
    facts = {"credit_hours": b.value("offering.credit_hours", "syllabus_facts.credit_hours"),
             "delivery_pattern": delivery_pattern,
             "meeting_pattern": b.value("offering.meeting_pattern", "syllabus_facts.meeting_pattern"),
             "term": b.value("offering.term", "syllabus_facts.term"),
             "calendar": {"start_date": b.value("calendar.term_start", "syllabus_facts.calendar.start_date"),
                          "end_date": b.value("calendar.term_end", "syllabus_facts.calendar.end_date"),
                          "unit_count": len(unit_plan)}}
    intent = b.value(intent_field, "course_intent")
    audience = b.value("course_draft.audience", "audience")
    constraints = b.value("course_draft.constraints", "constraints")
    outcomes = []
    res_out = b.res("course.outcome")
    if res_out and res_out["status"] == "resolved":
        for n, (value, eid, cls) in enumerate(res_out["value"], 1):
            b.note("outcomes[%d]" % (n - 1), [eid], "proposal" if cls == "interpretation" else cls,
                   support=[eid] if eid in res_out["support"] else [])
            outcomes.append({"id": "OUT_%02d" % n, "outcome": value})

    # the family shape (configuration) and which units carry labs (record)
    units, lab_units = [], []
    for unit in unit_plan:
        has_lab = unit.get("lab") is not None
        if shape == "notes_only":
            families = [NOTES_FAMILY]
            if has_lab:
                b.block("FAMILY_SHAPE_CONFLICT", unit.get("unit_id"), "the unit plan gives unit %s a lab, and the chosen "
                        "configuration plans no labs; choose a configuration with labs, or drop the lab from the unit "
                        "plan by decision" % unit.get("unit_id"))
        elif shape == "lab_led":
            families = [LAB_FAMILY]
            if not has_lab:
                b.block("FAMILY_SHAPE_CONFLICT", unit.get("unit_id"), "in a lab-led configuration every unit is a lab, "
                        "and the unit plan records no lab basis for unit %s" % unit.get("unit_id"))
        else:
            families = [NOTES_FAMILY, LAB_FAMILY] if has_lab else [NOTES_FAMILY]
        if has_lab:
            lab_units.append(unit)
        exception = unit.get("exception")
        units.append({"unit_id": unit.get("unit_id"), "title": unit.get("title"), "topics": list(unit.get("topics") or []),
                      "families": families,
                      "exception": ({k: copy.deepcopy(exception[k]) for k in UNIT_EXCEPTION_KEYS if k in exception}
                                    if exception else None)})
    if shape == "notes_with_companion_labs" and unit_plan and not lab_units:
        b.block("FAMILY_SHAPE_CONFLICT", "course_draft.unit_plan", "the chosen configuration plans companion labs on "
                "chosen units, and the unit plan chooses none; choose a notes-only configuration, or choose the units")
    notes_count = sum(1 for u in units if NOTES_FAMILY in u["families"])
    artifact_families = []
    if notes_count:
        artifact_families.append({"family_id": NOTES_FAMILY, "basis": "The saved reading of the syllabus plans %d of "
                                  "its %d units as lecture notes, under the chosen starting configuration (%s)."
                                  % (notes_count, len(units), SHAPE_PHRASES.get(shape, shape))})
    if lab_units:
        artifact_families.append({"family_id": LAB_FAMILY, "basis": "The saved reading of the syllabus places labs on "
                                  "%s: %s" % (", ".join(u["unit_id"] for u in lab_units),
                                              " ".join(_excerpt(u["lab"]["basis_note"], 160) for u in lab_units[:3]))})
    b.note("artifact_families", list((b.res("course_draft.unit_plan") or {}).get("governing") or []), "derived",
           derived_from="the chosen configuration's family shape and the unit plan's labs")

    # the configuration's selections, its completed reasons, and the owner's adjustments
    modifiers, removed, added = [], [], []
    adjust_res = b.res("course_draft.configuration_adjustment")
    for value, eid, _cls in ((adjust_res or {}).get("value") or []) if (adjust_res or {}).get("status") == "resolved" \
            else []:
        op, mid = str(value).split(":", 1)
        (removed if op == "remove_modifier" else added).append((mid, eid))
    if removed or added:
        b.note("instructional_baseline.modifiers", [e for _m, e in removed + added] + ([chosen["decision"]] if chosen
               else []), "decision", derived_from="the chosen configuration's modifiers and the owner's adjustments")
    removed_ids = {mid for mid, _e in removed}
    for m in settings.get("modifiers") or []:
        if m.get("modifier_id") not in removed_ids:
            modifiers.append({"modifier_id": m.get("modifier_id"),
                              "reason": (chosen or {}).get("modifier_reasons", {}).get(m.get("modifier_id"))})
    for mid, eid in added:
        modifiers.append({"modifier_id": mid, "reason": index[eid][1].get("statement")})
    pins = {slot: dict((settings.get(slot) or {})) for slot in ("site_presentation", "instructional_baseline")}
    site_presentation = {"profile": pins["site_presentation"].get("profile"),
                         "version": str(pins["site_presentation"].get("version")), "resolution": "plan_override"}
    baseline = {"profile": pins["instructional_baseline"].get("profile"),
                "version": str(pins["instructional_baseline"].get("version")), "resolution": "plan_override",
                "modifiers": modifiers}
    if chosen:
        for out in ("site_presentation", "instructional_baseline"):
            b.note(out, [chosen["decision"]], "configuration",
                   derived_from="the chosen starting configuration %s" % chosen["path"])
    # the kernel's delivery rule for the notes slot, checked early so the question is plain (the kernel still refuses)
    hybrid = str(delivery_pattern or "") in cd.HYBRID_DELIVERY_PATTERNS
    variant = baseline["profile"] == cd.HYBRID_BASELINE_PROFILE
    has_hybrid = any(m["modifier_id"] == "hybrid_studio_supported" for m in modifiers)
    if chosen and hybrid and not variant and not has_hybrid:
        b.block("DELIVERY_ADJUSTMENT_REQUIRED", "course_draft.configuration_adjustment", "the syllabus reading gives %s "
                "delivery, and the Course Draft kernel shows that as a visible adjustment of the notes targets: record "
                "the owner's decision add_modifier:hybrid_studio_supported (in a lab-led course it changes no lab "
                "target), or choose the two-credit hybrid configuration" % str(delivery_pattern).replace("_", " "))
    if chosen and variant and not hybrid:
        b.block("DELIVERY_ADJUSTMENT_REQUIRED", "course_draft.starting_configuration", "the two-credit hybrid "
                "configuration serves two-hour hybrid or studio-supported delivery only, and the syllabus reading gives "
                "%s delivery" % str(delivery_pattern).replace("_", " "))
    if chosen and variant and has_hybrid:
        b.block("DELIVERY_ADJUSTMENT_REQUIRED", "course_draft.configuration_adjustment", "the two-credit hybrid "
                "configuration already carries the hybrid scale, so the hybrid adjustment restates nothing")

    posture_value = b.value("course_draft.source_posture", "source_posture") or {}
    source_posture = dict(FIXED_SOURCE_POSTURE)
    source_posture["open_sources"] = copy.deepcopy(posture_value.get("open_sources") or [])
    if posture_value.get("supplements_note"):
        source_posture["supplements_note"] = posture_value["supplements_note"]
    identity_pin = b.value("course_draft.presentation_identity", "presentation_identity")
    public_site = b.value("course_draft.public_site", "public_site")

    choices = run_choices or {}
    lab_choices = choices.get("labs") or {}
    lab_ids = {u["unit_id"] for u in lab_units}
    stray = sorted(set(lab_choices) - lab_ids)
    if stray:
        raise InterpretationError("the run supplies lab fields for %s, and the saved reading gives %s no lab; which "
                                  "units carry labs is the record's to say" % (stray, "them" if len(stray) > 1 else "it"))
    labs_block = None
    if lab_units:
        labs = []
        for unit in lab_units:
            per_run = lab_choices.get(unit["unit_id"])
            if per_run is None:
                b.block("LAB_RUN_CHOICE_MISSING", unit["unit_id"], "unit %s carries a lab, and the run supplies none of "
                        "its title, purpose, workload, setup, demonstration or files" % unit["unit_id"])
                continue
            lab = {"unit_id": unit["unit_id"], "role": "primary" if shape == "lab_led" else "companion",
                   "title": per_run.get("title"), "purpose": per_run.get("purpose"),
                   "basis": unit["lab"]["basis"], "basis_note": unit["lab"]["basis_note"],
                   "workload": per_run.get("workload"), "setup": copy.deepcopy(per_run.get("setup")),
                   "demonstration": per_run.get("demonstration"), "downloads": copy.deepcopy(per_run.get("downloads"))}
            for key in LAB_RUN_OPTIONAL:
                if key in per_run:
                    lab[key] = copy.deepcopy(per_run[key])
            labs.append(lab)
        lab_pin = (settings.get("family_shape") or {}).get("lab_baseline") or {}
        labs_block = {"labs": labs, "baseline": {"profile": lab_pin.get("profile"), "version": str(lab_pin.get("version"))}}
        b.note("instructional_labs", list((b.res("course_draft.unit_plan") or {}).get("governing") or []), "derived",
               derived_from="units and lab bases from the record, role from the configuration's shape, and each lab's "
                            "title, purpose, workload, setup, demonstration and files from the run")

    blocked = bool(b.blockers)
    summary_rows = [] if blocked else _summary_rows(ctx, b, chosen, shape, units, lab_units, modifiers, removed,
                                                    added, not_blocking, accepted, intent_field)
    request = None
    if not blocked:
        request = {"schema_type": _cd_plan.SCHEMA, "plan_id": choices.get("plan_id"), "kernel_version": cd.KERNEL_VERSION,
                   "course": course, "syllabus": syllabus, "syllabus_facts": facts, "course_intent": intent,
                   "audience": audience, "outcomes": outcomes, "constraints": constraints, "units": units,
                   "artifact_families": artifact_families, "site_presentation": site_presentation}
        if identity_pin:
            profile, version = str(identity_pin).rsplit("@", 1)
            request["presentation_identity"] = {"profile": profile, "version": version, "resolution": "plan_override"}
        if public_site:
            request["public_site"] = copy.deepcopy(public_site)
        request["instructional_baseline"] = baseline
        request["source_posture"] = source_posture
        request["target_root"] = choices.get("target_root")
        request["local_preview"] = dict(FIXED_LOCAL_PREVIEW)
        request["ceiling"] = dict(FIXED_CEILING)
        request["unresolved_blockers"] = []
        if labs_block:
            request[LAB_FAMILY] = labs_block
        request["offering_binding"] = {"record": {"path": str(record_path), "sha256": record_sha},
                                       "configuration": {"path": chosen["path"], "sha256": chosen["sha256"]}}
        if with_scope:
            scope, refusal = _kernel_scope(request, input_root, base)
            if refusal:
                b.block("KERNEL_REFUSAL", "plan", "the Course Draft kernel refuses the derived request, so it is not "
                        "complete: %s" % refusal)
                blocked, request, summary_rows = True, None, []
            else:
                ordered = {}
                for key, value in request.items():
                    if key == "source_posture":
                        ordered["production_scope"] = scope
                    ordered[key] = value
                request = ordered
                shape_problems = _cd_plan.validate_plan(request)
                if shape_problems:
                    raise InterpretationError("the derived request does not pass the plan checker (a defect in this "
                                              "derivation, not in the record): %s" % shape_problems[:4])
    return {
        "schema_type": PLAN_REQUEST_SCHEMA,
        "grammar_version": str(record.get("grammar_version")),
        "record": dict(ctx["identity"], scope=record.get("scope")),
        "record_file": {"path": str(record_path), "sha256": record_sha},
        "status": "blocked" if blocked else "derived",
        "request": request,
        "blockers": b.blockers,
        "provenance": {} if blocked else dict(sorted(b.provenance.items())),
        "summary_rows": summary_rows,
        "authority": authority,
        "capability": capability,
        "configuration": ({"path": chosen["path"], "sha256": chosen["sha256"],
                           "configuration_id": config.get("configuration_id"), "version": str(config.get("version")),
                           "title": config.get("title")} if chosen else None),
        "catalog_identity": dict(ctx["label_offering"]),
        "open_questions_not_blocking": not_blocking,
        "accepted_capability_gaps": accepted,
        "grants_no_authority": dict(PLAN_REQUEST_NO_AUTHORITY),
        "limitations": list(PLAN_REQUEST_LIMITATIONS),
    }


def _kernel_scope(request, input_root, base):
    """(production_scope, None) from the kernel's own resolution of the request with its binding removed, or (None,
    the kernel's refusal). Read-only: resolve_plan writes nothing."""
    cd = _kernel()
    probe = copy.deepcopy({k: v for k, v in request.items() if k != "offering_binding"})
    try:
        resolved = cd.resolve_plan(probe, str(input_root), root=base)
    except cd.art.AuthoringRuntimeError as exc:
        return None, " ".join(str(exc).split())[:900]
    return resolved["production_scope"], None


def _summary_rows(ctx, b, chosen, shape, units, lab_units, modifiers, removed, added, not_blocking, accepted,
                  intent_field):
    """The plain-language provenance the one approval summary shows for a bound plan: for each consequential value,
    whether it is the syllabus's (with a short verbatim quote), a reading of it, the chosen starting configuration, or
    the owner's decision. No id, digest, profile or modifier identifier appears; private material is never quoted."""
    res = ctx["resolution"]
    index = ctx["index"]
    config = (chosen or {}).get("record") or {}
    settings = config.get("settings") or {}
    decision = index[chosen["decision"]][1] if chosen else {}

    def val(field):
        r = res.get((field, None))
        return r["value"] if r and r["status"] == "resolved" else None

    def origin(field):
        return _origin(ctx, field) or "not recorded"

    def unit_plan_source():
        r = res.get(("course_draft.unit_plan", None)) or {}
        if r.get("status") == "resolved" and r.get("class") == "decision":
            return "the unit plan you decided on %s" % index[r["governing"][0]][1].get("decided_on")
        return "the unit plan I proposed from the syllabus"

    rows = []

    def row(topic, text):
        rows.append({"topic": topic, "text": " ".join(str(text).split())})

    row("Course", "%s (%s): the name from %s; the number from %s"
        % (val("course.title"), val("course.label"), origin("course.title"), origin("course.label")))
    row("Term and dates", "%s, %s to %s: the term from %s; the start from %s; the end from %s"
        % (val("offering.term"), val("calendar.term_start"), val("calendar.term_end"), origin("offering.term"),
           origin("calendar.term_start"), origin("calendar.term_end")))
    row("Credits and meetings", "%s credit hours, meeting %s: the credits from %s; the meetings from %s"
        % (val("offering.credit_hours"), val("offering.meeting_pattern"), origin("offering.credit_hours"),
           origin("offering.meeting_pattern")))
    row("Delivery", "%s, read as %s, meeting as %s: from %s; the delivery form from %s; the contact pattern from %s"
        % (str(val("offering.delivery_mode")).replace("_", " "), str(val("course_draft.delivery_pattern")).replace("_", " "),
           val("offering.contact_pattern"), origin("offering.delivery_mode"), origin("course_draft.delivery_pattern"),
           origin("offering.contact_pattern")))
    row("Purpose, audience and constraints", "the purpose from %s; the audience from %s; the constraints from %s"
        % (origin(intent_field), origin("course_draft.audience"), origin("course_draft.constraints")))
    outcomes = res.get(("course.outcome", None))
    row("Outcomes", ("%d outcomes: %s" % (len(outcomes["value"]), origin("course.outcome")))
        if outcomes and outcomes["status"] == "resolved" else "none recorded on the plan")
    rule = {"one_unit_per_syllabus_unit": "one unit per unit the syllabus names",
            "one_unit_per_week": "one unit per week"}.get(settings.get("unit_rule"), settings.get("unit_rule"))
    row("Unit plan", "%d units, %s: from %s; the starting configuration asks for %s"
        % (len(units), ", ".join(u["unit_id"] for u in units[:6]) + (", ..." if len(units) > 6 else ""),
           origin("course_draft.unit_plan"), rule))
    if chosen:
        row("Starting configuration", '"%s", chosen for this course only and never a default: your decision of %s '
            '("%s")' % (config.get("title"), decision.get("decided_on"), _excerpt(decision.get("words"), 70)))
        row("Site appearance and teaching depth", "set by that starting configuration")
    for m in settings.get("modifiers") or []:
        mid = m.get("modifier_id")
        if mid in {x for x, _e in removed}:
            eid = next(e for x, e in removed if x == mid)
            row("Adjustment", "%s: in the starting configuration, removed for this course by your decision of %s"
                % (_modifier_label(mid), index[eid][1].get("decided_on")))
        else:
            row("Adjustment", "%s: from the starting configuration, with its reason completed for this course"
                % _modifier_label(mid))
    for mid, eid in added:
        row("Adjustment", '%s: added for this course by your decision of %s ("%s")'
            % (_modifier_label(mid), index[eid][1].get("decided_on"), _excerpt(index[eid][1].get("words"), 70)))
    proposed = list(settings.get("proposed_exception_kinds") or [])
    for unit in units:
        exception = unit.get("exception")
        if exception:
            kind = str(exception.get("kind"))
            row("Unit exception", "%s is %s %s unit (%s): in %s; %s"
                % (unit["title"], "an" if kind[:1] in "aeiou" else "a", kind, _excerpt(exception.get("reason"), 80),
                   unit_plan_source(),
                   "a kind the starting configuration proposes" if kind in proposed
                   else "a kind the starting configuration does not propose"))
    row("Course shape", "%s: from the starting configuration" % SHAPE_PHRASES.get(shape, shape))
    if lab_units:
        def lab_basis(u):
            return '%s ("%s")' % ("the syllabus" if u["lab"].get("basis") == "syllabus" else "explicit curation",
                                  _excerpt(u["lab"].get("basis_note"), 70))
        why = ("it rests on %s" % lab_basis(lab_units[0]) if len(lab_units) == 1
               else "; ".join("%s rests on %s" % (u["title"], lab_basis(u)) for u in lab_units))
        row("Labs", "%s %s a lab, placed in %s: %s. Each lab's title, purpose, workload, setup and files, any "
            "demonstration, and any lab-target adjustment with its reason were supplied for this run"
            % (", ".join(u["title"] for u in lab_units), "carries" if len(lab_units) == 1 else "each carry",
               unit_plan_source(), why))
    posture = val("course_draft.source_posture") or {}
    row("Sources", "%d source(s): from %s" % (len(posture.get("open_sources") or []), origin("course_draft.source_posture")))
    if val("course_draft.presentation_identity"):
        row("Course identity", "the course mark and banner: %s" % origin("course_draft.presentation_identity"))
    if val("course_draft.public_site"):
        row("Public site", "the public address: %s" % origin("course_draft.public_site"))
    for eid in not_blocking:
        question = index[eid][1]
        text = ("a question about private material stays open (kept private)" if _question_private(ctx, question)
                else _excerpt(question.get("question"), 160))
        row("Still open, not blocking this plan", text)
    for gap in accepted:
        requirement = [f for f in gap.get("requirement") or [] if f in index]
        private = any(_rank(ctx["effective"].get(f, CLASSIFICATIONS[-1])) > _rank("public_eligible") for f in requirement)
        decided = index[gap["decision"]][1] if gap.get("decision") in index else {}
        quote = None if private else _public_quote(ctx, requirement)
        row("Not produced by this draft", "%s, which this draft does not produce, as you decided on %s"
            % (("the syllabus asks for \"%s\"" % quote) if quote else "a syllabus requirement (kept private)"
               if private else "a syllabus requirement", decided.get("decided_on")))
    return rows


# =====================================================================================================
# THE PLAN BINDING (O4) - what the Course Draft kernel calls for a plan carrying `offering_binding`
# =====================================================================================================
def request_view(plan):
    """The request-level fields of a plan, request or resolved: resolver-added keys removed, so a derived request and
    a resolved plan compare field for field. Production scope is left out (the kernel's own rule governs it)."""
    out = {}
    for key, value in (plan or {}).items():
        if str(key).startswith("_") or key in ("resolution", "production_scope", "offering_binding"):
            continue
        if key in ("site_presentation", "presentation_identity") and isinstance(value, dict):
            value = {k: value.get(k) for k in ("profile", "version", "resolution")}
        elif key == "instructional_baseline" and isinstance(value, dict):
            value = {k: value.get(k) for k in ("profile", "version", "resolution", "modifiers")}
        elif key == LAB_FAMILY and isinstance(value, dict):
            value = {"labs": value.get("labs"),
                     "baseline": {k: (value.get("baseline") or {}).get(k) for k in ("profile", "version")}}
        out[key] = value
    return out


def binding_shape_problems(binding):
    """Everything structurally wrong with a plan's `offering_binding` (check:course_draft_plan_structure owns the
    shape; this is the same function)."""
    return _cd_plan.offering_binding_problems(binding)


def plan_run_choices(plan):
    """The run choices a plan itself carries: its id, its target, and each lab's per-run fields."""
    labs = {}
    for lab in (((plan or {}).get(LAB_FAMILY) or {}).get("labs") or []):
        if isinstance(lab, dict):
            labs[str(lab.get("unit_id"))] = {k: copy.deepcopy(lab[k]) for k in LAB_RUN_REQUIRED + LAB_RUN_OPTIONAL
                                              if k in lab}
    choices = {"schema_type": RUN_CHOICES_SCHEMA, "plan_id": (plan or {}).get("plan_id"),
               "target_root": (plan or {}).get("target_root")}
    if labs:
        choices["labs"] = labs
    return choices


def plan_binding(plan, input_root, repo_root=None):
    """O4: re-measure what a plan takes from its saved reading and refuse any drift or disagreement. Re-reads the
    record (raw digest), the chosen configuration (raw digest), the route authority and proposal, and - through the
    record check - the syllabus; re-derives the request with the plan's own run choices; and requires the plan's
    request-level fields and its recorded resolver block to equal the re-derived ones exactly. Returns the resolved
    binding block. Read-only; raises InterpretationError with a plain diagnostic."""
    base = str(repo_root or ROOT)
    binding = (plan or {}).get("offering_binding")
    problems = binding_shape_problems(binding)
    if problems:
        raise InterpretationError("the plan's offering_binding is malformed:\n  - " + "\n  - ".join(problems[:6]))
    record_ref, config_ref = binding["record"], binding["configuration"]
    _record, actual = load_bound_record(input_root, record_ref["path"])
    if actual != record_ref["sha256"]:
        raise InterpretationError("OFFERING RECORD DRIFT: the saved reading %s hashes to %s... and the plan binds %s...; "
                                  "a changed reading is a new revision of the record and a revised plan with a fresh "
                                  "approval. Restoring the exact bytes restores this plan."
                                  % (record_ref["path"], actual[:12], record_ref["sha256"][:12]))
    _config, config_problems = _cfg_check.configuration_problems(base, config_ref["path"], config_ref["sha256"])
    if config_problems:
        raise InterpretationError("STARTING CONFIGURATION DRIFT: the plan's starting configuration %s no longer stands "
                                  "as bound: %s. A changed configuration is a successor beside the old one, never an "
                                  "edit; restoring the exact bytes restores this plan."
                                  % (config_ref["path"], "; ".join(config_problems[:3])))
    result = derive_course_draft_plan(record_ref["path"], input_root=input_root, repo_root=base,
                                      run_choices=plan_run_choices(plan), with_scope=False)
    if result["status"] != "derived":
        raise InterpretationError("the saved reading no longer yields a complete plan:\n  - " + "\n  - ".join(
            "%s at %s: %s" % (x["code"], x["where"], x["detail"][:200]) for x in result["blockers"][:6]))
    chosen = result["configuration"] or {}
    if chosen.get("path") != config_ref["path"] or chosen.get("sha256") != config_ref["sha256"]:
        raise InterpretationError("OFFERING DISAGREEMENT: the plan binds the starting configuration %s, and the saved "
                                  "reading chose %s" % (config_ref["path"], chosen.get("path")))
    derived, planned = request_view(result["request"]), request_view(plan)
    marker = object()
    differing = sorted(k for k in set(derived) | set(planned)
                       if derived.get(k, marker) is marker or planned.get(k, marker) is marker
                       or canonical_digest({"v": derived[k]}) != canonical_digest({"v": planned[k]}))
    if differing:
        raise InterpretationError("OFFERING DISAGREEMENT: the plan's %s %s not what the saved reading of the syllabus "
                                  "and its chosen starting configuration give. Re-derive the plan request from the "
                                  "record, or record the change as a decision in a new revision of the record."
                                  % (", ".join(differing), "is" if len(differing) == 1 else "are"))
    block = {"record": dict(record_ref), "configuration": dict(config_ref),
             "record_identity": {"record_id": result["record"]["record_id"], "revision": result["record"]["revision"],
                                 "scope": result["record"]["scope"]},
             "authority": result["authority"], "capability": result["capability"],
             "provenance": result["summary_rows"]}
    for key in BINDING_RESOLVER_KEYS:
        if key in binding and canonical_digest({"v": binding[key]}) != canonical_digest({"v": block[key]}):
            raise InterpretationError("OFFERING BINDING DRIFT: the plan's recorded %s is not what the record, its "
                                      "authority, and its configuration give now; resolve a revised plan and record a "
                                      "fresh approval, or restore the exact bytes" % key.replace("_", " "))
    return block


def load_record(path):
    with open(path, encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def apply_mutations(record, mutations):
    """Apply a case's in-memory mutations to a deep copy of a record. Operations: set / delete a key of an entry
    named by id or of the record itself, append / remove an entry. Used by the self-tests; writes nothing."""
    out = copy.deepcopy(record)
    for n, m in enumerate(mutations or []):
        op, target = m.get("op"), m.get("target")
        if op in ("set", "delete"):
            node = out
            if target not in (None, "record"):
                node = _entry_by_id(out, target)
                if node is None:
                    raise InterpretationError("mutation %d names no entry %r" % (n, target))
            parts = str(m.get("key")).split(".")
            for part in parts[:-1]:
                node = node.setdefault(part, {}) if op == "set" else node.get(part, {})
            if op == "set":
                node[parts[-1]] = copy.deepcopy(m.get("value"))
            else:
                node.pop(parts[-1], None)
        elif op == "append":
            out.setdefault(m.get("section"), []).append(copy.deepcopy(m.get("entry")))
        elif op == "remove":
            removed = False
            for _cls, section, idk in SECTIONS + (PROPOSAL_SECTION,):
                if section == PROPOSAL_SECTION[1] and section not in out:
                    continue                     # an earlier edition's record gains no proposals section
                items = out.get(section) or []
                keep = [x for x in items if not (isinstance(x, dict) and x.get(idk) == target)]
                removed = removed or len(keep) != len(items)
                out[section] = keep
            if not removed:
                raise InterpretationError("mutation %d removes no entry %r" % (n, target))
        else:
            raise InterpretationError("mutation %d has unknown op %r" % (n, op))
    return out


def _entry_by_id(record, eid):
    for _cls, section, idk in SECTIONS + (PROPOSAL_SECTION,):
        for entry in record.get(section) or []:
            if isinstance(entry, dict) and entry.get(idk) == eid:
                return entry
    return None


def patch_bytes(data, patches):
    """Apply literal find/replace patches to source bytes in memory; each find must occur exactly once."""
    text = data.decode("utf-8")
    for p in patches or []:
        if text.count(p["find"]) != 1:
            raise InterpretationError("patch find %r occurs %d times; it must occur exactly once"
                                      % (p["find"][:60], text.count(p["find"])))
        text = text.replace(p["find"], p["replace"])
    return text.encode("utf-8")
