#!/usr/bin/env python3
"""check:weekly_instructor_guide_assessment_projection — closed grammar + leak refusal.

CANDIDATE checker of the Weekly Instructor Guide kernel v0.1 (operating-session proposal, mission
CURR-WEEKLY-INSTRUCTOR-GUIDE-KERNEL-V01-001). Validates one assessment metadata projection artifact
(contract:weekly_instructor_guide_assessment_projection): the ONE closed channel through which
Assessment Program planning metadata may reach a Weekly Instructor Guide plan. The grammar is CLOSED —
an unknown key anywhere refuses by name — and every string value passes the shared boundary core, the
key-free lexicon, and the projection's own refusals (paths, point values, security instructions,
section logistics). Evidence, not certification. Exit 0 = clean. Writes nothing.

VERSIONED at mission CURR-ASSESSMENT-GUIDE-METADATA-V01-001 (2026-09-12), CORRECTED at
CURR-ASSESSMENT-GUIDE-METADATA-V01-002 (2026-09-12). A record that carries no `record_version` is
a grammar 0.1.0 record and is validated EXACTLY as before — including the synthetic-only
fail-closed authority gate, which is not widened. A record carrying `record_version: "0.3.0"` is
an Assessment Production-owned PLANNING EXPORT (produced by
scripts/_assessment_program_guide_export.py): the same closed identity, placement, and screening
discipline, plus a required planned duration and a required SOURCE-DECLARED SETTING (in_class,
out_of_class, or undeclared) per entry, a required EXECUTION SCOPE on the record (ordinary or
synthetic_evaluation — the two admission sets are disjoint at the consumer), a
verification-bearing provenance block, and the explicit ABSENCE of the three free-text list
fields the export may not carry. The V01-001 candidate grammar "0.2.0" (no setting, no execution
scope) was never integrated and is refused BY NAME as withdrawn. Any other version value refuses.
One checker, two live grammars, dispatched on the record's own declared version.

THE SEAM ACTIVATION CORROBORATION (V01-002, finding 1) lives here because BOTH sides read it: the
producer refuses before it opens any input, and the ordinary weekly consumer refuses to admit an
export, until the producer contract declares `lifecycle: active` AND names a recorded owner
activation (schema integration_seam_activation, the gateway's pattern) that pins the contract's
and the check's current bytes. Real-input execution is UNAVAILABLE, not merely unauthorized,
until Matt records that decision; nothing here records it.
"""
import argparse
import datetime
import glob
import hashlib
import os
import re
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import _boundary_terms as bt  # noqa: E402
import _weekly_instructor_guide_screens as screens  # noqa: E402
import _key_free_draft_safety as kfree  # noqa: E402
import authoring_draft_grant as _adg  # noqa: E402

ROOT = os.path.dirname(HERE)
CHECK_ID = "check:weekly_instructor_guide_assessment_projection"
SCHEMA = "weekly_instructor_guide_assessment_projection"
FIXTURES = os.path.join(ROOT, "examples", "weekly_instructor_guide_fixtures")

RECORD_FIELDS = ("schema_type", "projection_id", "course_label", "term", "week", "status",
                 "authority", "produced_on", "provenance", "entries")
# SYNTHETIC-ONLY, FAIL CLOSED: no separately governed Assessment Program export authority or
# receipt interface exists yet, so an available projection is admitted ONLY under this explicit
# literal. Byte binding establishes immutability of what was bound — never source authority.
SYNTHETIC_AUTHORITY = "synthetic_fixture_only"
ENTRY_REQUIRED = ("assessment_ref", "public_label", "family", "week", "public_learning_targets",
                  "preparation_needs", "resource_conditions")
ENTRY_OPTIONAL = ("meeting_hint", "sequence")
ENTRY_FIELDS = ENTRY_REQUIRED + ENTRY_OPTIONAL

# --- grammar 0.3.0: the Assessment Production-owned planning export ---------------------------
# An export record is admitted ONLY under the export authority literal, and only when its
# provenance carries the anchors a verifier needs: the canonical digest of the resolved program
# plan, the recorded approval that binds that digest, and the exact calendar bytes the placement
# was mapped against. The kernel additionally requires that calendar digest to EQUAL the schedule
# the plan binds. What the anchors do NOT do: they do not let the guide open the program — a
# consumer verifies shape and calendar agreement here, and the Assessment Production check
# re-derives the export from the program itself. Grammar 0.1.0 is not touched by any of this.
#
# V01-002: the record carries its EXECUTION SCOPE — `ordinary` (the normal entry, inactive until
# an owner activation is recorded) or `synthetic_evaluation` (the in-process synthetic path,
# which admits only a program whose bound syllabus status is the one the ordinary program
# surface refuses) — and every entry carries its SOURCE-DECLARED SETTING. The V01-001 candidate
# literal "0.2.0" is withdrawn and refused by name.
RECORD_VERSION_KEY = "record_version"
GRAMMAR_V1 = "0.1.0"
GRAMMAR_EXPORT = "0.3.0"
GRAMMARS = (GRAMMAR_V1, GRAMMAR_EXPORT)
WITHDRAWN_GRAMMARS = ("0.2.0",)
EXPORT_AUTHORITY = "assessment_program_planning_export"
EXPORT_METHOD = "assessment_program_planning_export"
EXECUTION_SCOPE_KEY = "execution_scope"
ORDINARY_SCOPE = "ordinary"
SYNTHETIC_EVALUATION_SCOPE = "synthetic_evaluation"
EXECUTION_SCOPES = (ORDINARY_SCOPE, SYNTHETIC_EVALUATION_SCOPE)
RECORD_FIELDS_V2 = ("schema_type", RECORD_VERSION_KEY, "projection_id", "course_label", "term",
                    "week", "status", "authority", EXECUTION_SCOPE_KEY, "produced_on",
                    "provenance", "entries")
PROVENANCE_KEYS_V2 = ("produced_by", "method", "source_scope", "program_plan_digest",
                      "program_approval_id", "schedule_sha256", "exporter_version")
# the setting is DECLARED by the program plan's family (with its own syllabus quote) or it is
# `undeclared`; it is never inferred from a date, a meeting, a family word, or a title
SETTING_KEY = "setting"
SETTING_IN_CLASS = "in_class"
SETTING_OUT_OF_CLASS = "out_of_class"
SETTING_UNDECLARED = "undeclared"
SETTINGS = (SETTING_IN_CLASS, SETTING_OUT_OF_CLASS, SETTING_UNDECLARED)
ENTRY_REQUIRED_V2 = ("assessment_ref", "public_label", "family", "week",
                     "planned_duration_minutes", SETTING_KEY)
