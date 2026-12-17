#!/usr/bin/env python3
"""curriculum-agent-v3 - the Studio Authoring Bridge ENGINE (candidate, v0.1).

The transport is scripts/studio_authoring_bridge.py; this module is everything it does after the
request bytes are in hand. It is deliberately importable on its own so the validator can exercise
the request path in-process as well as through the real one-request-per-process transport.

WHAT THIS ENGINE OWNS. Records and kernel invocation: the job record, the source-use permit, the
immutable versioned bundle input, and the sixteen closed operations that drive the UNCHANGED Course
Draft kernel v0.2 (`capabilities` and fifteen job operations). It owns nothing else. It calls no model,
builds no prompt, parses no model reply, draws no UI, and MAKES no approval - it records one a named
human already gave, through the kernel's own recorder.

THE SYLLABUS START (CURR-STUDIO-SYLLABUS-START-V01-001, 0.10.0). Six operations take one job from a
syllabus file to a plan request: `prepare_syllabus` converts the ONE file the Studio copied into the
input root (a PDF through the Assessment Program's own deterministic syllabus reading, a Word file
through scripts/_docx_text.py, TeX, Markdown and plain text by a strict UTF-8 decode), screens and
bounds the text, and writes it and its conversion record, immutably; `record_reading_consent` records
the instructor's consent to one reading of exactly that text; `reserve_reading` charges one attempt;
`record_reading` composes revision 1 of an edition-0.3.0 offering record from the reading's carrier,
which arrives as DATA, and keeps it only when the offering kernel's `offering-check` passes it;
`record_answers` writes revision 2 with the instructor's answers as decisions; and `request_plan` runs
`offering-plan-request`. The Studio sends the text to the model and parses the reply; this engine
still calls no model. One person per job: the consent's name answers and approves. The reading's own
strings pass the syllabus text's screens as well (addendum 01, 2026-10-26): every string of the
carrier, keys included, or the carrier is refused `CARRIER_CHARACTER`; and every string of the
answers, or the answers are refused `malformed_request`.

THE PDF STAND-INS AND THE REFUSED CHARACTER (CURR-STUDIO-THREE-STEPS-V01-001, 0.12.0; Matt Hester's T1 and T2 of
2026-10-28). In the text pdftotext gives for a PDF syllabus, and in no other format's, each U+0088 (what a LaTeX-made
PDF gives for a list bullet) is read as U+2022 and each U+200B (zero width space) is removed, right after the
conversion and before the 64 KiB bound and the screens, so the bound measures the text that is stored and sent. Both
are counted, zeros included: the counts are the conversion block's `pdf_stand_ins` entry, `prepare_syllabus` returns
them (`pdfStandIns`, null for every other format), `job_status` projects them, and `compose_reading_record` carries
the entry into the offering record (contract:course_offering_interpretation 0.4.0). A refusal by one of the three
character screens names the first refused character's code point, as an integer, and how many times that code point
occurs in the converted text after the stand-ins; it carries no text. The screens themselves are unchanged.

ROUTES A, B AND C (CURR-STUDIO-ROUTE-C-V01-001, 0.13.0: routes A and C, under amendment 2 to the source-use posture and
Matt Hester's VC1 to VC6 of 2026-11-04; GCS-REL-G1B, 0.15.0: route B beside them, under amendment 4 and his Gate 3 of
2026-12-05). The contract admits three routes for drafting and the syllabus reading, for each installation's own owner
in the standalone local Studio: route A, the owner's own local official command-line subscription (Claude Code or Codex
CLI); route B, the owner's own key for a cloud HTTPS API; and route C, the owner's own OpenAI-compatible server at a
loopback address. ONE tuple, `ADMITTED_ROUTES`, is what `capabilities` reports as `contract.routes` and
`reading.routes` and what `record_reading_consent` admits, so the three cannot drift; any other route is refused. The
consent's setting belongs to its route: on route C it is exactly the connection's identity,
`endpoint:<16 hex>@<12 hex>`; on route B exactly the API connection's identity, `api:<16 hex>@<12 hex>`; and on route A
a drafting setting that begins with neither `endpoint:` nor `api:`, in any letter case (since 0.15.0's commit A2,
GCS-REL-G1B-B); any other pair is refused before anything is written, naming the rule and never the setting.
Drafting's route stays the Studio's own serialized label, bound into the permit and its digests unparsed. Each route's
transport, its key and the command-line checks are the Studio's. Since commit A2, `capabilities` also reports the
contract's own `source_use.surface` line as `contract.surface` ("unknown" when the record or the line cannot be read),
so a client can hold the surface the contract names. Whether anything runs is still the contract's `activation` line
alone, and this engine still calls no model and opens no connection.

FOUR MORE WORKFLOWS (0.16.0, candidate and inactive). Beside the Course Draft, the bridge drives four more
UNCHANGED kernels under the same discipline: the Assessment Draft and the Assessment Program
(scripts/_studio_assessment_bridge.py) and the Weekly Instructor Guide and the Instructor Guide Program
(scripts/_studio_guide_bridge.py), each through scripts/_studio_workflow_core.py, which reuses this
engine's own authorization, confinement, evidence, scope, proposal, permit and reservation functions. Their
thirty-two operations are a separate closed set (`workflowOperations` in capabilities, `workflows` in the
contract); the sixteen operations above, their records and their ledger do not change. Each workflow keeps
its own job ledger, and a job id one workflow's ledger holds is refused `job_conflict` by every other
workflow's operations, the Course Draft's included. The workflow catalogue is built on first use, which the
transport's warm-up reaches through `capabilities` before its network guard is installed.

THE ACTIVATION BOUNDARY IS RESOLVED FIRST. Every operation but `capabilities` requires an
authorization object. The normal `production` kind reads the contract record's `activation` field
and refuses while it is not "active"; that line is the whole runtime gate, and the owner decision
record that activation requires is enforced by the bridge's check, not read here. The
`synthetic_evaluation` kind requires three independent facts of three different kinds (a request
field, an ambient environment variable, and filesystem containment), so that no single client-side
mistake opens the path. All of this is decided BEFORE any root is read, any source is opened, any
kernel call is made, and any process is started.

A JOB KEEPS ITS KIND, AND A PRODUCTION JOB HAS ONE APPROVER. Every lookup of an existing job compares
the request's resolved authorization kind and simulated flag with the ones the job was created with,
and refuses `authorization_mismatch` when they differ, before anything else is read, called or
written. On the production path a job's first decision is recorded by the kernel's own recorder,
and every later decision must name the person that recorded approval names.

A FIRST DRAFT GOES ONLY WHERE THE KERNEL WILL MAKE IT. While a job has not produced a draft,
`resolve_plan` and every `reserve_generation` apply the kernel's own target rule (its `resolve_target`,
called, never reimplemented) and then refuse a target root that already exists, each as
`path_rejected`, because the unchanged kernel would refuse that draft only at its last step.

SOURCES AND MODEL REPLIES ARE DATA. Nothing that arrives in a request can select an operation, name
an executable, add an argument, widen a root, or authorize anything. There is no arbitrary command,
argument, path, import, or filesystem executor anywhere in this module.

NO CONTENT ESCAPES IN A RESPONSE. A response carries identities, digests, counts, classes, bounded
closed-vocabulary labels, and the kernel's own bounded reason text. Raw source bytes, raw bundle
text, raw stderr, and absolute machine paths outside the caller's own declared roots never appear.
"""
from __future__ import annotations

import contextlib
import copy
import datetime
import hashlib
import io
import json
import locale
import os
import re
import shutil
import subprocess
import sys
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

# The bounded per-job coordination this bridge's own state needs. Kept in its own module because
# it is about locking and atomic replacement, not about the protocol.
sys.path.insert(0, HERE)
import _studio_authoring_state as jobstate  # noqa: E402
import _pdf_programs as pdf_programs  # noqa: E402  (the one stated way to find pdftotext and pdfinfo)
# THE KERNEL'S OWN TARGET RULE, called and never reimplemented (addendum 02, B6). Imported with the engine, so
# the transport's warm-up loads it before the network guard. `resolve_target` reads the target string and its
# base and writes nothing; its refusals raise the Authoring runtime's own error type.
import _authoring_runtime as _kernel_runtime  # noqa: E402
import _course_draft as _kernel  # noqa: E402

PROTOCOL_IDENTITY = "curriculum-agent-studio-authoring-bridge/v0.1"
# 0.14.0 (GCS-REL-G1): the contract's users scope only (source_use.users); no operation or behaviour changed.
# 0.15.0 (GCS-REL-G1B, amendment 4): the admitted routes (A, B and C), route B's setting rule, and the consent's words
# for routes A and B; and, at its commit A2 (GCS-REL-G1B-B), the active sentence for routes A, B and C, route A's
# refusal of either prefix in any letter case, and the contract's surface in capabilities; nothing else changed.
# 0.16.0 (Wave 1, commit A, inactive): four more workflows in sibling modules, their thirty-two operations reported
# apart from the sixteen, per-workflow job ledgers and the cross-workflow job-id refusal; the sixteen operations, their
# records and their ledger are unchanged.
IMPLEMENTATION_VERSION = "0.16.0"
CONTRACT_PATH = os.path.join("contracts", "integration", "studio_authoring_bridge.yml")

# THE KERNEL-OWNED RECORDS A RENDER'S PROVENANCE RESTS ON (R4, corrected at R5 and R6).
#
# The unchanged Course Draft kernel keeps three kinds of record the bridge READS and never writes,
# imports, or reimplements:
#   - its per-approval ATTEMPT HISTORY (its own LEDGER_DIRNAME), an append-only, hash-chained record
#     in this repository's _state that the kernel extends under its approval lock: every production
#     appends a `produced` event carrying the receipt and source digests it verified, and every
#     rerender appends an `attempt_started`/`rerendered` pair carrying the output digest it promoted.
#     Before rendering, the kernel refuses unless the receipt the target holds hashes to its LATEST
#     produced event, so the produced event immediately preceding a rerender IS the production that
#     rerender rendered. Together with the kernel's in-process render result, this is what BINDS a
#     render to its production (R5).
#   - THIS RENDER'S OWN PAIR in that history is identified by BRACKETING, never by output equality
#     (R6). The kernel's in-process render result carries no run identity - only the output digest
#     and the output file list - and two renders of the same source promote the same digest, so the
#     last `rerendered` event carrying that digest is not necessarily this call's. R5 took it to be,
#     and so reported another operation's run and event identity, and the production before it, as
#     this call's. The bridge now observes the history's event count and chain head under its job
#     lock BEFORE the kernel is started, and afterwards requires the events appended since to hold
#     EXACTLY ONE rerender attempt. This call's successful kernel run is known to have appended
#     exactly one such attempt after that observation, so when exactly one is there it is this
#     call's, whatever its output digest; the digest is then corroboration, checked afterwards. Two
#     or more cannot be told apart and the provenance is UNKNOWN.
#   - its production receipt and its local render evidence inside the draft tree (its own
#     RECEIPT_REL and RENDER_EVIDENCE_REL). R4 attributed a render by re-reading these two mutable
#     files after the kernel returned and matching each independently; a receipt put back from
#     another version defeated that. R5 reads them only as OBSERVATIONS about the target's current
#     state, reported beside the attribution and never deciding it.
# The validator proves every one of these paths against real productions and renders, so a drift in
# the kernel's layout would surface there rather than pass silently.
KERNEL_STATE_REL = "_state/course_draft"
KERNEL_RECEIPT_REL = KERNEL_STATE_REL + "/production_receipt.yml"
KERNEL_RENDER_EVIDENCE_REL = KERNEL_STATE_REL + "/local_render_evidence.yml"
KERNEL_HISTORY_REL = KERNEL_STATE_REL + "/approval_exercises"       # the kernel's own LEDGER_DIRNAME
KERNEL_HISTORY_SCHEMA = "course_draft_approval_exercise"            # its EXERCISE_SCHEMA
KERNEL_HISTORY_VERSION = "0.4.0"                                    # its LEDGER_VERSION
KERNEL_EVENT_ATTEMPT = "attempt_started"
KERNEL_EVENT_PRODUCED = "produced"
KERNEL_EVENT_FAILED = "attempt_failed"
KERNEL_EVENT_RERENDERED = "rerendered"
KERNEL_EVENT_TERMINALS = (KERNEL_EVENT_PRODUCED, KERNEL_EVENT_FAILED, KERNEL_EVENT_RERENDERED)
KERNEL_MODE_RERENDER = "rerender"
# An approval id names the kernel's history file. It is matched against a conservative vocabulary and
# never sanitized: an id outside it consults no history and the provenance stays unknown.
HISTORY_ID_RX = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,127}$")

# THE CLOSED VOCABULARY OF REASONS A RENDER'S PROVENANCE STAYS UNKNOWN (R5, extended at R6). Each
# names exactly the link of the binding that could not be established; none asserts anything about
# what the target holds, and none is a refusal: the produced preview stands, attributed to no version.
RENDER_PROVENANCE_REASONS = (
    "render_output_unreported",   # the kernel's in-process render result carried no output digest
    "approval_unrecorded",        # this job records no approval identity to consult the history by
    "history_absent",             # the kernel keeps no attempt history for that approval
    "history_unreadable",         # the history is not an intact history of that approval
    "render_event_unbound",       # no single rerender attempt begun after this render started ENDS the history
    "render_event_ambiguous",     # more than one rerender attempt began after this render started (R6)
    "production_event_absent",    # no produced event precedes that rerender in the history
    "production_unrecorded",      # no settled production of this job recorded that receipt AND source
    "production_ambiguous",       # more than one settled production of this job recorded them
)
RENDER_PROVENANCE_REASON_TEXT = {
    "render_output_unreported": ("the kernel's render result carried no output digest, so this render "
                                 "cannot be corroborated against the kernel's own history"),
    "approval_unrecorded": ("this job records no approval identity, so the kernel's history could not "
                            "be consulted"),
    "history_absent": "the kernel keeps no attempt history for this job's approval",
    "history_unreadable": ("the kernel's attempt history for this approval could not be read as an "
                           "intact history"),
    "render_event_unbound": ("the kernel's history does not end with this render's own rerendered "
                             "terminal - no single rerender attempt that began after this render "
                             "started closes the history - so another lifecycle act landed after the "
                             "kernel returned or this render's own record is not there, and this "
                             "render cannot be tied to a production"),
    "render_event_ambiguous": ("more than one rerender attempt began after this render started, and "
                               "the bridge cannot tell which of them is this render, so it does not "
                               "pick one"),
    "production_event_absent": "the kernel's history records no production before this render",
    "production_unrecorded": ("the production the kernel rendered is not one this job settled, so a "
                              "production may have completed without being settled"),
    "production_ambiguous": ("more than one settled production of this job matches the production the "
                             "kernel rendered, and the bridge does not pick one"),
}

# --- ceilings (the contract's `protocol.ceilings`) ----------------------------------------------
MAX_REQUEST_BYTES = 2 * 1024 * 1024
MAX_RESPONSE_BYTES = 2 * 1024 * 1024
METADATA_DEADLINE_SECONDS = 30
KERNEL_DEADLINE_SECONDS = 300

# --- source-use ceilings (the contract's `source_use.limits`) -----------------------------------
MAX_SOURCES = 8
MAX_SOURCE_BYTES = 64 * 1024
MAX_TOTAL_SOURCE_BYTES = 128 * 1024
PERMITTED_SOURCE_SUFFIXES = {".md": "markdown", ".qmd": "qmd", ".txt": "plain_text"}

# --- bundle ceilings ------------------------------------------------------------------------------
MAX_BUNDLE_PAGES = 40
MAX_BUNDLE_ASSETS = 200
MAX_PAGE_BYTES = 512 * 1024
MAX_ASSET_BYTES = 512 * 1024

# --- the activation boundary ----------------------------------------------------------------------
SYNTHETIC_EVALUATION_ENV = "V3_STUDIO_BRIDGE_SYNTHETIC_EVALUATION"
# A fixed constant, not a secret and not a credential: it is one of THREE independent facts, and it
# is useless without the ambient environment variable and filesystem containment.
SYNTHETIC_EVALUATION_TOKEN = "studio-authoring-bridge-synthetic-evaluation/v0.1"
# The fixture approvers a simulated decision may name. Matthew is deliberately not among them, and
# an OS username, a mission name, and a model reply are none of them either.
FIXTURE_APPROVERS = ("Casey Human Owner", "Jordan Fixture Reviewer")
# What `capabilities` says in each of the contract's two states. The machine-readable state is the
# `contract` object; these are its plain-language companions, and exactly one of them is present. The active one
# names routes A, B and C, each installation's own owner and the standalone local Studio since 0.15.0's commit A2
# (GCS-REL-G1B-B); before it, routes A and C, for the decision maker's own use.
NOT_ACTIVATED_SENTENCE = (
    "This bridge's contract is not active (lifecycle %s, status %s, activation %s). Real authoring and "
    "real source transmission are refused, and nothing here is an acceptance, an activation, or a "
    "model permission.")
# Since 0.16.0's commit A2 (amendment 5 to the source-use posture, Matt Hester's answers of 2026-12-07 to Wave 1
# commit A's questions): the five workflows, and the sources they may use.
ACTIVATED_SENTENCE = (
    "Production drafting and the syllabus reading are active for routes A, B and C only (route A: the "
    "owner's own local official command-line subscription, Claude Code or Codex CLI; route B: the owner's "
    "own key for a cloud HTTPS API; route C: the owner's own OpenAI-compatible server at a loopback "
    "address), for each installation's own owner in the standalone local Studio, across five workflows "
    "(Course Draft, Assessment Draft, Assessment Program, Weekly Instructor Guide and Instructor Guide "
    "Program), from public or instructor-selected course sources only (no private assessment bank, answer "
    "key, rubric or student record), under the recorded owner decision. Nothing is published: there is no "
    "publication, deployment, LMS write or release path here, and a produced draft is not an accepted course.")

OPERATIONS = (
    "capabilities",
    # the syllabus start (CURR-STUDIO-SYLLABUS-START-V01-001): from the syllabus file to the plan request
    "prepare_syllabus",
    "record_reading_consent",
    "reserve_reading",
    "record_reading",
    "record_answers",
    "request_plan",
    # from the plan to the draft
    "resolve_plan",
    "bind_sources",
    "record_decision",
    "reserve_generation",
    "stage_bundle",
    "produce",
    "revise",
    "render",
    "job_status",
)
METADATA_ONLY_OPERATIONS = frozenset({"capabilities", "bind_sources", "reserve_generation",
                                      "job_status", "record_reading_consent", "reserve_reading"})
# EACH OPERATION'S DEADLINE GROUP, as the contract states it (`operations[].deadline_seconds`): 30 s for an
# operation that reads and writes this bridge's own small records and runs no kernel or converter, 300 s for
# one that runs the kernel or a converter. The caller applies them; `capabilities` reports them.
DEADLINE_SECONDS = {name: (METADATA_DEADLINE_SECONDS if name in METADATA_ONLY_OPERATIONS
                           else KERNEL_DEADLINE_SECONDS) for name in OPERATIONS}

# --- the syllabus start's bounds and fixed vocabularies (the contract's `source_use.reading`) -----------------
# The states a syllabus-start job passes through before its plan is resolved. Every existing production gate
# refuses them, exactly as it refuses a job that has no approval yet.
FRONT_HALF_STATES = ("syllabus_prepared", "reading_consented", "reading_reserved", "reading_refused",
                     "reading_recorded", "answers_recorded", "plan_requested")
SYLLABUS_FORMATS = {".pdf": "pdf", ".docx": "docx", ".tex": "tex", ".md": "markdown", ".txt": "plain_text"}
MAX_SYLLABUS_FILE_BYTES = 16 * 1024 * 1024          # the copied file itself (a bound on the converter's work)
MAX_READING_TEXT_BYTES = MAX_SOURCE_BYTES            # 64 KiB: the bridge's bound for one source (RA3)
MAX_READING_ATTEMPTS = 2                             # RA1, RA3: at most two attempts, charged per job
READING_CONSENT_LIFETIME_SECONDS = 24 * 60 * 60      # a consent expires no more than 24 hours after it is given
# THE ADMITTED ROUTES (CURR-STUDIO-ROUTE-C-V01-001, 0.13.0, VC2: routes A and C; GCS-REL-G1B, 0.15.0, amendment 4 to the
# source-use posture: route B beside them), for drafting and the reading, for each installation's own owner: route A, the
# owner's own local official command-line subscription, Claude Code or Codex CLI (RA6, RC6); route B, the owner's own
# key for a cloud HTTPS API; and route C, the owner's own model connections at a loopback address (amendment 2, CC3 and
# CC4). This ONE tuple is the capabilities' `contract.routes` and `reading.routes` and the reading consent's admitted
# routes, so the three cannot drift; the contract states the same list (`source_use.routes`,
# `source_use.reading.routes`). Any other route is refused. Each route's transport is the Studio's; this engine calls no
# model and opens no connection. Whether anything runs is the contract's `activation` line alone.
ADMITTED_ROUTES = ("A", "B", "C")
# A refused route's rule token and message name the admitted routes. The token joins them as it always has
# ("routes_a_and_b_and_c_only"); since 0.15.0 the message names them in plain words ("routes A, B and C only"), which
# for two routes reads as before ("routes A and C only").
READING_ROUTE_RULE = "routes_%s_only" % "_and_".join(route.lower() for route in ADMITTED_ROUTES)
READING_ROUTE_MESSAGE = "the reading is permitted on routes %s and %s only" % (", ".join(ADMITTED_ROUTES[:-1]),
                                                                            ADMITTED_ROUTES[-1])
# VC3: THE SETTING BELONGS TO ITS ROUTE. On route C it is exactly the connection's identity, the Studio's own
# `endpoint:<16 hex>@<12 hex>` (the connection's id and its revision, lower-case), so a changed connection takes a new
# consent. Since 0.15.0, on route B it is exactly the API connection's identity, `api:<16 hex>@<12 hex>`, in the same
# shape (the API connection's id and its revision, lower-case). On route A it is a drafting setting (READING_SETTING_RX
# below) that begins with neither `endpoint:` nor `api:`, in any letter case (since 0.15.0's commit A2: `Api:`, `API:`,
# `Endpoint:` and `ENDPOINT:` too). A pair outside these rules is refused `malformed_request` before anything is
# written, with {where, rule} as its detail: the rule's token, never the setting.
CONNECTION_IDENTITY_RX = re.compile(r"^endpoint:[0-9a-f]{16}@[0-9a-f]{12}$")
CONNECTION_IDENTITY_PREFIX = "endpoint:"
API_CONNECTION_IDENTITY_RX = re.compile(r"^api:[0-9a-f]{16}@[0-9a-f]{12}$")
API_CONNECTION_IDENTITY_PREFIX = "api:"
READING_SETTING_RULES = {
    "A": ("route_a_setting_not_connection_identity",
          "on route A the setting is a drafting setting of your own local official command-line subscription (Claude "
          "Code or Codex CLI), never a connection's identity (endpoint: or api:)"),
    "B": ("route_b_setting_api_connection_identity",
          "on route B the setting is exactly your own API connection's identity (api:, 16 lower-case hexadecimal "
          "characters, @, 12 lower-case hexadecimal characters)"),
    "C": ("route_c_setting_connection_identity",
          "on route C the setting is exactly the connection's identity (endpoint:, 16 lower-case hexadecimal "
          "characters, @, 12 lower-case hexadecimal characters)"),
}
# The consent's own words for what it consents to, by route, in plain words, with no address, no key and no identity
# (the setting field holds the identity): route C's since 0.13.0, and route A's and route B's since 0.15.0.
READING_CONSENT_WHAT = {
    "A": "one reading of exactly this text, on route A (your own local official command-line subscription, Claude Code "
         "or Codex CLI), at the setting named, with at most attempt_cap attempts",
    "B": "one reading of exactly this text, on route B (your own API connection, the one the setting names), with at "
         "most attempt_cap attempts",
    "C": "one reading of exactly this text, on route C (your own model connection, the one the setting names), with at "
         "most attempt_cap attempts",
}
READING_SCHEMA = "curriculum-agent-syllabus-reading/v0.1"
MAX_CARRIER_BYTES = 512 * 1024
MAX_CARRIER_FACTS, MAX_CARRIER_INTERPRETATIONS = 150, 40
MAX_CARRIER_PROPOSALS, MAX_CARRIER_QUESTIONS = 32, 32
MAX_CARRIER_STRING = 1200                            # the record grammar's longest string (a quote, words)
MAX_CARD_OUTCOMES, MAX_CARD_OUTCOME_CHARS = 32, 400  # RC5
MAX_CARD_UNITS = 40
TEXT_DECODE_NAME, TEXT_DECODE_VERSION = "v3 strict UTF-8 decode", "0.1.0"
CONVERSION_SCHEMA = "studio_authoring_bridge_syllabus_conversion"
CONSENT_SCHEMA = "studio_authoring_bridge_reading_consent"
# CF4: the reading proposes one of the three notes-only starting configurations, by label; this is the one table
# that turns a label into the configuration a record chooses by path and SHA-256 (the 0.2.0 successors, which
# present the course as the offering the syllabus describes). P4 and P5 carry labs, which the bridge does not.
READING_CONFIGURATIONS = {
    "P1": "starting_configurations/course_draft_p1_lecture_without_labs.0.2.0.yml",
    "P2": "starting_configurations/course_draft_p2_lecture_three_credit_hybrid.0.2.0.yml",
    "P3": "starting_configurations/course_draft_p3_two_credit_hybrid_studio.0.2.0.yml",
}
LAB_CONFIGURATION_LABELS = ("P4", "P5")
# RC3: the screens a converted text must pass before it can be read. Invisible characters (Unicode format,
# private-use and unassigned code points), controls other than tab, line feed, carriage return and form feed,
# U+FFFD (a byte the conversion could not read), and the two words that add hidden messages on route A.
HIDDEN_MESSAGE_WORDS = ("ultrathink", "ultracode")
ALLOWED_TEXT_CONTROLS = frozenset("\t\n\r\f")
# THE PDF STAND-INS (CURR-STUDIO-THREE-STEPS-V01-001, 0.12.0; TS3 and T1): (the character pdftotext gives, what it is
# read as, the conversion block's count key, the result's count key). Applied to a PDF's converted text only, right
# after the conversion and before the bound and the screens; nothing else is replaced, and the screens above stand.
PDF_STAND_INS = ((chr(0x0088), chr(0x2022), "u0088_read_as_u2022", "u0088ReadAsU2022"),
                 (chr(0x200B), "", "u200b_removed", "u200bRemoved"))
PDF_STAND_INS_KEY = "pdf_stand_ins"          # the conversion block's entry, beside byte_order_mark_removed
PDF_STAND_INS_RESULT_KEY = "pdfStandIns"     # prepare_syllabus's result, the job's syllabusStart block, job_status
# The three screens that refuse one character, whose refusal names it (T2); empty_text and hidden_message_word do not.
CHARACTER_SCREENS = ("invisible_character", "control_character", "replacement_character")
READING_SETTING_RX = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._@:-]{0,199}$")
ANSWER_ID_RX = re.compile(r"^[PQ]-[0-9]{3}$")
ANSWER_DISPOSITIONS = ("kept_as_proposed", "changed_by_decider", "answered")

REFUSAL_CODES = (
    "malformed_request",
    "unknown_key",
    "unknown_operation",
    "limit_exceeded",
    "contract_inactive",
    "authorization_absent",
    "authorization_mismatch",
    "scope_drift",
    "source_rejected",
    "path_rejected",
    "job_unknown",
    "job_conflict",
    "kernel_refused",
    "internal_failure",
)

HEX32_RX = re.compile(r"^[0-9a-f]{32}$")
HEX64_RX = re.compile(r"^[0-9a-f]{64}$")
# TWO DISTINCT IDENTITY CONTRACTS, because they have two different owners.
#
# A JOB id is minted by the host for this protocol and is always 32 lowercase hexadecimal
# characters. A COURSE id belongs to whatever registered the course, and the Studio registers
# ordinary UUIDs, so the bridge accepts either a canonical UUID or the same 32-hex form. Neither
# is migrated or rewritten: the bridge stores and compares exactly the string it was given.
JOB_ID_RX = re.compile(r"^[0-9a-f]{32}$")
COURSE_ID_RX = re.compile(
    r"^(?:[0-9a-f]{32}|[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12})$")
MAX_COURSE_ID_LEN = 36
RESERVATION_RX = re.compile(r"^[0-9a-f]{32}$")
# A permit expiry is FINITE: it must lie in the future and no further ahead than this.
MAX_PERMIT_LIFETIME_SECONDS = 24 * 60 * 60
ISO_INSTANT_RX = re.compile(
    r"^(\d{4})-(\d{2})-(\d{2})[T ](\d{2}):(\d{2}):(\d{2})(?:\.\d+)?(Z|[+-]\d{2}:?\d{2})$")
# A closed shape for every caller-supplied FILE NAME. It admits one ordinary relative name and
# nothing else: no separator, no drive, no traversal, no control character, no leading dot.
SAFE_NAME_RX = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,127}$")
# Relative bundle-internal destinations the kernel itself will re-verify; screened here first.
SAFE_REL_RX = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._/-]{0,255}$")
CONTROL_RX = re.compile("[\u0000-\u001f\u007f]")
LABEL_RX = re.compile("^[^\u0000-\u001f\u007f]{1,400}$")


class BridgeRefusal(Exception):
    """A typed, caller-caused refusal. Its code is from the closed vocabulary above."""

    def __init__(self, code, message, detail=None):
        if code not in REFUSAL_CODES:                          # pragma: no cover - internal guard
            raise AssertionError("refusal code %r is outside the closed vocabulary" % (code,))
        super().__init__(message)
        self.code = code
        self.message = message
        self.detail = detail or {}


# =====================================================================================================
# STRICT JSON
# =====================================================================================================
class StrictJSONError(ValueError):
    pass


def _no_duplicate_keys(pairs):
    seen = {}
    for key, value in pairs:
        if key in seen:
            raise StrictJSONError("the request repeats the key %r" % (key,))
        seen[key] = value
    return seen


def _no_constants(value):
    raise StrictJSONError("the request contains the non-JSON constant %r" % (value,))


def strict_json_object(text):
    """Exactly one JSON OBJECT, with no duplicate key, no NaN/Infinity, and no trailing value.

    `json.loads` accepts all three, silently. Each lets two readers of the same bytes disagree about
    what was asked for, which is the whole request-smuggling shape."""
    decoder = json.JSONDecoder(object_pairs_hook=_no_duplicate_keys, parse_constant=_no_constants)
    try:
        value, end = decoder.raw_decode(text)
    except StrictJSONError:
        raise
    except ValueError as exc:
        raise StrictJSONError("the request is not valid JSON (%s)" % type(exc).__name__)
    if text[end:].strip():
        raise StrictJSONError("the request carries a second value after the first")
    if not isinstance(value, dict):
        raise StrictJSONError("the request is not one JSON object")
    return value


