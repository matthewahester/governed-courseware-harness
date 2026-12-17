"""The kernel's record constants and header utilities: schema and version names, the attempt history's events and
modes, the state folder's layout, the chain link and file digest, the YAML helpers, the atomic
writer (validators patch it on the kernel, which re-exports this same object), plan_digest, and the bound
public-source checks.

Moved verbatim from scripts/_assessment_draft.py (CURR-HARNESS-V1-CODE-CLEANUP-001), which imports every name
defined here back, so callers keep reaching it there.
"""
from __future__ import annotations

import hashlib
import os
import re
import sys
import tempfile
import time
from pathlib import Path
import yaml

import _authoring_runtime as art
import _assessment_draft_content as adc
import authoring_draft_grant as _adg
import check_assessment_draft_approval_structure as appr_check
import check_assessment_draft_plan_structure as plan_check
import polish_workbench as wb


AssessmentDraftError = adc.AssessmentDraftError
_refuse = adc._refuse

KERNEL_VERSION = "0.1.0"
RUNBOOK_REF = "runbook:assessment_production:assessment_draft"
PLAN_SCHEMA = plan_check.SCHEMA
APPROVAL_SCHEMA = appr_check.SCHEMA
SOURCE_SCHEMA = "assessment_draft_source"
RECEIPT_SCHEMA = "assessment_draft_production_receipt"
EVIDENCE_SCHEMA = "assessment_draft_layout_evidence"
# A SEPARATE record. The layout evidence stays exactly what it always was — where ink landed —
# and is never relabelled as an accessibility result. This one records mechanical PDF
# structure, and only ever exists beside a draft produced under a semantic renderer.
SEMANTIC_EVIDENCE_SCHEMA = "assessment_draft_semantic_pdf_evidence"
APPROVAL_QUESTION = appr_check.APPROVAL_QUESTION
AFFIRMATIVE_RESPONSE = appr_check.RESPONSE
PROVENANCE_LABEL = "model_drafted_under_approved_plan"
# The honest label for a draft whose content was CARRIED OVER from a prior governed draft under the
# dormant existing-governed-source successor (V01-002). Admissible exactly when the frozen plan carries
# a valid content_origin block, and required exactly then; an ordinary plan keeps the label above.
EXISTING_SOURCE_PROVENANCE_LABEL = "existing_governed_source_rerendered_under_approved_plan"

DECISION_ROUTE = "decisions/"
DECISION_SCHEMA = "assessment_draft_owner_decision"
DEFAULT_SELECTOR = "decisions/assessment_production/assessment_draft_current_default.yml"
SELECTOR_SCHEMA = "assessment_draft_default_selector"

DECLARED_CHECKS = ("check:assessment_draft_plan_structure",
                   "check:assessment_draft_approval_structure",
                   "check:assessment_draft_package")

# --- the attempt history (implementation evidence, never a user-facing ceremony) ---------------------
EXERCISE_SCHEMA = "assessment_draft_approval_exercise"
LEDGER_VERSION = "0.1.0"
LEDGER_DIRNAME = os.path.join("_state", "assessment_draft", "approval_exercises")
_CHAIN_SEED = "assessment_draft_approval_exercise/0.1.0"
_chain_link = _adg._chain_link
file_digest = _adg.file_digest
LOCK_SUFFIX = ".lock"

E_ATTEMPT = "attempt_started"
E_PRODUCED = "produced"
E_FAILED = "attempt_failed"
E_RECOGNIZED = "recognized_prior_success"
E_RERENDERED = "rerendered"
EVENTS = (E_ATTEMPT, E_PRODUCED, E_FAILED, E_RECOGNIZED, E_RERENDERED)

MODE_INITIAL = "initial"
MODE_REVISION = "revision"
MODE_RECOVERY = "recovery"
MODE_RERENDER = "rerender"
PRODUCED_MODES = (MODE_INITIAL, MODE_REVISION, MODE_RECOVERY)
MODES = PRODUCED_MODES + (MODE_RERENDER,)

# The ledger file is named by the approval id, so the id must be filename-safe everywhere; an id
# outside the vocabulary REFUSES rather than being sanitized onto a colliding name.
APPROVAL_ID_RX = re.compile(r"^ada-[a-z0-9][a-z0-9.-]{2,80}$")