ENTRY_OPTIONAL_V2 = ("meeting_hint", "sequence")
ENTRY_FIELDS_V2 = ENTRY_REQUIRED_V2 + ENTRY_OPTIONAL_V2
# the three 0.1.0 free-text list fields are FORBIDDEN in an export: the export carries identity,
# family, placement, planned duration, and provenance, and nothing that could become prose
ENTRY_FORBIDDEN_V2 = ("public_learning_targets", "preparation_needs", "resource_conditions")
# the export never carries a review or final family: the program's document families map onto the
# six words below and no others (see the producer contract)
FAMILIES_V2 = ("exit_ticket", "quiz", "exam", "homework", "worksheet", "project")
DURATION_MIN, DURATION_MAX = 5, 600
SHA256_RX = re.compile(r"^[0-9a-f]{64}$")
APPROVAL_ID_RX = re.compile(r"^apa-[a-z0-9][a-z0-9.-]{2,80}$")
EXPORTER_VERSION_RX = re.compile(r"^\d+\.\d+\.\d+$")
# The closed public family vocabulary. These are public words a syllabus could print, never an
# Assessment Production internal.
FAMILIES = ("exit_ticket", "quiz", "exam", "homework", "worksheet", "project", "review", "final")
STATUSES = ("available", "not_applicable")
PROVENANCE_KEYS = ("produced_by", "method", "source_scope")
METHOD = "declared_public_planning_metadata"
WEEKDAYS = ("monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday")

ID_RX = re.compile(r"^wigproj-[a-z0-9][a-z0-9.-]{2,80}$")
REF_RX = re.compile(r"^[a-z0-9][a-z0-9-]{1,60}$")
DATE_RX = re.compile(r"^\d{4}-\d{2}-\d{2}$")
# A point value or percentage anywhere in projected text is a scoring fact this channel may not carry;
# a weight that is a public syllabus obligation is sourced from the SYLLABUS authority instead.
POINT_RX = re.compile(r"(\b\d+(?:\.\d+)?\s*(?:%|percent|percentage|points?|pts)\b|\bpoint\s+values?\b|"
                      r"\bworth\b)", re.I)
SECURITY_TOKENS = ("secure", "security", "lockdown", "proctor", "proctored", "password",
                   "do not share", "confidential")
# Bounded lengths: a "learning target" long enough to BE an item is content wearing a metadata label.
MAX_SHORT = 80
MAX_LINE = 140
MAX_LIST = 8
MAX_ENTRIES = 12

TEXT_LIST_FIELDS = ("public_learning_targets", "preparation_needs", "resource_conditions")


def _text_problems(value, where):
    """Every reason one projected string may not be carried. The deny side is the SHARED core."""
    problems = []
    text = str(value)
    if "/" in text or "\\" in text:
        problems.append("%s carries a path separator (%r) — a projection names no path, private or "
                        "otherwise" % (where, text))
    leaks = bt.path_leaks(text)
    if leaks:
        problems.append("%s carries a private path shape (%s)" % (where, leaks))
    hit = kfree.forbidden_match(text)
    if hit:
        problems.append("%s carries key-free-refused vocabulary (%r) — answer, key, solution, rubric, "
                        "scoring, due-date, and LMS material never enter this channel" % (where, hit))
    m = POINT_RX.search(text)
    if m:
        problems.append("%s carries a point value or weight token (%r) — the official syllabus is the "
                        "sole authority for weights and this projection may not carry one" % (where, m.group(0)))
    low = " ".join(text.lower().split())
    for tok in SECURITY_TOKENS:
        if re.search(r"\b%s\b" % re.escape(tok), low):
            problems.append("%s carries a security instruction token (%r) — security material never "
                            "enters this channel" % (where, tok))
            break
    # The kernel's own logistics screen, not the legacy section-neutrality lexicon: this product is
    # course-offering-bound, so naming its own offering is legitimate, while office hours, an LMS
    # shell, a room, a raw clock time, a raw ISO date, and a due-date phrase are exactly as
    # inadmissible here as they were before. Every other legacy probe is carried; only the
    # SECTION-NUMBER probe is deliberately dropped, and no successor surface imports `_ig_week`.
    for problem in screens.logistics_problems([(where, text)]):
        problems.append("%s (projected text is instructor-facing planning metadata and carries no "
                        "meeting logistic)" % problem)
    return problems


def _closed_keys(mapping, allowed, where):
    problems = []
    for key in mapping:
        k = str(key)
        if k.startswith("_"):
            problems.append("%s carries underscore-prefixed key %r; the grammar admits no private "
                            "annotation" % (where, k))
        elif k not in allowed:
            problems.append("%s carries unknown key %r; the grammar is closed" % (where, k))
        if k.lower() in bt.PRIVATE_FIELDS:
            problems.append("%s carries the PRIVATE field name %r" % (where, k))
    return problems


def _string_list_problems(value, where):
    problems = []
    if not isinstance(value, list):
        return ["%s must be a list of short public statements (found %r)" % (where, type(value).__name__)]
    if len(value) > MAX_LIST:
        problems.append("%s carries %d entries; the bound is %d" % (where, len(value), MAX_LIST))
    for i, item in enumerate(value):
        tag = "%s[%d]" % (where, i)
        if not isinstance(item, str) or not item.strip():
            problems.append("%s must be a non-empty string (found %r)" % (tag, item))
            continue
        if len(item) > MAX_LINE:
            problems.append("%s is %d characters; a statement long enough to BE an item is content, "
                            "not metadata (bound %d)" % (tag, len(item), MAX_LINE))
        problems.extend(_text_problems(item, tag))
    return problems


def record_grammar(d):
    """The grammar a record DECLARES: 0.1.0 when it carries no record_version (every historical
    record), the declared string otherwise. Returns None for an undeclarable value (including
    the withdrawn V01-001 candidate literal)."""
    if not isinstance(d, dict):
        return None
    if RECORD_VERSION_KEY not in d:
        return GRAMMAR_V1
    value = d.get(RECORD_VERSION_KEY)
    return value if isinstance(value, str) and value in GRAMMARS else None


def _grammar_problem(d):
    value = d.get(RECORD_VERSION_KEY) if isinstance(d, dict) else None
    if isinstance(value, str) and value in WITHDRAWN_GRAMMARS:
        return ("record_version %r is the WITHDRAWN V01-001 candidate export grammar (no setting, "
                "no execution scope); it was never integrated and is refused by name — re-export "
                "under grammar %s" % (value, GRAMMAR_EXPORT))
    return ("record_version %r is not one of the recognized grammars %s — a historical record "
            "carries none, an Assessment Production planning export carries %r"
            % (value, list(GRAMMARS), GRAMMAR_EXPORT))


def admitted_authority_problem(d):
    """The ONE authority rule per grammar, stated once so the record checker and the kernel
    cannot drift apart: 0.1.0 admits only the synthetic-fixture literal (unchanged, fail closed);
    0.3.0 admits only the planning-export literal. Returns a problem string or None. Whether an
    export may be CONSUMED at all is the separate execution-scope rule below."""
    grammar = record_grammar(d)
    authority = d.get("authority") if isinstance(d, dict) else None
    if grammar == GRAMMAR_V1:
        if authority != SYNTHETIC_AUTHORITY:
            return ("authority must be the explicit synthetic-fixture literal %r — a grammar 0.1.0 "
                    "record carries no governed Assessment Program export authority, and any other "
                    "available projection FAILS CLOSED" % SYNTHETIC_AUTHORITY)
        return None
    if grammar == GRAMMAR_EXPORT:
        if authority != EXPORT_AUTHORITY:
            return ("authority must be the planning-export literal %r on a grammar %s record — an "
                    "export that does not claim its own authority, or claims another, FAILS CLOSED"
                    % (EXPORT_AUTHORITY, GRAMMAR_EXPORT))
        return None
    return _grammar_problem(d)