# =====================================================================================================
# SMALL PRIMITIVES
# =====================================================================================================
def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def sha256_text(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def file_digest(path):
    digest = hashlib.sha256()
    with io.open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _require_object(payload, name):
    value = payload.get(name)
    if not isinstance(value, dict):
        raise BridgeRefusal("malformed_request", "%s must be an object" % name)
    return value


def _closed_keys(obj, allowed, where):
    extra = sorted(set(obj) - set(allowed))
    if extra:
        raise BridgeRefusal("unknown_key", "%s carries the unknown key %r" % (where, extra[0]))


def _require_str(obj, name, where, pattern=None, max_len=4096):
    value = obj.get(name)
    if not isinstance(value, str):
        raise BridgeRefusal("malformed_request", "%s.%s must be a string" % (where, name))
    if len(value) > max_len:
        raise BridgeRefusal("limit_exceeded", "%s.%s exceeds its permitted length" % (where, name))
    if CONTROL_RX.search(value):
        raise BridgeRefusal("malformed_request",
                            "%s.%s carries a control character" % (where, name))
    if pattern is not None and not pattern.match(value):
        raise BridgeRefusal("malformed_request", "%s.%s is not of the permitted shape" % (where, name))
    return value


def _require_bool(obj, name, where):
    value = obj.get(name)
    if not isinstance(value, bool):
        raise BridgeRefusal("malformed_request", "%s.%s must be a boolean" % (where, name))
    return value


def _require_list(obj, name, where, max_len):
    value = obj.get(name)
    if not isinstance(value, list):
        raise BridgeRefusal("malformed_request", "%s.%s must be an array" % (where, name))
    if len(value) > max_len:
        raise BridgeRefusal("limit_exceeded", "%s.%s carries more entries than permitted" % (where, name))
    return value


# =====================================================================================================
# PATHS
# =====================================================================================================
def _normalized(path):
    return os.path.normcase(os.path.normpath(os.path.abspath(path)))


def _is_within(child, parent):
    """True when `child` is `parent` or lies beneath it, compared canonically.

    `os.path.realpath` resolves junctions, symlinks and reparse points anywhere in either chain, so a
    redirected segment cannot smuggle a root out of its declared boundary."""
    try:
        child_real = _normalized(os.path.realpath(child))
        parent_real = _normalized(os.path.realpath(parent))
    except OSError:
        return False
    if child_real == parent_real:
        return True
    return child_real.startswith(parent_real + os.sep)


def _require_absolute_directory(value, where):
    if not os.path.isabs(value):
        raise BridgeRefusal("path_rejected", "%s must be an absolute local path" % where)
    if not os.path.isdir(value):
        raise BridgeRefusal("path_rejected", "%s is not an existing directory" % where)
    if os.path.islink(value):
        raise BridgeRefusal("path_rejected", "%s is a link" % where)
    return value


def _join_checked(root, name, where):
    """Join ONE screened relative name onto a root and re-verify containment after the join."""
    if not SAFE_REL_RX.match(name) or ".." in name.split("/"):
        raise BridgeRefusal("path_rejected", "%s is not a permitted relative name" % where)
    joined = os.path.join(root, *name.split("/"))
    if not _is_within(os.path.dirname(joined) or root, root):
        raise BridgeRefusal("path_rejected", "%s resolves outside its root" % where)
    return joined


# =====================================================================================================
# THE ACTIVATION BOUNDARY
# =====================================================================================================
def contract_activation(root=None):
    """The contract record's own `activation` field, read from the record rather than assumed.

    A missing, unreadable, or unexpected record is treated as INACTIVE. Fail-closed is the only
    honest reading: a bridge that cannot find its own authority has none."""
    path = os.path.join(root or ROOT, *CONTRACT_PATH.split(os.sep))
    try:
        with io.open(path, encoding="utf-8") as handle:
            for line in handle:
                if line.startswith("activation:"):
                    return line.split(":", 1)[1].strip()
    except OSError:
        return "inactive"
    return "inactive"


def contract_state(root=None):
    """The contract record's own `lifecycle`, `status`, `activation` and `surface`, as the record states them.

    Read the way `contract_activation` reads `activation`: from the record's own lines, the first line
    of each, never assumed. `lifecycle` and `status` are top-level lines. `surface` (since 0.15.0's commit
    A2, GCS-REL-G1B-B) is the record's `source_use.surface`: the first line that begins with two spaces and
    `surface:` inside the top-level `source_use:` block, which runs from the line `source_use:` to the next
    line that begins with a character other than a space or `#`, the same block the validator sets
    `source_use.status` in. No other `surface` key is read (not `target_surface`, not one nested deeper,
    not one outside that block), and nothing is hard-coded. `activation` IS the runtime gate's own
    reading, so what `capabilities` reports can never differ from what the production entry enforces.
    Fail-closed: a missing or unreadable record, or an absent or empty line, reads `lifecycle`, `status`
    and `surface` as "unknown", and the gate reads `activation` as "inactive"."""
    state = {"lifecycle": None, "status": None}
    surface = None
    path = os.path.join(root or ROOT, *CONTRACT_PATH.split(os.sep))
    try:
        with io.open(path, encoding="utf-8") as handle:
            in_source_use = False
            for line in handle:
                for key in state:
                    if state[key] is None and line.startswith(key + ":"):
                        state[key] = line.split(":", 1)[1].strip()
                if line[:1] and not line[:1].isspace() and not line.startswith("#"):
                    in_source_use = line.rstrip() == "source_use:"
                elif in_source_use and surface is None and line.startswith("  surface:"):
                    surface = line.split(":", 1)[1].strip()
    except (OSError, ValueError):
        state = {"lifecycle": None, "status": None}
        surface = None
    return {"lifecycle": state["lifecycle"] or "unknown",
            "status": state["status"] or "unknown",
            "activation": contract_activation(root),
            "surface": surface or "unknown"}


class Authorization(object):
    """The resolved activation decision for ONE request. `simulated` is never caller-supplied."""

    def __init__(self, kind, evaluation_root, simulated):
        self.kind = kind
        self.evaluation_root = evaluation_root
        self.simulated = simulated


def resolve_authorization(request, environ, root=None):
    """Decide the activation boundary BEFORE any root is read or any kernel call is made."""
    block = request.get("authorization")
    if not isinstance(block, dict):
        raise BridgeRefusal("authorization_absent",
                            "this operation requires an authorization object")
    kind = block.get("kind")
    if kind == "production":
        _closed_keys(block, ("kind",), "authorization")
        activation = contract_activation(root)
        if activation != "active":
            raise BridgeRefusal(
                "contract_inactive",
                "the Studio Authoring Bridge contract is not active; real authoring and real source "
                "transmission are refused. Activation is a human disposition, not a setting.",
                {"activation": activation})
        # Reached only while the record says active. A production job then keeps this kind for its
        # whole life (`load_job`), and its later decisions name the person who approved its plan
        # (`require_same_approver`).
        return Authorization("production", None, False)
    if kind == "synthetic_evaluation":
        _closed_keys(block, ("kind", "token", "evaluationRoot"), "authorization")
        token = block.get("token")
        if not isinstance(token, str) or token != SYNTHETIC_EVALUATION_TOKEN:
            raise BridgeRefusal("authorization_mismatch",
                                "the synthetic-evaluation token is absent or does not match")
        ambient = environ.get(SYNTHETIC_EVALUATION_ENV)
        if ambient != SYNTHETIC_EVALUATION_TOKEN:
            raise BridgeRefusal(
                "authorization_mismatch",
                "the synthetic-evaluation environment fact is absent; a request field alone cannot "
                "select the evaluation path")
        evaluation_root = block.get("evaluationRoot")
        if not isinstance(evaluation_root, str) or not evaluation_root:
            raise BridgeRefusal("authorization_mismatch",
                                "a synthetic evaluation must declare its evaluationRoot")
        _require_absolute_directory(evaluation_root, "authorization.evaluationRoot")
        if _is_within(evaluation_root, root or ROOT) or _is_within(root or ROOT, evaluation_root):
            raise BridgeRefusal(
                "authorization_mismatch",
                "the evaluationRoot must lie outside this repository")
        return Authorization("synthetic_evaluation", evaluation_root, True)
    raise BridgeRefusal("authorization_absent",
                        "authorization.kind must be 'production' or 'synthetic_evaluation'")


def _contained_root(value, where, auth):
    """Every root a request names must be absolute, real, and inside the evaluation boundary."""
    _require_absolute_directory(value, where)
    if auth.evaluation_root is not None and not _is_within(value, auth.evaluation_root):
        raise BridgeRefusal("path_rejected",
                            "%s resolves outside the declared evaluationRoot" % where)
    return value


def _canonical_destination(value, where):
    """Canonicalize a destination that may not exist yet, resolving links in the part that does.

    Walking up to the nearest EXISTING ancestor and resolving that is what makes a redirected
    ancestor visible: a junction two levels above a directory this bridge is about to create
    resolves here, before anything is written through it."""
    if not isinstance(value, str) or not value or CONTROL_RX.search(value):
        raise BridgeRefusal("path_rejected", "%s is not a usable local path" % where)
    if not os.path.isabs(value):
        raise BridgeRefusal("path_rejected", "%s must be an absolute local path" % where)
    probe = os.path.normpath(os.path.abspath(value))
    existing = probe
    while not os.path.exists(existing):
        parent = os.path.dirname(existing)
        if not parent or parent == existing:
            raise BridgeRefusal("path_rejected", "%s has no existing ancestor" % where)
        existing = parent
    try:
        real_existing = os.path.realpath(existing)
    except OSError:
        raise BridgeRefusal("path_rejected", "%s could not be canonicalized" % where)
    remainder = os.path.relpath(probe, existing)
    if remainder == os.curdir:
        return real_existing
    if remainder.startswith(os.pardir):                        # pragma: no cover - normalized above
        raise BridgeRefusal("path_rejected", "%s escapes its own ancestor" % where)
    return os.path.normpath(os.path.join(real_existing, remainder))


def _contained_destination(value, where, auth, root=None):
    """A write destination, canonically confined BEFORE its side effect.

    This is the check M3A applied to `inputRoot` and to nothing else. A plan-derived target, a
    staging directory, and every other derived write pass through here first, whether or not the
    destination exists yet, and whether or not an ancestor is a link or a reparse point."""
    canonical = _canonical_destination(value, where)
    if auth.evaluation_root is not None:
        boundary = os.path.realpath(auth.evaluation_root)
        if not (_normalized(canonical) == _normalized(boundary)
                or _normalized(canonical).startswith(_normalized(boundary) + os.sep)):
            raise BridgeRefusal(
                "path_rejected",
                "%s resolves outside the declared evaluationRoot" % where,
                {"where": where})
    repository = os.path.realpath(root or ROOT)
    if (_normalized(canonical) == _normalized(repository)
            or _normalized(canonical).startswith(_normalized(repository) + os.sep)):
        raise BridgeRefusal("path_rejected", "%s resolves inside this repository" % where)
    return canonical


def _target_state(path):
    """What stands at a target root, as a closed label, or None when nothing does. It reads the
    path's own kind and, for a folder, whether the folder has any entry; never a file's contents."""
    if not os.path.lexists(path):
        return None
    if os.path.isdir(path):
        try:
            with os.scandir(path) as entries:
                return "empty_folder" if next(entries, None) is None else "folder_with_entries"
        except OSError:
            return "unreadable_folder"
    if os.path.isfile(path):
        return "file"
    return "other"


# The kernel's own target refusals (`resolve_target`), each named by a phrase of the kernel's own message. The
# name is only a label for the host; the verdict is always the kernel's, and an unnamed refusal still refuses.
KERNEL_TARGET_RULES = (
    ("traversal", "contains a traversal segment"),
    ("drive_relative", "is drive-relative"),
    ("unc_path", "is a UNC path"),
    ("link", "through a symlink/junction"),
    ("real_path_differs", "resolves to a different real path"),
    ("unsafe_folder_name", "names a publication, render-output, LMS, or private-production surface"),
    ("public_tree_marker", "sits inside a public course/site tree"),
    ("engine_root_overlap", "overlaps this repository"),
)


def kernel_target_refusal(declared_target, root=None):
    """The kernel's OWN target rule, called: None when `_course_draft.resolve_target` accepts the target as an
    approval would carry it (the plan's declared `target_root`, against this engine's root), else the label of
    the rule that refused it. Fail-closed: any other error is a refusal too."""
    try:
        _kernel.resolve_target(None, {"target_root": declared_target}, base=root or ROOT)
    except _kernel_runtime.AuthoringRuntimeError as exc:
        text = str(exc)
        return next((label for label, phrase in KERNEL_TARGET_RULES if phrase in text), "kernel_target_rule")
    except (OSError, ValueError):
        return "unreadable_target"
    return None


def require_first_draft_target(record, declared_target, target_root, where, root=None):
    """A FIRST DRAFT GOES ONLY WHERE THE KERNEL WILL MAKE IT.

    The unchanged kernel refuses a first production whose target root its own target rule refuses, and one
    that already exists unless that tree verifies as the approval's own produced draft; and it refuses at
    its LAST step, when on the production path every unit's sources would already have gone to the model.
    So while this job has not produced a draft, both refuse `path_rejected` here, at resolve and at every
    reservation, before anything is recorded, reserved or sent, in the kernel's own order: first its target
    rule (`kernel_target_refusal`, the kernel's `resolve_target`, called), then the existing folder. A job
    that has produced keeps its own draft as its target, and the kernel's own checks stay the last guard.
    The refusal names the rule (and, for an existing folder, its state), and no person and no path. It
    applies on both paths."""
    if record.get("producedVersion") is not None:
        return
    outcome = ("this job was not recorded" if where == "resolve_plan" else "no generation was reserved")
    rule = kernel_target_refusal(declared_target, root)
    if rule is not None:
        raise BridgeRefusal(
            "path_rejected",
            "the kernel's own target rule refuses the plan's target folder (%s); the kernel would refuse "
            "the draft only at its last step, so %s. Name a target folder the kernel accepts: outside any "
            "public course or site tree and outside this engine, with no link on the way." % (rule, outcome),
            {"where": where, "rule": rule})
    state = _target_state(target_root)
    if state is not None:
        raise BridgeRefusal(
            "path_rejected",
            "the plan's target folder already exists; a first draft is made only into a folder that "
            "does not exist yet, so %s. Name a target folder that does not exist yet." % outcome,
            {"where": where, "rule": "existing_target", "targetState": state})


def _parse_instant(value, where):
    """A finite, explicit UTC instant. A naive or unparseable expiry is not an expiry."""
    match = ISO_INSTANT_RX.match(value or "")
    if match is None:
        raise BridgeRefusal("malformed_request",
                            "%s must be an ISO-8601 instant with an explicit offset" % where)
    try:
        text = value.replace(" ", "T")
        if text.endswith("Z"):
            text = text[:-1] + "+00:00"
        parsed = datetime.datetime.fromisoformat(text)
    except ValueError:
        raise BridgeRefusal("malformed_request", "%s is not a valid instant" % where)
    if parsed.tzinfo is None:                                  # pragma: no cover - regex requires one
        raise BridgeRefusal("malformed_request", "%s must carry an explicit offset" % where)
    return parsed


def _now():
    return datetime.datetime.now(datetime.timezone.utc)


# =====================================================================================================
# JOB RECORDS
# =====================================================================================================
def jobs_dir(root=None):
    return os.path.join(root or ROOT, "_state", "studio_authoring_bridge", "jobs")


def _job_path(job_id, root=None):
    return os.path.join(jobs_dir(root), "%s.json" % job_id)


def _atomic_write_json(path, payload):
    """One atomic file replacement, through a temporary name this write owns outright.

    R1 used a single fixed `<path>.tmp` for every writer of every job."""
    jobstate.atomic_write_json(path, payload)


@contextlib.contextmanager
def job_lock(job_id, root=None, *, purpose, timeout=None):
    """Serialize the mutations of ONE job record.

    Every operation that reads a job, changes it, and writes it back holds this for that whole
    sequence. R1 held nothing, so two overlapping reservations both read the same counter and both
    wrote the same successor, and one charged generation vanished.

    Contention is BOUNDED and is an ordinary typed refusal. This never breaks a lock it does not
    hold, and it never concludes from a timeout that another process has died.
    """
    path = _job_path(job_id, root)
    try:
        lock = jobstate.acquire(
            path, purpose=purpose,
            timeout=jobstate.DEFAULT_LOCK_TIMEOUT_SECONDS if timeout is None else timeout)
    except jobstate.LockUnavailable:
        raise BridgeRefusal(
            "job_conflict",
            "another operation is holding this job's record; nothing was changed. This says the "
            "lock was held for the whole bounded wait, and nothing about the other holder.")
    try:
        yield lock
    finally:
        lock.release()


def evidence_digests(record):
    """The digests of the FILES this job's authority actually rests on, as last observed.

    R1 stored only kernel-reported identities and then compared stored fields with other stored
    fields. That cannot notice that the resolved plan, the approval summary, or the approval
    record itself has since been rewritten or deleted."""
    evidence = record.get("evidence")
    return evidence if isinstance(evidence, dict) else {}


def _evidence_path(record, name):
    input_root = record.get("inputRoot") or ""
    value = record.get(name)
    if not input_root or not value:
        return None
    return _join_checked(input_root, str(value), "the job's %s" % name)


EVIDENCE_FILES = (("resolvedPlanFile", "resolvedPlan"),
                  ("summaryFile", "approvalSummary"),
                  ("approvalRef", "approvalRecord"))


def observe_evidence(record):
    """Re-hash every evidence file this job names, and say which are absent."""
    observed, absent = {}, []
    for field, key in EVIDENCE_FILES:
        if not record.get(field):
            continue
        path = _evidence_path(record, field)
        if path is None or not os.path.isfile(path) or os.path.islink(path):
            absent.append(key)
            continue
        observed[key] = file_digest(path)
    return observed, absent


def verify_evidence(record):
    """Refuse unless every recorded evidence file is still present and still its recorded bytes."""
    recorded = evidence_digests(record)
    observed, absent = observe_evidence(record)
    if absent:
        raise BridgeRefusal("scope_drift",
                            "evidence this job's authority rests on is no longer present",
                            {"absent": sorted(absent)})
    changed = sorted(key for key, digest in recorded.items()
                     if key in observed and observed[key] != digest)
    if changed:
        raise BridgeRefusal("scope_drift",
                            "evidence this job's authority rests on has changed since it was "
                            "recorded; a changed record cannot inherit the earlier decision",
                            {"changed": changed})
    missing = sorted(key for key in observed if key not in recorded)
    if missing:
        raise BridgeRefusal("scope_drift",
                            "this job has no recorded identity for evidence it names",
                            {"unrecorded": missing})
    return observed


def scope_digest(record):
    """ONE digest over the COMPLETE scope an affirmative decision is bound to.

    Job and course, the resolved plan, the exact shown summary, the approval evidence, every
    selected source's identity and bytes and its delivered representation, the route and model,
    the purpose, the input and target boundary, the expiry, and the allowance.

    Everything in here is part of what was decided. Change any of it and the earlier decision does
    not cover the result: a rebind to different sources, a widened allowance, a later expiry, a
    different route, a rewritten plan and a replaced approval record all move this value.
    """
    permit = record.get("permit") if isinstance(record.get("permit"), dict) else None
    evidence = evidence_digests(record)
    material = {
        "jobId": record.get("jobId"),
        "courseId": record.get("courseId"),
        "planDigest": record.get("planDigest"),
        "summaryDigest": record.get("summaryDigest"),
        "resolvedPlanFile": record.get("resolvedPlanFile"),
        "summaryFile": record.get("summaryFile"),
        "approvalRef": record.get("approvalRef"),
        "inputRoot": _normalized(record.get("inputRoot") or ""),
        "targetRoot": _normalized(record.get("targetRoot") or ""),
        "evidence": {key: evidence.get(key) for key in sorted(evidence)},
        "permit": None if permit is None else {
            "permitId": permit.get("permitId"),
            "route": permit.get("route"),
            "purpose": permit.get("purpose"),
            "expiresAt": permit.get("expiresAt"),
            "generationAllowance": permit.get("generationAllowance"),
            "inputRoot": _normalized(permit.get("inputRoot") or ""),
            "targetRoot": _normalized(permit.get("targetRoot") or ""),
            "revoked": bool(permit.get("revoked")),
            "sources": [{"sourceId": e.get("sourceId"),
                         "relativePath": e.get("relativePath"),
                         "class": e.get("class"),
                         "bytes": e.get("bytes"),
                         "rawSha256": e.get("rawSha256"),
                         "deliveredSha256": e.get("deliveredSha256")}
                        for e in (permit.get("sources") or [])],
        },
    }
    return sha256_text(json.dumps(material, sort_keys=True, ensure_ascii=True))


def proposal_digest(record):
    """ONE immutable identity for the PROPOSAL a host prepares, presents, and asks about.

    R2 bound the affirmative act to `scope_digest(record)` computed from whatever stood when the
    answer arrived. The decision request named the plan and the shown summary but NOT the source
    proposal, so an answer prepared for proposal A was applied to proposal B whenever B had been
    bound meanwhile: same plan, same summary, different sources, different route, different
    allowance. The answer covered a question nobody was asked.

    This is that missing identity. It covers the exact evidence shown (the resolved plan and the
    approval summary, by name and by recorded bytes), the source snapshot with every selected
    source's identity and bytes, the route and model, the purpose, the input and target boundary,
    the expiry, and the allowance.

    ONE THING IS DELIBERATELY MASKED: the approval record the KERNEL writes. A first affirmative
    answer legitimately causes that record to appear, and it is a controlled output of the
    transaction the unchanged proposal authorized -- not a change to the proposal. Masking it lets
    the same proposal identity survive its own approval, while `verify_evidence` independently
    refuses a plan, summary or approval record whose bytes have since changed. The two checks are
    complementary and neither substitutes for the other.
    """
    permit = record.get("permit") if isinstance(record.get("permit"), dict) else None
    evidence = evidence_digests(record)
    material = {
        "kind": "studio-authoring-bridge/proposal/v1",
        "jobId": record.get("jobId"),
        "courseId": record.get("courseId"),
        "planDigest": record.get("planDigest"),
        "summaryDigest": record.get("summaryDigest"),
        "resolvedPlanFile": record.get("resolvedPlanFile"),
        "summaryFile": record.get("summaryFile"),
        "inputRoot": _normalized(record.get("inputRoot") or ""),
        "targetRoot": _normalized(record.get("targetRoot") or ""),
        # The evidence the PROPOSAL rests on. The approval record is excluded by construction.
        "evidence": {key: evidence.get(key) for key in sorted(evidence)
                     if key != "approvalRecord"},
        "permit": None if permit is None else {
            "permitId": permit.get("permitId"),
            "route": permit.get("route"),
            "purpose": permit.get("purpose"),
            "expiresAt": permit.get("expiresAt"),
            "generationAllowance": permit.get("generationAllowance"),
            "inputRoot": _normalized(permit.get("inputRoot") or ""),
            "targetRoot": _normalized(permit.get("targetRoot") or ""),
            "revoked": bool(permit.get("revoked")),
            "sources": [{"sourceId": e.get("sourceId"),
                         "relativePath": e.get("relativePath"),
                         "class": e.get("class"),
                         "bytes": e.get("bytes"),
                         "rawSha256": e.get("rawSha256"),
                         "deliveredSha256": e.get("deliveredSha256")}
                        for e in (permit.get("sources") or [])],
        },
    }
    return sha256_text(json.dumps(material, sort_keys=True, ensure_ascii=True))


def require_proposal_unchanged(record, proposal_id, where):
    """Refuse unless the proposal that now stands is the one the caller says it showed.

    Called under the job lock, both BEFORE the kernel is asked for anything and AGAIN when the
    answer is settled, because the kernel call is a side effect that takes real time and the job
    may be rebound while it runs.
    """
    current = proposal_digest(record)
    if current != proposal_id:
        raise BridgeRefusal(
            "scope_drift",
            "the proposal this answer was given for is not the proposal that now stands; an "
            "answer covers the question it was asked, and a replacement scope takes its own "
            "reviewed presentation and its own answer",
            {"where": where,
             "shownProposal": str(proposal_id)[:16],
             "currentProposal": current[:16],
             "proposalSuperseded": True})
    return current


def verify_decision_covers_current_scope(record):
    """The affirmative act, and the scope it was bound to, or a refusal.

    A decision is bound ONCE, to one immutable scope. This does not ask whether some stored field
    still equals some other stored field; it re-reads the evidence and recomputes the whole scope,
    and refuses when the two do not meet.
    """
    decision = record.get("decision")
    if not isinstance(decision, dict) or not decision.get("scopeDigest"):
        raise BridgeRefusal(
            "authorization_absent",
            "no affirmative decision is bound to a source-use scope for this job")
    verify_evidence(record)
    current = scope_digest(record)
    if current != decision.get("scopeDigest"):
        raise BridgeRefusal(
            "authorization_absent",
            "the current source-use scope is not the scope the affirmative decision was bound "
            "to; a changed scope takes its own reviewed decision",
            {"decidedScope": str(decision.get("scopeDigest"))[:16],
             "currentScope": current[:16]})
    return decision


def load_job(job_id, course_id, root=None, auth=None):
    """Read ONE job and prove it belongs to the course the caller claims and, when the request's
    resolved authorization is given, that the job was created under the same kind.

    Ownership is checked here, once, before every operation that touches a job. There is no code
    path that resolves a job from a 'currently selected course'. Every operation passes its
    authorization, so the kind binding is checked at the job lookup itself, before any other read,
    kernel call or write."""
    path = _job_path(job_id, root)
    if not os.path.isfile(path):
        raise BridgeRefusal("job_unknown", "no job record exists for this job id")
    try:
        with io.open(path, encoding="utf-8") as handle:
            record = json.load(handle)
    except (OSError, ValueError):
        raise BridgeRefusal("job_unknown", "the job record could not be read")
    if not isinstance(record, dict) or record.get("courseId") != course_id:
        raise BridgeRefusal("job_conflict",
                            "this job belongs to a different course; a job is never retargeted")
    if auth is not None:
        require_same_authorization_kind(record, auth)
    return record


def require_same_authorization_kind(record, auth):
    """A JOB KEEPS THE AUTHORIZATION KIND IT WAS CREATED WITH.

    `_new_job` records the kind and the simulated flag of the request that created the job, and
    nothing rewrites them. A synthetic job continued as production, or a production job continued as
    synthetic, would let one kind's records, permit, approval or produced draft stand for the other's,
    so every operation on an existing job refuses when either differs. The comparison is strict: a
    recorded flag that is not a real boolean does not match."""
    if record.get("authorizationKind") != auth.kind or record.get("simulated") is not auth.simulated:
        raise BridgeRefusal(
            "authorization_mismatch",
            "this job was created under another authorization kind; a job keeps the kind it was "
            "created with, and a synthetic job is never continued as production, nor the reverse",
            {"jobAuthorizationKind": str(record.get("authorizationKind")),
             "requestAuthorizationKind": auth.kind})


def save_job(record, root=None):
    _atomic_write_json(_job_path(record["jobId"], root), record)
    return record


def _job_identity(request):
    """The two identities, each under its OWN contract.

    Called before every kernel side effect, so a request whose identity does not satisfy the
    protocol is refused without the kernel having resolved, recorded, staged, or produced
    anything."""
    job = _require_object(request, "job")
    _closed_keys(job, ("jobId", "courseId"), "job")
    job_id = _require_str(job, "jobId", "job", JOB_ID_RX, 32)
    course_id = _require_str(job, "courseId", "job", COURSE_ID_RX, MAX_COURSE_ID_LEN)
    return job_id, course_id


def _new_job(job_id, course_id, auth):
    return {
        "schema": "studio_authoring_bridge_job/v0.1",
        "jobId": job_id,
        "courseId": course_id,
        "simulated": auth.simulated,
        "authorizationKind": auth.kind,
        "state": "created",
        "planDigest": None,
        "summaryDigest": None,
        "approvalRef": None,
        # The affirmative act, bound to ONE immutable complete scope. Never rewritten in place:
        # a different scope takes a different decision.
        "decision": None,
        # Digests of the FILES this job's authority rests on, re-read before every generation.
        "evidence": {},
        "permit": None,
        "bundleVersions": [],
        "producedVersion": None,
        "producedManifest": None,
        # MONOTONIC for the life of the job. Rebinding, a retry, a failure, and a restoration all
        # read this number; none of them lowers it.
        "generationsReserved": 0,
        "generationsUsed": 0,
        "reservation": None,
        # Monotonic settlement sequence: a late production result can never be applied over a
        # newer one, and never over a job that has moved on.
        "settlementSeq": 0,
        "history": [],
    }


def _note(record, event, **fields):
    entry = {"event": event}
    entry.update(fields)
    record["history"].append(entry)
    if len(record["history"]) > 200:
        del record["history"][:-200]
    return record


# =====================================================================================================
# THE KERNEL, CALLED AND NEVER REIMPLEMENTED
# =====================================================================================================
def _kernel_cli(root):
    return os.path.join(root or ROOT, "scripts", "authoring_cli.py")


def run_kernel(args, root=None, timeout=KERNEL_DEADLINE_SECONDS):
    """ONE call to the UNCHANGED authoring CLI, with a fixed executable and a closed argv.

    Every element of `args` is built by this module from validated request fields. No caller-supplied
    string ever becomes a flag, and the executable and script are fixed.

    THE KERNEL'S OUTPUT IS READ AS BYTES (CURR-HARNESS-V1-AUDIT-FIX-001). This used `text=True` with no
    encoding, so both streams were decoded with the platform's codec (cp1252 on a Windows desktop) and a
    byte that codec does not define - a UTF-8 path or word in anything the kernel or a program it starts
    wrote to stderr - raised UnicodeDecodeError out of this function, past every refusal path. The kernel
    CLI prints its JSON with json.dumps's default ASCII escapes, so its stdout decodes the same under any
    codec; it is decoded here as UTF-8 (_decoded), as the workflow core reads its kernels' bytes, and
    `completed.stdout` stays text for every caller. stderr is never read into a response, so it is left
    as the bytes it was and never decoded at all."""
    root = root or ROOT
    command = [sys.executable, "-B", _kernel_cli(root)] + list(args)
    try:
        completed = subprocess.run(command, capture_output=True, cwd=root, timeout=timeout)
    except subprocess.TimeoutExpired:
        raise BridgeRefusal("kernel_refused", "the kernel call exceeded its deadline",
                            {"deadlineSeconds": timeout})
    except OSError as exc:
        raise BridgeRefusal("internal_failure",
                            "the kernel could not be started (%s)" % type(exc).__name__)
    completed.stdout = _decoded(completed.stdout)
    return completed


def _decoded(data):
    """A kernel's stdout bytes as text: UTF-8, or, for bytes that are not UTF-8, the platform's codec with
    replacement rather than an exception (the same rule as scripts/_studio_workflow_core.py's `_decode`)."""
    try:
        return (data or b"").decode("utf-8")
    except UnicodeDecodeError:
        return (data or b"").decode(locale.getpreferredencoding(False), "replace")


def kernel_failure(refusal):
    """THE TERMINAL RECORD OF A KERNEL STEP THAT RETURNED NO RESULT (CURR-HARNESS-V1-AUDIT-FIX-001).

    A production or a render marks its settlement (or render) `started` under the job lock before the kernel
    runs. When the kernel then refuses, overruns its deadline or cannot be started at all, that marker has to
    end in a terminal state, or the job reads as forever in progress. Returns (state, failure): the state is
    `kernel_refused` for a refusal or an overrun deadline (the refusal code both carry) and `failed` for
    anything else, and the failure names the refusal code and a closed reason - `kernel_refused`,
    `deadline_exceeded`, `kernel_not_started` (run_kernel and the workflow core's run_cli raise
    internal_failure only when the kernel process could not be started) or the refusal's own code - with the
    kernel's exit code or the deadline when the refusal carried one. No message text is kept: the refusal
    itself already carries its bounded reason back to the caller, and a job record holds states."""
    detail = refusal.detail if isinstance(refusal.detail, dict) else {}
    if refusal.code == "kernel_refused":
        state = "kernel_refused"
        reason = "deadline_exceeded" if "deadlineSeconds" in detail else "kernel_refused"
    else:
        state = "failed"
        reason = "kernel_not_started" if refusal.code == "internal_failure" else refusal.code
    failure = {"code": refusal.code, "reason": reason}
    for key in ("exitCode", "deadlineSeconds"):
        if isinstance(detail.get(key), (int, float)) and not isinstance(detail.get(key), bool):
            failure[key] = detail[key]
    return state, failure


def _kernel_json(completed, what):
    """The kernel's own JSON, or its own bounded refusal - never a rewritten one."""
    text = (completed.stdout or "").strip()
    if completed.returncode != 0:
        reason = None
        if text:
            try:
                parsed = json.loads(text)
                if isinstance(parsed, dict):
                    reason = parsed.get("error")
            except ValueError:
                reason = None
        raise BridgeRefusal("kernel_refused", reason or ("the kernel refused the %s step" % what),
                            {"exitCode": completed.returncode, "step": what})
    try:
        parsed = json.loads(text)
    except ValueError:
        raise BridgeRefusal("kernel_refused", "the kernel produced no readable result",
                            {"step": what})
    if not isinstance(parsed, dict):
        raise BridgeRefusal("kernel_refused", "the kernel result is not an object", {"step": what})
    return parsed


# =====================================================================================================
# OPERATIONS
# =====================================================================================================
def op_capabilities(root=None):
    """Static protocol information, and the contract's OWN state. No root, no job, no course, no
    authorization.

    The contract's lifecycle, status and activation are reported as the record states them
    (`contract_state`), never hard-coded: `selectedProductionCapability` is true exactly when the
    runtime gate reads `active`, and the closing sentence says which of the two states this is.

    The admitted routes (0.13.0, VC2) are `contract.routes` and `reading.routes`, both `ADMITTED_ROUTES`, and the
    same in either state: only `activation` (and so `selectedProductionCapability` and the sentence) says whether
    anything runs, so a copy of this engine whose one activation line is flipped reports them too.

    `contract` carries `id`, `lifecycle`, `status`, `activation`, `selectedProductionCapability`, `routes` and,
    since 0.15.0's commit A2 (GCS-REL-G1B-B), `surface`: the contract's own `source_use.surface` line as
    `contract_state` reads it, "unknown" when the record or the line cannot be read, so a client can refuse
    anything but the surface it expects (fail-closed). It too is the same in either state."""
    state = contract_state(root)
    active = state["activation"] == "active"
    catalogue = workflow_catalogue()
    answer = {
        "protocol": PROTOCOL_IDENTITY,
        "implementationVersion": IMPLEMENTATION_VERSION,
        "contract": {
            "id": "contract:studio_authoring_bridge",
            "lifecycle": state["lifecycle"],
            "status": state["status"],
            "activation": state["activation"],
            "selectedProductionCapability": active,
            # The routes this contract admits, for drafting and the reading (VC2).
            "routes": list(ADMITTED_ROUTES),
            # The surface this contract names (source_use.surface, since 0.15.0's commit A2), as the record states it;
            # "unknown" when it cannot be read.
            "surface": state["surface"],
        },
        "operations": list(OPERATIONS),
        # THE FIVE WORKFLOWS (0.16.0): the Course Draft (the sixteen operations above) and the four the sibling
        # modules add, each with its own closed list of operations and their deadline groups. Whether any of them
        # runs is the contract's `activation` line alone, exactly as for the sixteen.
        "workflows": [COURSE_DRAFT_WORKFLOW] + [spec.name for spec in catalogue["specs"]],
        "workflowOperations": dict([(COURSE_DRAFT_WORKFLOW, list(OPERATIONS))]
                                   + [(spec.name, list(spec.operation_names())) for spec in catalogue["specs"]]),
        "workflowDeadlines": dict(catalogue["deadlines"]),
        "workflowLimits": {"maxStagedDocumentBytes": catalogue["core"].MAX_STAGED_DOCUMENT_BYTES,
                           "maxProgramEntries": catalogue["core"].MAX_PROGRAM_ENTRIES},
        # Yes or no for each program a workflow kernel looks for, as the kernels look for them: no path, no
        # version, no identity. A tagged assessment's toolchain root is always named per request.
        "toolchains": catalogue["core"].toolchain_availability(),
        "refusalCodes": list(REFUSAL_CODES),
        "limits": {
            "requestBytes": MAX_REQUEST_BYTES,
            "responseBytes": MAX_RESPONSE_BYTES,
            "metadataDeadlineSeconds": METADATA_DEADLINE_SECONDS,
            "kernelDeadlineSeconds": KERNEL_DEADLINE_SECONDS,
            "maxSources": MAX_SOURCES,
            "maxSourceBytes": MAX_SOURCE_BYTES,
            "maxTotalSourceBytes": MAX_TOTAL_SOURCE_BYTES,
            "permittedSourceClasses": sorted(set(PERMITTED_SOURCE_SUFFIXES.values())),
        },
        # Each operation's deadline group (the contract's `operations[].deadline_seconds`); the caller applies it.
        "deadlines": {name: DEADLINE_SECONDS[name] for name in OPERATIONS},
        # THE SYLLABUS START'S BOUNDS (the contract's `source_use.reading`). The Studio sends the reading; the bridge
        # converts, records and checks, and still calls no model.
        "reading": {
            # The routes a reading's consent admits (VC2, in place of 0.12.0's `route`).
            "routes": list(ADMITTED_ROUTES),
            "formats": sorted(set(SYLLABUS_FORMATS.values())),
            "maxSyllabusFileBytes": MAX_SYLLABUS_FILE_BYTES,
            "maxTextBytes": MAX_READING_TEXT_BYTES,
            "maxAttempts": MAX_READING_ATTEMPTS,
            "consentLifetimeSeconds": READING_CONSENT_LIFETIME_SECONDS,
            "carrierSchema": READING_SCHEMA,
            "maxCarrierBytes": MAX_CARRIER_BYTES,
            "maxFacts": MAX_CARRIER_FACTS,
            "maxInterpretations": MAX_CARRIER_INTERPRETATIONS,
            "maxProposals": MAX_CARRIER_PROPOSALS,
            "maxQuestions": MAX_CARRIER_QUESTIONS,
            "maxCardOutcomes": MAX_CARD_OUTCOMES,
            "maxCardOutcomeCharacters": MAX_CARD_OUTCOME_CHARS,
            "configurations": sorted(READING_CONFIGURATIONS),
        },
        "guarantees": {
            "opensNoNetworkConnection": True,
            "callsNoModel": True,
            "makesNoApproval": True,
            "readsNoCredential": True,
            "reimplementsNoKernelStep": True,
            # Every derived destination -- the plan's own target, the staging directory, the
            # manifest -- is canonically confined before its side effect, not only the roots the
            # caller named.
            "confinesEveryDerivedWrite": True,
            "reservesAllowanceBeforeGeneration": True,
            "publishesBundleVersionsAtomically": True,
            "writesOnlyBeneathCallerDeclaredRoots": True,
        },
    }
    if active:
        answer["activated"] = ACTIVATED_SENTENCE
    else:
        answer["notActivated"] = NOT_ACTIVATED_SENTENCE % (state["lifecycle"], state["status"],
                                                           state["activation"])
    return answer


def op_resolve_plan(request, auth, root=None):
    params = _require_object(request, "params")
    _closed_keys(params, ("inputRoot", "planFile"), "params")
    input_root = _contained_root(_require_str(params, "inputRoot", "params"),
                                 "params.inputRoot", auth)
    plan_file = _require_str(params, "planFile", "params", SAFE_NAME_RX, 128)
    if not os.path.isfile(os.path.join(input_root, plan_file)):
        raise BridgeRefusal("path_rejected", "params.planFile does not exist under the input root")

    # Identity BEFORE the kernel runs: a malformed job or course id must not first cause the
    # kernel to resolve a plan and write files.
    job_id, course_id = _job_identity(request)
    # AN EXISTING JOB IS LOOKED UP BEFORE THE KERNEL RUNS, so its course and its authorization kind
    # are checked before the kernel is asked for anything: a synthetic job is never resolved again
    # under production, nor the reverse. A new job takes this request's kind when it is created.
    if os.path.isfile(_job_path(job_id, root)):
        # A SYLLABUS-START JOB RESOLVES EXACTLY THE PLAN IT REQUESTED (request_plan), from its own input root, and
        # nothing before it has requested one; checked here, before the kernel is asked for anything.
        require_requested_plan(load_job(job_id, course_id, root, auth=auth), plan_file, input_root)

    completed = run_kernel(["draft-plan", "--plan", plan_file, "--input-root", input_root, "--json"],
                           root)
    result = _kernel_json(completed, "resolve_plan")

    resolved_plan = str(result.get("resolved_plan") or "")
    summary_path = str(result.get("approval_summary") or "")
    plan_digest = str(result.get("plan_digest") or "")
    summary_digest = str(result.get("summary_sha256") or "")
    if not HEX64_RX.match(plan_digest) or not HEX64_RX.match(summary_digest):
        raise BridgeRefusal("kernel_refused", "the kernel returned an unexpected plan identity")

    path = _job_path(job_id, root)
    with job_lock(job_id, root, purpose="resolve_plan"):
        return _resolve_plan_locked(job_id, course_id, auth, root, path, input_root,
                                    resolved_plan, summary_path, plan_digest, summary_digest,
                                    result, plan_file=plan_file)


def _resolve_plan_locked(job_id, course_id, auth, root, path, input_root, resolved_plan,
                         summary_path, plan_digest, summary_digest, result, plan_file=None):
    record = (load_job(job_id, course_id, root, auth=auth) if os.path.isfile(path)
              else _new_job(job_id, course_id, auth))
    require_requested_plan(record, plan_file, input_root)
    if record.get("planDigest") not in (None, plan_digest):
        # A materially different plan is a NEW scope, not an update of this one.
        raise BridgeRefusal("scope_drift",
                            "this job already resolved a different plan; a material plan change "
                            "takes a fresh reviewed scope")
    # THE PLAN-DERIVED TARGET IS CONFINED HERE, at the first moment the bridge holds it and
    # before any operation can produce into it. M3A checked `inputRoot` and trusted this one.
    declared_target = _read_plan_target(resolved_plan)
    if not declared_target:
        raise BridgeRefusal("path_rejected", "the resolved plan declares no target root")
    target_root = _contained_destination(declared_target, "the resolved plan's target_root",
                                         auth, root)
    # A FIRST DRAFT ONLY WHERE THE KERNEL WILL MAKE IT, checked right after confinement: the kernel's own
    # target rule on the target as declared (what the approval will carry), then the existing folder.
    require_first_draft_target(record, declared_target, target_root, "resolve_plan", root)
    if record.get("targetRoot") not in (None, "", target_root):
        raise BridgeRefusal("scope_drift",
                            "this job already resolved a different target; a material target "
                            "change takes a fresh reviewed scope")
    record.update({
        "state": "plan_resolved",
        "planDigest": plan_digest,
        "summaryDigest": summary_digest,
        "inputRoot": input_root,
        "resolvedPlanFile": os.path.basename(resolved_plan),
        "summaryFile": os.path.basename(summary_path),
        "targetRoot": target_root,
    })
    display = _plan_display(resolved_plan)
    record["units"] = display.get("units") or []
    record["courseTitle"] = display.get("courseTitle")
    # THE EVIDENCE'S OWN BYTES, recorded here so a later generation can re-read them and notice
    # that the plan or the summary it rests on has been rewritten or removed.
    observed, absent = observe_evidence(record)
    if absent:
        raise BridgeRefusal("path_rejected",
                            "the kernel's own resolved plan or approval summary is not readable "
                            "under the declared input root", {"absent": sorted(absent)})
    record["evidence"] = observed
    # A resolved plan is a NEW scope for any earlier decision. The decision itself is preserved as
    # the historical fact it is; what changes is that it no longer covers the current scope, which
    # `verify_decision_covers_current_scope` recomputes rather than trusting a flag.
    _note(record, "plan_resolved", planDigest=plan_digest)
    save_job(record, root)

    return {
        "planDigest": plan_digest,
        "summaryDigest": summary_digest,
        # File NAMES, resolved by the caller against the input root it already declared. The bridge
        # returns no machine path the caller did not already supply.
        "resolvedPlanFile": os.path.basename(resolved_plan),
        "summaryFile": os.path.basename(summary_path),
        "approvalQuestion": str(result.get("approval_question") or ""),
        "display": display,
        "jobState": record["state"],
    }


def _read_plan_yaml(path):
    """Read a resolved plan with the repository's own inert loader; never `yaml.load` at large."""
    import yaml
    try:
        with io.open(path, encoding="utf-8") as handle:
            data = yaml.safe_load(handle)
    except (OSError, ValueError, ImportError):
        return {}
    except Exception:                                          # noqa: BLE001 - yaml's own errors
        return {}
    return data if isinstance(data, dict) else {}


def _read_plan_target(resolved_plan):
    return str(_read_plan_yaml(resolved_plan).get("target_root") or "")


def _safe_label(value, limit=400):
    """One bounded, control-free, single-line display string. Never a path, never a digest."""
    text = unicodedata.normalize("NFC", str(value or "")).strip()
    text = CONTROL_RX.sub(" ", text)
    return text[:limit]


def _plan_display(resolved_plan):
    """Exactly the safe display metadata the approval presentation needs.

    Course identity, unit inventory, and scope counts. No path, no digest, no profile id, no ledger
    or grant vocabulary - the kernel's own summary document remains the authority the human reads."""
    plan = _read_plan_yaml(resolved_plan)
    course = plan.get("course") if isinstance(plan.get("course"), dict) else {}
    units = plan.get("units") if isinstance(plan.get("units"), list) else []
    sources = (plan.get("source_posture") or {}).get("open_sources") \
        if isinstance(plan.get("source_posture"), dict) else []
    return {
        "courseTitle": _safe_label(course.get("title"), 200),
        "courseId": _safe_label(course.get("course_id"), 64),
        "credits": course.get("credits") if isinstance(course.get("credits"), int) else None,
        "unitCount": len(units),
        "units": [{"unitId": _safe_label((u or {}).get("unit_id"), 64),
                   "title": _safe_label((u or {}).get("title"), 200)}
                  for u in units[:MAX_BUNDLE_PAGES] if isinstance(u, dict)],
        "declaredSourceCount": len(sources) if isinstance(sources, list) else 0,
        "ceiling": {"draftOnly": True, "noPublish": True, "noLms": True, "noRelease": True},
    }


def op_bind_sources(request, auth, root=None):
    """Bind selected local text sources into ONE explicit source-use permit.

    Hashing a file locally is NOT transmission, and this operation performs none: it reads bytes,
    measures them, and writes a record. Nothing leaves the machine here or anywhere in this module."""
    params = _require_object(request, "params")
    _closed_keys(params, ("inputRoot", "sources", "route", "purpose", "expiresAt",
                          "generationAllowance"), "params")
    input_root = _contained_root(_require_str(params, "inputRoot", "params"),
                                 "params.inputRoot", auth)
    entries = _require_list(params, "sources", "params", MAX_SOURCES + 1)
    if len(entries) > MAX_SOURCES:
        raise BridgeRefusal("limit_exceeded",
                            "at most %d sources may be bound" % MAX_SOURCES,
                            {"maxSources": MAX_SOURCES})
    route = _require_str(params, "route", "params", LABEL_RX, 200)
    purpose = _require_str(params, "purpose", "params", LABEL_RX, 400)
    expires_at = _require_str(params, "expiresAt", "params", LABEL_RX, 64)
    # FINITE and in the future. An expiry equal to the moment of binding is not an expiry, and an
    # unbounded one is not a limit.
    expiry = _parse_instant(expires_at, "params.expiresAt")
    now = _now()
    if expiry <= now:
        raise BridgeRefusal("scope_drift", "params.expiresAt is not in the future")
    if (expiry - now).total_seconds() > MAX_PERMIT_LIFETIME_SECONDS:
        raise BridgeRefusal("limit_exceeded",
                            "params.expiresAt exceeds the permitted permit lifetime",
                            {"maxPermitLifetimeSeconds": MAX_PERMIT_LIFETIME_SECONDS})
    allowance = params.get("generationAllowance")
    if not isinstance(allowance, int) or isinstance(allowance, bool) or not 1 <= allowance <= 64:
        raise BridgeRefusal("malformed_request",
                            "params.generationAllowance must be an integer between 1 and 64")

    job_id, course_id = _job_identity(request)
    with job_lock(job_id, root, purpose="bind_sources"):
        return _bind_sources_locked(job_id, course_id, auth, root, input_root, entries, route,
                                    purpose, expires_at, allowance, now)


def _bind_sources_locked(job_id, course_id, auth, root, input_root, entries, route, purpose,
                         expires_at, allowance, now):
    record = load_job(job_id, course_id, root, auth=auth)
    if record.get("state") in FRONT_HALF_STATES:
        # A syllabus-start job binds its sources only once its plan is resolved: a permit names a plan digest.
        raise BridgeRefusal("authorization_absent",
                            "this job has not resolved its plan yet, and a source-use permit is bound to a "
                            "resolved plan", {"where": "bind_sources", "jobState": str(record.get("state"))})

    bound, total = [], 0
    seen = set()
    for index, entry in enumerate(entries):
        if not isinstance(entry, dict):
            raise BridgeRefusal("malformed_request", "each source must be an object")
        _closed_keys(entry, ("sourceId", "relativePath"), "sources[%d]" % index)
        source_id = _require_str(entry, "sourceId", "sources[%d]" % index, SAFE_NAME_RX, 128)
        relative = _require_str(entry, "relativePath", "sources[%d]" % index, SAFE_REL_RX, 256)
        if source_id in seen:
            raise BridgeRefusal("source_rejected", "source ids must be distinct")
        seen.add(source_id)
        path = _join_checked(input_root, relative, "sources[%d].relativePath" % index)
        if not os.path.isfile(path) or os.path.islink(path):
            raise BridgeRefusal("source_rejected", "a selected source is missing or is a link",
                                {"sourceId": source_id})
        suffix = os.path.splitext(path)[1].lower()
        if suffix not in PERMITTED_SOURCE_SUFFIXES:
            raise BridgeRefusal("source_rejected",
                                "a selected source is not a permitted text class",
                                {"sourceId": source_id})
        size = os.path.getsize(path)
        if size > MAX_SOURCE_BYTES:
            raise BridgeRefusal("limit_exceeded", "a selected source exceeds its byte ceiling",
                                {"sourceId": source_id, "maxSourceBytes": MAX_SOURCE_BYTES})
        total += size
        if total > MAX_TOTAL_SOURCE_BYTES:
            raise BridgeRefusal("limit_exceeded", "the selected sources exceed the total ceiling",
                                {"maxTotalBytes": MAX_TOTAL_SOURCE_BYTES})
        with io.open(path, "rb") as handle:
            raw = handle.read()
        try:
            # STRICT: an unsupported encoding refuses. Nothing is replaced, and nothing is truncated.
            text = raw.decode("utf-8")
        except UnicodeDecodeError:
            raise BridgeRefusal("source_rejected", "a selected source is not valid UTF-8",
                                {"sourceId": source_id})
        bound.append({
            "sourceId": source_id,
            "relativePath": relative,
            "class": PERMITTED_SOURCE_SUFFIXES[suffix],
            "bytes": size,
            "rawSha256": sha256_bytes(raw),
            # The delivered text is bound SEPARATELY from the raw bytes. They are equal here because
            # no transformation is applied; if one is ever applied it must be declared, not described
            # as original-byte equality.
            "deliveredSha256": sha256_text(text),
            "deliveredEqualsRaw": sha256_text(text) == sha256_bytes(raw),
        })

    previous = record.get("permit") if isinstance(record.get("permit"), dict) else None
    if previous is not None and previous.get("revoked"):
        raise BridgeRefusal("scope_drift",
                            "this job's source-use permit was revoked; a revoked grant is not "
                            "reinstated by rebinding")
    # THE STANDING GRANT SURVIVES A REBIND. The generation accounting lives on the JOB and only
    # ever increases, so rebinding the same sources cannot hand back a spent allowance.
    reserved = int(record.get("generationsReserved") or 0)
    permit = {
        "permitId": sha256_text("%s|%s|%s|%s" % (job_id, record.get("planDigest"), route,
                                                 expires_at))[:32],
        "jobId": job_id,
        "courseId": course_id,
        "planDigest": record.get("planDigest"),
        "targetRoot": record.get("targetRoot"),
        "inputRoot": input_root,
        "route": route,
        "purpose": purpose,
        "expiresAt": expires_at,
        "generationAllowance": allowance,
        "generationsUsed": reserved,
        "revoked": False,
        "sources": bound,
        "totalBytes": total,
        "simulated": auth.simulated,
        "boundAt": now.isoformat().replace("+00:00", "Z"),
        "rebindCount": 0 if previous is None else int(previous.get("rebindCount") or 0) + 1,
    }
    record["permit"] = permit
    record["state"] = "sources_bound"
    # A rebind invalidates any standing reservation: the scope it was taken against is gone.
    record["reservation"] = None
    # BINDING PROPOSES A SCOPE. IT GRANTS NOTHING.
    #
    # R1 let a rebind replace the sources, the route, the purpose, the expiry and the allowance
    # while the earlier `approvalRef` stayed exactly where it was, and `reserve_generation`
    # admitted the job on that old reference. The decision is bound to a scope digest instead, so
    # a rebind that changes any of those moves the current scope away from the decided one and no
    # generation can be reserved until a decision is bound to the scope that now stands.
    proposed = scope_digest(record)
    decision = record.get("decision") if isinstance(record.get("decision"), dict) else None
    covered = decision is not None and decision.get("scopeDigest") == proposed
    # THE PROPOSAL IDENTITY THE HOST WILL PRESENT AND THEN ASK ABOUT.
    #
    # It is minted here, at the moment the scope is proposed, and travels through the host's
    # presentation into its decision request. `record_decision` refuses an answer whose proposal is
    # not the one that now stands, so an answer prepared for THIS binding can never be applied to a
    # later one. Binding still grants nothing; this only makes the question identifiable.
    proposal = proposal_digest(record)
    previous_proposal = (record.get("proposal") or {}).get("proposalId") \
        if isinstance(record.get("proposal"), dict) else None
    record["proposal"] = {
        "proposalId": proposal,
        "proposedAt": now.isoformat().replace("+00:00", "Z"),
        "supersedes": previous_proposal if previous_proposal != proposal else None,
        "rebindCount": permit["rebindCount"],
    }
    _note(record, "sources_bound", sourceCount=len(bound), totalBytes=total,
          generationsReserved=reserved, proposedScope=proposed[:16],
          proposalId=proposal[:16], coveredByStandingDecision=covered)
    save_job(record, root)
    return {"permitId": permit["permitId"], "sourceCount": len(bound), "totalBytes": total,
            "proposedScopeDigest": proposed,
            # THE IDENTITY OF THE QUESTION. A decision must name it.
            "proposalId": proposal,
            "proposalNote": ("Present this proposal, then send this exact proposalId back with the "
                             "answer. An answer that names a superseded proposal is refused."),
            "coveredByStandingDecision": covered,
            "scopeNote": ("Binding proposes a source-use scope; it authorizes nothing. A "
                          "generation needs an affirmative decision bound to THIS scope."),
            "sources": [{k: entry[k] for k in ("sourceId", "class", "bytes", "rawSha256",
                                               "deliveredSha256", "deliveredEqualsRaw")}
                        for entry in bound],
            "generationAllowance": allowance, "generationsUsed": reserved,
            "expiresAt": expires_at, "jobState": record["state"]}


def verify_permit(record, auth, root=None, *, expect_input_root=None, check_allowance=True):
    """Re-establish the COMPLETE current scope immediately before a generation.

    Expiry, revocation, plan identity, target identity, input-root identity, the job's monotonic
    allowance, and every selected source's bytes. M3A checked four of those, and did it after the
    provider had already been given the text."""
    permit = record.get("permit")
    if not isinstance(permit, dict):
        raise BridgeRefusal("authorization_absent", "this job has no source-use permit")
    if permit.get("revoked"):
        raise BridgeRefusal("scope_drift", "the source-use permit has been revoked")
    expiry = _parse_instant(permit.get("expiresAt") or "", "the permit's expiresAt")
    if expiry <= _now():
        raise BridgeRefusal("scope_drift", "the source-use permit has expired")
    if permit.get("planDigest") != record.get("planDigest"):
        raise BridgeRefusal("scope_drift",
                            "the permit was bound to a different plan; a material plan change takes "
                            "a fresh reviewed scope")
    if permit.get("targetRoot") != record.get("targetRoot"):
        raise BridgeRefusal("scope_drift", "the permit was bound to a different target")
    if permit.get("jobId") != record.get("jobId") or permit.get("courseId") != record.get("courseId"):
        raise BridgeRefusal("authorization_mismatch", "the permit belongs to another job")
    input_root = permit.get("inputRoot") or ""
    if expect_input_root is not None and _normalized(expect_input_root) != _normalized(input_root):
        raise BridgeRefusal("scope_drift", "this request names a different input root than the permit")
    # The MONOTONIC job counter, not a per-permit one a rebind could zero.
    #
    # The allowance is spent ONCE, when a generation is reserved. A production step runs
    # under a reservation that is already charged, so re-applying the ceiling here would
    # refuse the very generation the caller paid for.
    reserved = int(record.get("generationsReserved") or 0)
    if check_allowance and reserved >= int(permit.get("generationAllowance") or 0):
        raise BridgeRefusal("limit_exceeded", "the permit's generation allowance is exhausted",
                            {"generationsUsed": reserved,
                             "generationAllowance": permit.get("generationAllowance")})
    for entry in permit.get("sources") or []:
        path = _join_checked(input_root, entry["relativePath"], "permit source")
        if not os.path.isfile(path) or os.path.islink(path):
            raise BridgeRefusal("scope_drift", "a permitted source is no longer present",
                                {"sourceId": entry["sourceId"]})
        if file_digest(path) != entry["rawSha256"]:
            raise BridgeRefusal("scope_drift",
                                "a permitted source's bytes have changed since selection",
                                {"sourceId": entry["sourceId"]})
    # The target must STILL be where the plan put it and still inside the boundary.
    _contained_destination(record.get("targetRoot") or "", "the job's target root", auth, root)
    return permit


def op_reserve_generation(request, auth, root=None):
    """Validate the complete current scope and RESERVE one generation, before any provider call.

    This is the operation M3A did not have. The host must call it before it asks a provider for
    anything, and the digests it answers with are the bytes the host is then permitted to deliver:
    the reservation is what binds `verified` to `delivered`, and it is charged here, not after a
    kernel call succeeded."""
    params = _require_object(request, "params")
    _closed_keys(params, ("inputRoot", "step"), "params")
    input_root = _contained_root(_require_str(params, "inputRoot", "params"),
                                 "params.inputRoot", auth)
    step = _require_str(params, "step", "params", re.compile(r"^(produce|revise)$"), 16)

    job_id, course_id = _job_identity(request)
    # SERIALIZED. Two overlapping reservations cannot both read the same remaining allowance and
    # both write the same successor: the whole read-check-charge-write sequence is held.
    with job_lock(job_id, root, purpose="reserve_generation"):
        return _reserve_generation_locked(job_id, course_id, auth, root, input_root, step)


def _reserve_generation_locked(job_id, course_id, auth, root, input_root, step):
    record = load_job(job_id, course_id, root, auth=auth)
    if record.get("state") in ("created", "plan_resolved", "declined") + FRONT_HALF_STATES:
        raise BridgeRefusal("authorization_absent",
                            "no complete approval is recorded for this job; a generation cannot "
                            "be reserved until the bound pair verifies")
    if not record.get("approvalRef"):
        raise BridgeRefusal("authorization_absent", "this job has no recorded approval")
    # THE DECISION MUST COVER THE SCOPE THAT NOW STANDS.
    #
    # This re-reads the resolved plan, the approval summary and the approval record from disk,
    # recomputes the complete scope over them and over the bound sources, the route, the purpose,
    # the boundary, the expiry and the allowance, and compares that against the scope the
    # affirmative act was bound to. R1 compared `approvalRef` against nothing at all, so a rebind
    # to other sources, a widened allowance, a later expiry, a rewritten plan and a replaced
    # approval record all passed.
    verify_decision_covers_current_scope(record)
    permit = verify_permit(record, auth, root, expect_input_root=input_root)
    # A FIRST DRAFT ONLY WHERE THE KERNEL WILL MAKE IT, before anything is reserved: a marker or a folder
    # that appeared after resolve would otherwise be found only by the kernel, after the provider calls.
    # The declared target is re-read from the job's resolved plan, whose bytes the decision check above
    # has just verified.
    plan_path = _evidence_path(record, "resolvedPlanFile")
    require_first_draft_target(record, _read_plan_target(plan_path) if plan_path else "",
                               record.get("targetRoot") or "", "reserve_generation", root)

    reserved = int(record.get("generationsReserved") or 0) + 1
    reservation_id = sha256_text("%s|%s|%d|%s" % (job_id, permit["permitId"], reserved,
                                                  _now().isoformat()))[:32]
    reservation = {
        "reservationId": reservation_id,
        "step": step,
        "permitId": permit["permitId"],
        "planDigest": record.get("planDigest"),
        "targetRoot": record.get("targetRoot"),
        "inputRoot": input_root,
        "generationNumber": reserved,
        "sources": [{"sourceId": e["sourceId"], "rawSha256": e["rawSha256"], "bytes": e["bytes"]}
                    for e in permit.get("sources") or []],
        "staged": False,
        "consumed": False,
        "reservedAt": _now().isoformat().replace("+00:00", "Z"),
    }
    # CHARGED AND PERSISTED BEFORE THE ANSWER LEAVES. An uncertain provider completion therefore
    # cannot manufacture a free replacement turn: the allowance is already spent.
    record["generationsReserved"] = reserved
    record["generationsUsed"] = reserved
    permit["generationsUsed"] = reserved
    record["reservation"] = reservation
    _note(record, "generation_reserved", reservationId=reservation_id, step=step,
          generationNumber=reserved)
    save_job(record, root)
    return {"reservationId": reservation_id, "step": step, "permitId": permit["permitId"],
            "generationNumber": reserved, "generationsUsed": reserved,
            "generationAllowance": permit["generationAllowance"],
            "expiresAt": permit["expiresAt"],
            "sources": reservation["sources"],
            "jobState": record.get("state"),
            "scopeDigest": (record.get("decision") or {}).get("scopeDigest"),
            "note": ("The allowance is spent at reservation, not at success. The digests above are "
                     "the bytes this reservation permits to be delivered, and nothing else.")}


def _require_reservation(record, params, where, *, step=None):
    """Resolve the standing reservation a request names, or refuse."""
    reservation_id = _require_str(params, "reservationId", where, RESERVATION_RX, 32)
    reservation = record.get("reservation")
    if not isinstance(reservation, dict):
        raise BridgeRefusal("authorization_absent", "this job holds no generation reservation")
    if reservation.get("reservationId") != reservation_id:
        raise BridgeRefusal("authorization_mismatch",
                            "that reservation is not this job's standing reservation")
    if reservation.get("consumed"):
        raise BridgeRefusal("authorization_mismatch",
                            "that reservation has already been consumed by a production step")
    if step is not None and reservation.get("step") != step:
        raise BridgeRefusal("authorization_mismatch",
                            "that reservation was taken for a different step")
    if reservation.get("planDigest") != record.get("planDigest"):
        raise BridgeRefusal("scope_drift", "the reservation was taken against a different plan")
    return reservation


def op_record_decision(request, auth, root=None):
    """Record a decision a NAMED HUMAN ALREADY MADE. This operation makes no decision.

    The kernel's own recorder serializes the act; the bridge binds it to the job, the resolved plan
    digest and the digest of the summary that was actually shown."""
    params = _require_object(request, "params")
    _closed_keys(params, ("inputRoot", "resolvedPlanFile", "planDigest", "shownSummaryDigest",
                          "proposalId", "decision"), "params")
    input_root = _contained_root(_require_str(params, "inputRoot", "params"),
                                 "params.inputRoot", auth)
    resolved_plan_file = _require_str(params, "resolvedPlanFile", "params", SAFE_NAME_RX, 128)
    plan_digest = _require_str(params, "planDigest", "params", HEX64_RX, 64)
    shown_digest = _require_str(params, "shownSummaryDigest", "params", HEX64_RX, 64)
    # THE PROPOSAL THIS ANSWER WAS GIVEN FOR. Required: an answer that does not identify its own
    # question cannot be checked against the question that now stands, which is exactly the
    # condition R2's request shape left unexpressible.
    proposal_id = _require_str(params, "proposalId", "params", HEX64_RX, 64)
    decision = _require_object(params, "decision")
    _closed_keys(decision, ("approvedBy", "response", "approvedOn", "recordedBy", "verbatim",
                            "affirmative"), "params.decision")
    # THE ANSWER IS AN EXPLICIT CLOSED FIELD.
    #
    # R1 inferred it from whether the kernel's recorder accepted a free-text response. That works
    # only while the kernel is asked every time, and it cannot be asked twice: it records ONE
    # approval per plan and makes it immutable. So the affirmative act is stated, and a caller
    # that states `false` records nothing at all — no kernel call, no decision binding.
    affirmative = _require_bool(decision, "affirmative", "params.decision")
    approved_by = _require_str(decision, "approvedBy", "params.decision", LABEL_RX, 200)
    response = _require_str(decision, "response", "params.decision", LABEL_RX, 200)
    approved_on = _require_str(decision, "approvedOn", "params.decision",
                               re.compile(r"^\d{4}-\d{2}-\d{2}$"), 10)
    recorded_by = _require_str(decision, "recordedBy", "params.decision", LABEL_RX, 200)

    job_id, course_id = _job_identity(request)
    # THE ANSWER IS CHECKED AGAINST THE QUESTION UNDER THE JOB LOCK, BEFORE ANY SIDE EFFECT.
    #
    # Reading the record outside the lock and then asking the kernel is what let a rebind slip
    # between the two. Everything that decides whether this answer may be applied at all happens
    # inside this block; only the kernel call itself is outside it.
    with job_lock(job_id, root, purpose="record_decision.admit",
                  timeout=jobstate.SETTLEMENT_LOCK_TIMEOUT_SECONDS):
        record = load_job(job_id, course_id, root, auth=auth)
        require_proposal_unchanged(record, proposal_id, "record_decision")

    # The bound pair: the plan the caller claims and the summary bytes actually shown must both be
    # the ones this job resolved. A stale confirmation cannot approve a newer plan.
    if record.get("planDigest") != plan_digest:
        raise BridgeRefusal("scope_drift", "the decision names a plan this job did not resolve")
    if record.get("summaryDigest") != shown_digest:
        raise BridgeRefusal("scope_drift",
                            "the shown-summary digest does not match the summary this job resolved; "
                            "a redrawn or rewritten summary cannot be recorded as the original")
    if auth.simulated and approved_by not in FIXTURE_APPROVERS:
        raise BridgeRefusal(
            "authorization_mismatch",
            "a synthetic evaluation may record only a declared fixture approver; it can never "
            "serialize a real person's approval")
    if approved_by.strip().lower() == recorded_by.strip().lower():
        raise BridgeRefusal("malformed_request",
                            "the recording interface is never the approver")
    # ONE PERSON PER SYLLABUS-START JOB: the name that consented to the reading and answered the card is the name
    # that approves the plan, on both paths and for every decision on the job. Another name refuses before anything.
    person = _job_person(record)
    if person is not None and approved_by.strip() != person:
        raise BridgeRefusal(
            "authorization_mismatch",
            "a syllabus-start job has one person: the name that consented to its reading and answered it is the name "
            "that approves its plan, and this decision names someone else",
            {"where": "record_decision", "rule": "one_person_per_job"})

    if not affirmative:
        # A DECLINED, DISMISSED OR FAILED CONFIRMATION AUTHORIZES NOTHING, and does not reach the
        # kernel at all. Any decision this job already holds is left exactly as it is: it still
        # covers only the scope it was bound to, so the scope that was just proposed and refused
        # cannot be generated under it.
        with job_lock(job_id, root, purpose="record_decision.declined",
                      timeout=jobstate.SETTLEMENT_LOCK_TIMEOUT_SECONDS):
            record = load_job(job_id, course_id, root, auth=auth)
            # A decline is still an answer to ONE question. Recording it against a proposal the
            # job has already left would mark a scope declined that nobody was asked about.
            require_proposal_unchanged(record, proposal_id, "record_decision.declined")
            _note(record, "decision_declined", response=_safe_label(response, 64))
            if not record.get("decision"):
                record["state"] = "declined"
            save_job(record, root)
        return {"recorded": False, "jobState": record["state"],
                "kernelReason": "the operator did not affirm this scope; the kernel was not asked "
                                "to record anything",
                "simulated": auth.simulated}

    # RE-AFFIRMING A SOURCE-USE SCOPE, over an approval the kernel already holds.
    #
    # The kernel records ONE approval per plan and makes it immutable, which is correct and is not
    # this bridge's to change. But the bridge's source-use permission is a DIFFERENT permission:
    # when the operator is asked again because the proposed sources, route, purpose, expiry or
    # allowance changed, what they are affirming is that scope, not a second plan approval. So the
    # kernel is not called again; its existing approval record stands untouched, and the bridge
    # binds its own decision to the scope that now stands.
    #
    # This counterfeits no kernel authority field: no approval is written, none is altered, and the
    # response says plainly which of the two happened.
    #
    # R2 CHOSE THIS PATH ONLY WHEN THE APPROVAL RECORD STILL HASHED EQUAL, and otherwise fell
    # through to the kernel, which then refused an immutable record and was reported as an ordinary
    # decline. A job that already holds an approval takes the re-affirmation path unconditionally
    # now, and `_reaffirm_decision` verifies ALL the evidence against its recorded identities and
    # refuses `scope_drift` when any of it has changed. Changed evidence takes a new reviewed
    # preparation; it does not quietly become the new baseline under the old answer.
    if record.get("approvalRef"):
        return _reaffirm_decision(job_id, course_id, root, auth, approved_by, recorded_by,
                                  record["approvalRef"], proposal_id, input_root)

    args = ["draft-approve", "--plan", resolved_plan_file, "--input-root", input_root,
            "--approved-by", approved_by, "--response", response, "--approved-on", approved_on,
            "--recorded-by", recorded_by]
    verbatim = decision.get("verbatim")
    if isinstance(verbatim, str) and verbatim:
        args += ["--verbatim", _require_str(decision, "verbatim", "params.decision", LABEL_RX, 400)]
    completed = run_kernel(args + ["--json"], root)

    if completed.returncode != 0:
        # A DECLINE is an ordinary outcome, not a fault: the kernel records nothing and says so.
        # It binds NO decision, so a job that had one for an earlier scope is not helped by it and
        # a job that had none is not advanced by it.
        with job_lock(job_id, root, purpose="record_decision.declined",
                      timeout=jobstate.SETTLEMENT_LOCK_TIMEOUT_SECONDS):
            record = load_job(job_id, course_id, root, auth=auth)
            _note(record, "decision_recorded_nothing", response=_safe_label(response, 64))
            if proposal_digest(record) == proposal_id:
                record["state"] = "declined"
            save_job(record, root)
        reason = None
        try:
            parsed = json.loads((completed.stdout or "").strip())
            reason = parsed.get("error") if isinstance(parsed, dict) else None
        except ValueError:
            reason = None
        return {"recorded": False, "jobState": record["state"],
                "kernelReason": reason or "the kernel recorded no approval for this response",
                "simulated": auth.simulated}

    result = _kernel_json(completed, "record_decision")
    # RE-READ under the lock before recording: the kernel call above is a side effect, and the job
    # may have moved while it ran. The decision is applied to CURRENT state, never to a copy that
    # was read before the kernel was asked for anything.
    with job_lock(job_id, root, purpose="record_decision",
                  timeout=jobstate.SETTLEMENT_LOCK_TIMEOUT_SECONDS):
        record = load_job(job_id, course_id, root, auth=auth)
        approval_ref = os.path.basename(str(result.get("approval") or ""))
        approval_id = _safe_label(result.get("approval_id"), 128)
        # THE KERNEL'S APPROVAL RECORD IS A CONTROLLED OUTPUT OF THIS TRANSACTION, and it is
        # recorded either way: the kernel wrote a file for this plan, it is immutable, and pretending
        # it is not there would send the next answer back to a kernel that will refuse it. Recording
        # its identity is not the same as binding a decision, and only one of the two follows.
        record.update({"approvalRef": approval_ref, "approvalId": approval_id,
                       "approvalSimulated": auth.simulated})
        # The approval RECORD's own bytes join the evidence, so a later generation notices that
        # the file the decision rests on has been rewritten or removed.
        observed, absent = observe_evidence(record)
        if absent:
            raise BridgeRefusal("path_rejected",
                                "the approval evidence the kernel just wrote is not readable "
                                "under the declared input root", {"absent": sorted(absent)})
        record["evidence"] = observed

        # THE PROPOSAL IS RE-CHECKED AFTER THE KERNEL CALL, BEFORE THE DECISION IS BOUND.
        #
        # The kernel call above is a side effect that takes real time. R2 re-read the record here
        # and then bound the answer to `scope_digest(record)` -- whatever scope now stood. So a
        # rebind that landed while the kernel was recording turned an answer about proposal A into
        # an authorization for proposal B. Here the answer is applied ONLY to the proposal it was
        # given for. If the job has moved, the approval the kernel wrote stays exactly where it is,
        # inert: it is not rewritten, not deleted, and no decision is bound over it. The replacement
        # scope is left unauthorized and takes its own reviewed presentation and its own answer.
        settled_proposal = proposal_digest(record)
        if settled_proposal != proposal_id:
            _note(record, "decision_proposal_superseded",
                  shownProposal=proposal_id[:16], currentProposal=settled_proposal[:16],
                  approvalId=approval_id)
            record.setdefault("inertApprovals", []).append(
                {"approvalRef": approval_ref, "approvalId": approval_id,
                 "shownProposal": proposal_id,
                 "observedAt": _now().isoformat().replace("+00:00", "Z"),
                 "reason": "the proposal this answer was given for was superseded while the "
                           "kernel was recording it"})
            save_job(record, root)
            return {"recorded": False, "jobState": record.get("state"),
                    "proposalSuperseded": True,
                    "kernelApprovalWritten": True,
                    "approvalFile": approval_ref,
                    "kernelReason": ("The kernel recorded its approval for this plan, and it is "
                                     "immutable and was left untouched. No source-use decision was "
                                     "bound: the proposal this answer was given for is not the one "
                                     "that now stands, so the scope that now stands is not "
                                     "authorized."),
                    "simulated": auth.simulated}

        record["state"] = "approved"
        record["approvedBy"] = approved_by
        record["recordedBy"] = recorded_by
        # THE AFFIRMATIVE ACT IS BOUND TO ONE COMPLETE IMMUTABLE SCOPE, computed from the state
        # that now stands: the plan, the exact shown summary, this approval record, the bound
        # sources and their bytes, the route, the purpose, the boundary, the expiry, and the
        # allowance. Nothing later widens it; a different scope takes a different decision.
        bound_scope = scope_digest(record)
        record["decision"] = {
            "scopeDigest": bound_scope,
            # THE QUESTION THIS ANSWER ANSWERED, kept with the answer.
            "proposalId": proposal_id,
            "approvalRef": record["approvalRef"],
            "approvalId": record["approvalId"],
            "approvedBy": approved_by,
            "recordedBy": recorded_by,
            "simulated": auth.simulated,
            "boundAt": _now().isoformat().replace("+00:00", "Z"),
            "permitId": (record.get("permit") or {}).get("permitId"),
        }
        _note(record, "decision_recorded", approvalId=record["approvalId"],
              scopeDigest=bound_scope[:16], proposalId=proposal_id[:16])
        save_job(record, root)
    return {"recorded": True, "approvalFile": record["approvalRef"],
            "scopeDigest": record["decision"]["scopeDigest"],
            "proposalId": proposal_id,
            "approvalId": record["approvalId"], "approvedBy": approved_by,
            "recordedBy": recorded_by, "simulated": auth.simulated,
            "jobState": record["state"],
            "note": ("This is a SIMULATED approval recorded for an isolated synthetic evaluation. "
                     "It is not any real person's approval of any real course plan."
                     if auth.simulated else
                     "Recorded by the kernel's own recorder from a decision a named human made.")}


def require_same_approver(record, approval_path, approved_by):
    """A later decision on a production job must name the person its recorded approval names.

    The approval is read from its file under the request's input root, and those bytes must be the
    bytes this job recorded for it, so no other file can stand in for the job's approval. The
    request's `approvedBy`, stripped, must equal the file's `approved_by` exactly; the kernel's
    recorder stored that value stripped. Otherwise the decision refuses `authorization_mismatch`
    before anything is bound. The refusal names no person."""
    try:
        if os.path.islink(approval_path) or not os.path.isfile(approval_path):
            raise OSError("not a regular file")
        with io.open(approval_path, "rb") as handle:
            raw = handle.read()
    except OSError:
        raise BridgeRefusal("scope_drift",
                            "the job's recorded approval is not readable under this input root")
    if sha256_bytes(raw) != evidence_digests(record).get("approvalRecord"):
        raise BridgeRefusal("scope_drift",
                            "the approval under this input root is not the approval this job "
                            "recorded")
    try:
        import yaml
        approval = yaml.safe_load(raw.decode("utf-8"))
    except Exception:                                          # noqa: BLE001 - yaml's own errors
        approval = None
    recorded = approval.get("approved_by") if isinstance(approval, dict) else None
    if not isinstance(recorded, str) or not recorded.strip():
        raise BridgeRefusal("scope_drift", "the job's recorded approval names no approver")
    if approved_by.strip() != recorded:
        raise BridgeRefusal(
            "authorization_mismatch",
            "a later decision on a production job must name the person who approved its plan; one "
            "person approves and re-affirms a production job, and this decision names someone else",
            {"where": "record_decision.reaffirm"})
    return recorded


def _reaffirm_decision(job_id, course_id, root, auth, approved_by, recorded_by, approval_file,
                       proposal_id, input_root):
    """Bind the affirmative act to the proposal it was given for, over the kernel approval already
    recorded.

    Called whenever this job already holds a kernel approval. It writes no approval, alters none,
    and runs no kernel command.

    TWO CHECKS PRECEDE THE BINDING, and R2 had neither in the right order.

    First the EVIDENCE. R2 called `observe_evidence` and assigned the result straight into the
    record, so a resolved plan, an approval summary or an approval record that had been rewritten
    became the new recorded baseline and the old answer was then bound over it. `verify_evidence`
    compares what is on disk against what this job recorded and REFUSES when they differ. Changed
    evidence takes a new reviewed preparation.

    Then the PROPOSAL. The answer must be the answer to the question that now stands, so a
    re-affirmation delayed behind a further scope change binds nothing.
    """
    with job_lock(job_id, root, purpose="record_decision.reaffirm",
                  timeout=jobstate.SETTLEMENT_LOCK_TIMEOUT_SECONDS):
        record = load_job(job_id, course_id, root, auth=auth)
        if record.get("approvalRef") != approval_file:
            raise BridgeRefusal("scope_drift",
                                "the approval this re-affirmation names is not this job's recorded "
                                "approval")
        # The recorded approval must also still be readable under the root this request declared,
        # which is what makes the check about a file rather than about a stored string.
        approval_path = _join_checked(input_root, approval_file, "the job's recorded approval")
        # REFUSES on absent OR changed OR unrecorded evidence. Nothing is re-baselined here.
        verify_evidence(record)
        # ONE PERSON PER PRODUCTION JOB. The first decision went through the kernel's own recorder,
        # whose validation applied v3's name screen to the approver it wrote down; a later decision
        # names that same person, or it binds nothing. The synthetic path keeps its fixture-name rule.
        if auth.kind == "production":
            require_same_approver(record, approval_path, approved_by)
        require_proposal_unchanged(record, proposal_id, "record_decision.reaffirm")
        record["state"] = "approved"
        record["approvedBy"] = approved_by
        record["recordedBy"] = recorded_by
        bound_scope = scope_digest(record)
        previous = record.get("decision") if isinstance(record.get("decision"), dict) else None
        record["decision"] = {
            "scopeDigest": bound_scope,
            "proposalId": proposal_id,
            "approvalRef": approval_file,
            "approvalId": record.get("approvalId"),
            "approvedBy": approved_by,
            "recordedBy": recorded_by,
            "simulated": auth.simulated,
            "boundAt": _now().isoformat().replace("+00:00", "Z"),
            "permitId": (record.get("permit") or {}).get("permitId"),
            "reaffirmed": True,
            "supersedesScopeDigest": None if previous is None else previous.get("scopeDigest"),
        }
        _note(record, "decision_reaffirmed", scopeDigest=bound_scope[:16],
              proposalId=proposal_id[:16],
              supersedes=(previous or {}).get("scopeDigest", "")[:16] or None)
        save_job(record, root)
    return {"recorded": True, "approvalFile": approval_file,
            "scopeDigest": record["decision"]["scopeDigest"],
            "proposalId": proposal_id,
            "approvalId": record.get("approvalId"), "approvedBy": approved_by,
            "recordedBy": recorded_by, "simulated": auth.simulated,
            "jobState": record["state"],
            "reaffirmed": True,
            "kernelApprovalUnchanged": True,
            "note": ("The kernel's approval for this plan was already recorded and is immutable; "
                     "it was neither rewritten nor re-issued. What was bound here is this "
                     "bridge's own source-use decision, over the scope that now stands."
                     + (" It is SIMULATED, for an isolated synthetic evaluation."
                        if auth.simulated else ""))}


def op_stage_bundle(request, auth, root=None):
    """Write ONE immutable versioned bundle into the job's private input area.

    The caller supplies page and asset TEXT and the manifest evidence; it does not supply target
    paths, an operation name, or a decision. Destinations are screened here and re-verified by the
    unchanged kernel afterwards."""
    params = _require_object(request, "params")
    _closed_keys(params, ("inputRoot", "resolvedPlanFile", "planDigest", "bundleId", "pages",
                          "assets", "reservationId"), "params")
    input_root = _contained_root(_require_str(params, "inputRoot", "params"),
                                 "params.inputRoot", auth)
    resolved_plan_file = _require_str(params, "resolvedPlanFile", "params", SAFE_NAME_RX, 128)
    plan_digest = _require_str(params, "planDigest", "params", HEX64_RX, 64)
    bundle_id = _require_str(params, "bundleId", "params", SAFE_NAME_RX, 128)
    pages = _require_list(params, "pages", "params", MAX_BUNDLE_PAGES)
    assets = _require_list(params, "assets", "params", MAX_BUNDLE_ASSETS)
    if not pages:
        raise BridgeRefusal("malformed_request", "a bundle must carry at least one page")

    job_id, course_id = _job_identity(request)
    record = load_job(job_id, course_id, root, auth=auth)
    if record.get("planDigest") != plan_digest:
        raise BridgeRefusal("scope_drift", "the bundle names a plan this job did not resolve")
    reservation = _require_reservation(record, params, "params")
    if _normalized(reservation.get("inputRoot") or "") != _normalized(input_root):
        raise BridgeRefusal("scope_drift", "the reservation was taken against a different input root")

    # JOB-OWNED staging. Two jobs sharing one prepared input root have separate bundle trees and
    # separate manifest names, so neither can occupy the other's version.
    job_bundles = _contained_destination(
        os.path.join(input_root, "_bridge", "jobs", job_id, "bundles"),
        "the job's bundle root", auth, root)
    version = _next_bundle_version(record, job_bundles)
    version_dir = os.path.join(job_bundles, "v%d" % version)
    if os.path.exists(version_dir):
        raise BridgeRefusal("job_conflict", "that bundle version already exists and is immutable")
    # A TRANSACTION directory this call owns outright. Everything is written and validated here,
    # and only a complete bundle is ever published to `version_dir`.
    transaction_id = sha256_text("%s|%d|%s" % (job_id, version, _now().isoformat()))[:32]
    staging_dir = _contained_destination(
        os.path.join(job_bundles, ".staging-%s" % transaction_id),
        "the bundle staging directory", auth, root)
    os.makedirs(staging_dir)
    try:
        return _stage_bundle_transaction(
            record, root, reservation,
            input_root=input_root, resolved_plan_file=resolved_plan_file, plan_digest=plan_digest,
            bundle_id=bundle_id, pages=pages, assets=assets, version=version,
            version_dir=version_dir, staging_dir=staging_dir, transaction_id=transaction_id,
            job_bundles=job_bundles, job_id=job_id, auth=auth)
    except BaseException:
        # ROLLBACK removes ONLY the unpublished temporary state this transaction owns. Prior
        # versions, receipts, manifests, the job record and everything pre-existing are untouched.
        shutil.rmtree(staging_dir, ignore_errors=True)
        try:
            os.remove(os.path.join(job_bundles, ".manifest-%s.yml" % transaction_id))
        except OSError:
            pass
        raise


def _next_bundle_version(record, job_bundles):
    """The next version, from the record AND the filesystem, so neither alone can be stale."""
    recorded = [int(v.get("version") or 0) for v in (record.get("bundleVersions") or [])]
    on_disk = []
    if os.path.isdir(job_bundles):
        for name in os.listdir(job_bundles):
            if name.startswith("v") and name[1:].isdigit():
                on_disk.append(int(name[1:]))
    return max(recorded + on_disk + [0]) + 1


def _stage_bundle_transaction(record, root, reservation, *, input_root,
                              resolved_plan_file, plan_digest, bundle_id, pages, assets, version,
                              version_dir, staging_dir, transaction_id, job_bundles, job_id,
                              auth=None):
    bundle_root_rel = "_bridge/jobs/%s/bundles/v%d" % (job_id, version)
    manifest_pages, manifest_assets = [], []
    for index, page in enumerate(pages):
        if not isinstance(page, dict):
            raise BridgeRefusal("malformed_request", "each page must be an object")
        _closed_keys(page, ("unitId", "dest", "title", "roleEvidence", "text"), "pages[%d]" % index)
        unit_id = _require_str(page, "unitId", "pages[%d]" % index, SAFE_NAME_RX, 64)
        dest = _require_str(page, "dest", "pages[%d]" % index, SAFE_REL_RX, 256)
        title = _require_str(page, "title", "pages[%d]" % index, LABEL_RX, 300)
        text = page.get("text")
        if not isinstance(text, str) or not text:
            raise BridgeRefusal("malformed_request", "pages[%d].text must be a non-empty string"
                                % index)
        data = text.encode("utf-8")
        if len(data) > MAX_PAGE_BYTES:
            raise BridgeRefusal("limit_exceeded", "a page exceeds its byte ceiling",
                                {"unitId": unit_id})
        roles = page.get("roleEvidence")
        if not isinstance(roles, dict) or not roles:
            raise BridgeRefusal("malformed_request",
                                "pages[%d].roleEvidence must be a non-empty object" % index)
        rel = "page-%s.qmd" % unit_id
        path = _join_checked(staging_dir, rel, "pages[%d]" % index)
        with io.open(path, "wb") as handle:
            handle.write(data)
        manifest_pages.append({
            "unit_id": unit_id, "dest": dest,
            "source": "%s/%s" % (bundle_root_rel, rel),
            "sha256": sha256_bytes(data), "title": title,
            "role_evidence": _screen_role_evidence(roles, index)})

    for index, asset in enumerate(assets):
        if not isinstance(asset, dict):
            raise BridgeRefusal("malformed_request", "each asset must be an object")
        _closed_keys(asset, ("unitId", "dest", "altText", "caption", "purpose", "decorative",
                             "text"), "assets[%d]" % index)
        unit_id = _require_str(asset, "unitId", "assets[%d]" % index, SAFE_NAME_RX, 64)
        dest = _require_str(asset, "dest", "assets[%d]" % index, SAFE_REL_RX, 256)
        alt_text = _require_str(asset, "altText", "assets[%d]" % index, LABEL_RX, 400)
        caption = _require_str(asset, "caption", "assets[%d]" % index, LABEL_RX, 400)
        purpose = _require_str(asset, "purpose", "assets[%d]" % index, LABEL_RX, 400)
        text = asset.get("text")
        if not isinstance(text, str) or not text:
            raise BridgeRefusal("malformed_request", "assets[%d].text must be a non-empty string"
                                % index)
        data = text.encode("utf-8")
        if len(data) > MAX_ASSET_BYTES:
            raise BridgeRefusal("limit_exceeded", "an asset exceeds its byte ceiling",
                                {"unitId": unit_id})
        rel = "asset-%s-%d.svg" % (unit_id, index + 1)
        path = _join_checked(staging_dir, rel, "assets[%d]" % index)
        with io.open(path, "wb") as handle:
            handle.write(data)
        entry = {"unit_id": unit_id, "dest": dest,
                 "source": "%s/%s" % (bundle_root_rel, rel),
                 "sha256": sha256_bytes(data), "alt_text": alt_text, "caption": caption,
                 "purpose": purpose}
        if asset.get("decorative") is True:
            entry["decorative"] = True
        manifest_assets.append(entry)

    import yaml
    manifest = {"schema_type": "course_draft_bundle", "bundle_id": bundle_id,
                "plan_ref": resolved_plan_file, "plan_digest": plan_digest,
                "bundle_root": bundle_root_rel,
                "pages": manifest_pages, "assets": manifest_assets}
    # A JOB-SCOPED manifest name: two jobs in one prepared input root cannot overwrite each other.
    manifest_name = "bundle.%s.v%d.yml" % (job_id[:12], version)
    if not SAFE_NAME_RX.match(manifest_name):                  # pragma: no cover - shape guard
        raise BridgeRefusal("internal_failure", "the manifest name is not a permitted file name")
    manifest_path = os.path.join(input_root, manifest_name)
    if os.path.exists(manifest_path):
        raise BridgeRefusal("job_conflict", "that bundle manifest already exists and is immutable")
    # The manifest is staged BESIDE the bundle, never inside it: the unchanged kernel
    # requires every file under `bundle_root` to be accounted for by a manifest entry,
    # and a manifest cannot account for itself.
    staged_manifest = os.path.join(job_bundles, ".manifest-%s.yml" % transaction_id)
    with io.open(staged_manifest, "w", encoding="utf-8", newline="\n") as handle:
        yaml.safe_dump(manifest, handle, sort_keys=False, allow_unicode=True, width=100)

    # COMPLETE-BUNDLE VALIDATION BEFORE PUBLICATION. Every file the manifest names must exist in
    # the transaction and hash to exactly what the manifest recorded.
    for entry in manifest_pages + manifest_assets:
        member = os.path.basename(entry["source"])
        member_path = os.path.join(staging_dir, member)
        if not os.path.isfile(member_path) or file_digest(member_path) != entry["sha256"]:
            raise BridgeRefusal("internal_failure",
                                "a staged bundle member did not verify before publication")
    if not manifest_pages:
        raise BridgeRefusal("malformed_request", "a bundle must carry at least one page")

    # ATOMIC PUBLICATION. The transaction directory becomes the immutable version in one move;
    # a failure before this point leaves no vN at all, so a corrected retry is possible.
    os.makedirs(os.path.dirname(version_dir), exist_ok=True)
    os.replace(staging_dir, version_dir)
    try:
        os.replace(staged_manifest, manifest_path)
    except OSError:
        raise BridgeRefusal("internal_failure", "the bundle manifest could not be published")

    # THE ASSETS THIS VERSION STAGED, BY IDENTITY (R4).
    #
    # R3 recorded a page's destination and digest per version and only a COUNT for its assets, so
    # nothing downstream could say which figures the produced draft required, verify that they
    # still stood at the target, or carry them forward unchanged into a text revision. Each asset
    # is recorded here exactly as the manifest names it: unit, destination, digest, and the bounded
    # display labels the kernel itself screened. No asset body is ever kept in the record.
    staged_assets = []
    for asset in manifest_assets:
        row = {"unitId": asset["unit_id"], "dest": asset["dest"], "sha256": asset["sha256"],
               "altText": asset["alt_text"], "caption": asset["caption"],
               "purpose": asset["purpose"]}
        if asset.get("decorative") is True:
            row["decorative"] = True
        staged_assets.append(row)
    entry = {"version": version, "manifestFile": manifest_name,
             "bundleId": bundle_id,
             "transactionId": transaction_id,
             "bundleRoot": bundle_root_rel,
             "manifestSha256": file_digest(manifest_path),
             "pageCount": len(manifest_pages), "assetCount": len(manifest_assets),
             "pageDigests": {p["unit_id"]: p["sha256"] for p in manifest_pages},
             "pages": [{"unitId": p["unit_id"], "dest": p["dest"], "sha256": p["sha256"]}
                       for p in manifest_pages],
             "assets": staged_assets}
    # THE BUNDLE IS PUBLISHED ON THE FILESYSTEM ABOVE; THE RECORD IS UPDATED FROM CURRENT STATE.
    #
    # The copy this transaction has been carrying may be minutes old. Writing it back whole would
    # discard whatever else happened to the job meanwhile, so the current record is re-read under
    # the lock and only this transaction's own version is added to it.
    with job_lock(record["jobId"], root, purpose="stage_bundle.publish",
                  timeout=jobstate.SETTLEMENT_LOCK_TIMEOUT_SECONDS):
        current = load_job(record["jobId"], record["courseId"], root, auth=auth)
        versions = list(current.get("bundleVersions") or [])
        if any(int(v.get("version") or 0) == version for v in versions):
            raise BridgeRefusal("job_conflict",
                                "that bundle version was recorded by another transaction")
        versions.append(entry)
        current["bundleVersions"] = versions
        current["state"] = "bundle_staged"
        standing = current.get("reservation")
        if (isinstance(standing, dict)
                and standing.get("reservationId") == reservation.get("reservationId")):
            standing["staged"] = True
            standing["stagedVersion"] = version
            standing["stagedManifest"] = manifest_name
        else:
            # The reservation this bundle was staged against is no longer the standing one. The
            # bundle is real and is kept; what it cannot do is silently re-arm a reservation the
            # job has moved past. `produce` will refuse it, and say so.
            _note(current, "bundle_staged_without_standing_reservation",
                  version=version, reservationId=reservation.get("reservationId"))
        _note(current, "bundle_staged", version=version, transactionId=transaction_id)
        save_job(current, root)
        record.clear()
        record.update(current)
    return {"version": version, "manifestFile": manifest_name,
            "manifestSha256": entry["manifestSha256"],
            "bundleRoot": bundle_root_rel,
            "transactionId": transaction_id,
            "pageCount": len(manifest_pages), "assetCount": len(manifest_assets),
            "pageDigests": entry["pageDigests"],
            # The staged assets by identity, so a host can hold the produced side's figures as
            # verifiable facts rather than as a count.
            "assets": [dict(row) for row in staged_assets],
            "jobState": record["state"]}


def _screen_role_evidence(roles, index):
    """Role evidence is anchors, and anchors are bounded control-free strings. The unchanged kernel
    verifies them STRUCTURALLY against the page; this only keeps the shape honest."""
    out = {}
    for name, value in roles.items():
        if not isinstance(name, str) or not SAFE_NAME_RX.match(name.replace("_", "a")):
            raise BridgeRefusal("malformed_request",
                                "pages[%d].roleEvidence carries an unexpected role name" % index)
        if isinstance(value, str):
            if CONTROL_RX.search(value) or not 1 <= len(value) <= 400:
                raise BridgeRefusal("malformed_request",
                                    "pages[%d].roleEvidence anchor is not a bounded string" % index)
            out[name] = value
        elif isinstance(value, list):
            anchors = []
            for item in value[:16]:
                if not isinstance(item, str) or CONTROL_RX.search(item) or not 1 <= len(item) <= 400:
                    raise BridgeRefusal("malformed_request",
                                        "pages[%d].roleEvidence anchor list is malformed" % index)
                anchors.append(item)
            out[name] = anchors
        else:
            raise BridgeRefusal("malformed_request",
                                "pages[%d].roleEvidence values must be strings or string arrays"
                                % index)
    return out


def _production_step(request, auth, root, step, subcommand):
    params = _require_object(request, "params")
    _closed_keys(params, ("inputRoot", "resolvedPlanFile", "approvalFile", "bundleManifestFile",
                          "reservationId"), "params")
    input_root = _contained_root(_require_str(params, "inputRoot", "params"),
                                 "params.inputRoot", auth)
    resolved_plan_file = _require_str(params, "resolvedPlanFile", "params", SAFE_NAME_RX, 128)
    approval_file = _require_str(params, "approvalFile", "params", SAFE_NAME_RX, 128)
    manifest_file = _require_str(params, "bundleManifestFile", "params", SAFE_NAME_RX, 128)

    job_id, course_id = _job_identity(request)
    # PHASE 1, HELD: validate against current state and mark this transaction as started.
    with job_lock(job_id, root, purpose="%s.start" % step):
        record, entry, permit, settlement = _production_start_locked(
            job_id, course_id, auth, root, step, input_root, approval_file, manifest_file, params)

    # PHASE 2, NOT HELD: the kernel runs, for as long as it takes. Holding the job lock across a
    # call that may run for minutes would block every other operation on the job for that whole
    # time, and would not make the transaction atomic in any case.
    #
    # A KERNEL THAT RETURNS NO RESULT ENDS THIS SETTLEMENT (CURR-HARNESS-V1-AUDIT-FIX-001). Phase 1
    # recorded it `started`; until 2026-12-12 nothing here caught a refusal, an overrun deadline or a
    # kernel that could not start, so each left the job's settlement `started` for good. It now ends
    # in kernel_failure's terminal state with its reason, under the lock, against the record as it
    # stands, and only while no newer settlement has started; the refusal itself is then raised
    # unchanged. The reservation stays consumed, as it always was.
    try:
        completed = run_kernel([subcommand, "--plan", resolved_plan_file, "--approval", approval_file,
                                "--bundle", manifest_file, "--input-root", input_root, "--json"], root)
        result = _kernel_json(completed, step)
    except BridgeRefusal as refusal:
        with job_lock(job_id, root, purpose="%s.failed" % step,
                      timeout=jobstate.SETTLEMENT_LOCK_TIMEOUT_SECONDS):
            _production_fail_locked(job_id, course_id, root, step, settlement, refusal, auth=auth)
        raise

    # PHASE 3, HELD AGAIN: settle against whatever the record is NOW.
    with job_lock(job_id, root, purpose="%s.settle" % step,
                  timeout=jobstate.SETTLEMENT_LOCK_TIMEOUT_SECONDS):
        return _production_settle_locked(job_id, course_id, root, step, entry, permit, settlement,
                                         manifest_file, result, auth=auth)


def _production_start_locked(job_id, course_id, auth, root, step, input_root, approval_file,
                             manifest_file, params):
    record = load_job(job_id, course_id, root, auth=auth)
    if record.get("state") in ("created", "plan_resolved", "declined") + FRONT_HALF_STATES:
        raise BridgeRefusal("authorization_absent",
                            "no complete approval is recorded for this job; generation cannot "
                            "proceed until the bound pair verifies")
    verify_decision_covers_current_scope(record)
    if record.get("approvalRef") != approval_file:
        raise BridgeRefusal("scope_drift", "the named approval is not this job's recorded approval")
    permit = verify_permit(record, auth, root, expect_input_root=input_root,
                           check_allowance=False)
    reservation = _require_reservation(record, params, "params", step=step)
    if not reservation.get("staged"):
        raise BridgeRefusal("authorization_mismatch",
                            "this reservation has staged no bundle to produce from")

    # THE NAMED MANIFEST MUST BE THIS JOB'S OWN, AND STILL BE THE BYTES IT STAGED. Counting
    # versions is what M3A did, and it reported the newest version regardless of which manifest
    # the kernel was actually given.
    entry = next((v for v in (record.get("bundleVersions") or [])
                  if v.get("manifestFile") == manifest_file), None)
    if entry is None:
        raise BridgeRefusal("scope_drift", "that bundle manifest was not staged by this job")
    if reservation.get("stagedManifest") != manifest_file:
        raise BridgeRefusal("scope_drift",
                            "that bundle manifest is not the one this reservation staged")
    manifest_path = _join_checked(input_root, manifest_file, "params.bundleManifestFile")
    if not os.path.isfile(manifest_path) or file_digest(manifest_path) != entry.get("manifestSha256"):
        raise BridgeRefusal("scope_drift",
                            "the named bundle manifest is missing or its bytes have changed")
    _contained_destination(record.get("targetRoot") or "", "the job's target root", auth, root)

    # The reservation is consumed BEFORE the kernel runs, so an uncertain completion cannot be
    # retried for free against the same reservation.
    reservation["consumed"] = True
    reservation["consumedFor"] = step
    # ONE SETTLEMENT IDENTITY for this transaction, and a MONOTONIC sequence number. Phase 3
    # applies its result only if no newer settlement has been recorded meanwhile, so a production
    # that finishes late cannot replace a newer one.
    settlement = {
        "settlementId": sha256_text("%s|%s|%s|%s" % (job_id, reservation["reservationId"], step,
                                                     _now().isoformat()))[:32],
        "seq": int(record.get("settlementSeq") or 0) + 1,
        "step": step,
        "reservationId": reservation["reservationId"],
        "version": entry["version"],
        "manifestFile": manifest_file,
        "startedAt": _now().isoformat().replace("+00:00", "Z"),
    }
    record["settlementSeq"] = settlement["seq"]
    record["settlement"] = dict(settlement, state="started")
    _note(record, "%s_started" % step, reservationId=reservation["reservationId"],
          version=entry["version"], settlementId=settlement["settlementId"],
          settlementSeq=settlement["seq"])
    save_job(record, root)
    return record, entry, permit, settlement


def _production_fail_locked(job_id, course_id, root, step, settlement, refusal, auth=None):
    """End a production whose kernel returned no result: the settlement this transaction started becomes
    kernel_failure's terminal state with its reason, when it is still the newest one. Nothing else in the
    record changes: no version, receipt, counter, reservation or decision."""
    current = load_job(job_id, course_id, root, auth=auth)
    state, failure = kernel_failure(refusal)
    if int(current.get("settlementSeq") or 0) == settlement["seq"]:
        current["settlement"] = dict(settlement, state=state, failure=failure,
                                     settledAt=_now().isoformat().replace("+00:00", "Z"))
    _note(current, "%s_%s" % (step, state), settlementId=settlement["settlementId"],
          settlementSeq=settlement["seq"], reason=failure["reason"])
    save_job(current, root)


def _production_settle_locked(job_id, course_id, root, step, entry, permit, settlement,
                              manifest_file, result, auth=None):
    """Apply a completed kernel transaction to the record AS IT NOW STANDS.

    R1 kept the copy it read before the kernel ran and wrote that copy back afterwards, so a
    reservation taken while the kernel was working was silently erased and the monotonic counter
    went backwards. Here the record is re-read, and only this transaction's own settlement fields
    are applied; the allowance accounting, the current scope, any newer reservation, every
    immutable version and every receipt are whatever the job says they are now.
    """
    current = load_job(job_id, course_id, root, auth=auth)
    newest = int(current.get("settlementSeq") or 0)
    if newest > settlement["seq"]:
        # A NEWER settlement already stands. This one is late; it is recorded and discarded rather
        # than applied over the newer state.
        _note(current, "%s_settlement_superseded" % step,
              settlementId=settlement["settlementId"], settlementSeq=settlement["seq"],
              newestSeq=newest)
        save_job(current, root)
        raise BridgeRefusal(
            "job_conflict",
            "a newer generation settled this job while this one was running; the completed work "
            "is preserved and its result is not applied over the newer state",
            {"thisSettlement": settlement["seq"], "newestSettlement": newest})
    current["state"] = "produced" if step == "produce" else "revised"
    # BOUND to the manifest supplied and to the kernel's own returned identity.
    current["producedVersion"] = entry["version"]
    current["producedManifest"] = manifest_file
    current["producedManifestSha256"] = entry.get("manifestSha256")
    envelope = result if isinstance(result, dict) else {}
    current["producedReceiptSha256"] = (envelope.get("receipt_sha256")
                                        if HEX64_RX.match(str(envelope.get("receipt_sha256") or ""))
                                        else None)
    # THE SUCCESSFUL PRODUCTIONS, IN ORDER, AS THEIR OWN HISTORY.
    #
    # `bundleVersions` records everything STAGED, and a staged version is not a draft: nothing was
    # produced from it. R2 had only `producedVersion` -- the latest -- so "the previous produced
    # draft" had to be guessed at by stepping back one entry in the staged array, which is the
    # wrong version whenever a bundle was staged and not produced. This is the list that makes the
    # previous SUCCESSFUL version an identity rather than an array position.
    history = current.get("producedVersions")
    if not isinstance(history, list):
        history = []
    history = [row for row in history
               if isinstance(row, dict) and row.get("version") != entry["version"]]
    history.append({
        "version": entry["version"],
        "step": step,
        "manifestFile": manifest_file,
        "manifestSha256": entry.get("manifestSha256"),
        "bundleRoot": entry.get("bundleRoot"),
        "receiptSha256": current["producedReceiptSha256"],
        # R4: the kernel's own digests of what it produced, kept beside the receipt identity so a
        # later render can be matched to the production it actually rendered.
        "sourceDigest": (envelope.get("source_digest")
                         if HEX64_RX.match(str(envelope.get("source_digest") or "")) else None),
        "evidenceSha256": (envelope.get("evidence_sha256")
                           if HEX64_RX.match(str(envelope.get("evidence_sha256") or "")) else None),
        "settlementId": settlement["settlementId"],
        "settledAt": _now().isoformat().replace("+00:00", "Z"),
    })
    history.sort(key=lambda row: int(row.get("version") or 0))
    current["producedVersions"] = history
    current["settlement"] = dict(settlement, state="settled",
                                 settledAt=_now().isoformat().replace("+00:00", "Z"))
    _note(current, step, version=current["producedVersion"], manifestFile=manifest_file,
          settlementId=settlement["settlementId"])
    save_job(current, root)

    return {"step": step, "jobState": current["state"],
            "producedVersion": current["producedVersion"],
            "producedManifestFile": manifest_file,
            "producedManifestSha256": entry.get("manifestSha256"),
            "settlementId": settlement["settlementId"],
            # The counter as the job NOW holds it, which may be higher than it was when this
            # transaction started, because another reservation was taken meanwhile.
            "generationsUsed": int(current.get("generationsReserved") or 0),
            "generationAllowance": permit["generationAllowance"],
            "kernel": _kernel_receipt_projection(result, current.get("targetRoot")),
            "note": ("Kernel success is structural completeness and staging, not content "
                     "acceptance, release readiness, rights clearance, or accessibility "
                     "sign-off.")}


def _relative_to(path, base):
    """A path expressed relative to a root the CALLER already declared, or None.

    The kernel reports absolute machine paths. Echoing one back would put a path into a response
    (and from there into a webview projection or a log) that the caller did not itself supply, so
    every path a response carries is re-expressed against the caller's own root instead."""
    try:
        if not path or not base:
            return None
        relative = os.path.relpath(str(path), str(base))
    except (OSError, ValueError):
        return None
    if relative.startswith(".."):
        return None
    return relative.replace(os.sep, "/")


def _kernel_receipt_projection(result, course_root_base=None):
    """The kernel's own outcome, projected to identities and counts. No absolute path is echoed.

    `draft-produce` and `draft-revise` answer with an ENVELOPE whose `receipt` key holds the
    production receipt; `draft-render` answers with the render evidence directly. Both shapes are
    read here, and neither is reconstructed or re-derived."""
    envelope = result if isinstance(result, dict) else {}
    receipt = envelope.get("receipt") if isinstance(envelope.get("receipt"), dict) else envelope
    checks = receipt.get("checks") if isinstance(receipt.get("checks"), list) else []
    approval = receipt.get("approval") if isinstance(receipt.get("approval"), dict) else {}
    staged_pages = receipt.get("staged_pages") if isinstance(receipt.get("staged_pages"), list) else []
    staged_assets = receipt.get("staged_assets") if isinstance(receipt.get("staged_assets"), list) else []
    advisories = envelope.get("advisory_notes") if isinstance(envelope.get("advisory_notes"), list) else []
    course_root = envelope.get("course_root")
    base = course_root_base or course_root
    return {
        "approvalId": _safe_label(approval.get("approval_id"), 128),
        "approvedBy": _safe_label(approval.get("approved_by"), 200),
        "scope": _safe_label(approval.get("scope"), 64),
        "stagedPageCount": len(staged_pages),
        "stagedAssetCount": len(staged_assets),
        "idempotent": bool(envelope.get("idempotent")) if "idempotent" in envelope else None,
        "receiptSha256": envelope.get("receipt_sha256") if HEX64_RX.match(
            str(envelope.get("receipt_sha256") or "")) else None,
        "evidenceSha256": envelope.get("evidence_sha256") if HEX64_RX.match(
            str(envelope.get("evidence_sha256") or "")) else None,
        # Relative to the course root the caller already declared; never an absolute machine path.
        "previewRelativePath": _relative_to(envelope.get("preview"), base),
        "checks": [{"check": _safe_label((c or {}).get("check"), 128),
                    "status": _safe_label((c or {}).get("status"), 64),
                    "errorCount": len((c or {}).get("errors") or [])}
                   for c in checks if isinstance(c, dict)][:40],
        # Advisories are the kernel's own honest qualifications; they are surfaced, not suppressed.
        "advisories": [{"kind": _safe_label((a or {}).get("kind"), 64),
                        "unitId": _safe_label((a or {}).get("unit_id"), 64),
                        "detail": _safe_label((a or {}).get("detail"), 300)}
                       for a in advisories if isinstance(a, dict)][:40],
        "ceiling": receipt.get("ceiling") if isinstance(receipt.get("ceiling"), dict) else {},
    }


def _render_projection(result, course_root):
    """The render evidence, projected. Output file NAMES are relative by construction already."""
    evidence = result if isinstance(result, dict) else {}
    files = evidence.get("output_files") if isinstance(evidence.get("output_files"), list) else []
    return {
        "codeExecution": _safe_label(evidence.get("code_execution"), 64),
        "surface": _safe_label(evidence.get("surface"), 64),
        "posture": _safe_label(evidence.get("posture"), 200),
        "quartoVersion": _safe_label(evidence.get("quarto_version"), 64),
        "outputDigest": evidence.get("output_digest") if HEX64_RX.match(
            str(evidence.get("output_digest") or "")) else None,
        "outputFileCount": len(files),
        "previewRelativePath": _relative_to(
            os.path.join(str(course_root), "_site", "index.html"), course_root),
    }


class _ProvenanceUnknown(Exception):
    """One link of the render-to-production binding could not be established.

    Carries the closed reason and bounded detail. It is never a refusal: an unknown provenance is
    an authorized outcome that leaves the produced preview standing, attributed to no version."""

    def __init__(self, reason, **detail):
        Exception.__init__(self, reason)
        self.reason = reason
        self.detail = detail


def _kernel_history_events(record, root):
    """The kernel's own attempt history for this job's approval, read STRUCTURALLY from ONE raw
    snapshot (R7).

    Read only; never written, never repaired. What is checked here is that the file is this
    approval's history at the schema and version the kernel writes, with a contiguous sequence of
    linked events and a chain head naming the last one. Recomputing the kernel's hash chain would
    reimplement the kernel, which the contract forbids; the kernel recomputes it on its next
    operation and refuses a broken one. A history that fails these structural checks is UNKNOWN
    provenance, not something to fix.

    R7: the file's raw bytes are read ONCE and the handle is closed before anything is decoded or
    parsed; the parsed events and the reported `historySha256` are both derived from that one
    immutable buffer. The digest therefore identifies the snapshot the events came from. R6 hashed
    the path again after parsing, so a history that another legitimate kernel operation atomically
    replaced between the two reads could be reported with one snapshot's events and a later
    snapshot's digest (Codex's finding C1). What this does NOT establish: that the file cannot
    change after the read, or that Windows replacement contention during the (now short) read is
    impossible."""
    approval_id = str(record.get("approvalId") or "")
    if not HISTORY_ID_RX.match(approval_id):
        raise _ProvenanceUnknown("approval_unrecorded")
    history_file = "%s.yml" % approval_id
    path = os.path.join(root or ROOT, *KERNEL_HISTORY_REL.split("/"), history_file)
    if not os.path.isfile(path) or os.path.islink(path):
        raise _ProvenanceUnknown("history_absent", historyFile=history_file)
    try:
        import yaml
        # ONE raw read; the handle is closed here, before decoding and before parsing. `raw` is the
        # snapshot: it is hashed as it is (line endings included) and it is what is parsed. Decoding
        # is strict UTF-8, so invalid bytes are UNKNOWN exactly as the text-mode read made them.
        with io.open(path, "rb") as handle:
            raw = handle.read()
        loaded = yaml.safe_load(raw.decode("utf-8"))
    except Exception:                                          # noqa: BLE001 - unknown, never repaired
        raise _ProvenanceUnknown("history_unreadable", historyFile=history_file,
                                 why="the history is not parseable")
    if not isinstance(loaded, dict) or loaded.get("schema_type") != KERNEL_HISTORY_SCHEMA \
            or str(loaded.get("ledger_version") or "") != KERNEL_HISTORY_VERSION \
            or str(loaded.get("approval_id") or "") != approval_id:
        raise _ProvenanceUnknown("history_unreadable", historyFile=history_file,
                                 why="not this approval's history at the schema and version the "
                                     "kernel writes")
    events = loaded.get("events")
    if not isinstance(events, list) or not events:
        raise _ProvenanceUnknown("history_unreadable", historyFile=history_file,
                                 why="the history records no events")
    for index, event in enumerate(events, start=1):
        if not isinstance(event, dict) or event.get("seq") != index \
                or not HEX64_RX.match(str(event.get("chain_sha256") or "")):
            raise _ProvenanceUnknown("history_unreadable", historyFile=history_file,
                                     why="event %d is not an intact link of the sequence" % index)
    if loaded.get("chain_head") not in (None, events[-1].get("chain_sha256")):
        raise _ProvenanceUnknown("history_unreadable", historyFile=history_file,
                                 why="the chain head does not name the last event")
    # The digest of the bytes the events above were parsed from -- never a second read of the path,
    # which could see a newer history than the one parsed.
    return events, {"historyFile": history_file, "historySha256": sha256_bytes(raw),
                    "historyEventCount": len(events)}


def _kernel_history_snapshot(record, root):
    """What the kernel's attempt history looked like BEFORE this render's kernel call: its event
    count and its chain head (the last event's chain digest), read structurally under the job lock
    (R6). Read only; never written.

    This observation identifies nothing by itself. What identifies this render is that EXACTLY ONE
    rerender attempt was appended after it, which only the post-kernel read can establish
    (`_render_provenance`). A history that cannot be observed here is recorded as unobserved with the
    reason, and the render then settles as UNKNOWN provenance rather than guessing."""
    try:
        events, detail = _kernel_history_events(record, root)
    except _ProvenanceUnknown as unknown:
        return {"observed": False, "reason": unknown.reason,
                "historyFile": (unknown.detail or {}).get("historyFile")}
    return {"observed": True,
            "historyFile": detail.get("historyFile"),
            "historySha256": detail.get("historySha256"),
            "historyEventCount": len(events),
            "historyChainHead": events[-1].get("chain_sha256"),
            "observedAt": _now().isoformat().replace("+00:00", "Z")}


def _render_target_observations(course_root, reported_output):
    """What the target holds NOW: the receipt and the render evidence inside the draft tree.

    These are mutable files read after the kernel finished. R4 decided the attribution from them;
    R5 reports them as observations beside an attribution that rests on the kernel's history and
    its in-process result. They never decide it."""
    base = str(course_root)
    receipt_path = os.path.join(base, *KERNEL_RECEIPT_REL.split("/"))
    evidence_path = os.path.join(base, *KERNEL_RENDER_EVIDENCE_REL.split("/"))
    receipt_now = file_digest(receipt_path) if os.path.isfile(receipt_path) else None
    evidence_now = file_digest(evidence_path) if os.path.isfile(evidence_path) else None
    evidence_output = None
    if evidence_now is not None:
        try:
            import yaml
            with io.open(evidence_path, encoding="utf-8") as handle:
                loaded = yaml.safe_load(handle) or {}
            if isinstance(loaded, dict) and HEX64_RX.match(str(loaded.get("output_digest") or "")):
                evidence_output = loaded.get("output_digest")
        except Exception:                                      # noqa: BLE001 - an observation only
            evidence_output = None
    return {"targetReceiptSha256": receipt_now,
            "targetReceiptMatchesRenderedProduction": None,
            "targetEvidenceSha256": evidence_now,
            "targetEvidenceOutputDigest": evidence_output,
            "targetEvidenceMatchesHistory": None,
            "outputDigestMatchesEvidence": bool(reported_output) and evidence_output == reported_output}


def _render_provenance(record, course_root, result, root=None, started=None):
    """WHICH PRODUCTION THE KERNEL ACTUALLY RENDERED, established by a corroborated binding (R5),
    with THIS RENDER identified by bracketing rather than by output equality (R6).

    R4 attributed a render by re-reading two mutable files inside the target after the kernel
    returned -- the production receipt, digest-matched to a recorded production, and the render
    evidence, compared to the kernel's reported output digest -- and called the version verified
    when both independent checks passed. Nothing tied the receipt to the evidence, or either to
    this render: with version 1's receipt put back at the target after the kernel had rendered
    version 2, both checks still passed and version 1 was reported as verified. The kernel's
    refusal of a drifted source at render START authenticates nothing that is read AFTER it
    finishes.

    R5 then took "this render" to be the history's LAST event whenever that event was a
    `rerendered` terminal carrying the output digest the kernel returned in-process. That equality
    does not identify this call: a later rerender of the same source promotes the same digest, and
    a different production can render to identical output, so the last matching event can belong
    to another operation -- whose run and event identity R5 then reported as this call's, and whose
    preceding production it bound this call to. Codex's review of R5 found this.

    The binding rests on the kernel's own evidence, in five links that must ALL hold:
      1. the kernel's IN-PROCESS render result (returned on stdout for this call; not a file)
         carries the output digest it promoted;
      2. THIS RENDER IS IDENTIFIED BY BRACKETING. The kernel's append-only attempt history for this
         job's approval was observed under the job lock BEFORE the kernel was started
         (`started["historyAtStart"]`: its event count N and its chain head). It must now be a
         strict extension of that observed prefix (event N still carries the observed chain head),
         and the events appended since must hold EXACTLY ONE rerender attempt. This call's
         successful kernel run is known to have appended exactly one such attempt after the
         observation -- the kernel appends `attempt_started(mode=rerender)` before it renders and
         returns only after its terminal is recorded -- so when exactly one is there it is this
         call's, whatever its output digest. Nothing about the digest identifies it. Two or more
         cannot be told apart, and the bridge names none of them: `render_event_ambiguous`. None at
         all is `render_event_unbound`;
      3. that attempt closes with a single `rerendered` terminal carrying the in-process output
         digest (corroboration, checked only after the attempt is identified), and that terminal is
         the LAST event of the history, so this render is the last lifecycle act the kernel recorded
         and nothing landed after it. Otherwise `render_event_unbound`, with the soundly identified
         attempt named in the detail as an observation and no version attributed;
      4. the `produced` event immediately preceding that attempt is the production the kernel
         verified the target against under its approval lock before rendering (it refuses unless
         the receipt hashes to its latest produced event), and that event carries the receipt AND
         source digests of what was rendered;
      5. EXACTLY ONE settled production of this job recorded both of those digests, from the
         kernel's own production envelope at settlement. Zero is a production this job never
         settled; more than one is ambiguity; neither is resolved by picking a row.
    When every link holds the version is VERIFIED and the binding is reported with it, including
    the bracket that identified this render. When any link fails the provenance is UNKNOWN with the
    closed reason naming the failed link, the preview is attributed to no version, and no claim is
    made about what the target holds. The receipt and evidence the target holds NOW are reported
    separately as observations; a verified attribution whose observations disagree is reported as
    verified AND target-inconsistent, never re-attributed.
    """
    reported_output = _render_projection(result, course_root).get("outputDigest")
    observations = _render_target_observations(course_root, reported_output)
    marker = started if isinstance(started, dict) else record.get("render")
    snapshot = (marker or {}).get("historyAtStart") if isinstance(marker, dict) else None
    snapshot = snapshot if isinstance(snapshot, dict) else {}
    binding = None
    matched_version = None
    reason = None
    detail = {}
    terminal = None
    try:
        if reported_output is None:
            raise _ProvenanceUnknown("render_output_unreported")
        events, history_detail = _kernel_history_events(record, root)
        detail.update(history_detail)
        # LINK 2: THIS RENDER, BY BRACKETING. The observation made before the kernel ran bounds the
        # candidates; the count of rerender attempts appended since decides whether one of them can
        # be named as this call's. Output equality plays no part in this step.
        count_at_start = snapshot.get("historyEventCount")
        head_at_start = snapshot.get("historyChainHead")
        if snapshot.get("observed") is not True or not isinstance(count_at_start, int) \
                or count_at_start < 1 or not HEX64_RX.match(str(head_at_start or "")):
            raise _ProvenanceUnknown("render_event_unbound",
                                     why="the kernel's history was not observed before the kernel ran, "
                                         "so no rerender attempt can be told to be this render's",
                                     historyObservedAtStart=False,
                                     historyUnobservedReason=_safe_label(snapshot.get("reason"), 64))
        detail.update({"historyEventCountAtStart": count_at_start,
                       "historyChainHeadAtStart": head_at_start,
                       "historyEventCountAtSettlement": len(events)})
        if len(events) < count_at_start \
                or events[count_at_start - 1].get("chain_sha256") != head_at_start:
            raise _ProvenanceUnknown("history_unreadable", historyFile=detail.get("historyFile"),
                                     why="the history observed before the kernel ran is not a prefix of "
                                         "the history now, so it was rewritten rather than appended to")
        appended = events[count_at_start:]
        new_attempts = [event for event in appended
                        if event.get("event") == KERNEL_EVENT_ATTEMPT
                        and event.get("mode") == KERNEL_MODE_RERENDER]
        detail["rerenderAttemptsAfterStart"] = len(new_attempts)
        last = events[-1]
        if not new_attempts:
            raise _ProvenanceUnknown("render_event_unbound",
                                     why="no rerender attempt began after this render started",
                                     lastEvent=_safe_label(last.get("event"), 64),
                                     lastEventSeq=last.get("seq"))
        if len(new_attempts) > 1:
            # Reported as OBSERVATIONS of what the kernel recorded after this render started, never
            # as candidates for attribution: which of them is this render is exactly what cannot be
            # told, so none is named as this call's.
            raise _ProvenanceUnknown(
                "render_event_ambiguous",
                rerenderAttemptSeqsAfterStart=[event.get("seq") for event in new_attempts][:16],
                rerenderRunIdsAfterStart=[_safe_label(event.get("run_id"), 128)
                                          for event in new_attempts][:16],
                lastEvent=_safe_label(last.get("event"), 64), lastEventSeq=last.get("seq"))
        attempt = new_attempts[0]
        run_id = attempt.get("run_id")
        run_terminals = [event for event in events
                         if event.get("run_id") == run_id and event.get("event") in KERNEL_EVENT_TERMINALS]
        if not isinstance(attempt.get("seq"), int) or len(run_terminals) != 1 \
                or run_terminals[0].get("event") != KERNEL_EVENT_RERENDERED:
            raise _ProvenanceUnknown("render_event_unbound",
                                     why="the one rerender attempt that began after this render started "
                                         "does not close with a single rerendered terminal",
                                     identifiedRenderAttemptSeq=attempt.get("seq"),
                                     identifiedRenderRunId=_safe_label(run_id, 128),
                                     lastEvent=_safe_label(last.get("event"), 64),
                                     lastEventSeq=last.get("seq"))
        terminal = run_terminals[0]
        # LINK 3: corroboration by the in-process digest, and nothing after this render.
        if terminal.get("output_digest") != reported_output:
            raise _ProvenanceUnknown("render_event_unbound",
                                     why="this render's own rerendered terminal does not carry the output "
                                         "digest the kernel returned in-process",
                                     identifiedRenderEventSeq=terminal.get("seq"),
                                     identifiedRenderRunId=_safe_label(run_id, 128),
                                     identifiedRenderOutputDigest=(
                                         terminal.get("output_digest")
                                         if HEX64_RX.match(str(terminal.get("output_digest") or "")) else None))
        if terminal.get("seq") != last.get("seq"):
            raise _ProvenanceUnknown("render_event_unbound",
                                     why="the history continued after this render's terminal",
                                     identifiedRenderEventSeq=terminal.get("seq"),
                                     identifiedRenderRunId=_safe_label(run_id, 128),
                                     laterEventCount=len(events) - int(terminal.get("seq") or 0),
                                     lastEvent=_safe_label(last.get("event"), 64),
                                     lastEventSeq=last.get("seq"))
        # LINK 4: the production the kernel verified the target against before this render.
        produced = next((event for event in reversed(events[:attempt["seq"] - 1])
                         if event.get("event") == KERNEL_EVENT_PRODUCED), None)
        if produced is None:
            raise _ProvenanceUnknown("production_event_absent", renderEventSeq=terminal.get("seq"))
        receipt = produced.get("receipt_sha256")
        source = produced.get("source_digest")
        if not HEX64_RX.match(str(receipt or "")) or not HEX64_RX.match(str(source or "")):
            raise _ProvenanceUnknown("production_event_absent", productionEventSeq=produced.get("seq"),
                                     why="the produced event carries no receipt and source digests")
        # LINK 5: exactly one settled production of this job recorded both digests.
        rows = [row for row in (record.get("producedVersions") or [])
                if isinstance(row, dict) and row.get("receiptSha256") == receipt
                and row.get("sourceDigest") == source]
        if not rows:
            raise _ProvenanceUnknown("production_unrecorded", productionEventSeq=produced.get("seq"),
                                     productionReceiptSha256=receipt, productionSourceDigest=source)
        if len(rows) > 1:
            raise _ProvenanceUnknown("production_ambiguous", productionEventSeq=produced.get("seq"),
                                     productionReceiptSha256=receipt, productionSourceDigest=source,
                                     matchingVersions=[int(row.get("version") or 0) for row in rows][:16])
        row = rows[0]
        matched_version = int(row.get("version") or 0)
        binding = {
            "kernelResultOutputDigest": reported_output,
            "historyFile": detail.get("historyFile"),
            "historySha256": detail.get("historySha256"),
            # R6: THE BRACKET THAT IDENTIFIED THIS RENDER, stated with the binding: the history
            # observed before the kernel ran, and the one rerender attempt appended since.
            "historyEventCountAtStart": count_at_start,
            "historyChainHeadAtStart": head_at_start,
            "historyEventCountAtSettlement": len(events),
            "rerenderAttemptsAfterStart": 1,
            "renderEventSeq": terminal.get("seq"),
            "renderAttemptSeq": attempt.get("seq"),
            "renderRunId": _safe_label(run_id, 128),
            "productionEventSeq": produced.get("seq"),
            "productionRunId": _safe_label(produced.get("run_id"), 128),
            "productionMode": _safe_label(produced.get("mode"), 32),
            "productionRevisionSeq": (produced.get("revision_seq")
                                      if isinstance(produced.get("revision_seq"), int) else None),
            "productionReceiptSha256": receipt,
            "productionSourceDigest": source,
            "recordedVersion": matched_version,
            "recordedStep": _safe_label(row.get("step"), 16),
            "recordedSettlementId": _safe_label(row.get("settlementId"), 64),
        }
    except _ProvenanceUnknown as unknown:
        reason = unknown.reason
        detail.update(unknown.detail)
    verified = binding is not None
    target_consistent = None
    if verified:
        observations["targetReceiptMatchesRenderedProduction"] = (
            observations["targetReceiptSha256"] == binding["productionReceiptSha256"])
        observations["targetEvidenceMatchesHistory"] = (
            observations["targetEvidenceSha256"] is not None
            and observations["targetEvidenceSha256"] == (terminal or {}).get("evidence_sha256"))
        target_consistent = bool(observations["targetReceiptMatchesRenderedProduction"]
                                 and observations["targetEvidenceMatchesHistory"]
                                 and observations["outputDigestMatchesEvidence"])
    return {"verified": verified, "reason": reason, "detail": detail,
            "matchedProducedVersion": matched_version,
            "binding": binding,
            "observations": observations,
            "targetConsistent": target_consistent,
            # The flat fields the R4 consumer shape reads, with their R5 meaning: the receipt is the
            # one of the production this render was BOUND to, or null when nothing was bound.
            "receiptSha256": binding["productionReceiptSha256"] if verified else None,
            "evidenceSha256": observations["targetEvidenceSha256"],
            "outputDigest": reported_output,
            "outputDigestMatchesEvidence": observations["outputDigestMatchesEvidence"]}


def _render_note(provenance, rendered_version, produced_now, matches_current):
    """The bounded human-facing sentence for a render, stating exactly what supports it."""
    binding = provenance.get("binding") or {}
    basis = ("Basis: after this render began, the kernel's own attempt history (%s events at start) "
             "grew by exactly one rerender attempt, and it ends with that attempt's terminal, this "
             "render (event %s); immediately before it the history records the production the kernel "
             "verified the target against (event %s); that production's receipt and source digests "
             "are the ones this job settled as version %s, and the kernel's in-process result carries "
             "the same output digest."
             % (binding.get("historyEventCountAtStart"), binding.get("renderEventSeq"),
                binding.get("productionEventSeq"), binding.get("recordedVersion")))
    if provenance.get("targetConsistent") is True:
        target = " The receipt and render evidence the target holds agree with that binding."
    elif provenance.get("verified"):
        target = (" The receipt or render evidence the target holds NOW does not agree with that "
                  "binding: the target changed after this render, which the render did not do. "
                  "Reconcile before relying on the target.")
    else:
        target = ""
    if provenance.get("verified") and matches_current:
        return ("A local preview only. Nothing was published, deployed, or released. Verified as "
                "rendered from produced version %d. %s%s" % (rendered_version, basis, target))
    if provenance.get("verified"):
        return ("A local preview only, and it is STALE: verified as rendered from produced version "
                "%d, and the job now holds version %s, so this preview is of the earlier one. %s%s"
                % (rendered_version, produced_now, basis, target))
    reason = provenance.get("reason") or "unknown"
    return ("A local preview only, and its provenance is UNKNOWN (%s): %s. It is attributed to no "
            "draft version; no claim is made about which version it shows or about what the target "
            "holds. The preview was produced and is kept; reconcile the job before relying on it."
            % (reason, RENDER_PROVENANCE_REASON_TEXT.get(
                reason, "the binding between this render and a settled production could not be "
                        "established")))


def op_produce(request, auth, root=None):
    return _production_step(request, auth, root, "produce", "draft-produce")


def op_revise(request, auth, root=None):
    return _production_step(request, auth, root, "revise", "draft-revise")


def op_render(request, auth, root=None):
    params = _require_object(request, "params")
    _closed_keys(params, ("inputRoot", "courseRoot", "approvalFile"), "params")
    input_root = _contained_root(_require_str(params, "inputRoot", "params"),
                                 "params.inputRoot", auth)
    course_root = _contained_root(_require_str(params, "courseRoot", "params"),
                                  "params.courseRoot", auth)
    approval_file = _require_str(params, "approvalFile", "params", SAFE_NAME_RX, 128)

    job_id, course_id = _job_identity(request)

    # THREE PHASES, THE SAME DISCIPLINE PRODUCTION USES.
    #
    # R2 read the whole job record, ran the kernel render (which takes as long as Quarto takes),
    # and then saved THAT COPY back. Anything the job gained meanwhile -- a reservation and its
    # charge, a re-affirmed decision, a newer source scope, a newer settlement, a newer produced
    # version and its receipt -- was silently replaced by the pre-render state. A render is not a
    # generation and settles almost nothing, which is exactly why holding a whole-record copy
    # across it was so costly: everything it wrote back was somebody else's.
    #
    # PHASE 1, HELD: validate against current state and start this render transaction.
    with job_lock(job_id, root, purpose="render.start"):
        record = load_job(job_id, course_id, root, auth=auth)
        if record.get("approvalRef") != approval_file:
            raise BridgeRefusal("scope_drift",
                                "the named approval is not this job's recorded approval")
        # The rendered course root must be THIS job's confined target, not merely some contained
        # path.
        confined_target = _contained_destination(record.get("targetRoot") or "",
                                                 "the job's target root", auth, root)
        if _normalized(_canonical_destination(course_root, "params.courseRoot")) \
                != _normalized(confined_target):
            raise BridgeRefusal("path_rejected",
                                "params.courseRoot is not the target this job's plan declared")
        render_txn = {
            "renderId": sha256_text("%s|render|%s" % (job_id, _now().isoformat()))[:32],
            "seq": int(record.get("renderSeq") or 0) + 1,
            # The produced version this render was STARTED against. A render that finishes after a
            # newer production cannot claim to be a preview of the newer one.
            "producedVersionAtStart": record.get("producedVersion"),
            "producedManifestAtStart": record.get("producedManifest"),
            "startedAt": _now().isoformat().replace("+00:00", "Z"),
            # R6: what the kernel's own attempt history looks like BEFORE the kernel is started --
            # its event count and chain head, read structurally under this job lock. The
            # post-kernel provenance step identifies this render as the ONE rerender attempt the
            # history gained after this observation, never as the last event whose output digest
            # happens to match. Recorded here so the settled record states what was observed.
            "historyAtStart": _kernel_history_snapshot(record, root),
        }
        record["renderSeq"] = render_txn["seq"]
        record["render"] = dict(render_txn, state="started")
        _note(record, "render_started", renderId=render_txn["renderId"], renderSeq=render_txn["seq"],
              producedVersion=render_txn["producedVersionAtStart"])
        save_job(record, root)

    # PHASE 2, NOT HELD: the kernel renders, for as long as it takes. A kernel that returns no result
    # ends this render in kernel_failure's terminal state with its reason, while no newer render has
    # started, and the refusal is raised unchanged (CURR-HARNESS-V1-AUDIT-FIX-001: until 2026-12-12 a
    # refused, overrun or unstartable render left the job's render `started` for good).
    try:
        completed = run_kernel(["draft-render", "--course-root", course_root, "--input-root", input_root,
                                "--approval", approval_file, "--json"], root)
        result = _kernel_json(completed, "render")
    except BridgeRefusal as refusal:
        with job_lock(job_id, root, purpose="render.failed",
                      timeout=jobstate.SETTLEMENT_LOCK_TIMEOUT_SECONDS):
            current = load_job(job_id, course_id, root, auth=auth)
            state, failure = kernel_failure(refusal)
            if int(current.get("renderSeq") or 0) == render_txn["seq"]:
                current["render"] = dict(render_txn, state=state, failure=failure,
                                         settledAt=_now().isoformat().replace("+00:00", "Z"))
            _note(current, "render_%s" % state, renderId=render_txn["renderId"], renderSeq=render_txn["seq"],
                  reason=failure["reason"])
            save_job(current, root)
        raise

    # PHASE 3, HELD AGAIN: apply ONLY this render's own outcome to the record AS IT NOW STANDS.
    with job_lock(job_id, root, purpose="render.settle",
                  timeout=jobstate.SETTLEMENT_LOCK_TIMEOUT_SECONDS):
        current = load_job(job_id, course_id, root, auth=auth)
        newest = int(current.get("renderSeq") or 0)
        if newest > render_txn["seq"]:
            # A NEWER render of this job already STARTED: the render sequence is taken when a render
            # starts, so a higher sequence establishes that a later render began, not that it
            # settled. This earlier-started render is late; it is recorded and discarded rather than
            # applied over the newer state, and it never reaches provenance assessment. The
            # surviving later render's provenance rests on its own history observation (R7 wording;
            # the branch, refusal code and state transition are unchanged).
            _note(current, "render_settlement_superseded", renderId=render_txn["renderId"],
                  renderSeq=render_txn["seq"], newestSeq=newest)
            save_job(current, root)
            raise BridgeRefusal(
                "job_conflict",
                "a newer render of this job started while this one was running; the completed output "
                "is preserved and this render's result is not applied over the newer state",
                {"thisRender": render_txn["seq"], "newestRender": newest})
        produced_now = current.get("producedVersion")
        # PROVENANCE IS A CORROBORATED BINDING, OR IT IS UNKNOWN (R5).
        #
        # R3 answered "rendered from version N" with the value the record held before the kernel
        # started. R4 answered it from the receipt and evidence files the target held after the
        # kernel finished, each matched on its own, which a receipt put back from another version
        # defeats. R5 named the version through the kernel's own history, but took the LAST event
        # with a matching output digest to be this render, which a later render of the same source
        # defeats (R6). The version is now named only when the history observed before the kernel
        # ran gained EXACTLY ONE rerender attempt -- this call's, by count rather than by digest --
        # and that attempt binds to a production THIS job settled, uniquely; when it does not, the
        # provenance is UNKNOWN, named as such, and the preview is attributed to no version at all.
        # The observation made at start is still reported beside it, as the observation it is. See
        # _render_provenance.
        provenance = _render_provenance(current, course_root, result, root, started=render_txn)
        rendered_version = (provenance["matchedProducedVersion"] if provenance["verified"]
                            else None)
        matches_current = bool(provenance["verified"] and rendered_version == produced_now)
        observations = provenance.get("observations") or {}
        target_consistent = provenance.get("targetConsistent")
        current["render"] = dict(
            render_txn, state="settled",
            settledAt=_now().isoformat().replace("+00:00", "Z"),
            producedVersionAtSettlement=produced_now,
            renderedProducedVersion=rendered_version,
            provenanceVerified=provenance["verified"],
            provenanceReason=provenance["reason"],
            # R5: the receipt of the production this render was BOUND to (from the kernel's own
            # history), never whatever receipt the target happened to hold when the bridge looked.
            renderedReceiptSha256=provenance["receiptSha256"],
            provenanceBinding=provenance.get("binding"),
            # The target's state at settlement, kept apart from the attribution.
            targetReceiptSha256AtSettlement=observations.get("targetReceiptSha256"),
            renderEvidenceSha256=observations.get("targetEvidenceSha256"),
            targetConsistentAtSettlement=target_consistent,
            matchesCurrentProducedVersion=matches_current)
        # NOT TOUCHED, EVER: producedVersion, producedManifest, producedManifestSha256,
        # producedReceiptSha256, producedVersions, decision, permit, reservation,
        # generationsReserved, settlementSeq, bundleVersions. A render produces none of them, and
        # writing back a copy that carried them is the whole defect this replaces.
        _note(current, "render", renderId=render_txn["renderId"],
              producedVersionAtStart=render_txn["producedVersionAtStart"],
              producedVersionNow=produced_now,
              renderedProducedVersion=rendered_version,
              provenanceVerified=provenance["verified"],
              provenanceReason=provenance["reason"],
              targetConsistent=target_consistent,
              matchesCurrentProducedVersion=matches_current)
        save_job(current, root)
        note = _render_note(provenance, rendered_version, produced_now, matches_current)
        return {"step": "render", "jobState": current.get("state"),
                "renderId": render_txn["renderId"],
                "renderSeq": render_txn["seq"],
                # The version this preview was VERIFIED to be rendered from, or null when that
                # could not be established; the pre-kernel observation is beside it, named as such,
                # and the version the job NOW holds is a third, separate fact.
                "renderedProducedVersion": rendered_version,
                "producedVersionAtStart": render_txn["producedVersionAtStart"],
                "currentProducedVersion": produced_now,
                "matchesCurrentProducedVersion": matches_current,
                "renderProvenance": provenance,
                "render": _render_projection(result, course_root),
                "note": note}


def op_job_status(request, auth, root=None):
    """Report ONE job's own metadata. Launches nothing: no model, no render, no production."""
    params = _require_object(request, "params")
    _closed_keys(params, (), "params")
    job_id, course_id = _job_identity(request)
    record = load_job(job_id, course_id, root, auth=auth)
    permit = record.get("permit") if isinstance(record.get("permit"), dict) else None
    reconciliation = _reconcile(record, auth, root)
    return {
        "jobId": record["jobId"], "courseId": record["courseId"],
        "jobState": record.get("state"), "simulated": record.get("simulated", False),
        "planDigest": record.get("planDigest"), "summaryDigest": record.get("summaryDigest"),
        "approvalFile": record.get("approvalRef"), "approvalId": record.get("approvalId"),
        # The identities a host needs to REOPEN a draft and show a diff without guessing a path.
        "resolvedPlanFile": record.get("resolvedPlanFile"),
        "summaryFile": record.get("summaryFile"),
        "targetRoot": record.get("targetRoot"),
        "inputRoot": record.get("inputRoot"),
        "units": record.get("units") or [],
        "bundleVersions": [{"version": v.get("version"), "manifestSha256": v.get("manifestSha256"),
                            "manifestFile": v.get("manifestFile"),
                            "bundleRoot": v.get("bundleRoot"),
                            "pageDigests": v.get("pageDigests") or {},
                            "pageCount": v.get("pageCount"), "assetCount": v.get("assetCount")}
                           for v in (record.get("bundleVersions") or [])],
        "producedVersion": record.get("producedVersion"),
        "producedManifestFile": record.get("producedManifest"),
        # EVERY SUCCESSFUL PRODUCTION, IN ORDER.
        #
        # A restored host needs to know which versions were actually produced, not merely which
        # were staged, so that "the previous draft" is an identity rather than the entry that
        # happens to sit one before the last in the staged array. A job recorded before this
        # history existed answers with an empty list, and the host reports that it cannot
        # establish a previous produced version rather than guessing at one.
        "producedVersions": [{"version": row.get("version"), "step": row.get("step"),
                              "manifestFile": row.get("manifestFile"),
                              "manifestSha256": row.get("manifestSha256"),
                              "bundleRoot": row.get("bundleRoot"),
                              "receiptSha256": row.get("receiptSha256")}
                             for row in (record.get("producedVersions") or [])
                             if isinstance(row, dict)],
        # THE PRODUCED VERSION'S OWN PAGES, so a restored host reopens the draft that exists
        # rather than the newest bundle it happens to have staged. `dest` and `sha256` are also
        # what an in-scope revision needs in order to re-read and re-hash the exact prior draft
        # it is editing.
        "producedPages": [{"unitId": p.get("unitId"), "dest": p.get("dest"),
                           "sha256": p.get("sha256")}
                          for p in (_produced_entry(record) or {}).get("pages") or []],
        # THE PRODUCED VERSION'S OWN FIGURES, BY IDENTITY (R4). These are what a text revision must
        # carry forward unchanged, so they are reported with the digests that version staged and
        # the bounded labels the kernel screened. `null` means that version recorded no asset
        # identities at all (a record from before this repair): UNKNOWN, which a host must not read
        # as "no figures".
        "producedAssets": _produced_assets_projection(record),
        # The last render this job settled: its identity, the version it was VERIFIED to have
        # rendered from, and the observation it started against, named separately.
        "render": None if not isinstance(record.get("render"), dict) else {
            "renderId": record["render"].get("renderId"),
            "state": record["render"].get("state"),
            "producedVersionAtStart": record["render"].get("producedVersionAtStart"),
            "renderedProducedVersion": record["render"].get("renderedProducedVersion"),
            "provenanceVerified": record["render"].get("provenanceVerified"),
            "provenanceReason": record["render"].get("provenanceReason"),
            "renderedReceiptSha256": record["render"].get("renderedReceiptSha256"),
            # R5: the binding a verified attribution rests on, and the target observations made at
            # settlement, kept apart from it.
            "provenanceBinding": (record["render"].get("provenanceBinding")
                                  if isinstance(record["render"].get("provenanceBinding"), dict)
                                  else None),
            "targetReceiptSha256AtSettlement": record["render"].get("targetReceiptSha256AtSettlement"),
            "targetConsistentAtSettlement": record["render"].get("targetConsistentAtSettlement"),
            "matchesCurrentProducedVersion": record["render"].get("matchesCurrentProducedVersion")},
        "reconciliation": reconciliation,
        # THE AFFIRMATIVE DECISION, as an identity and a coverage verdict. Never the approval
        # record's contents, and never a machine path.
        "decision": None if not isinstance(record.get("decision"), dict) else {
            "scopeDigest": record["decision"].get("scopeDigest"),
            "approvalId": record["decision"].get("approvalId"),
            "approvedBy": record["decision"].get("approvedBy"),
            "simulated": bool(record["decision"].get("simulated")),
            "coversCurrentScope": (reconciliation or {}).get("decisionState") == "valid"},
        "permit": None if permit is None else {
            "permitId": permit.get("permitId"), "sourceCount": len(permit.get("sources") or []),
            "totalBytes": permit.get("totalBytes"), "route": permit.get("route"),
            "purpose": permit.get("purpose"), "expiresAt": permit.get("expiresAt"),
            "generationsUsed": permit.get("generationsUsed"),
            "generationAllowance": permit.get("generationAllowance"),
            "revoked": bool(permit.get("revoked")),
            # THE BOUND SET, by identity and by the caller's OWN relative path.
            #
            # A restored host has to know exactly which sources it may read for an in-scope
            # revision, and R1 returned none of them, so a reconciled job advertised a revision it
            # then refused for want of a source scope. These are identities and digests plus the
            # relative path the caller itself supplied when it bound them; no source text, no
            # absolute path, and nothing that reaches a webview projection.
            # IDENTITIES AND DIGESTS ONLY. The bound set's relative paths stay here: the host
            # supplied them and holds its own selection, and projecting them would put the
            # permit's internal source paths into an answer that a webview projection is built
            # from. A host that cannot match a bound sourceId to a selection it holds must refuse
            # the revision rather than guess at a path.
            "sources": [{"sourceId": e.get("sourceId"),
                         "class": e.get("class"), "bytes": e.get("bytes"),
                         "rawSha256": e.get("rawSha256"),
                         "deliveredSha256": e.get("deliveredSha256")}
                        for e in (permit.get("sources") or [])]},
        # THE SYLLABUS START (0.10.0): the front half's identities and counts, or null for a prepared-plan job. File
        # names only, never a path, a text, or a name.
        "syllabusStart": _syllabus_start_projection(record),
        "restorationLaunchedNothing": True,
    }


def _produced_entry(record):
    produced = record.get("producedVersion")
    if produced is None:
        return None
    return next((v for v in (record.get("bundleVersions") or [])
                 if int(v.get("version") or 0) == int(produced)), None)


def _produced_assets_projection(record):
    """The produced version's asset identities, or None when that version never recorded any."""
    entry = _produced_entry(record) or {}
    assets = entry.get("assets")
    if not isinstance(assets, list):
        return None
    out = []
    for asset in assets:
        if not isinstance(asset, dict):
            continue
        row = {"unitId": asset.get("unitId"), "dest": asset.get("dest"),
               "sha256": asset.get("sha256"), "altText": asset.get("altText"),
               "caption": asset.get("caption"), "purpose": asset.get("purpose")}
        if asset.get("decorative") is True:
            row["decorative"] = True
        out.append(row)
    return out


def _reconcile(record, auth, root=None):
    """Validate what this job's records actually still support, and say so honestly.

    A missing, damaged or inconsistent record produces a `refused` verdict naming what is absent.
    Nothing is rewritten, repaired, or invented, and no provider, render or production call is made
    from here: this operation reads."""
    missing = []
    input_root = record.get("inputRoot") or ""
    target_root = record.get("targetRoot") or ""

    def present(path):
        try:
            return bool(path) and os.path.isfile(path) and not os.path.islink(path)
        except OSError:                                        # pragma: no cover - filesystem fault
            return False

    if not input_root or not os.path.isdir(input_root):
        missing.append("input_root")
    else:
        for key in ("resolvedPlanFile", "summaryFile", "approvalRef"):
            name = record.get(key)
            if not name:
                missing.append(key)
            elif not present(os.path.join(input_root, name)):
                missing.append(key)
    try:
        if target_root:
            _contained_destination(target_root, "the job's target root", auth, root)
        else:
            missing.append("targetRoot")
    except BridgeRefusal:
        missing.append("targetRoot")

    versions = record.get("bundleVersions") or []
    resolvable = []
    for entry in versions:
        bundle_root = entry.get("bundleRoot")
        manifest = entry.get("manifestFile")
        ok = bool(bundle_root) and bool(manifest) and bool(input_root)
        if ok:
            manifest_path = os.path.join(input_root, manifest)
            ok = (present(manifest_path)
                  and file_digest(manifest_path) == entry.get("manifestSha256")
                  and os.path.isdir(os.path.join(input_root, *bundle_root.split("/"))))
        resolvable.append({"version": entry.get("version"), "resolvable": bool(ok)})
    if any(not row["resolvable"] for row in resolvable):
        missing.append("bundleVersions")

    permit = record.get("permit") if isinstance(record.get("permit"), dict) else None
    permit_state = "absent"
    if permit is not None:
        try:
            verify_permit(record, auth, root)
            permit_state = "valid"
        except BridgeRefusal as refusal:
            permit_state = refusal.code

    # THE AFFIRMATIVE DECISION, checked against the scope that NOW stands and the evidence that is
    # actually on disk. A job whose plan or approval record has been rewritten is not retryable,
    # however intact its bundles look.
    decision_state = "absent"
    if isinstance(record.get("decision"), dict):
        try:
            verify_decision_covers_current_scope(record)
            decision_state = "valid"
        except BridgeRefusal as refusal:
            decision_state = refusal.code
            if refusal.code == "scope_drift":
                missing.append("evidence")

    # THE PRODUCED ARTIFACTS THEMSELVES.
    #
    # R1 answered `draftResolvable` from the retained bundle DIRECTORY and its manifest — the
    # staged input, not the produced output. Every produced page could be deleted and the job
    # still read as a draft ready to open. What is checked here is the file the kernel actually
    # produced, at the destination the produced version's own manifest declared, against that
    # entry's own digest.
    produced = record.get("producedVersion")
    produced_entry = next((v for v in versions
                           if int(v.get("version") or 0) == int(produced or 0)), None)
    produced_pages, produced_missing, produced_changed = [], [], []
    for page in ((produced_entry or {}).get("pages") or []):
        dest = str(page.get("dest") or "")
        row = {"unitId": page.get("unitId"), "dest": dest, "sha256": page.get("sha256"),
               "present": False, "matches": False}
        if target_root and dest and SAFE_REL_RX.match(dest):
            try:
                path = _join_checked(target_root, dest, "a produced page")
            except BridgeRefusal:
                path = None
            if path is not None and present(path):
                row["present"] = True
                row["matches"] = file_digest(path) == page.get("sha256")
        if not row["present"]:
            produced_missing.append(row["unitId"])
        elif not row["matches"]:
            produced_changed.append(row["unitId"])
        produced_pages.append(row)

    # A produced version whose own manifest predates this repair carries no per-page destinations.
    # That is UNKNOWN, not verified, and it is reported as unknown rather than assumed good.
    produced_pages_known = bool(produced_entry) and bool((produced_entry or {}).get("pages"))
    produced_verified = (produced_pages_known and not produced_missing and not produced_changed)
    if produced is not None and (produced_missing or produced_changed):
        missing.append("producedPages")

    # THE PRODUCED VERSION'S REQUIRED FIGURES (R4), checked the same way its pages are.
    #
    # R3 verified the produced pages and nothing else, so a draft whose figures had been removed
    # or replaced at the target still read as resolvable and still advertised a revision that
    # would have carried nothing forward. Each recorded asset must be present at the destination
    # its version's manifest declared and still hash to what that version staged. A version that
    # recorded figures but no identities for them is UNKNOWN: its draft may still open, and its
    # revision context is reported as unavailable rather than assumed complete.
    recorded_assets = (produced_entry or {}).get("assets")
    produced_assets_known = bool(produced_entry) and isinstance(recorded_assets, list)
    assets_missing, assets_changed = [], []
    for asset in (recorded_assets or []) if produced_assets_known else []:
        dest = str((asset or {}).get("dest") or "")
        present_asset, matches_asset = False, False
        if target_root and dest and SAFE_REL_RX.match(dest):
            try:
                path = _join_checked(target_root, dest, "a produced asset")
            except BridgeRefusal:
                path = None
            if path is not None and present(path):
                present_asset = True
                matches_asset = file_digest(path) == (asset or {}).get("sha256")
        if not present_asset:
            assets_missing.append(dest)
        elif not matches_asset:
            assets_changed.append(dest)
    assets_verified = produced_assets_known and not assets_missing and not assets_changed
    assets_unverifiable = (bool(produced_entry) and not produced_assets_known
                           and int((produced_entry or {}).get("assetCount") or 0) > 0)
    if produced is not None and (assets_missing or assets_changed):
        missing.append("producedAssets")

    bundle_resolvable = any(row["version"] == produced and row["resolvable"]
                            for row in resolvable)
    draft_resolvable = (bool(produced) and bundle_resolvable and produced_verified
                        and not assets_missing and not assets_changed)
    latest_staged = max((int(v.get("version") or 0) for v in versions), default=None)

    # THE PREVIOUS SUCCESSFUL PRODUCTION, AS AN IDENTITY.
    #
    # `bundleVersions` is the staged history and includes versions nothing was produced from.
    # "Compare with previous" means the previous PRODUCED draft, so it is resolved from the
    # production history, and when that history cannot establish one the answer is `None` and the
    # host reports the limitation instead of stepping back one staged entry and calling it a draft.
    history = [row for row in (record.get("producedVersions") or []) if isinstance(row, dict)]
    produced_history = sorted({int(row.get("version") or 0) for row in history if row.get("version")})
    previous_produced = None
    if produced is not None:
        earlier = [v for v in produced_history if v < int(produced)]
        previous_produced = earlier[-1] if earlier else None
    previous_resolvable = bool(previous_produced) and any(
        row["version"] == previous_produced and row["resolvable"] for row in resolvable)
    # A COMPARISON NEEDS BOTH SIDES. It is a separate verdict from the draft's own readiness:
    # a first draft is perfectly ready to open and has nothing to compare against.
    comparison_available = bool(draft_resolvable and previous_produced and previous_resolvable)

    # THE REVISION CONTEXT: the produced pages AND FIGURES an in-scope revision has to be given in
    # order to edit rather than redraft. It is exactly the produced version's own verified
    # artifacts, so it is available only when they are - and a version whose figures cannot be
    # verified has no complete context to give, however intact its pages look.
    revision_context_available = bool(draft_resolvable and assets_verified)
    # WHETHER A REVISION IS ACTUALLY PERMITTED RIGHT NOW.
    #
    # `permitId` being present says nothing: a permit can be expired, revoked or exhausted, and a
    # decision can have stopped covering the scope that stands. This is the complete verdict, and
    # it is what the host must advertise rather than the presence of an identity.
    revision_available = bool(permit_state == "valid" and decision_state == "valid"
                              and not missing and revision_context_available)
    revision_unavailable_because = None
    if not revision_available:
        reasons = []
        if permit_state != "valid":
            reasons.append("permit:%s" % permit_state)
        if decision_state != "valid":
            reasons.append("decision:%s" % decision_state)
        if not revision_context_available:
            if draft_resolvable and (assets_unverifiable or not assets_verified):
                reasons.append("prior_assets_unverified")
            else:
                reasons.append("prior_draft_unverified")
        for name in sorted(set(missing)):
            reasons.append("missing:%s" % name)
        revision_unavailable_because = sorted(set(reasons))
    return {
        "verdict": "recoverable" if not missing else "refused",
        "missing": sorted(set(missing)),
        "permitState": permit_state,
        "decisionState": decision_state,
        "retryableUnderStandingPermit": (permit_state == "valid" and decision_state == "valid"
                                         and not missing),
        "bundleVersions": resolvable,
        # The produced version, and the newest merely STAGED one, are separate facts. A newer
        # staged version is not a draft: nothing was produced from it.
        "producedVersion": produced,
        "latestStagedVersion": latest_staged,
        "producedArtifacts": {
            "known": produced_pages_known,
            "verified": produced_verified,
            "missing": sorted(set(produced_missing)),
            "changed": sorted(set(produced_changed)),
            # The required figures, verified separately from the pages (R4). `assetsKnown` false
            # with a non-zero asset count means the version predates asset identities.
            "assetsKnown": produced_assets_known,
            "assetsVerified": assets_verified,
            "assetsMissing": sorted(set(assets_missing)),
            "assetsChanged": sorted(set(assets_changed)),
        },
        "draftResolvable": draft_resolvable,
        # The previous SUCCESSFUL production, and whether its retained bundle still resolves.
        "previousProducedVersion": previous_produced,
        "previousProducedResolvable": previous_resolvable,
        "comparisonAvailable": comparison_available,
        "revisionContextAvailable": revision_context_available,
        # The complete verdict a host must advertise a revision from.
        "revisionAvailable": revision_available,
        "revisionUnavailableBecause": revision_unavailable_because,
        "note": ("Reconciliation reads and reports. It rewrites no history, repairs no record, and "
                 "starts no provider, render or production call. `draftResolvable` means the "
                 "produced version's own pages are present at their declared destinations and "
                 "still hash to what that version staged. `revisionAvailable` is the complete "
                 "verdict -- expiry, revocation, allowance, decision coverage, source "
                 "recoverability and the prior draft's own artifacts -- not the presence of a "
                 "permit identity."),
    }


# =====================================================================================================
# THE SYLLABUS START (CURR-STUDIO-SYLLABUS-START-V01-001): from the syllabus file to the plan request
# =====================================================================================================
# Six operations of ONE job, in this order: prepare_syllabus, record_reading_consent, reserve_reading,
# record_reading, record_answers and request_plan; resolve_plan then resolves exactly that plan on the same job.
# EVERY REFUSAL HERE IS CONTENT-FREE: no syllabus text, no carrier text and no path in any message or detail,
# only fixed words, closed codes, counts and the bridge's own entry ids. The Studio sends the reading to the
# model. Nothing here calls a model, builds a prompt or parses a model reply: the reading arrives as a carrier
# in a closed grammar, and it is DATA, checked as data, which selects no operation and authorizes nothing.
# Its strings, and the instructor's answers' strings, pass the syllabus text's screens (addendum 01): screen_string.
# Addendum 02 adds Unicode category Cs to them: a lone surrogate, which only a JSON escape can carry.
CARRIER_KEYS = ("schema", "facts", "interpretations", "proposals", "questions")
CARRIER_SECTIONS = ("facts", "interpretations", "proposals", "questions")
CARRIER_ENTRY_KEYS = {"facts": (("field", "value", "quotes"), ()),
                      "interpretations": (("field", "value", "basis", "mode"), ()),
                      "proposals": (("field", "value", "words", "basis"), ("answers",)),
                      "questions": (("question", "triage", "concerns"), ())}
CARRIER_LIMITS = {"facts": MAX_CARRIER_FACTS, "interpretations": MAX_CARRIER_INTERPRETATIONS,
                  "proposals": MAX_CARRIER_PROPOSALS, "questions": MAX_CARRIER_QUESTIONS}
CARRIER_BASIS_RX = re.compile(r"^(fact|interpretation):([1-9][0-9]{0,2})$")
CARRIER_ANSWERS_RX = re.compile(r"^question:([1-9][0-9]{0,1})$")
CARRIER_MAX_DEPTH = 8
# The carrier's own finding codes, beside the offering record's (contract:course_offering_interpretation).
# CARRIER_CHARACTER (addendum 01): a string of the carrier, at any depth or as a key, fails the syllabus text's screens.
CARRIER_FINDING_CODES = ("CARRIER_SHAPE", "CARRIER_LIMIT", "CARRIER_REFERENCE", "CARRIER_CONFIGURATION",
                         "CARRIER_CHARACTER")
CONFIGURATION_FIELD = "course_draft.starting_configuration"
ENTRY_ID_FORMS = {"facts": "F-%03d", "interpretations": "I-%03d", "proposals": "P-%03d", "questions": "Q-%03d"}


def _syllabus_start(record):
    block = record.get("syllabusStart") if isinstance(record, dict) else None
    return block if isinstance(block, dict) else None


def _job_person(record):
    """The ONE person of a syllabus-start job: the name its reading consent was given in (stripped), or None for a
    prepared-plan job and for a syllabus-start job no consent has been given on yet."""
    person = (_syllabus_start(record) or {}).get("person")
    return person if isinstance(person, str) and person else None


def _require_same_input_root(record, input_root, where):
    if _normalized(record.get("inputRoot") or "") != _normalized(input_root):
        raise BridgeRefusal("scope_drift", "this request names a different input root than the job's",
                            {"where": where})


def require_requested_plan(record, plan_file, input_root):
    """A SYLLABUS-START JOB RESOLVES EXACTLY THE PLAN IT REQUESTED, from its own input root, and only once it has
    requested one. A prepared-plan job is unchanged."""
    block = _syllabus_start(record)
    if block is None:
        return
    state = record.get("state")
    if state in FRONT_HALF_STATES and state != "plan_requested":
        raise BridgeRefusal("job_conflict", "this syllabus-start job has not requested its plan yet; resolve_plan "
                            "follows request_plan", {"where": "resolve_plan", "jobState": str(state)})
    requested = block.get("planRequest") if isinstance(block.get("planRequest"), dict) else {}
    if plan_file is not None and plan_file != requested.get("planFile"):
        raise BridgeRefusal("scope_drift", "a syllabus-start job resolves exactly the plan it requested",
                            {"where": "resolve_plan"})
    _require_same_input_root(record, input_root, "resolve_plan")


def _syllabus_job(record, where):
    block = _syllabus_start(record)
    if block is None:
        raise BridgeRefusal("job_conflict", "this job was not started from a syllabus; a syllabus start begins a "
                            "new job", {"where": where, "jobState": str(record.get("state"))})
    return block


def _wrong_state(record, where):
    return BridgeRefusal("job_conflict", "this operation does not apply to the job in its current state",
                         {"where": where, "jobState": str(record.get("state"))})


def _yaml_bytes(document):
    """One record's bytes: YAML, keys in the order given, UTF-8, LF line endings. Deterministic."""
    import yaml
    return yaml.safe_dump(document, sort_keys=False, allow_unicode=True, width=4096,
                          default_flow_style=False).encode("utf-8")


def _write_once(path, data, where):
    """Write `data` to a NEW file, or recognize the identical bytes already there; other bytes refuse. The syllabus
    start's files are immutable and are named by digest or by attempt, so nothing is ever overwritten."""
    if os.path.lexists(path):
        if os.path.islink(path) or not os.path.isfile(path):
            raise BridgeRefusal("path_rejected", "a file this operation writes is not a regular file",
                                {"where": where})
        with io.open(path, "rb") as handle:
            if handle.read() == data:
                return False
        raise BridgeRefusal("job_conflict", "a file this operation writes already exists with other bytes, and the "
                            "syllabus start's files are immutable", {"where": where})
    handle = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY | getattr(os, "O_BINARY", 0))
    try:
        view = memoryview(data)
        while view:
            view = view[os.write(handle, view):]
    finally:
        os.close(handle)
    return True


