#!/usr/bin/env python3
"""check:instructor_guide_program_package — one produced program tree, closed and reconciled.

CANDIDATE checker of the Instructor Guide Program kernel v0.1 (operating-session proposal,
mission CURR-INSTRUCTOR-GUIDE-PROGRAM-KERNEL-V01-001). Validates one produced program tree at
the PARENT level against contract:instructor_guide_program_package: closed membership in both
directions over files AND directories (including empty ones), the five exact parent records
with the frozen plan and approval validating under their own checks, the manifest's exact
two-fold reconciliation against the frozen inventory, per-produce child BINDING through the
child's canonical receipt (identity only — child interiors are the child contracts'
jurisdiction, and a parent that walked them would be the second document kernel this family
forbids), the honest three-state child classification (intact /
child_revised_since_program_completion / child_broken — the middle state is a reported fact,
never an error), the deterministic run-report recomposition, the incomplete-marker posture, and
the parent-record privacy screens through the shared cores. Evidence, not certification.
Exit 0 = clean. Writes nothing.
"""
import argparse
import copy
import hashlib
import os
import re
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import polish_workbench as wb  # noqa: E402  (THE canonical digest primitive)
import _weekly_instructor_guide as wig  # noqa: E402  (THE canonical ancestry/kind mechanism)
import _weekly_instructor_guide_screens as screens  # noqa: E402
import check_instructor_guide_program_approval_structure as pappr  # noqa: E402
import check_instructor_guide_program_plan_structure as pplan  # noqa: E402
import check_instructor_guide_program_runtime_records as prr  # noqa: E402
import check_weekly_instructor_guide_runtime_records as wrr  # noqa: E402

CHECK_ID = "check:instructor_guide_program_package"

MANIFEST_SCHEMA = "instructor_guide_program_manifest"
MANIFEST_KEYS = ("schema_type", "program_kernel_version", "approval_id", "plan_digest",
                 "counts", "weeks")
COUNT_KEYS = ("produce", "no_instruction", "hold", "defer")
ENTRY_KEYS_PRODUCE = ("week", "disposition", "outcome", "meeting_count", "child")
ENTRY_KEYS_OTHER = ("week", "disposition", "outcome", "meeting_count", "reason")
CHILD_KEYS = ("plan_id", "plan_ref", "plan_digest", "approval_id", "target_rel",
              "delivery_dir_rel", "delivery_pdf_rel", "observed_at_completion")
OBSERVED_KEYS = ("receipt_sha256", "governed_digest", "pdf_sha256", "delivered_pdf_sha256",
                 "revision_seq")
OUTCOME_FOR = {"produce": "produced", "no_instruction": "no_instruction", "hold": "held",
               "defer": "deferred"}

STATE_DIRNAME = "_state"
PROGRAM_STATE = "instructor_guide_program"
RECORDS_DIRNAME = "records"
MARKER_NAME = "incomplete.yml"
STAGING_NAME = "records.staging"
RECORD_NAMES = ("approved_program_plan.yml", "program_approval_record.yml",
                "program_manifest.yml", "program_receipt.yml", "program_run_report.md")
# (CURR-GUIDE-V02-ASSESSMENT-HARDEN-001) optional: the portable completion history, an exact copy of
# the attempt history as it stood when the program's terminal was appended
COMPLETION_HISTORY_NAME = "program_completion_history.yml"
OPTIONAL_RECORD_NAMES = (COMPLETION_HISTORY_NAME,)
CHILD_RECEIPT_REL = os.path.join("_state", "weekly_instructor_guide", "production_receipt.yml")

SHA256_RX = re.compile(r"^[0-9a-f]{64}$")
WIGA_RX = re.compile(r"^wiga-[a-z0-9][a-z0-9.-]{2,80}$")
# Any absolute, drive-qualified, UNC, or _state-bearing path shape inside a parent record leaf.
# Parent records carry program-relative and delivery-root-relative paths ONLY; the two absolute
# roots live in the frozen plan's own two declared fields, exempted by field name below.
#
# REPAIRED AT V01-009. The UNC branch was a bare two-backslash run, which is ALSO LaTeX's row and
# line separator. So a frozen plan quoting a .tex syllabus verbatim — the exact evidence V01-007
# admits precisely so that no syllabus is edited to satisfy a parser — refused as though its table
# rows were network paths, and refused only at package validation, after every child guide had
# already been produced and delivered. A UNC path must LOOK like one: two backslashes, a host, one
# separator, and a share. Two backslashes beside a space, a newline, a bracket, a star, or another
# backslash are punctuation in a document, not a root.
#
# WIDENED AT V01-009A, in three places, after review found the V01-009 shape too narrow in exactly
# the direction that matters — a screen that under-refuses:
#   * the POSIX branch demanded a trailing slash on every segment, so "/etc" and "/file.txt" passed
#     as though they were relative. The contract says ANY absolute path, and a leading slash IS the
#     root; a relative parent-record path never starts with one. The branch is now the honest "^/".
#   * the UNC separator was backslash-only, so the mixed form "\\server/share" — which Windows
#     resolves exactly like the backslash form — passed. Either separator now roots it.
#   * "\\?\UNC\server\share" passed, because "?" is not a host character and no branch described a
#     Windows extended or device root. "\\?\" and "\\.\" are now their own branch. ("\\?\C:\..."
#     was already caught, but by the drive-qualified branch, which is luck rather than intent.)
# Drive-qualified detection is UNCHANGED: `evidence` is screened exactly as every other leaf, and the
# caller exempts the two declared roots by name and, since 2026-12-16 (CURR-HARNESS-V1-FINAL-TIDY-001),
# one more leaf from THIS test only: the approval's `response_verbatim`, the human's own quoted reply.
ABS_LEAF_RX = re.compile(
    r"(?:\b[A-Za-z]:[\\/]"                          # drive-qualified: C:\... or C:/...
    r"|\\\\[?.]\\"                                  # Windows extended/device root: \\?\ or \\.\
    r"|\\\\[A-Za-z0-9._-]+[\\/][A-Za-z0-9._$-]+"    # UNC: \\server\share or \\server/share
    r"|^/)")                                        # POSIX absolute: any leading slash


def _sha_bytes(data):
    return hashlib.sha256(data).hexdigest()


def _sha_file(path):
    with open(path, "rb") as fh:
        return _sha_bytes(fh.read())


def _chain_problem(base, rel, what):
    """REPAIR B (V01-002): THE canonical ancestry-closed chain classification, surfaced as this
    checker's problem string. The first link/reparse-backed or wrong-kind component is the
    problem, and nothing at or beneath it is stat-ed, opened, hashed, or walked."""
    try:
        problem, kind = wig._chain_classify(base, rel)
    except wig.WeeklyInstructorGuideError as e:
        return str(e), None
    if problem:
        return ("%s — %s; nothing at or beneath it was read" % (what, problem)), None
    return None, kind