STATE_DIRNAME = "_state/assessment_draft"
PREVIEW_NAME = "assessment.pdf"
PLAN_COPY_REL = STATE_DIRNAME + "/approved_plan.yml"
APPROVAL_COPY_REL = STATE_DIRNAME + "/approval_record.yml"
SOURCE_COPY_REL = STATE_DIRNAME + "/assessment_source.yml"
TEX_REL = STATE_DIRNAME + "/document.tex"
EVIDENCE_REL = STATE_DIRNAME + "/layout_evidence.yml"
SEMANTIC_EVIDENCE_REL = STATE_DIRNAME + "/semantic_pdf_evidence.yml"
RECEIPT_REL = STATE_DIRNAME + "/production_receipt.yml"
RECEIPTS_DIRNAME = STATE_DIRNAME + "/receipts"
REPORT_REL = STATE_DIRNAME + "/run_report.md"
FIGURES_DIRNAME = STATE_DIRNAME + "/figures"
# the frozen BYTE-PRESERVED copy of the human access grant an existing-source production honored:
# evidence of what was honored, never authority (the live external grant is what every governed
# operation that depends on it re-reads and revalidates; recording an approval does not); present
# only under the existing-source successor
ACCESS_GRANT_COPY_REL = STATE_DIRNAME + "/access_grant_record.yml"
# the prior draft records the successor reads, relative to the run-supplied prior root; every one
# must sit inside the grant's named material, and every one is hashed against the plan's bindings
PRIOR_RECORD_PATHS = (SOURCE_COPY_REL, PLAN_COPY_REL, APPROVAL_COPY_REL, RECEIPT_REL, PREVIEW_NAME)
STAGING_MARKER_REL = STATE_DIRNAME + "/staging_marker.yml"
STAGING_MARKER_SCHEMA = "assessment_draft_staging_marker"
RENDER_TX_REL = STATE_DIRNAME + "/render_transaction.yml"
RENDER_TX_SCHEMA = "assessment_draft_render_transaction"
PREVIOUS_PREVIEW_REL = STATE_DIRNAME + "/previous-preview.pdf"
STAGED_PREVIEW_REL = STATE_DIRNAME + "/preview-stage.pdf"
STAGED_EVIDENCE_REL = STATE_DIRNAME + "/evidence-stage.yml"
STAGED_SEMANTIC_EVIDENCE_REL = STATE_DIRNAME + "/semantic-evidence-stage.yml"
STAGING_SUFFIX = ".ad-staging"
PREVIOUS_SUFFIX = ".ad-previous"

# Tokens that mark a target as a publication/course/LMS surface rather than a private draft home.
UNSAFE_TARGET_TOKENS = ("_site", "_book", "public", "lms", "canvas", "blackboard", "moodle",
                        "deploy", "release", "github", "gh-pages", "docs")
PUBLIC_PROJECT_MARKERS = ("_quarto.yml", "public_surface_manifest.yml", "_site", "_book", ".git")

KERNEL_LIMITATIONS = (
    "An Assessment Draft is a PRIVATE, KEY-FREE draft and its local PDF preview, confined to one "
    "approved target root; there is no key, solution, rubric, scoring, secure-variant, "
    "student-final, delivery, LMS, publication, or release path, and no draft is ever reported "
    "student-ready or release-ready.",
    "Assessment content is model-authored in-session under the approved plan "
    "(model_drafted_under_approved_plan, recorded in private evidence only); statistical "
    "correctness, pedagogical suitability, fairness, accessibility conformance, and every "
    "publication decision remain human-reserved.",
    "Approval attribution is a policy gate, not cryptographic identity authentication; the attempt "
    "history is a local single-operator evidence record, not tamper-proof storage.",
    "Layout and screening checks measure structure and vocabulary on the rendered bytes; they "
    "never certify correctness, difficulty, coverage quality, or accessibility, and the reference "
    "document this presentation is modelled on is an untagged PDF, so no accessibility parity is "
    "claimed.",
)
# replaces the second limitation above for an existing-source production, so the receipt never
# says the content was authored under this plan when it was carried over
EXISTING_SOURCE_LIMITATION = (
    "Assessment content was CARRIED OVER from a prior governed draft under a separate human-supplied "
    "private-content access grant, changed only within the closed permitted vocabulary "
    "(existing_governed_source_rerendered_under_approved_plan, recorded in private evidence only); "
    "statistical correctness, pedagogical suitability, fairness, accessibility conformance, and every "
    "publication decision remain human-reserved.")


