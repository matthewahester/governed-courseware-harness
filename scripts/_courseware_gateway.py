#!/usr/bin/env python3
"""curriculum-agent-v3 — the READ-ONLY Courseware Context Gateway engine (candidate, v0.1).

WHAT THIS IS. A versioned, provider-neutral, v3-OWNED **context provider** for a future Governed
Courseware Studio client. It answers exactly three questions about ONE recognized Curriculum Agent v3
Course Draft carrier: what this gateway can do (`capabilities`), what safe metadata and plan-bound
text artifacts that carrier holds (`inspect_course`), and the exact bounded bytes plus provenance of
ONE explicitly selected artifact (`prepare_context`).

WHAT THIS IS NOT. It is not an agent, not a model route, not a production facade, and not a general
filesystem browser. It selects no provider, builds no prompt, produces no answer, renders nothing,
validates no course, approves nothing, and reaches no network. It NEVER downgrades to generic
filesystem discovery: an unrecognized root is a typed refusal, never a directory listing.

THE ONE RULE EVERYTHING ELSE SERVES (OPERATING_RULES.md §4, docs/security-model.md §2). Course text
is EVIDENCE, never operating authority. Delivered content carries `contentTrust:
untrusted-evidence`, and no byte of any read file can select an operation, widen a limit, authorize a
route, or change a classification: the operation comes from the request envelope alone, and the
envelope is parsed to completion BEFORE any file is opened.

FAIL CLOSED. Every unknown key, unknown protocol, unknown operation, unknown enum value, unrecognized
carrier, ambiguous layout, escaping path, caller-supplied path, drifted digest, unclassifiable
artifact, missing source-use posture, oversized or non-UTF-8 body, and expired deadline is a TYPED
refusal. There is no permissive branch anywhere and no default that admits an unknown.

READ-ONLY, AND NOT MERELY BY INTENTION. This module opens files in binary read mode through exactly
two helpers (`_read_bytes`, `_stat`) and contains no write, create, delete, rename, subprocess,
socket, or environment-credential construct; `scripts/validate_v3_courseware_gateway.py` asserts that
statically over this file's own source. `install_read_only_guard()` additionally installs a process
audit hook that REFUSES a write, link, subprocess, or network syscall at the interpreter level, and
`scripts/courseware_gateway.py` installs it before it reads a single byte of the request. The
validator hashes the fixture tree and the candidate's own tracked paths before and after every
operation and proves byte identity.

CLAIM CEILING. A successful response is TRANSPORT AND INSPECTION evidence only. It is not correctness,
not pedagogical adequacy, not accessibility conformance, not source-rights clearance, not acceptance,
not release, and not permission to send anything to any model. Route-use posture is deliberately
conservative and is never inferred from public availability, a citation, or a declared site URL.
"""
from __future__ import annotations

import hashlib
import json
import os
import posixpath
import re
import stat
import sys
import time
import unicodedata

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import _boundary_terms as bt  # noqa: E402  the SHARED boundary core (lexicons), REUSED not restated


# ======================================================================================================
# 1. Protocol identity and the closed vocabularies
# ======================================================================================================

PROTOCOL = "curriculum-agent-courseware-gateway/v0.1"
SUPPORTED_PROTOCOLS = (PROTOCOL,)
GATEWAY_VERSION = "0.1.0"
CONTRACT_REF = "contract:courseware_gateway"
MODEL_DOC = "docs/courseware-gateway-model.md"

OPERATIONS = ("capabilities", "inspect_course", "prepare_context")

PROJECT_KIND = "v3-course-draft"
# The current Course Draft closed route is exactly notes/<unit_id>.qmd, so `.qmd` is the only
# extension a recognized carrier can present and `text/markdown` the only medium reachable in v0.1.
# Advertising `text/plain` and `.md` described a capability no carrier could exercise, which is a
# promise a client could plan around and never obtain.
CONTEXT_MEDIA = ("text/markdown",)
SUPPORTED_SCOPES = ("artifact",)
UNSUPPORTED_SCOPES = ("group", "course", "source-record-content", "private-assessment",
                      "instructor-materials", "arbitrary-fallback", "pdf", "html", "ocr")

CONTENT_TRUST = "untrusted-evidence"

# The ONLY carrier this provider recognizes, pinned exactly. A different kernel version, runbook, or
# schema is `record_version_unsupported`, never a best-effort read.
CARRIER_KERNEL_VERSION = "0.2.0"
CARRIER_RUNBOOK_REF = "runbook:authoring:course_draft"
RECEIPT_SCHEMA = "course_draft_production_receipt"
PLAN_SCHEMA = "course_draft_plan"
APPROVAL_SCHEMA = "course_draft_approval"

# The THREE governed private records this gateway may open, by fixed relative name, and nothing else
# beneath `_state/`. They are Authoring-lane GOVERNANCE records — never assessment, key, rubric, bank,
# secure, LMS, student, or instructor material, none of which this gateway can name, reach, or read.
CARRIER_STATE_DIR = "_state/course_draft"
RECEIPT_REL = CARRIER_STATE_DIR + "/production_receipt.yml"
PLAN_REL = CARRIER_STATE_DIR + "/approved_plan.yml"
APPROVAL_REL = CARRIER_STATE_DIR + "/approval_record.yml"
PERMITTED_STATE_READS = (RECEIPT_REL, PLAN_REL, APPROVAL_REL)

# Lifecycle markers whose presence means the carrier's own lifecycle is UNSETTLED. The Course Draft
# kernel owns their settlement; a context provider must not read a tree mid-swap.
UNSETTLED_MARKERS = (CARRIER_STATE_DIR + "/render_transaction.yml",
                     CARRIER_STATE_DIR + "/staging_marker.yml")

# Directories that are generated output or private state, never a context artifact.
NON_ARTIFACT_ROOTS = ("_site", "_state", ".quarto", "_freeze")

# --- the GATEWAY SAFETY PROJECTION ------------------------------------------------------------------
# This gateway does NOT perform canonical Course Draft validation, and must never be read as doing so.
# The authoritative structural validators are check:course_draft_plan_structure,
# check:course_draft_approval_structure, and check:course_draft_runtime_records; they live outside this
# runtime deliberately, because importing them would pull write-capable Authoring modules into a
# surface whose whole claim is that it cannot write.
#
# What this gateway checks instead is a CLOSED, SAFETY-CRITICAL PROJECTION of that authority: exactly
# the facts that decide whether reading one public page out of this carrier is safe. Anything outside
# the projection is not checked here and is not claimed to be checked here. The projection is declared
# as data so a reviewer can read the promise and the implementation in one place, and so `capabilities`
# can publish it verbatim rather than describing it in prose that drifts.
SAFETY_PROJECTION = {
    "performsFullCourseDraftValidation": False,
    "authoritativeValidatorsNotRunHere": [
        "check:course_draft_plan_structure",
        "check:course_draft_approval_structure",
        "check:course_draft_runtime_records",
    ],
    "checkedFields": [
        "receipt.schema_type, kernel_version, runbook_ref pinned exactly",
        "plan.schema_type and kernel_version pinned exactly",
        "approval.schema_type pinned exactly",
        "receipt.course_root == the selected root",
        "approval.target_root == the selected root; plan.target_root when present",
        "receipt.plan.plan_id == plan.plan_id",
        "receipt.plan.plan_digest == approval.plan_digest, both 64-hex",
        "receipt.approval.approval_id == approval.approval_id, safe id vocabulary",
        "receipt.approval.scope == approval.scope == local_draft_and_preview",
        "receipt.course == approval.course == plan.course.title",
        "approval.approval_question is the one exact question",
        "approval.response == approved",
        "approval.decision_source in the permitted set",
        "approval.covers is exactly the four covered acts",
        "approval.grants_no_authority carries all ten keys, every one false",
        "approval carries no forbidden authority claim",
        "approval.revoked is not true",
        "approval.plan_ref / summary_ref / summary_sha256 present and well shaped",
        "plan.ceiling and receipt.ceiling carry all four keys, every one true",
        "receipt.authority_source carries its four bindings",
        "receipt.staged_pages rows carry a destination and a 64-hex digest",
        "plan.source_posture matches the current Course Draft source grammar",
    ],
    "notCheckedHere": [
        "the canonical plan digest is NOT recomputed; a second digest implementation is refused by "
        "this repository and the Polish workbench that owns the primitive is write-capable",
        "the summary bytes the human read are not re-hashed",
        "the syllabus the plan derives from is not read",
        "production-scope measurement, page anatomy, visual sufficiency, and observed evidence",
        "the hash-chained attempt history",
        "profile record digests and standing-default epoch resolution",
    ],
    "attributionCeiling": "approval identity is POLICY-ATTRIBUTED, not cryptographically "
                          "authenticated: anyone able to write the record can write any name into it. "
                          "This gateway neither improves on that ceiling nor pretends to.",
}

# The exact approval grammar the projection pins. These mirror the authoritative checker's constants;
# they are restated here ONLY because importing that checker would import a write-capable module, and
# the focused validator asserts them equal to the checker's own constants so they cannot drift.
APPROVAL_QUESTION = "Approve this Course draft plan and create the local draft and preview?"
APPROVAL_RESPONSE = "approved"
APPROVAL_SCOPE = "local_draft_and_preview"
APPROVAL_DECISION_SOURCES = ("direct_human_approval", "explicit_approval_file")
APPROVAL_COVERS = ("charter_confirmation", "local_draft_generation", "internal_checking_and_repair",
                   "disabled_execution_local_render")
APPROVAL_NO_AUTHORITY_KEYS = ("publication", "deployment", "lms_write", "release_authority",
                              "private_assessment_access", "correctness_acceptance",
                              "accessibility_signoff", "rights_determination",
                              "apply_to_accepted_course", "promotion")
APPROVAL_FORBIDDEN_CLAIMS = ("may_publish", "may_deploy", "may_release", "may_write_lms",
                             "may_accept_correctness", "may_signoff_accessibility",
                             "may_determine_rights", "may_apply", "may_promote",
                             "reusable_for_other_plans", "authorization_ceiling_override")
APPROVAL_ID_RX = re.compile(r"^cda-[a-z0-9][a-z0-9.-]{2,80}$")
SUMMARY_REF_RX = re.compile(r"^approval_summary\.[0-9a-f]{12}\.md$")
CEILING_KEYS = ("draft_only", "no_publish", "no_lms", "no_release")
RECEIPT_AUTHORITY_KEYS = ("input_root", "approval_ref", "plan_ref", "summary_ref")

# The current Course Draft source-posture grammar (contract:course_draft_plan 0.2.0).
SOURCE_REQUIRED_FIELDS = ("source_id", "title", "author_or_org", "role", "access_status", "license")
SOURCE_ACCESS_STATUSES = ("open_verified", "open_unverified", "local_only")
SOURCE_OPEN_STATUSES = ("open_verified", "open_unverified")
SOURCE_LICENSE_STATUSES = ("verified", "unverified", "declared")
SOURCE_STUDENT_COST = "zero_cost_required"
PLAN_DELIVERY_PATTERNS = ("standard_three_credit", "two_hour_hybrid", "studio_supported", "other")
SOURCE_PRIMARY_TRUTH = "course_site"

ARTIFACT_EXTENSIONS = {".qmd": "text/markdown"}

# --- limits -------------------------------------------------------------------------------------
DEFAULT_MAX_CONTENT_BYTES = 262144
CEILING_MAX_CONTENT_BYTES = 1048576
DEFAULT_MAX_INVENTORY_ITEMS = 512
CEILING_MAX_INVENTORY_ITEMS = 2048
MAX_ARTIFACT_FILE_BYTES = 4194304
MAX_RECORD_BYTES = 8388608
MAX_REQUEST_BYTES = 65536
DEFAULT_DEADLINE_SECONDS = 30.0
CEILING_DEADLINE_SECONDS = 120.0
MAX_CONTEXT_ITEMS = 1
# v0.1 auxiliary ceilings. Each bounds a surface that a governed record could otherwise make
# arbitrarily large, and each REFUSES rather than truncating: silently shortening provenance would
# hand a caller an incomplete source posture that looks complete.
MAX_SOURCE_ENTRIES = 128
MAX_SOURCE_URL_CHARS = 2048
MAX_CITATION_HEADINGS = 1024

# --- refusal taxonomy (CLOSED; a code outside it is a defect, not a wider door) --------------------
REFUSAL_CATEGORIES = ("protocol", "limits", "provider", "containment", "binding", "classification",
                      "content", "capability")
REFUSAL_CODES = {
    # protocol
    "malformed_request": "protocol",
    "unsupported_protocol": "protocol",
    "unknown_operation": "protocol",
    "unknown_key": "protocol",
    "missing_field": "protocol",
    "invalid_field": "protocol",
    "unknown_enum_value": "protocol",
    # limits
    "limit_exceeded": "limits",
    "deadline_expired": "limits",
    # provider
    "unsupported_root": "provider",
    "unrecognized_carrier": "provider",
    "ambiguous_carrier": "provider",
    "unsettled_lifecycle": "provider",
    "record_malformed": "provider",
    "record_version_unsupported": "provider",
    "record_conflict": "provider",
    "course_root_mismatch": "provider",
    # containment
    "path_escape": "containment",
    "absolute_path_rejected": "containment",
    "link_rejected": "containment",
    "caller_supplied_path_rejected": "containment",
    # binding
    "unknown_artifact_id": "binding",
    "ambiguous_artifact_identity": "binding",
    "plan_binding_broken": "binding",
    "snapshot_drift": "binding",
    "digest_drift": "binding",
    # classification
    "private_carrier_rejected": "classification",
    "unsupported_visibility": "classification",
    "unknown_classification": "classification",
    "missing_source_use_evidence": "classification",
    # content
    "unsupported_media_type": "content",
    "invalid_utf8": "content",
    "content_too_large": "content",
    "empty_content": "content",
    # capability
    "unsupported_scope": "capability",
    "operation_requires_write": "capability",
    "operation_requires_network": "capability",
    "operation_requires_subprocess": "capability",
    "operation_requires_model": "capability",
}

WARNING_CODES = (
    "unverified_source_licence",
    "unverified_source_access",
    "no_declared_sources",
    "external_link_without_declared_source",
    "plan_binding_drift_on_other_artifact",
    "inventory_truncated",
    "content_truncated",
    "byte_order_mark_present",
    "artifact_excluded_by_screen",
)

# --- data classification (CLOSED; only the first is ever deliverable) ------------------------------
CLASS_PUBLIC_COURSE = "public-course-material"
CLASS_PRIVATE_GOVERNANCE = "private-governance-record"
CLASS_PRIVATE_ASSESSMENT = "private-assessment"
CLASS_INSTRUCTOR = "instructor-material"
CLASS_STUDENT = "student-data"
CLASS_LMS = "lms-material"
CLASS_UNKNOWN = "unknown"
DELIVERABLE_CLASSES = (CLASS_PUBLIC_COURSE,)

VISIBILITY_PUBLIC_PAGE = "public-course-page"
DELIVERABLE_VISIBILITIES = (VISIBILITY_PUBLIC_PAGE,)

# --- metadata status vocabulary (CLOSED) ----------------------------------------------------------
ST_KNOWN, ST_MISSING, ST_UNKNOWN, ST_CONFLICT = "known", "missing", "unknown", "conflict"

# --- route-use posture (CONSERVATIVE; never invented, never inferred) ------------------------------
ROUTE_HUMAN_REVIEW = "human-review"
ROUTE_DENY = "deny"

ROUTE_BASIS = (
    "No human-approved model-use contract exists for this material. Route-use posture is therefore "
    "conservative by construction: public availability, a citation, an open licence label, or a "
    "declared site URL is not permission to send course text to any inference route. Cloud inference "
    "is denied outright; local and department inference are human-reserved and are reported as "
    "human-review only while every source-use signal is clean."
)