def _guarded_load(base, rel, what, errs):
    """Chain-classify, require an ordinary regular file, then read and parse — and return the
    RAW BYTES beside the parse, so digest checks measure exactly what stood."""
    problem, kind = _chain_problem(base, rel, what)
    if problem:
        errs.append(problem)
        return None, None
    if kind != "file":
        errs.append("%s stands as %s, not an ordinary regular file" % (what, kind))
        return None, None
    try:
        with open(os.path.join(base, rel), "rb") as fh:
            raw = fh.read()
        return yaml.safe_load(raw.decode("utf-8")), raw
    except (OSError, yaml.YAMLError, UnicodeDecodeError) as e:
        errs.append("%s is unreadable or malformed: %s" % (what, str(e).splitlines()[0]))
        return None, None


def completion_history_problems(records_dir, approval_id, manifest_sha, receipt_sha):
    """The OPTIONAL portable completion history: absent is fine (a program produced before it was
    introduced carries none); present, it must be an ordinary file whose hash chain verifies for this
    approval and whose last program_produced terminal binds the standing manifest and receipt."""
    what = "the portable completion history"
    problem, kind = _chain_problem(records_dir, COMPLETION_HISTORY_NAME, what)
    if problem:
        return [problem]
    if kind == "absent":
        return []
    errs = []
    history, _raw = _guarded_load(records_dir, COMPLETION_HISTORY_NAME, what, errs)
    if errs or history is None:
        return errs or ["%s is empty" % what]
    for p in prr.verify_ledger(history, approval_id):
        errs.append("%s: %s" % (what, p))
    if errs:
        return errs
    terminal = None
    for e in reversed(history.get("events") or []):
        if isinstance(e, dict) and e.get("event") == "program_produced":
            terminal = e
            break
    if terminal is None:
        return ["%s carries no program_produced terminal" % what]
    if terminal.get("manifest_sha256") != manifest_sha or \
            terminal.get("receipt_sha256") != receipt_sha:
        return ["the standing records do not hash to %s's terminal bindings (manifest %s.. vs bound "
                "%s..; receipt %s.. vs bound %s..)" % (what, manifest_sha[:12],
                                                       str(terminal.get("manifest_sha256"))[:12],
                                                       receipt_sha[:12],
                                                       str(terminal.get("receipt_sha256"))[:12])]
    return []


def _string_leaves(node, path=""):
    if isinstance(node, dict):
        for k, v in node.items():
            yield from _string_leaves(v, "%s.%s" % (path, k) if path else str(k))
    elif isinstance(node, list):
        for i, v in enumerate(node):
            yield from _string_leaves(v, "%s[%d]" % (path, i))
    elif isinstance(node, str):
        yield path, node


def _screen_parent_record(record, what, errs, exempt_fields=(), path_allowed=()):
    """The parent-record privacy screen: no absolute path beyond the exempted declared roots,
    no email/phone shape, no student-data carrier — through the shared cores, never a second
    lexicon. `exempt_fields` names fields no test reads; `path_allowed` names the full path of a
    leaf that may name a folder and still meets every other test."""
    for path, leaf in _string_leaves(record):
        field = path.split(".")[-1].split("[")[0]
        if field in exempt_fields:
            continue
        if path not in path_allowed and ABS_LEAF_RX.search(leaf):
            errs.append("%s carries an absolute or drive-qualified path shape at %s — parent "
                        "records carry program-relative and delivery-root-relative paths only, "
                        "and the two roots are declared once in the frozen plan"
                        % (what, path))
        low = " " + " ".join(leaf.lower().split()) + " "
        for tok in screens.STUDENT_DATA_TOKENS:
            if re.search(r"(?<![a-z0-9])%s(?![a-z0-9])" % re.escape(tok), low):
                errs.append("%s carries the student-data token %r at %s" % (what, tok, path))
        if screens.EMAIL_RX.search(leaf):
            errs.append("%s carries an email-address shape at %s" % (what, path))
        if screens.PHONE_RX.search(leaf):
            errs.append("%s carries a phone-number shape at %s" % (what, path))


def plan_screen_problems(plan, what="the frozen plan"):
    """The parent-record screen of one program plan. The kernel asks it when a plan is resolved and
    `validate_path` asks it when the program closes, so a plan that could not close is refused before
    anyone approves it."""
    errs = []
    _screen_parent_record(plan, what, errs, exempt_fields=("target_root", "clean_pdf_root"))
    return errs


def approval_screen_problems(approval, what="the frozen approval"):
    """The parent-record screen of one program approval, the same when it is recorded and when the
    program closes. The human's own quoted reply may name a folder ("save them in D:/guides"): it is
    quoted, never reworded, and no harness step reads a path from it. Student data, an email address
    or a phone number in it still refuses, and so does a path in any other field."""
    errs = []
    _screen_parent_record(approval, what, errs, exempt_fields=("target_root", "delivery_root"),
                          path_allowed=("response_verbatim",))
    return errs