def execution_scope(d):
    return d.get(EXECUTION_SCOPE_KEY) if isinstance(d, dict) else None


def admitted_scope_problem(d, *, synthetic_evaluation, root=None):
    """THE EXECUTION-SCOPE RULE for an export record (V01-002, finding 1), stated once for the
    kernel and the checks. The two admission sets are DISJOINT:

      * the ordinary path (synthetic_evaluation=False) admits ONLY an `ordinary` record, and
        only while the producer seam is ACTIVE under the governed root — today it is not, so
        every export refuses here: real-input consumption is unavailable, not merely
        unauthorized;
      * the in-process synthetic evaluation seam admits ONLY a `synthetic_evaluation` record —
        the record the producer's synthetic path writes from a program whose bound syllabus
        status is the one the ordinary program surface refuses.

    Grammar 0.1.0 has no execution scope and is not judged here. Returns a problem or None."""
    if record_grammar(d) != GRAMMAR_EXPORT:
        return None
    scope = execution_scope(d)
    if synthetic_evaluation:
        if scope != SYNTHETIC_EVALUATION_SCOPE:
            return ("SYNTHETIC EVALUATION REFUSED: the export declares execution scope %r; the "
                    "synthetic evaluation seam consumes only a %r export, and an ordinary export "
                    "never enters it" % (scope, SYNTHETIC_EVALUATION_SCOPE))
        return None
    if scope != ORDINARY_SCOPE:
        return ("the export declares execution scope %r; a synthetic evaluation export never feeds "
                "an ordinary guide — the ordinary path admits only a %r export"
                % (scope, ORDINARY_SCOPE))
    problems = seam_activation_problems(root)
    if problems:
        return "INACTIVE SEAM: %s" % problems[0]
    return None


# --- the seam activation corroboration (V01-002, finding 1) -------------------------------------
# The producer contract is the seam's own record. It is ACTIVE only when it declares
# `lifecycle: active` AND names, under decisions/assessment_production/, a recorded owner
# activation (schema integration_seam_activation — the gateway's pattern of 2026-09-11) that
# binds the contract's and the check's CURRENT bytes by SHA-256. Anything else is inactive:
# a proposed lifecycle, a missing or unnamed record, a drifted digest, a wrong seam, a
# non-recorded status, a non-owner decision source, or a non-human decision maker. Nothing here
# writes, and nothing here treats a mission brief, a board note, or a session claim as activation.
PRODUCER_CONTRACT_REL = "contracts/assessment_production/assessment_program_guide_planning_export.yml"
PRODUCER_CHECK_REL = "checks/assessment_production/assessment_program_guide_planning_export.yml"
PRODUCER_CONTRACT_ID = "contract:assessment_program_guide_planning_export"
PRODUCER_CHECK_ID = "check:assessment_program_guide_planning_export"
ACTIVATION_SCHEMA = "integration_seam_activation"
ACTIVATION_ROUTE = "decisions/assessment_production/"
ACTIVATION_STATUS = "recorded"
OWNER_DECISION_SOURCE = "explicit_decision_in_session"
ACTIVATION_REQUIRED_KEYS = ("schema_type", "activation_id", "seam", "decision_maker",
                            "decision_source", "decided_on", "status", "activates")
ACTIVATION_ID_RX = re.compile(r"^[a-z0-9][a-z0-9_-]{2,60}$")


def _governed_file(root, rel, what, problems, *, is_link=os.path.islink):
    normalized = str(rel or "").replace("\\", "/")
    if not normalized or normalized.startswith("/") or re.match(r"^[A-Za-z]:", normalized) \
            or ".." in normalized.split("/"):
        problems.append("%s is not a relative, non-traversing repository path: %r" % (what, rel))
        return None
    probe = str(root)
    for part in normalized.split("/"):
        probe = os.path.join(probe, part)
        if is_link(probe):
            problems.append("%s traverses a symlink or junction at %s" % (what, probe))
            return None
    if not os.path.isfile(probe):
        problems.append("%s names no existing record under the governed root (%s)" % (what, rel))
        return None
    real_root = os.path.realpath(str(root))
    if not os.path.realpath(probe).startswith(real_root + os.sep):
        problems.append("%s escapes the governed root" % what)
        return None
    with open(probe, "rb") as fh:
        data = fh.read()
    try:
        record = yaml.safe_load(data.decode("utf-8"))
    except (UnicodeDecodeError, yaml.YAMLError) as exc:
        problems.append("%s is not readable UTF-8 YAML: %s" % (what, str(exc).splitlines()[0]))
        return None
    if not isinstance(record, dict):
        problems.append("%s is not a mapping" % what)
        return None
    return record, hashlib.sha256(data).hexdigest()