def _resolve_under(root, value, label, *, must_exist=False):
    """The shared path-safety resolver, surfaced as this kernel's own controlled refusal."""
    try:
        return art._resolve_under(Path(root), value, label, must_exist=must_exist)
    except art.AuthoringRuntimeError as exc:
        raise AssessmentDraftError(str(exc)) from exc


def _load_yaml(path, what):
    try:
        with open(path, encoding="utf-8") as fh:
            record = yaml.safe_load(fh)
    except OSError as exc:
        _refuse("%s could not be read: %s" % (what, exc))
    except yaml.YAMLError as exc:
        _refuse("%s is not readable YAML: %s" % (what, exc))
    except UnicodeDecodeError as exc:
        # a record saved in another encoding (a Windows code page, UTF-16) fails while the text
        # is decoded, before YAML sees a character; that is a refusal naming the file, never a
        # raw traceback
        _refuse("%s is not UTF-8 text, so it cannot be read as YAML: %s" % (what, exc))
    if not isinstance(record, dict):
        _refuse("%s is not a mapping" % what)
    return record


def _same_location(first, second):
    """Whether two spellings of a path name the same location: each made absolute, then folded
    by os.path.normcase, so a plan's forward-slash target (D:/drafts/quiz) and the backslashed
    path this kernel derives on Windows (D:\\drafts\\quiz) compare equal, as do a drive letter
    in either case. The Course Draft kernel compares its own recorded roots the same way. An
    empty spelling never matches anything."""
    if not str(first or "").strip() or not str(second or "").strip():
        return False
    return (os.path.normcase(os.path.abspath(str(first)))
            == os.path.normcase(os.path.abspath(str(second))))


def _dump_yaml(record):
    return yaml.safe_dump(record, sort_keys=False, allow_unicode=False, width=100)


# The bounded retry the Drive-mirror filter earns (atomic-write corrective 011): the observed
# defect is a TRANSIENT WinError 5 on the file-level atomic replacement while the sync client
# holds the destination. Five identical attempts a fifth of a second apart outlast the observed
# hold without turning a genuine denial into a spin; nothing else is retried.
_ATOMIC_REPLACE_ATTEMPTS = 5
_ATOMIC_REPLACE_DELAY_S = 0.2