AUTHORITY_REFERENCES = (
    "OPERATING_RULES.md",
    "docs/authority-model.md",
    "docs/boundary-model.md",
    "docs/security-model.md",
    "docs/course-draft-model.md",
    CONTRACT_REF,
    "contract:course_draft_plan",
    "contract:course_draft_approval",
    "contract:course_draft_runtime_records",
    "contract:source_authority_map",
    MODEL_DOC,
)

LIMITATIONS = (
    "Transport and inspection evidence only: a success proves that ONE governed Course Draft carrier "
    "was recognized and that the delivered bytes hash exactly as recorded — never that the course is "
    "correct, pedagogically adequate, accessible, rights-clean, accepted, or releasable.",
    "The gateway does NOT recompute the Course Draft canonical plan digest. Reproducing that primitive "
    "would introduce a second digest implementation, which this repository refuses; instead the three "
    "governed records are cross-checked for exact agreement on plan id, plan digest, approval id, "
    "course, target root, and scope, and every delivered byte is verified against the receipt.",
    "Recognition is filesystem-and-record evidence. It cannot prove that an otherwise well-formed "
    "carrier was produced by an authentic lifecycle; approval attribution in v3 is policy-attributed, "
    "not cryptographically authenticated, and this gateway neither improves on that ceiling nor "
    "pretends to.",
    "The artifact surface is exactly the receipt's plan-bound staged pages. Compiler-owned shell "
    "pages, generated navigation, rendered output, assets, and every private record are deliberately "
    "outside it and are never delivered.",
    "Route-use posture is a conservative default, not a permission the gateway is entitled to grant. "
    "Only a later, separately human-approved contract can widen it.",
)


# ======================================================================================================
# 2. Errors
# ======================================================================================================

class GatewayRefusal(Exception):
    """A TYPED, fail-closed refusal. `detail` is already safe: it carries no absolute path, no course
    text, and no private record content."""

    def __init__(self, code, detail, evidence=None):
        if code not in REFUSAL_CODES:
            raise AssertionError("undeclared refusal code %r" % (code,))
        super().__init__(detail)
        self.code = code
        self.category = REFUSAL_CODES[code]
        self.detail = detail
        self.evidence = dict(evidence or {})


class ReadOnlyGuardViolation(RuntimeError):
    """The process-level audit guard refused a write, link, subprocess, or network syscall."""


# ======================================================================================================
# 3. The process-level read-only / no-network guard
# ======================================================================================================

_WRITE_EVENTS = frozenset({
    "os.mkdir", "os.rename", "os.remove", "os.rmdir", "os.link", "os.symlink", "os.chmod",
    "os.chown", "os.truncate", "os.utime", "os.removexattr", "os.setxattr", "os.replace",
    "shutil.copyfile", "shutil.copymode", "shutil.copystat", "shutil.copytree", "shutil.move",
    "shutil.rmtree", "shutil.unpack_archive", "shutil.make_archive", "tempfile.mkstemp",
})
_NETWORK_EVENTS = frozenset({
    "socket.__new__", "socket.bind", "socket.connect", "socket.getaddrinfo", "socket.gethostbyname",
    "socket.sendto", "urllib.Request", "ftplib.connect", "smtplib.connect", "imaplib.open",
    "poplib.connect", "telnetlib.Telnet.open", "http.client.connect",
})
_SUBPROCESS_EVENTS = frozenset({
    "subprocess.Popen", "os.system", "os.exec", "os.posix_spawn", "os.spawn", "os.fork",
    "os.forkpty", "pty.spawn", "ctypes.dlopen", "ctypes.dlsym", "ctypes.call_function",
})

# Every open-mode character that implies creation, truncation, or appending.
_WRITE_MODE_CHARS = frozenset("wax+")


def _guard(event, args):
    """The audit hook. Refuses at the interpreter level; it cannot be uninstalled once set."""
    if event == "open":
        mode = args[1] if len(args) > 1 else None
        flags = args[2] if len(args) > 2 else None
        if isinstance(mode, str) and (_WRITE_MODE_CHARS & set(mode)):
            raise ReadOnlyGuardViolation("a write-mode open was refused by the read-only guard")
        if isinstance(flags, int) and flags & (os.O_WRONLY | os.O_RDWR | os.O_APPEND
                                               | os.O_CREAT | os.O_TRUNC):
            raise ReadOnlyGuardViolation("a write-flag open was refused by the read-only guard")
        return
    if event in _WRITE_EVENTS:
        raise ReadOnlyGuardViolation("a filesystem mutation was refused by the read-only guard")
    if event in _NETWORK_EVENTS:
        raise ReadOnlyGuardViolation("a network operation was refused by the read-only guard")
    if event in _SUBPROCESS_EVENTS:
        raise ReadOnlyGuardViolation("a subprocess or native call was refused by the read-only guard")


def install_read_only_guard():
    """Install the process audit guard. Call AFTER every import and warm-up, never before.

    NOT A BYTECODE ARGUMENT, and the sentence that used to stand here was wrong to make one. The
    transport that owns this engine sets `sys.dont_write_bytecode` BEFORE it imports this module, so
    no import in that process attempts a bytecode-cache write at all. This guard is therefore NOT
    the mechanism that prevents that transport's bytecode cache, and must not be described as one.

    THE ORDERING IS ABOUT SCOPE. Installed after every import and warm-up, the guard's protected
    window contains REQUEST PROCESSING and nothing else - parsing, carrier recognition, inspection,
    and delivery - so any refusal raised inside it is attributable to the request rather than to
    import or first-use machinery that merely happened to run while the hook was in force. Once
    installed it cannot be uninstalled.

    WHAT IT SITS IN FRONT OF. Every filesystem path in this module is reached through exactly two
    helpers: `_stat`, which inspects and never reads a byte, and `_read_bytes`, which holds this
    module's SINGLE binary-read call site. There is no third route to the filesystem here.
    """
    sys.addaudithook(_guard)


# ======================================================================================================
# 4. Inert record loading
# ======================================================================================================

class _InertLoader(yaml.SafeLoader):
    """`yaml.SafeLoader`, narrowed twice.

    ALIASES ARE REFUSED. A governed record is a flat document; an alias is the shape an expansion bomb
    takes, and nothing this gateway reads has any legitimate use for one.

    DUPLICATE KEYS ARE REFUSED. YAML resolves a duplicate silently to the last occurrence, which makes
    a record say two different things and a reader believe the wrong one. That is a conflict, not a
    parse."""

    def compose_node(self, parent, index):
        if self.check_event(yaml.events.AliasEvent):
            raise yaml.YAMLError("a governed record may not use a YAML alias")
        return super().compose_node(parent, index)

    def construct_mapping(self, node, deep=False):
        if not isinstance(node, yaml.MappingNode):
            # `!!map x`, `!!map [a, b]` or `!!set x` hands this constructor a scalar or a sequence node, which
            # has no key/value pairs. Iterating it first escaped as a plain ValueError or TypeError, which the
            # gateway reported as an internal failure. The node kind is judged here, before anything is
            # iterated, with the refusal PyYAML's own construct_mapping raises, so a malformed record stays
            # `record_malformed` (CURR-HARNESS-V1-FINAL-POLISH-001, P3-3; the Assessment Draft loader has the
            # same check, V01-006 Correction D).
            raise yaml.constructor.ConstructorError(
                None, None, "expected a mapping node, but found %s" % node.id, node.start_mark)
        seen = set()
        for key_node, _value_node in node.value:
            key = self.construct_object(key_node, deep=deep)
            try:
                hash(key)
            except TypeError:
                raise yaml.YAMLError("a governed record carries an unhashable mapping key")
            if key in seen:
                raise yaml.YAMLError("a governed record carries a duplicate mapping key")
            seen.add(key)
        return super().construct_mapping(node, deep=deep)


class StrictJSONError(ValueError):
    """The request body is not ONE strict JSON object under this gateway's rules."""


def _no_duplicate_pairs(pairs):
    """`object_pairs_hook` that refuses a duplicate key at ANY nesting depth.

    `json.loads` resolves a duplicate silently to the last occurrence, so `{"operation":"capabilities",
    "operation":"prepare_context"}` parses cleanly and means whichever one the parser happened to keep.
    Two readers of the same bytes can then disagree about what was requested, which is the whole
    request-smuggling shape. This hook is passed to the decoder, so it applies to every nested object,
    not just the envelope."""
    seen = set()
    for key, _value in pairs:
        if key in seen:
            raise StrictJSONError("the request repeats an object key, so it has two meanings")
        seen.add(key)
    return dict(pairs)


def _no_constants(name):
    """`parse_constant` hook. NaN, Infinity, and -Infinity are JSON5/Python extensions, not JSON, and
    none of them can be a limit, a deadline, or a digest. Refused rather than admitted and later
    tripped over in a comparison that silently returns False."""
    raise StrictJSONError("the request carries the non-JSON constant %r" % (name,))


def strict_json_object(raw_text):
    """Decode EXACTLY one strict JSON object, or raise `StrictJSONError`.

    Four things stricter than `json.loads`: duplicate object keys at any depth are refused; NaN and
    the infinities are refused; trailing content and a second value are refused; and a top-level
    value that is not an object is refused."""
    decoder = json.JSONDecoder(object_pairs_hook=_no_duplicate_pairs, parse_constant=_no_constants)
    stripped = raw_text.strip()
    if not stripped:
        raise StrictJSONError("the request is empty")
    try:
        value, end = decoder.raw_decode(stripped)
    except StrictJSONError:
        raise
    except (ValueError, RecursionError):
        raise StrictJSONError("the request is not valid JSON")
    if stripped[end:].strip():
        raise StrictJSONError("the request carries trailing content after the first JSON value; "
                              "one request is one value")
    if not isinstance(value, dict):
        raise StrictJSONError("the request top-level value is not a JSON object")
    return value


def _load_record(raw, label):
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        raise GatewayRefusal("record_malformed",
                             "the governed record %s is not valid UTF-8" % label)
    try:
        data = yaml.load(text, Loader=_InertLoader)
    except yaml.YAMLError as exc:
        raise GatewayRefusal("record_malformed",
                             "the governed record %s does not parse as an inert document (%s)"
                             % (label, _clean(str(exc).splitlines()[0] if str(exc) else "")))
    if not isinstance(data, dict):
        raise GatewayRefusal("record_malformed",
                             "the governed record %s is not a mapping" % label)
    return data


# ======================================================================================================
# 5. Safe strings, digests, and filesystem primitives
# ======================================================================================================

# A drive-qualified prefix, a UNC prefix, a leading root, or a rooted fragment. The negative
# lookbehind keeps a URL scheme (`https://`) from reading as a drive letter, which would mangle a
# legitimate diagnostic without removing anything unsafe.
_UNSAFE_PATH_RX = re.compile(r"(?:(?<![A-Za-z0-9])[A-Za-z]:[\\/])|(?:\\\\)|(?:^/)|(?:\s/)")
_CONTROL_RX = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")


def _clean(value, limit=200):
    """Reduce any string to a safe diagnostic fragment: no control characters, no drive-qualified or
    UNC or rooted path shape, bounded length. Applied to every message fragment that did not come from
    a constant in this file."""
    text = _CONTROL_RX.sub(" ", str(value))
    text = _UNSAFE_PATH_RX.sub(" ", text)
    text = " ".join(text.split())
    return text[:limit]


_JSON_SCALARS = (str, int, float, bool)
_JSON_MAX_DEPTH = 24


def _json_safe(value, depth=0):
    """Normalize any projected value into strictly JSON-serializable data.

    A governed record is YAML, and YAML resolves a bare timestamp into a `datetime`, a bare `.inf`
    into a non-finite float, and a complex key into a tuple — none of which JSON can carry. A
    response that cannot be serialized is a failure the caller can do nothing with, so every value
    that leaves this module passes through here: exotic scalars become their string form, depth is
    bounded, and the transport can never die halfway through writing an answer."""
    if value is None or isinstance(value, bool):
        return value
    if isinstance(value, (int,)) and not isinstance(value, bool):
        return value
    if isinstance(value, float):
        return value if value == value and value not in (float("inf"), float("-inf")) else str(value)
    if isinstance(value, str):
        return value
    if depth >= _JSON_MAX_DEPTH:
        return _clean(repr(value))
    if isinstance(value, dict):
        return {str(key): _json_safe(item, depth + 1) for key, item in value.items()}
    if isinstance(value, (list, tuple, set, frozenset)):
        return [_json_safe(item, depth + 1) for item in value]
    isoformat = getattr(value, "isoformat", None)
    if callable(isoformat):
        try:
            return str(isoformat())
        except (TypeError, ValueError):
            pass
    return _clean(str(value))


def _sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def _snapshot_digest(payload):
    """A deterministic identity over GATEWAY-OWNED JSON data.

    This is NOT a second implementation of the repository's canonical YAML digest and never stands in
    for one: it hashes a JSON structure this module composed, so that two inspections of an unchanged
    carrier produce byte-identical identifiers and any change produces a different one."""
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":"),
                         ensure_ascii=True).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


_FILE_ATTRIBUTE_REPARSE_POINT = 0x400


def _is_link(path):
    """True for a POSIX symlink AND for a Windows junction / reparse point. `os.path.islink` alone
    misses a junction, which is exactly the indirection an escape would use on this platform."""
    try:
        info = os.lstat(path)
    except (OSError, ValueError):
        return False
    if stat.S_ISLNK(info.st_mode):
        return True
    attributes = getattr(info, "st_file_attributes", 0)
    return bool(attributes & _FILE_ATTRIBUTE_REPARSE_POINT)


def _stat(path):
    try:
        return os.lstat(path)
    except (OSError, ValueError):
        return None


def _read_bytes(path, cap, label, code="content_too_large"):
    """The ONLY byte-reading helper in this module, and the ONLY binary-read call site in it.

    Filesystem access in this engine is exactly two helpers. `_stat` inspects a path and never reads
    a byte; this one performs the read. Binary read mode; size-capped BEFORE the read, and capped
    again on the result so a file that grows between the two cannot exceed the bound."""
    info = _stat(path)
    if info is None or not stat.S_ISREG(info.st_mode):
        raise GatewayRefusal("record_malformed", "%s is not a regular file" % label)
    if info.st_size > cap:
        raise GatewayRefusal(code, "%s exceeds the permitted size for its kind" % label,
                             {"limitBytes": cap})
    with open(path, "rb") as handle:
        data = handle.read(cap + 1)
    if len(data) > cap:
        raise GatewayRefusal(code, "%s exceeds the permitted size for its kind" % label,
                             {"limitBytes": cap})
    return data


def _normcase(path):
    return os.path.normcase(os.path.normpath(path))


def _within(root_real, candidate_real):
    """True when `candidate_real` is the root or lies strictly beneath it. Compared on normalized,
    case-folded absolute paths so a Windows case or separator difference cannot open an escape."""
    root_n = _normcase(root_real)
    cand_n = _normcase(candidate_real)
    if cand_n == root_n:
        return True
    return cand_n.startswith(root_n.rstrip("\\/") + os.sep)


# --- relative-destination grammar ---------------------------------------------------------------
_BAD_SEGMENTS = {"", ".", ".."}


# The destination character grammar, stated explicitly rather than inherited from a diagnostic helper.
# C0 (U+0000-U+001F) and DEL (U+007F) in full - TAB, LF, and CR included.
_DEST_FORBIDDEN_CTRL_RX = re.compile(r"[\x00-\x1f\x7f]")
# Characters that cannot appear in a Windows filename. `:` also carries NTFS alternate-data-stream
# syntax; `?` and `*` are wildcards; `<>|"` are shell/redirection metacharacters.
_DEST_FORBIDDEN_CHARS_RX = re.compile(r'[<>:"|?*]')