def seam_activation_problems(root=None, *, is_link=os.path.islink):
    """Empty list = the planning-export seam is truthfully ACTIVE under `root` (the governed
    repository root by default; an in-process authority root exists only so the validators can
    prove the positive grammar, exactly like the visual contract's synthetic authority)."""
    root = ROOT if root is None else str(root)
    problems = []
    loaded = _governed_file(root, PRODUCER_CONTRACT_REL, "the planning-export producer contract",
                            problems, is_link=is_link)
    if loaded is None:
        return problems
    contract, contract_sha = loaded
    if contract.get("id") != PRODUCER_CONTRACT_ID:
        problems.append("the planning-export producer contract identifies itself as %r, not %r"
                        % (contract.get("id"), PRODUCER_CONTRACT_ID))
        return problems
    lifecycle = str(contract.get("lifecycle") or "")
    if lifecycle != "active":
        problems.append("the planning-export producer contract declares lifecycle %r, not "
                        "'active'; the export and its consumption by an ordinary guide plan stay "
                        "unavailable until an owner records the activation" % lifecycle)
    activation_block = contract.get("activation")
    if not isinstance(activation_block, dict) or \
            not str(activation_block.get("record") or "").strip():
        problems.append("the planning-export producer contract names no activation record; a "
                        "seam is switched on by its lifecycle field AND a recorded owner decision, "
                        "never by the lifecycle field alone")
        return problems
    record_rel = str(activation_block.get("record")).replace("\\", "/")
    if not record_rel.startswith(ACTIVATION_ROUTE):
        problems.append("the named activation record %r is outside the governed %s route"
                        % (record_rel, ACTIVATION_ROUTE))
        return problems
    loaded = _governed_file(root, record_rel, "the planning-export activation record", problems,
                            is_link=is_link)
    if loaded is None:
        return problems
    activation, _activation_sha = loaded
    missing = [k for k in ACTIVATION_REQUIRED_KEYS if k not in activation]
    if missing:
        problems.append("the activation record lacks %s; the activation grammar is closed" % missing)
        return problems
    if activation.get("schema_type") != ACTIVATION_SCHEMA:
        problems.append("the activation record is not an %s record (schema %r)"
                        % (ACTIVATION_SCHEMA, activation.get("schema_type")))
    if not ACTIVATION_ID_RX.fullmatch(str(activation.get("activation_id") or "")):
        problems.append("the activation record's activation_id %r is not a constrained lowercase "
                        "identifier" % activation.get("activation_id"))
    if activation.get("seam") != PRODUCER_CONTRACT_ID:
        problems.append("the activation record activates seam %r, not %r; a decision about "
                        "another seam activates nothing here"
                        % (activation.get("seam"), PRODUCER_CONTRACT_ID))
    if str(activation.get("status") or "") != ACTIVATION_STATUS:
        problems.append("the activation record carries status %r; the one operable meaning is %r"
                        % (activation.get("status"), ACTIVATION_STATUS))
    maker = str(activation.get("decision_maker") or "").strip()
    if not maker or _adg.non_human_author(maker):
        problems.append("the activation record's decision_maker %r fails the human-authorship "
                        "gate; an activation is an owner's act (policy attribution, not identity "
                        "authentication)" % maker)
    if str(activation.get("decision_source") or "") != OWNER_DECISION_SOURCE:
        problems.append("the activation record's decision_source %r is not %r"
                        % (activation.get("decision_source"), OWNER_DECISION_SOURCE))
    try:
        datetime.date.fromisoformat(str(activation.get("decided_on") or ""))
    except ValueError:
        problems.append("the activation record's decided_on %r is not a real YYYY-MM-DD date"
                        % activation.get("decided_on"))
    activates = activation.get("activates")
    if not isinstance(activates, dict):
        problems.append("the activation record's activates block is not a mapping")
        return problems
    for key, want_id, want_rel, want_sha in (
            ("contract", PRODUCER_CONTRACT_ID, PRODUCER_CONTRACT_REL, contract_sha),
            ("check", PRODUCER_CHECK_ID, PRODUCER_CHECK_REL, None)):
        pinned = activates.get(key)
        if not isinstance(pinned, dict):
            problems.append("the activation record pins no %s record" % key)
            continue
        if pinned.get("id") != want_id:
            problems.append("the activation record pins %s id %r, not %r"
                            % (key, pinned.get("id"), want_id))
        if str(pinned.get("record") or "").replace("\\", "/") != want_rel:
            problems.append("the activation record pins %s record %r, not %r"
                            % (key, pinned.get("record"), want_rel))
            continue
        if want_sha is None:
            loaded = _governed_file(root, want_rel, "the pinned %s record" % key, problems,
                                    is_link=is_link)
            if loaded is None:
                continue
            want_sha = loaded[1]
        if str(pinned.get("sha256") or "") != want_sha:
            problems.append("the activation record pins %s bytes %s.., but the current record "
                            "hashes to %s..; a drifted record is not the one the owner activated"
                            % (key, str(pinned.get("sha256") or "")[:12], want_sha[:12]))
        if key == "contract" and str(pinned.get("version") or "") != str(contract.get("version") or ""):
            problems.append("the activation record pins contract version %r but the contract "
                            "declares %r" % (pinned.get("version"), contract.get("version")))
    return problems


def validate_record(d):
    """Dispatch on the record's own declared grammar. A record without record_version is a 0.1.0
    record and takes the unchanged 0.1.0 path."""
    if not isinstance(d, dict):
        return ["projection is not a mapping"]
    grammar = record_grammar(d)
    if grammar == GRAMMAR_EXPORT:
        return _validate_record_v2(d)
    if grammar is None:
        return [_grammar_problem(d)]
    return _validate_record_v1(d)


def _validate_record_v1(d):
    """Grammar 0.1.0 — UNCHANGED by the versioning mission, including its fail-closed gate."""
    errs = []

    def err(msg):
        errs.append(msg)

    if not isinstance(d, dict):
        return ["projection is not a mapping"]
    # `expect_error_contains` is fixture metadata (the in-band expectation every bad fixture must
    # declare); it is not part of the grammar and never appears on a real record.
    errs.extend(_closed_keys(d, RECORD_FIELDS + ("expect_error_contains",), "projection"))
    if d.get("schema_type") != SCHEMA:
        err("schema_type must be %s (found %r)" % (SCHEMA, d.get("schema_type")))
    for f in RECORD_FIELDS:
        if f not in d:
            err("missing required field %s" % f)
    pid = str(d.get("projection_id") or "")
    if pid and not ID_RX.match(pid):
        err("projection_id %r is outside the wigproj- vocabulary" % pid)
    for f in ("course_label", "term"):
        v = d.get(f)
        if f in d:
            if not isinstance(v, str) or not v.strip():
                err("%s must be a non-empty string" % f)
            elif len(v) > MAX_SHORT:
                err("%s is longer than %d characters" % (f, MAX_SHORT))
            else:
                errs.extend(_text_problems(v, f))
    week = d.get("week")
    if "week" in d and (not isinstance(week, int) or isinstance(week, bool) or week < 1 or week > 30):
        err("week must be an integer between 1 and 30 (found %r)" % (week,))
    status = d.get("status")
    if "status" in d and status not in STATUSES:
        err("status must be one of %s (found %r)" % (list(STATUSES), status))
    produced = str(d.get("produced_on") or "")
    if "produced_on" in d and not DATE_RX.match(produced):
        err("produced_on must be YYYY-MM-DD (found %r)" % produced)
    if "authority" in d and d.get("authority") != SYNTHETIC_AUTHORITY:
        err("authority must be the explicit synthetic-fixture literal %r — no governed Assessment "
            "Program export authority exists yet, and any other available projection FAILS CLOSED"
            % SYNTHETIC_AUTHORITY)

    prov = d.get("provenance")
    if "provenance" in d:
        if not isinstance(prov, dict):
            err("provenance must be a mapping of exactly %s" % list(PROVENANCE_KEYS))
        else:
            errs.extend(_closed_keys(prov, PROVENANCE_KEYS, "provenance"))
            for k in PROVENANCE_KEYS:
                if not str(prov.get(k) or "").strip():
                    err("provenance missing %s — a projection says WHO stands behind it" % k)
            if prov.get("method") is not None and prov.get("method") != METHOD:
                err("provenance.method must be the closed literal %r (found %r)" % (METHOD, prov.get("method")))
            for k in ("produced_by", "source_scope"):
                v = prov.get(k)
                if isinstance(v, str) and v.strip():
                    if len(v) > 200:
                        err("provenance.%s is longer than 200 characters" % k)
                    errs.extend(_text_problems(v, "provenance.%s" % k))

    entries = d.get("entries")
    if "entries" in d:
        if not isinstance(entries, list):
            err("entries must be a list")
            entries = []
        if status == "available" and not entries:
            err("status is available but entries is empty — an available projection declares what it "
                "projects, and a week with nothing declares not_applicable")
        if status == "not_applicable" and entries:
            err("status is not_applicable but entries is non-empty — a week with no assessment carries "
                "no entries")
        if len(entries) > MAX_ENTRIES:
            err("entries carries %d items; the bound is %d" % (len(entries), MAX_ENTRIES))
        seen_refs = []
        sequences = [e.get("sequence") for e in entries if isinstance(e, dict)]
        if any(s is not None for s in sequences):
            if any(s is None for s in sequences):
                err("sequence is declared on some entries and not others — deterministic ordering "
                    "is all-or-none")
            elif sequences != sorted(sequences) or len(set(sequences)) != len(sequences):
                err("sequences must be unique and strictly increasing — a duplicate or reordered "
                    "sequence is not deterministic")
        for i, e in enumerate(entries):
            tag = "entries[%d]" % i
            if not isinstance(e, dict):
                err("%s is not a mapping" % tag)
                continue
            errs.extend(_closed_keys(e, ENTRY_FIELDS, tag))
            for f in ENTRY_REQUIRED:
                if f not in e:
                    err("%s missing required field %s" % (tag, f))
            ref = str(e.get("assessment_ref") or "")
            if ref:
                if not REF_RX.match(ref):
                    err("%s.assessment_ref %r is not an opaque lowercase identity" % (tag, ref))
                if ref in seen_refs:
                    err("%s.assessment_ref %r repeats — identity is unique inside a projection" % (tag, ref))
                seen_refs.append(ref)
            label = e.get("public_label")
            if "public_label" in e:
                if not isinstance(label, str) or not label.strip():
                    err("%s.public_label must be a non-empty string" % tag)
                elif len(label) > MAX_SHORT:
                    err("%s.public_label is longer than %d characters" % (tag, MAX_SHORT))
                else:
                    errs.extend(_text_problems(label, "%s.public_label" % tag))
            fam = e.get("family")
            if "family" in e and fam not in FAMILIES:
                err("%s.family %r is outside the closed public family vocabulary %s"
                    % (tag, fam, list(FAMILIES)))
            ew = e.get("week")
            if "week" in e:
                if not isinstance(ew, int) or isinstance(ew, bool):
                    err("%s.week must be an integer" % tag)
                elif isinstance(week, int) and not isinstance(week, bool) and ew != week:
                    err("%s.week %r does not equal the projection's week %r — placement is relative to "
                        "the course schedule and one projection covers one week" % (tag, ew, week))
            hint = e.get("meeting_hint")
            if hint is not None and (not isinstance(hint, str)
                                     or (hint not in WEEKDAYS and hint != "unscheduled")):
                err("%s.meeting_hint %r must be a lowercase weekday word or 'unscheduled'" % (tag, hint))
            seq = e.get("sequence")
            if seq is not None and (not isinstance(seq, int) or isinstance(seq, bool) or seq < 1):
                err("%s.sequence must be a positive integer where declared" % tag)
            for f in TEXT_LIST_FIELDS:
                if f in e:
                    errs.extend(_string_list_problems(e.get(f), "%s.%s" % (tag, f)))
    return errs