def _other_bytes_stand(path, data):
    """Whether a regular file other than `data` already stands at `path` (what _write_once would refuse
    job_conflict). Anything that is not a regular file is left for _write_once to refuse as it always has."""
    if not os.path.isfile(path) or os.path.islink(path):
        return False
    with io.open(path, "rb") as handle:
        return handle.read() != data


def _input_file(input_root, name, where):
    """A file directly in the input root, by a bare name, confined after the join."""
    if not SAFE_NAME_RX.match(str(name or "")):
        raise BridgeRefusal("path_rejected", "a file name is not a bare name", {"where": where})
    return _join_checked(input_root, name, where)


def _job_area(input_root, job_id, parts, auth, root):
    """A folder in the job's own private area of the input root (`_bridge/jobs/<jobId>/...`), confined before it is
    made, so a redirected ancestor is refused before anything is written through it."""
    path = _contained_destination(os.path.join(input_root, "_bridge", "jobs", job_id, *parts),
                                  "the job's private area", auth, root)
    os.makedirs(path, exist_ok=True)
    return path


def _relative(input_root, path):
    return os.path.relpath(path, input_root).replace(os.sep, "/")


def screen_reading_text(text):
    """THE SCREENS (RC3): None when a converted text passes every one, else the screen that refused it. Invisible
    characters (Unicode categories Cf, Co and Cn, and Cs since addendum 02, which no converted text can hold, so this
    text's screening is unchanged in effect), controls other than tab, line feed, carriage return and form feed,
    U+FFFD, and the hidden-message words in any case, anywhere. An empty text has nothing to read."""
    if not text.strip():
        return "empty_text"
    return screen_string(text)