def validate_manifest(manifest, frozen_plan=None):
    """Manifest shape, and — when the frozen plan is in hand — the exact two-fold
    reconciliation against its inventory."""
    errs = []

    def err(msg):
        errs.append(msg)

    if not isinstance(manifest, dict):
        return ["the program manifest is not a mapping"]
    for k in manifest:
        if str(k) not in MANIFEST_KEYS:
            err("the manifest carries unknown field %r; the grammar is closed" % k)
    if manifest.get("schema_type") != MANIFEST_SCHEMA:
        err("manifest schema_type must be %s (found %r)"
            % (MANIFEST_SCHEMA, manifest.get("schema_type")))
    if str(manifest.get("program_kernel_version")) != prr.PROGRAM_KERNEL_VERSION:
        err("manifest program_kernel_version %r is not %r"
            % (manifest.get("program_kernel_version"), prr.PROGRAM_KERNEL_VERSION))
    if not SHA256_RX.match(str(manifest.get("plan_digest") or "")):
        err("manifest plan_digest must be 64 lowercase hex")
    counts = manifest.get("counts")
    if not isinstance(counts, dict) or sorted(counts) != sorted(COUNT_KEYS):
        err("manifest counts must be exactly {%s}" % ", ".join(COUNT_KEYS))
        counts = {}
    weeks = manifest.get("weeks")
    if not isinstance(weeks, list) or not weeks:
        err("manifest weeks must be a non-empty list")
        return errs
    tallies = {k: 0 for k in COUNT_KEYS}
    for i, e in enumerate(weeks):
        where = "manifest week %r" % (e.get("week") if isinstance(e, dict) else i + 1)
        if not isinstance(e, dict):
            err("manifest entry %d is not a mapping" % (i + 1))
            continue
        disp = e.get("disposition")
        if disp not in COUNT_KEYS:
            err("%s disposition %r is outside the vocabulary — failed is an attempt outcome, "
                "and no manifest is written while a failure stands" % (where, disp))
            continue
        tallies[disp] += 1
        allowed = ENTRY_KEYS_PRODUCE if disp == "produce" else ENTRY_KEYS_OTHER
        for k in e:
            if str(k) not in allowed:
                err("%s carries unknown field %r; the grammar is closed" % (where, k))
        if e.get("outcome") != OUTCOME_FOR[disp]:
            err("%s outcome %r does not correspond to disposition %r"
                % (where, e.get("outcome"), disp))
        if disp == "produce":
            child = e.get("child")
            if not isinstance(child, dict):
                err("%s binds no child" % where)
                continue
            for k in child:
                if str(k) not in CHILD_KEYS:
                    err("%s.child carries unknown field %r" % (where, k))
            for k in CHILD_KEYS:
                if child.get(k) is None:
                    err("%s.child is missing %s" % (where, k))
            if child.get("approval_id") is not None and \
                    not WIGA_RX.match(str(child.get("approval_id") or "")):
                err("%s.child.approval_id %r is outside the wiga- vocabulary"
                    % (where, child.get("approval_id")))
            obs = child.get("observed_at_completion")
            if not isinstance(obs, dict) or sorted(obs) != sorted(OBSERVED_KEYS):
                err("%s.child.observed_at_completion must be exactly {%s}"
                    % (where, ", ".join(OBSERVED_KEYS)))
            else:
                for k in ("receipt_sha256", "governed_digest", "pdf_sha256",
                          "delivered_pdf_sha256"):
                    if not SHA256_RX.match(str(obs.get(k) or "")):
                        err("%s.child.observed_at_completion.%s must be 64 lowercase hex"
                            % (where, k))
                rs = obs.get("revision_seq")
                if not isinstance(rs, int) or isinstance(rs, bool) or rs < 0:
                    err("%s.child.observed_at_completion.revision_seq must be a non-negative "
                        "integer" % where)
        else:
            if not str(e.get("reason") or "").strip():
                err("%s states no reason" % where)
    for k in COUNT_KEYS:
        if counts.get(k) != tallies[k]:
            err("manifest counts.%s is %r and the entries tally %d — reconciliation is exact, "
                "by count" % (k, counts.get(k), tallies[k]))

    if isinstance(frozen_plan, dict):
        inv = {e.get("week"): e for e in (frozen_plan.get("week_inventory") or [])
               if isinstance(e, dict)}
        man = {e.get("week"): e for e in weeks if isinstance(e, dict)}
        if sorted(inv) != sorted(man):
            err("the manifest's week set %s does not equal the frozen plan's inventory %s — "
                "reconciliation is exact, by identity" % (sorted(man), sorted(inv)))
        for wk in sorted(set(inv) & set(man)):
            pe, me = inv[wk], man[wk]
            if pe.get("disposition") != me.get("disposition"):
                err("week %s: the manifest says %r and the frozen plan says %r — an outcome "
                    "never re-dispositions a week"
                    % (wk, me.get("disposition"), pe.get("disposition")))
                continue
            if pe.get("disposition") == "produce":
                pc, mc = pe.get("child") or {}, me.get("child") or {}
                for k in ("plan_id", "plan_ref", "plan_digest", "target_rel",
                          "delivery_dir_rel", "delivery_pdf_rel"):
                    if pc.get(k) != mc.get(k):
                        err("week %s: the manifest's child %s %r does not equal the frozen "
                            "plan's %r" % (wk, k, mc.get(k), pc.get(k)))
            else:
                if str(pe.get("reason")) != str(me.get("reason")):
                    err("week %s: the manifest's reason does not equal the frozen plan's — "
                        "reasons are carried exactly" % wk)
        if manifest.get("plan_digest") is not None and frozen_plan is not None:
            want = wb.canonical_digest({k: v for k, v in frozen_plan.items()
                                        if not str(k).startswith("_")})
            if manifest.get("plan_digest") != want:
                err("the manifest binds plan digest %s.. and the frozen plan digests to %s.."
                    % (str(manifest.get("plan_digest"))[:12], want[:12]))
    _screen_parent_record(manifest, "the manifest", errs)
    return errs


# The Warnings line of every run report. CURRENT is what the kernel writes since 2026-09-10
# (CURR-IGP-EVIDENCE-POSTURE-V01-001): a statement about the kernel's validation scope that
# claims nothing about execution history. LEGACY is the line every package produced before
# that date carries; it asserted a history ("no real-course run has occurred") that stopped
# being true with the 2026-08-30 pilots. The recomposition below admits exactly these two
# compositions and nothing else, so earlier packages stay valid and an edited report still
# refuses.
CURRENT_WARNING_LINE = ("- All lifecycle-validation evidence behind this kernel is "
                        "synthetic-fixture evidence; that is a statement about validation "
                        "scope, not about this program, whose real-course status is a "
                        "matter of its own approval record.")
LEGACY_WARNING_LINE = ("- All lifecycle evidence behind this kernel is synthetic-fixture "
                       "evidence; no real-course run has occurred or is authorized.")


def compose_program_report(frozen_plan, manifest):
    """THE deterministic run report: recomposed from the frozen plan and the manifest alone, so
    an edited heading, an omitted section, or a falsified line is visible to this check rather
    than only to a careful reader. No timestamps, no environment, no free prose."""
    lines = []
    course = (frozen_plan.get("course") or {})
    lines.append("# Instructor Guide Program run report - %s (%s)"
                 % (course.get("title"), course.get("term")))
    lines.append("")
    lines.append("## Changed files")
    for e in manifest.get("weeks") or []:
        if e.get("disposition") != "produce":
            continue
        c = e.get("child") or {}
        lines.append("- %s/ (one complete private weekly guide package, week %s)"
                     % (c.get("target_rel"), e.get("week")))
        lines.append("- %s (the clean teacher PDF, week %s, under the approved delivery root)"
                     % (c.get("delivery_pdf_rel"), e.get("week")))
    lines.append("- %s/%s/%s/* (the five parent records)"
                 % (STATE_DIRNAME, PROGRAM_STATE, RECORDS_DIRNAME))
    lines.append("")
    lines.append("## Unresolved issues")
    unresolved = [e for e in (manifest.get("weeks") or [])
                  if e.get("disposition") in ("hold", "defer")]
    if not unresolved:
        lines.append("- None.")
    for e in unresolved:
        lines.append("- Week %s %s: %s" % (e.get("week"), OUTCOME_FOR[e.get("disposition")],
                                           e.get("reason")))
    lines.append("")
    lines.append("## Warnings")
    lines.append(CURRENT_WARNING_LINE)
    lines.append("")
    lines.append("## Gates")
    lines.append("- check:instructor_guide_program_plan_structure: clean at completion "
                 "(evidence, not certification)")
    lines.append("- check:instructor_guide_program_approval_structure: clean at completion "
                 "(evidence, not certification)")
    lines.append("- check:instructor_guide_program_documents: clean at completion "
                 "(evidence, not certification)")
    lines.append("- check:instructor_guide_program_runtime_records: clean at completion "
                 "(evidence, not certification)")
    lines.append("- check:instructor_guide_program_package: clean at completion "
                 "(evidence, not certification)")
    lines.append("")
    lines.append("## Human-reserved decisions")
    lines.append("- Reviewing every produced guide; nothing here is ready to teach from.")
    lines.append("- Producing any held or deferred week (a new plan and a fresh approval).")
    lines.append("- Handing any guide to any person; publication, LMS action, and release.")
    lines.append("- Authorizing any real-course run of this candidate parent.")
    return "\n".join(lines) + "\n"


