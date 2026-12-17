#!/usr/bin/env python3
"""curriculum-agent-v3 — Weekly Instructor Guide kernel (the SELECTED normal private authoring path).

ACTIVATED 2026-08-28 under mission CURR-WEEKLY-INSTRUCTOR-GUIDE-NORMAL-PATH-ACTIVATION-V01-019, on
Matt Hester's recorded owner decision
decisions/instructor_guide/weekly_instructor_guide_default_epoch.2026-08-28.yml. Both profiles are
SELECTED, runbook:authoring:weekly_instructor_guide is runnable, and five explicit operator
subcommands reach this module (scripts/authoring_cli.py weekly-guide-plan / weekly-guide-approve /
weekly-guide-produce / weekly-guide-revise / weekly-guide-render). An operator selects those
commands deliberately: there is no intent routing, no implicit approval, and no automatic production
anywhere in this path.

WHAT ACTIVATION DID NOT CHANGE — stated here because the distinction is the whole honesty of this
record. Every piece of LIFECYCLE EVIDENCE behind this kernel is still SYNTHETIC-FIXTURE evidence
produced by scripts/validate_v3_weekly_instructor_guide.py in isolated temporary directories.
Activation authorized no real-course run; the first real-course production of this kernel's guides
came on 2026-08-30 as the projected children of the Instructor Guide Program pilot, under its own
approval. The separate private product pilot Matt read is HUMAN PRODUCT EVIDENCE
for the presentation direction and nothing else. Selection is not validation; the path still caps at
ready_for_human_review, and correctness, pedagogy, accessibility, timing, delivery, and release stay
human-reserved.

HISTORY, kept as history: from V01-001 through V01-018 this module was an unactivated
operating-session candidate — no CLI named it, no resolver selection reached its runbook
(runnable: false), both profiles were lifecycle proposed with no selection record, and the dedicated
validator was its only exerciser.

THE STANDING FORMAT SINCE 2026-10-02. Matt Hester's owner epoch
decisions/instructor_guide/weekly_instructor_guide_default_epoch.2026-10-02.yml, which the
current-default selector names, made the second format, the TEACHING FORMAT (switched on by its content
profile's own `teaching_format` declaration; scripts/_weekly_teaching_guide_format.py), the pair a new
plan inherits. The first format's pair stays active and on disk for every plan that bound an earlier
epoch, and a new plan naming it refuses as UNSELECTED PROFILE. No code path changed with the
activation: resolution reads whichever pair the current epoch selects.

THE PATH, in the sibling kernels' shape: a request plan and five byte-bound source authorities
(official syllabus / schedule / public course / closed assessment metadata projection / instructor
input) resolve into a digest-scoped plan; ONE plain-language approval is RECORDED, never decided; the
model-drafted guide document record is validated (attribution total and exclusive, sources bound,
offering boundary, boundary safety) BEFORE the markdown is composed deterministically from it and a
private review PDF is rendered through the shared no-install toolchain; the complete package stages
in owned same-volume staging, validates there, and promotes atomically; and revision, rerender, exact
recovery, and deterministic interruption settlement all reuse the unchanged approval while MATERIAL
DRIFT refuses at every seam.

THE HARNESS NEVER DECIDES AN APPROVAL: this module exposes no function that decides, forges,
upgrades, or self-signs one — it loads, measures, records what a human already decided, and refuses.

DEPENDENCE, stated exactly: this kernel imports the shared pure primitives (canonical digest, chain
link, human-authorship gate, link detection, atomic replacement, this product's OWN offering-bound
screens module (_weekly_instructor_guide_screens), the shared boundary core, and the
machine-vocabulary screen) and NO Polish run, Polish
workspace, resolver selection, or Polish-owned `_state` — the same posture as _course_draft.py.
"""
import contextlib
import hashlib
import os
import pathlib
import re
import shutil
import stat
import subprocess
import sys
import tempfile

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import _authoring_runtime as art  # noqa: E402  (link detection, containment, atomic replace)
import _assessment_draft_content as adc  # noqa: E402  (the ONE machine-vocabulary screen)
import _pdf_programs as pdf_programs  # noqa: E402  (the one stated way to find pdftotext and pdfinfo)
import _weekly_instructor_guide_screens as screens  # noqa: E402  (this product's own pure screens)
import _weekly_teaching_guide_format as tfmt  # noqa: E402  (the second format, switched on by declaration)
import authoring_draft_grant as _adg  # noqa: E402  (chain link, file digest, human gate)
import polish_workbench as wb  # noqa: E402  (the SINGLE canonical-digest primitive)
import check_weekly_instructor_guide_approval_structure as appr_check  # noqa: E402
import check_weekly_instructor_guide_assessment_projection as proj_check  # noqa: E402
import check_weekly_instructor_guide_document as doc_check  # noqa: E402
import check_weekly_instructor_guide_extra_problems as epc  # noqa: E402
import check_weekly_instructor_guide_default_authority as da_check  # noqa: E402
import check_weekly_instructor_guide_instructor_input as input_check  # noqa: E402
import check_weekly_instructor_guide_package as pkg_check  # noqa: E402
import check_weekly_instructor_guide_plan_structure as plan_check  # noqa: E402
import check_weekly_instructor_guide_print_profile as print_check  # noqa: E402
import check_weekly_instructor_guide_profile as profile_check  # noqa: E402
import check_weekly_instructor_guide_runtime_records as rr_check  # noqa: E402
import check_weekly_instructor_guide_schedule as sched_check  # noqa: E402

# Moved verbatim to scripts/_gch/guide/ (CURR-HARNESS-V1-CODE-CLEANUP-001). Every name is imported back here, so
# callers, validators and patches that reach it through this module find the same object as before.
from _gch.guide.errors import WeeklyInstructorGuideError, _Injected  # noqa: E402
from _gch.guide.common import _refuse, plan_digest  # noqa: E402
from _gch.guide.visuals import _visuals_at, _visual_markdown  # noqa: E402
from _gch.guide.document_html import _esc, _print_stylesheet, _visual_html  # noqa: E402
from _gch.guide.teaching_format import (  # noqa: E402
    _ws, _paragraphs, _md_quote, _md_table, _with_stop, _teaching_parts, _body_claims, _goals_restate_objectives,
    _objective_heading, _teaching_identity, _compose_markdown_teaching, _teaching_stylesheet, _html_paras,
    _html_table, _compose_html_teaching)
from _gch.guide.document_record import (  # noqa: E402
    _normalize_ws, person_tokens_for, document_problems, validate_document, _meeting_by_scope, _meeting_when,
    TIME_PLAN_LABEL, _time_plan_lines, WORKLOAD_LABEL, _workload_lines, _time_plan_at, compose_markdown)
from _gch.guide.calm_layout import (  # noqa: E402
    _css_string, _teaching_stylesheet_v2, _wrap_words, _CD_WIDTH, _CD_GAP, _CD_VGAP, _CD_PAD, _CD_LANE, _CD_SPREAD,
    _CD_CHANNEL, _CD_HEAD_LEN, _CD_HEAD_HALF, _causal_layout, _segment_enters, _causal_collisions, _CD_LABEL_SCALE,
    _CD_LABEL_PAD, _CD_LABEL_LIFT, _CD_MIN_BOX, _CD_BADGE_SCALE, _label_char_w, _causal_label_room, _label_lines,
    _place_causal_labels, _week_map_number_head)
from _gch.guide.approval_summary import (  # noqa: E402
    APPROVAL_SCHEMA, APPROVAL_QUESTION, approval_summary_text, _approval_id_for,
    _approval_template_record, DEFAULT_RECORDER, approval_problems)
from _gch.guide.receipts import (  # noqa: E402
    KERNEL_VERSION, RECEIPT_SCHEMA, EVIDENCE_SCHEMA, RENDER_TX_SCHEMA, MD_NAME, HTML_NAME, PDF_NAME, STATE_DIR,
    FROZEN_PLAN_REL, FROZEN_APPROVAL_REL, GUIDE_RECORD_REL, PROJECTION_REL, STAGING_MARKER_REL, RENDER_TX_REL,
    DELIVERY_TX_REL, CLEANUP_TX_REL, PREVIOUS_PREVIEW_REL, STAGED_PREVIEW_REL, STAGED_EVIDENCE_REL,
    RENDER_SCRATCH_REL, WRITE_TMP_PREFIX, RENDER_TX_VERSION, CANONICAL_TEMPORARY_RELS, DECLARED_CHECKS, GOVERNED_RELS,
    _receipt_record, _evidence_record, LEGACY_NOT_CHECKED_PACING_LINE, compose_run_report, _teaching_gate_lines,
    _teaching_wording_lines, _teaching_planning_lines, compose_legacy_run_report, INTERNAL_NAMES, _delivery_tx_path,
    DELIVERY_PHASES, _UNSET, _prior_delivery_before, _canonical_internal_path, _render_tx_record,
    _render_transient_plan, _stranded_write_temps, _delivery_bindings)
# One definition the kernels share (CURR-HARNESS-V1-CODE-CLEANUP-001, decision D4): the record stamps, imported
# under the names they had here, and the lock file _ApprovalLock creates and removes.
from _gch.stamps import _now, _today, _sha256_bytes  # noqa: E402
from _gch import locks as _locks  # noqa: E402

ROOT = os.path.dirname(HERE)
# THE CANONICAL EXECUTION ROOT. The attempt history and its lock live under this repository root.
# SYNTHETIC-VALIDATION SEAM: the dedicated validator re-points EXECUTION_ROOT at an isolated
# temporary mirror so no validation run writes this repository's private state. Nothing else may
# re-point it — no runbook is runnable and no CLI exists — and a re-pointed root buys no authority:
# every record binds its approval, plan, and target by digest regardless of where the history lives.
EXECUTION_ROOT = ROOT

RUNBOOK_REF = "runbook:authoring:weekly_instructor_guide"
# The kernel's profiles are its OWN closed kinds: an active legacy instructor_guide_profile
# (including the weekly-packet profile) can never satisfy this kernel — the kind refuses before
# anything else — and the CONTENT and PRINT authorities are separate records, separately pinned.
PROFILE_KIND = "weekly_instructor_guide_profile"
PRINT_PROFILE_KIND = "weekly_instructor_guide_print_profile"
PROVENANCE_LABEL = "model_drafted_under_approved_plan"

PLAN_SCHEMA = plan_check.SCHEMA
DOCUMENT_SCHEMA = doc_check.SCHEMA
PROJECTION_SCHEMA = proj_check.SCHEMA
# THE COMPOSER REVISION (CURR-HARNESS-V1-AUDIT-FIX-001, Phase 1 decision D4). Revision 2 of the 0.2.0 calm layout's
# HTML composer draws every causal-diagram arrow's label as visible text and prints the week map's first column
# label without cutting it inside a word; revision 1 is the composer as it was, byte for byte. A new production
# or revision composes with the current revision and records it in its receipt; the package check recomposes
# with the revision the receipt names (absent means 1), so a package produced before this change still verifies.
# A rerender reprints the STANDING composition and writes no receipt, so its revision stays the standing one.
COMPOSER_REVISIONS = rr_check.COMPOSER_REVISIONS
COMPOSER_REVISION = rr_check.COMPOSER_REVISION_CURRENT
STAGING_MARKER_SCHEMA = rr_check.STAGING_MARKER_SCHEMA
DELIVERY_TX_SCHEMA = rr_check.DELIVERY_TX_SCHEMA
LEDGER_SCHEMA = rr_check.LEDGER_SCHEMA
LEDGER_VERSION = rr_check.LEDGER_VERSION
_CHAIN_SEED = rr_check.CHAIN_SEED

EVENTS = rr_check.EVENTS
MODES = rr_check.MODES

# Moved verbatim to scripts/_gch/guide/receipts.py (re-exported at the top of this file).


EVIDENCE_REL = os.path.join(STATE_DIR, "render_evidence.yml")
RECEIPT_REL = os.path.join(STATE_DIR, "production_receipt.yml")
REPORT_REL = os.path.join(STATE_DIR, "run_report.md")
RECEIPTS_DIRNAME = os.path.join(STATE_DIR, "receipts")
# Moved verbatim to scripts/_gch/guide/receipts.py (re-exported at the top of this file).


STAGING_SUFFIX = ".wig-staging"
PREVIOUS_SUFFIX = ".wig-previous"
LOCK_SUFFIX = ".lock"
DELIVER_TMP_PREFIX = ".wig-deliver-"
# Every transient a rerender can strand, in the order a finisher removes them.
RENDER_TRANSIENT_RELS = (STAGED_PREVIEW_REL, STAGED_EVIDENCE_REL, PREVIOUS_PREVIEW_REL,
                         RENDER_TX_REL)
DELIVERY_TX_VERSION = rr_check.DELIVERY_TX_VERSION
RENDER_TX_STATES = rr_check.RENDER_TX_STATES
CLEANUP_TX_SCHEMA = rr_check.CLEANUP_TX_SCHEMA
CLEANUP_TX_VERSION = rr_check.CLEANUP_TX_VERSION
# THE ONE canonical meaning literal (V01-012): the composer emits exactly this, and adoption's
# byte-equality makes it material — arbitrary nonblank prose is not this record's meaning.
CLEANUP_TX_MEANING = ("durable digest-bound authority for destroying exactly this displaced "
                      "predecessor; written before the first predecessor byte is deleted, bound "
                      "by the revision terminal, immutable, and cleared only after the "
                      "predecessor root is verified absent")
# Moved verbatim to scripts/_gch/guide/receipts.py (re-exported at the top of this file).


def _posix(rel):
    """The canonical forward-slash spelling of a package-internal path. The admission gate accepts
    ONLY this spelling, raw — no sanitising, no separator replacement — so every kernel caller
    builds admission keys through this one helper (V01-011)."""
    return str(rel).replace("\\", "/")
# THE ADMISSION-KEY SET (V01-010) is narrower than the record-steered recovery set above, and the
# difference is exactly the render scratch: it is a DIRECTORY governed by rendering-phase
# recovery, never an admitted member of a closed package. A directory cannot satisfy file
# admission, and the V01-009 package checker carried an incoherent branch suggesting it could —
# tolerated as an admitted key by the directory walk while the admission re-bind loop required a
# regular file it could hash. Recovery paths keep resolving `scratch_root` through the full
# canonical set; package admission uses only these files.
CANONICAL_ADMISSION_RELS = tuple(rel for rel in CANONICAL_TEMPORARY_RELS
                                 if rel != RENDER_SCRATCH_REL)
LEDGER_DIRNAME = os.path.join(STATE_DIR, "approval_exercises")

WEEKDAY_INDEX = sched_check.WEEKDAY_INDEX
SCHEDULE_SCHEMA = sched_check.SCHEMA
INSTRUCTOR_INPUT_SCHEMA = input_check.SCHEMA
# A public page may TEACH; it may not declare an obligation the syllabus owns. The probe is bounded
# and named: a hit refuses, it is never rewritten. "Worth" and a number count as an obligation only
# when a grading unit follows the number directly (point(s), pt(s), percent, %, credit(s) or mark(s);
# CURR-WEEKLY-GUIDE-OBLIGATION-SCREEN-V01-001, 2026-10-02), so a quantity such as "worth 4.16 mm Hg"
# no longer refuses a page; the screens module states the whole rule. ONE mechanism per concern: the
# pattern lives in this kernel's screens module, and each consumer uses exactly that one (bound public
# pages and each instructor decision's statement here, admitted human strings in the instructor-input
# checker, and each quick check in the teaching document checker).
PUBLIC_OBLIGATION_RX = screens.OBLIGATION_RX
_FIXED_TRAILER_ID = "D416A1B2C3D4E5F60718293A4B5C6D7E"

PDF_TOOLCHAIN_NOTE = "edge_headless_print_to_pdf_plus_pdftotext"
SYNTHETIC_TOOLCHAIN_NOTE = "synthetic_self_test_stub_no_compile"
# The locally installed browser, used ONLY as a local print-to-PDF engine: isolated user-data
# directory, background networking / extensions / sync / component updates disabled, and browser
# headers and footers off. Nothing is installed and no network is reached.
EDGE_CANDIDATES = (
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
)
# THE ONE ENVIRONMENT NAME THAT NAMES THE PRINT ENGINE (CURR-HARNESS-V1-AUDIT-FIX-001). Checked FIRST, before
# the fixed install locations and PATH, so an Edge the operator (or the Studio bridge, from its toolchain's
# `edgePath`) names is the one that prints. Like _pdf_programs' names, a value that is set but cannot be honoured
# is REFUSED, never quietly replaced by another Edge: it must be an absolute path to an existing regular file
# that is not a link, named msedge.exe (msedge where Edge carries no extension). A blank value counts as unset.
EDGE_ENV_NAME = "CURRICULUM_AGENT_V3_EDGE"
EDGE_FILE_NAMES = ("msedge.exe", "msedge")


def _is_link_like(path):
    return art._is_link_like(pathlib.Path(path))


def _paths_overlap(first, second):
    return art._paths_overlap(pathlib.Path(first), pathlib.Path(second))


# Moved verbatim to scripts/_gch/guide/errors.py (re-exported at the top of this file).
# Moved verbatim to scripts/_gch/guide/common.py (re-exported at the top of this file).


def _assert_not_link_backed(path, what="this path"):
    """THE ONE GATE EVERY READ PASSES THROUGH (V01-009).

    Independent review found link-before-read to be positional rather than literal: the survey
    classified package ROOTS and then opened internal members — the staging marker, the receipt,
    the render transaction, the governed inputs, the preview — without classifying any of them.
    Putting the classification at the seams every hash and every parse passes through makes the
    guarantee structural instead of a property of where a caller happened to put a check."""
    if _is_link_like(path):
        _refuse("STOP AND FLAG: %s at %s is a link, junction, or reparse point — it is never "
                "followed, opened, hashed, removed, or overwritten, and nothing through it was "
                "read; a human inspects it" % (what, path))


def _assert_member_link_free(root, rel, what):
    """Classify a package-internal member AND every directory component between the package root
    and it, before that member is opened, parsed, hashed, or removed. An intermediate junction is
    followed silently by a final-component test alone, so every segment is screened."""
    base = os.path.abspath(root)
    path = base
    for seg in str(rel).replace("\\", "/").split("/"):
        if not seg:
            continue
        path = os.path.join(path, seg)
        if os.path.lexists(path):
            _assert_not_link_backed(path, "%s (component of %s)" % (what, rel))


def _sha256_file(path):
    _assert_not_link_backed(path, "the file being hashed")
    return _adg.file_digest(path)


def _make_writable(path):
    """Clear a read-only flag before a delete, keeping every other permission bit
    (CURR-HARNESS-V1-AUDIT-FIX-001). The delete sites used to call `os.chmod(path, stat.S_IWRITE)`, which on
    Windows only clears the read-only attribute but on POSIX sets the mode to exactly 0o200 — a directory so
    changed loses its search bit and its members can no longer be removed. On Windows this is the same act."""
    os.chmod(path, os.stat(path).st_mode | stat.S_IWRITE)


# ---------------------------------------------------------------------------------------------------
# atomic single-file writes and immutable digest-scoped artifacts
# ---------------------------------------------------------------------------------------------------

def _load_yaml(path, what):
    _assert_not_link_backed(path, what)
    if not os.path.isfile(path):
        _refuse("%s does not exist: %s" % (what, path))
    try:
        with open(path, encoding="utf-8") as fh:
            d = yaml.safe_load(fh)
    except yaml.YAMLError as e:
        _refuse("%s is not parseable YAML (%s): %s" % (what, str(e).splitlines()[0], path))
    except UnicodeDecodeError as e:
        # A file saved in another encoding (a Windows codepage, UTF-16) is a controlled refusal that names
        # the file and the byte, never a traceback (CURR-HARNESS-V1-AUDIT-FIX-001).
        _refuse("%s is not UTF-8 text (byte 0x%02x at offset %d cannot be decoded); save it as UTF-8: %s"
                % (what, e.object[e.start] if e.object else 0, e.start, path))
    if not isinstance(d, dict):
        _refuse("%s is not a mapping: %s" % (what, path))
    return d


def _dump_yaml(record):
    return yaml.safe_dump(record, sort_keys=False, allow_unicode=True, width=100000)


def _write_atomic_bytes(path, data):
    """Atomically write EXACT bytes: binary mode, no encoding, no newline translation.

    ADDED at V01-019A (Repair A). `_write_atomic` is a TEXT writer pinned to `newline="\\n"`, which
    is correct for every record this kernel COMPOSES and wrong for anything it COPIES. A copied
    artifact's bytes are its identity, and this is the only writer that may carry one.
    """
    parent = os.path.dirname(os.path.abspath(path))
    os.makedirs(parent, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=WRITE_TMP_PREFIX, dir=parent)
    try:
        with os.fdopen(fd, "wb") as fh:
            fh.write(data)
        last = None
        for _ in range(5):
            try:
                os.replace(tmp, path)
                return
            except PermissionError as e:  # the Drive mirror's transient denial, and only that
                last = e
                import time
                time.sleep(0.2)
        _refuse("atomic replacement of %s was persistently denied (%s) — nothing ordinary escapes "
                "as a raw traceback and the staged bytes were withdrawn" % (path, last))
    finally:
        if os.path.exists(tmp):
            try:
                os.chmod(tmp, os.stat(tmp).st_mode | stat.S_IWRITE)
                os.unlink(tmp)
            except OSError:
                pass


def _freeze_projection_into(staging_root, resolved_emit, input_root):
    """Stage the frozen projection copy and PROVE the standing bytes afterwards.

    Step (5) of Repair A: after the atomic byte write the destination is reclassified as an ordinary
    file and re-read, and its exact bytes are compared with what was written. A freeze that did not
    land byte-for-byte refuses HERE — before promotion and before any terminal — rather than being
    discovered later by the package check against a tree that already stands.
    """
    data = _projection_freeze_bytes(resolved_emit, input_root)
    destination = os.path.join(staging_root, PROJECTION_REL)
    _write_atomic_bytes(destination, data)
    kind = _classify_direct_entry(destination)
    if kind != "file":
        _refuse("the frozen projection copy is %s after its own atomic write — the staged package is "
                "refused rather than promoted" % kind)
    with open(destination, "rb") as fh:
        standing = fh.read()
    if standing != data:
        _refuse("FREEZE VERIFICATION FAILED: the frozen projection copy does not stand as the exact "
                "bytes just written (%s.. on disk vs %s.. intended) — nothing is promoted"
                % (_sha256_bytes(standing)[:12], _sha256_bytes(data)[:12]))
    return standing


def _write_atomic(path, text):
    parent = os.path.dirname(os.path.abspath(path))
    os.makedirs(parent, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=WRITE_TMP_PREFIX, dir=parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
        last = None
        for _ in range(5):
            try:
                os.replace(tmp, path)
                return
            except PermissionError as e:  # the Drive mirror's transient denial, and only that
                last = e
                import time
                time.sleep(0.2)
        _refuse("atomic replacement of %s was persistently denied (%s) — nothing ordinary escapes "
                "as a raw traceback and the staged bytes were withdrawn" % (path, last))
    finally:
        if os.path.exists(tmp):
            try:
                os.unlink(tmp)
            except OSError:
                pass


# TWO MORE CONTROLLED TEST SEAMS (V01-012), inert in every ordinary run. The first fires between
# an exact record's atomic write and its post-write verification; the second fires immediately
# before a terminal binds an exact record's digest — the two windows in which a mutation must
# refuse WITHOUT any terminal being appended.
_BETWEEN_WRITE_AND_VERIFY = [None]
_BEFORE_TERMINAL_BIND = [None]
# ONE MORE CONTROLLED TEST SEAM (V01-013), inert in every ordinary run and unreachable by ordinary
# inputs: it fires inside `_shed_marker` immediately before the final marker recheck — the window
# between the pass that validated the marker's exact identity and the chmod/unlink that consumes
# it. It is a hook, not a failure-injection point: it appears nowhere in the `_maybe_fail`
# accounting, and the validator resets it in `finally`.
_BEFORE_MARKER_SHED = [None]


def _write_exact_record(path, record, what):
    """Compose-serialize-precompute-write-verify, in that order (V01-012).

    The record is serialized ONCE; its expected SHA-256 is computed from those INTENDED bytes
    BEFORE anything is written; exactly those bytes are written atomically; the standing path is
    then required to be a direct regular non-link file whose bytes equal the intended bytes. The
    returned digest is therefore the identity of what this run MEANT to write — never a
    measurement of whatever happens to stand — and it is the only digest a terminal may later
    bind. A mutation between the write and this verification refuses here, before any terminal
    exists to bind anything."""
    text = _dump_yaml(record)
    sha = _sha256_bytes(text.encode("utf-8"))
    _write_atomic(path, text)
    if _BETWEEN_WRITE_AND_VERIFY[0] is not None:
        _BETWEEN_WRITE_AND_VERIFY[0](path)
    if not os.path.lexists(path):
        _refuse("STOP AND FLAG: %s vanished between its atomic write and verification — nothing "
                "was appended, and a human inspects %s" % (what, path))
    _assert_not_link_backed(path, what)
    if not os.path.isfile(path):
        _refuse("STOP AND FLAG: %s at %s is not a regular file after its atomic write — nothing "
                "was appended, and a human inspects it" % (what, path))
    with open(path, "rb") as fh:
        standing = fh.read()
    if _sha256_bytes(standing) != sha:
        _refuse("STOP AND FLAG: %s does not stand as the exact bytes this run serialized — it "
                "changed between the atomic write and verification, so it carries no authority "
                "and nothing was appended; a human inspects %s" % (what, path))
    return sha


def _write_scoped(path, text):
    """Digest-scoped artifacts are immutable: identical bytes are recognized, different bytes refuse."""
    if os.path.islink(path):
        _refuse("refusing to write through a link at %s" % path)
    if os.path.exists(path):
        with open(path, encoding="utf-8") as fh:
            existing = fh.read()
        if existing == text:
            return False
        _refuse("plan artifacts are immutable and digest-scoped; %s already exists with different "
                "content and is never overwritten" % path)
    _write_atomic(path, text)
    return True


def _safe_input_path(input_root, rel, what):
    p = plan_check._rel_path_problem(rel, what)
    if p:
        _refuse(p)
    raw = str(rel).replace("\\", "/")
    walk = os.path.abspath(input_root)
    for seg in raw.split("/"):
        walk = os.path.join(walk, seg)
        if _is_link_like(walk):
            _refuse("%s traverses a symlink or junction at %s — declared sources are opened as "
                    "declared, never through a link" % (what, walk))
    resolved = os.path.abspath(os.path.join(input_root, raw))
    root = os.path.abspath(input_root)
    if os.path.commonpath([resolved, root]) != root:
        _refuse("%s escapes the session input root (%r)" % (what, rel))
    return resolved


def _bound_bytes(input_root, rel, sha, what):
    path = _safe_input_path(input_root, rel, what)
    if not os.path.isfile(path):
        _refuse("%s names %r, which does not exist under the input root" % (what, rel))
    with open(path, "rb") as fh:
        data = fh.read()
    actual = _sha256_bytes(data)
    if actual != str(sha):
        _refuse("SOURCE DRIFT: %s (%r) no longer matches the digest the plan bound (%s.. vs %s..) — "
                "a changed or substituted source is a material plan change and takes a revised plan "
                "and a fresh approval; it is never re-hashed into agreement" % (what, rel, actual[:12], str(sha)[:12]))
    return data


# ---------------------------------------------------------------------------------------------------
# the schedule authority — the ONLY source of meeting instances
# ---------------------------------------------------------------------------------------------------

def load_schedule(data, what="the schedule", course_label=None, term=None, course_version=None,
                  offering=None):
    """Parse and validate through the CANONICAL schedule checker; refuse the first problem. The
    schedule is the OFFERING authority: its structured offering and course-version identity must
    equal the plan's exactly, so a sibling offering's calendar can never stand in."""
    try:
        d = yaml.safe_load(data.decode("utf-8"))
    except (UnicodeDecodeError, yaml.YAMLError) as e:
        _refuse("%s is not strict UTF-8 YAML (%s)" % (what, str(e).splitlines()[0]))
    errs = sched_check.validate_record(d, course_label=course_label, term=term,
                                       course_version=course_version, offering=offering)
    if errs:
        _refuse("%s does not validate: %s" % (what, errs[0]))
    return d


def _legacy_schedule_body_removed(d, what):
    if False:  # the inline grammar moved to check_weekly_instructor_guide_schedule (V01-002)
        pass


def _scope_slug(label):
    return sched_check.scope_slug(label)


def derive_meeting_instances(schedule, week_number):
    """The meeting inventory of the selected week, from the schedule's own row and nothing else."""
    row = None
    for r in schedule.get("weeks") or []:
        if r.get("week") == week_number:
            row = r
            break
    if row is None:
        _refuse("the schedule declares no week %s — a guide cannot cover a week the calendar does "
                "not carry" % week_number)
    instances = []
    for i, m in enumerate(row.get("meetings") or []):
        instance = {
            "scope_id": _scope_slug(m["label"]),
            "weekday": m["weekday"],
            "date": str(m["date"]),
            "order_index": i + 1,
            "label": str(m["label"]),
        }
        # slot and time are OFFERING FACTS: carried exactly where the canonical schedule declares
        # them, absent entirely where it does not. Nothing invents one.
        if m.get("slot") is not None:
            instance["slot"] = str(m["slot"])
        if m.get("time") is not None:
            instance["time"] = str(m["time"])
        instances.append(instance)
    drops = [{"weekday": m["weekday"], "date": str(m["date"]), "reason": str(m["reason"])}
             for m in (row.get("no_class") or [])]
    if not instances:
        _refuse("the schedule's own row for week %s excludes every meeting — a week with no meeting "
                "is not a week this kernel can describe" % week_number)
    return instances, drops, row


# ---------------------------------------------------------------------------------------------------
# instructor input — human teaching judgments, organized and never invented
# ---------------------------------------------------------------------------------------------------

def load_instructor_input(data, controls, kinds, what="the instructor-input record",
                          course_label=None,
                          term=None, course_version=None, offering=None, meeting_scopes=None,
                          week=None):
    """Parse and validate through the CANONICAL instructor-input checker; refuse the first
    problem. The checker owns the closed grammar, the human gate, the privacy attestation, the
    recursive privacy/authority screens over the statement AND every typed-value leaf, the exact
    offering identity, and the MEETING-SCOPE CHAIN — a meeting-scoped control binds one exact week
    and one exact schedule-derived meeting — and their honestly stated limits.

    `controls` is the control authority read from the plan's PINNED, digest-verified content
    profile. It is required: this seam never falls back to the canonical record on disk."""
    try:
        d = yaml.safe_load(data.decode("utf-8"))
    except (UnicodeDecodeError, yaml.YAMLError) as e:
        _refuse("%s is not strict UTF-8 YAML (%s)" % (what, str(e).splitlines()[0]))
    errs = input_check.validate_record(d, controls, kinds, course_label=course_label, term=term,
                                       course_version=course_version, offering=offering,
                                       meeting_scopes=meeting_scopes, week=week)
    if errs:
        _refuse("%s does not validate: %s" % (what, errs[0]))
    return d


def carried_decisions(instructor_input, week_number):
    """Term decisions plus THIS week's decisions; never a sibling week's. The carried index
    PRESERVES the scope chain — week and meeting_scope — so a meeting-scoped decision stays bound
    to the one meeting it was made for and nothing carries it sideways."""
    carried = []
    for dec in instructor_input.get("decisions") or []:
        scope = dec.get("scope")
        if scope == "term" or (scope in ("week", "meeting") and dec.get("week") == week_number):
            entry = {"decision_id": dec["decision_id"], "kind": dec["kind"],
                     "scope": scope, "decided_by": dec["decided_by"],
                     "statement": dec["statement"]}
            if scope in ("week", "meeting"):
                entry["week"] = dec.get("week")
            if scope == "meeting":
                entry["meeting_scope"] = dec.get("meeting_scope")
            if dec.get("control_ref") is not None:
                entry["control_ref"] = dec.get("control_ref")
            if dec.get("value") is not None:
                entry["value"] = dec.get("value")
            carried.append(entry)
    return carried


# ---------------------------------------------------------------------------------------------------
# plan resolution — idempotent, byte-bound, schedule-derived
# ---------------------------------------------------------------------------------------------------

def load_plan(path):
    d = _load_yaml(path, "the plan")
    if d.get("schema_type") != PLAN_SCHEMA:
        _refuse("the plan does not declare schema_type %s: %s" % (PLAN_SCHEMA, path))
    d["_source_path"] = os.path.abspath(path).replace("\\", "/")
    d["_source_digest"] = _sha256_file(path)
    return d


def _pin_profile(plan, key, kind, checker, what):
    """Resolve ONE profile pin through THE shared invariant — the same one the package checker and
    the plan checker use (V01-006).

    Independent review found three pin gates of three different strengths, the weakest of which
    hashed and loaded whatever `template_profiles/../../..` resolved to. There is now exactly one
    resolver: `profile_check.load_pinned_record` screens the pin's syntax with no filesystem touch,
    sweeps every path segment for links/junctions/reparse points, proves REAL-PATH containment
    beneath this repository's own template_profiles directory, requires a regular file, verifies the
    exact SHA-256 BEFORE the bytes are parsed, and only then asserts identity, kind, version,
    surface, lifecycle, and validation scope. No fallback scan, no optional digest, and no refusal
    message derived from unverified bytes."""
    prof = plan.get(key) or {}
    record, problems = profile_check.load_pinned_record(prof, ROOT, kind,
                                                        "the plan's %s pin" % what)
    if problems:
        _refuse("the plan's %s pin does not resolve safely: %s" % (what, problems[0]))
    ref = str(prof.get("ref") or "")
    version = str(prof.get("version") or "")
    rel = str(prof.get("record_path"))
    record_path = os.path.join(ROOT, *rel.split("/"))
    perrs = checker.validate_record(record)
    if perrs:
        _refuse("the pinned %s record does not validate: %s" % (what, perrs[0]))
    return {"ref": ref, "template_kind": kind, "version": version, "record_path": rel,
            "record_sha256": _sha256_file(record_path)}, record


def _live_selector():
    """The current-default selector, measured EXACTLY as its checker measures it.

    Reading it more weakly than check:weekly_instructor_guide_default_authority validates it would
    let a selector the checker would reject still steer a live run. Nothing is written here.
    """
    path, problems = da_check.resolve_decision_path(
        da_check.SELECTOR_RECORD, ROOT, "the Weekly Instructor Guide current-default selector")
    if problems:
        _refuse("the current-default selector does not resolve safely: %s" % problems[0])
    try:
        with open(path, encoding="utf-8") as fh:
            selector = yaml.safe_load(fh) or {}
    except (OSError, UnicodeDecodeError) as exc:
        _refuse("the current-default selector could not be read (%s)"
                % " ".join(str(exc).split())[:160])
    except yaml.YAMLError as exc:
        _refuse("the current-default selector is not parseable YAML (%s)"
                % " ".join(str(exc).split())[:160])
    if not isinstance(selector, dict) or selector.get("schema_type") != da_check.SELECTOR_SCHEMA:
        _refuse("%s is not a %s record" % (da_check.SELECTOR_RECORD, da_check.SELECTOR_SCHEMA))
    findings = da_check.validate_default_selector(selector, root=ROOT)
    if findings:
        _refuse("the current-default selector does not validate; no plan resolves from an unsound "
                "selector:\n  - " + "\n  - ".join(str(f) for f in findings[:6]))
    return selector


def _load_epoch(rel, sha, what):
    """Load ONE epoch, digest before content, and validate it as an owner decision."""
    record, problems = da_check.load_epoch(rel, ROOT, what, expected_sha=sha)
    if problems:
        _refuse("%s does not resolve safely: %s" % (what, problems[0]))
    findings = da_check.validate_owner_decision(record, root=ROOT, self_rel=str(rel))
    if findings:
        _refuse("%s does not validate; no plan resolves from an unsound epoch:\n  - " % what
                + "\n  - ".join(str(f) for f in findings[:6]))
    return record


def _selector_identity(selector):
    return {"record": da_check.SELECTOR_RECORD,
            "schema_type": da_check.SELECTOR_SCHEMA,
            "selector_version": str(selector.get("selector_version") or "")}


def _standing_selection(plan):
    """Resolve THE default authority for this plan, and the standing content/print selections.

    Two paths, one outcome shape:

      * a plan that ALREADY RECORDS its default authority re-measures the epoch it actually bound,
        by that exact path and digest. The current selector is still read — its IDENTITY is bound,
        so a plan re-measured against a differently versioned authority structure refuses — but the
        selector never supplies the epoch. This is what makes later default drift unable to change
        an approved plan: repointing the selector at a new epoch leaves every recorded plan
        resolving from its own.
      * a NEW plan reads the selector, takes the epoch it names, and records it.
    """
    selector = _live_selector()
    identity = _selector_identity(selector)
    recorded = plan.get("default_authority")
    if recorded is not None:
        if not isinstance(recorded, dict):
            _refuse("the plan's default_authority is not a mapping")
        rec_sel = recorded.get("selector") or {}
        have = {k: str(rec_sel.get(k) or "") for k in ("record", "schema_type", "selector_version")}
        if have != identity:
            _refuse("STALE SELECTOR IDENTITY: this plan resolved against selector %r at version "
                    "%r and the standing selector is %r at version %r — an approved plan is never "
                    "re-measured against a differently identified authority structure"
                    % (have.get("record"), have.get("selector_version"),
                       identity["record"], identity["selector_version"]))
        rec_ep = recorded.get("epoch") or {}
        rel = str(rec_ep.get("record") or "")
        sha = str(rec_ep.get("sha256") or "")
        if not rel or not sha:
            _refuse("the plan's recorded default authority names no epoch record and digest")
        epoch = _load_epoch(rel, sha, "the plan's recorded default epoch")
        if str(epoch.get("decision_id") or "") != str(rec_ep.get("decision_id") or ""):
            _refuse("STALE EPOCH IDENTITY: the plan bound epoch %r and %s carries decision_id %r"
                    % (rec_ep.get("decision_id"), rel, epoch.get("decision_id")))
        if str(epoch.get("epoch_version") or "") != str(rec_ep.get("epoch_version") or ""):
            _refuse("STALE EPOCH VERSION: the plan bound epoch version %r and %s carries %r"
                    % (rec_ep.get("epoch_version"), rel, epoch.get("epoch_version")))
        pins_supplied = str(recorded.get("pins_supplied") or "")
        if pins_supplied not in plan_check.PINS_SUPPLIED:
            _refuse("the plan's recorded default authority declares pins_supplied %r, which is "
                    "outside the closed set %s"
                    % (pins_supplied, list(plan_check.PINS_SUPPLIED)))
    else:
        current = selector.get("current_epoch") or {}
        rel = str(current.get("record") or "")
        sha = str(current.get("sha256") or "")
        if not rel or not sha:
            _refuse("the current-default selector names no epoch record and digest")
        epoch = _load_epoch(rel, sha, "the current-default epoch the selector names")
        if str(epoch.get("decision_id") or "") != str(current.get("decision_id") or ""):
            _refuse("the current-default selector names epoch %r and %s carries decision_id %r — a "
                    "selector that points at one epoch and identifies another steers nothing"
                    % (current.get("decision_id"), rel, epoch.get("decision_id")))
        # How the REQUEST declared its pins is decided here, once, and then carried forever.
        has_content = plan.get("profile") is not None
        has_print = plan.get("print_profile") is not None
        if has_content != has_print:
            _refuse("HALF PAIR: the request names %s profile pin and not the other. A plan either "
                    "names BOTH the content and print profiles exactly or names NEITHER and "
                    "inherits the standing pair; naming one and inheriting the other would let a "
                    "silent default and an explicit choice disagree about the same document"
                    % ("the content" if has_content else "the print"))
        pins_supplied = "both" if has_content else "neither"
    defaults = (epoch or {}).get("standing_defaults") or {}
    standing = {}
    # NOTE the loop-local names. `rel`/`sha` above are THE EPOCH's path and digest and are returned
    # below; naming the per-profile pin fields the same thing silently rebound them, and the epoch
    # ended up recorded with the last profile's digest. Kept distinct on purpose.
    for slot in ("content_profile", "print_profile"):
        pin = defaults.get(slot) or {}
        ref = str(pin.get("profile") or "").strip()
        version = str(pin.get("version") or "").strip()
        pin_record = str(pin.get("record") or "").strip()
        pin_sha = str(pin.get("sha256") or "").strip()
        # V01-019A repair B: an exact standing selection is FOUR facts. Anything less is not a
        # selection this kernel will resolve, because id and version alone cannot distinguish a
        # record from a same-version rewrite of itself.
        if not ref or not version or not pin_record or not pin_sha:
            _refuse("the recorded epoch %s pins no exact standing %s — an exact selection is the "
                    "profile id, its exact version, the governed record path, AND the raw SHA-256"
                    % (rel, slot))
        standing[slot] = {"profile": ref, "version": version,
                          "record": pin_record, "sha256": pin_sha}
    return {"selector": identity,
            "epoch": {"decision_id": str(epoch.get("decision_id") or ""),
                      "epoch_version": str(epoch.get("epoch_version") or ""),
                      "record": str(rel), "sha256": str(sha)},
            "content_profile": standing["content_profile"],
            "print_profile": standing["print_profile"],
            "pins_supplied": pins_supplied}


def _pin_from_standing(standing, kind, what):
    """Build a full profile pin from a standing selection — by the epoch's EXACT path and digest.

    REPAIRED at V01-019A (repair B). This seam used to take only the id and version from the epoch,
    SEARCH template_profiles/ for a record carrying that id, and then compute a digest from whatever
    it found. That is "resolve by searching for a matching identity", which the pin discipline
    forbids everywhere else in this kernel, and it meant a same-id, same-version rewrite of the
    selected profile was adopted silently.

    The epoch now pins the governed path and the raw SHA-256, so the pin is READ from the decision
    rather than discovered: `da_check.load_pinned_profile` re-applies the full route/ancestry/
    containment/kind screens and verifies the digest BEFORE parsing. The digest a plan binds is the
    digest the OWNER recorded, not one this code derived from the filesystem — which is what makes
    an inherited pin and an explicitly named pin provably the same object.
    """
    ref = standing["profile"]
    record, problems = da_check.load_pinned_profile(standing, ROOT, "the standing %s" % what)
    if problems:
        _refuse("the standing %s does not resolve safely: %s" % (what, problems[0]))
    rel = str(standing["record"])
    if str(record.get("id") or "") != ref:
        _refuse("the standing %s at %s carries id %r and the epoch selects %r — the path and the "
                "identity must name the same record" % (what, rel, record.get("id"), ref))
    if str(record.get("template_kind") or "") != kind:
        _refuse("the standing %s %r carries template_kind %r, not %s"
                % (what, ref, record.get("template_kind"), kind))
    if str(record.get("version") or "") != standing["version"]:
        _refuse("STALE STANDING VERSION: the current default epoch selects %s at version %s and "
                "the record on disk is at %r — a stale-version selection binds nothing"
                % (ref, standing["version"], record.get("version")))
    return {"ref": ref, "template_kind": kind, "version": standing["version"],
            "record_path": rel, "record_sha256": str(standing["sha256"])}


def _profile_pin(plan):
    """Both pins: the CONTENT shape authority and the PRINT presentation authority.

    REWRITTEN at V01-019. The pins used to be mandatory plan fields. They are now resolved against
    the standing default authority: a request may omit BOTH and inherit the selected pair, or name
    that exact pair and resolve identically. Everything else refuses — a half pair, an unselected or
    conflicting profile, or a stale version, path, digest, epoch identity, or selector identity.
    """
    authority = _standing_selection(plan)
    supplied = plan.get("profile") is not None or plan.get("print_profile") is not None
    if not supplied:
        # INHERIT. Both pins are synthesized from the standing selection and then run through the
        # SAME shared pin invariant an explicitly pinned plan runs through — no weaker path exists.
        working = dict(plan)
        working["profile"] = _pin_from_standing(authority["content_profile"], PROFILE_KIND,
                                                "content profile")
        working["print_profile"] = _pin_from_standing(authority["print_profile"],
                                                      PRINT_PROFILE_KIND, "print profile")
    else:
        if plan.get("profile") is None or plan.get("print_profile") is None:
            _refuse("HALF PAIR: the request names %s profile pin and not the other. A plan either "
                    "names BOTH the content and print profiles exactly or names NEITHER and "
                    "inherits the standing pair"
                    % ("the content" if plan.get("profile") is not None else "the print"))
        working = plan
    pin, record = _pin_profile(working, "profile", PROFILE_KIND, profile_check, "content profile")
    if record.get("granularity") != "one_week" or \
            record.get("audience") != "course_offering_instructor":
        _refuse("the pinned content profile %r is not a one_week course-offering profile"
                % pin["ref"])
    print_pin, print_record = _pin_profile(working, "print_profile", PRINT_PROFILE_KIND,
                                           print_check, "print profile")
    # THE SELECTION GATE. Whether the pins were inherited or named, they must BE the standing
    # selection, exactly. This is what refuses an unselected or conflicting profile and a stale
    # version in the explicitly-pinned case; the inherited case cannot fail it by construction,
    # and is measured anyway rather than trusted.
    # THE SELECTION GATE, now EXACT on all four facts (V01-019A repair B). Comparing id and version
    # only would let an explicitly pinned plan bind a different PATH or different BYTES than the
    # owner selected and still pass, so an explicit pin and an inherited pin could name the same id
    # at the same version and be different objects. All four must agree, which is what makes
    # "explicit and inherited converge" a proven property rather than a hope.
    for slot, actual, what in (("content_profile", pin, "content profile"),
                               ("print_profile", print_pin, "print profile")):
        want = authority[slot]
        if actual["ref"] != want["profile"]:
            _refuse("UNSELECTED PROFILE: the plan pins %s as its %s and the current default epoch "
                    "selects %s — a plan resolves the SELECTED pair or refuses; it never silently "
                    "adopts a profile no owner decision names"
                    % (actual["ref"], what, want["profile"]))
        if str(actual["version"]) != want["version"]:
            _refuse("STALE PROFILE VERSION: the plan pins %s at version %s and the current default "
                    "epoch selects version %s — the selection is exact id AND version"
                    % (actual["ref"], actual["version"], want["version"]))
        if str(actual["record_path"]) != want["record"]:
            _refuse("WRONG SELECTED PATH: the plan pins %s at %s and the current default epoch "
                    "selects the record at %s — the selection names one governed path, and a "
                    "same-identity record somewhere else is not it"
                    % (actual["ref"], actual["record_path"], want["record"]))
        if str(actual["record_sha256"]) != want["sha256"]:
            _refuse("WRONG SELECTED BYTES: the plan pins %s at digest %s.. and the current default "
                    "epoch selects %s.. — a same-id, same-version rewrite of a selected profile is "
                    "a different object and never resolves as the selection"
                    % (actual["ref"], str(actual["record_sha256"])[:12], want["sha256"][:12]))
    return pin, record, print_pin, print_record, authority


def verify_sources(plan, input_root, controls, kinds, *, synthetic_export_evaluation=False,
                   activation_authority_root=None):
    """Re-derive every byte-bound source. Returns the loaded world; refuses drift.

    `controls` is the pinned content profile's own control authority, resolved by the caller before
    any source is read, so instructor input is measured against what THIS plan pinned.

    `synthetic_export_evaluation` (V01-002, finding 1) is the IN-PROCESS synthetic evaluation seam
    for a planning export: reachable from no CLI, it admits ONLY a `synthetic_evaluation` export
    (the record the producer's synthetic path writes from a program whose bound syllabus status
    the ordinary program surface refuses). The ordinary path admits ONLY an `ordinary` export,
    and only while the producer seam is ACTIVE under the governed root — today it is not, so
    every export refuses on the ordinary path. Grammar 0.1.0 is untouched by the keyword."""
    sources = plan.get("sources") or {}
    world = {}

    syl = sources.get("official_syllabus") or {}
    syl_bytes = _bound_bytes(input_root, syl.get("path"), syl.get("sha256"), "the official syllabus")
    try:
        syl_text = syl_bytes.decode("utf-8")
    except UnicodeDecodeError:
        _refuse("the official syllabus is not strict UTF-8 — the deterministic read admits nothing "
                "else in this synthetic kernel")
    normalized = _normalize_ws(syl_text)
    for fact in syl.get("facts") or []:
        evidence = _normalize_ws(fact.get("evidence") or "")
        if evidence and evidence not in normalized:
            _refuse("SYLLABUS EVIDENCE MISMATCH: fact %r quotes %r, which does not appear in the "
                    "bound syllabus text — every relied-on fact rests on words the official syllabus "
                    "actually says" % (fact.get("fact_id"), fact.get("evidence")))
    world["syllabus_text"] = syl_text

    course = plan.get("course") or {}
    # THE IDENTITY CHAIN, level 1: the official syllabus is the COURSE-LEVEL identity authority —
    # label, title, and term, each resting on words the syllabus actually says. It is not asked to
    # invent offering or section logistics; the canonical schedule owns those.
    identity = syl.get("identity") or {}
    ev = _normalize_ws(identity.get("evidence") or "")
    if ev and ev not in normalized:
        _refuse("SYLLABUS IDENTITY MISMATCH: the plan's syllabus identity quotes %r, which does "
                "not appear in the bound syllabus text — course identity rests on the syllabus's "
                "own words" % identity.get("evidence"))
    for ident_field, plan_field, label in (("course_label", "label", "course label"),
                                          ("title", "title", "title"),
                                          ("term", "term", "term")):
        if str(identity.get(ident_field) or "") != str(course.get(plan_field) or ""):
            _refuse("SYLLABUS IDENTITY MISMATCH: the syllabus identity names %s %r and the plan "
                    "binds %r — the official syllabus is the course-level identity authority and a "
                    "plan may not drift from it"
                    % (label, identity.get(ident_field), course.get(plan_field)))

    sched = sources.get("schedule_calendar") or {}
    sched_bytes = _bound_bytes(input_root, sched.get("path"), sched.get("sha256"),
                               "the schedule calendar")
    # THE IDENTITY CHAIN, level 2: the canonical schedule is the OFFERING authority. Offering
    # identity is read from its structured field, never parsed out of a display label.
    world["schedule"] = load_schedule(sched_bytes, course_label=course.get("label"),
                                      term=course.get("term"),
                                      course_version=course.get("version"),
                                      offering=course.get("offering"))

    pub = sources.get("public_course") or {}
    members = {}
    for m in pub.get("members") or []:
        data = _bound_bytes(input_root, m.get("path"), m.get("sha256"),
                            "public course member %r" % m.get("path"))
        try:
            text = data.decode("utf-8")
        except UnicodeDecodeError:
            _refuse("public course member %r is not strict UTF-8" % m.get("path"))
        hit = PUBLIC_OBLIGATION_RX.search(text)
        if hit:
            _refuse("the public course page %r declares an assessment obligation (%r) — the official "
                    "syllabus is the sole authority for course obligations and the assessment "
                    "inventory, and a public page can neither invent nor remove one"
                    % (m.get("path"), hit.group(0)))
        members[str(m.get("path"))] = text
    world["public_members"] = members

    proj = sources.get("assessment_projection") or {}
    world["projection"] = None
    if proj.get("status") == "available":
        pdata = _bound_bytes(input_root, proj.get("path"), proj.get("sha256"),
                             "the assessment projection")
        record = yaml.safe_load(pdata.decode("utf-8"))
        errs = proj_check.validate_record(record)
        if errs:
            _refuse("the bound assessment projection does not validate: %s" % errs[0])
        # ADMISSION BY GRAMMAR (CURR-ASSESSMENT-GUIDE-METADATA-V01-001). A grammar 0.1.0 record is
        # admitted ONLY under the explicit synthetic-fixture literal, exactly as before — that gate
        # is not widened. A planning export (grammar 0.3.0) is admitted ONLY under its own
        # authority literal, ONLY through the execution-scope rule the projection checker states
        # once for both sides (V01-002: an ordinary export needs the ACTIVE producer seam, which
        # no owner has recorded, so real-input consumption is unavailable; a synthetic evaluation
        # export enters only through the in-process seam), AND when the calendar bytes it was
        # placed against are the exact schedule this plan binds: a stale or substituted calendar
        # refuses here. Byte binding still establishes immutability of what was bound, never
        # source authority; source authority for an export rests with the producer's own
        # verification and re-derivation check, which the guide never performs because it never
        # opens the program.
        problem = proj_check.admitted_authority_problem(record)
        if problem:
            _refuse("the bound assessment projection FAILS CLOSED: %s" % problem)
        problem = proj_check.admitted_scope_problem(
            record, synthetic_evaluation=bool(synthetic_export_evaluation),
            root=activation_authority_root)
        if problem:
            _refuse("the bound planning export is not admitted on this path: %s" % problem)
        if proj_check.record_grammar(record) == proj_check.GRAMMAR_EXPORT:
            bound_sched = str(sched.get("sha256") or "")
            placed_against = str((record.get("provenance") or {}).get("schedule_sha256") or "")
            if placed_against != bound_sched:
                _refuse("STALE OR SUBSTITUTED CALENDAR: the planning export was placed against "
                        "calendar bytes %s.. and this plan binds the calendar %s..; teaching-week "
                        "and meeting placement are only as good as the calendar they were derived "
                        "from, so the export must be re-derived against this exact calendar"
                        % (placed_against[:12], bound_sched[:12]))
        if str(record.get("course_label")) != str(course.get("label")) or \
                str(record.get("term")) != str(course.get("term")):
            _refuse("the bound assessment projection names %r / %r, not the plan's %r / %r — "
                    "exact course and term binding, never a resemblance"
                    % (record.get("course_label"), record.get("term"),
                       course.get("label"), course.get("term")))
        if record.get("week") != (plan.get("week") or {}).get("number"):
            _refuse("the bound assessment projection covers week %r, not the plan's week %r — "
                    "placement is relative to the course schedule" % (record.get("week"),
                                                                      (plan.get("week") or {}).get("number")))
        inventory = {str(f.get("family")) for f in (syl.get("facts") or [])
                     if isinstance(f, dict) and f.get("kind") == "assessment_inventory"}
        week_number = (plan.get("week") or {}).get("number")
        week_row = next((r for r in (world["schedule"].get("weeks") or [])
                         if r.get("week") == week_number), {}) or {}
        week_weekdays = {m.get("weekday") for m in (week_row.get("meetings") or [])
                         if isinstance(m, dict)}
        for e in record.get("entries") or []:
            if str(e.get("family")) not in inventory:
                _refuse("the projection projects a %r assessment, which the official syllabus's "
                        "own assessment inventory does not declare — every projected assessment "
                        "maps to the syllabus inventory, and the projection can neither add nor "
                        "remove one" % e.get("family"))
            hint = e.get("meeting_hint")
            if hint is not None and hint != "unscheduled" and hint not in week_weekdays:
                _refuse("the projection places %r at %r, which the authoritative schedule week "
                        "does not meet — a meeting hint is explicitly unscheduled or matches a "
                        "real meeting" % (e.get("assessment_ref"), hint))
        world["projection"] = record
    elif proj.get("status") == "absent" and proj.get("essential") is True:
        _refuse("the plan declares the assessment metadata essential and the projection is absent — "
                "absence is a blocker here, and it is never inferred from private material")

    instr = sources.get("instructor_input") or {}
    idata = _bound_bytes(input_root, instr.get("path"), instr.get("sha256"),
                         "the instructor-input record")
    # THE IDENTITY CHAIN, level 5: instructor input binds the same offering exactly, and every
    # meeting-scoped decision is judged against THIS week's schedule-derived meetings.
    week_number = (plan.get("week") or {}).get("number")
    try:
        scopes = tuple(m["scope_id"] for m in derive_meeting_instances(world["schedule"],
                                                                       week_number)[0])
    except WeeklyInstructorGuideError:
        scopes = None
    world["instructor_input"] = load_instructor_input(
        idata, controls, kinds, course_label=course.get("label"), term=course.get("term"),
        course_version=course.get("version"), offering=course.get("offering"),
        meeting_scopes=scopes, week=week_number)
    # THE AUTHORITY HIERARCHY, enforced downward: instructor input controls human teaching
    # judgments and NOTHING the official syllabus owns. A decision that declares a course
    # obligation is a lower authority overriding a higher one, and it refuses by name rather than
    # being quietly carried.
    for dec in (world["instructor_input"].get("decisions") or []):
        hit = PUBLIC_OBLIGATION_RX.search(str(dec.get("statement") or ""))
        if hit:
            _refuse("the instructor decision %r declares a course obligation (%r) — the official "
                    "syllabus is the sole authority for obligations and the assessment inventory, "
                    "and a lower authority may supplement but never silently override a higher one"
                    % (dec.get("decision_id"), hit.group(0)))
    return world


def resolve_plan(plan, input_root, *, synthetic_export_evaluation=False,
                 activation_authority_root=None):
    """Validate a request or resolved plan against the world and return the resolved form.

    Idempotent: resolving an already-resolved plan reproduces it byte-for-byte, so digest equality
    is the material-drift measurement. `synthetic_export_evaluation` is the in-process synthetic
    evaluation seam for a planning export (see verify_sources); no CLI passes it.
    """
    base_errs = plan_check.validate_record(plan, resolved=False)
    if base_errs:
        _refuse("the plan does not validate: %s" % base_errs[0])
    # THE CONTROL AUTHORITY IS RESOLVED FIRST (V01-005). The pinned content profile is verified by
    # identity, kind, version, path, digest, lifecycle, and surface, and its OWN teaching-control
    # declarations become the authority every downstream check measures against. Resolving it
    # before any source is read is what makes the profile authoritative rather than mirrored: there
    # is no path here that reads the canonical record from disk instead.
    pin, profile_record, print_pin, print_record, authority = _profile_pin(plan)
    controls, control_problems = input_check.normalize_controls(profile_record)
    kinds, kind_problems = input_check.normalize_decision_kinds(profile_record)
    if kind_problems:
        _refuse("the pinned content profile's decision-kind declarations do not validate: %s — a "
                "plan cannot pin a kind authority this runtime cannot enforce" % kind_problems[0])
    if control_problems:
        _refuse("the pinned content profile's teaching-control declarations do not validate: %s — "
                "a plan cannot pin a control authority this runtime cannot enforce"
                % control_problems[0])
    # GRADED WORK LEAVES THE TEACHING FORMAT (CURR-WEEKLY-GUIDE-TEACHING-FORMAT-V01-001, corrective
    # 001). Switched on only by the pinned content profile's own declaration, and checked before any
    # source is read: a teaching-format plan declares no class-time allocations and binds no
    # assessment projection or planning export, so nothing about graded work is derived for it. The
    # first format's graded-work handling is untouched.
    if tfmt.excludes_graded_work(profile_record):
        if plan_check.TIMING_REQUEST_KEY in plan:
            _refuse("This plan uses the teaching format, which leaves graded work out of the guide, so "
                    "it cannot set class time aside for graded work. Remove %s from the request."
                    % plan_check.TIMING_REQUEST_KEY)
        proj_status = ((plan.get("sources") or {}).get("assessment_projection") or {}).get("status")
        if proj_status != "not_applicable":
            _refuse("This plan uses the teaching format, which leaves graded work out of the guide, so "
                    "it binds no assessment projection or planning export (the request declares it "
                    "%r). Declare sources.assessment_projection as not_applicable, with that reason."
                    % proj_status)
    world = verify_sources(plan, input_root, controls, kinds,
                           synthetic_export_evaluation=synthetic_export_evaluation,
                           activation_authority_root=activation_authority_root)

    week_number = (plan.get("week") or {}).get("number")
    instances, drops, row = derive_meeting_instances(world["schedule"], week_number)
    if str(row.get("start_date")) != str((plan.get("week") or {}).get("start_date")) or \
            str(row.get("end_date")) != str((plan.get("week") or {}).get("end_date")):
        _refuse("the plan's week boundaries do not equal the schedule's own row — the schedule is "
                "the authority for week boundaries")
    declared = plan.get("meeting_instances")
    if declared is not None and declared != instances:
        _refuse("the plan's meeting inventory disagrees with the bound schedule — an invented, "
                "dropped, or reordered meeting refuses; the schedule is the only meeting authority")
    declared_drops = plan.get("dropped_meetings")
    if declared_drops is not None and declared_drops != drops:
        _refuse("the plan's dropped meetings disagree with the bound schedule's own row")

    carried = carried_decisions(world["instructor_input"], week_number)
    declared_decisions = plan.get("instructor_decisions")
    if declared_decisions is not None and declared_decisions != carried:
        _refuse("the plan's carried instructor decisions disagree with the bound instructor-input "
                "record — the kernel organizes human decisions and never invents, defaults, or "
                "carries one across weeks")
    # NOTHING DROPPED SILENTLY (CURR-WEEKLY-GUIDE-TEACHING-FORMAT-V01-001, corrective 002). The teaching
    # format reads none of the first format's teaching controls and prints no decision about one
    # meeting, so a carried decision it would not print is refused here, by name, rather than carried
    # and printed nowhere. Gated on the pinned profile's own declaration; the first format carries
    # every decision exactly as before.
    if tfmt.teaching_format_of(profile_record) is not None:
        unused = tfmt.unused_decisions(carried, profile_record)
        if unused:
            named = []
            for dec, why in unused:
                if why == "meeting":
                    named.append("%s (%s, made for the %s meeting)"
                                 % (dec.get("decision_id"), dec.get("control_ref") or dec.get("kind"),
                                    str(dec.get("meeting_scope") or "?").capitalize()))
                elif why == "control":
                    named.append("%s (%s, a teaching control this format does not read)"
                                 % (dec.get("decision_id"), dec.get("control_ref")))
                else:
                    named.append("%s (a %s decision, which no section of this format prints)"
                                 % (dec.get("decision_id"), dec.get("kind")))
            _refuse("This plan uses the teaching format, which does not use %d of the instructor "
                    "decisions this plan carries, so they would print nowhere in the guide: %s. The "
                    "teaching format reads none of the first format's teaching controls, and one guide "
                    "serves every section, so a decision about one meeting has no place in it. Remove "
                    "these decisions from the instructor-input record this plan binds, or plan the "
                    "week under the first format." % (len(unused), "; ".join(named)))

    tproblems = _target_problems(plan.get("target_root"), input_root)
    if tproblems:
        _refuse(tproblems[0])
    dproblems = _delivery_problems(plan, input_root)
    if dproblems:
        _refuse(dproblems[0])

    # The plan DECLARES its reserve target; the pinned profile's floor is the authority it is
    # verified against, and a declaration below the floor refuses rather than lowering it.
    # THE TEACHING FORMAT HAS NO PER-MEETING FLOOR (CURR-HARNESS-V1-AUDIT-FIX-001): its profile may not declare
    # min_per_meeting (its floors are per objective and per week) and nothing reads one, so a teaching-format
    # plan may leave it out. A plan that carries it is checked exactly as before, so its digest and verdict do
    # not move; a first-format plan still must declare it.
    declared_floor = ((plan.get("extra_problem_reserve") or {}).get("min_per_meeting"))
    profile_floor = ((profile_record.get("extra_problem_reserve") or {}).get("min_per_meeting"))
    if declared_floor is None and tfmt.teaching_format_of(profile_record) is not None:
        pass
    elif not isinstance(declared_floor, int) or isinstance(declared_floor, bool):
        _refuse("the plan declares no extra-problem reserve target — the reserve is plan-declared "
                "and verified against the pinned profile's floor")
    if isinstance(profile_floor, int) and isinstance(declared_floor, int) and declared_floor < profile_floor:
        _refuse("the plan declares a reserve of %d problem(s) per scheduled meeting and the pinned "
                "profile's floor is %d — a plan may raise the floor and never lower it"
                % (declared_floor, profile_floor))

    resolved = {k: v for k, v in plan.items() if not str(k).startswith("_")}
    resolved["meeting_instances"] = instances
    resolved["dropped_meetings"] = drops
    resolved["instructor_decisions"] = carried
    # HONEST CONFLICT POSTURE. The kernel does not discover contradictions in general. It refuses
    # the enumerated contradictions it can measure mechanically (a public page or an instructor
    # decision declaring a course obligation; a projected family absent from the syllabus
    # inventory; a meeting hint the schedule week does not meet; an identity that disagrees across
    # records), and it DISCLOSES exactly the conflicts the request already knew about and declared.
    # It never claims that an undeclared, unmeasurable contradiction was found — and it resolves
    # nothing in either direction.
    declared = list(plan.get("declared_known_conflicts") or [])
    resolved["conflicts"] = declared
    resolved.pop("declared_known_conflicts", None)
    resolved.setdefault("omissions", [])
    proj = (plan.get("sources") or {}).get("assessment_projection") or {}
    if proj.get("status") in ("not_applicable", "absent"):
        omission = {"what": "assessment planning metadata",
                    "reason": str(proj.get("reason") or "not provided")}
        if omission not in resolved["omissions"]:
            resolved["omissions"] = list(resolved["omissions"]) + [omission]
    # ASSESSMENT TIMING (CURR-ASSESSMENT-GUIDE-METADATA-V01-001). The per-meeting time plans are
    # DERIVED through the one shared derivation from the request's allocations, the bound
    # planning export's PLANNED durations, and the schedule's stated spans; every disagreement is
    # a named refusal (TIMING CONFLICT, OVERFILLED MEETING, UNMEASURABLE MEETING, UNALLOCATED
    # ASSESSMENT) and nothing is adjusted in either plan. A plan that declares no allocation and
    # binds no in-meeting 0.2.0 entry derives nothing and gains no key, so every historical plan
    # resolves to the record it always did.
    try:
        time_plans = plan_check.derive_meeting_time_plans(
            plan.get(plan_check.TIMING_REQUEST_KEY), world.get("projection"), instances)
    except plan_check.TimingProblem as exc:
        _refuse(str(exc))
    declared_plans = plan.get(plan_check.TIMING_DERIVED_KEY)
    if declared_plans is not None and declared_plans != time_plans:
        _refuse("the plan's meeting time plans disagree with the derivation from its own "
                "allocations, the bound planning export, and the schedule — a time plan is "
                "derived, never edited")
    resolved.pop(plan_check.TIMING_DERIVED_KEY, None)
    if time_plans is not None:
        resolved[plan_check.TIMING_DERIVED_KEY] = time_plans
    # GRADED WORK OUTSIDE CLASS TIME (V01-002, finding 2). Every export entry the program plan
    # declared out-of-class, and every entry whose setting it did not declare, is derived into
    # the workload block through the one shared derivation, so it reaches the summary and the
    # page in words: workload takes no meeting minutes, and an undeclared entry stays explicitly
    # undeclared — never silently in-class, never "not applicable". A plan binding a 0.1.0 or
    # absent projection derives nothing and gains no key.
    workload = plan_check.derive_assessment_workload(world.get("projection"))
    declared_workload = plan.get(plan_check.WORKLOAD_DERIVED_KEY)
    if declared_workload is not None and declared_workload != workload:
        _refuse("the plan's graded-workload block disagrees with the derivation from the bound "
                "planning export — the block is derived, never edited")
    resolved.pop(plan_check.WORKLOAD_DERIVED_KEY, None)
    if workload is not None:
        resolved[plan_check.WORKLOAD_DERIVED_KEY] = workload
    resolved["profile"] = pin
    resolved["print_profile"] = print_pin
    # THE DURABLE DEFAULT-AUTHORITY BINDING (V01-019). The resolved plan carries the selector's
    # identity, the immutable epoch by path AND digest, and both standing selections, so every later
    # re-measurement resolves against the authority this plan actually used. Repointing the selector
    # at a successor epoch changes what NEW plans resolve and cannot touch this one.
    resolved["default_authority"] = authority
    resolved["resolution"] = dict(plan_check.RESOLUTION)

    errs = plan_check.validate_record(resolved, resolved=True, controls=controls, kinds=kinds)
    if errs:
        _refuse("the resolved plan does not validate: %s" % errs[0])
    round_trip = yaml.safe_load(_dump_yaml(resolved))
    if plan_digest(round_trip) != plan_digest(resolved):
        _refuse("the resolved plan does not survive its own serialization round-trip; refusing to "
                "emit artifacts whose names would lie about their content")
    resolved["_world"] = world
    resolved["_profile_record"] = profile_record
    resolved["_print_profile_record"] = print_record
    return resolved


# ---------------------------------------------------------------------------------------------------
# the plain-language summary and the one approval
# ---------------------------------------------------------------------------------------------------

# Moved verbatim to scripts/_gch/guide/approval_summary.py (re-exported at the top of this file).


def prepare_plan(plan_path, input_root, *, synthetic_export_evaluation=False,
                 activation_authority_root=None):
    plan = load_plan(plan_path)
    resolved = resolve_plan(plan, input_root,
                            synthetic_export_evaluation=synthetic_export_evaluation,
                            activation_authority_root=activation_authority_root)
    emit = {k: v for k, v in resolved.items() if not str(k).startswith("_")}
    digest = plan_digest(emit)
    stem = os.path.basename(plan_path)
    stem = stem[:-4] if stem.endswith(".yml") else stem
    stem = re.sub(r"\.resolved\.[0-9a-f]{12}$", "", stem)
    d12 = digest[:12]
    resolved_name = "%s.resolved.%s.yml" % (stem, d12)
    resolved_path = os.path.join(input_root, resolved_name)
    _write_scoped(resolved_path, _dump_yaml(emit))
    reread = load_plan(resolved_path)
    if plan_digest({k: v for k, v in reread.items() if not str(k).startswith("_")}) != digest:
        _refuse("the emitted resolved plan re-reads with a different identity; refusing to hand a "
                "human a summary whose scope is wrong")
    records = {"profile_record": resolved.get("_profile_record"),
               "print_profile_record": resolved.get("_print_profile_record")}
    summary = approval_summary_text(emit, **records)
    summary_path = os.path.join(input_root, "approval_summary.%s.md" % d12)
    # A summary written before 2026-12-15 for this exact plan may give a meeting's weekday twice. An approval
    # binds that file's bytes, so it is recognized as it stands and never rewritten.
    if os.path.isfile(summary_path):
        repeated = approval_summary_text(emit, repeat_weekday=True, **records)
        with open(summary_path, encoding="utf-8") as fh:
            if fh.read() == repeated:
                summary = repeated
    _write_scoped(summary_path, summary)
    template = _approval_template_record(emit, digest)
    template["plan_ref"] = resolved_name
    template_path = os.path.join(input_root, "approval_template.%s.yml" % d12)
    _write_scoped(template_path, _dump_yaml(template))
    return {"resolved": resolved_path, "summary": summary_path, "template": template_path,
            "digest": digest}


# Moved verbatim to scripts/_gch/guide/approval_summary.py (re-exported at the top of this file).


def record_approval(resolved_plan_path, input_root, approved_by, response,
                    approved_on=None, recorded_by=DEFAULT_RECORDER,
                    decision_source="direct_human_approval", response_verbatim=None, basis=None,
                    program_authority=None, synthetic_export_evaluation=False,
                    activation_authority_root=None):
    """RECORD an affirmative decision a named human already made. This interface never decides,
    infers, defaults, or auto-confirms an approval; any response other than the exact affirmative
    refuses and writes nothing.

    V01-022 (additive): `program_authority` exists so an Instructor Guide Program parent can
    compose the CHECKER-VALID projected child approval — the closed provenance block a
    `program_approval_projection` decision source requires. This writer stays exactly what it was:
    it serializes what the caller supplies and REFUSES to write anything the registered approval
    checker rejects, so an unknown decision source, a projection without its block, or a block
    under a standalone source refuses here before a byte lands. The checker remains the authority;
    the operator CLI exposes neither this argument nor any decision-source flag."""
    plan = load_plan(resolved_plan_path)
    resolved = resolve_plan(plan, input_root,
                            synthetic_export_evaluation=synthetic_export_evaluation,
                            activation_authority_root=activation_authority_root)
    emit = {k: v for k, v in resolved.items() if not str(k).startswith("_")}
    digest = plan_digest(emit)
    name = os.path.basename(resolved_plan_path)
    if not name.endswith(".resolved.%s.yml" % digest[:12]):
        _refuse("the approval seam takes the RESOLVED digest-scoped plan; %r does not carry the "
                "digest scope %s" % (name, digest[:12]))
    if resolved.get("unresolved_blockers"):
        _refuse("the plan carries unresolved blockers and cannot be approved: %s"
                % resolved["unresolved_blockers"][0])
    if str(response) != appr_check.RESPONSE:
        _refuse("the response %r is not the exact affirmative %r; declining or requesting changes "
                "creates no approval and no production state — NOTHING was recorded"
                % (response, appr_check.RESPONSE))
    summary_path = os.path.join(input_root, "approval_summary.%s.md" % digest[:12])
    if not os.path.isfile(summary_path):
        _refuse("the digest-scoped summary the human read is not beside the plan; an approval binds "
                "the summary as shown")
    with open(summary_path, "rb") as fh:
        summary_sha = _sha256_bytes(fh.read())
    course = emit.get("course") or {}
    week = emit.get("week") or {}
    record = {
        "schema_type": APPROVAL_SCHEMA,
        "approval_id": _approval_id_for(emit.get("plan_id"), digest),
        "course_title": course.get("title"),
        "week_label": "Week %s" % week.get("number"),
        "plan_ref": name,
        "plan_digest": digest,
        "summary_ref": os.path.basename(summary_path),
        "summary_sha256": summary_sha,
        "target_root": emit.get("target_root"),
        "delivery_pdf_target": (emit.get("delivery") or {}).get("clean_pdf_path"),
        "approved_by": str(approved_by),
        "recorded_by": str(recorded_by),
        "approved_on": str(approved_on or _today()),
        "decision_source": str(decision_source),
        # THE QUESTION IS SOURCE-DEPENDENT (V01-022): a projected child approval records the
        # PROGRAM question the named human actually answered — the per-week question was never
        # posed, and recording it as answered would fabricate a decision. Every standalone source
        # records the weekly question exactly as before.
        "approval_question": (appr_check.PROGRAM_APPROVAL_QUESTION
                              if str(decision_source) == appr_check.PROGRAM_PROJECTION_SOURCE
                              else APPROVAL_QUESTION),
        "response": appr_check.RESPONSE,
        "scope": appr_check.SCOPE,
        "covers": list(appr_check.COVERS),
        "grants_no_authority": {k: False for k in appr_check.NO_AUTHORITY_KEYS},
    }
    if response_verbatim:
        record["response_verbatim"] = str(response_verbatim)
    if basis:
        record["basis"] = str(basis)
    if program_authority is not None:
        record["program_authority"] = dict(program_authority)
    errs = appr_check.validate_approval(record)
    if errs:
        _refuse("the approval record does not validate and was not written: %s" % errs[0])
    path = os.path.join(input_root, "approval.%s.yml" % digest[:12])
    if os.path.exists(path):
        _refuse("an approval already stands at %s — an approval is never rewritten" % path)
    _write_atomic(path, _dump_yaml(record))
    return path


def load_approval(path):
    d = _load_yaml(path, "the approval")
    errs = appr_check.validate_approval(d)
    if errs:
        _refuse("the approval does not validate: %s" % errs[0])
    d["_source_path"] = os.path.abspath(path).replace("\\", "/")
    return d


# Moved verbatim to scripts/_gch/guide/approval_summary.py (re-exported at the top of this file).


# ---------------------------------------------------------------------------------------------------
# the document record and its deterministic composition
# ---------------------------------------------------------------------------------------------------

# Moved verbatim to scripts/_gch/guide/document_record.py (re-exported at the top of this file).


def load_document(path):
    d = _load_yaml(path, "the guide document record")
    if d.get("schema_type") != DOCUMENT_SCHEMA:
        _refuse("the document does not declare schema_type %s" % DOCUMENT_SCHEMA)
    return d


# Moved verbatim to scripts/_gch/guide/document_record.py (re-exported at the top of this file).
# Moved verbatim to scripts/_gch/guide/visuals.py (re-exported at the top of this file).


# ---------------------------------------------------------------------------------------------------
# the self-contained HTML: the ONE composed presentation the PDF is printed from
# ---------------------------------------------------------------------------------------------------

# Moved verbatim to scripts/_gch/guide/document_html.py (re-exported at the top of this file).


def compose_html(doc, profile, print_profile, plan=None, composer_revision=1):
    """The ONE self-contained composed presentation: no external font, image, script, stylesheet,
    or network reference, and every byte of it a deterministic projection of the same checked
    record the Markdown projects.

    `composer_revision` (CURR-HARNESS-V1-AUDIT-FIX-001) selects the 0.2.0 calm layout's composer revision (see
    COMPOSER_REVISIONS); the first format and the first edition have one composer and ignore it. It defaults to
    1, the composer as it stood before revision 2, so a caller that names none composes exactly the bytes it
    always did; the kernel's own production names COMPOSER_REVISION and the package check the receipt's."""
    if isinstance(composer_revision, bool) or composer_revision not in COMPOSER_REVISIONS:
        _refuse("composer revision %r is not one of %s" % (composer_revision, list(COMPOSER_REVISIONS)))
    if tfmt.teaching_format_of(profile) is not None:
        # THE SECOND FORMAT: its own one-column flowing composition and stylesheet; the first
        # format's composition below is unchanged.
        if tfmt.calm_layout_of(print_profile) is not None or tfmt.wording_of(profile) is not None:
            # (0.2.0) the second edition's calm layout: a composition of its own, so the first
            # edition's bytes cannot move
            return _compose_html_teaching_v2(doc, profile, print_profile, plan=plan,
                                             composer_revision=composer_revision)
        return _compose_html_teaching(doc, profile, print_profile, plan=plan)
    course = doc.get("course") or {}
    week = doc.get("week") or {}
    proles = profile_check.roles_by_id(profile)
    pres = profile.get("presentation") or {}
    appendix = profile.get("appendix") or {}
    lead = str(pres.get("unresolved_question_lead") or "")
    instances = _meeting_by_scope(plan)
    offering = "%s-%s" % (course.get("label"), course.get("offering"))
    theme = str(week.get("theme") or "")
    ident = "%s &#183; %s &#183; Week %s" % (_esc(offering), _esc(course.get("term")),
                                             _esc(week.get("number")))

    out = ["<!DOCTYPE html>", '<html lang="en"><head><meta charset="utf-8">',
           "<title>Week %s Instructor Guide - %s - %s</title>"
           % (_esc(week.get("number")), _esc(theme), _esc(offering)),
           "<style>%s</style></head><body>" % _print_stylesheet(print_profile)]

    def _pgid(role_word):
        return ('<div class="pgid"><span>%s</span><span class="r">%s</span></div>'
                % (ident, _esc(role_word)))

    def _questions_for(prole, scope):
        controls = prole.get("allowed_controls") or []
        q_scope = scope if prole.get("scope") == "meeting" else None
        return [q for q in (doc.get("open_questions") or [])
                if isinstance(q, dict) and q.get("control_ref") in controls
                and (q.get("meeting_scope") or None) == q_scope]

    def _emit_role(role, prole, scope, sink):
        claims = [c for c in (role.get("claims") or []) if c.get("presentation") != "record_only"]
        questions = (_questions_for(prole, scope)
                     if prole.get("unresolved_treatment") == "render_question_at_point_of_use"
                     else [])
        visuals = _visuals_at(doc, scope, role.get("role_id"))
        if not claims and not questions and not visuals:
            return
        sink.append('<div class="blk">')
        sink.append("<h2>%s</h2>" % _esc(prole.get("label")))
        if prole.get("render_as") == "list" and claims:
            sink.append("<ul>")
            for c in claims:
                sink.append("<li>%s</li>" % _esc(c.get("text")))
            sink.append("</ul>")
        else:
            for c in claims:
                sink.append("<p>%s</p>" % _esc(c.get("text")))
        for c in claims:
            cue = str(c.get("point_of_use_cue")
                      or (pres.get("drafted_point_of_use_cue") if c.get("mathematical") else "") or "")
            if c.get("register") == "guide_suggestion" and c.get("mathematical") is True and cue:
                sink.append('<p class="cue">%s</p>' % _esc(cue))
        for v in visuals:
            sink.extend(_visual_html(v))
        for q in questions:
            sink.append('<p class="openq">%s %s</p>' % (_esc(lead), _esc(q.get("question"))))
        sink.append("</div>")

    roles = [r for r in (doc.get("roles") or []) if isinstance(r, dict)]

    # --- the week overview page ---
    out.append('<section class="pg">')
    out.append(_pgid("Weekly overview"))
    out.append("<h1>Week %s Instructor Guide - %s</h1>" % (_esc(week.get("number")), _esc(theme)))
    if plan is not None:
        pweek = plan.get("week") or {}
        meetings = " &#183; ".join(
            "%s %s" % (str(m.get("weekday", "")).capitalize(), _esc(m.get("time") or ""))
            for m in (plan.get("meeting_instances") or []))
        out.append('<p class="sub">%s &#183; %s &#183; %s to %s &#183; %s</p>'
                   % (_esc(course.get("title")), _esc(course.get("term")),
                      _esc(pweek.get("start_date")), _esc(pweek.get("end_date")), meetings))
    banner = _normalize_ws(str(pres.get("status_banner") or ""))
    if banner:
        head, sep, rest = banner.partition(". ")
        out.append('<div class="status"><b>%s</b><p>%s</p></div>'
                   % (_esc(head if sep else "Instructor review copy"), _esc(rest or banner)))
    guide_roles = sorted([r for r in roles if r.get("scope") == "guide"],
                         key=lambda r: (proles.get(r.get("role_id")) or {}).get("order_index") or 0)
    body = []
    if doc.get(plan_check.WORKLOAD_DERIVED_KEY) is not None:
        body.append('<div class="blk">')
        body.append("<h2>%s</h2>" % _esc(WORKLOAD_LABEL))
        body.append("<ul>")
        for line in _workload_lines(doc.get(plan_check.WORKLOAD_DERIVED_KEY)):
            body.append("<li>%s</li>" % _esc(line))
        body.append("</ul>")
        body.append("</div>")
    for role in guide_roles:
        if role.get("role_id") == "provenance_and_limits":
            continue
        _emit_role(role, proles.get(role.get("role_id")) or {}, "guide", body)
    out.extend(body)
    out.append("</section>")

    # --- one page per scheduled meeting ---
    for scope in (doc.get("meeting_scopes") or []):
        sid = str(scope.get("scope_id"))
        out.append('<section class="pg">')
        out.append(_pgid(scope.get("label")))
        out.append("<h1>%s</h1>" % _esc(scope.get("label")))
        when = _meeting_when(instances.get(sid))
        if when:
            out.append('<p class="sub">%s</p>' % _esc(when))
        scoped = sorted([r for r in roles if r.get("scope") == sid],
                        key=lambda r: (proles.get(r.get("role_id")) or {}).get("order_index") or 0)
        body = []
        time_plan = _time_plan_at(doc, sid)
        if time_plan is not None:
            body.append('<div class="blk">')
            body.append("<h2>%s</h2>" % _esc(TIME_PLAN_LABEL))
            body.append("<ul>")
            for line in _time_plan_lines(time_plan):
                body.append("<li>%s</li>" % _esc(line))
            body.append("</ul>")
            body.append("</div>")
        for role in scoped:
            prole = proles.get(role.get("role_id")) or {}
            if role.get("role_id") == "meeting_notes_space":
                lines_n = int(pres.get("notes_lines") or 0)
                if lines_n <= 0:
                    continue
                body.append('<div class="notes"><span class="lbl">%s</span>%s</div>'
                            % (_esc(prole.get("label")), '<div class="rule"></div>' * lines_n))
                continue
            _emit_role(role, prole, sid, body)
        out.append('<div class="cols">')
        out.extend(body)
        out.append("</div>")
        out.append("</section>")

    # --- the instructor-only extra-practice appendix ---
    problems = [p for p in (doc.get("extra_problems") or []) if isinstance(p, dict)]
    if problems:
        labels = {str(s.get("scope_id")): str(s.get("label"))
                  for s in (doc.get("meeting_scopes") or []) if isinstance(s, dict)}
        out.append('<section class="pg" id="appendix">')
        out.append(_pgid("Extra practice"))
        out.append("<h1>%s</h1>" % _esc(appendix.get("heading")))
        out.append('<div class="app-note"><p>%s</p></div>'
                   % _esc(_normalize_ws(str(appendix.get("intro_text") or ""))))
        out.append("<h2>Choosing a problem</h2>")
        out.append("<table><thead><tr><th></th><th>Problem</th><th>Fits</th><th>Kind</th>"
                   "<th>Reach for it when</th></tr></thead><tbody>")
        for row in epc.chooser_rows(problems, labels):
            out.append("<tr><td><b>%s</b></td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>"
                       % (_esc(row["display_id"]), _esc(row["title"]), _esc(row["fits"]),
                          _esc(row["kind"]), _esc(row["use_case"])))
        out.append("</tbody></table>")
        out.append('<div class="probs">')
        for p in problems:
            display = str(p.get("problem_id") or "").upper()
            out.append('<div class="prob">')
            out.append('<h3><span class="pid">%s</span>%s - %s</h3>'
                       % (_esc(display), _esc(display), _esc(p.get("title"))))
            for label, key in (("Use when", "use_case"), ("Student-facing prompt", "prompt"),
                               ("Expected reasoning or answer cue", "answer_cue"),
                               ("Common wrong turn", "wrong_turn"),
                               ("Optional follow-up", "follow_up")):
                if not str(p.get(key) or "").strip():
                    continue
                out.append('<div class="f"><span class="fl">%s</span><p>%s</p></div>'
                           % (_esc(label), _esc(_normalize_ws(str(p.get(key))))))
            out.append("</div>")
        out.append('<div class="foot">%s</div>'
                   % _esc(_normalize_ws(str(pres.get("footer_text") or ""))))
        out.append("</div></section>")
    else:
        out.append('<div class="foot">%s</div>'
                   % _esc(_normalize_ws(str(pres.get("footer_text") or ""))))
    out.append("</body></html>")
    return "\n".join(out) + "\n"


# ---------------------------------------------------------------------------------------------------
# THE TEACHING FORMAT'S COMPOSITION (CURR-WEEKLY-GUIDE-TEACHING-FORMAT-V01-001, corrective 001)
#
# Reached only when the pinned content profile declares the teaching format; the first format's two
# composers above are byte-for-byte what they were. The same canonical record is projected into
# Markdown and self-contained HTML: ONE GUIDE FOR THE WHOLE WEEK — the week overview (with the
# numbered learning objectives and the week's open questions gathered in one list), then one section
# per learning objective in the objectives' order, then the extra problems. Nothing composed here
# reads the plan's meetings, a meeting's date or time, or the offering: the only plan facts printed
# are the course's identity, the term, and the week's date range, so the same record composes to
# the same bytes for every section of the course. One review line at the top carries the
# check-the-numbers caution; no cue follows a drafted claim. Labels, order, render form, lead-ins,
# and every size and colour come from the two pinned profiles.
# ---------------------------------------------------------------------------------------------------

# Moved verbatim to scripts/_gch/guide/teaching_format.py (re-exported at the top of this file).


# ---------------------------------------------------------------------------------------------------
# THE SECOND EDITION'S CALM LAYOUT (0.2.0) — a composition of its own beside the first edition's
# ---------------------------------------------------------------------------------------------------

# Moved verbatim to scripts/_gch/guide/calm_layout.py (re-exported at the top of this file).


def _causal_figure_html(visual, print_profile, composer_revision=1):
    """A causal diagram (0.2.0): named boxes in a fixed left-to-right layout, joined by arrows routed
    clear of every box (`_causal_layout`, refused by `_causal_collisions` otherwise); the link in
    question is drawn dashed and marked '?'. The drawing's accessible name and its <desc> carry every
    arrow in words, the same lines the Markdown prints, so nothing the drawing shows is carried by the
    drawing alone; the printed caption is the description and, when an arrow is in question, the key,
    in one compact line (2026-12-09). Composer revision 2 (CURR-HARNESS-V1-AUDIT-FIX-001) also draws each
    arrow's label as visible text beside its arrow (revision 1 carried it only in the accessible name, the
    <desc>, and the Markdown, which keep carrying it). Composer revision 3 (CURR-HARNESS-V1-FINAL-POLISH-001)
    sets the label of an arrow in question between adjacent columns clear of its '?' badge
    (`_place_causal_labels`)."""
    payload = visual.get("payload") or {}
    ty = print_profile.get("typography") or {}
    neutrals = ((print_profile.get("palette") or {}).get("neutrals") or {})
    accent = ((print_profile.get("palette") or {}).get("accent") or {}).get("value") or "#000000"
    font = float(ty.get("visual_label_pt")) * 4.0 / 3.0
    line_h = font * 1.22
    label_font = font * _CD_LABEL_SCALE
    labelled = composer_revision >= 2 and any(
        isinstance(e, dict) and " ".join(str(e.get("label") or "").split())
        for e in (payload.get("edges") or []))
    if labelled:
        gap, lane_step = _causal_label_room(payload, label_font)
        geo = _causal_layout(payload, font, line_h, gap=gap, lane_step=lane_step)
    else:
        geo = _causal_layout(payload, font, line_h)
    if geo is None:
        _refuse("a causal diagram with a cycle reached the composer")
    if labelled:
        geo = _place_causal_labels(geo, label_font, font, composer_revision)
    collisions = _causal_collisions(geo)
    if collisions:
        _refuse("the causal diagram %s cannot be drawn clear of its boxes: %s"
                % (visual.get("visual_id"), "; ".join(collisions)))
    nodes = [n for n in (payload.get("nodes") or []) if isinstance(n, dict)]
    edges = [e for e in (payload.get("edges") or []) if isinstance(e, dict)]
    box_w, box_h, height, wrapped = geo["box_w"], geo["box_h"], geo["height"], geo["wrapped"]
    ink = neutrals.get("stone_900") or "#000000"
    rule = neutrals.get("stone_300") or "#999999"
    arrows = tfmt.causal_arrow_lines(payload)
    description = " ".join(str(visual.get("description") or "").split())
    spoken = "%s Arrows: %s." % (description, "; ".join(arrows)) if arrows else description
    # inline SVG in HTML needs no namespace declaration, and the package admits no 'http://' or
    # 'url(' anywhere in the HTML, so the arrowhead is drawn as its own triangle, not as a marker
    # referenced by url(#...) (2026-12-09)
    out = ['<svg class="cd" viewBox="0 0 %.1f %.1f" role="img" aria-label="%s">'
           % (geo["width"], height, _esc(spoken)),
           '<title>%s</title><desc>%s</desc>' % (_esc(description), _esc("; ".join(arrows)))]
    for e, pts, (mx, my) in geo["routes"]:
        dash = ' stroke-dasharray="5 4"' if e.get("in_question") is True else ""
        # the arrowhead's tip sits on the box's edge; the line stops inside the head
        (px, py), (qx, qy) = pts[-2], pts[-1]
        length = ((qx - px) ** 2 + (qy - py) ** 2) ** 0.5 or 1.0
        ux, uy = (qx - px) / length, (qy - py) / length
        bx, by = qx - ux * _CD_HEAD_LEN, qy - uy * _CD_HEAD_LEN
        end = (qx - ux * _CD_HEAD_LEN * 0.6, qy - uy * _CD_HEAD_LEN * 0.6)
        d = "M%.1f,%.1f " % pts[0] + " ".join("L%.1f,%.1f" % p for p in pts[1:-1] + [end])
        out.append('<path d="%s" fill="none" stroke="%s" stroke-width="1.3" stroke-linejoin="round"%s/>'
                   % (d.strip(), ink, dash))
        out.append('<path class="cd-head" d="M%.1f,%.1f L%.1f,%.1f L%.1f,%.1f Z" fill="%s"/>'
                   % (qx, qy, bx - uy * _CD_HEAD_HALF, by + ux * _CD_HEAD_HALF,
                      bx + uy * _CD_HEAD_HALF, by - ux * _CD_HEAD_HALF, ink))
        if e.get("in_question") is True:
            out.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" stroke="%s" stroke-width="1"/>'
                       '<text x="%.1f" y="%.1f" font-size="%.2f" font-weight="700" fill="%s" '
                       'text-anchor="middle">?</text>'
                       % (mx, my, font * 0.75, neutrals.get("paper") or "#ffffff", accent, mx,
                          my + font * 0.35, font, accent))
    for e, lines, _area, (cx, cy) in geo.get("labels") or []:
        # (composer revision 2) the arrow's label, beside its arrow and clear of every box; drawn with no
        # ground, so it hides no line
        first = cy - len(lines) * label_font * 1.2 / 2.0 + label_font * 0.95
        out.append('<text class="cd-lab" font-size="%.2f" fill="%s" text-anchor="middle">' % (label_font, ink))
        for i, line in enumerate(lines):
            out.append('<tspan x="%.1f" y="%.1f">%s</tspan>' % (cx, first + i * label_font * 1.2, _esc(line)))
        out.append('</text>')
    for n in nodes:
        x, y = geo["boxes"][n["node_id"]][:2]
        out.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" stroke="%s" '
                   'stroke-width="1"/>' % (x, y, box_w, box_h, neutrals.get("stone_50") or "#ffffff",
                                           rule))
        lines = wrapped[n["node_id"]]
        y_text = y + (box_h - len(lines) * line_h) / 2.0 + font * 0.95
        out.append('<text font-size="%.2f" fill="%s" text-anchor="middle">' % (font, ink))
        for i, line in enumerate(lines):
            out.append('<tspan x="%.1f" y="%.1f">%s</tspan>'
                       % (x + box_w / 2.0, y_text + i * line_h, _esc(line)))
        out.append('</text>')
    out.append('</svg>')
    key = (' <span class="cd-key">Dashed arrow marked ?: the link in question.</span>'
           if any(e.get("in_question") is True for e in edges) else "")
    return ['<figure class="cd-fig">'] + out + \
        ['<figcaption>%s%s</figcaption>' % (_esc(description), key), '</figure>']


# Moved verbatim to scripts/_gch/guide/calm_layout.py (re-exported at the top of this file).


def _compose_html_teaching_v2(doc, profile, print_profile, plan=None, composer_revision=1):
    """THE SECOND EDITION'S CALM LAYOUT (0.2.0). The same record reading and the same order as the
    first edition (`_teaching_parts`), composed calmly: the week map as one table on the first page; a
    running header and "Page X of Y" from the page margins; full borders on the board and the worked
    example only; confusions and the quick check side by side; a worked example's setting in its card
    header, a step's own table, a problem's lettered parts, and the causal diagram; no notes box, and
    an optional trailing notes sheet. Nothing here is shared with the first edition's composition, so
    the first edition's bytes cannot move."""
    if tfmt.wording_of(profile) is None or tfmt.calm_layout_of(print_profile) is None:
        _refuse("the teaching format's second edition composes only as a pair: its content profile "
                "(with its wording limits) under the calm print layout")
    course = doc.get("course") or {}
    week = doc.get("week") or {}
    pres = profile.get("presentation") or {}
    appendix = profile.get("appendix") or {}
    tf = tfmt.teaching_format_of(profile) or {}
    layout = tfmt.calm_layout_of(print_profile)
    parts = _teaching_parts(doc, profile)
    proles = parts["proles"]
    theme = str(week.get("theme") or "")
    ident = "%s &#183; %s &#183; Week %s" % (_esc(course.get("label")), _esc(course.get("term")),
                                             _esc(week.get("number")))
    header_left = " · ".join(str(x) for x in (course.get("label"), course.get("term"),
                                                    "Week %s" % week.get("number")) if x)
    out = ["<!DOCTYPE html>", '<html lang="en"><head><meta charset="utf-8">',
           "<title>Week %s Instructor Guide - %s - %s</title>"
           % (_esc(week.get("number")), _esc(theme), _esc(course.get("label"))),
           "<style>%s</style></head><body>" % _teaching_stylesheet_v2(print_profile, header_left,
                                                                       theme)]

    def _pgid(word):
        return ('<div class="pgid"><span>%s</span><span class="r">%s</span></div>'
                % (ident, _esc(word)))

    def _visuals(scope, rid, sink):
        for v in _visuals_at(doc, scope, rid):
            if v.get("primitive") == tfmt.CAUSAL_DIAGRAM:
                sink.extend(_causal_figure_html(v, print_profile, composer_revision))
            else:
                sink.extend(_visual_html(v))

    def _role(role, scope, sink):
        prole = proles.get(role.get("role_id")) or {}
        rid = role.get("role_id")
        claims = _body_claims(role)
        visuals = _visuals_at(doc, scope, rid)
        if not claims and not visuals:
            return
        cls = {tfmt.TAKEAWAYS_ROLE: "blk take", tfmt.WARM_UP_ROLE: "blk warm"}.get(rid, "blk")
        sink.append('<div class="%s">' % cls)
        sink.append("<h2>%s</h2>" % _esc(prole.get("label")))
        if prole.get("lead_in"):
            sink.append('<p class="lead">%s</p>' % _esc(_ws(prole.get("lead_in"))))
        form = prole.get("render_as")
        if form == "list" and claims:
            sink.append("<ul>")
            for c in claims:
                if c.get("student_says"):
                    sink.append("<li><b>&quot;%s&quot;</b> %s</li>"
                                % (_esc(_ws(c.get("student_says"))), _esc(_ws(c.get("text")))))
                else:
                    sink.append("<li>%s</li>" % _esc(_ws(c.get("text"))))
            sink.append("</ul>")
        elif form == "numbered" and claims:
            sink.append("<ol>")
            for c in claims:
                sink.append("<li>%s</li>" % _esc(_ws(c.get("text"))))
            sink.append("</ol>")
        else:
            for c in claims:
                if c.get("subheading"):
                    sink.append("<h3>%s</h3>" % _esc(_ws(c.get("subheading"))))
                if c.get("board"):
                    sink.append('<div class="keep">')
                    sink.extend(_html_paras(c.get("text")))
                    sink.append('<div class="board">')
                    sink.extend(_html_paras(c.get("board")))
                    sink.append("</div></div>")
                else:
                    sink.extend(_html_paras(c.get("text")))
        _visuals(scope, rid, sink)
        sink.append("</div>")

    def _data_table(table):
        return _html_table(table.get("header") or [], table.get("rows") or [], cls="dt")

    def _labeled(label, text, cls=None):
        paras = _paragraphs(text)
        attr = ' class="%s"' % cls if cls else ""
        return ['<p%s><b>%s</b> %s</p>' % (attr, _esc(label), _esc(paras[0] if paras else ""))] + \
            ["<p>%s</p>" % _esc(x) for x in paras[1:]]

    breaking = layout.get("examples_break_between_steps") is True

    def _examples(role, scope, sink):
        prole = proles.get(role.get("role_id")) or {}
        sink.append('<div class="blk">')
        # the section's heading and its opening lines travel with the first example: kept whole with
        # it when examples are kept whole, otherwise held to the example's opening (its title,
        # setting, statement, and first step), so a heading is never left at the foot of a page
        if not breaking:
            sink.append('<div class="keep">')
        sink.append("<h2>%s</h2>" % _esc(prole.get("label")))
        for c in _body_claims(role):
            sink.extend(_html_paras(c.get("text"), cls="lead ex-lead"))
        stops = parts["stops"].get(str(scope)) or []
        for k, e in enumerate(parts["examples"].get(str(scope)) or [], 1):
            if k == 2 and not breaking:
                sink.append("</div>")
            sink.append('<div class="ex">')
            sink.append('<div class="ex-open">')
            sink.append("<h3>Example %d: %s</h3>" % (k, _esc(_ws(e.get("title")))))
            sink.append('<p class="set">Setting: %s</p>' % _esc(_ws(e.get("setting"))))
            sink.append('<p class="lead">Write the problem on the board:</p>')
            sink.append('<div class="wb">')
            sink.extend(_html_paras(e.get("statement")))
            sink.append("</div>")
            table = e.get("table")
            if isinstance(table, dict) and tfmt.table_kind(e) != "result":
                sink.extend(_data_table(table))
            opened = False
            for j, step in enumerate(e.get("steps") or [], 1):
                if not isinstance(step, dict):
                    continue
                head = "Step %d." % j
                if step.get("title"):
                    head += " " + _with_stop(step.get("title"))
                sink.append('<div class="step">')
                sink.extend(_labeled(head, step.get("text")))
                if isinstance(step.get("table"), dict):
                    sink.extend(_data_table(step.get("table")))
                sink.append("</div>")
                if not opened:
                    sink.append("</div>")
                    opened = True
                if tfmt.ask_at(e, j):
                    sink.extend(_ask_html(tfmt.ask_at(e, j)))
            if not opened:
                sink.append("</div>")
            if isinstance(table, dict) and tfmt.table_kind(e) == "result":
                sink.extend(_data_table(table))
            if tfmt.ask_at(e, None):
                sink.extend(_ask_html(tfmt.ask_at(e, None)))
            sink.append('<div class="end">')
            for label, key in (("Answer.", "answer"), ("Point to emphasize.", "emphasize"),
                               ("Common error.", "common_error")):
                sink.extend(_labeled(label, e.get(key)))
            sink.append("</div></div>")
            if str(e.get("example_id")) in stops:
                sink.append(_stop_html(scope, str(e.get("example_id"))))
        if len(parts["examples"].get(str(scope)) or []) < 2 and not breaking:
            sink.append("</div>")
        sink.append("</div>")

    def _stop_html(scope, position):
        return ('<p class="stop"><b>%s:</b> %s</p>'
                % (_esc(parts["stop_label"]),
                   _esc(tfmt.stop_words(position, parts["examples"].get(str(scope)) or []))))

    def _ask_html(questions):
        items = ['<div class="ask"><p class="ask-l">Ask the class</p>']
        for q in questions:
            items.append('<p class="ask-q">%s</p><p class="ask-a"><b>Expected answer.</b> %s</p>'
                         % (_esc(_ws(q.get("question"))), _esc(_ws(q.get("expected_answer")))))
        items.append("</div>")
        return items

    def _week_map(sink):
        # composed from the record, never authored: one fixed-schema table on the first page
        decl = parts["week_map_decl"]
        rows = tfmt.week_map_rows(doc, profile)
        if not rows:
            return
        sink.append('<div class="wmap">')
        sink.append("<h2>%s</h2>" % _esc(_ws(decl.get("label"))))
        if _ws(decl.get("lead_in")):
            sink.append('<p class="lead">%s</p>' % _esc(_ws(decl.get("lead_in"))))
        warm = tfmt._role_label(profile, tfmt.WARM_UP_ROLE, "Warm-up")
        sink.append('<table class="wmt"><colgroup><col class="c-n"><col class="c-o"><col class="c-w">'
                    '<col class="c-q"><col class="c-s"></colgroup><thead><tr><th>%s</th>'
                    '<th>Objective</th><th>%s and examples</th><th>%s</th><th>%s</th></tr></thead>'
                    '<tbody>' % (_esc(_week_map_number_head(parts["label"], composer_revision)),
                                 _esc(warm),
                                 _esc(tfmt._role_label(profile, tfmt.QUICK_CHECK_ROLE, "Quick check")),
                                 _esc(tfmt.stop_labels(profile)[1])))
        for row in rows:
            cell = []
            if row["warm_up"]:
                cell.append('<span class="wm-l">%s:</span> %s' % (_esc(warm), _esc(row["warm_up"])))
            cell += ['<span class="wm-l">Ex %d:</span> %s' % (k, _esc(t)) for k, t in row["examples"]]
            sink.append('<tr><td class="n">%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>'
                        % (_esc(row["number"]), _esc(row["statement"]), "<br>".join(cell),
                           _esc(row["quick_check"]), _esc("; ".join(row["stops"]))))
        sink.append("</tbody></table></div>")

    def _quick_check(role, scope, sink):
        prole = proles.get(role.get("role_id")) or {}
        sink.append('<div class="blk qc">')
        sink.append("<h2>%s</h2>" % _esc(prole.get("label")))
        if prole.get("lead_in"):
            sink.append('<p class="lead">%s</p>' % _esc(_ws(prole.get("lead_in"))))
        for c in _body_claims(role):
            sink.extend(_html_paras(c.get("text")))
        for q in parts["checks"].get(str(scope)) or []:
            sink.append('<div class="board">')
            sink.extend(_html_paras(q.get("question")))
            sink.append("</div>")
            sink.extend(_labeled("Expected answer.", q.get("expected_answer")))
        sink.append("</div>")

    # --- the week overview: title, review line, and the week-map table on the first page ---
    out.append('<section class="ov">')
    out.append(_pgid("Weekly overview"))
    out.append("<h1>Week %s Instructor Guide - %s</h1>" % (_esc(week.get("number")), _esc(theme)))
    sub = [course.get("title"), course.get("term")] + ([tfmt.week_span(plan)] if plan is not None else [])
    out.append('<p class="sub">%s</p>' % " &#183; ".join(_esc(x) for x in sub if x))
    banner = _ws(pres.get("status_banner"))
    if banner:
        out.append('<div class="review">%s</div>' % _esc(banner))
    _week_map(out)
    # (2026-12-09) the week map's rows already print every learning objective on the first page, so
    # the overview does not list them again when its learning-objectives part restates exactly the
    # objectives' own statements; anything else that part carries still prints
    mapped = bool(tfmt.week_map_rows(doc, profile))
    for role in parts["guide"]:
        if role.get("role_id") == "provenance_and_limits":
            continue
        if mapped and _goals_restate_objectives(doc, role):
            continue
        _role(role, "guide", out)
    if parts["questions"]:
        out.append('<div class="blk choices">')
        out.append("<h2>%s</h2>" % _esc(tf.get("gathered_questions_label")))
        lead = _ws(pres.get("unresolved_question_lead"))
        if lead:
            out.append('<p class="lead">%s</p>' % _esc(lead))
        out.append("<ul>")
        for q in parts["questions"]:
            out.append("<li>%s</li>" % _esc(_ws(q.get("question"))))
        out.append("</ul>")
        out.append("</div>")
    out.append("</section>")

    # --- the learning objectives' sections, one after another ---
    if parts["objectives"]:
        out.append('<section class="objs">')
        for s in parts["objectives"]:
            scope = s.get("scope_id")
            out.append('<section class="obj">')
            roles = [r for r in parts["by_scope"](scope) if r.get("role_id") != tfmt.NOTES_ROLE]
            # the objective's heading and what students leave with are kept together
            head = ["<h1>%s</h1>" % _esc(_objective_heading(doc, parts, scope, profile))]
            if roles and roles[0].get("role_id") == tfmt.TAKEAWAYS_ROLE:
                _role(roles[0], scope, head)
                roles = roles[1:]
            out.append('<div class="obj-head">%s</div>' % "".join(head))
            i = 0
            while i < len(roles):
                role = roles[i]
                rid = role.get("role_id")
                if rid == tfmt.CONFUSIONS_ROLE and i + 1 < len(roles) and \
                        roles[i + 1].get("role_id") == tfmt.QUICK_CHECK_ROLE and \
                        roles[i + 1].get("status") == "satisfied":
                    left, right = [], []
                    _role(role, scope, left)
                    _quick_check(roles[i + 1], scope, right)
                    if left:
                        out.append('<div class="pair"><div>%s</div><div>%s</div></div>'
                                   % ("".join(left), "".join(right)))
                    else:
                        out.extend(right)
                    i += 2
                    continue
                if rid == tfmt.WORKED_EXAMPLES_ROLE and role.get("status") == "satisfied":
                    _examples(role, scope, out)
                elif rid == tfmt.QUICK_CHECK_ROLE and role.get("status") == "satisfied":
                    _quick_check(role, scope, out)
                else:
                    _role(role, scope, out)
                    if rid == tfmt.LECTURE_ROLE and tfmt.STOP_AFTER_LECTURE in (
                            parts["stops"].get(str(scope)) or []):
                        out.append(_stop_html(scope, tfmt.STOP_AFTER_LECTURE))
                i += 1
            out.append("</section>")
        out.append("</section>")

    # --- the extra problems, on a new page ---
    problems = parts["problems"]
    footer = '<div class="foot">%s</div>' % _esc(_ws(pres.get("footer_text")))
    if problems:
        out.append('<section class="xp" id="extra-problems">')
        # the running header already names the course, term, and week on this page: the kicker only
        out.append('<div class="pgid kick"><span class="r">%s</span></div>' % _esc("Extra problems"))
        out.append("<h1>%s</h1>" % _esc(appendix.get("heading")))
        out.append('<div class="app-note"><p>%s</p></div>' % _esc(_ws(appendix.get("intro_text"))))
        out.append('<table class="ch"><colgroup><col class="c-id"><col class="c-set"><col class="c-task">'
                   '<col class="c-lvl"><col class="c-obj"></colgroup><thead><tr><th>#</th>'
                   '<th>Setting</th><th>Task</th><th>Level</th><th>%s</th></tr></thead><tbody>'
                   % _esc(parts["label"]))
        for row in tfmt.teaching_chooser_rows(problems, parts["numbers"]):
            out.append("<tr><td><b>%s</b></td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>"
                       % (_esc(row["display_id"]), _esc(row["setting"]), _esc(row["task"]),
                          _esc(row["level"]), _esc(row["objective"])))
        out.append("</tbody></table>")
        for p in problems:
            subparts = tfmt.parts_of(p)
            out.append('<div class="prob">')
            out.append("<h3>%s. %s</h3>" % (_esc(str(p.get("problem_id") or "").upper()),
                                            _esc(_ws(p.get("title")))))
            out.append('<p class="meta">%s &#183; %s &#183; %s</p>' % (
                _esc(tfmt.objective_phrase(p.get("objectives"), parts["numbers"], parts["label"])),
                _esc(str(p.get("task_type") or "").capitalize()),
                _esc(str(p.get("level") or "").capitalize())))
            out.append('<div class="prompt">')
            out.extend(_html_paras(p.get("prompt")))
            if subparts:
                out.append('<ul class="parts">%s</ul>' % "".join(
                    "<li><b>(%s)</b> %s</li>" % (_esc(x.get("label")), _esc(_ws(x.get("prompt"))))
                    for x in subparts))
            out.append("</div>")
            table = p.get("table")
            if isinstance(table, dict):
                out.extend(_data_table(table))
            if tfmt.data_source_line(p):
                out.append('<p class="data"><b>Data:</b> %s</p>' % _esc(tfmt.data_source_line(p)))
            out.append('<div class="sol">')
            if subparts:
                out.append("<p><b>Solution.</b></p>")
                out.append('<ul class="parts">%s</ul>' % "".join(
                    "<li><b>(%s)</b> %s</li>" % (_esc(x.get("label")), _esc(_ws(x.get("walkthrough"))))
                    for x in subparts))
                out.extend(_html_paras(p.get("walkthrough")))
            else:
                out.extend(_labeled("Solution.", p.get("walkthrough")))
            for label, key in (("Common wrong turn.", "wrong_turn"), ("Follow-up.", "follow_up")):
                if _paragraphs(p.get(key)):
                    out.extend(_labeled(label, p.get(key)))
            out.append("</div></div>")
        out.append(footer)
        out.append("</section>")
    else:
        out.append(footer)
    if layout.get("trailing_notes_sheet") is True:
        label = (proles.get(tfmt.NOTES_ROLE) or {}).get("label") or "Notes"
        out.append('<section class="notes-sheet"><span class="lbl">%s</span>%s</section>'
                   % (_esc(label), '<div class="rule"></div>' * 28))
    out.append("</body></html>")
    return "\n".join(out) + "\n"


# ---------------------------------------------------------------------------------------------------
# rendering — the local no-install print seam, measured honestly
# ---------------------------------------------------------------------------------------------------

def _edge_binary():
    named = os.environ.get(EDGE_ENV_NAME, "").strip()
    if named:
        why = None
        if not os.path.isabs(named):
            why = "it is not an absolute path"
        elif os.path.lexists(named) and _is_link_like(named):
            why = "it is a link, junction, or reparse point, which is never followed"
        elif not os.path.isfile(named):
            why = "no file stands there"
        elif os.path.basename(named).lower() not in EDGE_FILE_NAMES:
            why = "the file is not named msedge.exe"
        if why:
            _refuse("%s is set to %r, which names no Microsoft Edge this kernel will start: %s. Unset it to "
                    "use the installed Edge, or set it to the absolute path of msedge.exe"
                    % (EDGE_ENV_NAME, named, why))
        return os.path.abspath(named)
    for candidate in EDGE_CANDIDATES:
        if os.path.isfile(candidate):
            return candidate
    found = shutil.which("msedge")
    if found:
        return found
    _refuse("the local print engine (Microsoft Edge) is unavailable — the render FAILS rather "
            "than being silently skipped, and under the no-install posture nothing is installed")


def _edge_version(binary):
    """The renderer's own version, read from its installed version directories — no execution and
    no network."""
    base = os.path.dirname(binary)
    versions = sorted(n for n in os.listdir(base)
                      if re.match(r"^\d+\.\d+\.\d+\.\d+$", n) and os.path.isdir(os.path.join(base, n)))
    return versions[-1] if versions else "unknown"


@contextlib.contextmanager
def _pdf_program_refusals():
    """Around a call of `_pdf_programs.find` / `require` / `identity`: its refusals spoken in this kernel's idiom
    (CURR-HARNESS-V1-AUDIT-FIX-001). A misnamed CURRICULUM_AGENT_V3_PDFTOTEXT / _PDFINFO raises PdfProgramError,
    which is not a WeeklyInstructorGuideError: raised after `attempt_started`, it escaped every attempt handler,
    so the staging tree stood and no `attempt_failed` closed the run. It is translated here, word for word, into
    a controlled refusal. It stays a refusal: a misnamed program is never folded into "missing" (the
    _pdf_programs docstring forbids it), and `find` still answers None only for a program that is not there.
    A context manager rather than a wrapper taking the program's name, so every lookup stays a direct call into
    scripts/_pdf_programs.py, the one stated way (check_pdf_programs_and_scratch PDF02)."""
    try:
        yield
    except pdf_programs.PdfProgramError as exc:
        _refuse(str(exc))
    except FileNotFoundError as exc:
        _refuse("a PDF inspection program is unavailable (%s) — the render FAILS rather than being "
                "silently skipped" % (exc.strerror or exc))


def _pdffonts_beside(pdftotext):
    """pdffonts, resolved FIRST in the folder of the identified pdftotext (its own build: Poppler's for the calm
    layout), else on PATH; the absolute path, or None. _pdf_programs' contract (pdftotext and pdfinfo only) is not
    extended: pdffonts has no environment name, so it follows the pdftotext the operator named rather than
    whatever pdffonts PATH lists first (CURR-HARNESS-V1-AUDIT-FIX-001)."""
    if pdftotext:
        folder = os.path.dirname(os.path.abspath(pdftotext))
        for name in ("pdffonts.exe", "pdffonts"):
            beside = os.path.join(folder, name)
            if os.path.isfile(beside):
                return os.path.abspath(beside)
    found = shutil.which("pdffonts")
    return os.path.abspath(found) if found else None


def _poppler_pdftotext():
    """The pdftotext identity, required to be Poppler's: the calm layout's margin check reads every word's box
    with `pdftotext -bbox`, which Xpdf's pdftotext does not have. Refused by name, never skipped."""
    with _pdf_program_refusals():
        ident = pdf_programs.identity("pdftotext")
    if not ident or ident.get("kind") != "Poppler":
        _refuse("the calm layout's margin check reads every word's box with Poppler's pdftotext "
                "(-bbox), and the pdftotext in use is not Poppler's (%s, %s); name a Poppler pdftotext "
                "in %s" % ((ident or {}).get("path"), (ident or {}).get("version_line"),
                           pdf_programs.ENV_NAMES["pdftotext"]))
    return ident


def _preflight_toolchain(print_profile):
    """(0.2.0) THE WHOLE CALM-LAYOUT TOOLCHAIN, CHECKED BEFORE THE RUN BEGINS (CURR-HARNESS-V1-AUDIT-FIX-001).

    Every seam that renders (produce, revise, render-again) calls this BEFORE it appends `attempt_started` and
    before anything is staged or printed. Under the calm layout it requires the print engine (Edge), Poppler's
    pdftotext (word boxes), pdfinfo, and pdffonts, so a missing or wrong program refuses here with no ledger
    event, no staging tree, and no Edge launch, instead of after the first print. Other layouts keep their
    in-attempt toolchain refusal (which now closes its attempt with `attempt_failed`). Returns the toolchain
    record, or None when the layout is not the calm one."""
    if not isinstance(print_profile, dict) or tfmt.calm_layout_of(print_profile) is None:
        return None
    record = _toolchain_record()
    _poppler_pdftotext()
    return record


def _toolchain_record():
    binary = _edge_binary()
    with _pdf_program_refusals():
        pdftotext = pdf_programs.find("pdftotext")
        pdfinfo = pdf_programs.find("pdfinfo")
    pdffonts = _pdffonts_beside(pdftotext)
    if not pdftotext or not pdfinfo or not pdffonts:
        _refuse("the PDF inspection tools (pdftotext + pdfinfo + pdffonts) are unavailable — the "
                "render FAILS rather than being silently skipped, and font embedding is a runtime "
                "invariant of every render rather than a one-time observation")
    return {
        "renderer": PDF_TOOLCHAIN_NOTE,
        "renderer_path": binary.replace("\\", "/"),
        "renderer_version": _edge_version(binary),
        "pdftotext_path": pdftotext.replace("\\", "/"),
        "pdftotext_sha256": _sha256_file(pdftotext),
        "pdfinfo_path": pdfinfo.replace("\\", "/"),
        "pdfinfo_sha256": _sha256_file(pdfinfo),
        "pdffonts_path": pdffonts.replace("\\", "/"),
        "pdffonts_sha256": _sha256_file(pdffonts),
    }


def _verify_embedded_fonts(pdf_path, pdffonts=None):
    """Read the produced PDF's OWN font table and require every listed face to be embedded and
    subset. This runs on every render: a render whose fonts cannot be read, or which lists a face
    that is not embedded and subset, FAILS rather than being reported as measured.

    `pdffonts` is the absolute path the toolchain record names, and exactly that file runs (it used to run
    the bare name, which PATH could resolve to a different build than the one recorded)."""
    if not pdffonts:
        with _pdf_program_refusals():
            pdftotext = pdf_programs.find("pdftotext")
        pdffonts = _pdffonts_beside(pdftotext)
    if not pdffonts:
        _refuse("the PDF inspection tool pdffonts is unavailable — font embedding is a runtime invariant "
                "of every render, so the render FAILS rather than being silently skipped")
    # pdffonts prints the PDF's own font names (ASCII in practice) and its fixed table header; decoded as
    # UTF-8 with replacement so an odd byte in a face name can never raise inside subprocess's reader.
    proc = subprocess.run([pdffonts, pdf_path], capture_output=True, text=True, encoding="utf-8",
                          errors="replace", timeout=120)
    lines = [ln for ln in (proc.stdout or "").splitlines() if ln.strip()]
    rows = []
    for ln in lines[2:]:                      # two header lines, then one row per face
        parts = ln.split()
        if len(parts) < 6:
            continue
        rows.append({"name": parts[0], "emb": parts[-5], "sub": parts[-4]})
    if proc.returncode != 0 or not rows:
        _refuse("the rendered PDF's own font table could not be read — a render whose font "
                "embedding cannot be verified is not reported as verified")
    bad = [r["name"] for r in rows if r["emb"] != "yes" or r["sub"] != "yes"]
    if bad:
        _refuse("the rendered PDF lists face(s) that are not both embedded and subset (%s) — the "
                "pinned print profile requires embedded, subset fonts and the render fails rather "
                "than shipping a PDF that depends on a font the reader may not have"
                % ", ".join(sorted(bad)))
    return [{"name": r["name"], "embedded": True, "subset": True} for r in rows]


def _pdf_sheet_count(pdf_path):
    """The PDF's own page count, from the PDF itself. The extracted text is NOT the authority
    here: pdftotext writes a trailing form feed after the last page, so counting split segments
    would invent a sheet that does not exist — and would equally hide a genuinely blank last one."""
    # Decoded as UTF-8 with replacement, as pdfinfo is read elsewhere in this repository: Poppler's pdfinfo
    # writes UTF-8, the only line read ("Pages:") is ASCII, and a metadata byte the locale codepage cannot
    # decode must not raise inside subprocess's reader.
    with _pdf_program_refusals():
        pdfinfo = pdf_programs.require("pdfinfo")
    proc = subprocess.run([pdfinfo, pdf_path], capture_output=True, text=True,
                          encoding="utf-8", errors="replace", timeout=120)
    for line in (proc.stdout or "").splitlines():
        if line.startswith("Pages:"):
            try:
                return int(line.split(":", 1)[1].strip())
            except ValueError:
                break
    _refuse("the rendered PDF's own page count could not be read — a render whose extent cannot "
            "be measured is not reported as measured")


# A CONTROLLED TEST HOOK (V01-009). The dedicated validator inserts a path here to exercise the
# partial-cleanup refusal — a child that will not delete, as a locked handle or a denied ACL would
# behave — WITHOUT holding a real lock, killing a real process, or leaving residue anywhere outside
# the validator's own temporary world. It is empty in every ordinary run and nothing in the product
# writes to it.
_OBSTRUCTED_REMOVALS = set()

# A SECOND CONTROLLED TEST HOOK (V01-009). The dedicated validator installs a callable here to
# mutate the world in the instant BETWEEN the closure gate and the first cleanup mutation, which is
# the only way to prove that every admitted member is RE-CHECKED immediately before its own
# deletion rather than trusted from the survey that validated it. It is None in every ordinary run
# and nothing in the product assigns to it.
_BETWEEN_VALIDATION_AND_CLEANUP = [None]


def _obstructed(path):
    ap = os.path.normcase(os.path.abspath(path))
    return any(ap == os.path.normcase(os.path.abspath(o)) or
               ap.startswith(os.path.normcase(os.path.abspath(o)) + os.sep)
               for o in _OBSTRUCTED_REMOVALS)


# TWO CONTROLLED TEST SEAMS (V01-011), inert in every ordinary run. The first fires between the
# ordinary-member deletion pass and the evidence rescan, so the validator can mutate the world in
# exactly the window the rescan exists to close. The second fires immediately after the in-tree
# evidence is deleted, so the validator can prove what an interruption there leaves behind: only
# canonical empty directories, never private content attributed solely by a deleted record.
_PRE_EVIDENCE_HOOK = [None]
_POST_EVIDENCE_HOOK = [None]


def _classify_direct_entry(path):
    """absent | file | dir | link | special — THE canonical direct-entry classifier (V01-013).

    Link/reparse classification comes FIRST through the canonical detector, so a dangling link or
    a reparse point is never read as absent or as its target's kind; the kind is then read from
    `lstat` WITHOUT following anything. `file` and `dir` mean a direct ORDINARY regular file or
    directory and nothing else; everything the OS can stand at a path that is neither — a FIFO,
    socket, device, or any other non-regular node — classifies `special` and is never opened,
    hashed, chmodded, or removed by any destructive path. Windows cannot create every special or
    reparse kind this closes over, so the dedicated validator proves those branches through
    classifier seams — a stated ceiling, not a hidden one."""
    if _is_link_like(path):
        return "link"
    if not os.path.lexists(path):
        return "absent"
    try:
        st = os.lstat(path)
    except OSError:
        return "special"
    if stat.S_ISDIR(st.st_mode):
        return "dir"
    if stat.S_ISREG(st.st_mode):
        return "file"
    return "special"


def _chain_classify(base, rel=None):
    """THE canonical ancestry-closed chain classification (V01-014).

    ONE mechanism, grounded in the ONE canonical link/reparse detector and the ONE direct-entry
    classifier — deliberately not another path opinion: classify `base` itself, then, where
    `rel` is given, every intervening component from `base` down to the member, and return
    `(problem, kind)`. `problem` names the FIRST link/reparse-backed or wrong-kind component
    (None when the chain is ancestry-clean); `kind` is the FINAL entry's canonical direct kind
    (None whenever a problem stands). An absent component simply means the member does not
    stand: `(None, "absent")`, never a fabricated kind. Callers never stat, open, hash, walk,
    chmod, or unlink anything at or below a component this function reports. The upward
    ancestry of a ROOT itself remains the job of the standing V01-007 gate
    `_assert_root_not_link_backed`, which this mechanism reuses at its call sites rather than
    duplicating."""
    base = os.path.abspath(base)
    kind = _classify_direct_entry(base)
    if kind == "link":
        return ("the root component %s is link/reparse-backed" % base), None
    if rel is None:
        return None, kind
    if kind == "absent":
        return None, "absent"
    if kind != "dir":
        return ("the root component %s is %s, not an ordinary directory" % (base, kind)), None
    path = base
    segs = [s for s in str(rel).replace("\\", "/").split("/") if s]
    for i, seg in enumerate(segs):
        path = os.path.join(path, seg)
        kind = _classify_direct_entry(path)
        if kind == "link":
            return ("the component %s is link/reparse-backed" % path), None
        if i + 1 < len(segs):
            if kind == "absent":
                return None, "absent"
            if kind != "dir":
                return ("the intervening component %s is %s, not an ordinary directory"
                        % (path, kind)), None
    return None, kind


def _remove_owned_tree(path, what, attributed=True, attempts=2, evidence_rel=None,
                       evidence_sha256=None):
    """Remove an AFFIRMATIVELY ATTRIBUTED tree fail-closed, in TWO MONOTONIC PHASES (V01-012).

    PHASE ONE (evidence standing): ordinary attributed entries are removed bottom-up with the
    ownership evidence deferred; a fresh closed rescan must then prove nothing non-evidence
    remains or appeared; the evidence is reclassified as a regular non-link file and re-verified
    against its exact caller-supplied identity immediately before its own deletion.

    PHASE TWO (evidence removed): the function NEVER re-enters enumeration of any kind (V01-013)
    — no walk, no directory listing or scandir, no globbing, no child discovery, no recursive
    deletion, and no helper that inspects unknown descendants. Retries attempt only non-recursive,
    kind-reclassified `rmdir` of the already-known canonical evidence ancestors and the root.
    Because nothing is enumerated, no surviving child is ever named or claimed known: a non-empty
    directory, wrong-kind entry, or link-classified entry refuses with a TRUTHFUL report of
    exactly what IS known — the evidence is absent, the prior removals really occurred, a known
    canonical directory or the root remains non-empty or otherwise unremovable, and unexpected
    content remains for human inspection — never "the evidence still stands".

    Where `evidence_rel` is supplied, `evidence_sha256` MUST be a validated non-null exact
    identity — optional evidence identity is not permitted. Absence is decided from `lexists`
    only AFTER link classification, and link posture is re-checked before every pass.

    THE HONEST CEILING, exactly: evidence-last holds UNTIL the evidence falls; removal is not
    atomic across OS unlink/rmdir boundaries, so a hard interruption AFTER evidence removal can
    leave canonical empty directories — never private content attributed solely by a deleted
    record, and never content this function would silently remove on a later pass."""
    import time
    if not attributed:
        _refuse("STOP AND FLAG: %s at %s was not affirmatively attributed to this approval and "
                "attempt — nothing is ever removed on a reserved filename alone; a human inspects "
                "it" % (what, path))
    if evidence_rel is not None and (not isinstance(evidence_sha256, str)
                                     or not rr_check.SHA256_RX.match(evidence_sha256)):
        _refuse("STOP AND FLAG: %s at %s names ownership evidence with no validated exact "
                "identity (%r) — optional evidence identity is not permitted, and nothing was "
                "removed" % (what, path, evidence_sha256))
    if not os.path.lexists(path):
        return ()
    removed = [0]
    survivors = []
    evidence_removed = [False]
    evidence_abs = None
    evidence_dirs = []
    if evidence_rel:
        evidence_abs = os.path.normcase(os.path.abspath(os.path.join(path, evidence_rel)))
        walk_up = os.path.dirname(os.path.abspath(os.path.join(path, evidence_rel)))
        stop = os.path.normcase(os.path.abspath(path))
        while os.path.normcase(walk_up) != stop:
            evidence_dirs.append(walk_up)              # deepest first
            walk_up = os.path.dirname(walk_up)
    evidence_dir_set = {os.path.normcase(d) for d in evidence_dirs}

    def _delete_one(p):
        try:
            if _obstructed(p):
                raise OSError("obstructed by the validator's controlled test seam")
            if not os.path.lexists(p):
                return
            _make_writable(p)
            if os.path.isdir(p):
                os.rmdir(p)
            else:
                os.unlink(p)
            removed[0] += 1
        except OSError as e:
            survivors.append("%s (%s)" % (p, e))

    def _sweep_known_empty_dirs():
        """POST-EVIDENCE ONLY (V01-013): non-recursive rmdir of the already-known canonical
        evidence ancestors (deepest first) and the root — no enumeration, no unlink, no
        recursion, no discovery of any child. Each path is reclassified with the canonical
        direct-entry classifier immediately before chmod/rmdir; a wrong-kind or link-classified
        entry stands untouched as a survivor, and os.rmdir refuses a non-empty directory by
        construction, leaving newly appearing content untouched and unenumerated."""
        for d in list(evidence_dirs) + [path]:
            if survivors:
                return
            kind = _classify_direct_entry(d)
            if kind == "absent":
                continue
            if kind != "dir":
                survivors.append("%s (no longer a direct ordinary directory; never chmodded or "
                                 "removed)" % d)
                return
            try:
                if _obstructed(d):
                    raise OSError("obstructed by the validator's controlled test seam")
                _make_writable(d)
                os.rmdir(d)
                removed[0] += 1
            except OSError as e:
                survivors.append("%s (%s)" % (d, e))
                return

    for attempt in range(max(1, attempts)):
        if not os.path.lexists(path):
            break
        # LINK POSTURE IS RE-CHECKED BEFORE EVERY PASS, and it comes BEFORE any absence or
        # deletion conclusion: a link-like entry refuses here, untouched.
        _assert_not_link_backed(path, what)
        if evidence_removed[0]:
            # PHASE TWO — MONOTONIC AND NON-ENUMERATING (V01-013). Once the evidence has fallen,
            # NOTHING discovers this tree's content again: no walk, no directory listing, no
            # child discovery, no recursive deletion. Retries act only on the already-known
            # canonical evidence ancestors and the root, by non-recursive rmdir, each
            # reclassified as a direct ordinary directory immediately before chmod/rmdir.
            # Because nothing is enumerated, no surviving child is ever named or claimed known:
            # a non-empty or wrong-kind result refuses truthfully after the retry ceiling, with
            # all newly appearing content untouched.
            survivors = []
            _sweep_known_empty_dirs()
            if not os.path.lexists(path) and not survivors:
                return ()
            if attempt + 1 < max(1, attempts):
                time.sleep(1.0)
            continue
        _assert_link_free(path, what)
        survivors = []
        entries = []
        for dirpath, dirnames, filenames in os.walk(path, topdown=False):
            for name in filenames:
                entries.append(os.path.join(dirpath, name))
            for name in dirnames:
                entries.append(os.path.join(dirpath, name))
        for p in entries:
            ap = os.path.normcase(os.path.abspath(p))
            if evidence_abs is not None and (ap == evidence_abs or ap in evidence_dir_set):
                continue
            _delete_one(p)
        if not survivors:
            if _PRE_EVIDENCE_HOOK[0] is not None:
                _PRE_EVIDENCE_HOOK[0](path)
            # EVIDENCE FALLS ONLY AFTER A FRESH CLOSED RESCAN (V01-011). The first enumeration is
            # no proof about the tree NOW: a member inserted or changed between passes would
            # otherwise be orphaned by the evidence deletion. If anything non-evidence remains or
            # appeared, refuse while the evidence still stands.
            evidence_path = (os.path.join(path, evidence_rel)
                             if evidence_rel is not None else None)
            if evidence_abs is not None and os.path.lexists(evidence_path):
                late = []
                for dirpath, dirnames, filenames in os.walk(path):
                    for name in filenames:
                        p2 = os.path.join(dirpath, name)
                        if os.path.normcase(os.path.abspath(p2)) != evidence_abs:
                            late.append(p2)
                    for name in dirnames:
                        p2 = os.path.join(dirpath, name)
                        if os.path.normcase(os.path.abspath(p2)) not in evidence_dir_set:
                            late.append(p2)
                if late:
                    _refuse("STOP AND FLAG: %s at %s changed between enumeration and evidence "
                            "deletion — %s appeared or survived the ordinary pass, so the "
                            "ownership evidence is NOT deleted and still stands; a human inspects "
                            "the tree" % (what, path, late[0]))
                # THE EVIDENCE ITSELF IS RECLASSIFIED AND RE-VERIFIED immediately before its own
                # deletion: a regular non-link file carrying the exact identity the caller proved.
                if _is_link_like(evidence_path) or not os.path.isfile(evidence_path):
                    _refuse("STOP AND FLAG: the ownership evidence at %s is no longer a regular "
                            "non-link file — it is never deleted in that state; a human inspects "
                            "it" % evidence_path)
                if _sha256_file(evidence_path) != evidence_sha256:
                    _refuse("STOP AND FLAG: the ownership evidence at %s no longer hashes to the "
                            "identity the caller verified — it changed between validation and "
                            "deletion, so it is never deleted; a human inspects it"
                            % evidence_path)
                _delete_one(evidence_path)
                if not survivors:
                    evidence_removed[0] = True
                    if _POST_EVIDENCE_HOOK[0] is not None:
                        _POST_EVIDENCE_HOOK[0](path)
            # AFTER THE IN-TREE EVIDENCE IS GONE, only NON-RECURSIVE, kind-reclassified removal
            # of the already-known canonical evidence ancestors and root remains (V01-013):
            # nothing is enumerated, content that appeared is never discovered, named, or
            # removed, and os.rmdir refuses a non-empty directory by construction.
            if evidence_removed[0]:
                _sweep_known_empty_dirs()
            else:
                for d in evidence_dirs:
                    if not survivors and os.path.lexists(d):
                        _delete_one(d)
                if not survivors:
                    _delete_one(path)
        if not os.path.lexists(path) and not survivors:
            return ()
        if attempt + 1 < max(1, attempts):
            time.sleep(1.0)
    if not os.path.lexists(path) and not survivors:
        return ()
    if evidence_removed[0]:
        _refuse("STOP AND FLAG: PARTIAL CLEANUP — %s at %s: the ownership evidence has ALREADY "
                "BEEN REMOVED, %d entr%s removed in total, and a known canonical directory or "
                "the root remains non-empty or otherwise unremovable (%s). Cleanup is monotonic "
                "after evidence removal: nothing was re-enumerated, no child was discovered or "
                "named, nothing was removed recursively, the prior removals really occurred and "
                "stand, and whatever unexpected content remains inside stands byte-for-byte for "
                "human inspection; the evidence does NOT still stand"
                % (what, path, removed[0], "y was" if removed[0] == 1 else "ies were",
                   survivors[0] if survivors else "the root itself remains"))
    _refuse("STOP AND FLAG: PARTIAL CLEANUP — %s at %s did not fully remove: %d entr%s removed "
            "and %d path(s) survive%s. Removed bytes are gone and surviving bytes stand, so this "
            "is reported exactly as PARTIAL — never as a completed cleanup, and never as zero "
            "mutation. The ownership evidence inside the tree falls last, so what a re-entry "
            "needs to attribute the remainder still stands. THE HONEST CEILING, stated: removal "
            "is not atomic across OS unlink/rmdir boundaries — an interruption after the evidence "
            "fell can leave only canonical EMPTY directories, never private content attributed "
            "solely by a deleted record; a human inspects the surviving tree"
            % (what, path, removed[0], "y was" if removed[0] == 1 else "ies were",
               len(survivors) or 1,
               (", first: %s" % survivors[0]) if survivors else " (the root itself remains)"))


def _print_once(binary, html_text, workdir, pdffonts=None):
    """One local print-to-PDF: an isolated user-data directory inside this run's own temporary
    world, background networking / extensions / sync / component updates disabled, no browser
    header or footer, and the composed local HTML as the only document. The launcher returns
    before the file is written, so the result is awaited and its size proven stable."""
    import time
    os.makedirs(workdir, exist_ok=True)
    src = os.path.join(workdir, "guide.html")
    with open(src, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(html_text)
    out_pdf = os.path.join(workdir, "guide.pdf")
    user_data = os.path.join(workdir, "user-data")
    proc = subprocess.run(
        [binary, "--headless", "--disable-gpu", "--no-first-run", "--no-default-browser-check",
         "--disable-extensions", "--disable-sync", "--disable-background-networking",
         "--disable-component-update", "--user-data-dir=%s" % user_data,
         "--no-pdf-header-footer", "--print-to-pdf=%s" % out_pdf,
         pathlib.Path(src).as_uri()],
        # Edge's console output is read only for the tail of a refusal; Chromium writes UTF-8, and
        # replacement keeps an undecodable byte from raising inside subprocess's reader.
        capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300)
    stable = None
    for _ in range(120):
        if os.path.isfile(out_pdf) and os.path.getsize(out_pdf) > 0:
            size = os.path.getsize(out_pdf)
            time.sleep(0.4)
            if os.path.isfile(out_pdf) and os.path.getsize(out_pdf) == size:
                stable = size
                break
        time.sleep(0.4)
    if stable is None or stable < 500:
        tail = "\n".join((proc.stderr or proc.stdout or "").splitlines()[-8:])
        _refuse("the local print produced no usable PDF (engine exit %s): %s"
                % (proc.returncode, tail))
    with open(out_pdf, "rb") as fh:
        pdf_bytes = fh.read()
    with _pdf_program_refusals():
        pdftotext = pdf_programs.require("pdftotext")
    text = subprocess.run([pdftotext, "-enc", "UTF-8", out_pdf, "-"],
                          capture_output=True, text=True, encoding="utf-8", errors="replace",
                          timeout=120)
    non_empty = [p for p in (text.stdout or "").split("\x0c") if p.strip()]
    fonts = _verify_embedded_fonts(out_pdf, pdffonts)
    return (pdf_bytes, len(non_empty), _pdf_sheet_count(out_pdf), (text.stdout or ""), fonts)


def _bbox_pages(pdf_path):
    """The rendered PDF's word boxes, read with Poppler's `pdftotext -bbox` (the calm layout's margin
    check). Xpdf's pdftotext has no word boxes, so a pdftotext that is not Poppler's is refused by
    name rather than the check being skipped."""
    ident = _poppler_pdftotext()
    proc = subprocess.run([ident["path"], "-bbox", "-enc", "UTF-8", pdf_path, "-"],
                          capture_output=True, text=True, encoding="utf-8", errors="replace",
                          timeout=120)
    return tfmt.parse_bbox_html(proc.stdout or "")


def calm_render_problems(pdf_path, extracted_text, expect, print_profile):
    """(0.2.0) The calm layout's render checks, each able to stop a production run: the first page
    carries the week map's label and every learning objective's row; every page carries "Page X of Y";
    the printer did not shrink the pages to fit something too wide (the body type prints at the
    profile's size); and no word of the rendered text reaches past the left or right page margin."""
    pages = str(extracted_text or "").split("\x0c")
    if pages and not pages[-1].strip():
        pages = pages[:-1]
    errs = tfmt.first_page_problems(pages, expect or {})
    errs += tfmt.page_number_problems(pages)
    margin = float((print_profile.get("page") or {}).get("margin_horizontal_in"))
    boxes = _bbox_pages(pdf_path)
    ty = print_profile.get("typography") or {}
    errs += tfmt.shrink_problems(boxes, ty.get("body_pt"), ty.get("chrome_pt"))
    errs += tfmt.margin_escape_problems(boxes, margin)
    return errs


def render_document(html_text, print_profile=None, scratch_root=None, fail_point=None,
                    calm_expect=None):
    """Print TWICE in two independent worlds and record reproducibility HONESTLY: the two byte
    streams are compared and never rewritten into agreement. The extracted text is re-screened
    against the clean-output lexicon, so an internal word that survived composition still fails
    the run closed. Reproducibility controls expectations for a REBUILT preview; it never
    disables verification of the stored one. (0.2.0) Under the calm layout the first print is also
    held to the layout's render checks (`calm_render_problems`), which need the first page's
    expectations from the record (`tfmt.calm_render_expectations`)."""
    calm = tfmt.calm_layout_of(print_profile) if isinstance(print_profile, dict) else None
    if calm is not None and not isinstance(calm_expect, dict):
        _refuse("a calm-layout render was requested without the first page's expectations (the week "
                "map's label and the learning objectives' rows), so its render checks could not run")
    calm_problems = []
    toolchain = _toolchain_record()
    binary = toolchain["renderer_path"]
    # PRIVATE BYTES ARE NEVER WRITTEN TO AN UNOWNED PLACE (V01-009). The caller must have already
    # made this root attempt-owned and durably recorded, so a hard kill leaves scratch that a
    # governed record names and re-entry can attribute — not an anonymous `wig-render-*` directory
    # holding instructor-facing HTML, two PDFs, and a browser profile.
    if not scratch_root:
        _refuse("a render was requested with no attempt-owned scratch root — private HTML, PDF, "
                "and browser-profile bytes are never written to an unowned, unrecorded temporary "
                "directory")
    base = os.path.abspath(scratch_root)
    _assert_not_link_backed(base, "the render scratch root")
    os.makedirs(base, exist_ok=True)
    try:
        # INSIDE the guard, deliberately. An interruption at this boundary must still reach the
        # fail-closed cleanup below: the scratch root exists from the `makedirs` above, so a
        # boundary placed outside the guard would strand an empty private directory for no reason.
        _maybe_fail(fail_point, "render_after_scratch_recorded")
        first, n_pages, n_sheets, extracted, fonts = _print_once(binary, html_text,
                                                                 os.path.join(base, "a"),
                                                                 toolchain["pdffonts_path"])
        if calm is not None:
            calm_problems = calm_render_problems(os.path.join(base, "a", "guide.pdf"), extracted,
                                                 calm_expect, print_profile)
        _maybe_fail(fail_point, "render_after_first_print")
        second, _, _, _, _ = _print_once(binary, html_text, os.path.join(base, "b"),
                                         toolchain["pdffonts_path"])
        _maybe_fail(fail_point, "render_after_second_print")
    finally:
        # The print children have already been awaited (`_print_once` proves its output stable
        # before returning), so this removal is fail-closed: if anything survives it REFUSES and
        # names the surviving paths rather than reporting a completed cleanup.
        _remove_owned_tree(base, "this attempt's private render scratch")
    if n_sheets != n_pages:
        _refuse("the rendered PDF carries %d sheet(s) of which only %d hold content — an "
                "unexpectedly blank page is a layout failure, not a tolerated extra"
                % (n_sheets, n_pages))
    problems = screens.clean_output_problems([("the extracted PDF text", extracted)])
    if problems:
        _refuse("the rendered PDF's own text does not pass the clean-output screen: %s" % problems[0])
    if calm_problems:
        _refuse("the rendered PDF fails the calm layout's render checks (%d): %s"
                % (len(calm_problems), "; ".join(calm_problems[:4])))
    return {
        "pdf_bytes": first,
        "pdf_sha256": _sha256_bytes(first),
        "n_pages": n_pages,
        "pdf_reproducible": first == second,
        "toolchain": toolchain,
        "html_sha256": _sha256_bytes(html_text.encode("utf-8")),
        "extracted_text": extracted,
        "fonts": fonts,
    }


# ---------------------------------------------------------------------------------------------------
# the attempt history — append-only, hash-chained, lock-serialized
# ---------------------------------------------------------------------------------------------------

def ledger_path(approval_id):
    if not appr_check.APPROVAL_ID_RX.match(str(approval_id or "")):
        _refuse("approval id %r is outside the vocabulary; its history is never opened by that name"
                % approval_id)
    return os.path.join(EXECUTION_ROOT, LEDGER_DIRNAME, "%s.yml" % approval_id)


def load_ledger(approval_id):
    path = ledger_path(approval_id)
    if not os.path.exists(path):
        return {"schema_type": LEDGER_SCHEMA, "ledger_version": LEDGER_VERSION,
                "approval_id": approval_id, "events": []}
    ledger = _load_yaml(path, "the attempt history")
    verify_ledger(ledger, approval_id)
    return ledger


def verify_ledger(ledger, approval_id):
    """Delegate to the CANONICAL runtime-records checker and refuse the first problem."""
    errs = rr_check.verify_ledger(ledger, approval_id)
    if errs:
        _refuse(errs[0])
    return ledger


def _append_event(approval_id, event):
    ledger = load_ledger(approval_id)
    events = ledger.get("events") or []
    link = ledger.get("chain_head") if events else _CHAIN_SEED
    event = dict(event)
    event["seq"] = len(events) + 1
    event["chain_sha256"] = _adg._chain_link(link or _CHAIN_SEED,
                                             {k: v for k, v in event.items() if k != "chain_sha256"})
    events = events + [event]
    ledger["events"] = events
    ledger["chain_head"] = event["chain_sha256"]
    ledger["meaning"] = ("the append-only, hash-chained attempt history of approval %s; corrupted "
                         "evidence is reported and left byte-identical" % approval_id)
    verify_ledger(ledger, approval_id)
    _write_atomic(ledger_path(approval_id), _dump_yaml(ledger))
    return event


class _ApprovalLock:
    """One exclusive lock per approval. A dead run's lock is NEVER auto-released — a human reads
    the holder information it records and deletes the lock file."""

    def __init__(self, approval_id):
        self.approval_id = approval_id
        self.path = ledger_path(approval_id) + LOCK_SUFFIX
        self.fd = None

    def __enter__(self):
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        try:
            self.fd = _locks.create_exclusive(self.path)
        except FileExistsError:
            holder = ""
            try:
                with open(self.path, encoding="utf-8") as fh:
                    holder = fh.read().strip()
            except OSError:
                pass
            _refuse("approval %s is locked by another invocation (%s). A contending or stale lock "
                    "fails closed and is never auto-released; if the holding run is dead, a human "
                    "inspects and removes the lock file." % (self.approval_id, holder or self.path))
        os.write(self.fd, ("pid=%d\nstarted=%s\n" % (os.getpid(), _now())).encode("utf-8"))
        return self

    def __exit__(self, exc_type, exc, tb):
        if self.fd is not None:
            os.close(self.fd)
            _locks.release(self.path)
        return False


def _run_id(approval_id, ledger, kind="attempt"):
    n = len({str(e.get("run_id")) for e in (ledger.get("events") or [])}) + 1
    return "wig-%s-%s-%03d" % (approval_id, kind, n)


def _last_produced(ledger):
    for e in reversed(ledger.get("events") or []):
        if e.get("event") == "produced":
            return e
    return None


def _latest_pdf_binding(ledger):
    for e in reversed(ledger.get("events") or []):
        if e.get("event") in ("produced", "rerendered") and e.get("pdf_sha256"):
            return e
    return None


TERMINAL_EVENTS = ("produced", "attempt_failed", "recognized_prior_success", "rerendered",
                   "delivery_recovered")


def _last_run_events(ledger):
    """The most recent run's events, in order, or ()."""
    runs, order = {}, []
    for e in ledger.get("events") or []:
        rid = str(e.get("run_id"))
        if rid not in runs:
            order.append(rid)
        runs.setdefault(rid, []).append(e)
    return tuple(runs[order[-1]]) if order else ()


def _last_terminal(ledger):
    """The most recent run's terminal event, or None when that run is still dangling.

    This is the predicate the kernel did not have. `_dangling_attempt` defines `needs settlement`
    as `the last run carries no terminal`, so `terminal recorded, cleanup unfinished` was invisible
    to recovery BY CONSTRUCTION — which is precisely the window independent review found."""
    for e in _last_run_events(ledger):
        if e.get("event") in TERMINAL_EVENTS:
            return e
    return None


def _dangling_attempt(ledger):
    events = ledger.get("events") or []
    runs = {}
    order = []
    for e in events:
        rid = str(e.get("run_id"))
        if rid not in runs:
            order.append(rid)
        runs.setdefault(rid, []).append(e)
    if not order:
        return None
    last = runs[order[-1]]
    if any(e.get("event") in ("produced", "attempt_failed", "recognized_prior_success",
                              "rerendered", "delivery_recovered") for e in last):
        return None
    return last[0]


# ---------------------------------------------------------------------------------------------------
# targets, staging, and governed tree movement
# ---------------------------------------------------------------------------------------------------

def _target_problems(target_root, input_root):
    problems = []
    t = str(target_root or "")
    norm = t.replace("\\", "/")
    if not (norm.startswith("/") or re.match(r"^[A-Za-z]:/", norm)):
        problems.append("the target root must be an absolute path (found %r)" % t)
        return problems
    absolute = os.path.abspath(t)
    segments = [s.lower() for s in absolute.replace("\\", "/").split("/") if s]
    for tok in plan_check.UNSAFE_TARGET_TOKENS:
        if tok in segments:
            problems.append("the target root carries the unsafe segment %r; a Weekly Instructor "
                            "Guide home is private — never a publication, LMS, render, or "
                            "private-assessment surface" % tok)
            break
    for base in (ROOT, os.path.abspath(input_root)):
        if _paths_overlap(absolute, base):
            problems.append("the target root overlaps %s — a guide is confined to its own approved "
                            "private home" % base)
    walk = os.path.dirname(absolute)
    while True:
        if _is_link_like(walk):
            problems.append("the target lineage passes through a symlink or junction at %s" % walk)
            break
        marker_hits = [m for m in ("_quarto.yml", "public_surface_manifest.yml", ".git")
                       if os.path.exists(os.path.join(walk, m))]
        if marker_hits:
            problems.append("the target lineage carries the project marker %r at %s; a guide never "
                            "lands inside a course, publication, or repository tree"
                            % (marker_hits[0], walk))
            break
        parent = os.path.dirname(walk)
        if parent == walk:
            break
        walk = parent
    return problems


def _delivery_problems(plan, input_root):
    """The private clean-PDF target: a .pdf file, outside the internal package root, outside this
    repository and the session input root, link-free in its lineage, and never a public, LMS,
    assessment-bank, key, rubric, or student-data path. The delivery surface receives the clean
    PDF and nothing else — internal HTML, Markdown, evidence, receipts, and ledgers never go."""
    problems = []
    delivery = plan.get("delivery") or {}
    raw = str(delivery.get("clean_pdf_path") or "")
    if not raw.strip():
        problems.append("the plan declares no clean-PDF delivery target — the internal governed "
                        "package root and the private clean-PDF target are distinguished")
        return problems
    norm = raw.replace("\\", "/")
    if not (norm.startswith("/") or re.match(r"^[A-Za-z]:/", norm)):
        problems.append("the clean-PDF delivery target must be an absolute path (found %r)" % raw)
        return problems
    if not norm.lower().endswith(".pdf"):
        problems.append("the clean-PDF delivery target must name a .pdf file (found %r)" % raw)
    absolute = os.path.abspath(raw)
    segments = [s.lower() for s in absolute.replace("\\", "/").split("/") if s]
    for tok in plan_check.UNSAFE_TARGET_TOKENS:
        if tok in segments:
            problems.append("the clean-PDF delivery target carries the unsafe segment %r — a "
                            "public, LMS, assessment-bank, key, rubric, secure, or student-data "
                            "path is refused as a delivery target" % tok)
            break
    for base in (ROOT, os.path.abspath(input_root)):
        if _paths_overlap(absolute, base):
            problems.append("the clean-PDF delivery target overlaps %s" % base)
    target_root = os.path.abspath(str(plan.get("target_root") or ""))
    if str(plan.get("target_root") or "").strip() and _paths_overlap(absolute, target_root):
        problems.append("the clean-PDF delivery target sits inside the internal governed package "
                        "root — the delivery surface is separate and receives only the clean PDF")
    walk = os.path.dirname(absolute)
    while True:
        if _is_link_like(walk):
            problems.append("the clean-PDF delivery lineage passes through a symlink or junction "
                            "at %s" % walk)
            break
        marker_hits = [m for m in ("_quarto.yml", "public_surface_manifest.yml", ".git")
                       if os.path.exists(os.path.join(walk, m))]
        if marker_hits:
            problems.append("the clean-PDF delivery lineage carries the project marker %r at %s; a "
                            "guide never lands inside a course, publication, or repository tree"
                            % (marker_hits[0], walk))
            break
        parent = os.path.dirname(walk)
        if parent == walk:
            break
        walk = parent
    return problems


def _staging_path(target):
    t = os.path.abspath(target)
    return os.path.join(os.path.dirname(t), "." + os.path.basename(t) + STAGING_SUFFIX)


def _previous_path(target):
    t = os.path.abspath(target)
    return os.path.join(os.path.dirname(t), "." + os.path.basename(t) + PREVIOUS_SUFFIX)


def _assert_link_free(root, what):
    if _is_link_like(root):
        _refuse("%s at %s is a symlink or junction — it is never followed, removed, or overwritten; "
                "a human inspects it" % (what, root))
    for dirpath, dirnames, filenames in os.walk(root):
        for name in dirnames + filenames:
            p = os.path.join(dirpath, name)
            if _is_link_like(p):
                _refuse("%s carries a link-backed entry at %s — never followed, removed, or "
                        "overwritten; a human inspects it" % (what, p))


MALFORMED_MARKER = object()   # distinct from None (absent) and from a parsed mapping


def _read_marker(staging):
    """The marker, or None when ABSENT, or MALFORMED_MARKER when unreadable.

    An unreadable marker previously returned `{}`, which every consumer then treated exactly like
    an absent one — so `absent`, `foreign`, and `malformed` collapsed into a single false boolean
    (V01-006). THE MARKER PATH IS CLASSIFIED BEFORE IT IS OPENED (V01-009): a link-backed marker
    was read straight through by every caller of `_marker_state`."""
    _assert_member_link_free(staging, STAGING_MARKER_REL, "the staging marker")
    path = os.path.join(staging, STAGING_MARKER_REL)
    if not os.path.isfile(path):
        return None
    try:
        with open(path, encoding="utf-8") as fh:
            record = yaml.safe_load(fh)
    except (OSError, yaml.YAMLError):
        return MALFORMED_MARKER
    return record if isinstance(record, dict) else MALFORMED_MARKER


def _marker_state(tree, approval):
    """absent | owned | foreign | malformed — the classification the survey needs before it may
    decide anything, computed through the runtime-records checker's own marker verifier."""
    if not os.path.isdir(tree):
        return "absent", None
    marker = _read_marker(tree)
    if marker is None:
        return "absent", None
    if marker is MALFORMED_MARKER:
        return "malformed", None
    errs = rr_check.validate_marker(marker, approval.get("approval_id"),
                                    approval.get("plan_digest"))
    return ("owned" if not errs else "foreign"), marker


def _reclaim_staging(staging, approval):
    """Reclaim ONLY a fully validated leftover staging tree (V01-012).

    Absence is decided from `lexists` AFTER link classification, so a dangling link or a
    detector-positive entry at the staging path is never read as "nothing stands here". The
    marker must pass the COMPLETE canonical runtime-record checker — identity fields alone were
    the previous gate, so a same-identity marker with an otherwise invalid shape was still
    accepted as reclamation authority. The validated marker's digest is retained as continuity
    evidence and re-verified immediately before its own deletion inside the removal helper."""
    if not os.path.lexists(staging):
        return
    _assert_not_link_backed(staging, "the leftover staging tree")
    if not os.path.isdir(staging):
        _refuse("STOP AND FLAG: the entry standing at the staging path %s is not a directory — "
                "nothing is deleted, and a human inspects it" % staging)
    _assert_link_free(staging, "the leftover staging tree")
    marker = _read_marker(staging)
    if not (isinstance(marker, dict) and marker.get("schema_type") == STAGING_MARKER_SCHEMA
            and marker.get("approval_id") == approval.get("approval_id")
            and marker.get("plan_digest") == approval.get("plan_digest")):
        _refuse("a directory stands at the staging path %s and does not carry this approval's "
                "staging marker — it is somebody's work; nothing is deleted, and a human inspects "
                "it" % staging)
    errs = rr_check.validate_marker(marker, approval.get("approval_id"),
                                    approval.get("plan_digest"))
    if errs:
        _refuse("STOP AND FLAG: the staging marker at %s carries this approval's identity but "
                "does not validate under the canonical runtime-record checker (%s) — ambiguous "
                "ownership is never reclaimed; nothing is deleted, and a human inspects it"
                % (staging, errs[0]))
    _remove_owned_tree(staging, "the leftover staging tree this approval owns",
                       evidence_rel=STAGING_MARKER_REL,
                       evidence_sha256=_sha256_file(os.path.join(staging, STAGING_MARKER_REL)))


def _root_readonly(path):
    try:
        return not os.stat(path).st_mode & stat.S_IWRITE
    except OSError:
        return False


def _move_governed_tree(source, destination, what):
    """Sibling-only governed move: link-swept, existing destinations refuse, and exactly one bounded
    ReadOnly repair on the SOURCE ROOT alone (the Drive mirror stamps directories ReadOnly)."""
    if os.path.dirname(os.path.abspath(source)) != os.path.dirname(os.path.abspath(destination)):
        _refuse("%s may only move a tree beside itself" % what)
    _assert_link_free(source, what)
    if os.path.exists(destination):
        _refuse("%s found %s already standing — nothing foreign is deleted or overwritten"
                % (what, destination))
    had_readonly = _root_readonly(source)
    try:
        os.replace(source, destination)
        return
    except PermissionError:
        if not had_readonly:
            _refuse("%s was denied and the source carries no ReadOnly attribute — the denial is "
                    "refused untouched, never reinterpreted" % what)
    os.chmod(source, os.stat(source).st_mode | stat.S_IWRITE)
    try:
        os.replace(source, destination)
    except PermissionError as e:
        try:
            os.chmod(source, os.stat(source).st_mode & ~stat.S_IWRITE)
        except OSError:
            pass
        _refuse("%s was denied even after clearing the source root's ReadOnly attribute (%s) — the "
                "attribute was restored and nothing moved" % (what, e))
    if had_readonly:
        try:
            os.chmod(destination, os.stat(destination).st_mode | stat.S_IWRITE)
        except OSError:
            pass


# ---------------------------------------------------------------------------------------------------
# governed digest, receipts, staging assembly
# ---------------------------------------------------------------------------------------------------

def _governed_digest(tree):
    rows = []
    for rel in GOVERNED_RELS:
        # EVERY GOVERNED MEMBER IS CLASSIFIED BEFORE IT IS HASHED (V01-009).
        _assert_member_link_free(tree, rel, "the governed input")
        path = os.path.join(tree, rel)
        if not os.path.isfile(path):
            _refuse("the governed input %s is missing from %s" % (rel, tree))
        rows.append("%s:%s" % (rel.replace("\\", "/"), _sha256_file(path)))
    return _sha256_bytes("\n".join(sorted(rows)).encode("utf-8"))


def _projection_freeze_bytes(resolved_emit, input_root):
    """The EXACT bytes the frozen projection copy must carry — never a text round trip.

    REPAIRED at V01-019A (Repair A). This seam previously read the bound projection in TEXT mode and
    handed the decoded string to a writer that always emitted `newline="\\n"`. Python's universal
    newlines turned a CRLF source into LF on the way in, so the frozen copy was NOT the source's
    bytes: the package check re-hashes that copy against the digest the plan bound over the source's
    RAW bytes, and the freeze therefore only happened to verify when the source was already LF. A
    CRLF projection — an ordinary thing on a Windows checkout — refused its own correctly frozen
    package. The kernel claimed a byte-preserved freeze and performed a newline-translating one.

    The freeze is now binary end to end. For an AVAILABLE projection the ordered obligations are:

      1. re-establish the COMPLETE link-safe path and the regular-file kind at freeze time (the plan
         resolved this source earlier; the world may have moved since, and the classification is
         re-established rather than remembered);
      2. read the RAW bytes with no decoding;
      3. compare those exact bytes against the plan-bound SHA-256 IMMEDIATELY BEFORE staging, so a
         source changed or replaced between resolution and this instant refuses here rather than
         being frozen and discovered later;
      4. return them for an atomic BYTE write — no decode, no newline translation, no reserialization.

    An ABSENT or NOT_APPLICABLE status composes deterministic governed YAML exactly as before; those
    bytes are the kernel's own composition, not a copy of anything, so they are emitted LF-canonical.
    """
    proj = (resolved_emit.get("sources") or {}).get("assessment_projection") or {}
    if proj.get("status") == "available":
        rel = proj.get("path")
        # (1) the complete link-safe route, re-established now — _safe_input_path sweeps every path
        # segment for links/junctions/reparse points and proves containment under the input root.
        path = _safe_input_path(input_root, rel, "the assessment projection")
        kind = _classify_direct_entry(path)
        if kind != "file":
            _refuse("the assessment projection at %r is %s, not an ordinary file, at the moment of "
                    "freezing — a projection is copied as bound bytes or not at all"
                    % (rel, "absent" if kind == "absent" else "a %s" % kind))
        # (2) raw bytes, no decoding
        with open(path, "rb") as fh:
            data = fh.read()
        # (3) the digest gate, immediately before staging
        actual = _sha256_bytes(data)
        bound = str(proj.get("sha256") or "")
        if actual != bound:
            _refuse("SOURCE DRIFT AT FREEZE: the assessment projection (%r) hashes to %s.. and the "
                    "plan bound %s.. — it changed or was replaced between resolution and staging; a "
                    "projection is frozen as the bytes the approval measured, never re-hashed into "
                    "agreement" % (rel, actual[:12], bound[:12]))
        return data
    return _dump_yaml({"schema_type": PROJECTION_SCHEMA + "_status",
                       "status": proj.get("status"),
                       "reason": proj.get("reason"),
                       "essential": proj.get("essential", False),
                       "note": ("no projection artifact was bound; this honest status record stands "
                                "where one would")}).encode("utf-8")


# Moved verbatim to scripts/_gch/guide/receipts.py (re-exported at the top of this file).
# Moved verbatim to scripts/_gch/guide/errors.py (re-exported at the top of this file).


# RUNTIME-OBSERVED coverage (V01-007). A test that merely mentions a fail-point name proves
# nothing; what matters is whether execution reached the boundary. Every evaluation is recorded
# here, and the ones actually FIRED are recorded separately, so coverage is measured rather than
# asserted from a source scan.
FAIL_POINTS_REACHED = set()
FAIL_POINTS_FIRED = set()


def _maybe_fail(fail_point, name):
    FAIL_POINTS_REACHED.add(name)
    if fail_point == name:
        FAIL_POINTS_FIRED.add(name)
        raise _Injected(name)


def _stage_package(staging, resolved_emit, approval, doc, profile, input_root, mode,
                   revision_seq, revision_of, archive_from=None, when=None, print_profile=None,
                   fail_point=None, marker_sha_out=None, recover_governed=None):
    """`recover_governed` (a recovery only): the governed digest the lost production recorded. A tree produced
    before composer revision 2 is rebuilt with the composer it was produced with: when the current revision's HTML
    does not reproduce the recorded governed digest, each earlier revision is tried, newest first, and the first
    whose HTML does is used and recorded, and the caller's byte-for-byte comparison still decides
    (CURR-HARNESS-V1-AUDIT-FIX-001; revision 3, CURR-HARNESS-V1-FINAL-POLISH-001)."""
    when = _now(when)
    composer_revision = COMPOSER_REVISION
    resolved_emit = {k: v for k, v in resolved_emit.items() if not str(k).startswith("_")}
    os.makedirs(os.path.join(staging, STATE_DIR), exist_ok=True)
    marker_record = {
        "schema_type": STAGING_MARKER_SCHEMA,
        "approval_id": approval.get("approval_id"),
        "plan_digest": approval.get("plan_digest"),
        "pid": os.getpid(), "started": when,
        "meaning": "an owned Weekly Instructor Guide staging tree; reclaimable only by its own approval",
    }
    # THE CALLER KNOWS THE MARKER'S INTENDED BYTES FROM CREATION TIME (V01-012): its exception
    # handler settles this staging tree against THIS digest, never against whatever marker
    # happens to stand after a failure.
    marker_sha = _write_exact_record(os.path.join(staging, STAGING_MARKER_REL), marker_record,
                                     "this attempt's staging marker")
    if marker_sha_out is not None:
        marker_sha_out.append(marker_sha)
    _write_atomic(os.path.join(staging, FROZEN_PLAN_REL), _dump_yaml(resolved_emit))
    _write_atomic(os.path.join(staging, FROZEN_APPROVAL_REL),
                  _dump_yaml({k: v for k, v in approval.items() if not str(k).startswith("_")}))
    _write_atomic(os.path.join(staging, GUIDE_RECORD_REL), _dump_yaml(doc))
    _freeze_projection_into(staging, resolved_emit, input_root)
    md = compose_markdown(doc, profile, plan=resolved_emit)
    _write_atomic(os.path.join(staging, MD_NAME), md)
    html = compose_html(doc, profile, print_profile, plan=resolved_emit, composer_revision=composer_revision)
    _write_atomic(os.path.join(staging, HTML_NAME), html)
    if recover_governed and composer_revision != 1 and _governed_digest(staging) != recover_governed:
        # each earlier revision, newest first (CURR-HARNESS-V1-FINAL-POLISH-001 added revision 3), until one
        # reproduces the recorded governed digest; when none does, the current HTML stands
        current = html
        for earlier_revision in range(composer_revision - 1, 0, -1):
            earlier = compose_html(doc, profile, print_profile, plan=resolved_emit,
                                   composer_revision=earlier_revision)
            if earlier == current:
                continue
            _write_atomic(os.path.join(staging, HTML_NAME), earlier)
            if _governed_digest(staging) == recover_governed:
                html, composer_revision = earlier, earlier_revision
                break
            _write_atomic(os.path.join(staging, HTML_NAME), current)

    rendered = doc_check.validate_rendered(doc, profile, md, plan=resolved_emit)
    if rendered:
        _refuse("the composed guide does not validate beside its record: %s" % rendered[0])

    # THE SCRATCH LIVES INSIDE THE TREE THIS ATTEMPT ALREADY OWNS (V01-009). The staging marker
    # written above IS its durable ownership record: a hard kill leaves a marked staging tree that
    # only this approval can reclaim, and the private render bytes go with it. Nothing is written
    # to an anonymous system-temp directory.
    render = render_document(html, print_profile,
                             scratch_root=os.path.join(staging, RENDER_SCRATCH_REL),
                             fail_point=fail_point,
                             calm_expect=tfmt.calm_render_expectations(doc, profile))
    render["markdown_sha256"] = _sha256_bytes(md.encode("utf-8"))
    render["html_sha256"] = _sha256_bytes(html.encode("utf-8"))
    render["input_root"] = os.path.abspath(input_root).replace("\\", "/")
    with open(os.path.join(staging, PDF_NAME), "wb") as fh:
        fh.write(render["pdf_bytes"])
    _write_atomic(os.path.join(staging, EVIDENCE_REL), _dump_yaml(_evidence_record(render)))

    if archive_from:
        prior_receipt = os.path.join(archive_from, RECEIPT_REL)
        if os.path.isfile(prior_receipt):
            digest = _sha256_file(prior_receipt)
            os.makedirs(os.path.join(staging, RECEIPTS_DIRNAME), exist_ok=True)
            with open(prior_receipt, encoding="utf-8") as fh:
                _write_atomic(os.path.join(staging, RECEIPTS_DIRNAME,
                                           "receipt-%03d-%s.yml" % (revision_seq - 1, digest[:12])),
                              fh.read())
        prior_dir = os.path.join(archive_from, RECEIPTS_DIRNAME)
        if os.path.isdir(prior_dir):
            os.makedirs(os.path.join(staging, RECEIPTS_DIRNAME), exist_ok=True)
            for name in sorted(os.listdir(prior_dir)):
                with open(os.path.join(prior_dir, name), encoding="utf-8") as fh:
                    _write_atomic(os.path.join(staging, RECEIPTS_DIRNAME, name), fh.read())

    governed = _governed_digest(staging)
    receipt = _receipt_record(approval, approval.get("plan_digest"), mode, revision_seq,
                              revision_of, governed, render, when, composer_revision=composer_revision)
    _write_atomic(os.path.join(staging, RECEIPT_REL), _dump_yaml(receipt))
    # The receipt is written first, so the report is composed from exactly the records a later
    # verifying pass will recompose it from.
    _write_atomic(os.path.join(staging, REPORT_REL),
                  compose_run_report(doc, resolved_emit, receipt, profile))

    problems = pkg_check.validate_path(staging, expected_target=approval.get("target_root"),
                                       staging=True)
    if problems:
        _refuse("the staged package does not validate and is not promoted: %s" % problems[0])
    # The ownership marker stays in the staging tree THROUGH promotion, so an attempt killed at any
    # boundary leaves a tree its own approval can reclaim; the promoted tree sheds it right after
    # the atomic replacement, and settlement removes a corroborated leftover.
    return {"receipt": receipt, "governed": governed, "render": render}


# Moved verbatim to scripts/_gch/guide/receipts.py (re-exported at the top of this file).


def _package_identity(target):
    """The standing package's own identity, as the bracket must bind it: the receipt's file digest,
    the governed-input digest, and the package PDF's digest. Any may be None on an absent or
    incomplete tree — this is a SURVEY, so a missing governed input is reported as `unknown` here
    and refused by the checks that own that judgment."""
    receipt_path = os.path.join(target, RECEIPT_REL)
    pdf_path = os.path.join(target, PDF_NAME)
    try:
        governed = _governed_digest(target) if os.path.isdir(target) else None
    except WeeklyInstructorGuideError:
        governed = None
    return {
        "receipt_sha256": _sha256_file(receipt_path) if os.path.isfile(receipt_path) else None,
        "governed_digest": governed,
        "package_pdf_sha256": _sha256_file(pdf_path) if os.path.isfile(pdf_path) else None,
    }


# Moved verbatim to scripts/_gch/guide/receipts.py (re-exported at the top of this file).


def _read_delivery_tx(target, approval, ledger, phase, expected_run_id=_UNSET,
                      expected_mode=_UNSET, plan_digest=None):
    """The delivery bracket, or None — CROSS-BOUND TO THE LIVE PACKAGE, at every phase.

    A malformed, foreign, or STALE bracket is STOP AND FLAG rather than an absence. Independent
    review found the package bindings — receipt digest, governed digest, package-PDF digest —
    written by the writer and then compared by NO executing path: they sat behind a `bind_package`
    flag no call site ever set. They are now bound at every phase where a standing tree exists, and
    every expectation is sentineled, so a world that carries no such identity REFUSES rather than
    silently skipping the check.

    `phase` says which bindings apply:
      survey        — the state is being classified; the run is not yet known, but the tree is.
      delivering    — this run is about to write, or has written, the destination.
      delivered     — the destination is written and must equal the package PDF and the bracket.
      post_terminal — a terminal already stands; the prior binding comes from history BEFORE it."""
    if phase not in DELIVERY_PHASES:
        _refuse("unknown delivery phase %r" % phase)
    path = _delivery_tx_path(target)
    if not os.path.isfile(path):
        return None
    tx = _load_yaml(path, "the delivery transaction marker")
    expected = {
        "expected_run_id": expected_run_id,
        "expected_mode": expected_mode,
        "expected_plan_digest": plan_digest or approval.get("plan_digest"),
        "expected_target_root": target,
        "expected_destination": str(approval.get("delivery_pdf_target") or "") or None,
    }
    # THE LIVE PACKAGE, at every phase that has one. A tree that exists but carries no receipt,
    # no governed inputs, or no PDF yields None for that identity — which is now a REFUSAL
    # ("this world carries no standing receipt"), not a skipped binding.
    if os.path.isdir(target):
        expected.update(_package_identity_expectations(target))
    run_for_prior = expected_run_id if expected_run_id is not _UNSET else None
    if run_for_prior is not None:
        # THE RECORDED PRIOR IS EXACT AT EVERY PHASE: it is derived from the attempt history
        # BEFORE this run, which stays computable long after the destination has been replaced.
        expected["expected_prior_recorded_sha256"] = _prior_delivery_before(ledger, run_for_prior)
    if phase == "delivering" and run_for_prior is not None:
        # THE STANDING PRIOR IS EXACT WHILE IT IS STILL OBSERVABLE — before this run's own write
        # lands. Once the destination holds this package's PDF, the pre-replacement bytes are gone
        # from the world and no comparison against the live destination can be made: re-entering
        # after `wrote but did not promote the bracket` would otherwise compare the recorded prior
        # against the bytes this very run wrote. In that state the recorded value is corroborated
        # instead by the per-mode consistency table, by the bracket's own package/receipt/governed
        # bindings, and — once a terminal exists — by the terminal's exact transaction digest.
        destination = os.path.abspath(str(approval.get("delivery_pdf_target") or ""))
        standing_now = _sha256_file(destination) if os.path.isfile(destination) else None
        package_pdf = os.path.join(target, PDF_NAME)
        package_now = _sha256_file(package_pdf) if os.path.isfile(package_pdf) else None
        already_written = (standing_now is not None and standing_now == package_now
                           and tx.get("prior_standing_destination_sha256") != standing_now)
        if not already_written:
            expected["expected_prior_standing_sha256"] = standing_now
    errs = rr_check.validate_delivery_transaction(tx, approval.get("approval_id"), **expected)
    if errs:
        _refuse("STOP AND FLAG: the delivery transaction marker at %s does not validate against "
                "the world it stands in, at phase %r (%s) — corrupted, stale, or foreign delivery "
                "evidence is reported and left byte-for-byte intact; a human inspects it"
                % (path, phase, errs[0]))
    if phase == "delivered":
        # AFTER DELIVERY, BEFORE THE TERMINAL: the destination bytes, the package PDF, and the
        # bracket's delivered digest are ONE value or the state is not delivered.
        if tx.get("state") != "delivered":
            _refuse("STOP AND FLAG: the delivery bracket at %s has not reached `delivered`" % path)
        destination = os.path.abspath(str(approval.get("delivery_pdf_target") or ""))
        package_pdf = os.path.join(target, PDF_NAME)
        standing = _sha256_file(destination) if os.path.isfile(destination) else None
        package = _sha256_file(package_pdf) if os.path.isfile(package_pdf) else None
        if standing is None or package is None or                 not (standing == package == tx.get("delivered_sha256")):
            _refuse("STOP AND FLAG: the delivered bytes (%s..), the package PDF (%s..) and the "
                    "bracket's delivered digest (%s..) are not one value — no terminal may bind a "
                    "delivered digest that is not the package PDF standing at the destination"
                    % (str(standing)[:12], str(package)[:12],
                       str(tx.get("delivered_sha256"))[:12]))
    return tx


def _package_identity_expectations(target):
    ident = _package_identity(target)
    return {"expected_receipt_sha256": ident["receipt_sha256"],
            "expected_governed_digest": ident["governed_digest"],
            "expected_package_pdf_sha256": ident["package_pdf_sha256"]}


def _delivery_tx_record(approval, run_id, mode, plan_digest, target, destination, package_sha,
                        prior_recorded, prior_standing, state, delivered_sha, meaning):
    """ONE writer of the bracket, so every field it must bind is bound at both writes.

    The two prior facts are SEPARATE and EXACT (V01-007): what the attempt history recorded before
    this run, and what actually stood at the destination before this delivery wrote. Both keys are
    always present; either value may be null where that fact is genuinely absent."""
    ident = _package_identity(target)
    return {
        "schema_type": DELIVERY_TX_SCHEMA, "record_version": DELIVERY_TX_VERSION,
        "approval_id": approval.get("approval_id"), "run_id": run_id, "mode": mode,
        "plan_digest": plan_digest or approval.get("plan_digest"),
        "target_root": target.replace("\\", "/"),
        "destination": destination.replace("\\", "/"),
        "package_pdf_sha256": package_sha,
        "receipt_sha256": ident["receipt_sha256"], "governed_digest": ident["governed_digest"],
        "prior_recorded_delivery_sha256": prior_recorded,
        "prior_standing_destination_sha256": prior_standing,
        "state": state, "delivered_sha256": delivered_sha,
        "meaning": meaning,
    }


def _destination_survey(target, approval, ledger, tx=None):
    """Classify the approved external destination BEFORE anything is mutated.

    Returns `absent`, `ours`, or `foreign`. Ownership evidence is TWO-SOURCED, which is what makes
    the interrupted states distinguishable: the attempt history's last recorded delivery binding,
    AND a standing delivery bracket for this same approval and destination. The bracket matters
    because `delivered but terminal missing` is a real, reachable state — the bytes are ours and
    the ledger cannot say so yet. The survey reads only; every caller decides from it, and
    `foreign` never becomes a write."""
    destination = os.path.abspath(str(approval.get("delivery_pdf_target") or ""))
    parent = os.path.dirname(destination)
    if _is_link_like(destination) or (os.path.isdir(parent) and _is_link_like(parent)):
        _refuse("STOP AND FLAG: the clean-PDF delivery path at %s is link-backed — it is never "
                "followed, removed, or overwritten; a human inspects it" % destination)
    # An internal governed filename standing beside the destination is ambiguity, and it is
    # detected BEFORE any replacement rather than after one.
    if os.path.isdir(parent):
        for name in INTERNAL_NAMES:
            stray = os.path.join(parent, name)
            if os.path.exists(stray):
                _refuse("STOP AND FLAG: an internal file (%s) stands beside the delivery "
                        "destination — the teacher-facing surface receives the clean PDF alone; "
                        "nothing was written or removed and a human inspects %s" % (name, parent))
        # A stranded partial delivery is this kernel's own residue and is detected here, before a
        # write, rather than left lying beside the instructor's PDF (V01-005).
        stranded = sorted(n for n in os.listdir(parent) if n.startswith(DELIVER_TMP_PREFIX))
        if stranded:
            _refuse("STOP AND FLAG: a partly written delivery (%s) was stranded beside the "
                    "destination by an interrupted act — nothing is written or removed over it and "
                    "a human inspects %s" % (stranded[0], parent))
    recorded = rr_check.latest_delivery_binding(ledger)
    if tx is None:
        tx = _read_delivery_tx(target, approval, ledger, "survey")
    package_pdf = os.path.join(target, PDF_NAME)
    package_sha = _sha256_file(package_pdf) if os.path.isfile(package_pdf) else None
    if not os.path.exists(destination):
        return {"state": "absent", "destination": destination, "recorded": recorded,
                "package_sha256": package_sha, "standing_sha256": None}
    if not os.path.isfile(destination):
        _refuse("STOP AND FLAG: the clean-PDF delivery destination at %s is not a regular file — "
                "nothing is written or removed and a human inspects it" % destination)
    standing = _sha256_file(destination)
    # BRACKET-SOURCED OWNERSHIP IS NARROW (corrected V01-005). A bracket still in `delivering` may
    # never have written a byte, so treating its package digest as ownership asserted ownership of
    # a file this approval may never have placed — and that was exactly the path that defeated the
    # initial-production adoption ban. Only a bracket that reached `delivered`, naming this
    # destination and these exact bytes, is ownership evidence.
    bracket_owns = (
        isinstance(tx, dict)
        and tx.get("state") == "delivered"
        and rr_check._normcase_path(tx.get("destination")) == rr_check._normcase_path(destination)
        and standing == tx.get("delivered_sha256"))
    # WROTE-BUT-DID-NOT-PROMOTE, now decidable (V01-007). A `delivering` bracket used to prove
    # nothing, because the record could not say what stood at the destination before the write. The
    # two exact prior facts make this state unique: the bracket names THIS destination and THIS
    # package, the bytes now standing are exactly this package's PDF, and the bracket's own record
    # of what stood before is something else. Only this run's interrupted write explains that.
    if not bracket_owns and isinstance(tx, dict) and tx.get("state") == "delivering"             and rr_check._normcase_path(tx.get("destination")) ==             rr_check._normcase_path(destination)             and package_sha is not None             and tx.get("package_pdf_sha256") == package_sha == standing             and tx.get("prior_standing_destination_sha256") != standing:
        bracket_owns = True
    if recorded is not None and standing == recorded.get("sha256"):
        state = "ours"
    elif bracket_owns:
        # DELIVERED BUT TERMINAL MISSING: this approval's own verified bracket names this
        # destination and these bytes, so they are ours even though no terminal can say so yet.
        state = "ours"
    elif package_sha is not None and standing == package_sha:
        # bytes already equal what this package would deliver: only OURS when this approval has
        # actually recorded a delivery or is mid-bracket. On a first production it is somebody
        # else's file that happens to match, and matching bytes are not ownership.
        state = "ours" if recorded is not None else "foreign"
    else:
        state = "foreign"
    return {"state": state, "destination": destination, "recorded": recorded,
            "package_sha256": package_sha, "standing_sha256": standing}


def _predelivery_guard(target, approval, ledger):
    """Survey the approved destination BEFORE anything is mutated.

    The stray-file, link-backed, and foreign-destination refusals must land before the package,
    the staging tree, the ledger, the transaction records, or the destination is touched — a guard
    that only fires after a render has already rewritten the tree is not a guard. Every seam calls
    this on entry, under the lock, before its first write."""
    if not str(approval.get("delivery_pdf_target") or "").strip():
        _refuse("the approval binds no clean-PDF delivery target")
    return _destination_survey(target, approval, ledger)


def _deliver_clean_pdf(target, approval, ledger, mode, run_id, plan_digest=None, fail_point=None):
    """Deliver the CLEAN PDF — and nothing else — to the private destination, bracketed by an
    owned transaction marker so an interruption anywhere in the act is settleable from disk alone.

    Order matters and is the whole repair: the destination is SURVEYED first, the bracket is
    written before the destination is touched, the delivered bytes are verified against the
    package's own PDF, and only then is the bracket promoted to `delivered`. The caller appends
    the terminal after that and removes the bracket last, so a terminal can never exist without a
    verified delivered PDF. Producing a private PDF here is not sending, sharing, publishing, or
    accepting it: those acts stay human-reserved."""
    source = os.path.join(target, PDF_NAME)
    if not os.path.isfile(source):
        _refuse("the produced package carries no PDF to deliver")
    survey = _destination_survey(target, approval, ledger)
    destination = survey["destination"]
    if not destination.lower().endswith(".pdf"):
        _refuse("the approved delivery target is not a .pdf file — the delivery surface receives "
                "the clean PDF and nothing else")
    if survey["state"] == "foreign":
        _refuse("STOP AND FLAG: a file this approval never delivered already stands at the "
                "clean-PDF destination %s — it is never overwritten or adopted, matching bytes are "
                "not ownership, and a human inspects it" % destination)
    # A bracket standing at delivery time belongs to this run or it is unexplainable state: an
    # unconditional overwrite would destroy the only evidence of an earlier interruption.
    standing_tx = _read_delivery_tx(target, approval, ledger, "delivering",
                                    expected_run_id=run_id, expected_mode=mode,
                                    plan_digest=plan_digest)
    with open(source, "rb") as fh:
        pdf_bytes = fh.read()
    package_sha = _sha256_bytes(pdf_bytes)
    # ALREADY DELIVERED BY THIS SAME RUN — proven against the PACKAGE, not merely against whatever
    # bytes happen to stand (corrected V01-006). This was the WEAKER of two rules for the same
    # judgment, and it was the fallback for exactly the cases settlement's stronger rule rejected:
    # it returned a stale destination digest as a delivery result without writing a byte, and the
    # terminal built from it then failed the ledger's own grammar instead of stopping here.
    if standing_tx is not None and standing_tx.get("state") == "delivered" and \
            standing_tx.get("delivered_sha256") == survey.get("standing_sha256") == package_sha \
            and standing_tx.get("package_pdf_sha256") == package_sha:
        return {"path": destination.replace("\\", "/"),
                "pdf_sha256": standing_tx.get("delivered_sha256"),
                "transaction_sha256": _sha256_file(_delivery_tx_path(target))}
    # THE PRIOR DELIVERY IS THE ONE THAT ACTUALLY STANDS, not merely the last one recorded: the two
    # diverge in exactly the state the bracket exists to describe. Where the history also records
    # one, the two must agree or the destination moved outside this lifecycle.
    # WROTE-BUT-DID-NOT-PROMOTE, finished rather than redone (V01-007). This run already replaced
    # the destination and died before promoting its own bracket. The pre-replacement facts are gone
    # from the world but are RECORDED in that bracket, so the bracket is promoted using ITS OWN
    # priors — recomputing them here would record the bytes this very run wrote as the bytes that
    # stood before it, which is the precise falsehood the two exact fields exist to prevent.
    if standing_tx is not None and standing_tx.get("state") == "delivering"             and rr_check._normcase_path(standing_tx.get("destination")) ==             rr_check._normcase_path(destination)             and standing_tx.get("package_pdf_sha256") == package_sha             and survey.get("standing_sha256") == package_sha:
        _write_bracket(target, approval, ledger, run_id, plan_digest, _delivery_tx_record(
            approval, run_id, mode, plan_digest, target, destination, package_sha,
            standing_tx.get("prior_recorded_delivery_sha256"),
            standing_tx.get("prior_standing_destination_sha256"), "delivered", package_sha,
            "an owned delivery bracket, verified; the destination was written by this same run "
            "before the interruption and the bracket is promoted on its own recorded facts"))
        return {"path": destination.replace("\\", "/"), "pdf_sha256": package_sha,
                "transaction_sha256": _sha256_file(_delivery_tx_path(target))}
    # THE TWO PRIOR FACTS, each measured exactly and recorded separately (V01-007).
    prior_recorded = _prior_delivery_before(ledger, run_id)
    prior_standing = survey.get("standing_sha256")
    recorded_sha = prior_recorded
    if recorded_sha is not None and prior_standing is not None and prior_standing != recorded_sha:
        _refuse("STOP AND FLAG: the PDF standing at %s (%s..) is not the delivery this approval "
                "recorded (%s..) — the destination moved outside this lifecycle and is never "
                "overwritten; a human inspects it"
                % (destination, str(prior_standing)[:12], str(recorded_sha)[:12]))
    parent = os.path.dirname(destination)
    os.makedirs(parent, exist_ok=True)
    _write_bracket(target, approval, ledger, run_id, plan_digest, _delivery_tx_record(
        approval, run_id, mode, plan_digest, target, destination, package_sha,
        prior_recorded, prior_standing, "delivering", None,
        "an owned delivery bracket; an interruption anywhere inside it is settled from disk "
        "alone, and no terminal stands until the delivered PDF verifies"))
    _maybe_fail(fail_point, "deliver_after_bracket_before_write")
    fd, tmp = tempfile.mkstemp(prefix=DELIVER_TMP_PREFIX, dir=parent)
    try:
        with os.fdopen(fd, "wb") as fh:
            fh.write(pdf_bytes)
        os.replace(tmp, destination)
    finally:
        if os.path.exists(tmp):
            try:
                os.unlink(tmp)
            except OSError:
                pass
    delivered = _sha256_file(destination)
    if delivered != package_sha:
        _refuse("the delivered PDF does not hash to the package's own PDF — nothing is assumed "
                "about a write that could not be verified")
    _maybe_fail(fail_point, "deliver_after_write_before_bracket_promote")
    _write_bracket(target, approval, ledger, run_id, plan_digest, _delivery_tx_record(
        approval, run_id, mode, plan_digest, target, destination, package_sha,
        prior_recorded, prior_standing, "delivered", delivered,
        "an owned delivery bracket, verified; the terminal that names these bytes may now be "
        "appended and this bracket removed after it"))
    # THE EXACT DELIVERED-BRACKET BYTES, computed after the promotion to `delivered`, so the
    # terminal can bind them and post-terminal cleanup can prove the bracket is the one that act
    # completed rather than merely a bracket that parses.
    return {"path": destination.replace("\\", "/"), "pdf_sha256": delivered,
            "transaction_sha256": _sha256_file(_delivery_tx_path(target))}


def _write_bracket(target, approval, ledger, run_id, plan_digest, record):
    """Write the bracket ONLY after proving this kernel can read it back.

    `_package_identity` deliberately returns None on a damaged tree, so the writer could emit a
    bracket carrying `governed_digest: null` — a value the reader rejects — converting a
    recoverable interruption into a permanently human-only state with no evidence of who made it.
    This is the same verify-then-extend posture `_append_event` already takes for the ledger."""
    errs = rr_check.validate_delivery_transaction(
        record, approval.get("approval_id"), expected_run_id=run_id,
        expected_mode=record.get("mode"),
        expected_plan_digest=plan_digest or approval.get("plan_digest"),
        expected_target_root=target,
        expected_destination=str(approval.get("delivery_pdf_target") or "") or None,
        **_package_identity_expectations(target))
    if errs:
        _refuse("STOP AND FLAG: this kernel will not write a delivery bracket it could not read "
                "back (%s) — the tree it would describe cannot be corroborated, and a bracket that "
                "can only ever be refused is worse than none; a human inspects %s"
                % (errs[0], target))
    _write_atomic(_delivery_tx_path(target), _dump_yaml(record))


def _verify_delivered_before_terminal(target, approval, ledger, run_id, mode, plan_digest):
    """AFTER DELIVERY, BEFORE THE TERMINAL: the bracket is re-read at the `delivered` phase, which
    requires the destination bytes, the package PDF, and the bracket's delivered digest to be ONE
    value, and every package/plan/target/destination/prior binding to hold (V01-006).

    No terminal may be appended over a bracket that has not passed this. The settlement fast path
    previously believed a bracket on six comparisons and appended its terminal first, so a bracket
    that failed a seventh binding was caught only afterwards — by which time the history had
    already been extended."""
    return _read_delivery_tx(target, approval, ledger, "delivered", expected_run_id=run_id,
                             expected_mode=mode, plan_digest=plan_digest)


def _clear_delivery_tx(target, approval, ledger, run_id, mode, plan_digest, delivered_sha,
                       phase="delivered", expected_sha256=None):
    """Remove the delivery bracket ONLY after REVALIDATING its complete corroborated identity
    immediately before the unlink (corrected V01-006).

    The previous gate checked five things — mapping-ness, schema, approval, run, state, delivered
    digest — and never ran the record's own cross-bound validator, so a bracket of an obsolete
    record version, or one binding another mode, plan, target, destination, receipt, governed
    digest, or package PDF, was unlinked without objection. Its docstring claimed parity with
    `_shed_marker`, which checks approval AND plan identity; the claimed parity is now literal and
    then some: the full expectation set is re-verified against the live world at the moment of
    removal, and the bytes standing at the destination must still be the ones being asserted."""
    path = _delivery_tx_path(target)
    if not os.path.isfile(path):
        return
    tx = _read_delivery_tx(target, approval, ledger, phase, expected_run_id=run_id,
                           expected_mode=mode, plan_digest=plan_digest)
    if tx is None:
        return
    if tx.get("state") != "delivered" or tx.get("delivered_sha256") != delivered_sha:
        _refuse("STOP AND FLAG: the delivery bracket standing at %s is not the one this act just "
                "completed (run %r, delivered %s..) — a bracket belonging to another run or state "
                "is never removed, and a human inspects it"
                % (path, run_id, str(delivered_sha)[:12]))
    destination = os.path.abspath(str(approval.get("delivery_pdf_target") or ""))
    if not os.path.isfile(destination) or _sha256_file(destination) != delivered_sha:
        _refuse("STOP AND FLAG: the bracket at %s asserts a delivered PDF that no longer stands at "
                "%s — the evidence of a completed delivery is never removed over a destination "
                "that does not match it; a human inspects both" % (path, destination))
    # THE BYTES DELETED ARE THE BYTES VALIDATED (V01-009). Cross-binding proves the bracket belongs
    # to this act; only the digest proves it has not been rewritten since the pass that proved it.
    if expected_sha256 is not None:
        standing = _sha256_file(path)
        if standing != expected_sha256:
            _refuse("STOP AND FLAG: the delivery bracket at %s now hashes to %s.. and the pass "
                    "that validated it proved %s.. — it changed between validation and removal, "
                    "so it is never removed; nothing further was removed, moved, or appended and a "
                    "human inspects it" % (path, standing[:12], str(expected_sha256)[:12]))
    _make_writable(path)
    os.unlink(path)


# Moved verbatim to scripts/_gch/guide/receipts.py (re-exported at the top of this file).


def _clear_render_transients(target, expected, keep=()):
    """Remove rerender transients FROM A VALIDATED PLAN, never by filename (V01-007).

    `expected` maps each removable rel to the exact digest the caller proved it must carry. Each
    digest is RE-CHECKED immediately before the unlink, so a byte that changed between the plan and
    the removal is refused rather than deleted. A rel with no expected digest is not removable:
    deletion-by-known-filename is exactly what this replaces."""
    removed = []
    for rel in RENDER_TRANSIENT_RELS:
        if rel in keep:
            continue
        p = os.path.join(target, rel)
        if not os.path.isfile(p):
            continue
        if rel not in expected:
            _refuse("STOP AND FLAG: the transient %s stands in %s and no validated cleanup plan "
                    "accounts for it — a known filename is not ownership; nothing was removed and "
                    "a human inspects it" % (rel, target))
        if _is_link_like(p) or _sha256_file(p) != expected[rel]:
            _refuse("STOP AND FLAG: the transient %s is not the bytes the cleanup plan proved it "
                    "must be (or is link-backed) — it is never removed; a human inspects %s"
                    % (rel, target))
        _make_writable(p)
        os.unlink(p)
        removed.append(rel)
    return removed


# Moved verbatim to scripts/_gch/guide/receipts.py (re-exported at the top of this file).


def _verify_standing_delivery(target, approval, ledger):
    """Is the approved external PDF standing, and is it exactly this package's PDF? Returns None
    when it verifies, or a short reason when it does not. Never mutates anything."""
    recorded = rr_check.latest_delivery_binding(ledger)
    if recorded is None:
        return "this approval has recorded no delivery"
    destination = os.path.abspath(str(approval.get("delivery_pdf_target") or ""))
    if str(recorded.get("target") or "").replace("\\", "/") != destination.replace("\\", "/"):
        return "the recorded delivery target is not the approved one"
    if not os.path.isfile(destination):
        return "the approved clean PDF is missing from its delivery place"
    standing = _sha256_file(destination)
    if standing != recorded.get("sha256"):
        return "the standing delivered PDF does not hash to the recorded delivery binding"
    package_pdf = os.path.join(target, PDF_NAME)
    if os.path.isfile(package_pdf) and _sha256_file(package_pdf) != standing:
        return "the delivered PDF and the package PDF are not the same bytes"
    return None


def _shed_marker(tree, approval, expected_sha256):
    """Remove this approval's own staging marker from a promoted tree — never without its EXACT
    identity (V01-013); anything else refuses.

    EVERY direct marker deletion now binds an exact marker identity structurally: the parameter is
    required, successful production and revision pass the marker's creation-time intended-bytes
    digest (the same identity their failure handlers already settled against), and the
    post-terminal finisher passes its survey-bound admission digest. A missing, null, malformed,
    rewritten, link-backed, non-regular, or wrong-record state refuses WITHOUT deleting the marker
    and WITHOUT fabricating `attempt_failed`, `produced`, or delivery-bearing terminal events.
    These refusals fire AFTER promotion, so none of them claims the world unchanged: the promoted
    tree stands as promoted, only the marker's disposition is ambiguous, and restoring the exact
    creation-time marker lets governed re-entry settle.

    The ownership gate is the SAME one `_reclaim_staging` applies — the COMPLETE canonical
    runtime-record checker plus approval AND plan identity. A marker matching the approval but not
    its plan digest is exactly the ambiguity that must STOP AND FLAG rather than be unlinked, and
    a deletion gate looser than the reclamation gate for the same record was an inconsistency, not
    a convenience. The bytes deleted are the bytes validated: the marker is reclassified and its
    exact digest rechecked immediately before chmod/unlink."""
    path = os.path.join(tree, STAGING_MARKER_REL)
    if not isinstance(expected_sha256, str) or not rr_check.SHA256_RX.match(expected_sha256):
        _refuse("STOP AND FLAG: the staging marker at %s was asked to fall with no validated "
                "exact identity (%r) — optional marker identity is not permitted. The promoted "
                "tree stands as promoted, the marker was not removed, and no attempt_failed, "
                "produced, or delivery event was appended for it; a human inspects the tree"
                % (path, expected_sha256))
    # ANCESTRY-CLOSED BEFORE ANY READ OR HASH (V01-014): the promoted tree root, every
    # intervening component, and the marker itself pass the ONE canonical chain classification
    # before anything here is stat-ed, opened, or hashed. A detector-positive or wrong-kind
    # component leaves the marker standing, and no attempt_failed, produced, or delivery event
    # is appended for it.
    problem, _chain_kind = _chain_classify(tree, STAGING_MARKER_REL)
    if problem:
        _refuse("STOP AND FLAG: the staging marker at %s is not reachable through an "
                "ancestry-clean component chain (%s) — the promoted tree stands as promoted, "
                "the marker was not removed, and no attempt_failed, produced, or delivery "
                "event was appended for it; a human inspects the tree" % (path, problem))
    # LINK POSTURE BEFORE ANY ABSENCE OR IDENTITY DECISION (V01-012): a dangling link or a
    # non-regular entry at the marker path is never read as "no marker stands".
    _assert_not_link_backed(path, "the staging marker")
    if not os.path.lexists(path):
        _refuse("STOP AND FLAG: no staging marker stands at %s although its removal was "
                "authorized against an exact identity — absence here has no unique explanation. "
                "The promoted tree stands as promoted, nothing was removed, and no "
                "attempt_failed, produced, or delivery event was appended for it; a human "
                "inspects the tree" % path)
    if not os.path.isfile(path):
        _refuse("STOP AND FLAG: the entry standing at the marker path %s is not a regular file — "
                "nothing is removed; a human inspects it" % path)
    marker = _read_marker(tree)
    if not (isinstance(marker, dict) and marker.get("schema_type") == STAGING_MARKER_SCHEMA
            and marker.get("approval_id") == approval.get("approval_id")
            and marker.get("plan_digest") == approval.get("plan_digest")):
        _refuse("STOP AND FLAG: the promoted tree carries a staging marker that is not this "
                "approval's own — nothing is removed; a human inspects it")
    # THE COMPLETE CANONICAL CHECKER, not identity fields alone (V01-013) — the same gate
    # `_reclaim_staging` has applied since V01-012.
    errs = rr_check.validate_marker(marker, approval.get("approval_id"),
                                    approval.get("plan_digest"))
    if errs:
        _refuse("STOP AND FLAG: the staging marker at %s carries this approval's identity but "
                "does not validate under the canonical runtime-record checker (%s) — nothing is "
                "removed; a human inspects it" % (path, errs[0]))
    # THE BYTES DELETED ARE THE BYTES VALIDATED (V01-009; mandatory at V01-013), re-checked here
    # rather than trusted from the survey or the creation-time write.
    standing = _sha256_file(path)
    if standing != expected_sha256:
        _refuse("STOP AND FLAG: the staging marker at %s now hashes to %s.. and the pass that "
                "validated it proved %s.. — it changed between validation and removal, so it "
                "is never removed; a human inspects it"
                % (path, standing[:12], str(expected_sha256)[:12]))
    if _BEFORE_MARKER_SHED[0] is not None:
        _BEFORE_MARKER_SHED[0](path)
    # RECLASSIFIED AND RE-HASHED IMMEDIATELY BEFORE chmod/unlink (V01-013; ancestry-closed at
    # V01-014): the final recheck re-classifies the WHOLE chain — the promoted tree root, every
    # intervening component, and the marker itself — plus the exact digest, so nothing between
    # validation and the destructive call can swap the record or re-route the path to it.
    problem, final_kind = _chain_classify(tree, STAGING_MARKER_REL)
    if problem:
        _refuse("STOP AND FLAG: the staging marker at %s is no longer reachable through an "
                "ancestry-clean component chain (%s) immediately before its removal — the "
                "promoted guide tree stands as promoted, the marker was not removed, and no "
                "attempt_failed, produced, or delivery event was appended for it; a human "
                "inspects the tree" % (path, problem))
    if final_kind != "file" or _sha256_file(path) != expected_sha256:
        _refuse("STOP AND FLAG: the staging marker at %s changed immediately before its removal "
                "— the promoted guide tree stands as promoted, the marker was not removed, and "
                "no attempt_failed, produced, or delivery event was appended for it; a human "
                "inspects the tree" % path)
    _make_writable(path)
    os.unlink(path)


def _verify_world(plan_path, approval_path, input_root, *, synthetic_export_evaluation=False,
                  activation_authority_root=None):
    plan = load_plan(plan_path)
    resolved = resolve_plan(plan, input_root,
                            synthetic_export_evaluation=synthetic_export_evaluation,
                            activation_authority_root=activation_authority_root)
    emit = {k: v for k, v in resolved.items() if not str(k).startswith("_")}
    digest = plan_digest(emit)
    approval = load_approval(approval_path)
    if str(approval.get("plan_ref")) != os.path.basename(plan_path):
        _refuse("the approval binds plan_ref %r and this seam was given %r — the live resolved plan "
                "is the one the human approved" % (approval.get("plan_ref"),
                                                   os.path.basename(plan_path)))
    problems = approval_problems(approval, emit, input_root)
    if problems:
        _refuse(problems[0])
    tproblems = _target_problems(approval.get("target_root"), input_root)
    if tproblems:
        _refuse(tproblems[0])
    dproblems = _delivery_problems(emit, input_root)
    if dproblems:
        _refuse(dproblems[0])
    emit["_source_path"] = plan.get("_source_path")
    return (emit, approval, digest, resolved.get("_world"), resolved.get("_profile_record"),
            resolved.get("_print_profile_record"))


def _recognize_prior(target, approval, ledger):
    """Idempotent recognition validates the COMPLETE standing package: the frozen records under
    their own checks, the markdown recomposition, the PDF and render-evidence bindings, the exact
    membership, the receipt-to-ledger relationship, and the governed digest — a damaged package is
    never recognized (corrective mission V01-002)."""
    prior = _last_produced(ledger)
    if prior is None:
        return None
    receipt_path = os.path.join(target, RECEIPT_REL)
    if not os.path.isfile(receipt_path):
        return None
    _assert_link_free(target, "the standing target")
    if _sha256_file(receipt_path) != prior.get("receipt_sha256"):
        return None
    receipt = _load_yaml(receipt_path, "the standing receipt")
    if receipt.get("schema_type") != RECEIPT_SCHEMA or \
            str(receipt.get("kernel_version")) != KERNEL_VERSION:
        return None
    if receipt.get("approval_id") != approval.get("approval_id") or \
            receipt.get("plan_digest") != approval.get("plan_digest"):
        return None
    if _governed_digest(target) != prior.get("governed_digest"):
        return None
    # THE LEDGER IS SUPPLIED WHEREVER IT EXISTS (V01-009), so every present lineage archive must
    # hash to a receipt an EARLIER produced event of this approval actually recorded.
    if pkg_check.validate_path(target, expected_target=approval.get("target_root"), ledger=ledger):
        return None
    if rr_check.validate_package_runtime(target, ledger, approval.get("approval_id"), STATE_DIR,
                                         RECEIPT_REL, EVIDENCE_REL, PDF_NAME, RECEIPTS_DIRNAME):
        return None
    return receipt


def _recognize_complete(target, approval, ledger):
    """Recognition of a COMPLETE prior success: the package verifies AND the approved external
    PDF stands and matches. Returns (receipt, delivery_problem). A package that verifies while its
    delivered PDF is missing is deliberately NOT ordinary idempotent success — the caller settles
    that as its own governed act."""
    receipt = _recognize_prior(target, approval, ledger)
    if receipt is None:
        return None, None
    return receipt, _verify_standing_delivery(target, approval, ledger)


# ---------------------------------------------------------------------------------------------------
# settlement — explain the disk, decide nothing
# ---------------------------------------------------------------------------------------------------

def _cleanup_tx_path(target):
    return os.path.join(target, CLEANUP_TX_REL)


def _predecessor_manifest(previous):
    """The closed, deterministic topology of the complete predecessor: every directory recorded,
    every regular file bound by canonical relative path and SHA-256. The caller has already
    link-classified the whole tree, so every entry reached here is a real directory or a real
    regular file."""
    entries = []
    base = os.path.abspath(previous)
    for dirpath, dirnames, filenames in os.walk(base):
        for name in dirnames:
            rel = os.path.relpath(os.path.join(dirpath, name), base).replace("\\", "/")
            entries.append({"path": rel, "kind": "dir", "sha256": None})
        for name in filenames:
            p = os.path.join(dirpath, name)
            rel = os.path.relpath(p, base).replace("\\", "/")
            entries.append({"path": rel, "kind": "file", "sha256": _sha256_file(p)})
    return sorted(entries, key=lambda e: e["path"])


def _compose_cleanup_tx(approval, target, previous, ledger, rid, plan_digest, revision_of):
    """THE one deterministic complete-world composer for the expected cleanup transaction —
    CREATION and PRE-TERMINAL ADOPTION only (V01-012; scope stated exactly at V01-013).

    Creation and pre-terminal adoption resolve through this function, so those two seams share
    one authority table and every declared field is material: approval and plan identity from the
    live unchanged approval; run and mode from the actual revision attempt; roots from the
    resolved locations; standing_receipt_sha256 from the standing revised package;
    predecessor_receipt_sha256 from `revision_of`; the predecessor's revision_seq and governed
    digest from its own receipt; the era-exact preview from recorded earlier history; the
    manifest recomposed from the complete predecessor; and `meaning` as the ONE canonical
    literal. It VALIDATES before it composes: the predecessor must be the exact recorded
    predecessor, link-free, and a COMPLETE package — an authority is composed over a proven world
    or not at all.

    THAT COMPLETENESS REQUIREMENT IS EXACTLY WHY THIS FUNCTION CANNOT SERVE POST-TERMINAL
    VERIFICATION (V01-013): after an authorized partial cleanup, the predecessor's missing
    members' bytes cannot honestly be recomposed as a complete original tree. The post-terminal
    path therefore re-establishes the standing authority from durable current context through
    `_verify_cleanup_tx_post_terminal`, and no code path recomposes a partial predecessor. The
    V01-012 claim that this composer also performs post-terminal verification overstated the
    mechanism and is corrected of record."""
    _assert_not_link_backed(previous, "the displaced predecessor")
    _assert_link_free(previous, "the displaced predecessor")
    prev_receipt_path = os.path.join(previous, RECEIPT_REL)
    if not os.path.isfile(prev_receipt_path):
        _refuse("STOP AND FLAG: the displaced tree at %s carries no receipt — no cleanup "
                "authority is composed over a tree that cannot name itself" % previous)
    prev_sha = _sha256_file(prev_receipt_path)
    if prev_sha != str(revision_of or ""):
        _refuse("STOP AND FLAG: the displaced tree's receipt hashes to %s.. and this revision "
                "recorded predecessor %s.. — no cleanup authority is composed over a tree that is "
                "not the exact recorded predecessor" % (prev_sha[:12], str(revision_of)[:12]))
    if not any(e.get("event") == "produced" and e.get("receipt_sha256") == prev_sha
               for e in (ledger.get("events") or [])):
        _refuse("STOP AND FLAG: no produced event of this approval ever recorded the displaced "
                "tree's receipt — an unrecorded tree earns no cleanup authority")
    era_pdf = _latest_pdf_before(ledger, rid)
    damaged = _package_is_complete(previous, approval, ledger, expected_pdf_sha256=era_pdf)
    if damaged is not None:
        _refuse("STOP AND FLAG: the displaced predecessor at %s does not validate as a complete "
                "package (%s) — cleanup authority binds a COMPLETE tree or none at all"
                % (previous, damaged))
    prev_receipt = _load_yaml(prev_receipt_path, "the displaced predecessor's receipt")
    return {
        "schema_type": CLEANUP_TX_SCHEMA, "record_version": CLEANUP_TX_VERSION,
        "approval_id": approval.get("approval_id"), "plan_digest": plan_digest,
        "run_id": rid, "mode": "revision",
        "target_root": os.path.abspath(target).replace("\\", "/"),
        "predecessor_root": os.path.abspath(previous).replace("\\", "/"),
        "standing_receipt_sha256": _sha256_file(os.path.join(target, RECEIPT_REL)),
        "predecessor_receipt_sha256": prev_sha,
        "predecessor_revision_seq": prev_receipt.get("revision_seq"),
        "predecessor_governed_digest": prev_receipt.get("governed_digest"),
        "predecessor_pdf_sha256": era_pdf,
        "manifest": _predecessor_manifest(previous),
        "meaning": CLEANUP_TX_MEANING,
    }


def _write_predecessor_cleanup_tx(approval, target, previous, ledger, rid, plan_digest,
                                  revision_of):
    """Create the durable predecessor-cleanup authority through the ONE composer, written with
    intended-bytes identity: the returned digest is precomputed from the serialized record BEFORE
    the write and verified against the standing bytes afterwards (V01-012)."""
    record = _compose_cleanup_tx(approval, target, previous, ledger, rid, plan_digest,
                                 revision_of)
    errs = rr_check.validate_cleanup_transaction(record, approval.get("approval_id"))
    if errs:
        _refuse("the cleanup transaction this kernel just composed does not validate under its "
                "own grammar: %s" % errs[0])
    return _write_exact_record(_cleanup_tx_path(target), record, "the cleanup transaction")


def _ensure_predecessor_cleanup_tx(approval, target, previous, ledger, rid, plan_digest,
                                   revision_of, survey):
    """Settlement's pre-terminal seam, resolved through the ONE composer (V01-012).

    A standing pre-terminal transaction is adopted ONLY if its bytes EQUAL this run's own
    deterministic recomposition — byte equality makes every declared field material at once, so a
    valid-looking same-run record with any altered field (run, roots, digests, revision numbers,
    manifest, meaning, anything) refuses here. A PRE-TERMINAL transaction authorizes nothing:
    the composer has just re-proven the predecessor complete, exact, and fully manifest-matched,
    or it refused with the predecessor untouched."""
    path = _cleanup_tx_path(target)
    tx_stands = os.path.lexists(path)
    try:
        expected = _compose_cleanup_tx(approval, target, previous, ledger, rid, plan_digest,
                                       revision_of)
    except WeeklyInstructorGuideError as e:
        if tx_stands:
            # THE PRE-TERMINAL FRAMING IS PRESERVED (V01-012): the check itself lives in the ONE
            # composer, and this seam only names the standing-but-unterminated authority it
            # governs — a transaction with no terminal authorizes nothing.
            _refuse("STOP AND FLAG: a pre-terminal cleanup transaction stands and the world it "
                    "claims does not re-prove (%s) — a transaction with no terminal authorizes "
                    "nothing; the predecessor remainder is untouched and human-inspected"
                    % str(e))
        raise
    expected_text = _dump_yaml(expected)
    expected_sha = _sha256_bytes(expected_text.encode("utf-8"))
    if tx_stands:
        _assert_not_link_backed(path, "the cleanup transaction")
        if not os.path.isfile(path):
            _refuse("STOP AND FLAG: the cleanup transaction at %s is not a regular file — "
                    "nothing was adopted, removed, or appended; a human inspects it" % path)
        with open(path, "rb") as fh:
            standing = fh.read()
        if standing != expected_text.encode("utf-8"):
            _refuse("STOP AND FLAG: the standing pre-terminal cleanup transaction does not equal "
                    "this run's own deterministic recomposition — a transaction with no terminal "
                    "authorizes nothing, every declared field is material, and the divergence is "
                    "human-inspected; nothing was removed or appended")
        return expected_sha
    errs = rr_check.validate_cleanup_transaction(expected, approval.get("approval_id"))
    if errs:
        _refuse("the cleanup transaction this kernel just composed does not validate under its "
                "own grammar: %s" % errs[0])
    return _write_exact_record(path, expected, "the cleanup transaction")


def _reconcile_predecessor(previous, manifest, allow_missing=True):
    """Prove every STANDING predecessor entry is exactly what the recorded manifest binds.

    Missing members are legitimate exactly when `allow_missing` is true — this attributed cleanup
    already removed them, and their absence must not make the remainder unattributable. An
    unrecorded member, a changed digest, a kind mismatch, a link, or a special (non-regular,
    non-directory) entry is a refusal: the remainder has two possible explanations, and cleanup
    never guesses between them.

    KIND CLOSURE IS EXACT (V01-013). Every standing entry — and the predecessor root itself — is
    classified through the ONE canonical direct-entry classifier before anything else is decided:
    the root must be a direct ordinary directory (a wrong-kind root previously yielded a
    vacuously empty walk and therefore a vacuous pass), each member must carry its exact manifest
    kind, and a special entry is NEVER opened or hashed — only a proven ordinary regular file
    reaches the digest comparison."""
    recorded = {e.get("path"): e for e in manifest if isinstance(e, dict)}
    problems = []
    base = os.path.abspath(previous)
    if not os.path.lexists(base):
        return problems
    _assert_not_link_backed(base, "the displaced predecessor")
    root_kind = _classify_direct_entry(base)
    if root_kind != "dir":
        problems.append("the predecessor root at %s is %s, not the ordinary directory the "
                        "cleanup manifest binds — nothing under a wrong-kind root is enumerated, "
                        "opened, or hashed" % (base, root_kind))
        return problems
    for dirpath, dirnames, filenames in os.walk(base):
        # DIRECTORIES FIRST, WITH ANCESTRY-CLOSED PRUNING (V01-014): a link-, special-,
        # unrecorded-, or wrong-kind directory is recorded as a problem and PRUNED from the
        # active walk BEFORE descent — nothing below it is ever enumerated, opened, or hashed.
        # An absent directory is pruned silently: missing members are the subset question.
        for name in list(dirnames):
            p = os.path.join(dirpath, name)
            rel = os.path.relpath(p, base).replace("\\", "/")
            kind = _classify_direct_entry(p)
            problem = None
            if kind == "link":
                problem = "the predecessor member %s is link-backed" % rel
            elif kind == "special":
                problem = ("the predecessor member %s is a special (non-regular, "
                           "non-directory) entry — never opened or hashed" % rel)
            elif kind == "absent":
                dirnames.remove(name)
                continue
            else:
                entry = recorded.get(rel)
                if entry is None:
                    problem = ("the predecessor member %s is not in the recorded cleanup "
                               "manifest — an unrecorded member makes the remainder "
                               "unattributable" % rel)
                elif kind == "dir" and entry.get("kind") != "dir":
                    problem = ("the predecessor member %s is a directory and the manifest "
                               "recorded a file" % rel)
                elif kind == "file":
                    # scandir called it a directory and the classifier now proves a file — a
                    # racing replacement; judged against the manifest like any standing entry.
                    problem = ("the predecessor member %s is a file and the manifest recorded "
                               "a directory" % rel) if entry.get("kind") == "dir" else None
            if problem is not None:
                problems.append(problem)
                dirnames.remove(name)
        for name in filenames:
            p = os.path.join(dirpath, name)
            rel = os.path.relpath(p, base).replace("\\", "/")
            kind = _classify_direct_entry(p)
            if kind == "link":
                problems.append("the predecessor member %s is link-backed" % rel)
                continue
            if kind == "special":
                problems.append("the predecessor member %s is a special (non-regular, "
                                "non-directory) entry — never opened or hashed" % rel)
                continue
            if kind == "absent":
                continue     # vanished between enumeration and classification; missing members
                             # are the subset question, answered below where allow_missing is off
            entry = recorded.get(rel)
            if entry is None:
                problems.append("the predecessor member %s is not in the recorded cleanup "
                                "manifest — an unrecorded member makes the remainder "
                                "unattributable" % rel)
                continue
            if kind == "dir":
                if entry.get("kind") != "dir":
                    problems.append("the predecessor member %s is a directory and the manifest "
                                    "recorded a file" % rel)
            else:
                # `kind` is exactly "file" here: a PROVEN direct ordinary regular file.
                if entry.get("kind") != "file":
                    problems.append("the predecessor member %s is a file and the manifest "
                                    "recorded a directory" % rel)
                elif _sha256_file(p) != entry.get("sha256"):
                    problems.append("the predecessor member %s does not hash to the digest the "
                                    "cleanup manifest bound — changed bytes are never deleted on "
                                    "a stale authority" % rel)
    if not allow_missing:
        for rel, entry in sorted(recorded.items()):
            p = os.path.join(base, *rel.split("/"))
            if not os.path.lexists(p):
                problems.append("the manifest member %s is missing although no terminal has "
                                "authorized any deletion yet" % rel)
    return problems


def _verify_cleanup_tx_post_terminal(approval, target, previous, ledger, terminal, refuse,
                                     at_boundary=False):
    """THE canonical POST-TERMINAL cleanup-transaction verifier (V01-013).

    Used at initial post-terminal settlement AND again after every mutation hook, immediately
    before the first predecessor mutation. It never recomposes the world: after an authorized
    partial cleanup a predecessor cannot honestly be recomposed as a complete original tree, so
    nothing here manufactures missing members' bytes or calls the complete-world composer — that
    composer serves creation and PRE-terminal adoption only. Every obligation is re-established
    from durable CURRENT context instead:

    - the standing transaction bytes equal the exact digest the terminal bound;
    - the record satisfies its grammar and carries the ONE canonical meaning literal;
    - approval and plan identity agree with the live unchanged approval;
    - the transaction names this terminal's run and the revision mode;
    - the target and predecessor roots are exactly this world's;
    - the standing revised receipt agrees with the transaction AND with its terminal;
    - the predecessor receipt digest is the terminal's `revision_of`;
    - the predecessor's revision sequence and governed digest rederive from the exact earlier
      recorded history (the produced event that recorded that receipt before this run);
    - the preview binding is the era-exact one the history recorded before this run; and
    - the manifest is valid and closed, and the standing remainder reconciles as an exact
      byte-identical SUBSET of it.

    The manifest is the frozen terminal-bound original topology; missing members may mean prior
    authorized cleanup, and their bytes are never manufactured or claimed recomposed. Any
    contextual disagreement refuses through `refuse` BEFORE any predecessor byte is touched.
    Returns the verified transaction record."""
    aid = approval.get("approval_id")
    rid = str(terminal.get("run_id"))
    path = _cleanup_tx_path(target)
    where = " at the destructive boundary" if at_boundary else ""
    # ANCESTRY-CLOSED AUTHORITY CARRIERS (V01-014): re-established here — and therefore
    # re-established AFTER every mutation hook, because this verifier runs again at the
    # destructive boundary — through the standing V01-007 root-ancestry gate and the ONE
    # canonical chain classification: the target root's own upward ancestry, the cleanup
    # transaction's and the standing receipt's complete root-to-member component chains, and
    # (before any reconciliation) the predecessor root's upward ancestry. A link/reparse-backed
    # carrier refuses BEFORE any of these records is read or hashed and before any predecessor
    # byte is touched, with the terminal and the standing transaction untouched.
    _assert_root_not_link_backed(target, "the revised target package")
    problem, _chain_kind = _chain_classify(target, CLEANUP_TX_REL)
    if problem:
        refuse("the cleanup transaction is not reachable through an ancestry-clean component "
               "chain%s (%s)" % (where, problem))
    problem, _chain_kind = _chain_classify(target, RECEIPT_REL)
    if problem:
        refuse("the standing receipt is not reachable through an ancestry-clean component "
               "chain%s (%s)" % (where, problem))
    if os.path.lexists(previous):
        _assert_root_not_link_backed(previous, "the displaced predecessor")
    if not os.path.lexists(path):
        refuse("the cleanup transaction vanished before the destructive boundary" if at_boundary
               else "the terminal owes predecessor cleanup whose durable authority is missing")
    _assert_not_link_backed(path, "the cleanup transaction")
    if not os.path.isfile(path):
        refuse(("the cleanup transaction standing at the destructive boundary is not the exact "
                "record this terminal bound") if at_boundary else
               ("the entry standing at the cleanup transaction path is not a regular file"))
    standing_sha = _sha256_file(path)
    if standing_sha != terminal.get("cleanup_transaction_sha256"):
        refuse(("the cleanup transaction standing at the destructive boundary is not the exact "
                "record this terminal bound") if at_boundary else
               ("the standing cleanup transaction hashes to %s.. and the terminal binds %s.. — "
                "the authority is not the one this terminal owes"
                % (standing_sha[:12], str(terminal.get("cleanup_transaction_sha256"))[:12])))
    tx = _load_yaml(path, "the cleanup transaction")
    errs = rr_check.validate_cleanup_transaction(tx, aid)
    if errs:
        refuse("the cleanup transaction does not validate%s (%s)" % (where, errs[0]))
    if tx.get("meaning") != CLEANUP_TX_MEANING:
        refuse("the cleanup transaction%s does not carry the ONE canonical meaning literal"
               % where)
    if tx.get("plan_digest") != approval.get("plan_digest"):
        refuse("the cleanup transaction%s binds a different plan identity than the live "
               "approval" % where)
    if str(tx.get("run_id")) != rid:
        refuse("the cleanup transaction names run %r and the standing terminal is run %r"
               % (tx.get("run_id"), rid))
    if tx.get("mode") != "revision" or terminal.get("mode") != "revision":
        refuse("the cleanup transaction%s stands beneath a terminal that is not a revision"
               % where)
    if rr_check._normcase_path(tx.get("target_root")) != rr_check._normcase_path(target) or \
            rr_check._normcase_path(tx.get("predecessor_root")) != \
            rr_check._normcase_path(previous):
        refuse("the cleanup transaction names roots this world does not carry")
    receipt_path = os.path.join(target, RECEIPT_REL)
    if not os.path.isfile(receipt_path):
        refuse("no receipt stands in the revised target%s" % where)
    standing_receipt = _sha256_file(receipt_path)
    if standing_receipt != tx.get("standing_receipt_sha256") or \
            standing_receipt != terminal.get("receipt_sha256"):
        refuse("the standing revised receipt hashes to %s.., the transaction binds %s.., and "
               "the terminal binds %s.. — the standing revised receipt does not agree with the "
               "authority and its terminal"
               % (standing_receipt[:12], str(tx.get("standing_receipt_sha256"))[:12],
                  str(terminal.get("receipt_sha256"))[:12]))
    if tx.get("predecessor_receipt_sha256") != str(terminal.get("revision_of") or ""):
        refuse("the cleanup transaction binds predecessor %s.. and the revision terminal "
               "recorded %s.."
               % (str(tx.get("predecessor_receipt_sha256"))[:12],
                  str(terminal.get("revision_of"))[:12]))
    prior = None
    for e in ledger.get("events") or []:
        if str(e.get("run_id")) == rid:
            break
        if e.get("event") == "produced" and \
                e.get("receipt_sha256") == tx.get("predecessor_receipt_sha256"):
            prior = e
    if prior is None:
        refuse("no earlier produced event of this approval recorded the predecessor receipt "
               "this transaction binds — the exact earlier recorded history does not explain it")
    if tx.get("predecessor_revision_seq") != prior.get("revision_seq") or \
            tx.get("predecessor_governed_digest") != prior.get("governed_digest"):
        refuse("the cleanup transaction's predecessor revision sequence and governed digest do "
               "not rederive from the exact earlier recorded history")
    if tx.get("predecessor_pdf_sha256") != _latest_pdf_before(ledger, rid):
        refuse("the cleanup transaction's predecessor preview binding is not the era-exact one "
               "the recorded earlier history carries")
    if os.path.lexists(previous):
        problems = _reconcile_predecessor(previous, tx.get("manifest") or [])
        if problems:
            refuse(("the predecessor remainder does not reconcile at the destructive boundary "
                    "(%s) — no predecessor byte was touched" % problems[0]) if at_boundary else
                   ("the standing predecessor remainder does not reconcile against its recorded "
                    "cleanup manifest (%s) — nothing further is deleted" % problems[0]))
    return tx


def _execute_predecessor_cleanup(previous, manifest):
    """Delete exactly the recorded manifest subset, fail-closed: per-file digest recheck
    immediately before each unlink, the predecessor's receipt last among files, directories by
    NON-RECURSIVE rmdir bottom-up, obstruction and survivors reported as honest PARTIAL CLEANUP,
    and the root verified absent. The durable authority (the external cleanup transaction)
    outlives every byte deleted here."""
    base = os.path.abspath(previous)
    removed = [0]
    survivors = []
    receipt_rel = RECEIPT_REL.replace("\\", "/")
    ordinary = sorted((e for e in manifest
                       if e.get("kind") == "file" and e.get("path") != receipt_rel),
                      key=lambda e: e.get("path"))
    receipt_entries = [e for e in manifest
                       if e.get("kind") == "file" and e.get("path") == receipt_rel]
    # THE IDENTITY EVIDENCE FALLS LAST: the predecessor's receipt is deleted only after every
    # other removable member actually fell — a survivor anywhere defers it, so a partial state
    # always keeps both the external transaction AND the internal receipt.
    files = ordinary
    for entry in files:
        p = os.path.join(base, *entry["path"].split("/"))
        # THE COMPLETE ROOT-TO-MEMBER COMPONENT CHAIN IS RECLASSIFIED IMMEDIATELY BEFORE EVERY
        # DESTRUCTIVE OPERATION (V01-013 direct kind; ancestry-closed at V01-014): a component
        # that became link/reparse-backed or wrong-kind stops deletion HERE — prior removals are
        # reported honestly, the durable cleanup authority stands outside this tree, and nothing
        # at or below the reported component is opened, hashed, chmodded, or unlinked.
        problem, kind = _chain_classify(base, entry["path"])
        if problem is not None:
            _refuse("STOP AND FLAG: the predecessor member %s is no longer reachable through an "
                    "ancestry-clean component chain (%s) — the world changed after "
                    "reconciliation, so nothing further is deleted; %d entr%s already removed "
                    "under this authority, the durable cleanup authority still stands, and a "
                    "human inspects the remainder"
                    % (entry["path"], problem, removed[0],
                       "y was" if removed[0] == 1 else "ies were"))
        if kind == "absent":
            continue                      # already removed by this attributed cleanup
        if _obstructed(p):
            survivors.append("%s (obstructed by the validator's controlled test seam)" % p)
            continue
        # RECLASSIFIED IMMEDIATELY BEFORE EVERY DESTRUCTIVE OPERATION (V01-013): a link-backed,
        # special, or wrong-kind entry is never chmodded, hashed, or unlinked — and because the
        # world has provably changed since reconciliation, deletion STOPS HERE rather than
        # continuing over unrelated entries; the prior removals are reported exactly.
        if kind != "file":
            _refuse("STOP AND FLAG: the predecessor member %s is now %s, not the direct "
                    "ordinary file the cleanup manifest bound — the world changed after "
                    "reconciliation, so nothing further is deleted; %d entr%s already removed "
                    "under this authority, and a human inspects the remainder"
                    % (entry["path"], kind, removed[0],
                       "y was" if removed[0] == 1 else "ies were"))
        standing = _sha256_file(p)
        if standing != entry.get("sha256"):
            _refuse("STOP AND FLAG: the predecessor member %s hashes to %s.. and the cleanup "
                    "manifest bound %s.. — it changed between reconciliation and removal, so "
                    "nothing further is deleted; %d entr%s already removed under this authority, "
                    "and a human inspects the remainder"
                    % (entry["path"], standing[:12], str(entry.get("sha256"))[:12], removed[0],
                       "y was" if removed[0] == 1 else "ies were"))
        try:
            _make_writable(p)
            os.unlink(p)
            removed[0] += 1
        except OSError as e:
            survivors.append("%s (%s)" % (p, e))
    if not survivors:
        for entry in receipt_entries:
            p = os.path.join(base, *entry["path"].split("/"))
            # THE RECEIPT'S COMPLETE COMPONENT CHAIN, reclassified immediately before its own
            # hash and unlink (V01-014) — the identity evidence is never reached through a
            # link/reparse-backed or wrong-kind component.
            problem, kind = _chain_classify(base, entry["path"])
            if problem is not None:
                _refuse("STOP AND FLAG: the predecessor's receipt at %s is no longer reachable "
                        "through an ancestry-clean component chain (%s) — nothing further is "
                        "deleted; %d entr%s already removed under this authority, the durable "
                        "cleanup authority still stands, and a human inspects the remainder"
                        % (p, problem, removed[0],
                           "y was" if removed[0] == 1 else "ies were"))
            if kind == "absent":
                continue
            if _obstructed(p):
                survivors.append("%s (obstructed by the validator's controlled test seam)" % p)
                continue
            # THE RECEIPT IS CLASSIFIED BEFORE IT IS HASHED OR DELETED (V01-012; through the
            # canonical direct-entry classifier at V01-013).
            if kind != "file":
                _refuse("STOP AND FLAG: the predecessor's receipt at %s is not a regular "
                        "non-link file (it is now %s) — it is never hashed or deleted in that "
                        "state; %d entr%s already removed under this authority, and a human "
                        "inspects the remainder"
                        % (p, kind, removed[0], "y was" if removed[0] == 1 else "ies were"))
            standing = _sha256_file(p)
            if standing != entry.get("sha256"):
                _refuse("STOP AND FLAG: the predecessor's receipt hashes to %s.. and the cleanup "
                        "manifest bound %s.. — it changed between reconciliation and removal, so "
                        "it is never removed; a human inspects it"
                        % (standing[:12], str(entry.get("sha256"))[:12]))
            try:
                _make_writable(p)
                os.unlink(p)
                removed[0] += 1
            except OSError as e:
                survivors.append("%s (%s)" % (p, e))
    dirs = sorted((e["path"] for e in manifest if e.get("kind") == "dir"),
                  key=lambda r: -len(r.split("/")))
    for rel in dirs:
        p = os.path.join(base, *rel.split("/"))
        # EVERY DIRECTORY'S COMPLETE COMPONENT CHAIN, reclassified immediately before its own
        # chmod/rmdir (V01-014).
        problem, kind = _chain_classify(base, rel)
        if problem is not None:
            _refuse("STOP AND FLAG: the predecessor member %s is no longer reachable through an "
                    "ancestry-clean component chain (%s) — the world changed after "
                    "reconciliation, so nothing further is deleted; %d entr%s already removed "
                    "under this authority, the durable cleanup authority still stands, and a "
                    "human inspects the remainder"
                    % (rel, problem, removed[0], "y was" if removed[0] == 1 else "ies were"))
        if kind == "absent":
            continue
        # CLASSIFIED IMMEDIATELY BEFORE chmod/rmdir (V01-012; exact directory kind through the
        # canonical classifier at V01-013): a link-backed, special, or wrong-kind entry is never
        # followed, chmodded, or removed — and because the world has provably changed since
        # reconciliation, deletion STOPS HERE rather than continuing over unrelated entries.
        if kind != "dir":
            _refuse("STOP AND FLAG: the predecessor member %s is now %s, not the direct "
                    "ordinary directory the cleanup manifest bound — the world changed after "
                    "reconciliation, so nothing further is deleted; %d entr%s already removed "
                    "under this authority, and a human inspects the remainder"
                    % (rel, kind, removed[0], "y was" if removed[0] == 1 else "ies were"))
        try:
            if _obstructed(p):
                raise OSError("obstructed by the validator's controlled test seam")
            _make_writable(p)
            os.rmdir(p)
            removed[0] += 1
        except OSError as e:
            survivors.append("%s (%s)" % (p, e))
    if not survivors and os.path.lexists(base):
        # THE ROOT ITSELF, through the one canonical chain classification (V01-014): a
        # link/reparse-backed root refuses before chmod/rmdir with the reason named.
        problem, root_kind = _chain_classify(base)
        if problem is not None:
            _refuse("STOP AND FLAG: the predecessor root at %s is no longer ancestry-clean "
                    "(%s) — nothing further is chmodded or removed; %d entr%s already removed "
                    "under this authority, the durable cleanup authority still stands, and a "
                    "human inspects the remainder"
                    % (base, problem, removed[0],
                       "y was" if removed[0] == 1 else "ies were"))
        # THE ROOT'S EXACT KIND IS REQUIRED BEFORE chmod/rmdir (V01-013): a root that is no
        # longer a direct ordinary directory is never chmodded or removed.
        if root_kind not in ("dir", "absent"):
            _refuse("STOP AND FLAG: the predecessor root at %s is now %s, not the direct "
                    "ordinary directory this cleanup was authorized over — nothing further is "
                    "chmodded or removed; %d entr%s already removed under this authority, and a "
                    "human inspects the remainder"
                    % (base, root_kind, removed[0],
                       "y was" if removed[0] == 1 else "ies were"))
        if root_kind == "dir":
            try:
                if _obstructed(base):
                    raise OSError("obstructed by the validator's controlled test seam")
                _make_writable(base)
                os.rmdir(base)
            except OSError as e:
                survivors.append("%s (%s)" % (base, e))
    if survivors or os.path.lexists(base):
        _refuse("STOP AND FLAG: PARTIAL CLEANUP — the displaced predecessor at %s did not fully "
                "remove under its cleanup transaction: %d entr%s removed and %d path(s) "
                "survive%s. The durable cleanup authority still stands OUTSIDE this tree, so "
                "re-entry finishes this exact attributed cleanup once the obstruction clears; "
                "nothing here is a zero-mutation claim"
                % (base, removed[0], "y was" if removed[0] == 1 else "ies were",
                   len(survivors) or 1,
                   (", first: %s" % survivors[0]) if survivors else " (the root remains)"))


def _latest_pdf_before(ledger, run_id):
    """The preview binding this approval had recorded BEFORE `run_id` — the last pdf_sha256 named
    by a produced or rerendered event of an earlier run.

    A displaced predecessor's preview is NOT necessarily its own receipt's pdf_sha256: a rerender
    between that production and the revision legitimately replaced the preview while the receipt
    kept naming the original. The era-exact binding is what the history recorded immediately before
    the revision that displaced it."""
    latest = None
    for e in ledger.get("events") or []:
        if str(e.get("run_id")) == str(run_id):
            break
        if e.get("event") in ("produced", "rerendered") and e.get("pdf_sha256"):
            latest = e.get("pdf_sha256")
    return latest


def _package_is_complete(target, approval, ledger, expected_pdf_sha256=_UNSET, admit=None):
    """A settlement-grade package check: the COMPLETE tree under its own independent check, the
    receipt bound to this approval and plan, the governed inputs hashing to the receipt's binding,
    and — because settlement then DELIVERS these bytes — the standing preview hashing to the
    receipt's own pdf_sha256.

    THE ADMISSION MAPPING IS THE ONLY WIDENING (V01-009). A `marker_owned` flag used to switch the
    package checker into its staging posture in parallel with the explicit mapping, so two
    mechanisms tolerated the same marker and only one of them bound its bytes. The caller now names
    the marker in `admit` with the survey's integrity snapshot, and the staging posture is reserved
    for validating a NEWLY ASSEMBLED staging tree, which is a different question.

    HONEST SCOPE: this does NOT call rr_check.validate_package_runtime, and cannot on a freshly
    promoted tree — that verifier requires a `produced` event which, by definition, does not exist
    yet for the attempt being settled. Cross-verification against the history is what
    `_recognize_prior` performs once a terminal stands."""
    receipt_path = os.path.join(target, RECEIPT_REL)
    if not os.path.isfile(receipt_path):
        return "no receipt stands in the target"
    receipt = _load_yaml(receipt_path, "the standing receipt")
    if receipt.get("schema_type") != RECEIPT_SCHEMA or \
            str(receipt.get("kernel_version")) != KERNEL_VERSION:
        return "the standing receipt is not this kernel's shape"
    if receipt.get("approval_id") != approval.get("approval_id") or \
            receipt.get("plan_digest") != approval.get("plan_digest"):
        return "the standing receipt does not bind this approval and plan"
    try:
        governed = _governed_digest(target)
    except WeeklyInstructorGuideError as e:
        return str(e)
    if governed != receipt.get("governed_digest"):
        return "the governed inputs do not hash to the receipt's binding"
    pdf_path = os.path.join(target, PDF_NAME)
    if not os.path.isfile(pdf_path):
        return "the package carries no preview PDF"
    # WHICH preview binding applies is the caller's knowledge: a FRESH tree must match its own
    # receipt (settlement is about to deliver those bytes), while a DISPLACED PREDECESSOR must match
    # the era-exact binding the history recorded before the revision that displaced it — a rerender
    # in between legitimately replaced the preview without changing the receipt.
    want_pdf = receipt.get("pdf_sha256") if expected_pdf_sha256 is _UNSET else expected_pdf_sha256
    if want_pdf is None or _sha256_file(pdf_path) != want_pdf:
        return ("the standing preview does not hash to the binding this tree's own history "
                "records — settlement delivers or removes these bytes, so their identity is "
                "proven first")
    # `admit` IS THE EXPLICIT SETTLEMENT ADMISSION SET (V01-008), replacing the `settling=True`
    # blanket that used to widen this check for whatever transient happened to be standing. The
    # package checker stays the single authority for exact membership and canonical-record
    # validation; the caller supplies only the closed list of objects it has already corroborated,
    # each bound to the digest the record that explains it carries.
    problems = pkg_check.validate_path(target, expected_target=approval.get("target_root"),
                                       admit=admit, ledger=ledger)
    if problems:
        return "the package does not validate (%s)" % problems[0]
    return None


# ---------------------------------------------------------------------------------------------------
# the full-state survey — read the whole world before touching any of it
# ---------------------------------------------------------------------------------------------------

def _assert_root_not_link_backed(path, what):
    """Classify a root and every component of its path with the canonical link/junction/reparse
    detector BEFORE anything inside it is stat-ed, opened, hashed, or walked (V01-007).

    A link-backed target or staging tree must refuse before an outside byte is read, and the only
    way to guarantee that is to classify first and touch second."""
    path = os.path.abspath(path)
    parts = []
    head = path
    while True:
        head, tail = os.path.split(head)
        if not tail:
            parts.append(head)
            break
        parts.append(os.path.join(head, tail))
    for component in reversed(parts):
        try:
            if _is_link_like(component):
                _refuse("STOP AND FLAG: %s traverses %r, which is a link, junction, or reparse "
                        "point — it is never followed, opened, hashed, or walked, and nothing "
                        "inside it was read" % (what, component))
        except OSError:
            return


def _full_state_survey(approval, target, ledger, plan_digest=None):
    """Classify the COMPLETE state, reading only. Nothing here writes, moves, or removes anything.

    Independent review found settlement mutating before it had explained: the promoted staging
    marker was unlinked before the package was validated and before the destination was surveyed,
    so two refusals that assert `nothing was written, removed, moved, or appended` were untrue when
    they fired. The repair is structural — every fact settlement needs is gathered HERE, in one
    read-only pass, and only a state with exactly one supported explanation is allowed to mutate.

    A malformed or foreign transaction record still STOPs AND FLAGs from inside this survey: that
    is a refusal reached with the world untouched, which is the point."""
    aid = approval.get("approval_id")
    staging = _staging_path(target)
    previous = _previous_path(target)
    # LINK BEFORE READ. Every root this survey is about to stat, open, hash, or walk is classified
    # first, so a link-backed tree refuses before an outside byte is touched.
    for root, what in ((target, "the target package"), (staging, "the staging sibling"),
                       (previous, "the displaced predecessor")):
        if os.path.lexists(root):
            _assert_root_not_link_backed(root, what)
    destination_path = os.path.abspath(str(approval.get("delivery_pdf_target") or ""))
    if destination_path and os.path.lexists(os.path.dirname(destination_path)):
        _assert_root_not_link_backed(os.path.dirname(destination_path),
                                     "the clean-PDF delivery surface")
    marker_state, marker = _marker_state(target, approval)
    marker_owned = (marker_state == "owned")
    # THE STAGING SIBLING IS CLASSIFIED TOO, before target recognition or any cleanup mutation.
    # It was a bare `staging_exists` boolean the finisher never referenced at all.
    if not os.path.exists(staging):
        staging_state = "absent"
    elif not os.path.isdir(staging):
        staging_state = "unaccounted"
    else:
        staging_state, _ = _marker_state(staging, approval)
        if staging_state == "absent":
            staging_state = "unaccounted"   # a directory standing there carrying no marker at all
    receipt_path = os.path.join(target, RECEIPT_REL)
    receipt = _load_yaml(receipt_path, "the standing receipt") \
        if os.path.isfile(receipt_path) else None
    render_tx_path = os.path.join(target, RENDER_TX_REL)
    render_tx = None
    if os.path.isfile(render_tx_path):
        render_tx = _load_yaml(render_tx_path, "the render transaction marker")
        errs = rr_check.validate_transaction(render_tx, aid)
        if errs:
            _refuse("STOP AND FLAG: the render transaction marker at %s does not validate (%s) — "
                    "corrupted recovery evidence is reported and left byte-for-byte intact; "
                    "nothing was written, removed, moved, or appended" % (render_tx_path, errs[0]))
    cleanup_tx_path = _cleanup_tx_path(target)
    cleanup_tx = None
    if os.path.isfile(cleanup_tx_path):
        # A MALFORMED OR FOREIGN CLEANUP AUTHORITY REFUSES FROM THE SURVEY, world untouched
        # (V01-011) — exactly as the render bracket does.
        cleanup_tx = _load_yaml(cleanup_tx_path, "the cleanup transaction")
        errs = rr_check.validate_cleanup_transaction(cleanup_tx, aid)
        if errs:
            _refuse("STOP AND FLAG: the cleanup transaction at %s does not validate (%s) — "
                    "corrupted or foreign cleanup authority is reported and left byte-for-byte "
                    "intact; nothing was written, removed, moved, or appended"
                    % (cleanup_tx_path, errs[0]))
    marker_path = os.path.join(target, STAGING_MARKER_REL)
    survey = {
        "target": target,
        "target_exists": os.path.exists(target),
        "target_is_dir": os.path.isdir(target),
        "receipt_path": receipt_path,
        "receipt": receipt,
        "receipt_sha256": _sha256_file(receipt_path) if os.path.isfile(receipt_path) else None,
        "marker": marker,
        "marker_state": marker_state,
        "marker_owned": marker_owned,
        # SURVEY-TIME INTEGRITY SNAPSHOTS (V01-009). These are not authority and are not presented
        # as such: no external record authors the marker's or the bracket's bytes. What a snapshot
        # proves is CONTINUITY — that the object removed at the end of this pass is byte-for-byte
        # the object validated at the start of it — which is exactly the gap a self-measured digest
        # left open.
        "marker_sha256": _sha256_file(marker_path) if os.path.isfile(marker_path) else None,
        "render_tx_sha256": (_sha256_file(render_tx_path)
                             if os.path.isfile(render_tx_path) else None),
        "cleanup_tx": cleanup_tx,
        "cleanup_tx_sha256": (_sha256_file(cleanup_tx_path)
                              if os.path.isfile(cleanup_tx_path) else None),
        "delivery_tx_sha256": (_sha256_file(_delivery_tx_path(target))
                               if os.path.isfile(_delivery_tx_path(target)) else None),
        "staging_state": staging_state,
        "delivery_tx": _read_delivery_tx(target, approval, ledger, "survey",
                                         plan_digest=plan_digest),
        "render_tx": render_tx,
        "render_transients": tuple(rel for rel in RENDER_TRANSIENT_RELS
                                   if os.path.isfile(os.path.join(target, rel))),
        "staging": staging,
        "staging_exists": os.path.lexists(staging),
        "previous_tree": previous,
        "previous_tree_exists": os.path.lexists(previous),
        "write_temps": tuple(_stranded_write_temps(target)),
        "dangling": _dangling_attempt(ledger),
        "last_terminal": _last_terminal(ledger),
        "last_produced": _last_produced(ledger),
        "latest_pdf_binding": _latest_pdf_binding(ledger),
        "recorded_delivery": rr_check.latest_delivery_binding(ledger),
    }
    survey["package_identity"] = _package_identity(target) if survey["target_is_dir"] else {}
    survey["fresh"] = (survey["last_produced"] is None
                       or survey["receipt_sha256"] != survey["last_produced"].get("receipt_sha256"))
    # Surveyed LAST because it is the widest read: it also refuses on a link-backed destination, an
    # internal stray beside it, or a stranded partial delivery — all before any mutation.
    survey["destination"] = _destination_survey(target, approval, ledger,
                                                tx=survey["delivery_tx"])
    return survey


def _settlement_admission(target, survey, terminal, render_tx):
    """The EXACT residue a standing terminal admits INSIDE its own package while its cleanup is
    still owed — named one object at a time, and bound to the digest the record that explains it
    carries (V01-008).

    This is deliberately not a mode flag. `settling=True` widened the package check for whatever
    transient happened to be standing; this returns a CLOSED mapping built only from facts the
    corroboration above has already established, so a transient nothing explains is simply absent
    from it and reaches the package check as unaccounted.

    EVERY ADMITTED MEMBER IS DIGEST-BOUND (V01-009); none carries a null any more. Two kinds of
    digest are distinguished rather than blurred. An AUTHORITY digest comes from a record written
    by another act — the terminal's `delivery_transaction_sha256` and `render_transaction_sha256`,
    the render transaction's `displaced_pdf_sha256`. An INTEGRITY SNAPSHOT is taken by this pass's
    own read-only survey, for the staging marker, whose bytes no external record authors. A
    snapshot does not pretend to be provenance: it proves the object deleted at the end of this
    pass is byte-for-byte the object validated at the start of it, and nothing more. What is never
    done again is deriving an expected digest by hashing the same current object at cleanup-plan
    construction."""
    admit = {}
    if survey["delivery_tx"] is not None:
        # AUTHORITY: the terminal names the exact bracket bytes, which is what keeps the bracket's
        # identity provable after the destination it wrote has already been replaced.
        admit[_posix(DELIVERY_TX_REL)] = terminal.get("delivery_transaction_sha256")
    if survey["cleanup_tx"] is not None and terminal.get("event") == "produced" and \
            terminal.get("mode") == "revision":
        # AUTHORITY (V01-011): the revision terminal binds the exact bytes of the cleanup
        # transaction it owes — admitted under that digest and no other.
        admit[_posix(CLEANUP_TX_REL)] = terminal.get("cleanup_transaction_sha256")
    if terminal.get("event") == "rerendered" and isinstance(render_tx, dict):
        if os.path.isfile(os.path.join(target, RENDER_TX_REL)):
            # AUTHORITY, since V01-009: the rerendered terminal binds its own bracket exactly as a
            # delivery-bearing terminal has bound its delivery bracket since V01-007.
            admit[_posix(RENDER_TX_REL)] = terminal.get("render_transaction_sha256")
        if os.path.isfile(os.path.join(target, PREVIOUS_PREVIEW_REL)):
            admit[_posix(PREVIOUS_PREVIEW_REL)] = render_tx.get("displaced_pdf_sha256")
    # A STAGED PREVIEW OR STAGED EVIDENCE IS NEVER ADMITTED, in any state. The swap consumes both
    # before the rerender terminal is appended, so one standing beneath a terminal has no
    # explanation at all and must reach the package check as an unaccounted transient.
    if survey["marker_owned"]:
        # INTEGRITY SNAPSHOT, honestly labelled.
        admit[_posix(STAGING_MARKER_REL)] = survey["marker_sha256"]
    return admit


def _owned_cleanup_residue(survey):
    """What owned, post-terminal cleanup remains — or None when the world is closed.

    Returns the residue classes standing beside a run that ALREADY carries its terminal. This is
    the state the kernel previously could not name: `_dangling_attempt` sees a settled run, while
    ordinary package validation refuses the leftover transient, so the valid world became
    unrecoverable through every seam."""
    terminal = survey["last_terminal"]
    if terminal is None or terminal.get("event") == "attempt_failed":
        return None
    residue = []
    if survey["delivery_tx"] is not None:
        residue.append("delivery_bracket")
    if survey["render_transients"]:
        residue.append("render_transients")
    if survey["previous_tree_exists"]:
        residue.append("displaced_predecessor")
    if survey["cleanup_tx"] is not None:
        residue.append("cleanup_transaction")   # cleared only after its predecessor is absent
    if survey["write_temps"]:
        residue.append("write_temporaries")   # named so the finisher REFUSES it, never removes it
    if survey["marker_owned"]:
        residue.append("staging_marker")
    # THE STAGING SIBLING AND THE FOREIGN TARGET MARKER ARE RESIDUE CLASSES TOO (V01-008). The
    # survey classified both and this function omitted both, so a world whose ONLY anomaly was a
    # staging sibling — or a foreign or malformed marker on the promoted tree — produced an EMPTY
    # residue tuple, and the finisher's `nothing to do` early return meant checks (5) and (6),
    # which exist precisely to refuse those states, were never reached. The finisher may answer
    # `nothing to do` only after every state class it is able to refuse has been classified clean.
    if survey["staging_state"] != "absent":
        residue.append("staging_sibling")          # named so the finisher REFUSES it, never removes
    if survey["marker_state"] in ("foreign", "malformed"):
        residue.append("foreign_target_marker")    # likewise
    return tuple(residue) or None


def _finish_owned_cleanup(approval, target, ledger, survey, fail_point=None,
                          plan_digest=None):
    """Finish an OWNED post-terminal cleanup, removing only the exact records the standing terminal
    corroborates — and appending NOTHING, because the terminal already stands.

    Every removal is gated on the terminal itself: the bracket must name this run, this mode, and
    the exact delivered digest the terminal binds; the render transaction must name this run and
    the exact preview and evidence digests the terminal binds; the displaced predecessor must be
    the exact tree the revision terminal names and one an earlier terminal recorded. Anything else
    — a `delivering` bracket beneath a terminal, a wrong run, a wrong mode, a wrong digest, a wrong
    destination, or a transient nothing explains — is AMBIGUOUS and STOPs AND FLAGs with zero
    mutation, because a state with two explanations may not be repaired by guessing between them.

    AND THE PACKAGE ITSELF (V01-008). Corroborating each leftover said nothing about the tree the
    leftovers stand in, so check (8) proves the COMPLETE standing package — exact membership in
    both directions, every canonical record under its own check, the markdown and HTML
    recompositions, and the PDF, receipt, render-evidence and governed bindings — before the first
    mutation. The only members temporarily admitted are the ones this terminal positively
    supports, each named and digest-bound by `_settlement_admission`.

    `nothing to do` IS ALSO A CONCLUSION, and it is reached only after every state class this
    finisher can refuse has been classified clean — including the staging sibling and a foreign or
    malformed target marker, which `_owned_cleanup_residue` previously omitted, making the two
    checks that exist to refuse them unreachable whenever they stood alone."""
    residue = _owned_cleanup_residue(survey)
    if residue is None:
        return None
    terminal = survey["last_terminal"]
    rid = str(terminal.get("run_id"))
    aid = approval.get("approval_id")
    tx = survey["delivery_tx"]
    finished = []

    def ambiguous(why):
        _refuse("STOP AND FLAG: a terminal (%s, run %s) stands over cleanup this kernel cannot "
                "uniquely explain — %s. Nothing was written, removed, moved, or appended, and a "
                "human inspects %s" % (terminal.get("event"), rid, why, target))

    # (1) The delivery bracket. A terminal means the PDF was delivered and verified, so a bracket
    #     beneath it must say exactly that, for exactly this run.
    if tx is not None:
        if terminal.get("event") not in rr_check.DELIVERY_BEARING_EVENTS:
            ambiguous("a delivery bracket stands beneath a terminal that asserts no delivery")
        if tx.get("state") != "delivered":
            ambiguous("the bracket is still in `delivering`, so whether the destination was "
                      "written cannot be decided from disk")
        if str(tx.get("run_id")) != rid:
            ambiguous("the bracket names run %r and the standing terminal is run %r"
                      % (tx.get("run_id"), rid))
        if tx.get("delivered_sha256") != terminal.get("delivery_pdf_sha256"):
            ambiguous("the bracket delivered %s.. and the terminal binds %s.."
                      % (str(tx.get("delivered_sha256"))[:12],
                         str(terminal.get("delivery_pdf_sha256"))[:12]))
        if rr_check._normcase_path(tx.get("destination")) != \
                rr_check._normcase_path(terminal.get("delivery_pdf_target")):
            ambiguous("the bracket names destination %r and the terminal names %r"
                      % (tx.get("destination"), terminal.get("delivery_pdf_target")))
        if survey["destination"]["standing_sha256"] != terminal.get("delivery_pdf_sha256"):
            ambiguous("the PDF standing at the destination is not the one the terminal binds")
        # EXACT TERMINAL-TO-TRANSACTION AGREEMENT (V01-007). The pre-replacement standing digest is
        # not observable after the replacement, so the bracket's integrity afterwards rests on the
        # terminal naming its EXACT bytes — not on accepting one of several plausible values.
        standing_tx_sha = _sha256_file(_delivery_tx_path(target))
        if standing_tx_sha != terminal.get("delivery_transaction_sha256"):
            ambiguous("the standing delivery bracket hashes to %s.. and the terminal binds %s.. — "
                      "the bracket is not the one that act completed"
                      % (standing_tx_sha[:12],
                         str(terminal.get("delivery_transaction_sha256"))[:12]))
        # THE MODE — which the docstring promised and the code never compared (V01-006).
        terminal_mode = terminal.get("mode") or {
            "rerendered": "rerender",
            "delivery_recovered": "delivery_recovery"}.get(terminal.get("event"))
        if terminal_mode is not None and str(tx.get("mode")) != str(terminal_mode):
            ambiguous("the bracket names mode %r and the standing terminal is mode %r"
                      % (tx.get("mode"), terminal_mode))
        # AND THE STANDING PACKAGE. The bracket was previously corroborated only against the
        # terminal and the external destination, with the internal package unexamined — so a
        # stranded bracket over a tree whose receipt, governed inputs, or PDF had moved was still
        # declared "corroborated" and its evidence removed.
        ident = survey.get("package_identity") or {}
        for field, live, what in (("package_pdf_sha256", ident.get("package_pdf_sha256"),
                                   "the standing package PDF"),
                                  ("receipt_sha256", ident.get("receipt_sha256"),
                                   "the standing receipt"),
                                  ("governed_digest", ident.get("governed_digest"),
                                   "the governed inputs")):
            if live is None or tx.get(field) != live:
                ambiguous("the bracket binds %s %s.. and %s is %s.."
                          % (field, str(tx.get(field))[:12], what, str(live)[:12]))
        if terminal.get("event") in ("produced", "delivery_recovered") and \
                terminal.get("pdf_sha256") is not None and \
                ident.get("package_pdf_sha256") != terminal.get("pdf_sha256"):
            ambiguous("the standing package PDF is not the one the terminal binds")

    # (2) The rerender transients. Only a `rerendered` terminal explains them.
    render_tx = survey["render_tx"]
    if survey["render_transients"]:
        if terminal.get("event") != "rerendered":
            ambiguous("rerender transients (%s) stand beneath a %r terminal, which does not "
                      "explain them" % (", ".join(survey["render_transients"]),
                                        terminal.get("event")))
        if render_tx is None:
            ambiguous("rerender transients stand with no transaction marker to corroborate them")
        if str(render_tx.get("run_id")) != rid:
            ambiguous("the render transaction names run %r and the standing terminal is run %r"
                      % (render_tx.get("run_id"), rid))
        if render_tx.get("staged_pdf_sha256") != terminal.get("pdf_sha256") or \
                render_tx.get("evidence_sha256") != terminal.get("evidence_sha256"):
            ambiguous("the render transaction's staged preview and evidence digests are not the "
                      "ones the standing terminal binds")
        standing_pdf = os.path.join(target, PDF_NAME)
        if not os.path.isfile(standing_pdf) or \
                _sha256_file(standing_pdf) != terminal.get("pdf_sha256"):
            ambiguous("the standing preview is not the one the rerender terminal binds")
        standing_ev = os.path.join(target, EVIDENCE_REL)
        if not os.path.isfile(standing_ev) or \
                _sha256_file(standing_ev) != terminal.get("evidence_sha256"):
            ambiguous("the standing render evidence is not the one the rerender terminal binds")
        # EVERY TRANSIENT IS BOUND BY DIGEST BEFORE ANY OF THEM IS REMOVED (V01-006). Living at a
        # known path is not ownership. The displaced preview's identity is recorded in the
        # transaction as `displaced_pdf_sha256` and was never compared — while the SETTLEMENT path
        # refuses on exactly that mismatch, so the two paths held different rules for one file. A
        # staged preview or staged evidence standing at all beneath a terminal is unexplained: the
        # swap consumes both before the terminal is appended.
        for rel, field, what in ((PREVIOUS_PREVIEW_REL, "displaced_pdf_sha256",
                                  "the displaced preview"),
                                 (STAGED_PREVIEW_REL, "staged_pdf_sha256", "a staged preview"),
                                 (STAGED_EVIDENCE_REL, "evidence_sha256", "staged evidence")):
            transient = os.path.join(target, rel)
            if not os.path.isfile(transient):
                continue
            if rel in (STAGED_PREVIEW_REL, STAGED_EVIDENCE_REL):
                ambiguous("%s stands beneath a terminal — the swap consumes it before the terminal "
                          "is appended, so its presence has no explanation" % what)
            if _sha256_file(transient) != render_tx.get(field):
                ambiguous("%s at %s is not the one this rerender's own transaction recorded"
                          % (what, rel))

    # (3) The displaced predecessor — governed by the DURABLE CLEANUP TRANSACTION its revision
    #     terminal binds (V01-011). Identity comes from the terminal-bound, digest-bound authority
    #     written BEFORE the first predecessor byte was deleted, so a PARTIALLY removed
    #     predecessor stays attributable: the remainder must be an exact byte-identical subset of
    #     the recorded manifest, missing members mean this attributed cleanup already removed
    #     them, and nothing here re-validates the damaged tree as a complete package.
    ctx = survey["cleanup_tx"]
    if survey["previous_tree_exists"] or ctx is not None:
        previous = survey["previous_tree"]
        if terminal.get("event") != "produced" or terminal.get("mode") != "revision":
            ambiguous("predecessor-cleanup state (%s) stands beneath a terminal that is not a "
                      "revision" % ("a displaced tree and a cleanup transaction"
                                    if survey["previous_tree_exists"] and ctx is not None else
                                    ("a displaced tree" if survey["previous_tree_exists"]
                                     else "a cleanup transaction")))
        if ctx is None:
            ambiguous("a displaced predecessor stands at %s and no cleanup transaction stands — "
                      "the terminal owes predecessor cleanup whose durable authority is missing"
                      % previous)
        # INITIAL POST-TERMINAL SETTLEMENT RUNS THE ONE CANONICAL VERIFIER (V01-013): exact
        # terminal-byte binding, grammar and canonical meaning, approval and plan identity, run
        # and mode, both roots, receipt-and-terminal agreement, the `revision_of` binding, the
        # earlier-recorded-history rederivations, the era-exact preview binding, and the exact
        # standing-subset reconciliation — never the complete-world composer, which cannot
        # honestly recompose a partially cleaned predecessor.
        _verify_cleanup_tx_post_terminal(approval, target, previous, ledger, terminal,
                                         ambiguous)

    # (4) A staging marker on a tree that already carries a terminal is unfinished promotion, not
    #     cleanup this pass may silently absorb.
    if survey["marker_owned"] and survey["fresh"]:
        ambiguous("this approval's staging marker stands on a promoted tree whose receipt no "
                  "terminal recorded")
    # (5) A FOREIGN OR MALFORMED TARGET MARKER (V01-006). Gating check (4) on `marker_owned` meant
    #     a non-owned marker raised no ambiguity at all: residue was non-empty because of the
    #     bracket, so the mutation block ran — bracket unlinked, transients cleared, predecessor
    #     destroyed — and only THEN did the seam refuse, with a message asserting the opposite of
    #     what had just happened.
    if survey["marker_state"] in ("foreign", "malformed"):
        ambiguous("the promoted tree carries a %s staging marker — it is not this approval's own, "
                  "so nothing standing beside it can be attributed" % survey["marker_state"])
    # (6) THE STAGING SIBLING, classified before anything is recognized or removed.
    if survey["staging_state"] != "absent":
        # AN `owned` STAGING SIBLING IS NOT SILENTLY ACCEPTED EITHER (V01-007). Approval and plan
        # identity say WHOSE it is, not WHICH RUN made it — and after a terminal there is no
        # dangling attempt left to own it. Nothing in the record set can tie it to exactly one run,
        # so it is refused rather than ignored or removed on a resemblance.
        ambiguous("a %s staging tree stands at %s beneath a completed terminal — no record ties it "
                  "to exactly one attempt, so it is neither reclaimed nor removed"
                  % (survey["staging_state"], survey["staging"]))
    # (7) ATOMIC-WRITE RESIDUE IS NOT OWNED BY ITS NAME (V01-006). `.wig-write-*` was removed on
    #     filename alone — no digest, no run binding, no terminal corroboration — while this
    #     kernel's own package check calls the same file "an unexplained file is a refusal, not a
    #     tolerated extra". Nothing in the record set can attribute a stranded temporary to a run,
    #     so it is REFUSED for human disposition rather than removed on a name. That is a declared
    #     limit, honestly stated, not an oversight.
    if survey["write_temps"]:
        ambiguous("this kernel's own stranded atomic-write temporaries stand in the package (%s) "
                  "— a filename is not ownership, no record attributes one to a run, and they are "
                  "left for human disposition rather than removed on a name"
                  % ", ".join(os.path.basename(t) for t in survey["write_temps"]))

    # (8) THE COMPLETE STANDING PACKAGE, proven before the first mutation (V01-008).
    #     Independent review found checks (1)-(7) to be the ONLY gate on this path: each
    #     corroborates a leftover against the terminal, and none corroborates the PACKAGE those
    #     leftovers stand inside. An extra member, an absent member, a tampered frozen record, a
    #     tampered markdown or HTML, or tampered render evidence therefore left the tree
    #     "explained", and cleanup went on to destroy the delivery bracket, the render residue,
    #     the displaced predecessor, and the marker — the only evidence a human would have had of
    #     what actually happened. The package checker runs here, as the single authority for exact
    #     membership and canonical-record validation, with an explicit digest-bound admission for
    #     the residue this terminal supports and nothing else.
    admit = _settlement_admission(target, survey, terminal, render_tx)
    # WHICH PREVIEW BINDING APPLIES IS THE STANDING TERMINAL'S, NOT THE RECEIPT'S. A rerendered
    # package legitimately carries a preview its production-era receipt never named; forcing it
    # back to that receipt's binding would refuse exactly the world this path exists to finish.
    expected_pdf = terminal.get("pdf_sha256") or _UNSET
    closure = _package_is_complete(target, approval, ledger,
                                   expected_pdf_sha256=expected_pdf, admit=admit)
    if closure is not None:
        ambiguous("the standing package does not close (%s) — cleanup removes the only surviving "
                  "evidence of this act, so it never runs over a tree whose exact membership and "
                  "canonical records have not been proven first" % closure)

    # Everything is corroborated. Remove ONLY those exact records, bracket first, so a second
    # interruption inside this finisher is itself finishable by the same pass.
    # THE THREE CLEANUP BOUNDARIES ARE UNCONDITIONAL (V01-007), so each is a real interruption
    # point a test can drive regardless of which residue classes this particular act carries.
    if _BETWEEN_VALIDATION_AND_CLEANUP[0] is not None:
        _BETWEEN_VALIDATION_AND_CLEANUP[0](target)
    if tx is not None:
        _clear_delivery_tx(target, approval, ledger, rid, tx.get("mode"), plan_digest,
                           tx.get("delivered_sha256"), phase="post_terminal",
                           expected_sha256=admit.get(_posix(DELIVERY_TX_REL)))
        finished.append("delivery_bracket")
    _maybe_fail(fail_point, "finish_after_bracket")
    if survey["render_transients"]:
        # THE DIGEST COMES FROM THE TERMINAL, and the whole plan is re-checked immediately before
        # each unlink by `_clear_render_transients` (V01-009).
        _clear_render_transients(target, _render_transient_plan(
            target, render_tx, tx_sha256=terminal.get("render_transaction_sha256")))
        finished.append("render_transients")
    _maybe_fail(fail_point, "finish_after_render_transients")
    if survey["previous_tree_exists"]:
        # THE DESTRUCTIVE BOUNDARY RE-PROVES THE WORLD (V01-012; through the ONE canonical
        # post-terminal verifier at V01-013): after every validation hook and immediately before
        # the first predecessor mutation, the SAME verifier that governed initial post-terminal
        # settlement re-establishes the complete authority context from durable current state —
        # the terminal-bound transaction reloaded from disk and re-verified byte-exactly, its
        # grammar and canonical meaning, every identity and root, the receipt-and-terminal
        # agreement, the earlier-recorded-history rederivations, the era-exact preview binding,
        # and a fresh, closed, link-safe, kind-exact reconciliation of the entire standing
        # remainder against its manifest. An extra member, changed member, kind change, link
        # result, or transaction change refuses HERE, before any predecessor byte is touched —
        # and nothing recomposes the partial predecessor as a complete original tree.
        boundary_tx = _verify_cleanup_tx_post_terminal(approval, target,
                                                       survey["previous_tree"], ledger,
                                                       terminal, ambiguous, at_boundary=True)
        _execute_predecessor_cleanup(survey["previous_tree"],
                                     boundary_tx.get("manifest") or [])
        finished.append("displaced_predecessor")
        _maybe_fail(fail_point, "finish_after_predecessor")
    if survey["cleanup_tx"] is not None:
        # CLEARED ONLY AFTER ITS PREDECESSOR IS VERIFIABLY ABSENT, with the exact terminal-bound
        # digest rechecked immediately before the unlink (V01-011).
        if os.path.lexists(survey["previous_tree"]):
            ambiguous("the cleanup transaction cannot be cleared while its predecessor still "
                      "stands")
        ctx_path = _cleanup_tx_path(target)
        standing_ctx = _sha256_file(ctx_path)
        if standing_ctx != terminal.get("cleanup_transaction_sha256"):
            ambiguous("the cleanup transaction now hashes to %s.. and the terminal binds %s.. — "
                      "it changed between validation and removal, so it is never removed"
                      % (standing_ctx[:12],
                         str(terminal.get("cleanup_transaction_sha256"))[:12]))
        _make_writable(ctx_path)
        os.unlink(ctx_path)
        finished.append("cleanup_transaction")
    if survey["marker_owned"]:
        _shed_marker(target, approval, expected_sha256=admit.get(_posix(STAGING_MARKER_REL)))
        finished.append("staging_marker")
    return tuple(finished) or None


def run_unified_cleanup(approval, target, ledger_or_none, plan_digest=None, fail_point=None):
    """THE post-terminal cleanup path — the ONLY one (V01-007).

    Called immediately after every successful delivery-bearing terminal AND on every re-entry after
    a post-terminal interruption. Normal execution and recovery therefore apply identical ownership
    rules: there is no weaker rule available merely because execution was uninterrupted, because
    there is no second implementation to be weaker.

    The sequence is fixed: reload the ledger from disk, survey the whole world read-only, build one
    affirmative plan, validate the complete standing package and every object the plan would touch,
    execute, and append NOTHING — the terminal already stands. Any extra member, missing member,
    changed member, link-backed member, or unexplained transient STOPs AND FLAGs before the first
    mutation.

    That last sentence was a claim before V01-008 and is an implemented gate after it: the complete
    package closure is check (8) of `_finish_owned_cleanup`, and the staging sibling and foreign or
    malformed target marker now reach checks (6) and (5) even when either is the only anomaly
    standing."""
    aid = approval.get("approval_id")
    ledger = load_ledger(aid)
    survey = _full_state_survey(approval, target, ledger, plan_digest)
    return _finish_owned_cleanup(approval, target, ledger, survey, fail_point,
                                 plan_digest=plan_digest)


def _settle_dangling(approval, target, ledger, when=None, fail_point=None, plan_digest=None):
    """Settle the world: FULL-STATE FIRST, one supported explanation, then — and only then — mutate.

    Re-entrant by construction. The first thing settlement does is finish an owned post-terminal
    cleanup, so entering settlement over a half-finished settlement FINISHES it rather than
    re-deriving it. Every cleanup step after an append is independently re-runnable from disk
    evidence alone, which is what makes a hard stop anywhere inside settlement survivable."""
    aid = approval.get("approval_id")
    survey = _full_state_survey(approval, target, ledger, plan_digest)

    # (0) FINISH FIRST. A terminal already stands and only its owned cleanup remains.
    finished = _finish_owned_cleanup(approval, target, ledger, survey, fail_point,
                                     plan_digest=plan_digest)
    if finished:
        ledger = load_ledger(aid)
        survey = _full_state_survey(approval, target, ledger, plan_digest)

    dangling = survey["dangling"]
    if dangling is None:
        return "finished_cleanup" if finished else None
    when = _now(when)
    rid = dangling.get("run_id")
    mode = dangling.get("mode")
    if mode == "rerender":
        return _recover_render_transaction(approval, target, ledger, rid, when, survey,
                                           fail_point=fail_point, plan_digest=plan_digest)

    # An interrupted revision that displaced its predecessor and died before promotion: the
    # predecessor is restored only after the WHOLE state has been surveyed and validated.
    if not survey["target_exists"] and survey["previous_tree_exists"]:
        _restore_displaced_previous(approval, target, ledger, survey)
        ledger = load_ledger(aid)
        survey = _full_state_survey(approval, target, ledger, plan_digest)

    tx = survey["delivery_tx"]
    dest = survey["destination"]
    if survey["target_exists"] and survey["receipt"] is None:
        # A tree stands at the target and cannot be attributed. Nothing here is reclaimed, deleted,
        # or recorded over: that is exactly the state a human inspects.
        _refuse("STOP AND FLAG: a tree stands at %s carrying no receipt this kernel can attribute "
                "— nothing was written, removed, moved, or appended, and neither it nor the "
                "staging tree at %s is reclaimed; a human inspects both"
                % (target, survey["staging"]))

    if survey["receipt"] is not None:
        _assert_link_free(target, "the standing target")
        receipt = survey["receipt"]
        receipt_sha = survey["receipt_sha256"]
        fresh = survey["fresh"]
        # THE INTERRUPTED ACT'S OWN RESIDUE, named explicitly rather than waved through by a mode
        # flag (V01-008), and byte-bound by this pass's own read-only survey (V01-009). No TERMINAL
        # digest exists yet — the terminal that would name these bytes is precisely what this pass
        # has not appended — so what is carried is an integrity snapshot, honestly labelled: it
        # proves continuity from validation to mutation, not provenance. The bracket is
        # additionally cross-bound by `_read_delivery_tx` against this approval, plan, target,
        # destination, receipt, governed digest, and package PDF.
        settle_admit = {}
        if tx is not None:
            settle_admit[_posix(DELIVERY_TX_REL)] = survey["delivery_tx_sha256"]
        if survey["marker_owned"]:
            settle_admit[_posix(STAGING_MARKER_REL)] = survey["marker_sha256"]
        if survey["cleanup_tx"] is not None:
            # PRE-TERMINAL integrity snapshot: admission for validation only — a transaction with
            # no terminal authorizes no deletion (V01-011).
            settle_admit[_posix(CLEANUP_TX_REL)] = survey["cleanup_tx_sha256"]
        incomplete = _package_is_complete(
            target, approval, ledger, admit=(settle_admit or None))
        if dest["state"] == "foreign":
            _refuse("STOP AND FLAG: an interrupted attempt left a file this approval never "
                    "delivered standing at %s — nothing was written, removed, moved, or "
                    "appended; a human inspects it" % dest["destination"])
        if incomplete is not None:
            # A receipt-bearing tree that does not validate has no unique explanation, with or
            # without a bracket standing over it. It is never shed, reclaimed, or recorded failed.
            _refuse("STOP AND FLAG: a receipt-bearing tree stands at %s and does not validate "
                    "(%s)%s — nothing was written, removed, moved, or appended; a human inspects it"
                    % (target, incomplete,
                       "; an interrupted delivery bracket stands over it" if tx is not None else ""))
        if not fresh and tx is None:
            # Whole, already recorded, nothing bracketed: this dangling run did nothing to settle.
            pass
        elif not fresh and str(mode) != "delivery_recovery":
            _refuse("STOP AND FLAG: a delivery bracket stands over a package this approval has "
                    "already recorded, under a dangling %r run — that state has more than one "
                    "explanation and no terminal is fabricated for it; nothing was written, "
                    "removed, moved, or appended and a human inspects %s" % (mode, target))
        else:
            # THE PACKAGE IS WHOLE. A successful terminal additionally means the approved external
            # PDF stands and matches, so the interrupted delivery is COMPLETED here — deterministic
            # because the internal PDF is fully verified and the approval is unchanged — and only
            # then is one terminal appended.
            settle_mode = mode or receipt.get("mode") or "recovery"
            if tx is not None and tx.get("state") == "delivered" and \
                    str(tx.get("run_id")) == str(rid) and \
                    str(tx.get("mode")) == str(settle_mode) and \
                    rr_check._normcase_path(tx.get("destination")) == \
                    rr_check._normcase_path(dest["destination"]) and \
                    tx.get("receipt_sha256") == receipt_sha and \
                    dest["standing_sha256"] == tx.get("delivered_sha256") and \
                    tx.get("delivered_sha256") == dest["package_sha256"]:
                _verify_delivered_before_terminal(target, approval, ledger, rid, settle_mode,
                                                  plan_digest)
                delivered = {"path": dest["destination"].replace("\\", "/"),
                             "pdf_sha256": dest["standing_sha256"],
                             "transaction_sha256": _sha256_file(_delivery_tx_path(target))}
                detail = ("terminal settlement after a hard interruption: the delivery had "
                          "completed and been verified, and the history records what already "
                          "happened")
            elif tx is not None and (str(tx.get("run_id")) != str(rid)
                                     or str(tx.get("mode")) != str(settle_mode)):
                _refuse("STOP AND FLAG: the delivery bracket standing over this interrupted "
                        "attempt names run %r / mode %r and the dangling attempt is run %r / mode "
                        "%r — a bracket that does not belong to the run being settled is never a "
                        "licence to skip re-delivery; nothing was written, removed, moved, or "
                        "appended and a human inspects %s"
                        % (tx.get("run_id"), tx.get("mode"), rid, settle_mode, target))
            else:
                delivered = _deliver_clean_pdf(target, approval, ledger, settle_mode, rid,
                                               plan_digest=plan_digest, fail_point=fail_point)
                detail = ("terminal settlement after a hard interruption: the completed tree was "
                          "re-verified and its interrupted delivery was completed before any "
                          "terminal was recorded")
            event = ("delivery_recovered" if settle_mode == "delivery_recovery" else "produced")
            payload = {
                "event": event, "run_id": rid, "at": when,
                "receipt_sha256": receipt_sha,
                "pdf_sha256": receipt.get("pdf_sha256"),
                **_delivery_bindings(delivered),
                "detail": detail,
            }
            if event == "produced":
                payload.update({
                    "mode": settle_mode,
                    "governed_digest": receipt.get("governed_digest"),
                    "evidence_sha256": _sha256_file(os.path.join(target, EVIDENCE_REL)),
                    "revision_seq": receipt.get("revision_seq"),
                    "cleanup_transaction_sha256": None,
                })
                if receipt.get("revision_of"):
                    payload["revision_of"] = receipt.get("revision_of")
                if settle_mode == "revision":
                    # A REVISION TERMINAL OWES PREDECESSOR CLEANUP, so its durable authority is
                    # established (or the standing one verified) BEFORE the terminal is appended
                    # (V01-011). A dangling revision whose displaced predecessor has VANISHED has
                    # no unique explanation and refuses instead.
                    previous_path = _previous_path(target)
                    if not os.path.lexists(previous_path):
                        _refuse("STOP AND FLAG: a dangling revision's displaced predecessor is "
                                "missing with no terminal recorded — nothing explains its "
                                "absence, so nothing was appended and a human inspects %s"
                                % target)
                    payload["cleanup_transaction_sha256"] = _ensure_predecessor_cleanup_tx(
                        approval, target, previous_path, ledger, rid, plan_digest,
                        receipt.get("revision_of"), survey)
                    # INTENDED BYTES OR NOTHING, at settlement's terminal too (V01-012).
                    if _BEFORE_TERMINAL_BIND[0] is not None:
                        _BEFORE_TERMINAL_BIND[0](_cleanup_tx_path(target))
                    if _sha256_file(_cleanup_tx_path(target)) != \
                            payload["cleanup_transaction_sha256"]:
                        _refuse("STOP AND FLAG: the cleanup transaction changed between "
                                "settlement's verification and its terminal — no terminal was "
                                "appended, and a human inspects %s" % _cleanup_tx_path(target))
            _append_event(aid, payload)
            _maybe_fail(fail_point, "settle_after_terminal_before_cleanup")
            run_unified_cleanup(approval, target, None, plan_digest, fail_point)
            return "settled_produced"

    if survey["staging_exists"]:
        _reclaim_staging(survey["staging"], approval)
    _append_event(aid, {
        "event": "attempt_failed", "run_id": rid, "at": when,
        "detail": "settlement after a hard interruption: no complete verified tree stands, so the "
                  "attempt is recorded failed and stays retryable under the unchanged approval",
    })
    return "settled_failed"


def _settle_displaced_after_revision(approval, target, ledger):
    """A displaced tree still standing AFTER settlement ran means the ONE cleanup planner did not
    claim it (V01-011). This function held a second, weaker deletion path — receipt-identity plus
    complete-package validation, with no durable authority — and second cleanup paths are exactly
    what the cleanup-transaction architecture exists to forbid. It now refuses; the unified
    planner is the only executor of predecessor destruction."""
    previous = _previous_path(target)
    if not os.path.lexists(previous):
        return
    _refuse("STOP AND FLAG: a displaced tree stands at %s after settlement — the unified cleanup "
            "planner did not claim it, no second cleanup path exists, and nothing is moved or "
            "deleted; a human inspects it" % previous)


def _restore_displaced_previous(approval, target, ledger, survey=None):
    """Move this approval's own displaced predecessor back into the target position.

    This is a real mutation, and on the interrupted-revision path it is the FIRST mutation of the
    whole run — so it happens only after the predecessor has been corroborated against the recorded
    history AND validated as a complete package. Promoting a damaged tree back into the target
    position would be repairing by guessing."""
    previous = _previous_path(target)
    _assert_link_free(previous, "the displaced tree")
    receipt_path = os.path.join(previous, RECEIPT_REL)
    last = _last_produced(ledger)
    if last is None or not os.path.isfile(receipt_path) or \
            _sha256_file(receipt_path) != last.get("receipt_sha256"):
        _refuse("STOP AND FLAG: a displaced tree stands at %s but does not verify as this "
                "approval's current draft — nothing was moved, removed, or appended; a human "
                "inspects it" % previous)
    damaged = _package_is_complete(previous, approval, ledger)
    if damaged is not None:
        _refuse("STOP AND FLAG: the displaced tree at %s is this approval's recorded predecessor "
                "but does not validate (%s) — a damaged tree is never promoted back into the "
                "target position; nothing was moved, removed, or appended and a human inspects it"
                % (previous, damaged))
    _move_governed_tree(previous, target, "the interrupted-revision restoration")


def _recover_render_transaction(approval, target, ledger, rid, when, survey=None, fail_point=None,
                                plan_digest=None):
    """Settle an interrupted rerender — full-state-first, like every other settlement path.

    The delivery bracket is consulted HERE with the same run/mode/destination cross-binding
    `_settle_dangling` applies, so both settlement routes hold ONE rule for what a bracket means
    instead of disagreeing: one treating a `delivered` bracket as proof and the other silently
    re-delivering over whatever stood."""
    aid = approval.get("approval_id")
    if survey is None:
        survey = _full_state_survey(approval, target, ledger, plan_digest)
    tx_path = os.path.join(target, RENDER_TX_REL)
    preview = os.path.join(target, PDF_NAME)
    previous = os.path.join(target, PREVIOUS_PREVIEW_REL)
    staged = os.path.join(target, STAGED_PREVIEW_REL)
    staged_ev = os.path.join(target, STAGED_EVIDENCE_REL)
    tx = survey["render_tx"]
    dtx = survey["delivery_tx"]
    preview_sha = _sha256_file(preview) if os.path.isfile(preview) else None
    recorded_pdf = survey["latest_pdf_binding"]

    if tx is None:
        # NOTHING WAS SWAPPED — but that is a claim about the disk, so it is read before it is
        # recorded. Anything the absent marker cannot explain STOPs AND FLAGs untouched.
        unexplained = [rel for rel in (PREVIOUS_PREVIEW_REL,) if os.path.isfile(os.path.join(target, rel))]
        if unexplained or dtx is not None or \
                (recorded_pdf is not None and preview_sha != recorded_pdf.get("pdf_sha256")):
            _refuse("STOP AND FLAG: an interrupted rerender left state with no transaction marker "
                    "to explain it (%s) — nothing was restored, removed, or appended; a human "
                    "inspects %s"
                    % ("a displaced preview stands" if unexplained else
                       ("a delivery bracket stands" if dtx is not None else
                        "the standing preview is not the one the history records"), target))
        _clear_render_transients(target, _render_transient_plan(target, tx, tx_sha256=survey["render_tx_sha256"]),
                                 keep=(RENDER_TX_REL, PREVIOUS_PREVIEW_REL))
        _append_event(aid, {
            "event": "attempt_failed", "run_id": rid, "at": when,
            "detail": "rerender settlement: no transaction marker stands and the recorded preview "
                      "is intact, so nothing was swapped and the attempt is recorded failed",
        })
        return "settled_failed"
    if str(tx.get("run_id")) != str(rid):
        _refuse("STOP AND FLAG: the render transaction marker at %s names run %r and the dangling "
                "attempt is run %r — nothing was restored, removed, or appended; a human inspects "
                "it" % (tx_path, tx.get("run_id"), rid))

    if tx.get("state") == "rendering":
        # THE KILL LANDED INSIDE THE RENDER (V01-009). Nothing was staged, nothing was swapped, and
        # the bracket's whole job was to name the attempt-owned private scratch root before the
        # first byte was printed — which is exactly what makes this state recoverable rather than
        # a directory nobody can attribute. Anything the bracket does NOT explain still refuses.
        unexplained = [rel for rel in (STAGED_PREVIEW_REL, STAGED_EVIDENCE_REL,
                                       PREVIOUS_PREVIEW_REL)
                       if os.path.isfile(os.path.join(target, rel))]
        if unexplained or dtx is not None or \
                (recorded_pdf is not None and preview_sha != recorded_pdf.get("pdf_sha256")):
            _refuse("STOP AND FLAG: a rerender bracket in its `rendering` phase stands over state "
                    "it cannot explain (%s) — a bracket written before the first print asserts "
                    "that NOTHING was staged or swapped; nothing was restored, removed, or "
                    "appended and a human inspects %s"
                    % (", ".join(unexplained) if unexplained else
                       ("a delivery bracket stands" if dtx is not None else
                        "the standing preview is not the one the history records"), target))
        # The scratch root is resolved through the closed canonical-path set, so a rewritten
        # bracket can never steer this removal outside the package. THE BRACKET FALLS ONLY AFTER
        # the scratch is verifiably absent (V01-010): `_remove_owned_tree` raises PARTIAL CLEANUP
        # on any survivor, and the unlink below is then never reached — the ownership record
        # outlives the bytes it names.
        scratch_abs = _canonical_internal_path(target, tx.get("scratch_root"),
                                               "the render transaction's scratch_root")
        scratch_stood = os.path.lexists(scratch_abs)
        _remove_owned_tree(scratch_abs, "this attempt's private render scratch")
        # THE BYTES DELETED ARE THE BYTES VALIDATED: the bracket must still hash to the survey's
        # own integrity snapshot at the moment of removal.
        standing_tx_sha = _sha256_file(tx_path)
        if standing_tx_sha != survey["render_tx_sha256"]:
            _refuse("STOP AND FLAG: the render bracket at %s now hashes to %s.. and the pass that "
                    "validated it proved %s.. — it changed between validation and removal, so it "
                    "is never removed; a human inspects it"
                    % (tx_path, standing_tx_sha[:12], str(survey["render_tx_sha256"])[:12]))
        _make_writable(tx_path)
        os.unlink(tx_path)
        _append_event(aid, {
            "event": "attempt_failed", "run_id": rid, "at": when,
            "detail": "rerender settlement: the bracket stood in its `rendering` phase, so "
                      "nothing was staged or swapped; this attempt's private render scratch %s "
                      "verified absent, its verified bracket was removed, and the attempt is "
                      "recorded failed" % ("was removed and" if scratch_stood else "was"),
        })
        return "settled_failed"

    if preview_sha == tx.get("staged_pdf_sha256"):
        ev_path = os.path.join(target, EVIDENCE_REL)
        if os.path.isfile(ev_path) and _sha256_file(ev_path) == tx.get("evidence_sha256"):
            # The swap completed. A rerendered terminal also asserts a delivered PDF, so the
            # interrupted delivery is completed and verified BEFORE the terminal is appended.
            dest = survey["destination"]
            if dest["state"] == "foreign":
                _refuse("STOP AND FLAG: an interrupted rerender left a file this approval never "
                        "delivered standing at %s — nothing was restored, removed, or appended; a "
                        "human inspects it" % dest["destination"])
            if dtx is not None and (str(dtx.get("run_id")) != str(rid)
                                    or str(dtx.get("mode")) != "rerender"):
                _refuse("STOP AND FLAG: the delivery bracket standing over this interrupted "
                        "rerender names run %r / mode %r — a bracket that does not belong to the "
                        "run being settled is never overwritten; nothing was restored, removed, or "
                        "appended and a human inspects %s"
                        % (dtx.get("run_id"), dtx.get("mode"), target))
            if dtx is not None and dtx.get("state") == "delivered" and \
                    dest["standing_sha256"] == dtx.get("delivered_sha256") and \
                    dtx.get("delivered_sha256") == dest["package_sha256"]:
                delivered = {"path": dest["destination"].replace("\\", "/"),
                             "pdf_sha256": dest["standing_sha256"],
                             "transaction_sha256": _sha256_file(_delivery_tx_path(target))}
            else:
                delivered = _deliver_clean_pdf(approval=approval, target=target, ledger=ledger,
                                               mode="rerender", run_id=rid,
                                               plan_digest=plan_digest, fail_point=fail_point)
            _append_event(aid, {
                "event": "rerendered", "run_id": rid, "at": when,
                "evidence_sha256": tx.get("evidence_sha256"),
                "pdf_sha256": tx.get("staged_pdf_sha256"),
                # THE SETTLED TERMINAL BINDS THE EXACT BRACKET IT COMPLETED, from the survey's own
                # integrity snapshot rather than a fresh read (V01-009).
                "render_transaction_sha256": survey["render_tx_sha256"],
                **_delivery_bindings(delivered),
                "detail": "rerender settlement: the swap had completed and its interrupted "
                          "delivery was completed before any terminal was recorded",
            })
            _maybe_fail(fail_point, "rr_settle_after_terminal_before_cleanup")
            run_unified_cleanup(approval, target, None, plan_digest, fail_point)
            return "settled_rerendered"
        _refuse("STOP AND FLAG: an interrupted rerender left preview state this kernel cannot "
                "uniquely explain at %s — nothing was restored, removed, or settled; a human "
                "inspects it" % target)
    if dtx is not None:
        # A delivery bracket beneath an unswapped or half-swapped rerender is not explainable by
        # withdrawing the staged render: the destination may already have been written.
        _refuse("STOP AND FLAG: a delivery bracket stands over an interrupted rerender whose swap "
                "did not complete — nothing was restored, removed, or appended; a human inspects "
                "%s" % target)
    if preview_sha == tx.get("displaced_pdf_sha256"):
        _clear_render_transients(target, _render_transient_plan(target, tx, tx_sha256=survey["render_tx_sha256"]),
                                 keep=(PREVIOUS_PREVIEW_REL,))
        _clear_render_transients(target, _render_transient_plan(target, tx, tx_sha256=survey["render_tx_sha256"]))
        _append_event(aid, {
            "event": "attempt_failed", "run_id": rid, "at": when,
            "detail": "rerender settlement: the previous good preview still stands; the staged "
                      "render was withdrawn and the attempt is recorded failed",
        })
        return "settled_failed"
    if preview_sha is None and os.path.isfile(previous):
        # THE RESTORE IS DIGEST-GATED. Renaming the displaced preview over the canonical PDF
        # without proving it is the one the marker recorded would be the one branch that mutates
        # on a state the kernel has not explained.
        if _sha256_file(previous) != tx.get("displaced_pdf_sha256"):
            _refuse("STOP AND FLAG: the displaced preview at %s is not the one this rerender's own "
                    "transaction marker recorded — nothing was restored, removed, or appended; a "
                    "human inspects %s" % (previous, target))
        os.replace(previous, preview)
        _clear_render_transients(target, _render_transient_plan(target, tx, tx_sha256=survey["render_tx_sha256"]))
        _append_event(aid, {
            "event": "attempt_failed", "run_id": rid, "at": when,
            "detail": "rerender settlement: the displaced preview was restored and the attempt is "
                      "recorded failed",
        })
        return "settled_failed"
    _refuse("STOP AND FLAG: an interrupted rerender left preview state this kernel cannot uniquely "
            "explain (marker %r; preview %s) — nothing was restored, removed, or settled; a human "
            "inspects %s" % (os.path.basename(tx_path), preview_sha, target))


# ---------------------------------------------------------------------------------------------------
# the production seams
# ---------------------------------------------------------------------------------------------------

def produce(plan_path, approval_path, document_path, input_root, when=None, fail_point=None,
            synthetic_export_evaluation=False, activation_authority_root=None):
    emit, approval, digest, world, profile, print_profile = _verify_world(
        plan_path, approval_path, input_root,
        synthetic_export_evaluation=synthetic_export_evaluation,
        activation_authority_root=activation_authority_root)
    target = os.path.abspath(str(approval.get("target_root")))
    aid = approval.get("approval_id")
    with _ApprovalLock(aid):
        emit, approval, digest, world, profile, print_profile = _verify_world(
            plan_path, approval_path, input_root,
            synthetic_export_evaluation=synthetic_export_evaluation,
            activation_authority_root=activation_authority_root)
        ledger = load_ledger(aid)
        settled = _settle_dangling(approval, target, ledger, when, fail_point=fail_point,
                                   plan_digest=digest)
        ledger = load_ledger(aid)
        prior = _last_produced(ledger)
        if os.path.exists(target):
            receipt, delivery_problem = _recognize_complete(target, approval, ledger)
            if receipt is not None and delivery_problem is None:
                rid = _run_id(aid, ledger, kind="recognize")
                _append_event(aid, {
                    "event": "recognized_prior_success", "run_id": rid, "at": _now(when),
                    "receipt_sha256": _sha256_file(os.path.join(target, RECEIPT_REL)),
                    # RECOGNITION PERFORMS NO DELIVERY, so it binds no delivery transaction — there
                    # is none: a settled world's bracket was removed by the cleanup that finished
                    # the act being recognized. It records what it VERIFIED: the package preview and
                    # the standing external PDF, which `_verify_standing_delivery` has just proven
                    # equal. It is deliberately not a delivery-bearing event.
                    "pdf_sha256": _sha256_file(os.path.join(target, PDF_NAME)),
                    "delivery_pdf_target": os.path.abspath(
                        str(approval.get("delivery_pdf_target"))).replace("\\", "/"),
                    "delivery_pdf_sha256": _sha256_file(os.path.abspath(
                        str(approval.get("delivery_pdf_target")))),
                    "meaning": "this approval's guide already exists, verifies, and its approved "
                               "PDF stands delivered; nothing was re-staged and no second "
                               "authorization was spent",
                })
                return {"idempotent": True, "target": target, "settled": settled}
            if receipt is not None:
                # THE PACKAGE IS WHOLE BUT THE DELIVERED PDF IS NOT. This is never reported as
                # ordinary idempotent success: it is a governed RECOVERY act with its own terminal,
                # and it refuses outright wherever the destination is not uniquely explainable.
                survey = _destination_survey(target, approval, ledger)
                if survey["state"] == "foreign":
                    _refuse("STOP AND FLAG: this approval's guide verifies, but a file it never "
                            "delivered stands at %s — the delivered PDF is neither overwritten nor "
                            "adopted, and a human inspects it" % survey["destination"])
                rid = _run_id(aid, ledger, kind="deliver")
                _append_event(aid, {"event": "attempt_started", "run_id": rid,
                                    "mode": "delivery_recovery", "at": _now(when),
                                    "plan_digest": digest, "target_root": target})
                delivered = _deliver_clean_pdf(target, approval, ledger, "delivery_recovery", rid,
                                               plan_digest=digest, fail_point=fail_point)
                _maybe_fail(fail_point, "dr_after_delivery_before_terminal")
                _verify_delivered_before_terminal(target, approval, ledger, rid,
                                                  "delivery_recovery", digest)
                _append_event(aid, {
                    "event": "delivery_recovered", "run_id": rid, "at": _now(when),
                    "receipt_sha256": _sha256_file(os.path.join(target, RECEIPT_REL)),
                    "pdf_sha256": _sha256_file(os.path.join(target, PDF_NAME)),
                    **_delivery_bindings(delivered),
                    "detail": "the verified package's approved PDF was absent from its delivery "
                              "place (%s) and was re-delivered from the fully verified internal "
                              "PDF under the unchanged approval" % delivery_problem,
                })
                _maybe_fail(fail_point, "after_recovery_terminal_before_cleanup")
                run_unified_cleanup(approval, target, None, digest, fail_point)
                return {"idempotent": False, "target": target, "mode": "delivery_recovery",
                        "delivered": delivered, "settled": settled}
            # Name WHAT does not verify. Collapsing every problem into an ownership failure told
            # the operator to inspect a foreign tree that, for leftover residue, did not exist.
            why = pkg_check.validate_path(target, expected_target=approval.get("target_root"))
            _refuse("the approved target root already exists and does not verify as this approval's "
                    "produced guide%s — nothing is deleted or overwritten; a human inspects the tree"
                    % ((" (%s)" % why[0]) if why else ""))
        # BEFORE ANY MUTATION: a stray beside the destination, a link-backed destination, or a
        # file this approval never delivered refuses here — before staging, before the ledger.
        survey = _predelivery_guard(target, approval, ledger)
        if survey["state"] == "foreign":
            _refuse("STOP AND FLAG: a file this approval never delivered already stands at the "
                    "clean-PDF destination %s — it is never overwritten or adopted, matching bytes "
                    "are not ownership, and a human inspects it" % survey["destination"])
        mode = "initial"
        if prior is not None:
            mode = "recovery"
        doc = load_document(document_path)
        projection = world.get("projection") if world else None
        validate_document(doc, emit, profile, print_profile=print_profile, projection=projection,
                          approval=approval,
                          public_texts=(world or {}).get("public_members"))
        if str(doc.get("plan_ref")) != os.path.basename(plan_path) or \
                doc.get("plan_digest") != digest:
            _refuse("the guide document binds plan %r / %s.. and this approval covers %r / %s.. — a "
                    "document authored from another plan stages nothing"
                    % (doc.get("plan_ref"), str(doc.get("plan_digest"))[:12],
                       os.path.basename(plan_path), digest[:12]))
        # (0.2.0) THE WHOLE TOOLCHAIN BEFORE THE RUN BEGINS: a missing or wrong program refuses here, with no
        # ledger event, no staging tree, and no Edge launch (CURR-HARNESS-V1-AUDIT-FIX-001).
        _preflight_toolchain(print_profile)
        staging = _staging_path(target)
        _reclaim_staging(staging, approval)
        rid = _run_id(aid, ledger)
        _append_event(aid, {"event": "attempt_started", "run_id": rid, "mode": mode,
                            "at": _now(when), "plan_digest": digest, "target_root": target})
        marker_holder = []
        try:
            staged = _stage_package(staging, emit, approval, doc, profile, input_root, mode,
                                    revision_seq=(prior.get("revision_seq") if prior else 0) or 0,
                                    revision_of=None, when=when, print_profile=print_profile,
                                    fail_point=fail_point, marker_sha_out=marker_holder,
                                    recover_governed=(prior.get("governed_digest")
                                                      if mode == "recovery" else None))
            if mode == "recovery":
                if staged["governed"] != prior.get("governed_digest"):
                    _refuse("RECOVERY MISMATCH: this approval already produced its guide and the "
                            "tree is gone, and the rebuild does not reproduce the recorded governed "
                            "inputs byte-for-byte — only the exact approved guide is reconstructed "
                            "under the old approval; a materially different result takes a revised "
                            "plan and a fresh approval. Nothing was promoted.")
                if prior.get("pdf_reproducible") and \
                        staged["render"]["pdf_sha256"] != prior.get("pdf_sha256"):
                    _refuse("RECOVERY MISMATCH: the recorded production was byte-reproducible and "
                            "the rebuilt PDF does not hash to the recorded preview — nothing was "
                            "promoted")
            _maybe_fail(fail_point, "before_promote")
            art._replace_directory_with_retry(pathlib.Path(staging), pathlib.Path(target))
        except _Injected:
            raise
        except WeeklyInstructorGuideError:
            if os.path.lexists(staging):
                # ATTRIBUTED BY CREATION-TIME IDENTITY (V01-012): this run created this staging
                # tree moments ago, still holds the approval lock, and knows the marker's exact
                # intended bytes from `_stage_package`. It never recovers authority by hashing
                # whatever marker happens to stand after an exception; if the exact identity was
                # never established, the tree is left standing and NO attempt_failed is appended.
                _assert_not_link_backed(staging, "this attempt's own staging tree")
                if not marker_holder:
                    _refuse("STOP AND FLAG: this attempt's staging tree stands at %s and its "
                            "marker's exact identity was never established at creation — the "
                            "tree is left standing, nothing was removed, and no attempt_failed "
                            "was recorded; a human inspects it" % staging)
                # AMBIGUOUS IDENTITY REFUSES BEFORE THE FIRST REMOVAL (V01-012): the standing
                # marker must still be the exact record this run created, or the whole tree is
                # left byte-for-byte standing with no attempt_failed.
                marker_now = os.path.join(staging, STAGING_MARKER_REL)
                if not os.path.lexists(marker_now) or _is_link_like(marker_now) or                         not os.path.isfile(marker_now) or                         _sha256_file(marker_now) != marker_holder[0]:
                    _refuse("STOP AND FLAG: the staging marker no longer matches the exact "
                            "identity this run created — nothing was removed, no attempt_failed "
                            "was recorded, and a human inspects %s" % staging)
                _remove_owned_tree(staging, "this attempt's own staging tree",
                                   evidence_rel=STAGING_MARKER_REL,
                                   evidence_sha256=marker_holder[0])
            _append_event(aid, {"event": "attempt_failed", "run_id": rid, "at": _now(when),
                                "detail": "the attempt failed before promotion; its staging was "
                                          "removed and the approval stays retryable"})
            raise
        _maybe_fail(fail_point, "after_promote_before_delivery")
        # EVERY DIRECT MARKER DELETION CARRIES EXACT IDENTITY (V01-013): the successful path sheds
        # against the marker's creation-time intended-bytes digest — the same identity the failure
        # handler settles against. An empty holder cannot occur after a successful promotion, and
        # if it ever did, `_shed_marker` refuses structurally rather than crashing or guessing.
        _shed_marker(target, approval, marker_holder[0] if marker_holder else None)
        delivered = _deliver_clean_pdf(target, approval, ledger, mode, rid, plan_digest=digest,
                                       fail_point=fail_point)
        _maybe_fail(fail_point, "after_delivery_before_terminal")
        _verify_delivered_before_terminal(target, approval, ledger, rid, mode, digest)
        _append_event(aid, {
            "event": "produced", "run_id": rid, "mode": mode, "at": _now(when),
            "receipt_sha256": _sha256_file(os.path.join(target, RECEIPT_REL)),
            "governed_digest": staged["governed"],
            "pdf_sha256": staged["render"]["pdf_sha256"],
            "evidence_sha256": _sha256_file(os.path.join(target, EVIDENCE_REL)),
            "pdf_reproducible": staged["render"]["pdf_reproducible"],
            "revision_seq": staged["receipt"]["revision_seq"],
            # REQUIRED KEY, EXPLICIT NULL (V01-011): this mode cannot own predecessor cleanup,
            # and absence is not null.
            "cleanup_transaction_sha256": None,
            **_delivery_bindings(delivered),
        })
        _maybe_fail(fail_point, "after_terminal_before_cleanup")
        # ONE CLEANUP PATH (V01-007). The bespoke post-terminal sequence that used to
        # stand here combined _clear_delivery_tx / _settle_displaced_after_revision /
        # _clear_render_transients / _shed_marker directly, so an uninterrupted run
        # cleaned up under weaker rules than a re-entry did. Both now call the SAME
        # planner, which re-reads the ledger, surveys the whole world, validates the
        # complete package and every object it would touch, and appends nothing.
        run_unified_cleanup(approval, target, None, digest, fail_point)
        return {"idempotent": False, "target": target, "mode": mode,
                "receipt": staged["receipt"], "settled": settled, "delivered": delivered}


def revise_guide(plan_path, approval_path, document_path, input_root, when=None, fail_point=None,
            synthetic_export_evaluation=False, activation_authority_root=None):
    emit, approval, digest, world, profile, print_profile = _verify_world(
        plan_path, approval_path, input_root,
        synthetic_export_evaluation=synthetic_export_evaluation,
        activation_authority_root=activation_authority_root)
    target = os.path.abspath(str(approval.get("target_root")))
    aid = approval.get("approval_id")
    with _ApprovalLock(aid):
        emit, approval, digest, world, profile, print_profile = _verify_world(
            plan_path, approval_path, input_root,
            synthetic_export_evaluation=synthetic_export_evaluation,
            activation_authority_root=activation_authority_root)
        ledger = load_ledger(aid)
        _settle_dangling(approval, target, ledger, when, fail_point=fail_point,
                         plan_digest=digest)
        ledger = load_ledger(aid)
        prior = _last_produced(ledger)
        if prior is None or not os.path.exists(target):
            _refuse("a revision revises an EXISTING produced guide; this approval has no produced "
                    "guide standing at its target — run the ordinary production instead")
        receipt, delivery_problem = _recognize_complete(target, approval, ledger)
        if receipt is None:
            _refuse("a revision starts from what the history recorded, never from an edited or "
                    "foreign tree")
        if delivery_problem is not None:
            # A revision REPLACES the delivered PDF, so the one it is replacing must be the one
            # this approval recorded. Anything else is foreign or edited and is never overwritten.
            survey = _destination_survey(target, approval, ledger)
            if survey["state"] != "ours":
                _refuse("STOP AND FLAG: the standing delivered PDF is not the one this approval "
                        "recorded (%s) — a revision replaces only its own previous delivery, and a "
                        "foreign or edited destination is never overwritten; a human inspects %s"
                        % (delivery_problem, survey["destination"]))
        doc = load_document(document_path)
        projection = world.get("projection") if world else None
        validate_document(doc, emit, profile, print_profile=print_profile, projection=projection,
                          approval=approval,
                          public_texts=(world or {}).get("public_members"))
        if doc.get("plan_digest") != digest:
            _refuse("MATERIAL DRIFT: the revised document binds a different plan identity — a "
                    "revision changes model-drafted content and presentation under the UNCHANGED "
                    "approved plan, and anything else takes a revised plan and a fresh approval")
        # (0.2.0) the whole toolchain before the revision begins (see produce)
        _preflight_toolchain(print_profile)
        _predelivery_guard(target, approval, ledger)
        staging = _staging_path(target)
        previous = _previous_path(target)
        if os.path.lexists(previous):
            _settle_displaced_after_revision(approval, target, ledger)
        _reclaim_staging(staging, approval)
        rid = _run_id(aid, ledger)
        revision_seq = int(prior.get("revision_seq") or 0) + 1
        revision_of = _sha256_file(os.path.join(target, RECEIPT_REL))
        _append_event(aid, {"event": "attempt_started", "run_id": rid, "mode": "revision",
                            "at": _now(when), "plan_digest": digest, "target_root": target})
        marker_holder = []
        try:
            staged = _stage_package(staging, emit, approval, doc, profile, input_root,
                                    "revision", revision_seq=revision_seq,
                                    revision_of=revision_of, archive_from=target, when=when,
                                    print_profile=print_profile, fail_point=fail_point,
                                    marker_sha_out=marker_holder)
            _move_governed_tree(target, previous, "the revision displacement")
            _maybe_fail(fail_point, "after_displace_before_promote")
            try:
                art._replace_directory_with_retry(pathlib.Path(staging), pathlib.Path(target))
            except Exception:
                _move_governed_tree(previous, target, "the revision rollback")
                raise
        except _Injected:
            raise
        except WeeklyInstructorGuideError:
            if os.path.lexists(staging):
                # ATTRIBUTED BY CREATION-TIME IDENTITY (V01-012): this run created this staging
                # tree moments ago, still holds the approval lock, and knows the marker's exact
                # intended bytes from `_stage_package`. It never recovers authority by hashing
                # whatever marker happens to stand after an exception; if the exact identity was
                # never established, the tree is left standing and NO attempt_failed is appended.
                _assert_not_link_backed(staging, "this attempt's own staging tree")
                if not marker_holder:
                    _refuse("STOP AND FLAG: this attempt's staging tree stands at %s and its "
                            "marker's exact identity was never established at creation — the "
                            "tree is left standing, nothing was removed, and no attempt_failed "
                            "was recorded; a human inspects it" % staging)
                # AMBIGUOUS IDENTITY REFUSES BEFORE THE FIRST REMOVAL (V01-012): the standing
                # marker must still be the exact record this run created, or the whole tree is
                # left byte-for-byte standing with no attempt_failed.
                marker_now = os.path.join(staging, STAGING_MARKER_REL)
                if not os.path.lexists(marker_now) or _is_link_like(marker_now) or                         not os.path.isfile(marker_now) or                         _sha256_file(marker_now) != marker_holder[0]:
                    _refuse("STOP AND FLAG: the staging marker no longer matches the exact "
                            "identity this run created — nothing was removed, no attempt_failed "
                            "was recorded, and a human inspects %s" % staging)
                _remove_owned_tree(staging, "this attempt's own staging tree",
                                   evidence_rel=STAGING_MARKER_REL,
                                   evidence_sha256=marker_holder[0])
            _append_event(aid, {"event": "attempt_failed", "run_id": rid, "at": _now(when),
                                "detail": "the revision failed before its swap completed; the "
                                          "standing guide is unchanged"})
            raise
        _maybe_fail(fail_point, "after_promote_before_delivery")
        # EVERY DIRECT MARKER DELETION CARRIES EXACT IDENTITY (V01-013): the successful revision
        # sheds against the marker's creation-time intended-bytes digest — the same identity its
        # failure handler settles against; an empty holder refuses structurally inside
        # `_shed_marker`.
        _shed_marker(target, approval, marker_holder[0] if marker_holder else None)
        delivered = _deliver_clean_pdf(target, approval, ledger, "revision", rid,
                                       plan_digest=digest, fail_point=fail_point)
        _maybe_fail(fail_point, "after_delivery_before_terminal")
        _verify_delivered_before_terminal(target, approval, ledger, rid, "revision", digest)
        # THE DURABLE CLEANUP AUTHORITY IS WRITTEN BEFORE THE TERMINAL THAT OWES IT (V01-011):
        # the displaced predecessor is validated complete, proven exact, link-classified, and
        # bound file-by-file into an immutable manifest OUTSIDE itself — before the terminal
        # binds the transaction's exact bytes, and therefore before any predecessor byte can be
        # deleted.
        cleanup_tx_sha = _write_predecessor_cleanup_tx(approval, target, previous, ledger, rid,
                                                       digest, revision_of)
        _maybe_fail(fail_point, "rev_after_cleanup_tx_before_terminal")
        # THE TERMINAL BINDS INTENDED BYTES OR NOTHING (V01-012): the standing transaction is
        # re-hashed immediately before the append, so a mutation after verification but before
        # terminalization refuses with NO terminal appended.
        if _BEFORE_TERMINAL_BIND[0] is not None:
            _BEFORE_TERMINAL_BIND[0](_cleanup_tx_path(target))
        if _sha256_file(_cleanup_tx_path(target)) != cleanup_tx_sha:
            _refuse("STOP AND FLAG: the cleanup transaction changed between verification and its "
                    "terminal — the intended bytes are the only authority a terminal may bind, so "
                    "no terminal was appended and a human inspects %s" % _cleanup_tx_path(target))
        _append_event(aid, {
            "event": "produced", "run_id": rid, "mode": "revision", "at": _now(when),
            "receipt_sha256": _sha256_file(os.path.join(target, RECEIPT_REL)),
            "governed_digest": staged["governed"],
            "pdf_sha256": staged["render"]["pdf_sha256"],
            "evidence_sha256": _sha256_file(os.path.join(target, EVIDENCE_REL)),
            "pdf_reproducible": staged["render"]["pdf_reproducible"],
            "revision_seq": revision_seq, "revision_of": revision_of,
            "cleanup_transaction_sha256": cleanup_tx_sha,
            **_delivery_bindings(delivered),
        })
        _maybe_fail(fail_point, "after_revision_terminal_before_cleanup")
        run_unified_cleanup(approval, target, None, digest, fail_point)
        return {"target": target, "revision_seq": revision_seq, "receipt": staged["receipt"]}


def render_again(plan_path, approval_path, input_root, when=None, fail_point=None,
                 synthetic_export_evaluation=False, activation_authority_root=None):
    """A rerender is a governed attempt: render evidence may change; the guide record may not."""
    emit, approval, digest, world, profile, print_profile = _verify_world(
        plan_path, approval_path, input_root,
        synthetic_export_evaluation=synthetic_export_evaluation,
        activation_authority_root=activation_authority_root)
    target = os.path.abspath(str(approval.get("target_root")))
    aid = approval.get("approval_id")
    with _ApprovalLock(aid):
        emit, approval, digest, world, profile, print_profile = _verify_world(
            plan_path, approval_path, input_root,
            synthetic_export_evaluation=synthetic_export_evaluation,
            activation_authority_root=activation_authority_root)
        ledger = load_ledger(aid)
        _settle_dangling(approval, target, ledger, when, fail_point=fail_point,
                         plan_digest=digest)
        ledger = load_ledger(aid)
        receipt, delivery_problem = _recognize_complete(target, approval, ledger)
        if receipt is None:
            _refuse("a rerender re-creates the preview of this approval's produced guide; the "
                    "standing tree does not verify against the recorded history")
        if delivery_problem is not None:
            survey = _destination_survey(target, approval, ledger)
            if survey["state"] != "ours":
                _refuse("STOP AND FLAG: the standing delivered PDF is not the one this approval "
                        "recorded (%s) — a rerender replaces only its own previous delivery, and a "
                        "foreign or edited destination is never overwritten; a human inspects %s"
                        % (delivery_problem, survey["destination"]))
        binding = _latest_pdf_binding(ledger)
        preview = os.path.join(target, PDF_NAME)
        if binding is not None:
            # PDF integrity is mandatory whether the recorded production was reproducible or not:
            # reproducibility controls expectations for a REBUILT preview, never verification of
            # the stored one.
            if not os.path.isfile(preview) or \
                    _sha256_file(preview) != binding.get("pdf_sha256"):
                _refuse("a preview mutated outside the approved lifecycle is refused for human "
                        "inspection, never silently re-rendered over")
        _predelivery_guard(target, approval, ledger)
        doc = _load_yaml(os.path.join(target, GUIDE_RECORD_REL), "the frozen guide record")
        # (0.2.0) the whole toolchain before the rerender begins (see produce)
        _preflight_toolchain(print_profile)
        rid = _run_id(aid, ledger)
        _append_event(aid, {"event": "attempt_started", "run_id": rid, "mode": "rerender",
                            "at": _now(when), "plan_digest": digest, "target_root": target})
        tx_path = os.path.join(target, RENDER_TX_REL)
        scratch = os.path.join(target, RENDER_SCRATCH_REL)
        try:
            # A rerender re-prints the STANDING composed presentation: the approved guide record
            # and its composed bytes are never re-derived here, so a rerender can change render
            # evidence and nothing else.
            with open(os.path.join(target, HTML_NAME), encoding="utf-8") as fh:
                standing_html = fh.read()
            # PHASE ONE, BEFORE THE FIRST PRIVATE BYTE IS PRINTED (V01-009). A rerender's target is
            # a standing package, not disposable staging, so its scratch needs its own durable
            # ownership record. This bracket IS that record: a hard kill anywhere inside the render
            # leaves a governed marker naming exactly where the private HTML, both PDFs, and the
            # browser profile live, and settlement removes them attributably instead of a filename
            # prefix being trusted.
            # THE EXACT RECORD IS SERIALIZED ONCE, and both the completion of its atomic write
            # and its exact expected digest are retained (V01-011): the failure handler below may
            # settle only over THESE bytes, never over whatever now parses at the path.
            bracket_sha = None
            bracket_sha = _write_exact_record(tx_path, _render_tx_record(aid, rid, "rendering"),
                                              "this run's rendering bracket")
            render = render_document(standing_html, print_profile, scratch_root=scratch,
                                     fail_point=fail_point,
                                     calm_expect=tfmt.calm_render_expectations(doc, profile))
        except WeeklyInstructorGuideError:
            # THE BRACKET OUTLIVES ITS SCRATCH (V01-010). Independent review reproduced the
            # inversion this replaces: the render seam's fail-closed `finally` raises PARTIAL
            # CLEANUP precisely when the private scratch could NOT be fully removed, and this
            # handler then deleted the rendering-phase bracket — the only durable record NAMING
            # that scratch — and appended an attempt_failed event claiming both were removed.
            # Instructor-facing bytes were left standing with their ownership record erased and
            # the history asserting the opposite.
            if os.path.lexists(scratch):
                # Scratch still stands, wholly or partly. The bracket is the ownership record a
                # re-entry needs, so it is left EXACTLY as written and NO terminal is appended:
                # the run stays dangling, and settlement finishes it truthfully once the
                # obstruction clears — remove the attributed scratch, verify absence, remove the
                # exact bracket, append exactly one truthful attempt_failed.
                raise
            # Scratch is verified absent, so this attempt may settle itself — but only over its
            # own EXACT bracket bytes (V01-011). The V01-010 handler validated grammar, run, and
            # state, which a same-run REWRITTEN bracket still passes; and it used isfile(), so a
            # known-written bracket that had been deleted or replaced by a non-regular entry was
            # reported as "no bracket was written". Exactness now means: the write completed, the
            # path lexically stands, it is a direct regular non-link file, it hashes to the exact
            # retained digest, it parses as this approval / run / rendering state and names this
            # kernel's scratch identity — and the digest is rechecked immediately before the
            # unlink. Anything else STOPs AND FLAGs with NO terminal appended.
            if bracket_sha is None and os.path.lexists(tx_path):
                # THE WRITE DID NOT VERIFY AND BYTES STAND (V01-012): "no bracket was written" is
                # true only when the atomic write genuinely never completed, and these bytes are
                # exactly the unverified ones — no cleanup, no terminal, human inspection.
                _refuse("STOP AND FLAG: the rendering bracket write did not verify and bytes "
                        "stand at %s — they carry no authority, nothing was removed, and no "
                        "terminal was appended; a human inspects them" % tx_path)
            if bracket_sha is not None:
                if not os.path.lexists(tx_path):
                    _refuse("STOP AND FLAG: this run's rendering bracket was written and is now "
                            "ABSENT — a known-written ownership record vanished outside the "
                            "lifecycle; nothing was removed or appended, and a human inspects %s"
                            % target)
                _assert_not_link_backed(tx_path, "this run's rendering bracket")
                if not os.path.isfile(tx_path):
                    _refuse("STOP AND FLAG: this run's rendering bracket at %s is no longer a "
                            "regular file — nothing was removed or appended, and a human "
                            "inspects it" % tx_path)
                standing_sha = _sha256_file(tx_path)
                if standing_sha != bracket_sha:
                    _refuse("STOP AND FLAG: this run's rendering bracket now hashes to %s.. and "
                            "the bytes this run wrote hash to %s.. — a rewritten bracket, even a "
                            "same-run plausible one, is never deleted; nothing was removed or "
                            "appended, and a human inspects it"
                            % (standing_sha[:12], str(bracket_sha)[:12]))
                standing = _load_yaml(tx_path, "the render transaction marker")
                errs = rr_check.validate_transaction(standing, aid)
                bad = (errs or str(standing.get("run_id")) != str(rid)
                       or standing.get("state") != "rendering"
                       or standing.get("scratch_root") != RENDER_SCRATCH_REL.replace(chr(92), "/"))
                if bad:
                    _refuse("STOP AND FLAG: the rerender failed and the render bracket standing "
                            "at %s is not this run's own `rendering` record (%s) — nothing was "
                            "removed or appended, and a human inspects it"
                            % (tx_path, errs[0] if errs else
                               "it names run %r / state %r and this run is %r / rendering"
                               % (standing.get("run_id"), standing.get("state"), rid)))
                if _sha256_file(tx_path) != bracket_sha:
                    _refuse("STOP AND FLAG: the rendering bracket changed between verification "
                            "and removal — it is never removed; a human inspects it")
                _make_writable(tx_path)
                os.unlink(tx_path)
            _append_event(aid, {"event": "attempt_failed", "run_id": rid, "at": _now(when),
                                "detail": "the rerender failed before any swap; the standing "
                                          "preview is unchanged, this attempt's private render "
                                          "scratch was verified absent%s" % (
                                              ", and its exact verified rendering-phase bracket "
                                              "was removed" if bracket_sha is not None else
                                              ", and no bracket write had completed")})
            raise
        staged = os.path.join(target, STAGED_PREVIEW_REL)
        staged_ev = os.path.join(target, STAGED_EVIDENCE_REL)
        with open(staged, "wb") as fh:
            fh.write(render["pdf_bytes"])
        _write_atomic(staged_ev, _dump_yaml(_evidence_record(render)))
        displaced_sha = _sha256_file(preview) if os.path.isfile(preview) else None
        # PHASE TWO: the staged preview and evidence now exist, so their digests are real. The
        # transaction's identity is precomputed from the INTENDED serialized bytes (V01-012).
        render_tx_sha = _write_exact_record(tx_path, _render_tx_record(
            aid, rid, "swapping", staged_pdf=render["pdf_sha256"],
            displaced_pdf=displaced_sha, evidence=_sha256_file(staged_ev)),
            "this run's swapping transaction")
        _maybe_fail(fail_point, "rr_after_marker")
        os.replace(preview, os.path.join(target, PREVIOUS_PREVIEW_REL))
        os.replace(staged, preview)
        os.replace(staged_ev, os.path.join(target, EVIDENCE_REL))
        _maybe_fail(fail_point, "rr_after_swap")
        delivered = _deliver_clean_pdf(target, approval, ledger, "rerender", rid,
                                       plan_digest=digest, fail_point=fail_point)
        _maybe_fail(fail_point, "rr_after_delivery_before_terminal")
        _verify_delivered_before_terminal(target, approval, ledger, rid, "rerender", digest)
        # INTENDED BYTES OR NOTHING (V01-012): the swapping transaction is re-hashed immediately
        # before the rerendered terminal binds it; absence, a link, a non-regular entry, or
        # changed bytes refuse with NO terminal appended.
        if _BEFORE_TERMINAL_BIND[0] is not None:
            _BEFORE_TERMINAL_BIND[0](tx_path)
        if not os.path.lexists(tx_path):
            _refuse("STOP AND FLAG: the swapping transaction vanished before its terminal — no "
                    "terminal was appended; a human inspects %s" % target)
        _assert_not_link_backed(tx_path, "the swapping transaction")
        if not os.path.isfile(tx_path) or _sha256_file(tx_path) != render_tx_sha:
            _refuse("STOP AND FLAG: the swapping transaction is not the exact bytes this run "
                    "serialized — no terminal was appended, and a human inspects %s" % tx_path)
        _append_event(aid, {
            "event": "rerendered", "run_id": rid, "at": _now(when),
            "evidence_sha256": _sha256_file(os.path.join(target, EVIDENCE_REL)),
            "pdf_sha256": render["pdf_sha256"],
            "pdf_reproducible": render["pdf_reproducible"],
            "render_transaction_sha256": render_tx_sha,
            **_delivery_bindings(delivered),
        })
        _maybe_fail(fail_point, "rr_after_terminal_before_cleanup")
        run_unified_cleanup(approval, target, None, digest, fail_point)
        return {"target": target, "pdf_sha256": render["pdf_sha256"],
                "pdf_reproducible": render["pdf_reproducible"]}


# ---------------------------------------------------------------------------------------------------
# synthetic fixtures for checker self-tests (in-memory; no compile, no file)
# ---------------------------------------------------------------------------------------------------

FIXTURES = os.path.join(ROOT, "examples", "weekly_instructor_guide_fixtures")


def _load_fixture_yaml(rel):
    with open(os.path.join(FIXTURES, rel), encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def synthetic_clean_plan_for_document():
    """The checker self-tests' in-memory resolved plan (structural placeholder digests; the
    dedicated validator exercises real byte binding in its isolated world)."""
    return plan_check._clean_fixture()


def synthetic_clean_projection_for_document():
    return _load_fixture_yaml(os.path.join("projections", "projection.week05.clean.yml"))


def synthetic_clean_document():
    """The committed clean document fixture, bound to the in-memory clean plan's identity."""
    doc = _load_fixture_yaml("guide_document.week05.yml")
    doc.pop("expect_error_contains", None)
    plan = plan_check._clean_fixture()
    digest = plan_digest(plan)
    doc["plan_ref"] = "plan.weekly_guide.resolved.%s.yml" % digest[:12]
    doc["plan_digest"] = digest
    return doc


def synthetic_package_for_self_test(root, when="2099-09-02T09:00:00"):
    """A coherent package WITHOUT a render: the PDF is a labeled synthetic stub whose hashes
    agree, so the package checker's self-test exercises tree closure without a print engine. The
    variant world carries an honest not_applicable projection, so every projection-conditional
    role is absent exactly as the profile's conditions demand."""
    profile = profile_check.load_canonical()
    print_profile = print_check.load_canonical()
    plan = plan_check._clean_fixture()
    sources = dict(plan["sources"])
    sources["assessment_projection"] = {"status": "not_applicable",
                                        "reason": "self-test package carries no graded work"}
    plan["sources"] = sources
    plan["omissions"] = [{"what": "assessment planning metadata",
                          "reason": "self-test package carries no graded work"}]
    plan["profile"] = {
        "ref": profile.get("id"), "template_kind": PROFILE_KIND,
        "version": str(profile.get("version")),
        "record_path": "template_profiles/instructor_guide.weekly_guide.yml",
        "record_sha256": _sha256_file(os.path.join(
            ROOT, "template_profiles", "instructor_guide.weekly_guide.yml")),
    }
    plan["print_profile"] = {
        "ref": print_profile.get("id"), "template_kind": PRINT_PROFILE_KIND,
        "version": str(print_profile.get("version")),
        "record_path": "template_profiles/instructor_guide.weekly_guide_print.yml",
        "record_sha256": _sha256_file(os.path.join(
            ROOT, "template_profiles", "instructor_guide.weekly_guide_print.yml")),
    }
    # V01-019: the two pins above are patched to the LIVE profile versions, so the durable
    # default-authority binding must be patched with them. Deriving the standing versions FROM the
    # pins rather than restating them is the point — the plan checker refuses a default_authority
    # whose standing selection and profile pin disagree, and a fixture that restated them would
    # silently drift out of agreement the next time either profile version moves.
    plan["default_authority"] = dict(
        plan["default_authority"],
        content_profile={"profile": plan["profile"]["ref"],
                         "version": plan["profile"]["version"],
                         "record": plan["profile"]["record_path"],
                         "sha256": plan["profile"]["record_sha256"]},
        print_profile={"profile": plan["print_profile"]["ref"],
                       "version": plan["print_profile"]["version"],
                       "record": plan["print_profile"]["record_path"],
                       "sha256": plan["print_profile"]["record_sha256"]})
    digest = plan_digest(plan)

    doc = _load_fixture_yaml("guide_document.week05.yml")
    doc.pop("expect_error_contains", None)
    doc["plan_ref"] = "plan.weekly_guide.resolved.%s.yml" % digest[:12]
    doc["plan_digest"] = digest
    doc["roles"] = [r for r in doc["roles"]
                    if r.get("role_id") not in ("assessment_overview",
                                                "meeting_assessment_reference")]
    doc.pop("assessment_refs", None)

    approval = {
        "schema_type": APPROVAL_SCHEMA,
        "approval_id": _approval_id_for(plan["plan_id"], digest),
        "course_title": plan["course"]["title"], "week_label": "Week 5",
        "plan_ref": doc["plan_ref"],
        "plan_digest": digest,
        "summary_ref": "approval_summary.%s.md" % digest[:12],
        "summary_sha256": "b" * 64,
        "target_root": plan["target_root"],
        "delivery_pdf_target": plan["delivery"]["clean_pdf_path"],
        "approved_by": "Casey Quill",
        "recorded_by": DEFAULT_RECORDER,
        "approved_on": "2099-09-02", "decision_source": "direct_human_approval",
        "approval_question": APPROVAL_QUESTION, "response": appr_check.RESPONSE,
        "scope": appr_check.SCOPE, "covers": list(appr_check.COVERS),
        "grants_no_authority": {k: False for k in appr_check.NO_AUTHORITY_KEYS},
    }
    os.makedirs(os.path.join(root, STATE_DIR), exist_ok=True)
    _write_atomic(os.path.join(root, FROZEN_PLAN_REL), _dump_yaml(plan))
    _write_atomic(os.path.join(root, FROZEN_APPROVAL_REL), _dump_yaml(approval))
    _write_atomic(os.path.join(root, GUIDE_RECORD_REL), _dump_yaml(doc))
    _write_atomic(os.path.join(root, PROJECTION_REL), _dump_yaml({
        "schema_type": PROJECTION_SCHEMA + "_status", "status": "not_applicable",
        "reason": "self-test package carries no graded work", "essential": False,
        "note": "no projection artifact was bound; this honest status record stands where one would"}))
    md = compose_markdown(doc, profile, plan=plan)
    _write_atomic(os.path.join(root, MD_NAME), md)
    html = compose_html(doc, profile, print_profile, plan=plan)
    _write_atomic(os.path.join(root, HTML_NAME), html)
    pdf_bytes = ("%PDF-1.4\n% synthetic self-test stub - no print ran\n" + "x" * 300).encode("ascii")
    with open(os.path.join(root, PDF_NAME), "wb") as fh:
        fh.write(pdf_bytes)
    render = {"markdown_sha256": _sha256_bytes(md.encode("utf-8")),
              "html_sha256": _sha256_bytes(html.encode("utf-8")),
              "pdf_sha256": _sha256_bytes(pdf_bytes), "n_pages": 5, "pdf_reproducible": False,
              "toolchain": {"renderer": SYNTHETIC_TOOLCHAIN_NOTE},
              "input_root": "synthetic-self-test", "pdf_bytes": pdf_bytes}
    _write_atomic(os.path.join(root, EVIDENCE_REL), _dump_yaml(_evidence_record(render)))
    governed = _governed_digest(root)
    receipt = _receipt_record(approval, digest, "initial", 0, None, governed, render, when)
    _write_atomic(os.path.join(root, RECEIPT_REL), _dump_yaml(receipt))
    _write_atomic(os.path.join(root, REPORT_REL), compose_run_report(doc, plan, receipt, profile))
    return {"plan": plan, "approval": approval, "doc": doc, "receipt": receipt,
            "governed": governed, "profile": profile, "print_profile": print_profile}