def screen_string(text):
    """THE SAME SCREENS FOR ONE STRING, all but the empty-text rule (addendum 01, A1): None when the string passes
    every one, else the screen that refused it. Every string of a reading's carrier, at every depth and keys included,
    and every string of the instructor's answers passes these, as the converted text does; whether a string may be
    empty is the record grammar's rule, not a screen's. The invisible characters are those of Unicode categories Cf,
    Co, Cn and Cs (addendum 02, A5): Cs is a lone surrogate, one unpaired half of a UTF-16 pair, which strict JSON
    admits as an escape, so a carrier's or an answer's string can hold one, and it is refused as invisible_character
    like the other three. No converted text can hold one."""
    for char in text:
        category = unicodedata.category(char)
        if category in ("Cf", "Co", "Cn", "Cs"):
            return "invisible_character"
        if category == "Cc" and char not in ALLOWED_TEXT_CONTROLS:
            return "control_character"
        if char == "�":
            return "replacement_character"
    folded = text.casefold()
    if any(word in folded for word in HIDDEN_MESSAGE_WORDS):
        return "hidden_message_word"
    return None


def json_strings(value):
    """Every string a JSON value holds, keys included, at every depth, in document order. It walks with an explicit
    stack, so no nesting can exhaust the interpreter's recursion (a value parsed from strict JSON holds no cycle)."""
    stack = [value]
    while stack:
        item = stack.pop()
        if isinstance(item, str):
            yield item
        elif isinstance(item, dict):
            for key, child in reversed(list(item.items())):
                stack.append(child)
                stack.append(key)
        elif isinstance(item, (list, tuple)):
            stack.extend(reversed(item))