def _expected_child_target(frozen_plan, target_rel):
    """The child target in THE PLAN'S OWN SPELLING — exactly how derive_child_plan wrote it and
    exactly how the child receipt recorded it, so the weekly receipt authority's raw target
    comparison measures the real binding rather than a re-spelled one."""
    return "%s/%s" % (str(frozen_plan.get("target_root") or "").rstrip("/\\"),
                      str(target_rel or ""))


def _expected_child_delivery(frozen_plan, delivery_pdf_rel):
    root = str((frozen_plan.get("delivery") or {}).get("clean_pdf_root") or "").rstrip("/\\")
    return "%s/%s" % (root, str(delivery_pdf_rel or ""))


def classify_children(root, frozen_plan, manifest):
    """The honest three-state classification per produce week. Returns {week: state} with
    states intact | child_revised_since_program_completion | child_broken. Read-only.

    THE DELIVERED BINDING FOLLOWS THE STANDING PACKAGE, NOT THE PRODUCTION-ERA RECEIPT: a child
    rerender legitimately replaces the package PDF and the delivered PDF while the receipt keeps
    its production-era digests (the weekly family's own V01-008 lesson — terminals follow the
    evidence). So the delivered bytes must equal the standing child package's own PDF, and the
    receipt drives only the intact/revised distinction. EXACT RECOVERY is intact by meaning: a
    recovery-mode receipt at the observed revision_seq is the same governed guide, rebuilt from
    its bound bytes, and reporting it broken would punish the child for a covered act."""
    states = {}
    delivery_root = str((frozen_plan.get("delivery") or {}).get("clean_pdf_root") or "")
    for e in manifest.get("weeks") or []:
        if e.get("disposition") != "produce":
            continue
        wk = e.get("week")
        child = e.get("child") or {}
        obs = child.get("observed_at_completion") or {}
        target_rel = str(child.get("target_rel") or "")
        receipt_rel = "/".join([target_rel] + CHILD_RECEIPT_REL.split(os.sep))
        # REPAIR B: the complete chain classifies clean before the receipt is opened.
        probe = []
        receipt, raw = _guarded_load(root, receipt_rel.replace("/", os.sep),
                                     "week %r's canonical receipt" % wk, probe)
        if probe or receipt is None:
            states[wk] = "child_broken"
            continue
        # REPAIR F: the WEEKLY family's OWN receipt authority, with the exact expected child
        # target in the plan's own spelling — never this checker's subset opinion.
        errs = wrr.validate_receipt(receipt,
                                    expected_target=_expected_child_target(frozen_plan,
                                                                           target_rel))
        if errs:
            states[wk] = "child_broken"
            continue
        if receipt.get("approval_id") != child.get("approval_id") or \
                receipt.get("plan_digest") != child.get("plan_digest"):
            states[wk] = "child_broken"
            continue
        expected_delivery = _expected_child_delivery(frozen_plan,
                                                     child.get("delivery_pdf_rel"))
        if os.path.normcase(os.path.abspath(str(receipt.get("delivery_pdf_target")))) != \
                os.path.normcase(os.path.abspath(expected_delivery)):
            states[wk] = "child_broken"
            continue
        probe = []
        dproblem, dkind = _chain_problem(delivery_root,
                                         str(child.get("delivery_pdf_rel") or "")
                                         .replace("/", os.sep),
                                         "week %r's delivered clean PDF" % wk)
        pproblem, pkind = _chain_problem(os.path.join(root,
                                                      *target_rel.split("/")),
                                         "weekly_instructor_guide.pdf",
                                         "week %r's package PDF" % wk)
        if dproblem or pproblem or dkind != "file" or pkind != "file":
            states[wk] = "child_broken"
            continue
        delivered_sha = _sha_file(os.path.join(
            delivery_root, *str(child.get("delivery_pdf_rel") or "").split("/")))
        package_pdf_sha = _sha_file(os.path.join(root, *target_rel.split("/"),
                                                 "weekly_instructor_guide.pdf"))
        if delivered_sha != package_pdf_sha:
            states[wk] = "child_broken"
            continue
        rs = receipt.get("revision_seq")
        obs_rs = obs.get("revision_seq")
        if _sha_bytes(raw) == obs.get("receipt_sha256"):
            states[wk] = "intact"
        elif isinstance(rs, int) and not isinstance(rs, bool) and \
                isinstance(obs_rs, int) and rs > obs_rs:
            states[wk] = "child_revised_since_program_completion"
        elif rs == obs_rs and receipt.get("mode") == "recovery":
            states[wk] = "intact"
        else:
            states[wk] = "child_broken"
    return states