def _write_atomic(path, content, *, binary=False):
    """Write ONE record atomically: complete staged bytes beside the destination, then one atomic
    replacement, retrying ONLY the transient PermissionError the Drive-mirror filter produces.

    ERROR BOUNDARY (corrective 012): every ORDINARY failure — preparing the parent directory,
    creating the staging file, writing/flushing/closing the staged bytes, or a non-transient
    replacement error — refuses ONCE, unretried, as a controlled AssessmentDraftError naming its
    phase and carrying the original exception as its cause; nothing ordinary escapes as a raw
    traceback. Only the transient replacement denial is retried, on the unchanged five-attempt
    policy. KeyboardInterrupt, SystemExit, and other signal-class BaseExceptions are NEVER caught
    or reshaped — they escape unchanged, with the owned staging withdrawn where possible.

    The staged file is uniquely named per invocation (mkstemp), so concurrent calls can neither
    share nor overwrite each other's staging; its descriptor is closed even when os.fdopen itself
    fails. The destination is never changed or removed until the replacement succeeds, and a
    failed call withdraws its own staged bytes — a staged file that cannot be withdrawn is a
    named STOP AND FLAG identifying the residue AND the phase that failed, never silent residue.
    No attribute is changed, no shell is invoked, nothing recurses, and os.environ is never
    touched."""
    path = Path(path)
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        raise AssessmentDraftError(
            "could not write %s: preparing its parent directory failed (%s); nothing was "
            "staged and the destination was left byte-identical" % (path, exc)) from exc
    try:
        handle, staged_name = tempfile.mkstemp(prefix=path.name + ".tmp-write-",
                                               dir=str(path.parent))
    except OSError as exc:
        raise AssessmentDraftError(
            "could not write %s: creating its staged file failed (%s); nothing was staged and "
            "the destination was left byte-identical" % (path, exc)) from exc
    stage = Path(staged_name)
    replaced = False
    # the phase is set BEFORE each act it names, so a cleanup failure during any phase —
    # including the staged-file open itself — is named accurately (corrective 013)
    phase = "opening the staged file"
    try:
        try:
            if binary:
                staged_file = os.fdopen(handle, "wb")
            else:
                staged_file = os.fdopen(handle, "w", encoding="utf-8", newline="\n")
        except BaseException as exc:
            # os.fdopen consumes the descriptor only on success; close it on EVERY failure so an
            # interrupt or an ordinary error cannot leak it
            try:
                os.close(handle)
            except OSError:
                pass
            if isinstance(exc, Exception):
                raise AssessmentDraftError(
                    "could not write %s: opening its staged file failed (%s); the staged bytes "
                    "were withdrawn and the destination was left byte-identical"
                    % (path, exc)) from exc
            raise
        phase = "writing the staged bytes"
        try:
            with staged_file:
                staged_file.write(content)
        except Exception as exc:
            raise AssessmentDraftError(
                "could not write %s: writing its staged bytes failed (%s); the staged bytes "
                "were withdrawn and the destination was left byte-identical"
                % (path, exc)) from exc
        phase = "replacing the destination"
        last_denial = None
        for attempt in range(_ATOMIC_REPLACE_ATTEMPTS):
            try:
                os.replace(stage, path)
                replaced = True
                return
            except PermissionError as exc:
                last_denial = exc
                if attempt + 1 < _ATOMIC_REPLACE_ATTEMPTS:
                    time.sleep(_ATOMIC_REPLACE_DELAY_S)
            except OSError as exc:
                raise AssessmentDraftError(
                    "could not write %s: the atomic replacement failed (%s); this is not the "
                    "transient permission hold, so it was not retried — the staged bytes were "
                    "withdrawn and the destination was left byte-identical"
                    % (path, exc)) from exc
        raise AssessmentDraftError(
            "the atomic replacement of %s was denied %d times by a transient permission hold "
            "(%s); the destination was left byte-identical and the staged bytes were withdrawn"
            % (path, _ATOMIC_REPLACE_ATTEMPTS, last_denial)) from last_denial
    finally:
        if not replaced and stage.exists():
            # EXCEPTION PRECEDENCE (corrective 013): the in-flight exception is captured BEFORE
            # the withdrawal attempt. Inside an `except` handler sys.exc_info() reports the
            # cleanup error being handled, not the escaping signal, so querying it there let a
            # failed unlink mask a KeyboardInterrupt/SystemExit behind AssessmentDraftError.
            in_flight = sys.exc_info()[1]
            try:
                stage.unlink()
            except OSError as cleanup_error:
                if in_flight is not None and not isinstance(in_flight, Exception):
                    # a signal-class BaseException is escaping: it is never replaced, wrapped,
                    # or reshaped — the exact original object propagates, and the retained
                    # staging path is made observable ON the signal itself where supported,
                    # never by raising over it. Nothing here claims the withdrawal succeeded.
                    if hasattr(in_flight, "add_note"):
                        in_flight.add_note(
                            "STOP AND FLAG: the staged write %s could not be withdrawn (%s) "
                            "while this signal was escaping %s of %s; the residue is exactly "
                            "that one file and a human removes it"
                            % (stage, cleanup_error, phase, path))
                else:
                    raise AssessmentDraftError(
                        "STOP AND FLAG: the staged write could not be withdrawn after %s of %s "
                        "failed; the residue is exactly %s (%s) and a human removes it"
                        % (phase, path, stage, cleanup_error)) from cleanup_error


def plan_digest(plan):
    """The canonical digest over every non-underscore key. _source_path/_source_digest style
    private annotations never join the identity."""
    return wb.canonical_digest({k: v for k, v in plan.items() if not str(k).startswith("_")})


def _safe_input_path(input_root, reference, label, *, must_exist=True):
    """Resolve ONE caller-declared reference under the session input root, safely.

    Link-likeness is measured on the UNRESOLVED path first: _resolve_under follows links, so an
    in-root symlink or junction would otherwise vanish into its target and be silently accepted.
    Only after the whole declared chain is proven link-free is the shared traversal/absolute/escape
    resolver allowed to run. Every caller-named byte this kernel reads goes through here."""
    text = str(reference or "").strip()
    if not text:
        _refuse("%s names no file" % label)
    probe = Path(input_root)
    for part in text.replace("\\", "/").split("/"):
        if not part or part == ".":
            _refuse("%s carries an empty or '.' path segment: %r" % (label, text))
        probe = probe / part
        if art._is_link_like(probe):
            _refuse("%s traverses a symlink or junction at %s; caller-named files are read "
                    "directly, never through links" % (label, probe))
    resolved = _resolve_under(input_root, text, label, must_exist=must_exist)
    if must_exist and not resolved.is_file():
        _refuse("%s does not name an existing regular file: %r" % (label, text))
    return resolved