def first_failed_screen(value):
    """None when every string of `value` (keys included, at every depth) passes screen_string, else the screen that
    refused the first string, in document order, that fails one."""
    for text in json_strings(value):
        screen = screen_string(text)
        if screen is not None:
            return screen
    return None


def apply_pdf_stand_ins(text):
    """THE PDF STAND-INS (CURR-STUDIO-THREE-STEPS-V01-001, 0.12.0; TS3 and T1) on ONE PDF's converted text: (the text with
    each U+0088 read as U+2022 and each U+200B removed, the conversion block's entry {u0088_read_as_u2022: n,
    u200b_removed: n}). Called by convert_syllabus for a PDF only, right after pdftotext's conversion, so the 64 KiB
    bound and every screen see the text that is stored and sent. Each count is taken before its replacement and is
    recorded even when it is zero. No other character is touched."""
    entry = {}
    for found, replacement, key, _result_key in PDF_STAND_INS:
        entry[key] = text.count(found)
        text = text.replace(found, replacement)
    return text, entry


def stand_ins_result(entry):
    """The conversion block's stand-ins entry in the result's form ({u0088ReadAsU2022: n, u200bRemoved: n}), or None
    when there is no entry (every format but PDF, and a job prepared before 0.12.0)."""
    if not isinstance(entry, dict):
        return None
    return {result_key: entry.get(key) for _found, _replacement, key, result_key in PDF_STAND_INS}