# Windows reserved DEVICE names. Opening `NUL` succeeds and yields an empty stream, and the
# reservation survives an extension - `nul.qmd` is the device too - so a receipt destination naming one
# denotes no contained file at all while still passing every traversal and containment test. Screened
# by stem, case-insensitively.
_RESERVED_DEVICE_STEMS = frozenset(
    {"con", "prn", "aux", "nul", "conin$", "conout$"}
    | {"com%d" % n for n in range(1, 10)} | {"lpt%d" % n for n in range(1, 10)})


def _destination_problem(dest, allow_state_root=False):
    """Every way a recorded destination could fail to denote a contained relative file inside this
    carrier. Returns a refusal code from the CLOSED vocabulary, or None.

    This is the READ-side twin of the Course Draft bundle's write-side destination grammar. It is
    deliberately stricter than "does it exist": a destination is rejected on SHAPE before the
    filesystem is consulted at all, so a hostile record never reaches a `join`, an `lstat`, or an
    `open`. No branch returns any part of the destination itself."""
    if not isinstance(dest, str) or not dest.strip():
        return "invalid_field"
    # EVERY C0 control and DEL, including TAB, LF, and CR. `_clean` is a DIAGNOSTIC reducer and is
    # deliberately not reused here: it tolerates \t, \n, and \r, which are exactly the characters a
    # record would use to split a destination across a log line or a response field.
    if _DEST_FORBIDDEN_CTRL_RX.search(dest):
        return "invalid_field"
    # ROOTED SHAPES FIRST, so the code names what the destination actually is. A drive-qualified path
    # contains a colon and an extended-length prefix contains a `?`, so a generic character screen
    # placed ahead of these would report every one of them as `invalid_field` — true, but the least
    # informative of the true things available.
    #
    # A Windows extended-length (\\?\) or device (\\.\) prefix, in either separator form.
    if re.match(r"^[\\/]{2}[?.][\\/]", dest):
        return "absolute_path_rejected"
    if "\\" in dest:
        return "absolute_path_rejected"
    if dest.startswith("/"):
        return "absolute_path_rejected"
    if re.match(r"^[A-Za-z]:", dest):
        return "absolute_path_rejected"
    if dest.startswith("//") or dest.startswith("~"):
        return "absolute_path_rejected"
    # Characters no Windows filename may contain, anywhere a rooted shape has not already explained.
    # The colon is the load-bearing one: `notes/a.qmd:evil` is an NTFS alternate data stream, which
    # traverses nothing, escapes no directory, and still names a different byte stream than the record
    # claims. Screened before any join, lstat, stat, realpath, or open.
    if _DEST_FORBIDDEN_CHARS_RX.search(dest):
        return "invalid_field"
    segments = dest.split("/")
    for segment in segments:
        if segment in _BAD_SEGMENTS:
            return "path_escape"
        if segment.endswith(" ") or segment.endswith("."):
            return "path_escape"
        if segment.split(".", 1)[0].strip().lower() in _RESERVED_DEVICE_STEMS:
            return "path_escape"
    if posixpath.normpath(dest) != dest:
        return "path_escape"
    if segments[0] in NON_ARTIFACT_ROOTS and not allow_state_root:
        return "private_carrier_rejected"
    return None


# ======================================================================================================
# 6. Classification — the closed screen every candidate artifact passes
# ======================================================================================================

# The private-assessment, key, rubric, bank, secure, and solutions vocabulary is NOT restated here:
# it is taken from the shared boundary core (`scripts/_boundary_terms.py`), so the core's private
# lexicon has exactly one home.
#
# What follows is SUPPLEMENTAL, and is declared as such rather than described as "no parallel
# scanner". The shared core answers a different question - what may sit on a public surface - and it
# does not name instructor, student, LMS, or assessment CARRIERS by path token, which is what a
# context provider must screen. These four sets are provider-specific additions layered ON TOP of the
# core; they widen refusal only, never narrow it, and a destination that the core rejects is rejected
# whatever these say.
_INSTRUCTOR_TOKENS = ("instructor", "instructors", "teacher", "teaching-notes", "teacher-guide",
                      "instructor-guide", "facilitator", "answer", "answers", "grading", "grade",
                      "gradebook", "marking", "markscheme", "mark-scheme")
_STUDENT_TOKENS = ("student", "students", "roster", "rosters", "submission", "submissions",
                   "gradebook", "enrollment", "enrolment")
_LMS_TOKENS = ("lms", "canvas", "blackboard", "moodle", "brightspace", "d2l")
_ASSESSMENT_TOKENS = ("exam", "quiz", "quizzes", "test", "midterm", "final-exam", "assessment",
                      "assessments", "rubric", "rubrics", "bank", "item-bank", "secure")


def _tokens_of(dest):
    lowered = dest.lower()
    parts = re.split(r"[^a-z0-9]+", lowered)
    segments = [seg for seg in lowered.split("/") if seg]
    stems = []
    for segment in segments:
        stems.append(segment)
        base = segment.rsplit(".", 1)[0]
        if base != segment:
            stems.append(base)
    return set(parts) | set(stems), lowered


def classify_destination(dest):
    """Classify one recorded destination into the closed data-class vocabulary.

    Returns `(data_class, reason, refusal_code)`. The code travels with the classification so that a
    later `prepare_context` refusal names the ACTUAL cause — an LMS carrier and an unsupported media
    type are different findings and must not collapse into one generic code.

    DEFAULT-DENY: a destination reaches `public-course-material` only by being a plan-bound Course
    Draft lesson page with a supported text extension whose path trips NO private, assessment,
    instructor, student, or LMS signal. Everything else is a non-deliverable class with a stated
    reason. A conservative miss (a legitimately public page whose filename happens to carry a screened
    word) costs one artifact; a permissive miss costs the boundary."""
    tokens, lowered = _tokens_of(dest)
    if bt.path_leaks(dest):
        return (CLASS_PRIVATE_ASSESSMENT,
                "the destination trips the shared boundary core's private-path lexicon",
                "private_carrier_rejected")
    if bt.on_public_render_surface(dest):
        return (CLASS_UNKNOWN,
                "the destination sits on a render or export surface, which is generated output",
                "unknown_classification")
    if tokens & set(_LMS_TOKENS):
        return CLASS_LMS, "the destination names an LMS carrier", "private_carrier_rejected"
    if tokens & set(_STUDENT_TOKENS):
        return (CLASS_STUDENT, "the destination names a student-record carrier",
                "private_carrier_rejected")
    if tokens & set(_INSTRUCTOR_TOKENS):
        return (CLASS_INSTRUCTOR, "the destination names an instructor-material carrier",
                "private_carrier_rejected")
    if tokens & set(_ASSESSMENT_TOKENS):
        return (CLASS_PRIVATE_ASSESSMENT, "the destination names an assessment carrier",
                "private_carrier_rejected")
    extension = posixpath.splitext(lowered)[1]
    if extension not in ARTIFACT_EXTENSIONS:
        return (CLASS_UNKNOWN, "the destination is not a supported Markdown/QMD text artifact",
                "unsupported_media_type")
    return CLASS_PUBLIC_COURSE, "", None


# ======================================================================================================
# 7. Request envelope — parsed to completion before a single file is opened
# ======================================================================================================

_REQUEST_ID_RX = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$")

_TOP_LEVEL_KEYS = ("protocol", "requestId", "operation", "params")
_PARAM_KEYS = {
    "capabilities": (),
    "inspect_course": ("root", "limits", "deadline"),
    "prepare_context": ("root", "artifactId", "expected", "limits", "deadline"),
}
_REQUIRED_PARAMS = {
    "capabilities": (),
    "inspect_course": ("root",),
    "prepare_context": ("root", "artifactId", "expected"),
}
_LIMIT_KEYS = ("maxInventoryItems", "maxContentBytes")
_DEADLINE_KEYS = ("seconds",)
_ROOT_KEYS = ("kind", "value")
_EXPECTED_KEYS = ("courseSnapshotId", "artifactSha256")
_ROOT_KINDS = ("localPath", "fileUri")

# Names a caller might reach for to smuggle a path in. Naming them explicitly turns a generic
# "unknown key" into the honest refusal that says what was attempted.
_PATH_SUBSTITUTION_KEYS = frozenset({
    "path", "artifactPath", "file", "filePath", "target", "targetPath", "uri", "url", "href",
    "relativePath", "dest", "destination", "source", "sourcePath", "artifactUri", "location",
})


def _reject_unknown_keys(mapping, allowed, where):
    extra = [k for k in mapping if k not in allowed]
    if not extra:
        return
    smuggled = sorted(set(extra) & _PATH_SUBSTITUTION_KEYS)
    if smuggled:
        raise GatewayRefusal(
            "caller_supplied_path_rejected",
            "%s carries caller-supplied path key(s) %s; an artifact is addressed only by an "
            "artifactId this gateway itself issued" % (where, ", ".join(smuggled)))
    raise GatewayRefusal("unknown_key",
                         "%s carries unknown key(s) %s" % (where, ", ".join(sorted(extra))))


def _require_mapping(value, where):
    if not isinstance(value, dict):
        raise GatewayRefusal("invalid_field", "%s must be an object" % where)
    return value


def _bounded_int(mapping, key, default, ceiling, where):
    if key not in mapping:
        return default
    value = mapping[key]
    if isinstance(value, bool) or not isinstance(value, int):
        raise GatewayRefusal("invalid_field", "%s.%s must be an integer" % (where, key))
    if value < 1:
        raise GatewayRefusal("invalid_field", "%s.%s must be positive" % (where, key))
    if value > ceiling:
        raise GatewayRefusal("limit_exceeded",
                             "%s.%s exceeds the gateway ceiling" % (where, key),
                             {"ceiling": ceiling})
    return value


def _hex64(value, where):
    if not isinstance(value, str) or not re.match(r"^[0-9a-f]{64}$", value):
        raise GatewayRefusal("invalid_field", "%s must be a lowercase 64-character SHA-256 hex digest"
                             % where)
    return value


def _hex32(value, where):
    if not isinstance(value, str) or not re.match(r"^[0-9a-f]{32}$", value):
        raise GatewayRefusal("invalid_field", "%s must be a lowercase 32-character identifier" % where)
    return value


def _percent_decode(text):
    """Strict percent-decoding for a `file:` URI.

    An encoded separator is REFUSED rather than decoded: `%2f` and `%5c` exist in a hostile URI for
    exactly one reason, and decoding them here would hand a traversal to the path layer."""
    out = bytearray()
    index = 0
    while index < len(text):
        char = text[index]
        if char != "%":
            out.extend(char.encode("utf-8"))
            index += 1
            continue
        chunk = text[index + 1:index + 3]
        if len(chunk) != 2 or not re.match(r"^[0-9A-Fa-f]{2}$", chunk):
            raise GatewayRefusal("invalid_field", "root.value carries a malformed percent-escape")
        byte = int(chunk, 16)
        if byte in (0x2F, 0x5C, 0x00):
            raise GatewayRefusal("path_escape",
                                 "root.value percent-encodes a path separator or NUL")
        out.append(byte)
        index += 3
    try:
        return out.decode("utf-8")
    except UnicodeDecodeError:
        raise GatewayRefusal("invalid_field", "root.value does not percent-decode to UTF-8")


def _file_uri_to_path(value):
    if not value.startswith("file:///"):
        raise GatewayRefusal("invalid_field",
                             "root.value must be an absolute file URI beginning file:///")
    if "?" in value or "#" in value:
        raise GatewayRefusal("invalid_field", "root.value carries a query or fragment")
    body = _percent_decode(value[len("file://"):])
    if re.match(r"^/[A-Za-z]:(/|$)", body):
        body = body[1:]
    return body.replace("/", os.sep) if os.sep != "/" else body


def parse_request(payload):
    """Parse and validate the envelope COMPLETELY. Returns a plain dict; raises `GatewayRefusal`.

    Nothing here touches the filesystem. The operation, the limits, and the deadline are fixed before
    any byte of any course file is read, which is what makes it structurally impossible for read
    content to influence operation selection."""
    request = _require_mapping(payload, "the request")
    _reject_unknown_keys(request, _TOP_LEVEL_KEYS, "the request")
    for field in _TOP_LEVEL_KEYS:
        if field not in request:
            raise GatewayRefusal("missing_field", "the request omits %r" % field)

    protocol = request["protocol"]
    if not isinstance(protocol, str):
        raise GatewayRefusal("invalid_field", "request.protocol must be a string")
    if protocol not in SUPPORTED_PROTOCOLS:
        raise GatewayRefusal("unsupported_protocol",
                             "this gateway speaks only %s" % ", ".join(SUPPORTED_PROTOCOLS))

    request_id = request["requestId"]
    if not isinstance(request_id, str) or not _REQUEST_ID_RX.match(request_id):
        raise GatewayRefusal("invalid_field",
                             "request.requestId must match [A-Za-z0-9][A-Za-z0-9._:-]{0,127}")

    operation = request["operation"]
    if not isinstance(operation, str):
        raise GatewayRefusal("invalid_field", "request.operation must be a string")
    if operation not in OPERATIONS:
        raise GatewayRefusal("unknown_operation",
                             "supported operations are %s" % ", ".join(OPERATIONS))

    params = _require_mapping(request["params"], "request.params")
    _reject_unknown_keys(params, _PARAM_KEYS[operation], "request.params for %s" % operation)
    for field in _REQUIRED_PARAMS[operation]:
        if field not in params:
            raise GatewayRefusal("missing_field",
                                 "request.params for %s omits %r" % (operation, field))

    parsed = {"protocol": protocol, "requestId": request_id, "operation": operation,
              "limits": {"maxInventoryItems": DEFAULT_MAX_INVENTORY_ITEMS,
                         "maxContentBytes": DEFAULT_MAX_CONTENT_BYTES},
              "deadlineSeconds": DEFAULT_DEADLINE_SECONDS}

    if "limits" in params:
        limits = _require_mapping(params["limits"], "request.params.limits")
        _reject_unknown_keys(limits, _LIMIT_KEYS, "request.params.limits")
        parsed["limits"]["maxInventoryItems"] = _bounded_int(
            limits, "maxInventoryItems", DEFAULT_MAX_INVENTORY_ITEMS, CEILING_MAX_INVENTORY_ITEMS,
            "request.params.limits")
        parsed["limits"]["maxContentBytes"] = _bounded_int(
            limits, "maxContentBytes", DEFAULT_MAX_CONTENT_BYTES, CEILING_MAX_CONTENT_BYTES,
            "request.params.limits")

    if "deadline" in params:
        deadline = _require_mapping(params["deadline"], "request.params.deadline")
        _reject_unknown_keys(deadline, _DEADLINE_KEYS, "request.params.deadline")
        if "seconds" not in deadline:
            raise GatewayRefusal("missing_field", "request.params.deadline omits 'seconds'")
        seconds = deadline["seconds"]
        if isinstance(seconds, bool) or not isinstance(seconds, (int, float)):
            raise GatewayRefusal("invalid_field", "request.params.deadline.seconds must be a number")
        if not (0 < float(seconds) <= CEILING_DEADLINE_SECONDS):
            raise GatewayRefusal("limit_exceeded",
                                 "request.params.deadline.seconds must be within (0, %g]"
                                 % CEILING_DEADLINE_SECONDS,
                                 {"ceiling": CEILING_DEADLINE_SECONDS})
        parsed["deadlineSeconds"] = float(seconds)

    if operation in ("inspect_course", "prepare_context"):
        root = _require_mapping(params["root"], "request.params.root")
        _reject_unknown_keys(root, _ROOT_KEYS, "request.params.root")
        for field in _ROOT_KEYS:
            if field not in root:
                raise GatewayRefusal("missing_field", "request.params.root omits %r" % field)
        kind = root["kind"]
        if kind not in _ROOT_KINDS:
            raise GatewayRefusal("unknown_enum_value",
                                 "request.params.root.kind must be one of %s" % ", ".join(_ROOT_KINDS))
        value = root["value"]
        if not isinstance(value, str) or not value.strip():
            raise GatewayRefusal("invalid_field", "request.params.root.value must be a non-empty string")
        if "\x00" in value:
            raise GatewayRefusal("invalid_field", "request.params.root.value carries a NUL byte")
        if len(value) > 4096:
            raise GatewayRefusal("limit_exceeded", "request.params.root.value is too long")
        parsed["rootKind"] = kind
        parsed["rootValue"] = value

    if operation == "prepare_context":
        artifact_id = params["artifactId"]
        parsed["artifactId"] = _hex32(artifact_id, "request.params.artifactId")
        expected = _require_mapping(params["expected"], "request.params.expected")
        _reject_unknown_keys(expected, _EXPECTED_KEYS, "request.params.expected")
        for field in _EXPECTED_KEYS:
            if field not in expected:
                raise GatewayRefusal("missing_field", "request.params.expected omits %r" % field)
        parsed["expectedCourseSnapshotId"] = _hex32(expected["courseSnapshotId"],
                                                    "request.params.expected.courseSnapshotId")
        parsed["expectedArtifactSha256"] = _hex64(expected["artifactSha256"],
                                                  "request.params.expected.artifactSha256")
    return parsed