def _validate_record_v2(d):
    """Grammar 0.3.0 — the Assessment Production-owned planning export."""
    errs = []

    def err(msg):
        errs.append(msg)

    errs.extend(_closed_keys(d, RECORD_FIELDS_V2 + ("expect_error_contains",), "projection"))
    if d.get("schema_type") != SCHEMA:
        err("schema_type must be %s (found %r)" % (SCHEMA, d.get("schema_type")))
    for f in RECORD_FIELDS_V2:
        if f not in d:
            err("missing required field %s" % f)
    pid = str(d.get("projection_id") or "")
    if pid and not ID_RX.match(pid):
        err("projection_id %r is outside the wigproj- vocabulary" % pid)
    for f in ("course_label", "term"):
        v = d.get(f)
        if f in d:
            if not isinstance(v, str) or not v.strip():
                err("%s must be a non-empty string" % f)
            elif len(v) > MAX_SHORT:
                err("%s is longer than %d characters" % (f, MAX_SHORT))
            else:
                errs.extend(_text_problems(v, f))
    week = d.get("week")
    if "week" in d and (not isinstance(week, int) or isinstance(week, bool) or week < 1 or week > 30):
        err("week must be an integer between 1 and 30 (found %r)" % (week,))
    status = d.get("status")
    if "status" in d and status not in STATUSES:
        err("status must be one of %s (found %r)" % (list(STATUSES), status))
    produced = str(d.get("produced_on") or "")
    if "produced_on" in d and not DATE_RX.match(produced):
        err("produced_on must be YYYY-MM-DD (found %r)" % produced)
    problem = admitted_authority_problem(d)
    if problem:
        err(problem)
    if EXECUTION_SCOPE_KEY in d and d.get(EXECUTION_SCOPE_KEY) not in EXECUTION_SCOPES:
        err("%s must be one of %s (found %r) — an export says which entry point produced it, "
            "and the two are never interchangeable"
            % (EXECUTION_SCOPE_KEY, list(EXECUTION_SCOPES), d.get(EXECUTION_SCOPE_KEY)))

    prov = d.get("provenance")
    if "provenance" in d:
        if not isinstance(prov, dict):
            err("provenance must be a mapping of exactly %s" % list(PROVENANCE_KEYS_V2))
        else:
            errs.extend(_closed_keys(prov, PROVENANCE_KEYS_V2, "provenance"))
            for k in PROVENANCE_KEYS_V2:
                if not str(prov.get(k) or "").strip():
                    err("provenance missing %s — an export says WHO stands behind it and WHICH "
                        "approved program and calendar it was derived from" % k)
            if prov.get("method") is not None and prov.get("method") != EXPORT_METHOD:
                err("provenance.method must be the closed literal %r (found %r)"
                    % (EXPORT_METHOD, prov.get("method")))
            for k in ("produced_by", "source_scope"):
                v = prov.get(k)
                if isinstance(v, str) and v.strip():
                    if len(v) > 200:
                        err("provenance.%s is longer than 200 characters" % k)
                    errs.extend(_text_problems(v, "provenance.%s" % k))
            for k in ("program_plan_digest", "schedule_sha256"):
                v = prov.get(k)
                if v is not None and not (isinstance(v, str) and SHA256_RX.match(v)):
                    err("provenance.%s must be a 64-character lowercase hex SHA-256 (found %r) — "
                        "the anchor a verifier re-derives against" % (k, v))
            v = prov.get("program_approval_id")
            if v is not None and not (isinstance(v, str) and APPROVAL_ID_RX.match(v)):
                err("provenance.program_approval_id %r is outside the apa- vocabulary" % (v,))
            v = prov.get("exporter_version")
            if v is not None and not (isinstance(v, str) and EXPORTER_VERSION_RX.match(v)):
                err("provenance.exporter_version must be a dotted version string (found %r)" % (v,))

    entries = d.get("entries")
    if "entries" in d:
        if not isinstance(entries, list):
            err("entries must be a list")
            entries = []
        if status == "available" and not entries:
            err("status is available but entries is empty — an available projection declares what it "
                "projects, and a week with nothing declares not_applicable")
        if status == "not_applicable" and entries:
            err("status is not_applicable but entries is non-empty — a week with no assessment carries "
                "no entries")
        if len(entries) > MAX_ENTRIES:
            err("entries carries %d items; the bound is %d" % (len(entries), MAX_ENTRIES))
        seen_refs = []
        sequences = [e.get("sequence") for e in entries if isinstance(e, dict)]
        if any(s is not None for s in sequences):
            if any(s is None for s in sequences):
                err("sequence is declared on some entries and not others — deterministic ordering "
                    "is all-or-none")
            elif sequences != sorted(sequences) or len(set(sequences)) != len(sequences):
                err("sequences must be unique and strictly increasing — a duplicate or reordered "
                    "sequence is not deterministic")
        for i, e in enumerate(entries):
            tag = "entries[%d]" % i
            if not isinstance(e, dict):
                err("%s is not a mapping" % tag)
                continue
            for f in ENTRY_FORBIDDEN_V2:
                if f in e:
                    err("%s carries %r — a planning export carries identity, family, placement, "
                        "planned duration, and provenance only; the free-text list fields of "
                        "grammar 0.1.0 are FORBIDDEN here so an export can never grow prose"
                        % (tag, f))
            errs.extend(_closed_keys({k: v for k, v in e.items() if k not in ENTRY_FORBIDDEN_V2},
                                     ENTRY_FIELDS_V2, tag))
            for f in ENTRY_REQUIRED_V2:
                if f not in e:
                    err("%s missing required field %s" % (tag, f))
            ref = str(e.get("assessment_ref") or "")
            if ref:
                if not REF_RX.match(ref):
                    err("%s.assessment_ref %r is not an opaque lowercase identity" % (tag, ref))
                if ref in seen_refs:
                    err("%s.assessment_ref %r repeats — identity is unique inside a projection" % (tag, ref))
                seen_refs.append(ref)
            label = e.get("public_label")
            if "public_label" in e:
                if not isinstance(label, str) or not label.strip():
                    err("%s.public_label must be a non-empty string" % tag)
                elif len(label) > MAX_SHORT:
                    err("%s.public_label is longer than %d characters" % (tag, MAX_SHORT))
                else:
                    errs.extend(_text_problems(label, "%s.public_label" % tag))
            fam = e.get("family")
            if "family" in e and fam not in FAMILIES_V2:
                err("%s.family %r is outside the closed export family vocabulary %s"
                    % (tag, fam, list(FAMILIES_V2)))
            ew = e.get("week")
            if "week" in e:
                if not isinstance(ew, int) or isinstance(ew, bool):
                    err("%s.week must be an integer" % tag)
                elif isinstance(week, int) and not isinstance(week, bool) and ew != week:
                    err("%s.week %r does not equal the projection's week %r — placement is relative to "
                        "the course schedule and one projection covers one week" % (tag, ew, week))
            hint = e.get("meeting_hint")
            if hint is not None and (not isinstance(hint, str)
                                     or (hint not in WEEKDAYS and hint != "unscheduled")):
                err("%s.meeting_hint %r must be a lowercase weekday word or 'unscheduled'" % (tag, hint))
            seq = e.get("sequence")
            if seq is not None and (not isinstance(seq, int) or isinstance(seq, bool) or seq < 1):
                err("%s.sequence must be a positive integer where declared" % tag)
            dur = e.get("planned_duration_minutes")
            if "planned_duration_minutes" in e and (
                    not isinstance(dur, int) or isinstance(dur, bool)
                    or dur < DURATION_MIN or dur > DURATION_MAX):
                err("%s.planned_duration_minutes must be an integer number of minutes in %d..%d "
                    "(found %r) — the PLANNED length the program declared, never a measured one"
                    % (tag, DURATION_MIN, DURATION_MAX, dur))
            if SETTING_KEY in e and e.get(SETTING_KEY) not in SETTINGS:
                err("%s.%s %r must be one of %s — the setting is what the program plan DECLARED "
                    "from the syllabus, or explicitly undeclared; a date on a meeting day is not "
                    "an in-class sitting" % (tag, SETTING_KEY, e.get(SETTING_KEY), list(SETTINGS)))
    return errs