def refused_character_detail(text):
    """THE REFUSED CHARACTER (CURR-STUDIO-THREE-STEPS-V01-001, T2), called only after screen_reading_text has refused a
    converted text by one of the three character screens: {codePoint: the first refused character's code point, as an
    integer, occurrences: how many times that code point occurs in the text}, the text being the converted text after
    the PDF stand-ins. The first refused character is found by screen_string itself, one character at a time, so it is
    the character the screens refused, in text order. A code point and a count name no words of the syllabus."""
    for char in text:
        if screen_string(char) is not None:
            return {"codePoint": ord(char), "occurrences": text.count(char)}
    return {}


def pdftotext_identity():
    """The name and version of the pdftotext a PDF's conversion will run: the one scripts/_pdf_programs.py finds (its
    environment name CURRICULUM_AGENT_V3_PDFTOTEXT if set, otherwise the first on this process's PATH), the same lookup
    the Assessment Program's own reading makes. It is the converter the conversion record names."""
    try:
        probe = subprocess.run([pdf_programs.require("pdftotext"), "-v"], capture_output=True,
                               timeout=METADATA_DEADLINE_SECONDS)
    except (OSError, subprocess.SubprocessError):
        raise BridgeRefusal("source_rejected", "no PDF converter (pdftotext) is available on this machine, so a PDF "
                            "syllabus cannot be converted", {"where": "prepare_syllabus", "format": "pdf",
                                                             "reason": "converter_absent"})
    said = (probe.stdout or b"").decode("utf-8", "replace") + (probe.stderr or b"").decode("utf-8", "replace")
    match = re.search(r"pdftotext version ([0-9][0-9A-Za-z._-]{0,40})", said)
    if match is None:
        raise BridgeRefusal("source_rejected", "the PDF converter on this machine does not say which version it is",
                            {"where": "prepare_syllabus", "format": "pdf", "reason": "converter_unidentified"})
    lowered = said.lower()
    name = ("pdftotext (Poppler)" if "poppler" in lowered else
            "pdftotext (Xpdf)" if "glyph & cog" in lowered else "pdftotext")
    return {"name": name, "version": match.group(1)}