def validate_path(root, allow_incomplete_marker=False):
    errs = []
    root = os.path.abspath(str(root or ""))
    # REPAIR B at the root: the upward ancestry and the root's own kind classify clean before
    # anything beneath is stat-ed, listed, opened, or hashed.
    try:
        wig._assert_root_not_link_backed(root, "the program root")
    except wig.WeeklyInstructorGuideError as e:
        return [str(e)]
    problem, kind = _chain_problem(os.path.dirname(root), os.path.basename(root),
                                   "the program root")
    if problem:
        return [problem]
    if kind != "dir":
        return ["the program root %r stands as %s, not an ordinary directory" % (root, kind)]
    state_dir = os.path.join(root, STATE_DIRNAME, PROGRAM_STATE)
    records_dir = os.path.join(state_dir, RECORDS_DIRNAME)
    marker_path = os.path.join(state_dir, MARKER_NAME)

    mproblem, mkind = _chain_problem(root, os.path.join(STATE_DIRNAME, PROGRAM_STATE,
                                                        MARKER_NAME),
                                     "the incompleteness marker")
    if mproblem:
        return [mproblem]
    if mkind not in ("absent", "file"):
        return ["the incompleteness marker stands as %s — a link-backed, special, or "
                "wrong-kind marker is never read" % mkind]
    marker_stands = (mkind == "file")
    if marker_stands and not allow_incomplete_marker:
        return ["the incompleteness marker stands — this is an INCOMPLETE private program, "
                "safe to resume; it validates as nothing else, is recognized as nothing else, "
                "and is reported as nothing else while the marker stands"]

    # --- the five parent records, each under the canonical chain guard -----------------------
    for name in RECORD_NAMES:
        problem, rkind = _chain_problem(records_dir, name, "the parent record %s" % name)
        if problem:
            errs.append(problem)
        elif rkind != "file":
            errs.append("the parent record %s stands as %s, not an ordinary regular file"
                        % (name, rkind))
    if errs:
        return errs
    plan, _plan_raw = _guarded_load(records_dir, "approved_program_plan.yml",
                                    "the frozen program plan", errs)
    approval, _appr_raw = _guarded_load(records_dir, "program_approval_record.yml",
                                        "the frozen program approval", errs)
    manifest, _man_raw = _guarded_load(records_dir, "program_manifest.yml",
                                       "the program manifest", errs)
    receipt, _rec_raw = _guarded_load(records_dir, "program_receipt.yml",
                                      "the program receipt", errs)
    if errs or plan is None or approval is None or manifest is None or receipt is None:
        return errs
    for p in pplan.validate_record(plan, resolved=True):
        errs.append("frozen plan: %s" % p)
    for p in pappr.validate_approval(approval):
        errs.append("frozen approval: %s" % p)
    plan_digest = wb.canonical_digest({k: v for k, v in plan.items()
                                       if not str(k).startswith("_")})
    if approval.get("plan_digest") != plan_digest:
        errs.append("the frozen approval binds plan digest %s.. and the frozen plan digests "
                    "to %s.." % (str(approval.get("plan_digest"))[:12], plan_digest[:12]))
    for p in validate_manifest(manifest, frozen_plan=plan):
        errs.append(p)
    if manifest.get("approval_id") != approval.get("approval_id"):
        errs.append("the manifest names approval %r, not the frozen approval's %r"
                    % (manifest.get("approval_id"), approval.get("approval_id")))
    manifest_sha = _sha_file(os.path.join(records_dir, "program_manifest.yml"))
    for p in prr.validate_receipt(receipt, approval_id=approval.get("approval_id"),
                                  plan_digest=plan_digest):
        errs.append("program receipt: %s" % p)
    if receipt.get("manifest_sha256") != manifest_sha:
        errs.append("the program receipt binds manifest digest %s.. and the standing manifest "
                    "hashes to %s.." % (str(receipt.get("manifest_sha256"))[:12],
                                        manifest_sha[:12]))
    with open(os.path.join(records_dir, "program_run_report.md"), encoding="utf-8") as fh:
        standing_report = fh.read()
    want_report = compose_program_report(plan, manifest)
    legacy_report = want_report.replace(CURRENT_WARNING_LINE, LEGACY_WARNING_LINE, 1)
    if standing_report not in (want_report, legacy_report):
        errs.append("the program run report does not equal its deterministic recomposition "
                    "from the frozen plan and the manifest, in the current wording or the "
                    "pre-2026-09-10 warning wording — an edited, omitted, or falsified "
                    "line is a defect, not a variant")
    errs.extend(completion_history_problems(records_dir, approval.get("approval_id"), manifest_sha,
                                            _sha_file(os.path.join(records_dir,
                                                                   "program_receipt.yml"))))
    errs.extend(plan_screen_problems(plan))
    errs.extend(approval_screen_problems(approval))
    _screen_parent_record(receipt, "the program receipt", errs)

    # --- closed membership, both directions, files AND directories ---------------------------
    produce_entries = [e for e in (manifest.get("weeks") or [])
                       if e.get("disposition") == "produce"]
    expected_week_dirs = {str((e.get("child") or {}).get("target_rel") or "").split("/")[-1]
                          for e in produce_entries}
    top = sorted(os.listdir(root))
    for name in top:
        if name not in ("weeks", STATE_DIRNAME):
            errs.append("unaccounted entry %r at the program root — membership is closed in "
                        "both directions" % name)
    weeks_dir = os.path.join(root, "weeks")
    wproblem, wkind = _chain_problem(root, "weeks", "the weeks/ directory")
    if wproblem:
        errs.append(wproblem)
    elif wkind == "absent":
        errs.append("the weeks/ directory does not stand")
    elif wkind != "dir":
        errs.append("the weeks/ directory stands as %s, not an ordinary directory" % wkind)
    else:
        standing = sorted(os.listdir(weeks_dir))
        for name in standing:
            if name not in expected_week_dirs:
                errs.append("unaccounted entry weeks/%s — a held, deferred, or no-instruction "
                            "week has NO directory, and an empty or unexpected one refuses"
                            % name)
            else:
                eproblem, ekind = _chain_problem(root, os.path.join("weeks", name),
                                                 "weeks/%s" % name)
                if eproblem:
                    errs.append(eproblem)
                elif ekind != "dir":
                    errs.append("weeks/%s is not a directory" % name)
        for name in sorted(expected_week_dirs):
            if name not in standing:
                errs.append("the produce week directory weeks/%s is missing" % name)
    state_top = os.path.join(root, STATE_DIRNAME)
    tproblem, tkind = _chain_problem(root, STATE_DIRNAME, "the private state directory")
    if tproblem:
        errs.append(tproblem)
    elif tkind == "dir":
        for name in sorted(os.listdir(state_top)):
            if name != PROGRAM_STATE:
                errs.append("unaccounted entry %s/%s" % (STATE_DIRNAME, name))
    elif tkind != "absent":
        errs.append("the private state directory stands as %s, not an ordinary directory"
                    % tkind)
    allowed_state = {RECORDS_DIRNAME} | ({MARKER_NAME} if marker_stands else set())
    dproblem, dkind = _chain_problem(root, os.path.join(STATE_DIRNAME, PROGRAM_STATE),
                                     "the program state directory")
    if dproblem:
        errs.append(dproblem)
    elif dkind not in ("absent", "dir"):
        errs.append("the program state directory stands as %s, not an ordinary directory"
                    % dkind)
    elif dkind == "dir":
        for name in sorted(os.listdir(state_dir)):
            if name == STAGING_NAME:
                errs.append("the records-staging subtree still stands beside the records — "
                            "promotion is one atomic rename and leaves no staging behind")
            elif name not in allowed_state:
                errs.append("unaccounted entry %s/%s/%s" % (STATE_DIRNAME, PROGRAM_STATE, name))
    for name in sorted(os.listdir(records_dir)):
        if name not in RECORD_NAMES + OPTIONAL_RECORD_NAMES:
            errs.append("unaccounted entry among the parent records: %s" % name)

    # --- per-produce child binding ------------------------------------------------------------
    states = classify_children(root, plan, manifest)
    for e in produce_entries:
        wk = e.get("week")
        if states.get(wk) == "child_broken":
            errs.append("week %s: CHILD_BROKEN — the child receipt is missing, malformed, "
                        "carries a foreign identity, or its delivered PDF does not stand as "
                        "the standing receipt's own bytes" % wk)
        # child_revised_since_program_completion is a reported fact, NOT an error: per-week
        # revision under the projected child approval is a covered act, and the parent
        # acquires no write path into a completed program to chase it.
    return errs