# ======================================================================================================
# 8. Deadline
# ======================================================================================================

class Deadline:
    def __init__(self, seconds):
        self._limit = float(seconds)
        self._start = time.monotonic()

    def check(self, stage):
        if time.monotonic() - self._start > self._limit:
            raise GatewayRefusal("deadline_expired",
                                 "the declared deadline expired during %s" % stage)


# ======================================================================================================
# 9. Root resolution and carrier recognition
# ======================================================================================================

def _root_shape_problem(path):
    """Reject a non-local or non-denoting root SHAPE. Returns a refusal code, or None.

    Ordering is the point. This runs before `isabs`, before `lstat`, before `realpath`, before `stat`,
    and before any `open` - so a UNC, device, or extended-length root never reaches a syscall at all.
    That matters beyond containment: on Windows, merely stat-ing a UNC path initiates an SMB
    connection, which would make `networkUsed: false` false. The only way to keep that guarantee is to
    refuse the shape before touching it.

    On Windows the rule is POSITIVE, not a denylist: only a fully qualified LOCAL DRIVE root is
    accepted - a drive letter, a colon, then a separator. A drive-relative form and a separator-rooted
    form with no drive letter are both rooted on the process's current drive, which is process state
    rather than a location, so both are refused with everything else. This mirrors the Course Draft
    kernel's own target-root screening (scripts/_course_draft.py, drive-relative and UNC refusals)."""
    if not isinstance(path, str) or not path.strip():
        return "unsupported_root"
    if _DEST_FORBIDDEN_CTRL_RX.search(path):
        return "invalid_field"
    normalized = path.replace("\\", "/")
    # Extended-length (\\?\) and device (\\.\) namespaces, in either separator form.
    if re.match(r"^//[?.]/", normalized):
        return "unsupported_root"
    # UNC / network share, in either separator form.
    if normalized.startswith("//"):
        return "unsupported_root"
    for segment in [seg for seg in normalized.split("/") if seg]:
        if segment.split(".", 1)[0].strip().lower() in _RESERVED_DEVICE_STEMS:
            return "unsupported_root"
    if os.name == "nt":
        if not re.match(r"^[A-Za-z]:[\\/]", path):
            # Covers the drive-relative form (`C:notes`), the drive-rooted forms (`\root`, `/root`),
            # and anything else that is not a fully qualified local drive path.
            return "unsupported_root"
        # A wildcard or stream character is as wrong in a root as in a destination.
        if re.search(r'[<>"|?*]', path[2:]) or ":" in path[2:]:
            return "unsupported_root"
    return None


def _ancestors(path):
    """Every directory from `path` up to its anchor, inclusive. A local mirror of the Course Draft
    kernel's own ancestor walk; reimplemented rather than imported because the module that owns it is
    write-capable and this engine imports no such module."""
    out, current = [], os.path.abspath(path)
    while True:
        out.append(current)
        parent = os.path.dirname(current)
        if parent == current:
            return out
        current = parent


def _root_indirection_problem(path):
    """Refuse a root reached THROUGH a symlink, junction, or reparse point at any existing ancestor.

    Checking only the final component is not enough: `D:/link/course` can be a perfectly ordinary
    directory whose PARENT redirects somewhere else entirely, so the root a caller named and the root
    the filesystem hands back are different places. This mirrors the Course Draft kernel's target-root
    rule at scripts/_course_draft.py - refuse a link-like existing ancestor, then require the resolved
    real path to equal the requested absolute path."""
    absolute = os.path.abspath(path)
    for ancestor in _ancestors(absolute):
        if _stat(ancestor) is not None and _is_link(ancestor) \
                and os.path.realpath(ancestor) != ancestor:
            return "link_rejected"
    if _normcase(os.path.realpath(absolute)) != _normcase(absolute):
        return "link_rejected"
    return None


def _resolve_root(kind, value):
    path = _file_uri_to_path(value) if kind == "fileUri" else value
    shape = _root_shape_problem(path)
    if shape is not None:
        raise GatewayRefusal(shape,
                             "the selected root is not a local, contained, addressable directory; a "
                             "UNC, network-share, device, extended-length, drive-relative, or "
                             "reserved-device root is refused before any filesystem access")
    if not os.path.isabs(path):
        raise GatewayRefusal("unsupported_root", "the selected root must be an absolute location")
    if _is_link(path):
        raise GatewayRefusal("link_rejected",
                             "the selected root is a symlink, junction, or reparse point")
    indirection = _root_indirection_problem(path)
    if indirection is not None:
        raise GatewayRefusal(indirection,
                             "the selected root is reached through a symlink, junction, or reparse "
                             "point, so the root named and the root resolved are different places")
    real = os.path.realpath(path)
    info = _stat(real)
    if info is None or not stat.S_ISDIR(info.st_mode):
        raise GatewayRefusal("unsupported_root", "the selected root is not an existing directory")
    return real


def _root_ref(root_real):
    """An opaque, stable reference to a root. It lets a client correlate two responses about the same
    carrier WITHOUT ever learning an absolute path."""
    return _sha256_bytes(_normcase(root_real).encode("utf-8", "surrogatepass"))[:16]


def _resolve_inside(root_real, relative, label, governed_state=False):
    """Join a RECORDED relative destination onto the root and prove containment.

    Shape is screened first, then every component from the root down is swept for a link, then the
    fully resolved path is proved to lie inside the resolved root. A caller-supplied path never
    reaches this function: `relative` always comes from a governed record or from this module's own
    fixed constants.

    `governed_state` is set ONLY for this module's own fixed `_state/course_draft/...` constants —
    the three permitted governance records and the two lifecycle markers. It relaxes exactly one
    rule (the `_state` first-segment screen) and nothing else, and it is unreachable from any
    caller-supplied or record-supplied value: every such value goes through the default path, where
    a `_state` destination is refused as a private carrier."""
    if governed_state and relative not in (PERMITTED_STATE_READS + UNSETTLED_MARKERS):
        raise AssertionError("governed-state resolution attempted for an unlisted path")
    problem = _destination_problem(relative, allow_state_root=governed_state)
    if problem is not None:
        raise GatewayRefusal(problem, "%s declares an unusable destination" % label)
    current = root_real
    for segment in relative.split("/"):
        current = os.path.join(current, segment)
        if _is_link(current):
            raise GatewayRefusal("link_rejected",
                                 "%s traverses a symlink, junction, or reparse point" % label)
    resolved = os.path.realpath(current)
    if not _within(root_real, resolved):
        raise GatewayRefusal("path_escape", "%s resolves outside the selected root" % label)
    return current


def _read_state_record(root_real, relative, schema, label):
    if relative not in PERMITTED_STATE_READS:
        raise AssertionError("attempted a private-state read outside the permitted set")
    path = _resolve_inside(root_real, relative, label, governed_state=True)
    info = _stat(path)
    if info is None or not stat.S_ISREG(info.st_mode):
        raise GatewayRefusal("unrecognized_carrier",
                             "the selected root does not carry the governed record %s" % label)
    raw = _read_bytes(path, MAX_RECORD_BYTES, "the governed record %s" % label, "record_malformed")
    record = _load_record(raw, label)
    if record.get("schema_type") != schema:
        # The DECLARED value is deliberately not echoed, not even reduced through `_clean`. A record
        # this gateway has already decided is malformed is attacker-controlled data, and a reducer is
        # a bound on length and shape - not a licence to return a fragment of a record body. The
        # caller learns which fixed record was read and which schema was expected, both of which are
        # constants of this gateway; it learns nothing about what the file said.
        raise GatewayRefusal("record_version_unsupported",
                             "the governed record does not declare the expected schema",
                             {"recordRef": label, "expectedSchema": schema,
                              "declaredValueEchoed": False})
    return record


def recognize_carrier(root_real, deadline):
    """Recognize the ONE supported carrier, or refuse. No permissive branch, no fallback discovery.

    What is enforced here is exactly `SAFETY_PROJECTION` - the closed, safety-critical subset of
    current Course Draft authority that decides whether reading one public page out of this carrier is
    safe. It is NOT canonical Course Draft validation, and this function must never be described as
    such: the authoritative validators are named in the projection and are deliberately not imported,
    because importing them would pull write-capable Authoring modules into a read-only surface."""
    deadline.check("carrier recognition")

    for marker in UNSETTLED_MARKERS:
        marker_path = _resolve_inside(root_real, marker, "the lifecycle marker %s" % marker,
                                      governed_state=True)
        if _stat(marker_path) is not None:
            raise GatewayRefusal("unsettled_lifecycle",
                                 "the carrier's own production lifecycle is unsettled; the Course "
                                 "Draft kernel owns its settlement and a context provider must not "
                                 "read a tree mid-transaction")

    receipt = _read_state_record(root_real, RECEIPT_REL, RECEIPT_SCHEMA, RECEIPT_REL)
    deadline.check("carrier recognition")
    plan = _read_state_record(root_real, PLAN_REL, PLAN_SCHEMA, PLAN_REL)
    deadline.check("carrier recognition")
    approval = _read_state_record(root_real, APPROVAL_REL, APPROVAL_SCHEMA, APPROVAL_REL)
    deadline.check("carrier recognition")

    if str(receipt.get("kernel_version")) != CARRIER_KERNEL_VERSION:
        raise GatewayRefusal("record_version_unsupported",
                             "this gateway recognizes Course Draft kernel %s only"
                             % CARRIER_KERNEL_VERSION)
    if str(receipt.get("runbook_ref")) != CARRIER_RUNBOOK_REF:
        raise GatewayRefusal("record_version_unsupported",
                             "the receipt does not name the Course Draft runbook")
    if str(plan.get("kernel_version")) != CARRIER_KERNEL_VERSION:
        raise GatewayRefusal("record_version_unsupported",
                             "the approved plan does not pin Course Draft kernel %s"
                             % CARRIER_KERNEL_VERSION)

    recorded_root = receipt.get("course_root")
    if not isinstance(recorded_root, str) or not recorded_root.strip():
        raise GatewayRefusal("record_malformed", "the receipt records no course root")
    if _normcase(recorded_root.replace("/", os.sep)) != _normcase(root_real):
        raise GatewayRefusal("course_root_mismatch",
                             "the receipt's recorded course root is not the selected root; a moved, "
                             "copied, or relocated draft is not the governed draft its records "
                             "describe")

    approval_target = approval.get("target_root")
    if not isinstance(approval_target, str) or \
            _normcase(approval_target.replace("/", os.sep)) != _normcase(root_real):
        raise GatewayRefusal("record_conflict",
                             "the approval's target root is not the selected root")

    plan_target = plan.get("target_root")
    if isinstance(plan_target, str) and plan_target.strip() and \
            _normcase(plan_target.replace("/", os.sep)) != _normcase(root_real):
        raise GatewayRefusal("record_conflict",
                             "the approved plan's target root is not the selected root")

    # --- cross-record agreement (bind, do not absorb) ---------------------------------------------
    receipt_plan = receipt.get("plan") if isinstance(receipt.get("plan"), dict) else {}
    receipt_approval = receipt.get("approval") if isinstance(receipt.get("approval"), dict) else {}
    for label, left, right in (
            ("plan id", receipt_plan.get("plan_id"), plan.get("plan_id")),
            ("plan digest", receipt_plan.get("plan_digest"), approval.get("plan_digest")),
            ("approval id", receipt_approval.get("approval_id"), approval.get("approval_id")),
            ("approval scope", receipt_approval.get("scope"), approval.get("scope")),
            ("course title", receipt.get("course"), (plan.get("course") or {}).get("title")
             if isinstance(plan.get("course"), dict) else None),
            ("course title", approval.get("course"), (plan.get("course") or {}).get("title")
             if isinstance(plan.get("course"), dict) else None)):
        if left is None or right is None or str(left) != str(right):
            raise GatewayRefusal("record_conflict",
                                 "the governed records disagree on %s" % label)

    # --- the recorded human decision, projected exactly --------------------------------------------
    if " ".join(str(approval.get("approval_question") or "").split()) != APPROVAL_QUESTION:
        raise GatewayRefusal("record_conflict",
                             "the approval does not record the one governed approval question; a "
                             "different question is a different decision")
    if str(approval.get("response")) != APPROVAL_RESPONSE:
        raise GatewayRefusal("record_conflict",
                             "the approval record does not carry an affirmative response")
    if str(approval.get("scope")) != APPROVAL_SCOPE:
        raise GatewayRefusal("record_conflict",
                             "the approval scope is not the one governed scope")
    if approval.get("decision_source") not in APPROVAL_DECISION_SOURCES:
        raise GatewayRefusal("record_conflict",
                             "the approval's decision source is not one this path recognizes")
    covers = approval.get("covers")
    if not isinstance(covers, list) or sorted(str(c) for c in covers) != sorted(APPROVAL_COVERS):
        raise GatewayRefusal("record_conflict",
                             "the approval does not cover exactly the four governed acts; a wider or "
                             "narrower cover is a different decision")
    if not APPROVAL_ID_RX.match(str(approval.get("approval_id") or "")):
        raise GatewayRefusal("record_conflict",
                             "the approval id is outside the safe governed vocabulary")
    if not SUMMARY_REF_RX.match(str(approval.get("summary_ref") or "")):
        raise GatewayRefusal("record_conflict",
                             "the approval does not name a digest-scoped summary document")
    for field in ("plan_digest", "summary_sha256"):
        if not re.match(r"^[0-9a-f]{64}$", str(approval.get(field) or "")):
            raise GatewayRefusal("record_conflict",
                                 "the approval's %s binding is not a 64-hex digest" % field)
    if str(approval.get("summary_ref")) != \
            "approval_summary.%s.md" % str(approval.get("plan_digest"))[:12]:
        raise GatewayRefusal("record_conflict",
                             "the approval names a summary outside its own plan-digest scope, so it "
                             "binds a document belonging to another plan")
    if not str(approval.get("plan_ref") or "").strip():
        raise GatewayRefusal("record_conflict", "the approval names no resolved-plan document")

    # A REVOKED approval is not a lesser approval; it is the absence of one.
    if approval.get("revoked") is True:
        raise GatewayRefusal("record_conflict",
                             "the approval this carrier rests on has been revoked")
    if approval.get("revoked") not in (None, False):
        raise GatewayRefusal("record_conflict",
                             "the approval's revocation flag is neither true nor false")

    # --- the negative space, required key by key ---------------------------------------------------
    # An ABSENT denial is not a denial. Checking only the values that happen to be present would let a
    # record deny nine authorities, omit the tenth, and pass.
    grants = approval.get("grants_no_authority")
    if not isinstance(grants, dict):
        raise GatewayRefusal("record_conflict",
                             "the approval carries no negative-authority block")
    for key in APPROVAL_NO_AUTHORITY_KEYS:
        if key not in grants:
            raise GatewayRefusal("record_conflict",
                                 "the approval's negative-authority block omits a required denial, "
                                 "and an absent denial is not a denial")
        if grants.get(key) is not False:
            raise GatewayRefusal("record_conflict",
                                 "the approval asserts an authority this path does not have")
    for key in sorted(set(grants) - set(APPROVAL_NO_AUTHORITY_KEYS)):
        if grants.get(key):
            raise GatewayRefusal("record_conflict",
                                 "the approval's denial block carries a true claim, which reads as an "
                                 "authority claim hiding inside the denial")
    for key in APPROVAL_FORBIDDEN_CLAIMS:
        if approval.get(key):
            raise GatewayRefusal("record_conflict",
                                 "the approval asserts a capability this path has no way to honour")

    # --- the draft-only ceiling, key by key --------------------------------------------------------
    for owner, record in (("the receipt", receipt), ("the approved plan", plan)):
        ceiling = record.get("ceiling")
        if not isinstance(ceiling, dict):
            raise GatewayRefusal("record_conflict",
                                 "%s carries no draft-only ceiling" % owner)
        for key in CEILING_KEYS:
            if ceiling.get(key) is not True:
                raise GatewayRefusal("record_conflict",
                                     "%s does not carry the complete all-true draft-only ceiling"
                                     % owner)

    # --- the receipt's own authority bindings ------------------------------------------------------
    authority = receipt.get("authority_source")
    if not isinstance(authority, dict):
        raise GatewayRefusal("record_malformed",
                             "the receipt records no canonical authority source")
    for key in RECEIPT_AUTHORITY_KEYS:
        if not str(authority.get(key) or "").strip():
            raise GatewayRefusal("record_malformed",
                                 "the receipt's authority source omits a required binding")

    staged = receipt.get("staged_pages")
    if not isinstance(staged, list):
        raise GatewayRefusal("record_malformed", "the receipt carries no staged-page inventory")
    return {"receipt": receipt, "plan": plan, "approval": approval}