def convert_syllabus(path, fmt):
    """S1's DETERMINISTIC CONVERSION: (the original's bytes, the converted text, the converter, whether a byte-order
    mark was removed, the PDF stand-ins' entry or None), or a content-free refusal. A PDF goes through the Assessment
    Program's own syllabus reading, `_assessment_program.extract_syllabus_text` (pdftotext page text joined by form
    feeds), REUSED AND NOT COPIED, and then, for a PDF only, through the PDF stand-ins (0.12.0, apply_pdf_stand_ins); a
    Word .docx through scripts/_docx_text.py; TeX, Markdown and plain text through a strict UTF-8 decode. A UTF-8
    byte-order mark at the start of the text is removed, and the conversion record says so."""
    with io.open(path, "rb") as handle:
        raw = handle.read(MAX_SYLLABUS_FILE_BYTES + 1)
    if len(raw) > MAX_SYLLABUS_FILE_BYTES:
        raise BridgeRefusal("limit_exceeded", "the syllabus file exceeds its byte ceiling",
                            {"where": "prepare_syllabus", "maxSyllabusFileBytes": MAX_SYLLABUS_FILE_BYTES})
    stand_ins = None
    if fmt == "pdf":
        converter = pdftotext_identity()
        import _assessment_program
        try:
            _method, text = _assessment_program.extract_syllabus_text(path)
        except (_assessment_program.AssessmentProgramError, OSError, subprocess.SubprocessError, ValueError):
            raise BridgeRefusal("source_rejected", "the PDF syllabus could not be converted to text",
                                {"where": "prepare_syllabus", "format": "pdf", "reason": "conversion_failed"})
        # THE PDF STAND-INS (0.12.0): right after the conversion, for a PDF only, before the bound and the screens.
        text, stand_ins = apply_pdf_stand_ins(text)
    elif fmt == "docx":
        import _docx_text
        try:
            text = _docx_text.docx_text(raw)
        except _docx_text.DocxTextError as exc:
            raise BridgeRefusal("source_rejected", "the Word syllabus could not be read as text",
                                {"where": "prepare_syllabus", "format": "docx", "reason": exc.reason})
        converter = {"name": _docx_text.READER_NAME, "version": _docx_text.READER_VERSION}
    else:
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError:
            raise BridgeRefusal("source_rejected", "the syllabus file is not strict UTF-8 text",
                                {"where": "prepare_syllabus", "format": fmt, "reason": "not_utf8"})
        converter = {"name": TEXT_DECODE_NAME, "version": TEXT_DECODE_VERSION}
    removed = text.startswith("﻿")
    return raw, (text[1:] if removed else text), converter, removed, stand_ins


def _verify_prepared(block, input_root, where, *, consent=False):
    """The prepared files still stand: the original's byte copy, the converted text and its conversion record (and,
    when asked, the consent record), each at its recorded digest. Otherwise `scope_drift`, naming which."""
    checks = [("original", block.get("syllabusFile"), (block.get("original") or {}).get("sha256")),
              ("text", (block.get("text") or {}).get("file"), (block.get("text") or {}).get("sha256")),
              ("conversion", (block.get("conversion") or {}).get("file"), (block.get("conversion") or {}).get("sha256"))]
    if consent:
        checks.append(("consent", (block.get("consent") or {}).get("file"), (block.get("consent") or {}).get("sha256")))
    changed = []
    for label, name, digest in checks:
        path = _input_file(input_root, name, where)
        if not os.path.isfile(path) or os.path.islink(path) or file_digest(path) != digest:
            changed.append(label)
    if changed:
        raise BridgeRefusal("scope_drift", "a file the syllabus start rests on is missing or has changed; a changed "
                            "text takes a new preparation and a new consent", {"where": where, "changed": changed})


def _require_person(record, name, recorded_by, auth, where):
    """ONE PERSON PER JOB, named the way every approval is: the name passes v3's name screen
    (authoring_draft_grant.non_human_author), the recorder is never that person, a synthetic evaluation names only a
    declared fixture person, and once the job has a person every later name must be that person. The refusal names
    no one."""
    stripped = name.strip()
    if not stripped:
        raise BridgeRefusal("malformed_request", "a person's name is required", {"where": where})
    if auth.simulated and stripped not in FIXTURE_APPROVERS:
        raise BridgeRefusal("authorization_mismatch", "a synthetic evaluation may record only a declared fixture "
                            "person; it can never record a real person's consent or answers", {"where": where})
    import authoring_draft_grant as _names
    if _names.non_human_author(stripped):
        raise BridgeRefusal("authorization_mismatch", "this name does not pass v3's name screen; a consent, an answer "
                            "and an approval are given by a named person", {"where": where, "rule": "name_screen"})
    if stripped.lower() == recorded_by.strip().lower():
        raise BridgeRefusal("malformed_request", "the recording interface is never the person who decides",
                            {"where": where})
    person = _job_person(record)
    if person is not None and stripped != person:
        raise BridgeRefusal("authorization_mismatch", "a syllabus-start job has one person: the name that consented "
                            "to its reading answers it and approves its plan, and this request names someone else",
                            {"where": where, "rule": "one_person_per_job"})
    return stripped


def _now_text(moment=None):
    return (moment or _now()).replace(microsecond=0).isoformat().replace("+00:00", "Z")


# --- 1. prepare_syllabus ---------------------------------------------------------------------------------------
def _prepare_admissible(record, input_root):
    """A job takes a (new) preparation only before its reading is recorded and while no reading is reserved: never
    a job that holds a plan, a checked reading, or a reservation in flight."""
    block = _syllabus_start(record)
    if block is None:
        raise BridgeRefusal("job_conflict", "this job already holds a plan; a syllabus start begins a new job",
                            {"where": "prepare_syllabus", "jobState": str(record.get("state"))})
    if record.get("state") not in ("syllabus_prepared", "reading_consented", "reading_refused"):
        raise _wrong_state(record, "prepare_syllabus")
    _require_same_input_root(record, input_root, "prepare_syllabus")
    return block


def op_prepare_syllabus(request, auth, root=None):
    """Convert the ONE syllabus file the Studio copied into the input root, screen and bound its text, and write the
    text and its conversion record, immutably and named by digest. Returns no text."""
    params = _require_object(request, "params")
    _closed_keys(params, ("inputRoot", "syllabusFile"), "params")
    input_root = _contained_root(_require_str(params, "inputRoot", "params"), "params.inputRoot", auth)
    syllabus_file = _require_str(params, "syllabusFile", "params", SAFE_NAME_RX, 128)
    job_id, course_id = _job_identity(request)
    # AN EXISTING JOB IS LOOKED UP FIRST - its course, its kind and its state - before any file is read or written.
    if os.path.isfile(_job_path(job_id, root)):
        _prepare_admissible(load_job(job_id, course_id, root, auth=auth), input_root)
    fmt = SYLLABUS_FORMATS.get(os.path.splitext(syllabus_file)[1].lower())
    if fmt is None:
        raise BridgeRefusal("source_rejected", "the syllabus start converts PDF, Word (.docx), TeX, Markdown and "
                            "plain-text files only", {"where": "prepare_syllabus", "reason": "format"})
    path = _input_file(input_root, syllabus_file, "params.syllabusFile")
    if not os.path.isfile(path) or os.path.islink(path):
        raise BridgeRefusal("path_rejected", "params.syllabusFile does not name a regular file in the input root",
                            {"where": "prepare_syllabus"})
    # A PDF's text arrives with the PDF stand-ins applied (0.12.0), so the bound and the screens below measure the
    # text that is stored and sent.
    raw, text, converter, bom_removed, stand_ins = convert_syllabus(path, fmt)
    data = text.encode("utf-8")
    if len(data) > MAX_READING_TEXT_BYTES:
        raise BridgeRefusal("limit_exceeded", "the converted text exceeds the reading's bound",
                            {"where": "prepare_syllabus", "maxTextBytes": MAX_READING_TEXT_BYTES})
    screen = screen_reading_text(text)
    if screen is not None:
        detail = {"where": "prepare_syllabus", "screen": screen}
        if screen in CHARACTER_SCREENS:
            # T2: the first refused character's code point (an integer) and its count; no position, no text, no words
            detail.update(refused_character_detail(text))
        raise BridgeRefusal("source_rejected", "the converted text did not pass the reading's screens, so it cannot "
                            "be read; nothing was written or kept", detail)
    original_digest = sha256_bytes(raw)
    if file_digest(path) != original_digest:
        raise BridgeRefusal("scope_drift", "the syllabus file changed while it was being converted",
                            {"where": "prepare_syllabus"})
    text_digest = sha256_bytes(data)
    conversion = {"original": {"path": syllabus_file, "sha256": original_digest, "size": len(raw), "format": fmt},
                  "converter": {"name": converter["name"], "version": converter["version"]},
                  "output": {"sha256": text_digest, "size": len(data)},
                  "byte_order_mark_removed": bom_removed}
    if stand_ins is not None:
        # T1: for every PDF conversion, both counts, zeros included; no entry for any other format
        conversion[PDF_STAND_INS_KEY] = dict(stand_ins)
    conversion_bytes = _yaml_bytes({"schema_type": CONVERSION_SCHEMA, "conversion": conversion})
    conversion_digest = sha256_bytes(conversion_bytes)
    text_name = "syllabus-text.%s.txt" % text_digest[:12]
    conversion_name = "syllabus-conversion.%s.yml" % conversion_digest[:12]
    with job_lock(job_id, root, purpose="prepare_syllabus"):
        exists = os.path.isfile(_job_path(job_id, root))
        record = load_job(job_id, course_id, root, auth=auth) if exists else _new_job(job_id, course_id, auth)
        previous = _prepare_admissible(record, input_root) if exists else {}
        _write_once(_input_file(input_root, text_name, "prepare_syllabus"), data, "prepare_syllabus")
        _write_once(_input_file(input_root, conversion_name, "prepare_syllabus"), conversion_bytes, "prepare_syllabus")
        record["inputRoot"] = input_root
        record["state"] = "syllabus_prepared"
        record["syllabusStart"] = {
            "schema": "studio_authoring_bridge_syllabus_start/v0.1",
            "syllabusFile": syllabus_file,
            "format": fmt,
            "original": {"sha256": original_digest, "bytes": len(raw)},
            "text": {"file": text_name, "sha256": text_digest, "bytes": len(data)},
            "conversion": {"file": conversion_name, "sha256": conversion_digest, "block": conversion},
            "converter": dict(conversion["converter"]),
            "byteOrderMarkRemoved": bom_removed,
            PDF_STAND_INS_RESULT_KEY: stand_ins_result(stand_ins),
            # A new preparation takes a new consent; the person and the attempts a job has spent stay with the job.
            "consent": None,
            "person": previous.get("person"),
            "readingAttemptsReserved": int(previous.get("readingAttemptsReserved") or 0),
            "readingReservation": None,
            "readings": list(previous.get("readings") or []),
            "answerAttempts": [],
            "record": None,
            "answers": None,
            "planRequest": None,
            "preparedAt": _now_text(),
        }
        _note(record, "syllabus_prepared", format=fmt, textSha256=text_digest[:16], textBytes=len(data))
        save_job(record, root)
    return {"textFile": text_name, "conversionFile": conversion_name,
            "text": {"bytes": len(data), "sha256": text_digest}, "format": fmt,
            "converter": dict(conversion["converter"]), "byteOrderMarkRemoved": bom_removed,
            PDF_STAND_INS_RESULT_KEY: stand_ins_result(stand_ins),
            "screens": {"passed": True, "checked": ["invisible_character", "control_character",
                                                    "replacement_character", "hidden_message_word"]},
            "jobState": record["state"]}


# --- 2. record_reading_consent ------------------------------------------------------------------------------------
def reading_setting_problem(route, setting):
    """VC3 (0.13.0; route B since 0.15.0): the rule token an admitted route's setting breaks, or None when the setting
    belongs to its route. Route C takes exactly the connection's identity (`CONNECTION_IDENTITY_RX`); route B exactly
    the API connection's identity (`API_CONNECTION_IDENTITY_RX`); route A a drafting setting that begins with neither
    `endpoint:` nor `api:`, in any letter case (RR2, since 0.15.0's commit A2: `Api:`, `API:`, `Endpoint:` and
    `ENDPOINT:` are refused too; routes B and C keep their own rules exactly). Each has already passed
    READING_SETTING_RX, which admits ASCII only, so lower-casing the setting covers every letter case. Returns a token
    only, never any part of the setting."""
    if route == "C":
        return None if CONNECTION_IDENTITY_RX.fullmatch(setting) else READING_SETTING_RULES["C"][0]
    if route == "B":
        return None if API_CONNECTION_IDENTITY_RX.fullmatch(setting) else READING_SETTING_RULES["B"][0]
    if route == "A":
        prefixes = (CONNECTION_IDENTITY_PREFIX, API_CONNECTION_IDENTITY_PREFIX)
        return READING_SETTING_RULES["A"][0] if setting.lower().startswith(prefixes) else None
    return None


def op_record_reading_consent(request, auth, root=None):
    """Record the instructor's consent to ONE reading of exactly the prepared text (RC1). Only the response
    `approved` records; anything else records nothing. Returns the consent's id."""
    params = _require_object(request, "params")
    _closed_keys(params, ("inputRoot", "textSha256", "syllabusRole", "route", "setting", "attemptCap",
                          "decision"), "params")
    input_root = _contained_root(_require_str(params, "inputRoot", "params"), "params.inputRoot", auth)
    text_digest = _require_str(params, "textSha256", "params", HEX64_RX, 64)
    role = _require_str(params, "syllabusRole", "params", re.compile(r"^(official|working)$"), 16)
    route = _require_str(params, "route", "params", LABEL_RX, 200)
    setting = _require_str(params, "setting", "params", READING_SETTING_RX, 200)
    cap = params.get("attemptCap")
    if not isinstance(cap, int) or isinstance(cap, bool) or not 1 <= cap <= MAX_READING_ATTEMPTS:
        raise BridgeRefusal("malformed_request", "params.attemptCap is 1 or 2")
    decision = _require_object(params, "decision")
    _closed_keys(decision, ("approvedBy", "approvedOn", "response", "recordedBy", "verbatim"), "params.decision")
    approved_by = _require_str(decision, "approvedBy", "params.decision", LABEL_RX, 200)
    approved_on = _require_str(decision, "approvedOn", "params.decision", re.compile(r"^\d{4}-\d{2}-\d{2}$"), 10)
    response = _require_str(decision, "response", "params.decision", LABEL_RX, 200)
    recorded_by = _require_str(decision, "recordedBy", "params.decision", LABEL_RX, 200)
    verbatim = (_require_str(decision, "verbatim", "params.decision", LABEL_RX, 400)
                if "verbatim" in decision else None)
    job_id, course_id = _job_identity(request)
    with job_lock(job_id, root, purpose="record_reading_consent"):
        record = load_job(job_id, course_id, root, auth=auth)
        block = _syllabus_job(record, "record_reading_consent")
        if record.get("state") not in ("syllabus_prepared", "reading_consented", "reading_refused"):
            raise _wrong_state(record, "record_reading_consent")
        _require_same_input_root(record, input_root, "record_reading_consent")
        if route not in ADMITTED_ROUTES:
            raise BridgeRefusal("authorization_mismatch", READING_ROUTE_MESSAGE,
                                {"where": "record_reading_consent", "rule": READING_ROUTE_RULE})
        broken = reading_setting_problem(route, setting)
        if broken is not None:
            # VC3: a setting that does not belong to its route, refused before anything is written. The detail names
            # the rule; neither it nor the message holds the setting.
            raise BridgeRefusal("malformed_request", READING_SETTING_RULES[route][1],
                                {"where": "record_reading_consent", "rule": broken})
        if text_digest != (block.get("text") or {}).get("sha256"):
            raise BridgeRefusal("scope_drift", "the consent names a text this job did not prepare; a changed text "
                                "takes a new preparation and a new consent", {"where": "record_reading_consent"})
        _verify_prepared(block, input_root, "record_reading_consent")
        person = _require_person(record, approved_by, recorded_by, auth, "record_reading_consent")
        if response != "approved":
            # ANYTHING BUT "approved" RECORDS NOTHING: no consent record, and the job is left exactly as it was.
            return {"recorded": False, "jobState": record.get("state"),
                    "note": "Only the response approved records a consent; nothing was recorded."}
        moment = _now()
        expires = moment + datetime.timedelta(seconds=READING_CONSENT_LIFETIME_SECONDS)
        consent_id = sha256_text("%s|%s|%s|%s|%s|%d|%s|%s|%s" % (
            job_id, text_digest, block["conversion"]["sha256"], route, setting, cap, person, approved_on,
            moment.isoformat()))[:32]
        document = {
            "schema_type": CONSENT_SCHEMA,
            "consent_id": consent_id,
            "what": READING_CONSENT_WHAT[route],
            "job_id": job_id,
            "course_id": course_id,
            "text": {"file": block["text"]["file"], "sha256": text_digest, "size": block["text"]["bytes"]},
            "conversion": {"file": block["conversion"]["file"], "sha256": block["conversion"]["sha256"]},
            "syllabus_role": role,
            "route": route,
            "setting": setting,
            "attempt_cap": cap,
            "approved_by": person,
            "approved_on": approved_on,
            "response": response,
            "recorded_by": recorded_by.strip(),
            "recorded_at": _now_text(moment),
            "expires_at": _now_text(expires),
            "simulated": auth.simulated,
            "grants_no_authority": {"plan_approval": False, "drafting": False, "other_routes": False,
                                    "other_people": False, "publication": False},
        }
        if verbatim is not None:
            document["verbatim"] = verbatim
        data = _yaml_bytes(document)
        name = "reading-consent.%s.yml" % consent_id[:12]
        _write_once(_input_file(input_root, name, "record_reading_consent"), data, "record_reading_consent")
        block["consent"] = {"consentId": consent_id, "file": name, "sha256": sha256_bytes(data),
                            "expiresAt": document["expires_at"], "attemptCap": cap, "route": route,
                            "setting": setting, "syllabusRole": role, "approvedOn": approved_on,
                            "recordedAt": document["recorded_at"]}
        block["person"] = person
        block["readingReservation"] = None
        record["state"] = "reading_consented"
        _note(record, "reading_consent_recorded", consentId=consent_id[:16], attemptCap=cap)
        save_job(record, root)
    return {"recorded": True, "consentId": consent_id, "consentFile": name, "expiresAt": document["expires_at"],
            "attemptCap": cap, "attemptsUsed": int(block.get("readingAttemptsReserved") or 0),
            "jobState": record["state"],
            "note": ("This is a SIMULATED consent recorded for an isolated synthetic evaluation; nothing is sent."
                     if auth.simulated else "The instructor's consent to one reading of exactly this text.")}


# --- 3. reserve_reading ---------------------------------------------------------------------------------------
def op_reserve_reading(request, auth, root=None):
    """Reserve ONE reading attempt under the standing, unexpired consent, charged now, before the Studio sends
    anything (as a generation is charged). Answers with the text digest, route and setting the reservation permits."""
    params = _require_object(request, "params")
    _closed_keys(params, ("inputRoot",), "params")
    input_root = _contained_root(_require_str(params, "inputRoot", "params"), "params.inputRoot", auth)
    job_id, course_id = _job_identity(request)
    with job_lock(job_id, root, purpose="reserve_reading"):
        record = load_job(job_id, course_id, root, auth=auth)
        block = _syllabus_job(record, "reserve_reading")
        state = record.get("state")
        if state == "syllabus_prepared" or not isinstance(block.get("consent"), dict):
            raise BridgeRefusal("authorization_absent", "no reading consent stands for this job",
                                {"where": "reserve_reading"})
        if state not in ("reading_consented", "reading_reserved", "reading_refused"):
            raise _wrong_state(record, "reserve_reading")
        _require_same_input_root(record, input_root, "reserve_reading")
        consent = block["consent"]
        if _parse_instant(consent.get("expiresAt") or "", "the consent's expiresAt") <= _now():
            raise BridgeRefusal("scope_drift", "the reading consent has expired; a new consent is needed",
                                {"where": "reserve_reading"})
        _verify_prepared(block, input_root, "reserve_reading", consent=True)
        used = int(block.get("readingAttemptsReserved") or 0)
        cap = min(int(consent.get("attemptCap") or 0), MAX_READING_ATTEMPTS)
        if used >= cap:
            raise BridgeRefusal("limit_exceeded", "the reading's attempts are spent",
                                {"where": "reserve_reading", "attemptsUsed": used, "attemptCap": cap})
        attempt = used + 1
        reservation_id = sha256_text("%s|%s|%d|%s" % (job_id, consent["consentId"], attempt,
                                                      _now().isoformat()))[:32]
        # CHARGED AND PERSISTED BEFORE THE ANSWER LEAVES, and the count only ever rises.
        block["readingAttemptsReserved"] = attempt
        block["readingReservation"] = {"reservationId": reservation_id, "attempt": attempt,
                                       "consentId": consent["consentId"], "textSha256": block["text"]["sha256"],
                                       "route": consent["route"], "setting": consent["setting"],
                                       "reservedAt": _now_text(), "consumed": False}
        record["state"] = "reading_reserved"
        _note(record, "reading_reserved", reservationId=reservation_id, attempt=attempt)
        save_job(record, root)
    return {"reservationId": reservation_id, "attempt": attempt, "attemptCap": cap,
            "attemptsRemaining": cap - attempt, "textSha256": block["text"]["sha256"],
            "route": consent["route"], "setting": consent["setting"], "jobState": record["state"],
            "note": ("The attempt is charged at reservation. This reservation permits sending exactly the text with "
                     "this digest, once, on this route and at this setting, and nothing else.")}


# --- 4. record_reading ---------------------------------------------------------------------------------------
def _all_strings_bounded(value, depth=0):
    """(strings within the carrier's string bound, nesting within its depth bound) for one carrier value."""
    if depth > CARRIER_MAX_DEPTH:
        return False, False
    if isinstance(value, str):
        return len(value) <= MAX_CARRIER_STRING, True
    items = value.values() if isinstance(value, dict) else value if isinstance(value, list) else ()
    if isinstance(value, dict) and not all(isinstance(k, str) and len(k) <= 200 for k in value):
        return False, True
    bounded, shallow = True, True
    for item in items:
        b, s = _all_strings_bounded(item, depth + 1)
        bounded, shallow = bounded and b, shallow and s
    return bounded, shallow


def carrier_problems(carrier):
    """The reading carrier's OWN closed grammar (the contract's `source_use.reading.carrier`), with its character rule,
    as finding codes from CARRIER_FINDING_CODES; empty when a record can be composed from it. Fields, values, quotes
    and classes are the offering record's rules, which offering-check applies to the composed record."""
    # The size is the carrier's compact UTF-8 JSON. A lone surrogate (Unicode category Cs) has no UTF-8 form, so it
    # counts as the three bytes of its generalized UTF-8 form ("surrogatepass"): the size is still measured, and the
    # character rule below refuses the carrier CARRIER_CHARACTER, never CARRIER_SHAPE for a lone surrogate alone
    # (addendum 02, A5). Every other carrier measures exactly as before.
    try:
        size = len(json.dumps(carrier, ensure_ascii=False, separators=(",", ":")).encode("utf-8", "surrogatepass"))
    except (TypeError, ValueError, RecursionError):
        return ["CARRIER_SHAPE"]
    codes = set()
    if size > MAX_CARRIER_BYTES:
        codes.add("CARRIER_LIMIT")
    # THE READING'S OWN STRINGS ARE SCREENED (addendum 01, A1): every string of the carrier, at every depth and keys
    # included, passes the syllabus text's screens but the empty-text rule, or the carrier is refused
    # CARRIER_CHARACTER, as any carrier problem is: nothing is composed or recorded, and only codes come back.
    if first_failed_screen(carrier) is not None:
        codes.add("CARRIER_CHARACTER")
    if not isinstance(carrier, dict):
        return sorted(codes | {"CARRIER_SHAPE"})
    if sorted(carrier) != sorted(CARRIER_KEYS) or carrier.get("schema") != READING_SCHEMA:
        codes.add("CARRIER_SHAPE")
    bounded, shallow = _all_strings_bounded(carrier)
    if not bounded:
        codes.add("CARRIER_LIMIT")
    if not shallow:
        codes.add("CARRIER_SHAPE")
    sections = {name: (carrier.get(name) if isinstance(carrier.get(name), list) else None) for name in CARRIER_SECTIONS}
    for name, items in sections.items():
        if items is None:
            codes.add("CARRIER_SHAPE")
            continue
        if len(items) > CARRIER_LIMITS[name]:
            codes.add("CARRIER_LIMIT")
        required, optional = CARRIER_ENTRY_KEYS[name]
        for item in items:
            if not isinstance(item, dict) or any(k not in item for k in required) \
                    or any(k not in required + optional for k in item):
                codes.add("CARRIER_SHAPE")
                continue
            for key in ("field", "mode", "words", "question", "triage", "concerns"):
                if key in item and not (isinstance(item[key], str) and item[key]):
                    codes.add("CARRIER_SHAPE")
            if name == "facts":
                quotes = item.get("quotes")
                if not isinstance(quotes, list) or not 1 <= len(quotes) <= 4 \
                        or not all(isinstance(q, str) and q.strip() for q in quotes):
                    codes.add("CARRIER_SHAPE")
            if name == "interpretations":
                basis = item.get("basis")
                if not isinstance(basis, list) or len(basis) > 40:
                    codes.add("CARRIER_SHAPE")
                    continue
                for ref in basis:
                    match = CARRIER_BASIS_RX.match(ref) if isinstance(ref, str) else None
                    pool = sections.get("facts" if match and match.group(1) == "fact" else "interpretations") or []
                    if match is None or int(match.group(2)) > len(pool):
                        codes.add("CARRIER_REFERENCE")
            if name == "proposals":
                if not isinstance(item.get("basis"), dict):
                    codes.add("CARRIER_SHAPE")
                if "answers" in item:
                    match = CARRIER_ANSWERS_RX.match(item["answers"]) if isinstance(item["answers"], str) else None
                    if match is None or int(match.group(1)) > len(sections.get("questions") or []):
                        codes.add("CARRIER_REFERENCE")
                if item.get("field") == CONFIGURATION_FIELD and _configuration_label_problem(item.get("value")):
                    codes.add("CARRIER_CONFIGURATION")
    return sorted(codes)


def _configuration_label_problem(value):
    """None when a carrier's or an answer's starting configuration is {configuration: P1 | P2 | P3, modifier_reasons:
    {modifier id: reason}} (CF4); otherwise the reason. P4 and P5 carry labs, which the bridge does not."""
    if not isinstance(value, dict) or sorted(value) != ["configuration", "modifier_reasons"]:
        return "shape"
    if value.get("configuration") in LAB_CONFIGURATION_LABELS:
        return "lab_configuration"
    if value.get("configuration") not in READING_CONFIGURATIONS:
        return "label"
    reasons = value.get("modifier_reasons")
    if not isinstance(reasons, dict) or not all(isinstance(k, str) and isinstance(v, str) for k, v in reasons.items()):
        return "shape"
    return None


def _record_configuration(value, root):
    """A configuration label's record value: the configuration by path and raw SHA-256, with its modifier reasons."""
    rel = READING_CONFIGURATIONS[value["configuration"]]
    return {"configuration": rel, "sha256": file_digest(os.path.join(root or ROOT, *rel.split("/"))),
            "modifier_reasons": dict(value["modifier_reasons"])}


def _entry_class(coi, field):
    """CLASSIFICATIONS ARE V3'S, never the reading's: the field's own inherent class, else public_eligible, and the
    most restrictive class for a field the record grammar does not know (the check then refuses it by name)."""
    spec = coi.FIELDS.get(field) if isinstance(field, str) else None
    if spec is None:
        return coi.CLASSIFICATIONS[-1]
    return spec["inherent"] or coi.CLASSIFICATIONS[0]


def compose_reading_record(job_id, block, carrier, attempt, root=None):
    """Revision 1 of an ordinary, edition-0.3.0 offering record from ONE checked carrier: the record id derived from
    the job, the syllabus binding with its conversion block, the reading block, the carrier's entries with the ids
    and classifications v3 assigns, and every grants_no_authority key false. Composes; checks nothing."""
    import _course_offering_interpretation as coi
    ids = {name: [ENTRY_ID_FORMS[name] % (n + 1) for n in range(len(carrier[name]))] for name in CARRIER_SECTIONS}
    rank = coi.CLASSIFICATIONS.index
    fact_classes = [_entry_class(coi, item["field"]) for item in carrier["facts"]]
    interpretation_classes = [_entry_class(coi, item["field"]) for item in carrier["interpretations"]]
    for _round in range(len(carrier["interpretations"]) + 1):
        changed = False
        for n, item in enumerate(carrier["interpretations"]):
            cls = interpretation_classes[n]
            for ref in item["basis"]:
                kind, k = ref.split(":")
                dep = (fact_classes if kind == "fact" else interpretation_classes)[int(k) - 1]
                if rank(dep) > rank(cls):
                    cls = dep
            if cls != interpretation_classes[n]:
                interpretation_classes[n], changed = cls, True
        if not changed:
            break

    def ref_id(ref):
        kind, k = ref.split(":")
        return ids["facts" if kind == "fact" else "interpretations"][int(k) - 1]

    facts = [{"fact_id": ids["facts"][n], "field": item["field"], "value": copy.deepcopy(item["value"]),
              "evidence": list(item["quotes"]), "classification": fact_classes[n]}
             for n, item in enumerate(carrier["facts"])]
    interpretations = [{"interpretation_id": ids["interpretations"][n], "field": item["field"],
                        "value": copy.deepcopy(item["value"]), "basis": [ref_id(r) for r in item["basis"]],
                        "mode": item["mode"], "classification": interpretation_classes[n]}
                       for n, item in enumerate(carrier["interpretations"])]
    proposals = []
    for n, item in enumerate(carrier["proposals"]):
        value = (_record_configuration(item["value"], root) if item["field"] == CONFIGURATION_FIELD
                 else copy.deepcopy(item["value"]))
        entry = {"proposal_id": ids["proposals"][n], "field": item["field"], "value": value, "words": item["words"],
                 "basis": copy.deepcopy(item["basis"]), "classification": _entry_class(coi, item["field"])}
        if "answers" in item:
            entry["answers"] = ids["questions"][int(item["answers"].split(":")[1]) - 1]
        proposals.append(entry)
    questions = [{"question_id": ids["questions"][n], "question": item["question"], "triage": item["triage"],
                  "status": "ready_for_human_review", "concerns": {"fields": [item["concerns"]]}}
                 for n, item in enumerate(carrier["questions"])]
    consent = block["consent"]
    recorded = block["conversion"]["block"]
    # The conversion block in its stated order (the job record keeps its keys sorted).
    conversion = {"original": {key: recorded["original"][key] for key in ("path", "sha256", "size", "format")},
                  "converter": {key: recorded["converter"][key] for key in ("name", "version")},
                  "output": {key: recorded["output"][key] for key in ("sha256", "size")},
                  "byte_order_mark_removed": recorded["byte_order_mark_removed"]}
    if isinstance(recorded.get(PDF_STAND_INS_KEY), dict):
        # T1: the PDF stand-ins' entry travels into the offering record (contract 0.4.0), so the evidence and the
        # record agree; a conversion without it (every other format, or a job prepared before 0.12.0) adds nothing
        conversion[PDF_STAND_INS_KEY] = {key: recorded[PDF_STAND_INS_KEY][key]
                                         for _found, _replacement, key, _result_key in PDF_STAND_INS}
    return {
        "schema_type": coi.SCHEMA,
        "grammar_version": coi.THIRD_EDITION,
        "record_id": "coi-job-%s" % job_id,
        "revision": 1,
        "supersedes": None,
        "scope": coi.ORDINARY_SCOPE,
        "sources": {"syllabus": {"role": consent["syllabusRole"], "path": block["text"]["file"],
                                 "sha256": block["text"]["sha256"], "encoding": "utf-8",
                                 "conversion": conversion},
                    "schedule_calendar": None},
        "facts": facts,
        "interpretations": interpretations,
        "defaults": [],
        "decisions": [],
        "questions": questions,
        "capability_gaps": [],
        "proposals": proposals,
        "reading": {"consent": {"path": consent["file"], "sha256": consent["sha256"]}, "attempt": attempt,
                    "route": consent["route"], "setting": consent["setting"]},
        "grants_no_authority": {key: False for key in coi.AUTHORITY_KEYS},
        "notes": ("Composed by the Studio Authoring Bridge from one reading (attempt %d) of the converted syllabus, "
                  "under the consent this record's reading block names. The entries are the reading's; their ids and "
                  "classifications are v3's. Revision 1 holds the reading's proposals; the instructor's answers are "
                  "revision 2." % attempt),
    }


def _offering_check(input_root, record_rel, root, where):
    """offering-check on ONE record file, through this bridge's OWN handling of the kernel's exits: 0 is a valid
    record, 1 is a record with findings (their codes are returned), and 2 is a refusal. Returns (valid, finding codes,
    whether the ordinary route admits the record). Codes only: never a finding's detail, which can quote a text."""
    completed = run_kernel(["offering-check", "--record", record_rel, "--input-root", input_root, "--json"], root)
    try:
        parsed = json.loads((completed.stdout or "").strip())
    except ValueError:
        parsed = None
    if completed.returncode in (0, 1) and isinstance(parsed, dict) and isinstance(parsed.get("findings"), list):
        codes = sorted({str(f.get("code")) for f in parsed["findings"] if isinstance(f, dict)})
        valid = completed.returncode == 0 and parsed.get("valid") is True and not codes
        return valid, codes, bool((parsed.get("route") or {}).get("admitted"))
    raise BridgeRefusal("kernel_refused", "the offering record check could not be run on the composed record",
                        {"where": where, "step": "offering-check", "exitCode": completed.returncode})