def _bound_bytes(input_root, reference, expected_sha, label):
    """Read one byte-bound file and prove its digest. Drift refuses; it is never re-hashed into
    agreement, because a source that changed is a DIFFERENT source."""
    path = _safe_input_path(input_root, reference, label)
    data = path.read_bytes()
    actual = hashlib.sha256(data).hexdigest()
    if actual != expected_sha:
        _refuse("SOURCE DRIFT: %s (%s) no longer matches the digest the plan bound. A public "
                "course source is bound by its bytes; a changed or substituted source is a "
                "material plan change and takes a revised plan and a fresh approval"
                % (label, reference))
    return data


def verify_public_sources(resolved, input_root):
    """Re-derive every byte-bound public course source from the bytes on disk.

    This runs at plan time so the human is told before approving, and AGAIN under the approval lock
    before any target, ledger, staging, or recovery write — the locked measurement is the only one
    a production run trusts. Reference-only sources are measured for nothing, by construction, and
    the plan already forbids them from carrying an alignment role.

    Returns the per-source observation list recorded in PRIVATE evidence (never student-visible)."""
    observations = []
    for n, source in enumerate(resolved.get("public_sources") or [], 1):
        access = source.get("access")
        label = "public source %d (%s)" % (n, source.get("source_id"))
        if access == plan_check.ACCESS_LOCAL_FILE:
            _bound_bytes(input_root, source.get("path"), source.get("sha256"), label)
            observations.append({"source_id": source.get("source_id"), "access": access,
                                 "files_verified": 1})
        elif access == plan_check.ACCESS_LOCAL_MANIFEST:
            raw = _bound_bytes(input_root, source.get("manifest_path"),
                               source.get("manifest_sha256"), "%s manifest" % label)
            try:
                manifest = yaml.safe_load(raw.decode("utf-8"))
            except (UnicodeDecodeError, yaml.YAMLError) as exc:
                _refuse("%s manifest is not readable YAML: %s" % (label, exc))
            problems = plan_check.manifest_problems(manifest)
            if problems:
                _refuse("%s manifest does not validate: %s" % (label, "; ".join(problems)))
            base = os.path.dirname(str(source.get("manifest_path")).replace("\\", "/"))
            for entry in manifest["files"]:
                rel = entry["path"] if not base else base + "/" + entry["path"]
                _bound_bytes(input_root, rel, entry["sha256"],
                             "%s file %s" % (label, entry["path"]))
            observations.append({"source_id": source.get("source_id"), "access": access,
                                 "files_verified": len(manifest["files"])})
        else:
            observations.append({"source_id": source.get("source_id"), "access": access,
                                 "files_verified": 0})
    return observations


def _bound_source_digests(resolved, input_root):
    """source_id -> the set of byte digests that source binds (its own file, or every
    file its manifest lists). Bounded DELIBERATELY to bytes the plan itself binds: the
    fresh-vs-reuse corroboration sees exactly this far and no further, and the limit is
    documented rather than hidden."""
    digests = {}
    for source in resolved.get("public_sources") or []:
        source_id = str(source.get("source_id") or "")
        access = source.get("access")
        if access == plan_check.ACCESS_LOCAL_FILE:
            digests[source_id] = {str(source.get("sha256") or "")}
        elif access == plan_check.ACCESS_LOCAL_MANIFEST:
            path = _safe_input_path(input_root, source.get("manifest_path"),
                                    "the source manifest of %s" % source_id)
            try:
                manifest = yaml.safe_load(path.read_text(encoding="utf-8"))
            except (OSError, UnicodeDecodeError, yaml.YAMLError) as exc:
                _refuse("the source manifest of %s is not readable YAML: %s"
                        % (source_id, exc))
            digests[source_id] = {str(entry.get("sha256") or "")
                                  for entry in (manifest or {}).get("files") or []
                                  if isinstance(entry, dict)}
        else:
            digests[source_id] = set()
    return digests