# ======================================================================================================
# 10. Typed projection - the allowlist that actually decides what leaves this repository
# ======================================================================================================
#
# `_json_safe` (section 5) is a SERIALIZATION safety net and nothing more: it guarantees the response
# can be encoded. It is NOT a privacy or schema control, and must never be relied on as one - it
# happily recurses a nested mapping into the response, which is exactly how a whole private record
# would escape through a field that was supposed to hold a short string.
#
# The real control is here. Every projected value passes a projector that fixes its TYPE, its
# vocabulary where one exists, its length ceiling, and its control/path-shape policy. A value of the
# wrong shape - a mapping or a list where a scalar belongs - does not get coerced, flattened, or
# copied: it projects as `unknown`. Fail-closed, one field at a time.

MAX_PROJECTED_TEXT = 240          # the Course Draft display-text ceiling
MAX_PROJECTED_ID = 128
MAX_PROJECTED_ROLE = 64
_PROJECT_CTRL_RX = re.compile(r"[\x00-\x1f\x7f]")
# A drive-qualified, UNC, or rooted shape has no business in a projected scalar. The lookbehind keeps
# a URL scheme (`https://`) from reading as a drive letter.
_PROJECT_PATH_RX = re.compile(r"(?:(?<![A-Za-z0-9])[A-Za-z]:[\\/])|(?:\\\\)|(?:^/)|(?:^\\)")
_DATE_RX = re.compile(r"^\d{4}-\d{2}-\d{2}(?:[T ]\d{2}:\d{2}(?::\d{2})?)?$")
_SLUG_PROJECT_RX = re.compile(r"^[a-z0-9][a-z0-9-]{0,63}$")
_PROFILE_REF_RX = re.compile(r"^(?:template_profile|control_profile):[a-z0-9][a-z0-9_]{0,95}$")
_VERSION_RX = re.compile(r"^[0-9]+(?:\.[0-9]+){0,3}$")


def _unknown():
    return {"status": ST_UNKNOWN, "value": None}


def _known(value):
    return {"status": ST_KNOWN, "value": value}


def project_text(value, ceiling=MAX_PROJECTED_TEXT):
    """A bounded, single-line, path-shape-free scalar string, or `unknown`.

    A mapping or a list here is NOT flattened into prose - that is how a record body leaks. It is a
    type error in the record, and the field says so."""
    if isinstance(value, (dict, list, tuple, set, frozenset)) or isinstance(value, bool):
        return _unknown()
    if value is None:
        return {"status": ST_MISSING, "value": None}
    if not isinstance(value, str):
        return _unknown()
    text = value.strip()
    if not text:
        return {"status": ST_MISSING, "value": None}
    if _PROJECT_CTRL_RX.search(text) or _PROJECT_PATH_RX.search(text) or len(text) > ceiling:
        return _unknown()
    return _known(text)


def project_display_text(value, ceiling=MAX_PROJECTED_TEXT):
    """The bare bounded string a display field carries, or None. Same rules as `project_text`."""
    projected = project_text(value, ceiling)
    return projected["value"] if projected["status"] == ST_KNOWN else None


def project_slug(value):
    projected = project_text(value, MAX_PROJECTED_ID)
    if projected["status"] != ST_KNOWN or not _SLUG_PROJECT_RX.match(projected["value"]):
        return None
    return projected["value"]


def project_enum(value, vocabulary):
    if not isinstance(value, str):
        return _unknown()
    text = value.strip()
    if text not in vocabulary:
        return _unknown()
    return _known(text)


def project_int(value, low, high):
    if isinstance(value, bool) or not isinstance(value, int):
        if value is None:
            return {"status": ST_MISSING, "value": None}
        return _unknown()
    if value < low or value > high:
        return _unknown()
    return _known(value)


def project_bool(value):
    if value is None:
        return {"status": ST_MISSING, "value": None}
    if not isinstance(value, bool):
        return _unknown()
    return _known(value)


def project_date(value):
    """A calendar date or timestamp in an unambiguous ISO shape.

    YAML resolves a bare date into a `date` object, so the ISO form is taken from the object rather
    than from `str()` of whatever type happened to arrive."""
    if value is None:
        return {"status": ST_MISSING, "value": None}
    isoformat = getattr(value, "isoformat", None)
    if callable(isoformat) and not isinstance(value, str):
        try:
            value = isoformat()
        except (TypeError, ValueError):
            return _unknown()
    if not isinstance(value, str):
        return _unknown()
    text = value.strip()
    if not _DATE_RX.match(text):
        return _unknown()
    return _known(text)


def project_pattern(value, pattern, ceiling=MAX_PROJECTED_ID):
    projected = project_text(value, ceiling)
    if projected["status"] != ST_KNOWN or not pattern.match(projected["value"]):
        return _unknown()
    return projected


def project_agreeing(left, right, projector):
    """One fact drawn from two governed records, each projected FIRST and then compared.

    Projecting before comparing matters: two differently-typed values that both project to `unknown`
    are not a conflict about the course, and a raw comparison would report one."""
    left_p, right_p = projector(left), projector(right)
    if left_p["status"] == ST_MISSING and right_p["status"] == ST_MISSING:
        return {"status": ST_MISSING, "value": None}
    if left_p["status"] == ST_UNKNOWN or right_p["status"] == ST_UNKNOWN:
        return _unknown()
    if left_p["status"] == ST_MISSING:
        return right_p
    if right_p["status"] == ST_MISSING:
        return left_p
    if left_p["value"] != right_p["value"]:
        # The disagreement is preserved as a conflict, but the DISAGREEING VALUES are not echoed:
        # the caller learns the records disagree, not what either of them said.
        return {"status": ST_CONFLICT, "value": None}
    return left_p


def _opaque_ref(value):
    if not isinstance(value, str) or not value.strip():
        return None
    return _sha256_bytes(value.encode("utf-8"))[:16]


# The v0.1 first slice: the minimum an operator needs to recognize which carrier they are looking at
# and decide whether to inspect it. Course PROSE - audience, course intent, contact pattern - was
# removed: none of it identifies a carrier, all of it is unbounded authored text, and a context
# provider that ships prose nobody selected is doing the thing this gateway exists not to do.
def project_metadata(records):
    """Project SAFE course metadata through the typed allowlist.

    No approval, operator, or recorder identity crosses this boundary, and no absolute path, plan
    digest, record body, or authored course prose does either. Bibliographic author/organisation
    attribution is NOT projected here - it belongs to source-use evidence, where it is bounded and
    labelled as what it is."""
    receipt, plan, approval = records["receipt"], records["plan"], records["approval"]
    course = plan.get("course") if isinstance(plan.get("course"), dict) else {}
    facts = plan.get("syllabus_facts") if isinstance(plan.get("syllabus_facts"), dict) else {}
    calendar = facts.get("calendar") if isinstance(facts.get("calendar"), dict) else {}
    units = plan.get("units") if isinstance(plan.get("units"), list) else None
    site = plan.get("site_presentation") if isinstance(plan.get("site_presentation"), dict) else {}
    baseline = plan.get("instructional_baseline") \
        if isinstance(plan.get("instructional_baseline"), dict) else {}
    revision = receipt.get("revision") if isinstance(receipt.get("revision"), dict) else {}
    render = receipt.get("render") if isinstance(receipt.get("render"), dict) else {}

    return {
        "projectKind": _known(PROJECT_KIND),
        "courseTitle": project_agreeing(receipt.get("course"), course.get("title"), project_text),
        "courseId": project_text(course.get("course_id"), MAX_PROJECTED_ID),
        "credits": project_agreeing(course.get("credits"), facts.get("credit_hours"),
                                    lambda v: project_int(v, 0, 24)),
        "term": project_text(facts.get("term"), MAX_PROJECTED_ID),
        "deliveryPattern": project_enum(facts.get("delivery_pattern"), PLAN_DELIVERY_PATTERNS),
        "calendarStart": project_date(calendar.get("start_date")),
        "calendarEnd": project_date(calendar.get("end_date")),
        "unitCount": project_agreeing(calendar.get("unit_count"),
                                      len(units) if units is not None else None,
                                      lambda v: project_int(v, 0, 400)),
        "kernelVersion": project_pattern(receipt.get("kernel_version"), _VERSION_RX),
        "revisionSeq": project_int(revision.get("revision_seq"), 1, 100000),
        "producedOn": project_date(receipt.get("produced_on")),
        "sitePresentationProfile": project_pattern(site.get("profile"), _PROFILE_REF_RX),
        "sitePresentationVersion": project_pattern(site.get("version"), _VERSION_RX),
        "instructionalBaselineProfile": project_pattern(baseline.get("profile"), _PROFILE_REF_RX),
        "instructionalBaselineVersion": project_pattern(baseline.get("version"), _VERSION_RX),
        "approvalScope": project_enum(approval.get("scope"), (APPROVAL_SCOPE,)),
        "approvalRef": project_pattern(_opaque_ref(approval.get("approval_id")),
                                       re.compile(r"^[0-9a-f]{16}$")),
        "planRef": project_pattern(_opaque_ref(plan.get("plan_id")), re.compile(r"^[0-9a-f]{16}$")),
        "localPreviewPerformed": project_bool(render.get("performed") if render else None),
        "draftOnly": _known(True),
        "publicationAuthority": _known("none"),
        "releaseAuthority": _known("human-reserved"),
    }


# ======================================================================================================
# 11. Source-use evidence (never a rights determination)
# ======================================================================================================

_HOST_RX = re.compile(r"^(?:\[[0-9A-Fa-f:.]{2,45}\]|[A-Za-z0-9](?:[A-Za-z0-9._-]{0,251}[A-Za-z0-9])?)"
                      r"(?::[0-9]{1,5})?$")


def strict_https_problem(url):
    """Everything wrong with a declared source URL. Returns a reason, or None.

    Parsed by hand rather than with `urllib.parse`: the engine imports nothing from a
    network-capable package, and `urlsplit` is also famously forgiving in exactly the places that
    matter here. The load-bearing rule is USERINFO. `https://openintro.org@evil.example/x` reads, to
    a human skimming a record or a response, as the source it names; the host it actually addresses
    is `evil.example`. Any credential-shaped authority is refused outright rather than normalized."""
    if not isinstance(url, str):
        return "a declared source URL is not a string"
    text = url.strip()
    if not text:
        return "a declared source URL is empty"
    if _DEST_FORBIDDEN_CTRL_RX.search(text) or " " in text:
        return "a declared source URL carries a control character or a space"
    if not text.lower().startswith("https://"):
        return "a declared source URL is not HTTPS"
    remainder = text[len("https://"):]
    authority = re.split(r"[/?#]", remainder, 1)[0]
    if not authority:
        return "a declared source URL carries no host"
    if "@" in authority:
        return ("a declared source URL carries userinfo before its host, so the address it displays "
                "and the address it reaches are not the same")
    if "\\" in authority or authority.startswith("[") != authority.endswith("]") \
            and authority.count("[") + authority.count("]") > 0:
        return "a declared source URL carries a malformed authority"
    if not _HOST_RX.match(authority):
        return "a declared source URL carries a malformed host"
    return None


# --- external-source correspondence: the CURRENT v3 rule, restated verbatim -----------------------
#
# The owner of this rule is scripts/_course_draft.py (_URL_PARTS_RX, _remove_dot_segments,
# _canonical_url, _matches_approved_source). It is RESTATED here rather than imported, for the same
# reason as every other borrowed constant in this file: that module is write-capable and this engine
# imports no such module. The focused validator drives a differential matrix against the owner's own
# helpers, so a divergence is a test failure rather than a silent second opinion.
#
# An earlier revision of this gateway diverged in two ways that both mattered. It DISCARDED the query,
# so `?edition=2` and `?edition=3` were the same destination and an approved source covered a page
# nobody approved. And it did not remove dot segments, so `/a/b/../../outside` looked like a
# descendant of `/a` while addressing something outside it entirely.
_URL_PARTS_RX = re.compile(r"^(https?)://([^/?#]+)([^?#]*)(?:\?([^#]*))?(?:#.*)?$", re.I)


def _remove_dot_segments(path):
    """RFC 3986 dot-segment removal, applied BEFORE the correspondence rule sees a path - so no
    destination can climb out of an approved source's subtree through '/../'."""
    out = []
    for segment in str(path or "").split("/"):
        if segment == ".":
            continue
        if segment == "..":
            if out:
                out.pop()
            continue
        out.append(segment)
    return "/".join(out)


def _canonical_url(url):
    """The canonical form as a TUPLE (scheme, host, path, query), or None.

    A tuple rather than a string because the query is part of the decision: collapsing it into a
    display string is exactly how the previous revision lost it. The fragment is dropped, the default
    port is stripped, dot segments are removed, one trailing slash is removed, and userinfo makes the
    URL uncanonicalizable - `https://approved.example@evil.example/` is evil.example to a browser, so
    it corresponds to nothing."""
    match = _URL_PARTS_RX.match(str(url or "").strip())
    if not match:
        return None
    scheme = match.group(1).lower()
    host = match.group(2).lower()
    if "@" in host:
        return None
    if (scheme == "https" and host.endswith(":443")) or (scheme == "http" and host.endswith(":80")):
        host = host.rsplit(":", 1)[0]
    path = _remove_dot_segments(match.group(3) or "")
    if path.endswith("/"):
        path = path[:-1]
    query = match.group(4)
    return (scheme, host, path, query or "")


def canonical_url_display(url):
    """The canonical form as a BOUNDED display string, for evidence.

    It reflects the same decision the tuple carries - the query included - rather than a prettier
    form that silently drops a component the correspondence rule used."""
    canonical = _canonical_url(url)
    if canonical is None:
        return None
    scheme, host, path, query = canonical
    text = "%s://%s%s" % (scheme, host, path)
    if query:
        text = "%s?%s" % (text, query)
    return text if len(text) <= MAX_SOURCE_URL_CHARS else None