def validate_marker_file(path, approval_id=None, plan_digest=None):
    errs = []
    base, name = os.path.split(os.path.abspath(str(path)))
    marker, _raw = _guarded_load(base, name, "the incompleteness marker", errs)
    if marker is None:
        return errs
    return prr.validate_marker(marker, approval_id=approval_id, plan_digest=plan_digest)


# --- self-test --------------------------------------------------------------------------------

def _selftest_world(base):
    """A minimal complete synthetic parent world: one produce week, one no_instruction week."""
    import io
    root = os.path.join(base, "program")
    delivery = os.path.join(base, "delivered")
    plan = pplan._clean_resolved()
    plan["term_calendar"] = {"weeks_declared": 2, "facts": [
        {"fact_id": "term-week-count", "kind": "week_count",
         "statement": "The term runs two instructional weeks.",
         "evidence": "The term runs two instructional weeks"}]}
    plan["target_root"] = root.replace("\\", "/")
    plan["delivery"]["clean_pdf_root"] = delivery.replace("\\", "/")
    child = copy.deepcopy(plan["week_inventory"][1])
    child["week"] = 2
    plan["week_inventory"] = [plan["week_inventory"][0], child]
    aid = "wiga-selftest-child-%s" % ("9" * 8)
    child["child"]["plan_digest"] = "c" * 64
    child["child"]["plan_ref"] = "program.week-02.resolved.%s.yml" % ("c" * 12)
    plan_digest = wb.canonical_digest(plan)

    # REPAIR F (V01-002): the self-test child receipt is FULLY VALID under the weekly family's
    # own receipt authority — the exact target in the plan's own spelling, the derived delivery
    # destination, a recognized toolchain, the complete authority_source, and the kernel's own
    # declared-check list — because the parent now validates through that authority, never a
    # subset opinion of its own.
    child_target = _expected_child_target(plan, "weeks/week-02")
    child_delivery = _expected_child_delivery(
        plan, "week-02/stat20100-week-02-instructor-guide.pdf")
    child_receipt = {"schema_type": wrr.RECEIPT_SCHEMA, "kernel_version": wrr.KERNEL_VERSION,
                     "approval_id": aid, "plan_ref": child["child"]["plan_ref"],
                     "plan_digest": "c" * 64, "target_root": child_target,
                     "delivery_pdf_target": child_delivery, "produced_on": "2099-09-01",
                     "mode": "initial", "revision_seq": 0, "revision_of": None,
                     "governed_digest": "1" * 64, "markdown_sha256": "2" * 64,
                     "html_sha256": "3" * 64,
                     "pdf_sha256": _sha_bytes(b"synthetic pdf bytes"),
                     "pdf_reproducible": True,
                     "toolchain": {"renderer": "synthetic_self_test_stub_no_compile"},
                     "authority_source": {"input_root": "synthetic-input",
                                          "plan_ref": child["child"]["plan_ref"],
                                          "approval_ref": "approval.%s.yml" % ("c" * 12),
                                          "summary_ref": "approval_summary.%s.md"
                                                         % ("c" * 12)},
                     "checks": list(wrr.DECLARED_CHECKS)}
    receipt_text = yaml.safe_dump(child_receipt, sort_keys=False)

    manifest = {"schema_type": MANIFEST_SCHEMA,
                "program_kernel_version": prr.PROGRAM_KERNEL_VERSION,
                "approval_id": "igpa-stat20100-f2099-%s" % plan_digest[:8],
                "plan_digest": plan_digest,
                "counts": {"produce": 1, "no_instruction": 1, "hold": 0, "defer": 0},
                "weeks": [
                    {"week": 1, "disposition": "no_instruction", "outcome": "no_instruction",
                     "meeting_count": 0, "reason": plan["week_inventory"][0]["reason"]},
                    {"week": 2, "disposition": "produce", "outcome": "produced",
                     "meeting_count": 3,
                     "child": {"plan_id": child["child"]["plan_id"],
                               "plan_ref": child["child"]["plan_ref"],
                               "plan_digest": "c" * 64, "approval_id": aid,
                               "target_rel": "weeks/week-02",
                               "delivery_dir_rel": "week-02",
                               "delivery_pdf_rel":
                                   "week-02/stat20100-week-02-instructor-guide.pdf",
                               "observed_at_completion": {
                                   "receipt_sha256":
                                       _sha_bytes(receipt_text.encode("utf-8")),
                                   "governed_digest": "1" * 64,
                                   "pdf_sha256": _sha_bytes(b"synthetic pdf bytes"),
                                   "delivered_pdf_sha256":
                                       _sha_bytes(b"synthetic pdf bytes"),
                                   "revision_seq": 0}}}]}
    approval = pappr._clean_fixture()
    approval["approval_id"] = manifest["approval_id"]
    approval["plan_ref"] = "program.resolved.%s.yml" % plan_digest[:12]
    approval["plan_digest"] = plan_digest
    approval["summary_ref"] = "program_approval_summary.%s.md" % plan_digest[:12]
    approval["target_root"] = plan["target_root"]
    approval["delivery_root"] = plan["delivery"]["clean_pdf_root"]
    receipt = {"schema_type": prr.RECEIPT_SCHEMA,
               "program_kernel_version": prr.PROGRAM_KERNEL_VERSION,
               "approval_id": manifest["approval_id"], "plan_ref": approval["plan_ref"],
               "plan_digest": plan_digest, "produced_on": "2099-09-01",
               "manifest_sha256": None,  # filled after the manifest is serialized
               "checks": ["check:instructor_guide_program_package"]}

    records = os.path.join(root, STATE_DIRNAME, PROGRAM_STATE, RECORDS_DIRNAME)
    os.makedirs(records, exist_ok=True)
    child_dir = os.path.join(root, "weeks", "week-02")
    os.makedirs(os.path.dirname(os.path.join(child_dir, CHILD_RECEIPT_REL)), exist_ok=True)
    io.open(os.path.join(child_dir, CHILD_RECEIPT_REL), "w", encoding="utf-8",
            newline="\n").write(receipt_text)
    with open(os.path.join(child_dir, "weekly_instructor_guide.pdf"), "wb") as fh:
        fh.write(b"synthetic pdf bytes")
    os.makedirs(os.path.join(delivery, "week-02"), exist_ok=True)
    with open(os.path.join(delivery, "week-02",
                           "stat20100-week-02-instructor-guide.pdf"), "wb") as fh:
        fh.write(b"synthetic pdf bytes")

    def _write(name, obj):
        io.open(os.path.join(records, name), "w", encoding="utf-8", newline="\n").write(
            obj if isinstance(obj, str) else yaml.safe_dump(obj, sort_keys=False))
    _write("approved_program_plan.yml", plan)
    _write("program_approval_record.yml", approval)
    _write("program_manifest.yml", manifest)
    receipt["manifest_sha256"] = _sha_file(os.path.join(records, "program_manifest.yml"))
    _write("program_receipt.yml", receipt)
    _write("program_run_report.md", compose_program_report(plan, manifest))
    return root, records, child_dir, delivery