def _card_text(value, limit):
    text = CONTROL_RX.sub(" ", unicodedata.normalize("NFC", str(value))).strip()
    return text[:limit]


def reading_card(record):
    """THE CARD'S VALUES (RC5, RA2), as plain text within fixed bounds, from a record the check passed: the course's
    title, label, term, dates, meeting pattern and credit hours where the syllabus states them; the unit titles; at
    most 32 outcomes of at most 400 characters; each proposal's field and words and whether it came from the
    syllabus; and each question, so the card can ask it. Nothing else: no quote, path, digest or name. Every value
    already passed the carrier's character rule (addendum 01); `_card_text`'s own cleaning stays as a second line."""
    facts = [f for f in record.get("facts") or [] if isinstance(f, dict)]

    def stated(field):
        return next((f.get("value") for f in facts if f.get("field") == field), None)
    course = {}
    for key, field, limit in (("title", "course.title", 200), ("label", "course.label", 64),
                              ("term", "offering.term", 64), ("termStart", "calendar.term_start", 10),
                              ("termEnd", "calendar.term_end", 10), ("meetingPattern", "offering.meeting_pattern", 400)):
        value = stated(field)
        course[key] = None if value is None else _card_text(value, limit)
    credits = stated("offering.credit_hours")
    course["creditHours"] = credits if isinstance(credits, int) and not isinstance(credits, bool) else None
    unit_plan = next((i.get("value") for i in record.get("interpretations") or []
                      if i.get("field") == "course_draft.unit_plan"), None)
    if unit_plan is None:
        unit_plan = next((p.get("value") for p in record.get("proposals") or []
                          if p.get("field") == "course_draft.unit_plan"), None)
    units = [{"unitId": _card_text(u.get("unit_id"), 64), "title": _card_text(u.get("title"), 200)}
             for u in (unit_plan if isinstance(unit_plan, list) else [])[:MAX_CARD_UNITS] if isinstance(u, dict)]
    outcomes = [f.get("value") for f in facts if f.get("field") == "course.outcome"] or \
        [i.get("value") for i in record.get("interpretations") or [] if i.get("field") == "course.outcome"]
    return {
        "course": course,
        "units": units,
        "outcomes": [_card_text(o, MAX_CARD_OUTCOME_CHARS) for o in outcomes[:MAX_CARD_OUTCOMES]],
        "outcomesOmitted": max(0, len(outcomes) - MAX_CARD_OUTCOMES),
        "proposals": [{"proposalId": p.get("proposal_id"), "field": p.get("field"),
                       "words": _card_text(p.get("words"), MAX_CARRIER_STRING),
                       "fromSyllabus": "quotes" in (p.get("basis") or {}),
                       "answersQuestion": p.get("answers")} for p in record.get("proposals") or []],
        "questions": [{"questionId": q.get("question_id"), "question": _card_text(q.get("question"), 400),
                       "triage": q.get("triage"), "field": ((q.get("concerns") or {}).get("fields") or [None])[0]}
                      for q in record.get("questions") or []],
    }


def kept_carrier_bytes(carrier):
    """The bytes of a reading's kept carrier (`carrier.json` in the attempt's area), kept for diagnosis and never
    returned: the carrier as JSON with its keys sorted and an indent of one, UTF-8, and a final line feed, as before
    addendum 02. A carrier holding a lone surrogate (Unicode category Cs) has no UTF-8 form, so that carrier, and only
    that one, is kept as the same JSON with ASCII escapes (addendum 02, A5): the copy reads back to the carrier sent,
    and every other carrier's kept copy is byte for byte as before."""
    try:
        return json.dumps(carrier, ensure_ascii=False, sort_keys=True, indent=1).encode("utf-8") + b"\n"
    except UnicodeEncodeError:
        return json.dumps(carrier, ensure_ascii=True, sort_keys=True, indent=1).encode("ascii") + b"\n"


def op_record_reading(request, auth, root=None):
    """Compose revision 1 of the offering record from the reading's carrier (DATA), check it with offering-check, and
    write it only when it is valid. The reservation is consumed either way, and the carrier is kept, immutably, in
    the job's private area for diagnosis (kept_carrier_bytes); it is never returned. A valid record returns the card's
    bounded values; an invalid one returns its finding codes only. A carrier any of whose strings fails the syllabus
    text's screens, a lone surrogate included (addendum 02), is refused CARRIER_CHARACTER (carrier_problems), so
    nothing it carries reaches a record, the card or a plan."""
    params = _require_object(request, "params")
    _closed_keys(params, ("inputRoot", "reservationId", "reading"), "params")
    input_root = _contained_root(_require_str(params, "inputRoot", "params"), "params.inputRoot", auth)
    reservation_id = _require_str(params, "reservationId", "params", RESERVATION_RX, 32)
    if "reading" not in params:
        raise BridgeRefusal("malformed_request", "params.reading carries the reading")
    carrier = params["reading"]
    job_id, course_id = _job_identity(request)
    with job_lock(job_id, root, purpose="record_reading", timeout=jobstate.SETTLEMENT_LOCK_TIMEOUT_SECONDS):
        record = load_job(job_id, course_id, root, auth=auth)
        block = _syllabus_job(record, "record_reading")
        if record.get("state") != "reading_reserved":
            if record.get("state") in ("reading_recorded", "answers_recorded", "plan_requested"):
                raise _wrong_state(record, "record_reading")
            raise BridgeRefusal("authorization_absent", "no reading reservation stands for this job",
                                {"where": "record_reading"})
        _require_same_input_root(record, input_root, "record_reading")
        reservation = block.get("readingReservation")
        if not isinstance(reservation, dict):
            raise BridgeRefusal("authorization_absent", "no reading reservation stands for this job",
                                {"where": "record_reading"})
        if reservation.get("reservationId") != reservation_id or reservation.get("consumed"):
            raise BridgeRefusal("authorization_mismatch", "that reservation is not this job's standing reading "
                                "reservation", {"where": "record_reading"})
        attempt = int(reservation["attempt"])
        # THE RESERVATION IS CONSUMED NOW, whatever the carrier holds, and the carrier is kept for diagnosis.
        area = _job_area(input_root, job_id, ("readings", "attempt-%d" % attempt), auth, root)
        _write_once(os.path.join(area, "carrier.json"), kept_carrier_bytes(carrier), "record_reading")
        reservation["consumed"] = True
        reservation["consumedAt"] = _now_text()
        record["state"] = "reading_refused"
        save_job(record, root)
        codes = carrier_problems(carrier)
        admitted = False
        if not codes:
            composed = compose_reading_record(job_id, block, carrier, attempt, root)
            candidate = os.path.join(area, "record.candidate.yml")
            _write_once(candidate, _yaml_bytes(composed), "record_reading")
            valid, codes, admitted = _offering_check(input_root, _relative(input_root, candidate), root,
                                                     "record_reading")
            if valid:
                with io.open(candidate, "rb") as handle:
                    data = handle.read()
                name = "%s.r1.yml" % composed["record_id"]
                _write_once(_input_file(input_root, name, "record_reading"), data, "record_reading")
                block["record"] = {"file": name, "sha256": sha256_bytes(data), "revision": 1,
                                   "recordId": composed["record_id"], "attempt": attempt}
                record["state"] = "reading_recorded"
        cap = min(int((block.get("consent") or {}).get("attemptCap") or 0), MAX_READING_ATTEMPTS)
        block["readings"] = list(block.get("readings") or []) + [
            {"attempt": attempt, "outcome": "recorded" if record["state"] == "reading_recorded" else "refused",
             "findingCodes": list(codes)}]
        _note(record, "reading_recorded" if record["state"] == "reading_recorded" else "reading_refused",
              attempt=attempt, findingCodes=list(codes)[:12])
        save_job(record, root)
    remaining = max(0, cap - int(block.get("readingAttemptsReserved") or 0))
    if record["state"] != "reading_recorded":
        return {"recorded": False, "attempt": attempt, "attemptsRemaining": remaining, "findingCodes": list(codes),
                "jobState": record["state"],
                "note": ("The reading did not give a valid record, and nothing was recorded. The codes name what the "
                         "record check refused; the carrier is kept for diagnosis and is not returned.")}
    return {"recorded": True, "attempt": attempt, "attemptsRemaining": remaining,
            "recordFile": block["record"]["file"], "recordSha256": block["record"]["sha256"],
            "routeAdmitted": admitted, "card": reading_card(composed), "jobState": record["state"]}


# --- 5. record_answers ----------------------------------------------------------------------------------------
def _statement_from(words):
    """A decision's statement from the instructor's words: the words with whitespace collapsed, cut at a word to the
    record grammar's 400 characters when they are longer."""
    text = " ".join(str(words).split())
    if len(text) <= 400:
        return text
    cut = text[:397].rsplit(" ", 1)[0]
    return cut + "..."


def op_record_answers(request, auth, root=None):
    """Write revision 2 of the job's offering record: each answer to a proposal or a blocking question becomes a
    decision under the CF3 ruling, in the instructor's name, kept as proposed or changed by the decider. Written only
    when offering-check passes it; otherwise refused with the finding codes. Every string of the answers passes the
    reading's screens first, or the request is refused `malformed_request` with nothing written."""
    params = _require_object(request, "params")
    _closed_keys(params, ("inputRoot", "recordFile", "recordSha256", "answers", "decision"), "params")
    input_root = _contained_root(_require_str(params, "inputRoot", "params"), "params.inputRoot", auth)
    record_file = _require_str(params, "recordFile", "params", SAFE_NAME_RX, 128)
    record_sha = _require_str(params, "recordSha256", "params", HEX64_RX, 64)
    entries = _require_list(params, "answers", "params", MAX_CARRIER_PROPOSALS + MAX_CARRIER_QUESTIONS)
    decision = _require_object(params, "decision")
    _closed_keys(decision, ("decidedBy", "decidedOn", "recordedBy"), "params.decision")
    decided_by = _require_str(decision, "decidedBy", "params.decision", LABEL_RX, 200)
    decided_on = _require_str(decision, "decidedOn", "params.decision", re.compile(r"^\d{4}-\d{2}-\d{2}$"), 10)
    recorded_by = _require_str(decision, "recordedBy", "params.decision", LABEL_RX, 200)
    answers = {}
    for index, entry in enumerate(entries):
        where = "answers[%d]" % index
        if not isinstance(entry, dict):
            raise BridgeRefusal("malformed_request", "each answer is an object")
        _closed_keys(entry, ("id", "disposition", "value", "words"), where)
        answer_id = _require_str(entry, "id", where, ANSWER_ID_RX, 8)
        disposition = _require_str(entry, "disposition", where, None, 32)
        if disposition not in ANSWER_DISPOSITIONS:
            raise BridgeRefusal("malformed_request", "an answer's disposition is kept_as_proposed, "
                                "changed_by_decider or answered")
        if "value" not in entry:
            raise BridgeRefusal("malformed_request", "each answer carries its value")
        # THE ANSWERS' STRINGS ARE SCREENED (addendum 01, A1): the words, and every string inside the value (keys
        # included), pass the syllabus text's screens but the empty-text rule. A failing answer is refused before
        # anything is read or written, naming the screen and the answer's id and carrying none of its content. The
        # screens come before the words' own shape is checked, so a control character in them is named as one too.
        # A lone surrogate (category Cs) is refused as invisible_character (addendum 02, A5).
        for part, carried in (("words", entry.get("words")), ("value", entry["value"])):
            screen = first_failed_screen(carried)
            if screen is not None:
                raise BridgeRefusal("malformed_request", "an answer's %s did not pass the reading's screens, and "
                                    "nothing was written" % part, {"where": "record_answers", "answer": answer_id,
                                                                   "part": part, "screen": screen})
        words = _require_str(entry, "words", where, None, MAX_CARRIER_STRING)
        if not words.strip():
            raise BridgeRefusal("malformed_request", "each answer carries the words shown")
        if answer_id in answers:
            raise BridgeRefusal("malformed_request", "one answer per proposal and per question",
                                {"where": "record_answers", "repeated": answer_id})
        answers[answer_id] = {"disposition": disposition, "value": entry["value"], "words": words}
    job_id, course_id = _job_identity(request)
    import _course_offering_interpretation as coi
    import yaml
    with job_lock(job_id, root, purpose="record_answers", timeout=jobstate.SETTLEMENT_LOCK_TIMEOUT_SECONDS):
        record = load_job(job_id, course_id, root, auth=auth)
        block = _syllabus_job(record, "record_answers")
        if record.get("state") != "reading_recorded":
            raise _wrong_state(record, "record_answers")
        _require_same_input_root(record, input_root, "record_answers")
        first = block.get("record") or {}
        if record_file != first.get("file") or record_sha != first.get("sha256"):
            raise BridgeRefusal("scope_drift", "the answers name a record this job did not record",
                                {"where": "record_answers"})
        path = _input_file(input_root, record_file, "record_answers")
        if not os.path.isfile(path) or os.path.islink(path) or file_digest(path) != record_sha:
            raise BridgeRefusal("scope_drift", "the job's recorded reading is missing or has changed",
                                {"where": "record_answers"})
        decider = _require_person(record, decided_by, recorded_by, auth, "record_answers")
        with io.open(path, "rb") as handle:
            revision_1 = yaml.safe_load(handle.read().decode("utf-8"))
        proposals = [p for p in revision_1.get("proposals") or [] if isinstance(p, dict)]
        questions = [q for q in revision_1.get("questions") or [] if isinstance(q, dict)]
        covered = {p.get("answers") for p in proposals if p.get("answers")}
        expected = [p["proposal_id"] for p in proposals] + [q["question_id"] for q in questions
                                                           if q.get("triage") == "blocker"
                                                           and q["question_id"] not in covered]
        missing = [i for i in expected if i not in answers]
        unexpected = sorted(i for i in answers if i not in expected)
        if missing or unexpected:
            raise BridgeRefusal("malformed_request", "the answers are one per proposal and per blocking question that "
                                "no proposal answers", {"where": "record_answers", "missing": missing,
                                                        "unexpected": unexpected})
        by_id = {p["proposal_id"]: p for p in proposals}
        by_id.update({q["question_id"]: q for q in questions})
        decisions, answered = [], set()
        for n, answer_id in enumerate(expected, 1):
            answer, target = answers[answer_id], by_id[answer_id]
            is_proposal = answer_id.startswith("P-")
            if is_proposal != (answer["disposition"] != "answered"):
                raise BridgeRefusal("malformed_request", "a proposal's answer is kept_as_proposed or "
                                    "changed_by_decider, and a question's is answered",
                                    {"where": "record_answers", "answer": answer_id})
            field = target["field"] if is_proposal else ((target.get("concerns") or {}).get("fields") or [None])[0]
            value = answer["value"]
            if field == CONFIGURATION_FIELD:
                problem = _configuration_label_problem(value)
                if problem == "lab_configuration":
                    raise BridgeRefusal("source_rejected", "P4 and P5 carry labs, which the syllabus start does not "
                                        "draft", {"where": "record_answers", "rule": "lab_configuration"})
                if problem:
                    raise BridgeRefusal("malformed_request", "a starting configuration is answered as P1, P2 or P3 "
                                        "with its modifier reasons", {"where": "record_answers", "answer": answer_id})
                value = _record_configuration(value, root)
            entry = {"decision_id": "D-%03d" % n, "field": field, "value": copy.deepcopy(value),
                     "statement": _statement_from(answer["words"]), "words": answer["words"],
                     "decided_by": decider, "decided_on": decided_on, "status": "passed_by_human",
                     "classification": _entry_class(coi, field)}
            question = target.get("answers") if is_proposal else answer_id
            if question:
                entry["answers"] = [question]
                answered.add(question)
            if is_proposal:
                entry["from_proposal"] = answer_id
                entry["proposal_disposition"] = answer["disposition"]
            decisions.append(entry)
        revision_2 = copy.deepcopy(revision_1)
        revision_2["revision"] = 2
        revision_2["supersedes"] = {"record_id": revision_1["record_id"], "revision": 1, "path": record_file,
                                    "record_digest": coi.record_identity(revision_1)["record_digest"]}
        revision_2["decisions"] = decisions
        for question in revision_2.get("questions") or []:
            if question.get("question_id") in answered:
                question["status"] = coi.ANSWERED
        # NEUTRAL PROVENANCE (CURR-HARNESS-V1-AUDIT-FIX-001): the record cites the contract this bridge implements,
        # whose record_answers operation states the rule, and names no person. Until 2026-12-12 every generated
        # revision 2 carried one person's ruling by name; a record already written keeps its bytes.
        revision_2["notes"] = ("Revision 2, written by the Studio Authoring Bridge: the instructor's answers to the "
                               "reading's proposals and blocking questions, each a decision in the words shown, kept "
                               "as proposed or changed by the decider (Studio Authoring Bridge contract %s, operation "
                               "record_answers)." % IMPLEMENTATION_VERSION)
        data = _yaml_bytes(revision_2)
        # AN ATTEMPT WHOSE CHECK NEVER RAN DOES NOT BRICK THE NEXT ONE (CURR-HARNESS-V1-AUDIT-FIX-001). Each attempt
        # writes its candidate once, into its own numbered folder, before offering-check runs. Until 2026-12-12 an
        # attempt whose check could not run (the check's refusal, its deadline, a kernel that would not start, or a
        # process that died in between) was never counted, so the next request reused its number, found the earlier
        # candidate's other bytes there and was refused job_conflict for good. Now (1) a check that cannot run
        # records its attempt as check_not_run, with the refusal's reason, before the refusal is raised; and (2) a
        # candidate already standing in the next attempt's folder with other bytes is, by construction, one whose
        # attempt was never recorded (a completed attempt is always counted), so that attempt is counted
        # check_not_run as interrupted and the request takes the following number. Identical bytes still reuse
        # their attempt as before, and a completed attempt's candidate is never rewritten.
        attempts = list(block.get("answerAttempts") or [])
        while True:
            attempt = len(attempts) + 1
            area = _job_area(input_root, job_id, ("answers", "attempt-%d" % attempt), auth, root)
            candidate = os.path.join(area, "record.candidate.yml")
            if not _other_bytes_stand(candidate, data):
                break
            attempts.append({"attempt": attempt, "outcome": "check_not_run", "reason": "interrupted",
                             "findingCodes": []})
            _note(record, "answers_check_not_run", attempt=attempt, reason="interrupted")
        block["answerAttempts"] = attempts
        _write_once(candidate, data, "record_answers")
        try:
            valid, codes, _admitted = _offering_check(input_root, _relative(input_root, candidate), root,
                                                      "record_answers")
        except BridgeRefusal as refusal:
            _state, failure = kernel_failure(refusal)
            block["answerAttempts"] = attempts + [
                {"attempt": attempt, "outcome": "check_not_run", "reason": failure["reason"], "findingCodes": []}]
            _note(record, "answers_check_not_run", attempt=attempt, reason=failure["reason"])
            save_job(record, root)
            raise
        block["answerAttempts"] = list(block.get("answerAttempts") or []) + [
            {"attempt": attempt, "outcome": "recorded" if valid else "refused", "findingCodes": list(codes)}]
        if not valid:
            _note(record, "answers_refused", attempt=attempt, findingCodes=list(codes)[:12])
            save_job(record, root)
            raise BridgeRefusal("kernel_refused", "the answers do not give a valid record, and nothing was recorded",
                                {"where": "record_answers", "step": "offering-check", "findingCodes": list(codes)})
        with io.open(candidate, "rb") as handle:
            data = handle.read()
        name = "%s.r2.yml" % revision_1["record_id"]
        _write_once(_input_file(input_root, name, "record_answers"), data, "record_answers")
        block["answers"] = {"file": name, "sha256": sha256_bytes(data), "revision": 2, "decisions": len(decisions)}
        record["state"] = "answers_recorded"
        _note(record, "answers_recorded", decisions=len(decisions))
        save_job(record, root)
    return {"recorded": True, "recordFile": name, "recordSha256": block["answers"]["sha256"], "revision": 2,
            "decisions": len(decisions), "jobState": record["state"]}


# --- 6. request_plan ------------------------------------------------------------------------------------------
def op_request_plan(request, auth, root=None):
    """Write the run choices (a plan id from the job and the record's revision, and the target) and run
    offering-plan-request. The target passes the bridge's existing early refusals and the kernel's own target rule
    before anything is written; P4 and P5 refuse. A blocked derivation returns its blockers as codes. Returns the
    plan request's file name, which resolve_plan then resolves on this job."""
    params = _require_object(request, "params")
    _closed_keys(params, ("inputRoot", "recordFile", "recordSha256", "targetRoot"), "params")
    input_root = _contained_root(_require_str(params, "inputRoot", "params"), "params.inputRoot", auth)
    record_file = _require_str(params, "recordFile", "params", SAFE_NAME_RX, 128)
    record_sha = _require_str(params, "recordSha256", "params", HEX64_RX, 64)
    declared_target = _require_str(params, "targetRoot", "params", None, 1024)
    job_id, course_id = _job_identity(request)
    import yaml
    with job_lock(job_id, root, purpose="request_plan", timeout=jobstate.SETTLEMENT_LOCK_TIMEOUT_SECONDS):
        record = load_job(job_id, course_id, root, auth=auth)
        block = _syllabus_job(record, "request_plan")
        if record.get("state") != "answers_recorded":
            raise _wrong_state(record, "request_plan")
        _require_same_input_root(record, input_root, "request_plan")
        answered = block.get("answers") or {}
        if record_file != answered.get("file") or record_sha != answered.get("sha256"):
            raise BridgeRefusal("scope_drift", "the request names a record this job did not answer",
                                {"where": "request_plan"})
        path = _input_file(input_root, record_file, "request_plan")
        if not os.path.isfile(path) or os.path.islink(path) or file_digest(path) != record_sha:
            raise BridgeRefusal("scope_drift", "the job's answered record is missing or has changed",
                                {"where": "request_plan"})
        # THE TARGET, before anything is written: confined (outside this engine, inside the evaluation root on the
        # synthetic path), then the kernel's own target rule, then a folder that already exists.
        target_root = _contained_destination(declared_target, "params.targetRoot", auth, root)
        rule = kernel_target_refusal(declared_target, root)
        if rule is not None:
            raise BridgeRefusal("path_rejected", "the kernel's own target rule refuses this target folder (%s); name "
                                "a folder outside any public course or site tree and outside this engine" % rule,
                                {"where": "request_plan", "rule": rule})
        state = _target_state(target_root)
        if state is not None:
            raise BridgeRefusal("path_rejected", "the target folder already exists; a first draft is made only into a "
                                "folder that does not exist yet", {"where": "request_plan", "rule": "existing_target",
                                                                    "targetState": state})
        # P4 AND P5 REFUSE: the bridge carries no labs, so the record's chosen configuration must be P1, P2 or P3.
        with io.open(path, "rb") as handle:
            answered_record = yaml.safe_load(handle.read().decode("utf-8"))
        chosen = [d.get("value") for d in (answered_record or {}).get("decisions") or []
                  if isinstance(d, dict) and d.get("field") == CONFIGURATION_FIELD]
        if any((value or {}).get("configuration") not in READING_CONFIGURATIONS.values()
               for value in chosen if isinstance(value, dict)):
            raise BridgeRefusal("source_rejected", "P4 and P5 carry labs, which the syllabus start does not draft",
                                {"where": "request_plan", "rule": "lab_configuration"})
        plan_id = "cdp-job-%s-r%d" % (job_id, int(answered.get("revision") or 2))
        choices = {"schema_type": "course_draft_offering_run_choices", "plan_id": plan_id,
                   "target_root": declared_target}
        choices_bytes = _yaml_bytes(choices)
        choices_name = "run-choices.%s.%s.yml" % (plan_id, sha256_bytes(choices_bytes)[:12])
        _write_once(_input_file(input_root, choices_name, "request_plan"), choices_bytes, "request_plan")
        completed = run_kernel(["offering-plan-request", "--record", record_file, "--run-choices", choices_name,
                                "--input-root", input_root, "--json"], root)
        try:
            parsed = json.loads((completed.stdout or "").strip())
        except ValueError:
            parsed = None
        if completed.returncode != 0:
            blockers = (parsed or {}).get("blockers") if isinstance(parsed, dict) else None
            codes = []
            for item in blockers if isinstance(blockers, list) else []:
                code = str((item or {}).get("code")) if isinstance(item, dict) else None
                if code and code not in codes:
                    codes.append(code)
            _note(record, "plan_request_refused", blockerCodes=codes[:12])
            save_job(record, root)
            raise BridgeRefusal("kernel_refused", "the record does not yet give a complete plan request, and nothing "
                                "was written", {"where": "request_plan", "step": "offering-plan-request",
                                                "blockerCodes": codes, "exitCode": completed.returncode})
        if not isinstance(parsed, dict) or parsed.get("plan_id") != plan_id:
            raise BridgeRefusal("kernel_refused", "the kernel produced no readable plan request",
                                {"where": "request_plan", "step": "offering-plan-request"})
        plan_file, provenance_file = "%s.yml" % plan_id, "%s.provenance.yml" % plan_id
        for name in (plan_file, provenance_file):
            written = _input_file(input_root, name, "request_plan")
            if not os.path.isfile(written) or os.path.islink(written):
                raise BridgeRefusal("kernel_refused", "the kernel's plan request is not where it says it wrote it",
                                    {"where": "request_plan", "step": "offering-plan-request"})
        block["planRequest"] = {"planId": plan_id, "planFile": plan_file, "provenanceFile": provenance_file,
                                "runChoicesFile": choices_name, "targetRoot": declared_target}
        record["state"] = "plan_requested"
        _note(record, "plan_requested", planId=plan_id)
        save_job(record, root)
    return {"planFile": plan_file, "planId": plan_id, "jobState": record["state"],
            "note": "resolve_plan resolves this plan on this job; nothing is approved or drafted yet."}


def _syllabus_start_projection(record):
    """The front half's identities and counts, for job_status: file names, digests, labels and counts only."""
    block = _syllabus_start(record)
    if block is None:
        return None

    def pick(mapping, keys):
        return {key: mapping.get(key) for key in keys} if isinstance(mapping, dict) else None
    return {
        "format": block.get("format"),
        "text": pick(block.get("text"), ("file", "sha256", "bytes")),
        "conversion": pick(block.get("conversion"), ("file", "sha256")),
        "converter": pick(block.get("converter"), ("name", "version")),
        "byteOrderMarkRemoved": block.get("byteOrderMarkRemoved"),
        # 0.12.0: the PDF stand-ins' counts, or null for every other format and for a job prepared before 0.12.0
        PDF_STAND_INS_RESULT_KEY: pick(block.get(PDF_STAND_INS_RESULT_KEY),
                                       tuple(result_key for _f, _r, _k, result_key in PDF_STAND_INS)),
        "consent": pick(block.get("consent"), ("consentId", "file", "expiresAt", "attemptCap", "route", "setting",
                                               "syllabusRole")),
        "readingAttemptsReserved": block.get("readingAttemptsReserved"),
        "readings": [pick(row, ("attempt", "outcome", "findingCodes")) for row in block.get("readings") or []
                     if isinstance(row, dict)],
        "record": pick(block.get("record"), ("file", "sha256", "revision")),
        "answers": pick(block.get("answers"), ("file", "sha256", "revision")),
        "planRequest": pick(block.get("planRequest"), ("planId", "planFile")),
    }


# =====================================================================================================
# DISPATCH
# =====================================================================================================
TOP_LEVEL_KEYS = ("schema", "requestId", "operation", "authorization", "job", "params")
COURSE_DRAFT_WORKFLOW = "course_draft"
_CATALOGUE = {}


def workflow_catalogue():
    """THE FOUR WORKFLOWS 0.16.0 ADDS, built once per process on first use: their specs, their operations'
    handlers, their deadline groups and the shared core. Built lazily so the sibling modules, which import this
    engine, always find it complete; the transport's warm-up reaches it through `capabilities`, before its
    network guard is installed."""
    if not _CATALOGUE:
        import _studio_workflow_core as core
        import _studio_assessment_bridge as assessment_workflows
        import _studio_guide_bridge as guide_workflows
        specs = tuple(assessment_workflows.WORKFLOWS) + tuple(guide_workflows.WORKFLOWS)
        handlers, deadlines, by_workflow = core.catalogue(specs)
        _CATALOGUE.update({"core": core, "specs": specs, "handlers": handlers, "deadlines": deadlines,
                           "byWorkflow": by_workflow})
    return _CATALOGUE


def refuse_workflow_job(payload, root=None):
    """A COURSE DRAFT OPERATION NEVER TOUCHES ANOTHER WORKFLOW'S JOB (0.16.0). A job id another workflow's ledger
    holds is refused `job_conflict` before the operation reads its own ledger, any root or any kernel."""
    job = payload.get("job")
    job_id = job.get("jobId") if isinstance(job, dict) else None
    if not isinstance(job_id, str) or not JOB_ID_RX.match(job_id):
        return
    core = workflow_catalogue()["core"]
    foreign = [name for name in core.ledgers_holding(job_id, root) if name != COURSE_DRAFT_WORKFLOW]
    if foreign:
        raise BridgeRefusal(
            "job_conflict",
            "this job id belongs to another workflow's ledger; a job keeps the workflow it was created in, and one "
            "workflow's operations never read, continue or retarget another workflow's job",
            {"rule": "job_belongs_to_another_workflow", "jobWorkflow": foreign[0],
             "requestWorkflow": COURSE_DRAFT_WORKFLOW})

_HANDLERS = {
    "prepare_syllabus": op_prepare_syllabus,
    "record_reading_consent": op_record_reading_consent,
    "reserve_reading": op_reserve_reading,
    "record_reading": op_record_reading,
    "record_answers": op_record_answers,
    "request_plan": op_request_plan,
    "resolve_plan": op_resolve_plan,
    "bind_sources": op_bind_sources,
    "record_decision": op_record_decision,
    "reserve_generation": op_reserve_generation,
    "stage_bundle": op_stage_bundle,
    "produce": op_produce,
    "revise": op_revise,
    "render": op_render,
    "job_status": op_job_status,
}


def response_envelope(request_id, result):
    return {"protocol": PROTOCOL_IDENTITY, "requestId": request_id, "outcome": "ok",
            "result": result}


def refusal_response(request_id, refusal):
    return {"protocol": PROTOCOL_IDENTITY, "requestId": request_id, "outcome": "refused",
            "refusal": {"code": refusal.code, "message": refusal.message,
                        "detail": refusal.detail}}


def failure_response(request_id, what):
    return {"protocol": PROTOCOL_IDENTITY, "requestId": request_id, "outcome": "failed",
            "refusal": {"code": "internal_failure", "message": what, "detail": {}}}


def handle(payload, environ=None, root=None):
    """Answer ONE request. Every caller-caused condition is a typed refusal, never an exception."""
    environ = os.environ if environ is None else environ
    request_id = payload.get("requestId") if isinstance(payload.get("requestId"), str) else ""
    try:
        _closed_keys(payload, TOP_LEVEL_KEYS, "the request")
        schema = _require_str(payload, "schema", "the request", None, 128)
        if schema != PROTOCOL_IDENTITY:
            raise BridgeRefusal("malformed_request",
                                "this transport speaks only %s" % PROTOCOL_IDENTITY)
        request_id = _require_str(payload, "requestId", "the request", HEX32_RX, 32)
        operation = _require_str(payload, "operation", "the request", None, 64)
        workflow_handlers = workflow_catalogue()["handlers"]
        if operation not in OPERATIONS and operation not in workflow_handlers:
            raise BridgeRefusal("unknown_operation",
                                "this transport has no operation of that name")

        if operation == "capabilities":
            for name in ("authorization", "job", "params"):
                if name in payload:
                    raise BridgeRefusal("unknown_key",
                                        "capabilities carries no %s" % name)
            return response_envelope(request_id, op_capabilities(root))

        # THE ACTIVATION BOUNDARY, resolved before any root is read or any kernel call is made.
        auth = resolve_authorization(payload, environ, root)
        if operation in workflow_handlers:
            return response_envelope(request_id, workflow_handlers[operation](payload, auth, root))
        refuse_workflow_job(payload, root)
        return response_envelope(request_id, _HANDLERS[operation](payload, auth, root))
    except BridgeRefusal as refusal:
        return refusal_response(request_id, refusal)
    except RecursionError:
        return failure_response(request_id, "the request nests too deeply")
    except MemoryError:                                        # pragma: no cover - resource limit
        return failure_response(request_id, "the request exhausted available memory")


# =====================================================================================================
# THE NETWORK GUARD
# =====================================================================================================
_GUARD_INSTALLED = {"value": False}

# Audit events that mean "this process is opening a network connection". The list is the whole
# claim: writes and subprocesses are deliberately NOT here, because the kernel legitimately writes a
# draft and runs Quarto.
_NETWORK_EVENTS = ("socket.gethostbyname", "socket.gethostbyaddr", "socket.getaddrinfo",
                   "socket.getnameinfo", "socket.connect", "socket.bind", "socket.sendto",
                   "socket.sendmsg", "socket.__new__", "urllib.Request", "ftplib.connect",
                   "smtplib.connect", "imaplib.open", "poplib.connect", "telnetlib.Telnet.open",
                   "http.client.connect", "http.client.send")


class NetworkRefused(RuntimeError):
    pass


def install_network_guard():
    """Refuse every network syscall for the rest of this process. Cannot be uninstalled."""
    if _GUARD_INSTALLED["value"]:
        return
    _GUARD_INSTALLED["value"] = True

    def _hook(event, args):                                    # noqa: ARG001 - audit hook signature
        if event in _NETWORK_EVENTS:
            raise NetworkRefused("this transport opens no network connection")

    sys.addaudithook(_hook)