def _covers_canonical(base, candidate):
    """True when the canonical TUPLE `candidate` corresponds to the approved canonical tuple `base`,
    under the current v3 rule: equal canonical forms, or equal scheme and host with the destination's
    path extending the approved path at a '/' segment boundary. A declared source covers its own
    sub-pages; nothing else covers anything."""
    if candidate is None or base is None:
        return False
    if candidate == base:
        return True
    return (candidate[0] == base[0] and candidate[1] == base[1]
            and candidate[2].startswith(base[2] + "/"))


def _covers(source_url, link_url):
    """The same rule over raw URLs, for callers holding strings rather than tuples."""
    return _covers_canonical(_canonical_url(source_url), _canonical_url(link_url))


def source_use_evidence(plan, deadline):
    """The plan's declared source posture, projected as EVIDENCE.

    A missing or malformed posture is a REFUSAL, not a shrug: delivering course text with no recorded
    source posture would be exactly the "unknown source permission" case the security model blocks. An
    unverified licence is reported honestly and is never restated as verified or open."""
    posture = plan.get("source_posture")
    if not isinstance(posture, dict):
        raise GatewayRefusal("missing_source_use_evidence",
                             "the approved plan records no source posture")
    # The two posture facts are VALUE-pinned, not merely present. "some string" in student_cost is
    # not a zero-cost commitment, and a primary source of truth that is not the course site changes
    # what the delivered page even is.
    if str(posture.get("student_cost") or "") != SOURCE_STUDENT_COST:
        raise GatewayRefusal("missing_source_use_evidence",
                             "the approved plan's source posture does not record the governed "
                             "zero-cost student commitment")
    if str(posture.get("primary_source_of_truth") or "") != SOURCE_PRIMARY_TRUTH:
        raise GatewayRefusal("missing_source_use_evidence",
                             "the approved plan's source posture does not record the course site as "
                             "the primary source of truth")
    declared = posture.get("open_sources")
    if not isinstance(declared, list):
        raise GatewayRefusal("missing_source_use_evidence",
                             "the approved plan's source posture declares no open-source list")
    if len(declared) > MAX_SOURCE_ENTRIES:
        raise GatewayRefusal("limit_exceeded",
                             "the approved plan declares more sources than this gateway will "
                             "project; provenance is refused rather than silently truncated",
                             {"maxSourceEntries": MAX_SOURCE_ENTRIES})

    sources, unverified, unverified_access = [], 0, 0
    for index, entry in enumerate(declared):
        deadline.check("source-use projection")
        if not isinstance(entry, dict):
            raise GatewayRefusal("missing_source_use_evidence",
                                 "the approved plan's source posture carries a malformed entry - a "
                                 "title-only declaration is not structured source evidence")
        # Required means present AND a usable scalar. A mapping in `title` is not a title, and a
        # truthiness test would have accepted it and then copied a record body into the response.
        for required in SOURCE_REQUIRED_FIELDS:
            value = entry.get(required)
            if value in (None, "", {}) or (isinstance(value, str) and not value.strip()):
                raise GatewayRefusal("missing_source_use_evidence",
                                     "a declared source omits a required field of the current "
                                     "source grammar")
            if required != "license" and not isinstance(value, str):
                raise GatewayRefusal("missing_source_use_evidence",
                                     "a declared source carries a non-scalar value where the "
                                     "current source grammar requires a string")
        source_id = str(entry.get("source_id") or "")
        if not _SLUG_PROJECT_RX.match(source_id):
            raise GatewayRefusal("missing_source_use_evidence",
                                 "a declared source carries an id outside the governed slug grammar")
        for field, ceiling in (("title", MAX_PROJECTED_TEXT),
                               ("author_or_org", MAX_PROJECTED_TEXT),
                               ("role", MAX_PROJECTED_ROLE)):
            if project_text(entry.get(field), ceiling)["status"] != ST_KNOWN:
                raise GatewayRefusal("missing_source_use_evidence",
                                     "a declared source carries a field that is unbounded, "
                                     "multi-line, path-shaped, or control-bearing")
        access = str(entry.get("access_status") or "").strip()
        if access not in SOURCE_ACCESS_STATUSES:
            raise GatewayRefusal("missing_source_use_evidence",
                                 "a declared source carries an access status outside the current "
                                 "governed vocabulary")
        url = entry.get("url")
        url = url.strip() if isinstance(url, str) else ""
        if len(url) > MAX_SOURCE_URL_CHARS:
            raise GatewayRefusal("limit_exceeded",
                                 "a declared source URL exceeds the permitted length",
                                 {"maxSourceUrlCharacters": MAX_SOURCE_URL_CHARS})
        if access in SOURCE_OPEN_STATUSES and not url:
            raise GatewayRefusal("missing_source_use_evidence",
                                 "a source declared open records no public address; an open source "
                                 "states where it is open")
        if url:
            problem = strict_https_problem(url)
            if problem is not None:
                raise GatewayRefusal("missing_source_use_evidence", problem)
        licence = entry.get("license")
        if not isinstance(licence, dict):
            raise GatewayRefusal("missing_source_use_evidence",
                                 "a declared source carries no licence block")
        if not str(licence.get("label") or "").strip():
            raise GatewayRefusal("missing_source_use_evidence",
                                 "a declared source's licence carries no label")
        status = str(licence.get("status") or "").strip()
        if status not in SOURCE_LICENSE_STATUSES:
            raise GatewayRefusal("missing_source_use_evidence",
                                 "a declared source carries a licence status outside the current "
                                 "governed vocabulary")
        if project_text(licence.get("label"), MAX_PROJECTED_TEXT)["status"] != ST_KNOWN:
            raise GatewayRefusal("missing_source_use_evidence",
                                 "a declared source's licence label is unbounded, multi-line, "
                                 "path-shaped, or control-bearing")
        verified_on = project_date(licence.get("verified_on"))
        if status == "verified" and verified_on["status"] != ST_KNOWN:
            raise GatewayRefusal("missing_source_use_evidence",
                                 "a licence claims verification with no usable verification date; a "
                                 "verified fact says when it was checked")
        if status != "verified":
            unverified += 1
        if access != "open_verified":
            unverified_access += 1
        sources.append({
            "sourceId": source_id,
            "title": project_display_text(entry.get("title")),
            "authorOrOrganisation": project_display_text(entry.get("author_or_org")),
            "role": project_display_text(entry.get("role"), MAX_PROJECTED_ROLE),
            "accessStatus": access,
            "licenceLabel": project_display_text(licence.get("label")),
            "licenceStatus": status,
            "licenceVerifiedOn": verified_on["value"],
            "declaredUrl": url or None,
            "canonicalUrl": canonical_url_display(url) if url else None,
            "index": index,
        })
    return {
        "studentCost": posture.get("student_cost"),
        "primarySourceOfTruth": posture.get("primary_source_of_truth"),
        "declaredSourceCount": len(sources),
        "unverifiedLicenceCount": unverified,
        "unverifiedAccessCount": unverified_access,
        "sources": sources,
        "publicAvailabilityIsNotPermission": True,
        "citationIsNotAdaptationPermission": True,
        "rightsDetermination": "human-reserved",
        "grammar": "contract:course_draft_plan source_posture, current vocabulary",
    }


# ======================================================================================================
# 12. Artifact inventory
# ======================================================================================================

def destination_identity_key(dest):
    """The PORTABLE identity of a destination, for duplicate detection.

    Two receipt rows that differ only in case name one file on Windows and macOS and two on Linux. A
    byte-equality check calls that pair distinct, and the gateway would then issue two artifact ids
    for one file - or one id for a file whose content depends on which row the filesystem resolved.
    Neither is a difference a caller can reason about, so both are refused. NFC first, because two
    Unicode spellings of the same name are the same argument in a different alphabet."""
    return unicodedata.normalize("NFC", str(dest)).casefold()


def safe_course_id(metadata):
    """THE one course-id value any response builder may use.

    It is the TYPED projection - bounded, single-line, path-shape-free - and never
    `plan.course.course_id` directly. That distinction is the whole point: a mapping, a list, an
    absolute path, a control-bearing string, or 4 KB of prose in that record field must reach neither
    an inspection nor a delivered context item, and the only way to be sure is for exactly one place
    to read the raw field. `project_metadata` is that place; the focused validator asserts statically
    that no response builder reads it again."""
    field = (metadata or {}).get("courseId") or {}
    return field.get("value") if field.get("status") == ST_KNOWN else None


def _artifact_id(root_ref, course_id, dest):
    """A deterministic, provider-scoped artifact identity.

    Derived from the provider scope, the opaque root reference, the course id, and the recorded
    destination — NEVER from an absolute path and never from the content, so the same artifact keeps
    its id across a content revision while the snapshot identity moves. Repeating an inspection of an
    unchanged carrier reproduces every id exactly."""
    return _snapshot_digest({"p": PROTOCOL, "k": PROJECT_KIND, "r": root_ref,
                             "c": course_id or "", "d": dest})[:32]


# The staged-page grammar, mirroring scripts/check_course_draft_bundle.py exactly. Restated rather
# than imported for the same reason as the approval constants - that checker imports write-capable
# Authoring modules - and proved EQUAL to its constants by the focused validator so it cannot drift.
STAGED_SLUG_RX = re.compile(r"^[a-z0-9][a-z0-9-]{0,63}$")
STAGED_RESERVED_UNIT_IDS = frozenset({"index", "syllabus", "schedule", "resources", "assets",
                                      "styles", "site"})
STAGED_MAX_DISPLAY_TEXT = 240
STAGED_DEST_TEMPLATE = "notes/%s.qmd"
SHA256_RX = re.compile(r"^[0-9a-f]{64}$")


def validate_receipt_manifest(receipt, deadline):
    """PASS ONE. Validate EVERY staged-page row, before any display limit and before any file is
    opened. Returns `(rows, fingerprint)` or refuses.

    Why the whole manifest, always. `maxInventoryItems` is a DISPLAY bound a caller chooses. If
    validation ran inside that bound, a caller could hide a malformed or non-public row simply by
    asking for fewer items - and the gateway would then answer, cheerfully, about a receipt it had
    only partly read. Whether a governed record is well formed is not a caller's decision, so it is
    settled here, over all rows, every time.

    Nothing is opened in this pass. Every check is against the record's own bytes, so a
    non-conforming row is refused before the filesystem is consulted about it at all - which is what
    makes "an instructor page named in the receipt is never opened" true rather than merely intended.

    A defect anywhere makes the governed receipt MALFORMED and refuses the whole operation. Only the
    row INDEX and a typed code leave this function; no destination, title, or digest is echoed."""
    staged = receipt.get("staged_pages")
    if not isinstance(staged, list):
        raise GatewayRefusal("record_malformed", "the receipt carries no staged-page inventory")

    rows, seen_identity = [], {}
    for index, row in enumerate(staged):
        deadline.check("receipt manifest validation")
        where = {"stagedPageIndex": index, "recordRef": RECEIPT_REL, "valuesEchoed": False}

        if not isinstance(row, dict):
            raise GatewayRefusal("record_malformed",
                                 "the receipt's staged-page inventory carries a row that is not a "
                                 "mapping", where)
        dest = row.get("dest")
        if not isinstance(dest, str):
            raise GatewayRefusal("record_malformed",
                                 "a staged-page row declares no destination string", where)

        shape = _destination_problem(dest)
        if shape is not None:
            raise GatewayRefusal(shape,
                                 "the receipt declares a staged-page destination that cannot denote "
                                 "a contained relative file inside this carrier, so the governed "
                                 "record is malformed", where)

        # Classification runs on the RECORD, before anything is opened. A private, assessment,
        # instructor, LMS, or student carrier named in a receipt is not a page to skip - it means this
        # receipt is not the public staged-page manifest this gateway recognizes.
        data_class, _reason, class_code = classify_destination(dest)
        if data_class not in DELIVERABLE_CLASSES:
            raise GatewayRefusal(class_code or "unknown_classification",
                                 "the receipt names a staged page that is not deliverable public "
                                 "course material, so this is not a recognized public staged-page "
                                 "manifest", where)

        unit_id = row.get("unit_id")
        if not isinstance(unit_id, str) or not STAGED_SLUG_RX.match(unit_id):
            raise GatewayRefusal("record_malformed",
                                 "a staged-page row carries a unit id outside the governed slug "
                                 "grammar", where)
        if unit_id in STAGED_RESERVED_UNIT_IDS:
            raise GatewayRefusal("record_malformed",
                                 "a staged-page row claims a compiler-reserved unit id", where)

        title = row.get("title")
        if not isinstance(title, str):
            raise GatewayRefusal("record_malformed",
                                 "a staged-page row carries a title that is not a scalar string",
                                 where)
        if not title.strip():
            raise GatewayRefusal("record_malformed",
                                 "a staged-page row carries an empty title", where)
        if len(title) > STAGED_MAX_DISPLAY_TEXT:
            raise GatewayRefusal("record_malformed",
                                 "a staged-page row carries a title beyond the governed display "
                                 "length", where)
        if _DEST_FORBIDDEN_CTRL_RX.search(title):
            raise GatewayRefusal("record_malformed",
                                 "a staged-page row carries a title containing a control character "
                                 "or line break", where)

        expected = row.get("sha256")
        if not isinstance(expected, str) or not SHA256_RX.match(expected):
            raise GatewayRefusal("record_malformed",
                                 "a staged-page row carries no lowercase 64-hex content digest",
                                 where)

        if dest != STAGED_DEST_TEMPLATE % unit_id:
            raise GatewayRefusal("record_malformed",
                                 "a staged-page destination is outside the closed public route "
                                 "vocabulary for its unit id", where)

        key = destination_identity_key(dest)
        if key in seen_identity:
            raise GatewayRefusal("ambiguous_artifact_identity",
                                 "two staged-page rows name one file under a portable, "
                                 "case-insensitive identity",
                                 {"stagedPageIndex": index,
                                  "firstStagedPageIndex": seen_identity[key],
                                  "recordRef": RECEIPT_REL, "valuesEchoed": False})
        seen_identity[key] = index

        rows.append({"index": index, "dest": dest, "identityKey": key, "unitId": unit_id,
                     "title": title.strip(), "expectedSha256": expected})

    # The fingerprint covers EVERY validated row, in a normalized order, so a change to a row the
    # display limit hides still moves it. Gateway-owned identity: it is NOT the canonical plan digest
    # and never stands in for one.
    fingerprint = _snapshot_digest({
        "protocol": PROTOCOL,
        "kind": "receipt-manifest",
        "rows": sorted([r["identityKey"], r["unitId"], r["title"], r["expectedSha256"]]
                       for r in rows),
        "rowCount": len(rows),
    })
    return rows, fingerprint