def validate_path(path):
    try:
        with open(path, encoding="utf-8") as fh:
            d = yaml.safe_load(fh)
    except yaml.YAMLError as e:
        return ["malformed YAML (%s)" % str(e).splitlines()[0]]
    except OSError as e:
        return ["unreadable projection: %s" % e]
    return validate_record(d)


def _clean_fixture():
    return {
        "schema_type": SCHEMA,
        "projection_id": "wigproj-selftest-week05",
        "course_label": "STAT 20100",
        "term": "Fall 2099",
        "week": 5,
        "status": "available",
        "authority": SYNTHETIC_AUTHORITY,
        "produced_on": "2099-09-01",
        "provenance": {
            "produced_by": "Robin Fixture Owner",
            "method": METHOD,
            "source_scope": "planning metadata declared for the synthetic course; nothing private was opened",
        },
        "entries": [
            {
                "assessment_ref": "wk05-quiz-1",
                "public_label": "Quiz 2",
                "family": "quiz",
                "week": 5,
                "meeting_hint": "thursday",
                "sequence": 1,
                "public_learning_targets": ["compare two groups with an appropriate display"],
                "preparation_needs": ["review the comparing-groups page before class"],
                "resource_conditions": ["calculator allowed"],
            },
        ],
    }


def _clean_fixture_v2():
    return {
        "schema_type": SCHEMA,
        "record_version": GRAMMAR_EXPORT,
        "projection_id": "wigproj-selftest-week05-export",
        "course_label": "STAT 20100",
        "term": "Fall 2099",
        "week": 5,
        "status": "available",
        "authority": EXPORT_AUTHORITY,
        EXECUTION_SCOPE_KEY: SYNTHETIC_EVALUATION_SCOPE,
        "produced_on": "2099-09-01",
        "provenance": {
            "produced_by": "Robin Fixture Owner",
            "method": EXPORT_METHOD,
            "source_scope": "planning metadata exported from the approved synthetic program plan; "
                            "nothing produced, private, or graded was opened",
            "program_plan_digest": "a" * 64,
            "program_approval_id": "apa-selftest-program-0a1b2c3d",
            "schedule_sha256": "b" * 64,
            "exporter_version": "0.2.0",
        },
        "entries": [
            {
                "assessment_ref": "weekly-quizzes-w05-fri",
                "public_label": "Week 5 quiz",
                "family": "quiz",
                "week": 5,
                "meeting_hint": "friday",
                "sequence": 1,
                "planned_duration_minutes": 15,
                SETTING_KEY: SETTING_IN_CLASS,
            },
            {
                "assessment_ref": "homework-w05-fri",
                "public_label": "Homework set 5",
                "family": "homework",
                "week": 5,
                "meeting_hint": "friday",
                "sequence": 2,
                "planned_duration_minutes": 80,
                SETTING_KEY: SETTING_OUT_OF_CLASS,
            },
        ],
    }


def _inactive_authority_copy(dest):
    """SELF-TEST FIXTURE ONLY (CURR-ASSESSMENT-GUIDE-TIMING-INTEGRATION-ACTIVATION-V01-001): an
    explicitly INACTIVE authority root inside `dest`, a folder the caller owns and removes. It holds
    copies of the governed producer contract and check with the contract's two operative fields
    returned to their pre-activation values — `lifecycle: proposed` and `activation.record: none
    recorded` — and nothing under decisions/. It keeps the inactive-seam guarantees provable now
    that the governed root is active; the governed root is only read, never written, and no
    production path calls this."""
    import shutil
    src = os.path.join(ROOT, *PRODUCER_CONTRACT_REL.split("/"))
    with open(src, "rb") as fh:
        text = fh.read().decode("utf-8")
    text, n_life = re.subn(r"(?m)^lifecycle: active$", "lifecycle: proposed", text, count=1)
    text, n_rec = re.subn(r"(?m)^  record: \S+$", "  record: none recorded", text, count=1)
    if n_life != 1 or n_rec != 1:
        raise ValueError("the governed producer contract no longer carries exactly one active "
                         "lifecycle line and one named activation record; the inactive authority "
                         "copy cannot be derived from it")
    for rel, data in ((PRODUCER_CONTRACT_REL, text.encode("utf-8")), (PRODUCER_CHECK_REL, None)):
        dst = os.path.join(str(dest), *rel.split("/"))
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        if data is None:
            shutil.copyfile(os.path.join(ROOT, *rel.split("/")), dst)
        else:
            with open(dst, "wb") as fh:
                fh.write(data)
    return str(dest)