# THE PATH-SCREEN BATTERY (V01-009). The screen has to separate two things that share a character:
# a Windows network root, and LaTeX's row/line separator. Both directions are asserted here, because
# a screen that only ever loosens is a screen nobody can trust afterwards.
PATH_SCREEN_ACCEPT = (
    # --- honest LaTeX quote-evidence: the shapes a real .tex syllabus actually carries ----------
    ("a LaTeX table row", r"1  & Aug. 24--28       & Data, evidence, statistics   & What can data tell us? \\"),
    ("a LaTeX heading row with a rule", r"\textbf{Wk} & \textbf{Dates} & \textbf{Theme} \\ \hline"),
    ("a LaTeX line break with an optional argument", r"{\large MATH 21003 \textemdash\ Section 01}\\[0.5em]"),
    ("a multi-row LaTeX week table",
     "\\textbf{Wk} & \\textbf{Dates} \\\\ \\hline\n"
     "1  & Aug. 24--28 \\\\\n"
     "-- & Nov. 22--28 \\\\\n"
     "15 & Dec. 7 \\\\"),
    ("two LaTeX row separators in a row", r"14 & Nov. 30--Dec. 4 \\ \\"),
    ("an escaped control word with no share", r"\\hline"),
    ("a LaTeX row ending beside a slash column", r"3 & Sep. 7--11 & compressed W/F week. \\"),
    ("a starred LaTeX line break", r"totals \\* next line"),
    # --- the ordinary relative shapes a parent record is FOR ------------------------------------
    ("a program-relative child target", "weeks/week-01"),
    ("a delivery-root-relative pdf", "week-03/math-21003-f26-week-03-instructor-guide.pdf"),
    ("a colon that is not a drive letter", "Note: see the frozen plan for both roots"),
    ("a mid-string slash in prose", "quiz / application day; W/F week"),
)
PATH_SCREEN_REFUSE = (
    # --- UNC, in every form Windows actually resolves -------------------------------------------
    ("a bare UNC root", r"\\server\share"),
    ("a UNC path with depth", r"\\fileserver01\Public\guides\week-01.pdf"),
    ("a UNC host with a dotted name", r"\\files.example.org\share"),
    ("a UNC administrative share", r"\\HOST\C$"),
    ("a mixed-separator UNC root", r"\\server/share/week-01.pdf"),
    ("a UNC root embedded in prose", r"recess; the notes live at \\server\share and nowhere else"),
    # --- Windows extended-length and device roots (V01-009A) ------------------------------------
    ("a Windows extended drive root", r"\\?\C:\Users\example\notes.md"),
    ("a Windows extended UNC root", r"\\?\UNC\server\share\file.pdf"),
    ("a Windows device root", r"\\.\PhysicalDrive0"),
    # --- drive-qualified, unchanged since before V01-009 ----------------------------------------
    ("a drive-qualified Windows path", r"D:\work\course-program-v01"),
    ("a drive-qualified forward-slash path", "D:/work/notes.md"),
    ("a lowercase drive letter", "c:/temp/scratch"),
    # --- POSIX absolute: ANY leading slash is the root (V01-009A) -------------------------------
    ("a bare POSIX segment", "/etc"),
    ("a POSIX file at the root", "/file.txt"),
    ("a POSIX absolute path", "/etc/passwd/"),
    ("a deep POSIX absolute path", "/usr/local/share/guides/week-01.pdf"),
    ("the POSIX root itself", "/"),
)


def path_screen_problems():
    """Assert ABS_LEAF_RX in BOTH directions over the V01-009 battery."""
    problems = []
    for name, text in PATH_SCREEN_ACCEPT:
        hit = ABS_LEAF_RX.search(text)
        if hit:
            problems.append("%s was read as an absolute path (%r) — LaTeX punctuation is not a "
                            "root" % (name, hit.group(0)))
    for name, text in PATH_SCREEN_REFUSE:
        if not ABS_LEAF_RX.search(text):
            problems.append("%s was NOT refused — the screen must still catch every real "
                            "absolute, drive-qualified, and UNC root" % name)
    return problems