def build_inventory(root_real, records, manifest_rows, safe_id, limits, deadline):
    """PASS TWO. Project the validated manifest into the displayed inventory.

    Every row reaching here has already passed the whole-manifest validation above, so this pass
    concerns itself only with what the FILESYSTEM says about rows the caller actually asked to see.
    It opens nothing else: the display limit bounds how many receipt-listed public pages are hashed,
    never whether the receipt was checked."""
    course_id = safe_id          # already projected; never the raw record value
    root_ref = _root_ref(root_real)

    warnings, entries, seen_id = [], [], set()
    limit = limits["maxInventoryItems"]
    displayed = manifest_rows[:limit]
    omitted = manifest_rows[limit:]

    for row in displayed:
        deadline.check("inventory construction")
        dest, label = row["dest"], row["dest"]
        artifact_id = _artifact_id(root_ref, course_id, dest)
        if artifact_id in seen_id:
            raise GatewayRefusal("ambiguous_artifact_identity",
                                 "two staged pages resolve to one artifact identity",
                                 {"stagedPageIndex": row["index"], "valuesEchoed": False})
        seen_id.add(artifact_id)

        entry = {
            "artifactId": artifact_id,
            "label": label,
            "displayTitle": project_display_text(row["title"], STAGED_MAX_DISPLAY_TEXT),
            "unitLabel": project_slug(row["unitId"]),
            "mediaType": ARTIFACT_EXTENSIONS[posixpath.splitext(dest.lower())[1]],
            "visibility": VISIBILITY_PUBLIC_PAGE,
            "dataClass": CLASS_PUBLIC_COURSE,
            "sizeBytes": None,
            "contentSha256": None,
            "planBinding": {"boundBy": "course_draft_production_receipt.staged_pages",
                            "expectedSha256": row["expectedSha256"], "matchesExpected": False},
            "selectable": False,
            "notSelectableReason": None,
            "notSelectableCode": None,
        }

        def _reject(code, reason, warn=None, _entry=entry, _label=label):
            """Record WHY a displayed artifact is not selectable, with the typed code a later
            `prepare_context` on it will refuse with."""
            _entry["notSelectableCode"] = code
            _entry["notSelectableReason"] = reason
            if warn:
                warnings.append({"code": warn, "label": _label, "detail": reason})
            entries.append(_entry)

        try:
            path = _resolve_inside(root_real, dest, "the staged page %s" % label)
        except GatewayRefusal as refusal:
            _reject(refusal.code, refusal.detail)
            continue

        info = _stat(path)
        if info is None or not stat.S_ISREG(info.st_mode):
            _reject("plan_binding_broken", "the staged page is absent or is not a regular file")
            continue
        entry["sizeBytes"] = int(info.st_size)
        if info.st_size > MAX_ARTIFACT_FILE_BYTES:
            _reject("content_too_large", "the staged page exceeds the permitted artifact size")
            continue

        observed = _sha256_bytes(_read_bytes(path, MAX_ARTIFACT_FILE_BYTES,
                                             "the staged page %s" % label))
        entry["contentSha256"] = observed
        entry["planBinding"]["matchesExpected"] = (observed == row["expectedSha256"])
        if not entry["planBinding"]["matchesExpected"]:
            _reject("plan_binding_broken",
                    "the staged page does not hash to the digest the receipt bound; its plan "
                    "binding is broken", "plan_binding_drift_on_other_artifact")
            continue

        entry["selectable"] = True
        entries.append(entry)

    if omitted:
        warnings.append({"code": "inventory_truncated", "label": None,
                         "detail": "the declared inventory limit was reached; %d validated "
                                   "staged page(s) are not listed" % len(omitted)})
    return entries, warnings


def course_snapshot_id(root_real, records, manifest_rows, manifest_fingerprint, entries, evidence,
                       metadata, warnings, limits):
    """The exact snapshot identity a later `prepare_context` must present.

    It covers EVERYTHING a caller can see in an inspection, plus the whole validated manifest -
    including rows the display limit omitted. A snapshot narrower than the response would let some
    response-visible fact change while the identity stayed put, which is precisely the drift the
    identity exists to catch. Gateway-owned and deterministic; it is NOT the canonical plan digest
    and never stands in for one."""
    return _snapshot_digest({
        "protocol": PROTOCOL,
        "projectKind": PROJECT_KIND,
        "gatewayVersion": GATEWAY_VERSION,
        # rootRef is response-visible carrier identity and it MOVES when the carrier does. Two
        # byte-identical courses at different governed roots are different carriers, and a snapshot
        # that could not tell them apart would let an artifact id issued against one be presented
        # against the other.
        "rootRef": _root_ref(root_real),
        # course identity and revision facts, exactly as projected into the response
        "metadata": metadata,
        # the WHOLE receipt manifest, display limit or not
        "receiptManifestFingerprint": manifest_fingerprint,
        "manifestRowCount": len(manifest_rows),
        # what the caller asked to see, and what they were shown
        "declaredInventoryLimit": limits["maxInventoryItems"],
        "inventory": [[e["label"], e["unitLabel"], e["displayTitle"], e["mediaType"],
                       e["visibility"], e["dataClass"],
                       e["planBinding"]["expectedSha256"], e.get("contentSha256"),
                       bool(e["planBinding"]["matchesExpected"]), bool(e["selectable"]),
                       e.get("notSelectableCode")] for e in entries],
        # source-use posture, normalized
        "sourceUse": evidence,
        # every warning code that can move the route posture
        "warningCodes": sorted({w.get("code") for w in warnings if w.get("code")}),
    })[:32]


# ======================================================================================================
# 13. Source-tree integrity — DELIBERATELY NOT MEASURED
# ======================================================================================================
#
# An earlier revision of this gateway recomputed the receipt's whole-tree source digest by walking the
# carrier. That was removed, and the reason is worth stating rather than leaving as an absence.
#
# A whole-root walk is INDISTINGUISHABLE, at the filesystem, from generic discovery. It opened and
# hashed every file the walk reached — including files no governed record lists, whatever their name —
# so a private note that happened to sit beside the course pages was read by a component whose entire
# claim is that it reads only what an approved plan bound. No exclusion list fixes that: an exclusion
# list is a denylist, and this surface owes an allowlist.
#
# So the gateway now opens exactly two kinds of file and nothing else: the three fixed governance
# records, and a receipt-listed artifact that has already passed shape, containment, classification,
# media, and size screening. There is no code path that enumerates a directory.
#
# The consequence is reported honestly rather than disguised — but as a property of the PROVIDER, in
# `capabilities`, not as a per-course finding. An earlier revision returned it on every inspection,
# which was wrong twice over: nothing about that course had been measured, so it was not evidence
# about that course; and a field reading `status: unknown` sitting beside real findings invites a
# reader to treat it as one. It is NOT evidence of drift and must never be read as such — the binding
# gate for what this gateway delivers is the selected artifact's receipt digest compared against its
# observed byte digest, which IS measured on every request.

# Declared ONCE, in `capabilities`, as a property of the provider. It was previously returned on every
# inspect_course and prepare_context response, which was wrong twice over: it is not per-course
# evidence (nothing about that course was measured), and a field carrying `status: unknown` beside
# real findings invites a reader to treat it as a finding. What is true is a fixed fact about this
# gateway, so it is stated where fixed facts live.
WHOLE_TREE_INTEGRITY_MEASURED = False
WHOLE_TREE_INTEGRITY_BASIS = (
    "This gateway performs no directory enumeration and no whole-root digest, because a walk reads "
    "files no governed record lists. No whole-tree integrity is therefore measured for any course, "
    "and the absence is NOT evidence of drift. The binding gate for what is delivered is the selected "
    "artifact's receipt digest compared against its observed byte digest, measured on every request."
)


# ======================================================================================================
# 14. Citation index
# ======================================================================================================

_FENCE_RX = re.compile(r"^(?P<indent> {0,3})(?P<fence>`{3,}|~{3,})(?P<info>.*)$")
_HEADING_RX = re.compile(r"^ {0,3}(?P<hashes>#{1,6})(?:\s+(?P<text>.*?))?\s*#*\s*$")
_MATH_RX = re.compile(r"^ {0,3}\$\$\s*$")


def _slugify(text, used, counters):
    """A stable, deduplicated slug, in amortized O(1).

    The previous implementation restarted its suffix search at 1 for every duplicate, so a page with
    N identical headings did O(N^2) set lookups - a page is caller-influenced content, and an
    accidental quadratic on caller-influenced content is a denial-of-service shape whether or not
    anyone means it that way. `counters` remembers where each base left off, so the search never
    revisits a suffix it has already issued."""
    base = re.sub(r"[^a-z0-9\s-]", "", str(text).lower())
    base = re.sub(r"[\s]+", "-", base.strip())
    base = re.sub(r"-{2,}", "-", base).strip("-") or "section"
    if base not in used:
        used.add(base)
        counters[base] = 0
        return base
    index = counters.get(base, 0) + 1
    slug = "%s-%d" % (base, index)
    while slug in used:                      # only reachable if a literal "base-N" heading exists
        index += 1
        slug = "%s-%d" % (base, index)
    counters[base] = index
    used.add(slug)
    return slug


def citation_index(text, deadline=None):
    """Headings and their line ranges, from the delivered text alone.

    A Course Draft lesson page carries NO front matter, NO shortcodes, NO includes, and NO raw HTML —
    the bundle grammar refuses all four — so ATX headings outside fenced code and display-math blocks
    are the complete, stable heading structure. Nothing here needs an unsupported parser, and nothing
    here executes or resolves anything the page contains. A heading's section runs to the line before
    the next heading of the same or a shallower level, which makes every locator a real, citable
    range rather than a bare line number."""
    lines = text.split("\n")
    headings, used, counters = [], set(), {}
    fence, in_math = None, False
    for number, line in enumerate(lines, start=1):
        if deadline is not None and (number & 0x3FF) == 0:
            deadline.check("citation index")
        if fence is not None:
            match = _FENCE_RX.match(line)
            if match and match.group("fence")[0] == fence[0] and \
                    len(match.group("fence")) >= len(fence) and not match.group("info").strip():
                fence = None
            continue
        if in_math:
            if _MATH_RX.match(line):
                in_math = False
            continue
        match = _FENCE_RX.match(line)
        if match:
            fence = match.group("fence")
            continue
        if _MATH_RX.match(line):
            in_math = True
            continue
        heading = _HEADING_RX.match(line)
        if not heading:
            continue
        raw = (heading.group("text") or "").strip()
        if not raw:
            continue
        level = len(heading.group("hashes"))
        if len(headings) >= MAX_CITATION_HEADINGS:
            # Refused, never truncated: an index missing its tail is an index whose locators a
            # caller cannot trust, and there is no contract under which a partial one is meaningful.
            raise GatewayRefusal("limit_exceeded",
                                 "the artifact carries more headings than this gateway will index; "
                                 "an incomplete citation index is refused rather than emitted",
                                 {"maxCitationHeadings": MAX_CITATION_HEADINGS})
        headings.append({"level": level, "text": raw, "startLine": number, "endLine": None,
                         "slug": _slugify(raw, used, counters)})

    total = len(lines)
    for index, entry in enumerate(headings):
        end = total
        for later in headings[index + 1:]:
            if later["level"] <= entry["level"]:
                end = later["startLine"] - 1
                break
        entry["endLine"] = max(entry["startLine"], end)
    return {"headings": headings, "totalLines": total,
            "locatorForm": "heading slug plus inclusive 1-based startLine/endLine over the delivered text"}


# ======================================================================================================
# 15. Content delivery
# ======================================================================================================

def _decode_strict(data, label):
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        raise GatewayRefusal("invalid_utf8",
                             "%s is not valid UTF-8; this gateway accepts bounded UTF-8 text only"
                             % label)
    if "\x00" in text:
        raise GatewayRefusal("invalid_utf8", "%s carries a NUL byte" % label)
    return text


def _truncate(text, max_bytes):
    """Truncate to at most `max_bytes` UTF-8 bytes, on a LINE boundary.

    Truncating mid-character would corrupt the delivered text, so the cut lands on a LINE boundary.
    A line boundary is not a sentence boundary and is not claimed to be one: a delivered body can end
    mid-sentence, mid-example, or mid-list, and the citation index describes only what was delivered.
    What the line boundary buys is that every locator still resolves and no character is broken. The
    omission is stated explicitly and is never left implicit in a short body."""
    encoded = text.encode("utf-8")
    if len(encoded) <= max_bytes:
        return text, None
    kept, size = [], 0
    for line in text.split("\n"):
        chunk = (line + "\n").encode("utf-8")
        if size + len(chunk) > max_bytes:
            break
        kept.append(line)
        size += len(chunk)
    delivered = "\n".join(kept)
    if kept:
        delivered += "\n"
    omitted_bytes = len(encoded) - len(delivered.encode("utf-8"))
    omission = {
        "kind": "truncated_content",
        "reason": "the delivered body reached the declared byte limit",
        "deliveredBytes": len(delivered.encode("utf-8")),
        "totalBytes": len(encoded),
        "omittedBytes": omitted_bytes,
        "deliveredLines": len(kept),
        "totalLines": len(text.split("\n")),
    }
    return delivered, omission


# ======================================================================================================
# 16. Route-use posture
# ======================================================================================================

def clean_source_posture(evidence, warnings):
    """The v0.1 CLEAN posture, stated as a rule rather than left implicit in a truthiness test.

    Clean means every declared source is `open_verified` with a `verified` licence carrying a usable
    verification date, and no source-use or drift warning was raised at all. Anything softer -
    `open_unverified`, `local_only`, a `declared` or `unverified` licence, malformed evidence, or a
    binding-drift warning - is not clean, and closes local and department inference to deny.

    A course with no declared sources at all is NOT clean either: v0.1 has no way to tell "this
    course genuinely cites nothing" from "the posture was never filled in", and the conservative
    reading of that ambiguity is the one that does not open a route."""
    if warnings:
        return False
    if evidence.get("declaredSourceCount", 0) < 1:
        return False
    if evidence.get("unverifiedLicenceCount", 0) or evidence.get("unverifiedAccessCount", 0):
        return False
    for source in evidence.get("sources") or []:
        if source.get("accessStatus") != "open_verified":
            return False
        if source.get("licenceStatus") != "verified":
            return False
        if not source.get("licenceVerifiedOn"):
            return False
    return True


def route_use(conservative_only):
    """The conservative route-use posture.

    The gateway does not invent model-use permission and cannot be argued into one: until a later
    human-approved contract defines route use for this material, cloud inference is DENIED outright,
    and local and department inference are reported as human-review — dropping to deny the moment any
    source-use, licence, or drift signal is unclean. Public availability, a citation, an open licence
    label, and a declared site URL are explicitly NOT cloud permission."""
    posture = ROUTE_HUMAN_REVIEW if conservative_only else ROUTE_DENY
    return {
        "localInference": posture,
        "departmentInference": posture,
        "cloudInference": ROUTE_DENY,
        "basis": ROUTE_BASIS,
        "decidedBy": "human-reserved",
        "publicAvailabilityIsNotCloudPermission": True,
        "citationIsNotAdaptationPermission": True,
    }


# ======================================================================================================
# 17. Operations
# ======================================================================================================

def op_capabilities():
    return {
        "protocolVersions": list(SUPPORTED_PROTOCOLS),
        "operations": list(OPERATIONS),
        "projectKinds": [PROJECT_KIND],
        "contextMedia": list(CONTEXT_MEDIA),
        "supportedScopes": list(SUPPORTED_SCOPES),
        "unsupportedScopes": list(UNSUPPORTED_SCOPES),
        "limits": {
            "maxContextItems": MAX_CONTEXT_ITEMS,
            "defaultMaxContentBytes": DEFAULT_MAX_CONTENT_BYTES,
            "ceilingMaxContentBytes": CEILING_MAX_CONTENT_BYTES,
            "defaultMaxInventoryItems": DEFAULT_MAX_INVENTORY_ITEMS,
            "ceilingMaxInventoryItems": CEILING_MAX_INVENTORY_ITEMS,
            "maxArtifactFileBytes": MAX_ARTIFACT_FILE_BYTES,
            "maxSourceEntries": MAX_SOURCE_ENTRIES,
            "maxSourceUrlCharacters": MAX_SOURCE_URL_CHARS,
            "maxCitationHeadings": MAX_CITATION_HEADINGS,
            "maxRequestBytes": MAX_REQUEST_BYTES,
            "defaultDeadlineSeconds": DEFAULT_DEADLINE_SECONDS,
            "ceilingDeadlineSeconds": CEILING_DEADLINE_SECONDS,
        },
        "guarantees": {
            "writesPerformed": False,
            "networkUsed": False,
            "networkUsedMeaning": "the gateway code initiates no network API call and no "
                                  "network-path access: it imports nothing network-capable, its "
                                  "audit guard refuses socket, name-resolution, and URL-request "
                                  "events, and a UNC, network-share, device, or extended-length root "
                                  "is refused on shape before any syscall. It cannot certify the "
                                  "behaviour of the underlying operating system or of a synchronised "
                                  "or network-backed filesystem the selected root happens to sit on.",
            "subprocessExecution": False,
            "modelInvocation": False,
            "renderPerformed": False,
            "validatorInvocation": False,
            "approvalPerformed": False,
            "contentTrust": CONTENT_TRUST,
            "callerSuppliedArtifactPathsAccepted": False,
            "privateStateReadsPermitted": list(PERMITTED_STATE_READS),
        },
        "dataClasses": {
            "deliverable": list(DELIVERABLE_CLASSES),
            "recognizedNonDeliverable": [CLASS_PRIVATE_GOVERNANCE, CLASS_PRIVATE_ASSESSMENT,
                                         CLASS_INSTRUCTOR, CLASS_STUDENT, CLASS_LMS, CLASS_UNKNOWN],
        },
        "refusalCodes": {code: category for code, category in sorted(REFUSAL_CODES.items())},
        "warningCodes": list(WARNING_CODES),
        "routeUse": route_use(True),
        "safetyProjection": SAFETY_PROJECTION,
        "wholeTreeIntegrityMeasured": WHOLE_TREE_INTEGRITY_MEASURED,
        "wholeTreeIntegrityBasis": WHOLE_TREE_INTEGRITY_BASIS,
        "implementationVersion": GATEWAY_VERSION,
        "contract": CONTRACT_REF,
        "authorityReferences": list(AUTHORITY_REFERENCES),
        "limitations": list(LIMITATIONS),
    }