def self_test():
    import copy
    import shutil
    import tempfile
    errs = []
    clean = _clean_fixture()
    found = validate_record(clean)
    if found:
        errs.append("clean in-memory projection rejected: %s" % found)
    if record_grammar(clean) != GRAMMAR_V1:
        errs.append("a record without record_version must read as grammar 0.1.0")
    clean_v2 = _clean_fixture_v2()
    found = validate_record(clean_v2)
    if found:
        errs.append("clean in-memory %s export rejected: %s" % (GRAMMAR_EXPORT, found))
    if record_grammar(clean_v2) != GRAMMAR_EXPORT:
        errs.append("a record declaring record_version %s must read as grammar %s"
                    % (GRAMMAR_EXPORT, GRAMMAR_EXPORT))
    # THE STANDING STATE (CURR-ASSESSMENT-GUIDE-TIMING-INTEGRATION-ACTIVATION-V01-001). Until
    # 2026-09-23 this block asserted that the governed root reads INACTIVE. Matt Hester's owner
    # activation is now recorded, so the governed root must CORROBORATE it — a lifecycle, record, or
    # drifted byte that no longer does reads here first — and the ordinary path admits an ordinary
    # export while the synthetic seam still admits only its own.
    standing = seam_activation_problems()
    if standing:
        errs.append("the planning-export seam does not corroborate its recorded owner activation "
                    "under the governed root: %s" % standing[0])
    ordinary_v2 = dict(clean_v2, **{EXECUTION_SCOPE_KEY: ORDINARY_SCOPE})
    if not standing and admitted_scope_problem(ordinary_v2, synthetic_evaluation=False) is not None:
        errs.append("an ordinary export was refused on the ordinary path under the active seam: %s"
                    % admitted_scope_problem(ordinary_v2, synthetic_evaluation=False))
    # THE INACTIVE STATE, kept provable: an explicitly inactive authority copy (the governed contract
    # and check with the contract's lifecycle and record returned to their pre-activation values),
    # in a temporary folder this self-test owns and removes. The gate reads it as inactive for
    # exactly that reason, and the ordinary path refuses an ordinary export there (INACTIVE SEAM).
    scratch = tempfile.mkdtemp(prefix="wigproj-inactive-authority-")
    try:
        inactive = _inactive_authority_copy(scratch)
        problems = seam_activation_problems(inactive)
        if not problems or "lifecycle 'proposed'" not in problems[0]:
            errs.append("an explicitly inactive authority copy did not read inactive for its "
                        "proposed lifecycle: %s" % problems[:1])
        if "INACTIVE SEAM" not in str(admitted_scope_problem(ordinary_v2, synthetic_evaluation=False,
                                                            root=inactive)):
            errs.append("an ordinary export was admitted on the ordinary path under an inactive "
                        "authority")
    except ValueError as e:
        errs.append(str(e))
    finally:
        shutil.rmtree(scratch, ignore_errors=True)
    if admitted_scope_problem(clean_v2, synthetic_evaluation=False) is None or \
            "never feeds an ordinary guide" not in admitted_scope_problem(
                clean_v2, synthetic_evaluation=False):
        errs.append("a synthetic evaluation export was admitted on the ordinary path")
    if admitted_scope_problem(clean_v2, synthetic_evaluation=True) is not None:
        errs.append("the synthetic seam refused its own export: %s"
                    % admitted_scope_problem(clean_v2, synthetic_evaluation=True))
    if "SYNTHETIC EVALUATION REFUSED" not in str(admitted_scope_problem(
            dict(clean_v2, **{EXECUTION_SCOPE_KEY: ORDINARY_SCOPE}), synthetic_evaluation=True)):
        errs.append("the synthetic seam admitted an ordinary export")
    if admitted_scope_problem(clean, synthetic_evaluation=False) is not None:
        errs.append("a 0.1.0 record was judged by the execution-scope rule; it has none")

    fixture_clean = sorted(glob.glob(os.path.join(FIXTURES, "projections", "projection.*.clean.yml")))
    if not fixture_clean:
        errs.append("self-test found no clean projection fixtures under %s" % FIXTURES)
    for p in fixture_clean:
        found = validate_path(p)
        if found:
            errs.append("clean projection fixture %s rejected: %s" % (os.path.basename(p), found))

    bad = sorted(glob.glob(os.path.join(FIXTURES, "projections", "projection.*.bad.yml")))
    if not bad:
        errs.append("self-test found no bad projection fixtures")
    for p in bad:
        b = os.path.basename(p)
        found = validate_path(p)
        if not found:
            errs.append("bad projection fixture %s was NOT rejected" % b)
            continue
        try:
            with open(p, encoding="utf-8") as fh:
                d = yaml.safe_load(fh) or {}
        except yaml.YAMLError:
            d = {}
        want = str((d or {}).get("expect_error_contains") or "").strip() if isinstance(d, dict) else ""
        if not want:
            errs.append("bad fixture %s declares no expect_error_contains — a fixture that does not say "
                        "WHICH defect it proves cannot detect a checker that drifted" % b)
        elif not any(want in e for e in found):
            errs.append("bad fixture %s was rejected, but for the wrong reason: expected an error "
                        "containing %r; got %r" % (b, want, found))

    # focused in-memory mutations, each of which must be caught
    mutations = {
        "unknown record key": lambda d: d.update({"companion_members": []}),
        "underscore key": lambda d: d.update({"_note": "x"}),
        "wrong method": lambda d: d["provenance"].update({"method": "read_from_manifest"}),
        "entries under not_applicable": lambda d: d.update({"status": "not_applicable"}),
        "unknown entry key": lambda d: d["entries"][0].update({"item_text": "compute the mean"}),
        "family outside set": lambda d: d["entries"][0].update({"family": "secure_variant"}),
        "entry week mismatch": lambda d: d["entries"][0].update({"week": 6}),
        "path in value": lambda d: d["entries"][0].update({"public_label": "bank/items/quiz2"}),
        "point token": lambda d: d["entries"][0]["public_learning_targets"].append("worth 10 points"),
        "answer token": lambda d: d["entries"][0]["preparation_needs"].append("the answer key is short"),
        "security token": lambda d: d["entries"][0]["resource_conditions"].append("secure browser required"),
        "clock time in value": lambda d: d["entries"][0]["preparation_needs"].append("arrive by 9:30"),
        "long target": lambda d: d["entries"][0]["public_learning_targets"].append("x" * 200),
        "bad ref": lambda d: d["entries"][0].update({"assessment_ref": "Week 5 Quiz!"}),
        "workflow_status resurrected": lambda d: d["entries"][0].update(
            {"workflow_status": "planned"}),
        "non-synthetic authority": lambda d: d.update(
            {"authority": "assessment_program_export"}),
        "authority missing": lambda d: d.pop("authority"),
        "duplicate sequence": lambda d: d["entries"].append(dict(
            d["entries"][0], assessment_ref="wk05-quiz-2", sequence=1)),
        "provenance missing key": lambda d: d["provenance"].pop("source_scope"),
        "provenance extra key": lambda d: d["provenance"].update({"manifest": "x.yml"}),
        "nonlist targets": lambda d: d["entries"][0].update({"public_learning_targets": "one target"}),
        "empty entries while available": lambda d: d.update({"entries": []}),
        "bool week": lambda d: d.update({"week": True}),
    }
    for name, mutate in mutations.items():
        m = copy.deepcopy(clean)
        try:
            mutate(m)
        except Exception as e:  # a mutation that cannot even apply is a self-test defect
            errs.append("mutation %s failed to apply: %s" % (name, e))
            continue
        if not validate_record(m):
            errs.append("mutation not caught: %s" % name)

    # the 0.1.0 gate is NOT widened by versioning: a 0.1.0 record wearing the export authority, and
    # a 0.1.0 record that smuggles a planned duration or the export provenance anchors, all refuse
    v1_holds = {
        "v1 wearing export authority": lambda d: d.update({"authority": EXPORT_AUTHORITY}),
        "v1 carrying planned duration": lambda d: d["entries"][0].update(
            {"planned_duration_minutes": 15}),
        "v1 carrying export anchors": lambda d: d["provenance"].update(
            {"program_plan_digest": "a" * 64}),
        "unrecognized record_version": lambda d: d.update({"record_version": "0.4.0"}),
        "withdrawn candidate record_version": lambda d: d.update({"record_version": "0.2.0"}),
        "record_version as a number": lambda d: d.update({"record_version": 0.2}),
    }
    for name, mutate in v1_holds.items():
        m = copy.deepcopy(clean)
        mutate(m)
        if not validate_record(m):
            errs.append("0.1.0 gate widened: %s was admitted" % name)

    # the withdrawn candidate grammar refuses BY NAME, on an otherwise clean export
    withdrawn = copy.deepcopy(clean_v2)
    withdrawn["record_version"] = "0.2.0"
    if not any("WITHDRAWN" in e for e in validate_record(withdrawn)):
        errs.append("the withdrawn 0.2.0 candidate grammar was not refused by name")

    # focused export-grammar mutations, each of which must be caught
    mutations_v2 = {
        "v2 missing planned duration": lambda d: d["entries"][0].pop("planned_duration_minutes"),
        "v2 missing execution scope": lambda d: d.pop(EXECUTION_SCOPE_KEY),
        "v2 foreign execution scope": lambda d: d.update({EXECUTION_SCOPE_KEY: "real"}),
        "v2 missing setting": lambda d: d["entries"][0].pop(SETTING_KEY),
        "v2 setting outside set": lambda d: d["entries"][0].update({SETTING_KEY: "in-class"}),
        "v2 setting as bool": lambda d: d["entries"][0].update({SETTING_KEY: True}),
        "v2 duration below floor": lambda d: d["entries"][0].update(
            {"planned_duration_minutes": 2}),
        "v2 duration as string": lambda d: d["entries"][0].update(
            {"planned_duration_minutes": "15"}),
        "v2 duration as bool": lambda d: d["entries"][0].update(
            {"planned_duration_minutes": True}),
        "v2 forbidden learning targets": lambda d: d["entries"][0].update(
            {"public_learning_targets": ["compare two groups"]}),
        "v2 forbidden preparation needs": lambda d: d["entries"][0].update(
            {"preparation_needs": ["review the page"]}),
        "v2 forbidden resource conditions": lambda d: d["entries"][0].update(
            {"resource_conditions": ["calculator allowed"]}),
        "v2 synthetic authority": lambda d: d.update({"authority": SYNTHETIC_AUTHORITY}),
        "v2 authority missing": lambda d: d.pop("authority"),
        "v2 v1 method": lambda d: d["provenance"].update({"method": METHOD}),
        "v2 missing plan digest": lambda d: d["provenance"].pop("program_plan_digest"),
        "v2 malformed plan digest": lambda d: d["provenance"].update(
            {"program_plan_digest": "ABC"}),
        "v2 missing approval id": lambda d: d["provenance"].pop("program_approval_id"),
        "v2 foreign approval vocabulary": lambda d: d["provenance"].update(
            {"program_approval_id": "wiga-something"}),
        "v2 missing schedule digest": lambda d: d["provenance"].pop("schedule_sha256"),
        "v2 missing exporter version": lambda d: d["provenance"].pop("exporter_version"),
        "v2 provenance extra key": lambda d: d["provenance"].update(
            {"target_root": "D:/private/program"}),
        "v2 family outside export set": lambda d: d["entries"][0].update({"family": "final"}),
        "v2 unknown entry key": lambda d: d["entries"][0].update({"date": "2099-09-25"}),
        "v2 production-state key": lambda d: d["entries"][0].update(
            {"workflow_status": "produced"}),
        "v2 path in label": lambda d: d["entries"][0].update(
            {"public_label": "assessments/quiz-2"}),
        "v2 clock time in label": lambda d: d["entries"][0].update(
            {"public_label": "Quiz at 9:05"}),
        "v2 iso date in label": lambda d: d["entries"][0].update(
            {"public_label": "Quiz 2099-09-25"}),
        "v2 entries under not_applicable": lambda d: d.update({"status": "not_applicable"}),
        "v2 entry week mismatch": lambda d: d["entries"][0].update({"week": 6}),
        "v2 bad hint": lambda d: d["entries"][0].update({"meeting_hint": "Friday"}),
    }
    for name, mutate in mutations_v2.items():
        m = copy.deepcopy(clean_v2)
        try:
            mutate(m)
        except Exception as e:
            errs.append("mutation %s failed to apply: %s" % (name, e))
            continue
        if not validate_record(m):
            errs.append("export-grammar mutation not caught: %s" % name)
    # an honest not_applicable export validates
    na = copy.deepcopy(clean_v2)
    na.update({"status": "not_applicable", "entries": []})
    if validate_record(na):
        errs.append("a not_applicable export was rejected: %s" % validate_record(na))
    # an explicitly undeclared setting validates: unknown stays explicit, never silently in-class
    und = copy.deepcopy(clean_v2)
    und["entries"][0][SETTING_KEY] = SETTING_UNDECLARED
    if validate_record(und):
        errs.append("an explicitly undeclared setting was rejected: %s" % validate_record(und))
    return errs


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--path", help="a weekly_instructor_guide_assessment_projection YAML to validate")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args(argv)
    if args.self_test:
        errs = self_test()
        for e in errs:
            print("SELF-TEST FAIL: %s" % e)
        print("check_weekly_instructor_guide_assessment_projection self-test: %s"
              % ("FAIL" if errs else "OK"))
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