def self_test():
    import shutil
    import tempfile
    errs = []
    errs.extend(path_screen_problems())
    base = tempfile.mkdtemp(prefix="igp-package-selftest-")
    try:
        root, records, child_dir, delivery = _selftest_world(base)
        found = validate_path(root)
        if found:
            errs.append("clean synthetic parent world rejected: %s" % found[:3])
            return errs

        def expect(name, needle, damage, undo):
            damage()
            try:
                found = validate_path(root)
                if not found:
                    errs.append("mutation not caught: %s" % name)
                elif not any(needle in e for e in found):
                    errs.append("mutation %s refused for the wrong reason: %r"
                                % (name, found[:2]))
            finally:
                undo()

        stray = os.path.join(root, "stray.txt")
        expect("unaccounted file at root", "unaccounted",
               lambda: open(stray, "w").close(), lambda: os.unlink(stray))
        empty = os.path.join(root, "weeks", "week-09")
        expect("empty unexpected week directory", "unaccounted",
               lambda: os.makedirs(empty), lambda: os.rmdir(empty))
        report = os.path.join(records, "program_run_report.md")
        original = open(report, encoding="utf-8").read()
        expect("edited run report", "deterministic recomposition",
               lambda: open(report, "a", encoding="utf-8").write("\n- extra line\n"),
               lambda: open(report, "w", encoding="utf-8", newline="\n").write(original))
        manifest_path = os.path.join(records, "program_manifest.yml")
        morig = open(manifest_path, encoding="utf-8").read()
        m = yaml.safe_load(morig)
        m["counts"]["produce"] = 2

        def _write_manifest(text):
            open(manifest_path, "w", encoding="utf-8", newline="\n").write(text)
        expect("count mismatch", "by count",
               lambda: _write_manifest(yaml.safe_dump(m, sort_keys=False)),
               lambda: _write_manifest(morig))
        receipt_file = os.path.join(child_dir, CHILD_RECEIPT_REL)
        rorig = open(receipt_file, encoding="utf-8").read()
        r = yaml.safe_load(rorig)
        r["approval_id"] = "wiga-foreign-%s" % ("8" * 8)
        expect("child identity mismatch", "CHILD_BROKEN",
               lambda: open(receipt_file, "w", encoding="utf-8", newline="\n").write(
                   yaml.safe_dump(r, sort_keys=False)),
               lambda: open(receipt_file, "w", encoding="utf-8", newline="\n").write(rorig))
        # V01-002: a MALFORMED-BUT-MINIMALLY-PLAUSIBLE receipt — every key present, the
        # identity binds intact, only the declared-check list reordered — refuses through the
        # WEEKLY family's own canonical validator, which the retired subset opinion never saw.
        r2 = yaml.safe_load(rorig)
        r2["checks"] = list(reversed(r2["checks"]))
        expect("plausible receipt refused by the canonical weekly authority", "CHILD_BROKEN",
               lambda: open(receipt_file, "w", encoding="utf-8", newline="\n").write(
                   yaml.safe_dump(r2, sort_keys=False)),
               lambda: open(receipt_file, "w", encoding="utf-8", newline="\n").write(rorig))
        pdf = os.path.join(delivery, "week-02", "stat20100-week-02-instructor-guide.pdf")
        expect("delivered bytes drifted", "CHILD_BROKEN",
               lambda: open(pdf, "wb").write(b"other bytes"),
               lambda: open(pdf, "wb").write(b"synthetic pdf bytes"))
        marker = os.path.join(root, STATE_DIRNAME, PROGRAM_STATE, MARKER_NAME)
        expect("incomplete marker stands", "safe to resume",
               lambda: open(marker, "w").write("x: 1\n"), lambda: os.unlink(marker))

        # the revised state is REPORTED, never an error
        r2 = yaml.safe_load(rorig)
        r2["revision_seq"] = 1
        r2["pdf_sha256"] = _sha_bytes(b"revised pdf bytes")
        open(receipt_file, "w", encoding="utf-8", newline="\n").write(
            yaml.safe_dump(r2, sort_keys=False))
        open(pdf, "wb").write(b"revised pdf bytes")
        open(os.path.join(child_dir, "weekly_instructor_guide.pdf"),
             "wb").write(b"revised pdf bytes")
        plan = yaml.safe_load(open(os.path.join(records, "approved_program_plan.yml"),
                                   encoding="utf-8"))
        manifest = yaml.safe_load(morig)
        states = classify_children(root, plan, manifest)
        if states.get(2) != "child_revised_since_program_completion":
            errs.append("a strictly advanced child revision classifies as %r, not "
                        "child_revised_since_program_completion" % states.get(2))
        found = validate_path(root)
        if found:
            errs.append("a revised child was treated as an error: %s" % found[:2])
        # an absolute path smuggled into a manifest leaf refuses
        m2 = yaml.safe_load(morig)
        m2["weeks"][0]["reason"] = "recess; notes at D:/private/notes.md"
        _write_manifest(yaml.safe_dump(m2, sort_keys=False))
        found = validate_path(root)
        if not any("absolute" in e for e in found):
            errs.append("an absolute path leaf in the manifest was not refused: %r" % found[:2])
        _write_manifest(morig)

        # V01-009, END TO END through the real screen rather than the regex alone. A parent-record
        # leaf carrying verbatim LaTeX table evidence must survive; a genuine UNC or POSIX root in
        # the same leaf must still refuse.
        def _reason_case(name, reason, want_refusal):
            mx = yaml.safe_load(morig)
            mx["weeks"][0]["reason"] = reason
            _write_manifest(yaml.safe_dump(mx, sort_keys=False))
            try:
                hits = [e for e in validate_path(root) if "absolute" in e]
                if want_refusal and not hits:
                    errs.append("%s was not refused by the parent-record screen" % name)
                if not want_refusal and hits:
                    errs.append("%s was refused by the parent-record screen: %r" % (name, hits[:2]))
            finally:
                _write_manifest(morig)

        _reason_case("a manifest leaf quoting a LaTeX week table",
                     "the term is stated as a table: "
                     "\\textbf{Wk} & \\textbf{Dates} \\\\ \\hline "
                     "1 & Aug. 24--28 \\\\ 15 & Dec. 7 \\\\",
                     want_refusal=False)
        _reason_case("a manifest leaf carrying a real UNC root",
                     r"deferred; the source sits at \\server\share\syllabus.tex",
                     want_refusal=True)
        _reason_case("a manifest leaf carrying a POSIX absolute root",
                     "/var/lib/guides/week-01.pdf",
                     want_refusal=True)
        _reason_case("a manifest leaf carrying a bare POSIX root segment",
                     "/etc",
                     want_refusal=True)
        _reason_case("a manifest leaf carrying a mixed-separator UNC root",
                     r"deferred; the source sits at \\server/share/syllabus.tex",
                     want_refusal=True)
        _reason_case("a manifest leaf carrying a Windows extended UNC root",
                     r"deferred; the source sits at \\?\UNC\server\share\syllabus.tex",
                     want_refusal=True)

        # 2026-12-16 (CURR-HARNESS-V1-FINAL-TIDY-001): the approval's quoted reply may name a folder
        # and nothing else it may not say; every other approval field keeps the path test.
        approval_file = os.path.join(records, "program_approval_record.yml")
        aorig = open(approval_file, encoding="utf-8").read()

        def _approval_case(name, edits, needle):
            record = yaml.safe_load(aorig)
            record.update(edits)
            open(approval_file, "w", encoding="utf-8", newline="\n").write(
                yaml.safe_dump(record, sort_keys=False))
            try:
                hits = [e for e in validate_path(root) if "the frozen approval carries" in e]
                if needle is None and hits:
                    errs.append("%s was refused: %r" % (name, hits[:2]))
                if needle is not None and not any(needle in e for e in hits):
                    errs.append("%s was not refused by the approval screen: %r" % (name, hits[:2]))
            finally:
                open(approval_file, "w", encoding="utf-8", newline="\n").write(aorig)

        _approval_case("a quoted reply naming two folders",
                       {"response_verbatim": "Approved. Put the drafts in D:\\guides\\drafts and the "
                                             "PDFs in D:/guides/pdfs."}, None)
        _approval_case("a quoted reply naming a network folder",
                       {"response_verbatim": r"Approved; save them on \\server\share."}, None)
        _approval_case("a quoted reply with an email address",
                       {"response_verbatim": "Approved; write to casey@example.edu."}, "email-address")
        _approval_case("a quoted reply with a phone number",
                       {"response_verbatim": "Approved; call 555-123-4567."}, "phone-number")
        _approval_case("a quoted reply with student data",
                       {"response_verbatim": "Approved; the %s is in D:/guides."
                                             % screens.STUDENT_DATA_TOKENS[0]}, "student-data token")
        _approval_case("a path in another approval field",
                       {"basis": "see D:/guides/notes.md"}, "absolute or drive-qualified")
    finally:
        shutil.rmtree(base, ignore_errors=True)
    return errs


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--path", help="a produced Instructor Guide Program root to validate")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args(argv)
    if args.self_test:
        errs = self_test()
        for e in errs:
            print("SELF-TEST FAIL: %s" % e)
        print("check_instructor_guide_program_package self-test: %s"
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