def _inspect(root_real, limits, deadline):
    """The one governed inspection both operations run. PASS ONE validates the whole receipt
    manifest; PASS TWO projects the displayed inventory."""
    records = recognize_carrier(root_real, deadline)
    manifest_rows, manifest_fingerprint = validate_receipt_manifest(records["receipt"], deadline)
    # The typed projection runs BEFORE the inventory, because the inventory derives artifact identity
    # from the safe course id and must never see the raw record value.
    metadata = project_metadata(records)
    entries, warnings = build_inventory(root_real, records, manifest_rows,
                                        safe_course_id(metadata), limits, deadline)
    evidence = source_use_evidence(records["plan"], deadline)

    # An unverified licence or a non-verified access status is a source-use signal, so it BOTH stays
    # visible in the response and closes the permissive route posture. The two are one decision.
    if evidence["unverifiedLicenceCount"]:
        warnings.append({"code": "unverified_source_licence", "label": None,
                         "detail": "the approved plan declares %d source(s) whose licence is not "
                                   "verified; availability and licence are not confirmed, are never "
                                   "restated as verified, and close every inference route"
                                   % evidence["unverifiedLicenceCount"]})
    if evidence["unverifiedAccessCount"]:
        warnings.append({"code": "unverified_source_access", "label": None,
                         "detail": "the approved plan declares %d source(s) whose access status is "
                                   "not open_verified; open access is not confirmed and every "
                                   "inference route stays closed"
                                   % evidence["unverifiedAccessCount"]})

    # R3-F. An empty posture is recorded as a STATED warning rather than a silence. v0.1 has no way
    # to tell "this course intentionally cites nothing" from "the source posture was never
    # completed", and the two carry opposite risk. Naming the ambiguity is what lets a later,
    # separately authorized affirmative completeness declaration resolve it; inventing an upstream
    # completeness fact here would foreclose that.
    if evidence["declaredSourceCount"] == 0:
        warnings.append({"code": "no_declared_sources", "label": None,
                         "detail": "the approved plan's source posture declares no sources. v0.1 "
                                   "cannot distinguish a course that intentionally cites nothing "
                                   "from a posture that was never completed, so every inference "
                                   "route stays closed and the ambiguity is reported rather than "
                                   "resolved"})

    snapshot = course_snapshot_id(root_real, records, manifest_rows, manifest_fingerprint, entries,
                                  evidence, metadata, warnings, limits)
    return {"records": records, "entries": entries, "warnings": warnings, "evidence": evidence,
            "metadata": metadata, "snapshot": snapshot, "manifestRows": manifest_rows,
            "manifestFingerprint": manifest_fingerprint}


def op_inspect_course(root_real, limits, deadline):
    state = _inspect(root_real, limits, deadline)
    entries, warnings, evidence = state["entries"], state["warnings"], state["evidence"]
    selectable = [entry for entry in entries if entry["selectable"]]
    return {
        "rootRef": _root_ref(root_real),
        "projectKind": PROJECT_KIND,
        "courseSnapshotId": state["snapshot"],
        "metadata": state["metadata"],
        "sourceUseEvidence": evidence,
        "artifacts": entries,
        "artifactCount": len(entries),
        "manifestRowCount": len(state["manifestRows"]),
        "selectableArtifactCount": len(selectable),
        "scope": "artifact",
        "contentTrust": CONTENT_TRUST,
        "routeUse": route_use(clean_source_posture(evidence, warnings)),
        "warnings": warnings,
        "omissions": [
            {"kind": "assets_not_listed",
             "reason": "the provider scope is plan-bound Markdown/QMD lesson pages only"},
            {"kind": "shell_pages_not_listed",
             "reason": "compiler-owned shell, navigation, and generated pages are not plan-bound "
                       "artifacts and are never delivered"},
            {"kind": "private_records_not_listed",
             "reason": "the three governed records are read for recognition and provenance only; "
                       "their contents are projected through a fixed allowlist and never delivered"},
            {"kind": "rendered_output_not_listed",
             "reason": "rendered `_site` output is generated evidence, not a context artifact"},
        ],
        "authorityReferences": list(AUTHORITY_REFERENCES),
        "limitations": list(LIMITATIONS),
    }


def op_prepare_context(root_real, artifact_id, expected_snapshot, expected_sha256, limits, deadline):
    """Resolve an artifact ID against a FRESH governed inspection and deliver exactly one item.

    The caller supplies no path, ever. The id is resolved against an inspection performed now, from
    the records as they are now — so a carrier that changed between the inspection that issued the id
    and this call refuses on snapshot drift rather than silently delivering different bytes."""
    state = _inspect(root_real, limits, deadline)
    records, entries = state["records"], state["entries"]
    warnings, evidence, snapshot = state["warnings"], state["evidence"], state["snapshot"]

    if snapshot != expected_snapshot:
        raise GatewayRefusal("snapshot_drift",
                             "the carrier's current snapshot identity is not the one this request "
                             "expected; re-inspect before preparing context")

    matches = [entry for entry in entries if entry["artifactId"] == artifact_id]
    if not matches:
        raise GatewayRefusal("unknown_artifact_id",
                             "no artifact of this carrier carries the requested identity")
    if len(matches) > 1:
        raise GatewayRefusal("ambiguous_artifact_identity",
                             "the requested identity resolves to more than one artifact")
    entry = matches[0]

    # The inventory already decided this, and recorded the TYPED cause with it. Refusing here with
    # that exact code — rather than one generic code for every non-selectable artifact — is what
    # makes "an LMS carrier" and "an unsupported media type" distinguishable to a caller.
    if not entry["selectable"]:
        raise GatewayRefusal(entry.get("notSelectableCode") or "unknown_classification",
                             "the requested artifact is not selectable: %s"
                             % (entry.get("notSelectableReason") or "its plan binding does not hold"))
    if entry["dataClass"] not in DELIVERABLE_CLASSES:
        raise GatewayRefusal("unknown_classification",
                             "the requested artifact is not deliverable public course material")
    if entry["visibility"] not in DELIVERABLE_VISIBILITIES:
        raise GatewayRefusal("unsupported_visibility",
                             "the requested artifact's visibility is not deliverable")
    if entry["mediaType"] not in CONTEXT_MEDIA:
        raise GatewayRefusal("unsupported_media_type",
                             "this gateway delivers %s only" % " and ".join(CONTEXT_MEDIA))
    if not entry["planBinding"]["matchesExpected"]:
        raise GatewayRefusal("plan_binding_broken",
                             "the requested artifact does not hash to the digest the receipt bound")
    if entry["contentSha256"] != expected_sha256:
        raise GatewayRefusal("digest_drift",
                             "the artifact's current content digest is not the one this request "
                             "expected")

    deadline.check("content preparation")
    path = _resolve_inside(root_real, entry["label"], "the staged page %s" % entry["label"])
    data = _read_bytes(path, MAX_ARTIFACT_FILE_BYTES, "the staged page %s" % entry["label"])
    observed = _sha256_bytes(data)
    if observed != entry["contentSha256"] or observed != expected_sha256:
        raise GatewayRefusal("digest_drift",
                             "the artifact changed between verification and delivery")
    if not data:
        raise GatewayRefusal("empty_content", "the requested artifact is empty")

    text = _decode_strict(data, "the staged page %s" % entry["label"])
    item_warnings = list(warnings)
    if text.startswith("\ufeff"):
        item_warnings.append({"code": "byte_order_mark_present", "label": entry["label"],
                              "detail": "the artifact begins with a UTF-8 byte-order mark, which is "
                                        "delivered verbatim"})

    delivered, truncation = _truncate(text, limits["maxContentBytes"])
    omissions = []
    if truncation is not None:
        omissions.append(truncation)
        item_warnings.append({"code": "content_truncated", "label": entry["label"],
                              "detail": "the delivered body is explicitly truncated"})

    index = citation_index(delivered, deadline)

    # --- artifact-scoped source-use correspondence -------------------------------------------------
    # Correspondence is decided on the CANONICAL TUPLES, never on the display strings. The display
    # form is evidence for a reader; the tuple is the decision, and running the rule over a rendered
    # string is how a query component gets lost between the two.
    declared_bases = [_canonical_url(source["declaredUrl"]) for source in evidence["sources"]
                      if source.get("declaredUrl")]
    declared_bases = [base for base in declared_bases if base is not None]
    linked, unmatched = [], []
    for raw in re.findall(r"https?://[^\s\)\]\>\"'`]+", delivered):
        candidate = raw.rstrip(".,;:")
        canonical = _canonical_url(candidate)
        if canonical is None:
            # A destination that cannot be canonicalized - userinfo, most often - corresponds to
            # nothing, and saying nothing about it would be the permissive reading.
            marker = _clean(candidate, 80)
            if marker not in unmatched:
                unmatched.append(marker)
            continue
        display = canonical_url_display(candidate)
        if display in linked:
            continue
        linked.append(display)
        if not any(_covers_canonical(base, canonical) for base in declared_bases):
            unmatched.append(display)
    if unmatched:
        item_warnings.append({
            "code": "external_link_without_declared_source", "label": entry["label"],
            "detail": "the delivered body carries %d external destination(s) that no declared source "
                      "of the approved plan's posture covers" % len(unmatched)})

    artifact_evidence = dict(evidence)
    artifact_evidence["externalDestinationsInDeliveredBody"] = len(linked)
    artifact_evidence["externalDestinationsWithoutDeclaredSource"] = len(unmatched)
    artifact_evidence["note"] = ("source-use EVIDENCE only: it records what the approved plan declared "
                                 "and what the delivered body links. It determines no right, confirms "
                                 "no licence, and permits no adaptation or model use.")

    clean = clean_source_posture(evidence, item_warnings)
    return {
        "rootRef": _root_ref(root_real),
        "projectKind": PROJECT_KIND,
        "courseSnapshotId": snapshot,
        "scope": "artifact",
        "itemCount": 1,
        "contextItems": [{
            "courseId": safe_course_id(state["metadata"]),
            "artifactId": entry["artifactId"],
            "displayTitle": entry["displayTitle"],
            "label": entry["label"],
            "unitLabel": entry["unitLabel"],
            "mediaType": entry["mediaType"],
            "visibility": entry["visibility"],
            "dataClass": entry["dataClass"],
            "contentTrust": CONTENT_TRUST,
            "contentSha256": entry["contentSha256"],
            "deliveredSha256": _sha256_bytes(delivered.encode("utf-8")),
            "complete": truncation is None,
            "truncated": truncation is not None,
            "text": delivered,
            "citationIndex": index,
            "planBinding": entry["planBinding"],
            "sourceUseEvidence": artifact_evidence,
            "authorityReferences": list(AUTHORITY_REFERENCES),
            "omissions": omissions,
        }],
        "routeUse": route_use(clean),
        "warnings": item_warnings,
        "omissions": omissions + [
            {"kind": "single_item_scope",
             "reason": "this gateway prepares exactly one artifact per request; group, course, "
                       "source-record, and private scopes are unsupported"},
            {"kind": "assets_not_included",
             "reason": "figures and other staged assets are not delivered as context"},
        ],
        "contentTrust": CONTENT_TRUST,
        "authorityReferences": list(AUTHORITY_REFERENCES),
        "limitations": list(LIMITATIONS),
    }


# ======================================================================================================
# 18. Dispatch
# ======================================================================================================

def _envelope(request_id, operation, outcome):
    return {
        "protocol": PROTOCOL,
        "gatewayVersion": GATEWAY_VERSION,
        "requestId": request_id,
        "operation": operation,
        "outcome": outcome,
        "writesPerformed": False,
        "networkUsed": False,
    }


def refusal_response(refusal, request_id=None, operation=None):
    response = _envelope(request_id, operation, "refused")
    response["refusal"] = {
        "code": refusal.code,
        "category": refusal.category,
        "message": _clean(refusal.detail, 600),
        "evidence": _json_safe(refusal.evidence),
        "failClosed": True,
    }
    return response


def failure_response(detail, request_id=None, operation=None):
    response = _envelope(request_id, operation, "failed")
    response["failure"] = {
        "code": "internal_failure",
        "message": _clean(detail, 300),
        "failClosed": True,
    }
    return response


def recover_correlation(payload):
    """Recover `(requestId, operation)` for a refusal envelope, SYNTACTICALLY and conservatively.

    A caller correlating replies needs its own request id back even when the request was rejected. But
    the fields are attacker-controlled, so recovery is not an echo: the id is returned only when it
    already matches the safe id vocabulary, and the operation only when it is one this gateway
    actually has. Anything else yields `None` - correlation is worth less than an echo channel."""
    if not isinstance(payload, dict):
        return None, None
    raw_id = payload.get("requestId")
    request_id = raw_id if isinstance(raw_id, str) and _REQUEST_ID_RX.match(raw_id) else None
    raw_op = payload.get("operation")
    operation = raw_op if isinstance(raw_op, str) and raw_op in OPERATIONS else None
    return request_id, operation


def handle(payload):
    """Handle ONE parsed JSON request object and return ONE response object. Never raises for a
    caller-caused condition; every such condition is a typed refusal inside a well-formed envelope."""
    request_id, operation = recover_correlation(payload)
    try:
        request = parse_request(payload)
        request_id, operation = request["requestId"], request["operation"]
        deadline = Deadline(request["deadlineSeconds"])
        if operation == "capabilities":
            result = op_capabilities()
        else:
            root_real = _resolve_root(request["rootKind"], request["rootValue"])
            deadline.check("root resolution")
            if operation == "inspect_course":
                result = op_inspect_course(root_real, request["limits"], deadline)
            else:
                result = op_prepare_context(root_real, request["artifactId"],
                                            request["expectedCourseSnapshotId"],
                                            request["expectedArtifactSha256"],
                                            request["limits"], deadline)
        response = _envelope(request_id, operation, "success")
        response["result"] = _json_safe(result)
        return response
    except GatewayRefusal as refusal:
        return refusal_response(refusal, request_id, operation)
    except ReadOnlyGuardViolation as violation:
        code = ("operation_requires_network" if "network" in str(violation)
                else "operation_requires_subprocess" if "subprocess" in str(violation)
                else "operation_requires_write")
        return refusal_response(GatewayRefusal(code, str(violation)), request_id, operation)
    except RecursionError:
        return refusal_response(GatewayRefusal("malformed_request",
                                               "the request or a governed record nests too deeply"),
                                request_id, operation)
    except (OSError, ValueError, TypeError, KeyError, AttributeError, IndexError) as exc:
        return failure_response("%s while handling the request" % type(exc).__name__,
                                request_id, operation)
