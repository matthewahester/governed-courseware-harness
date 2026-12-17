#!/usr/bin/env python3
"""_assessment_draft — the Assessment Draft kernel: the bounded executor of the NORMAL
assessment-production draft path (v0.1 base, 2026-08-10, plus the additive response-presentation
v0.2 successor, 2026-08-13).

WHAT v0.2 ADDED, in one paragraph. The resolved plan carries WHERE the student writes
(response.location: on_handout or separate_paper — distinct from the physical medium, never
inferred from a title string, material to the plan identity); a separate-paper draft lays out no
working areas, refuses an authored response_space block, sets questions compactly, and prints one
compiler-owned instruction; the successor appearance record titles the page with the course label,
assessment title, and term, built generically from the plan's own course fields; and the RESOLVED
plan's response decisions — not the untouched anatomy profile parameter — govern normalization,
expected layout marks, recomposition, and package validation (effective_anatomy). HISTORICAL
COMPATIBILITY: a plan resolved under a recorded pre-v0.2 epoch (the closed list in the plan
checker) keeps its location-free response block and original digest — re-resolution reproduces it
canonically unchanged, its effective location is derived as on_handout and never written back, and
its production, revision, and rerender continue under its unchanged approval.

WHAT THIS MODULE IS. The `draft-plan` / `draft-approve` / `draft-produce` / `draft-revise` /
`draft-render` seams behind assessment_production_cli.py. A colloquial assessment request becomes a
governed, digest-bound plan; a human reads ONE plain-language summary and answers ONE question:

    "Approve this Assessment draft plan and create the private PDF preview?"

That approval — plan-bound by canonical digest, summary-bound by byte digest, approver distinguished
from recorder — covers composing the initial key-free assessment, TeX generation, PDF compilation,
bounded structural/layout checks, the local private preview, repair of defects found during initial
production, same-plan revision, same-plan rerender, and exact reconstruction of a lost draft. THE
HARNESS NEVER DECIDES AN APPROVAL: this module exposes no function that decides, forges, upgrades,
or self-signs one — it loads, measures, records what a human already decided, and refuses; the plan
step emits an approval TEMPLATE whose human-authority fields are deliberately unfilled, and a
template is refused as an approval until a human decision fills it. Declining records nothing.

THE DIVISION OF LABOR. The operating session authors the structured, nested, KEY-FREE assessment
content (contract:assessment_draft_source) under the approved plan; STRUCTURED RECORDS govern the
plan, the profile pins, the approval, the receipts, and the provenance; the HARNESS constrains,
validates, composes the closed XeLaTeX document, compiles it under the no-install posture, screens
the rendered bytes, and stages the draft atomically. Standing defaults are VERSIONED, NOT MUTATED:
each epoch is an immutable record, a mutable selector names the epoch NEW plans resolve from, and a
resolved plan binds the exact epoch it used by path and digest, so moving the default can never
invalidate an existing approval.

RETRIES ARE TECHNICAL; APPROVALS ARE DECISIONS. Production stages the complete draft in an owned
same-volume staging directory, validates it there, and promotes it atomically; a failed attempt
before promotion leaves no draft tree and stays retryable under the unchanged approval; a matching
rerun is recognized idempotently. The same unchanged approval covers complete-source revision (a
two-move swap that preserves the displaced good tree until the swap succeeds), rerender (a
transaction-marked preview swap that preserves the last good PDF), exact recovery of a lost tree,
and deterministic interruption settlement. A MATERIAL change — course identity or source set,
assessment family or purpose, coverage or outcomes, item-count/time/resource expectations, response
medium, target root, or a document-structure/PDF-style pin — refuses as MATERIAL DRIFT at every
seam and requires a revised plan and fresh approval.

KEY-FREE BY CONSTRUCTION, PRIVATE BY DEFAULT. The normal path supports public course sources plus
newly authored key-free content ONLY. A request naming an existing private bank, key, rubric, prior
assessment, or other private material refuses and explains that the separately authorized path is
not implemented here. The student-visible page carries no machine vocabulary, no identifiers, no
hashes, no names, and no answer/key/scoring/logistics content — screened in the source AND
re-screened in the text extracted from the rendered PDF.

Evidence, not certification. A completed run is evidence that one approved assessment draft was
composed, compiled, screened, and staged. It certifies no correctness, no pedagogical adequacy, no
accessibility conformance, and no readiness; keys, solutions, scoring, verification, secure
variants, student-final promotion, delivery, LMS writes, publication, and release remain outside
this path and human-reserved.
"""
from __future__ import annotations

import datetime
import hashlib
import os
import re
import shutil
import stat
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import yaml  # noqa: E402

import _authoring_runtime as art  # noqa: E402  (shared refusal idiom, path safety, atomic replace)
import _assessment_draft_content as adc  # noqa: E402
import _check_accounting as acct  # noqa: E402
import _pdf_semantics as pdfsem  # noqa: E402  (bounded object-level PDF-structure reader)
import authoring_draft_grant as _adg  # noqa: E402  (chain link, file digest, human-authorship gate)
import check_ap_access_grant as access_check  # noqa: E402  (the strict 0.2.0 grant file-record entry point)
import check_assessment_draft_approval_structure as appr_check  # noqa: E402
import check_assessment_draft_package as package_check  # noqa: E402
import check_assessment_draft_plan_structure as plan_check  # noqa: E402
import _assessment_visual as vis  # noqa: E402
import polish_workbench as wb  # noqa: E402  (the SINGLE canonical-digest primitive)

# Moved verbatim to scripts/_gch/assessment_draft/ (CURR-HARNESS-V1-CODE-CLEANUP-001). Every name is imported
# back here, so callers, validators and patches that reach it through this module find the same object as before.
from _gch.assessment_draft.records import (  # noqa: E402
    AssessmentDraftError, _refuse, KERNEL_VERSION, RUNBOOK_REF, PLAN_SCHEMA, APPROVAL_SCHEMA, SOURCE_SCHEMA,
    RECEIPT_SCHEMA, EVIDENCE_SCHEMA, SEMANTIC_EVIDENCE_SCHEMA, APPROVAL_QUESTION, AFFIRMATIVE_RESPONSE,
    PROVENANCE_LABEL, EXISTING_SOURCE_PROVENANCE_LABEL, DECISION_ROUTE, DECISION_SCHEMA, DEFAULT_SELECTOR,
    SELECTOR_SCHEMA, DECLARED_CHECKS, EXERCISE_SCHEMA, LEDGER_VERSION, LEDGER_DIRNAME, _CHAIN_SEED, _chain_link,
    file_digest, LOCK_SUFFIX, E_ATTEMPT, E_PRODUCED, E_FAILED, E_RECOGNIZED, E_RERENDERED, EVENTS, MODE_INITIAL,
    MODE_REVISION, MODE_RECOVERY, MODE_RERENDER, PRODUCED_MODES, MODES, APPROVAL_ID_RX, STATE_DIRNAME, PREVIEW_NAME,
    PLAN_COPY_REL, APPROVAL_COPY_REL, SOURCE_COPY_REL, TEX_REL, EVIDENCE_REL, SEMANTIC_EVIDENCE_REL, RECEIPT_REL,
    RECEIPTS_DIRNAME, REPORT_REL, FIGURES_DIRNAME, ACCESS_GRANT_COPY_REL, PRIOR_RECORD_PATHS, STAGING_MARKER_REL,
    STAGING_MARKER_SCHEMA, RENDER_TX_REL, RENDER_TX_SCHEMA, PREVIOUS_PREVIEW_REL, STAGED_PREVIEW_REL,
    STAGED_EVIDENCE_REL, STAGED_SEMANTIC_EVIDENCE_REL, STAGING_SUFFIX, PREVIOUS_SUFFIX, UNSAFE_TARGET_TOKENS,
    PUBLIC_PROJECT_MARKERS, KERNEL_LIMITATIONS, EXISTING_SOURCE_LIMITATION, _resolve_under, _load_yaml,
    _same_location, _dump_yaml, _ATOMIC_REPLACE_ATTEMPTS, _ATOMIC_REPLACE_DELAY_S, _write_atomic, plan_digest,
    _safe_input_path, _bound_bytes, verify_public_sources, _bound_source_digests)
from _gch.assessment_draft.existing_source import (  # noqa: E402
    existing_source_diff_problems, ORIGIN_FACT_KEYS, _STRICT_DATE_RX, _RECEIPT_STAMP_RX, _strict_date_text,
    _origin_facts)
from _gch.assessment_draft.tree_move import (  # noqa: E402
    _root_readonly, _set_root_readonly, _GOVERNED_MEMBER_RELS, _governed_digest, _composed_governed_digest,
    _semantic_of, _anatomy_params_of, _compose, _render_and_screen, _observed_reproducibility,
    SEMANTIC_EVIDENCE_LIMITATIONS, _source_order_record, _semantic_evidence_record, _run_report,
    _composition_to_stage)
# One definition the kernels share (CURR-HARNESS-V1-CODE-CLEANUP-001, decision D4): the record stamps, imported
# under the names they had here, and the lock file _ApprovalLock creates and removes.
from _gch.stamps import _now, _today  # noqa: E402
from _gch import locks as _locks  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Moved verbatim to scripts/_gch/assessment_draft/records.py (re-exported at the top of this file).


# =====================================================================================================
# STANDING DEFAULTS — versioned epochs, one mutable selector, digest-bound resolution
# =====================================================================================================
def _decision_reference(reference, what):
    """A decision reference must stay a relative, non-traversing path inside decisions/, symlink-free,
    inside this repository, naming an existing regular file."""
    text = str(reference or "").strip()
    if not text:
        _refuse("%s names no decision record" % what)
    normalized = text.replace("\\", "/")
    if normalized.startswith("/") or re.match(r"^[A-Za-z]:", text) or ".." in normalized.split("/"):
        _refuse("%s is not a relative, non-traversing repository path: %r" % (what, text))
    if not normalized.startswith(DECISION_ROUTE):
        _refuse("%s is outside the governed %s route: %r" % (what, DECISION_ROUTE, text))
    path = Path(ROOT) / Path(*normalized.split("/"))
    probe = Path(ROOT)
    for part in normalized.split("/"):
        probe = probe / part
        if art._is_link_like(probe):
            _refuse("%s traverses a symlink or junction at %s" % (what, probe))
    if not path.is_file():
        _refuse("%s names no existing decision record: %r" % (what, text))
    return path, normalized


def _load_decision(reference, expected_sha, what):
    path, normalized = _decision_reference(reference, what)
    data = path.read_bytes()
    actual = hashlib.sha256(data).hexdigest()
    if expected_sha and actual != expected_sha:
        _refuse("DECISION DRIFT: %s at %s no longer matches its recorded digest; standing-default "
                "decisions are IMMUTABLE and versioned — a changed default is a NEW epoch record, "
                "never an edit" % (what, normalized))
    record = _load_yaml(path, what)
    if record.get("schema_type") != DECISION_SCHEMA:
        _refuse("%s is not an %s record" % (what, DECISION_SCHEMA))
    # the COMPUTED digest identifies the record for historical-family recognition: a record whose
    # bytes are not exactly a recorded historical epoch's validates against the current families
    problems = plan_check.decision_record_problems(record, normalized, actual)
    if problems:
        _refuse("%s does not validate: %s" % (what, "; ".join(problems)))
    return record, normalized, actual


def _current_epoch_reference():
    """Follow the mutable selector to the epoch NEW plans resolve from. The selector is validated
    with the checker's own rules before it is allowed to steer anything."""
    selector_path, normalized = None, None
    path = Path(ROOT) / Path(*DEFAULT_SELECTOR.split("/"))
    if not path.is_file():
        _refuse("the Assessment Draft default selector is missing at %s" % DEFAULT_SELECTOR)
    selector = _load_yaml(path, "the Assessment Draft default selector")
    problems = plan_check.selector_problems(selector, ROOT)
    if problems:
        _refuse("the Assessment Draft default selector does not validate: %s"
                % "; ".join(problems))
    current = selector["current_epoch"]
    record, normalized, actual = _load_decision(current["record"], current.get("sha256"),
                                                "the current Assessment Draft default epoch")
    if record.get("decision_id") != current.get("decision_id"):
        _refuse("the default selector points at one epoch and identifies another; a selector that "
                "misidentifies its epoch steers nothing")
    return record, normalized, actual


def _standing_defaults(recorded_reference=None, recorded_sha=None):
    """The standing-default epoch: the RECORDED one for an already-resolved plan (re-read with digest
    verification), the selector-current one otherwise."""
    if recorded_reference:
        record, normalized, actual = _load_decision(recorded_reference, recorded_sha,
                                                    "the recorded standing-default epoch")
        return record, normalized, actual
    return _current_epoch_reference()


# =====================================================================================================
# THE EXISTING-GOVERNED-SOURCE SUCCESSOR — proposed, dormant, activation-gated (V01-002)
#
# A plan that carries `content_origin` carries the content of an EXISTING governed draft forward under
# a NEW plan. The order below is the whole point and is fixed: proposal and activation corroborate
# (inside resolve_plan) → the human grant FILE is loaded without following links, digest-bound,
# strictly validated, and unrevoked → the run-supplied prior root reconciles with the grant's identity
# and canonical fingerprint → every intended prior record is inside named_material → ONLY THEN are the
# prior records opened and hashed, the lineage reconciled, the plan material compared, and the source
# judged against the closed permitted vocabulary. The plan carries identities and digests; the grant
# carries the authority; the absolute prior root is a run-local observation.
# =====================================================================================================
class _StrictMappingLoader(yaml.SafeLoader):
    """A SafeLoader that refuses a duplicate key at ANY depth, an unhashable key at any depth, and
    a mapping tag placed on a node that is not a mapping. Used only for the successor's grant and
    prior-record loads; the historical _load_yaml is untouched, so every existing record loads
    exactly as it always has. Mirrors the courseware gateway's duplicate-key posture without
    importing that module."""

    def construct_mapping(self, node, deep=False):
        if not isinstance(node, yaml.MappingNode):
            # `!!map x` (or `!!map [a, b]`, or `!!set x`) hands this constructor a scalar or
            # sequence node that has no key/value pairs to iterate. PyYAML's own construct_mapping
            # refuses that shape, but this override iterated node.value FIRST, and the unpacking
            # escaped as a ValueError the strict loader did not catch. The node kind is therefore
            # judged HERE, before anything is iterated, with the same controlled construction
            # refusal PyYAML would raise (V01-006 Correction D) - never a Python traceback.
            raise yaml.constructor.ConstructorError(
                None, None, "expected a mapping node, but found %s" % node.id, node.start_mark)
        seen = set()
        for key_node, _value_node in node.value:
            key = self.construct_object(key_node, deep=deep)
            try:
                duplicate = key in seen
            except TypeError:
                # a list or mapping used as a KEY is unhashable. PyYAML would report that itself
                # a moment later, but the membership test above reaches it first — so it is
                # turned HERE into the same controlled parse refusal a duplicate key earns,
                # never a Python traceback (V01-004 Correction C).
                raise yaml.constructor.ConstructorError(
                    "while constructing a mapping", node.start_mark,
                    "found unhashable key %r" % (key,), key_node.start_mark)
            if duplicate:
                # equal-VALUED keys (1, 1.0, true) collide here deliberately: fail closed
                raise yaml.constructor.ConstructorError(
                    "while constructing a mapping", node.start_mark,
                    "found duplicate key %r" % (key,), key_node.start_mark)
            seen.add(key)
        return super().construct_mapping(node, deep=deep)


def _load_yaml_strict_bytes(data, what):
    """Parse one governed record from bytes: UTF-8, a YAML mapping, no duplicate key anywhere,
    no unhashable key anywhere. Every parse failure is a controlled refusal."""
    try:
        record = yaml.load(data.decode("utf-8"), Loader=_StrictMappingLoader)
    except UnicodeDecodeError as exc:
        _refuse("%s is not UTF-8 text: %s" % (what, exc))
    except (yaml.YAMLError, TypeError) as exc:
        _refuse("%s is not readable YAML (malformed, a duplicate key, or an unhashable key): %s"
                % (what, exc))
    if not isinstance(record, dict):
        _refuse("%s is not a mapping" % what)
    return record


def _private_root_fingerprint(root):
    """SHA-256 over the canonical declared root PATH (resolved, POSIX form, case-folded) — the same
    recipe _assessment_runtime._private_root_fingerprint uses for the AP-core executor, so one
    human grant means one thing everywhere. It fingerprints a location, never private content."""
    canonical = Path(str(root)).resolve().as_posix().casefold()
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def _load_live_grant(resolved, input_root):
    """Load and strictly validate the access-grant FILE the plan binds. Returns (record, raw bytes).
    Reads NOTHING under any prior root. Refuses on drift, malformed shape, a non-human grantor, an
    undated form, or revocation — the dated form is required here so the human's act provably
    precedes the read it permits."""
    block = resolved["content_origin"]
    path = _safe_input_path(input_root, block.get("access_grant_ref"), "the access grant")
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != str(block.get("access_grant_sha256") or ""):
        _refuse("GRANT DRIFT: the access grant file no longer hashes to the digest the plan bound; "
                "a changed grant is a different human decision, so a revised plan and a fresh "
                "approval are required")
    record = _load_yaml_strict_bytes(raw, "the access grant")
    problems = access_check.validate_grant_record(record, content_refs=PRIOR_RECORD_PATHS)
    if problems:
        _refuse("the access grant does not validate: %s" % "; ".join(problems))
    if not all(key in record for key in ("granted_on", "decision_source", "recorded_by")):
        _refuse("the access grant carries no granted_on, decision_source, or recorded_by; the "
                "Assessment Draft path reads a prior package only under the dated, sourced, "
                "recorded grant form, so the human's act provably precedes the read")
    if record.get("revoked") is True:
        revocation = record.get("revocation") or {}
        _refuse("the access grant is revoked (by %s on %s); a revoked permission authorizes "
                "nothing, and nothing here re-reads the prior package"
                % (revocation.get("revoked_by"), revocation.get("revoked_on")))
    if str(record.get("private_root_identity")) != str(block.get("private_root_identity")):
        _refuse("the plan names private root identity %r but the access grant names %r; one grant, "
                "one root" % (block.get("private_root_identity"),
                              record.get("private_root_identity")))
    return record, raw


def _verify_prior_root(grant, prior_root, input_root, target_root):
    """The run-supplied prior draft root, measured — never inferred, searched for, or defaulted.
    Returns (absolute root, canonical fingerprint)."""
    if prior_root is None or not str(prior_root).strip():
        _refuse("this plan carries over an existing governed draft, so the prior draft root must "
                "be supplied for this run (--prior-draft-root); nothing infers, searches for, or "
                "defaults it, and the plan itself never names it")
    root = Path(str(prior_root))
    if not root.is_absolute():
        _refuse("the prior draft root must be an absolute path supplied for this run")
    if art._is_link_like(root):
        _refuse("the prior draft root is a symlink or junction; nothing is read through links")
    if not root.is_dir():
        _refuse("no draft tree stands at the supplied prior draft root %s" % root)
    resolved_root = Path(os.path.abspath(str(root)))
    for label, other in (("session input root", input_root), ("target root", target_root)):
        if other is None:
            continue
        candidate = Path(os.path.abspath(str(other)))
        if resolved_root == candidate or candidate in resolved_root.parents \
                or resolved_root in candidate.parents:
            _refuse("the prior draft root overlaps the %s; a draft never carries content over "
                    "from its own session or its own target" % label)
    # the canonical fingerprint is compared with the validated grant BEFORE anything beneath the
    # root is enumerated (V01-004 Correction D): a root the grant does not cover is refused from
    # its path alone, and nothing walks, lists, or reads inside it
    fingerprint = _private_root_fingerprint(resolved_root)
    if fingerprint != str(grant.get("private_root_fingerprint") or ""):
        _refuse("the supplied prior draft root does not match the access grant's canonical root "
                "fingerprint; a grant for one root never covers a different root, however similar "
                "its contents, and the root is never re-pointed to fit")
    link = _tree_has_links(root)
    if link:
        _refuse("the prior draft tree contains the link-backed entry %s; nothing is read through "
                "links" % link)
    return resolved_root, fingerprint


# what a successor plan may legitimately differ from the prior frozen plan on: its own identity, its
# own target, the appearance it re-renders under (with the description lifted from that appearance,
# and the resolution provenance of that one selection), and the content-origin block itself
_SUCCESSOR_PLAN_DIFFERENCES = ("plan_id", "target_root", "pdf_appearance", "appearance_description",
                               "content_origin")


def _verify_plan_material_equality(resolved, prior_plan):
    """Everything the human approved about the assessment stays identical: course, sources, family,
    purpose, coverage, expectations, balance, resources, response, structure pin, epoch, visual
    contract, every planned stimulus and asset digest. Only the successor differences may differ."""
    keys = {k for k in resolved if not str(k).startswith("_")} | \
        {k for k in prior_plan if not str(k).startswith("_")}
    for key in sorted(keys, key=str):
        if key in _SUCCESSOR_PLAN_DIFFERENCES:
            continue
        if key == "resolution":
            new_res = {k: v for k, v in (resolved.get("resolution") or {}).items()
                       if k != "appearance_selection"}
            old_res = {k: v for k, v in (prior_plan.get("resolution") or {}).items()
                       if k != "appearance_selection"}
            if new_res != old_res:
                _refuse("the new plan resolved from a different standing epoch or pairing than the "
                        "prior draft; carrying content over across a change in the governed "
                        "structure is not supported — only the appearance, the target, the plan "
                        "identity, and the content-origin block may differ")
            continue
        if resolved.get(key) != prior_plan.get(key):
            _refuse("the new plan differs from the prior draft's frozen plan on %r; an "
                    "existing-source successor changes only the plan identity, the target, the PDF "
                    "appearance, and its own content-origin block — everything the human approved "
                    "about the assessment stays identical, including every planned figure and "
                    "asset digest" % key)


def _verify_prior_lineage(resolved, prior_root):
    """Open and hash the prior records — AFTER access is established — and reconcile them with the
    plan's bindings and with each other. Returns the prior records and the verification list."""
    block = resolved["content_origin"]
    read, digests = {}, {}
    for rel in PRIOR_RECORD_PATHS:
        path = _safe_input_path(prior_root, rel, "the prior record %s" % rel)
        data = path.read_bytes()
        read[rel] = data
        digests[rel] = hashlib.sha256(data).hexdigest()
    for rel, key in ((SOURCE_COPY_REL, "prior_source_sha256"),
                     (APPROVAL_COPY_REL, "prior_approval_sha256"),
                     (RECEIPT_REL, "prior_receipt_sha256"),
                     (PREVIEW_NAME, "prior_pdf_sha256")):
        if digests[rel] != str(block.get(key) or ""):
            _refuse("LINEAGE DRIFT: the prior record %s does not hash to the digest the plan "
                    "bound (%s); a drifted or substituted prior record is refused, never re-hashed "
                    "into agreement" % (rel, key))
    prior_plan = _load_yaml_strict_bytes(read[PLAN_COPY_REL], "the prior frozen plan")
    if plan_digest(prior_plan) != str(block.get("prior_plan_digest") or ""):
        _refuse("LINEAGE DRIFT: the prior frozen plan does not re-digest to the plan's "
                "prior_plan_digest")
    problems = plan_check.validate_plan(prior_plan)
    if problems:
        _refuse("the prior frozen plan does not validate: %s" % "; ".join(problems))
    if prior_plan.get("content_origin") is not None:
        _refuse("the prior draft was itself carried over from an earlier draft; this successor "
                "carries content over from an ORIGINALLY authored governed draft only, so lineage "
                "stays one step deep and every link is a record a human approved directly")
    prior_source = _load_yaml_strict_bytes(read[SOURCE_COPY_REL], "the prior frozen source")
    if prior_source.get("schema_type") != SOURCE_SCHEMA:
        _refuse("the prior frozen source is not an %s record" % SOURCE_SCHEMA)
    if str(prior_source.get("source_id") or "") != str(block.get("prior_source_id") or ""):
        _refuse("LINEAGE DRIFT: the prior frozen source is %r, not the plan's prior_source_id %r"
                % (prior_source.get("source_id"), block.get("prior_source_id")))
    if prior_source.get("plan_digest") != block.get("prior_plan_digest"):
        _refuse("LINEAGE DRIFT: the prior frozen source binds a different plan than the plan's "
                "prior_plan_digest")
    prior_approval = _load_yaml_strict_bytes(read[APPROVAL_COPY_REL],
                                             "the prior frozen approval")
    problems = appr_check.validate_approval(prior_approval)
    if problems:
        _refuse("the prior frozen approval does not validate: %s" % "; ".join(problems))
    if prior_approval.get("approval_id") != block.get("prior_approval_id"):
        _refuse("LINEAGE DRIFT: the prior approval is %r, not the plan's prior_approval_id %r"
                % (prior_approval.get("approval_id"), block.get("prior_approval_id")))
    if prior_approval.get("plan_digest") != block.get("prior_plan_digest"):
        _refuse("LINEAGE DRIFT: the prior approval binds a different plan than the plan's "
                "prior_plan_digest")
    if prior_approval.get("plan_ref") != prior_source.get("plan_ref"):
        _refuse("LINEAGE DRIFT: the prior approval and the prior source bind different plan files")
    program = prior_approval.get("program_authority")
    if isinstance(program, dict):
        for key, want in (("prior_program_approval_id", program.get("program_approval_id")),
                          ("prior_program_plan_digest", program.get("program_plan_digest"))):
            if key not in block:
                _refuse("the prior approval is a program projection but the plan omits %s; "
                        "program lineage is recorded, never dropped — and recording it claims no "
                        "projection for the new plan" % key)
            if str(block.get(key) or "") != str(want or ""):
                _refuse("LINEAGE DRIFT: %s disagrees with the prior approval's program authority"
                        % key)
    else:
        for key in plan_check.CONTENT_ORIGIN_CONDITIONAL:
            if key in block:
                _refuse("the plan carries %s but the prior approval was not a program projection; "
                        "a lineage no record supports is refused" % key)
    prior_receipt = _load_yaml_strict_bytes(read[RECEIPT_REL], "the prior production receipt")
    if prior_receipt.get("schema_type") != RECEIPT_SCHEMA:
        _refuse("the prior production receipt is not an %s record" % RECEIPT_SCHEMA)
    if prior_receipt.get("approval_id") != block.get("prior_approval_id") or \
            prior_receipt.get("plan_digest") != block.get("prior_plan_digest"):
        _refuse("LINEAGE DRIFT: the prior receipt names a different approval or plan than the "
                "prior approval it sits beside")
    if prior_receipt.get("pdf_sha256") != block.get("prior_pdf_sha256"):
        _refuse("LINEAGE DRIFT: the prior receipt records a different PDF than the plan binds")
    if prior_receipt.get("provenance_label") != PROVENANCE_LABEL:
        _refuse("the prior receipt's provenance is %r; only an originally authored governed draft "
                "(%s) is carried over" % (prior_receipt.get("provenance_label"), PROVENANCE_LABEL))
    if prior_receipt.get("mode") not in PRODUCED_MODES:
        _refuse("the prior receipt records mode %r, which is not a producing mode"
                % prior_receipt.get("mode"))
    _verify_plan_material_equality(resolved, prior_plan)
    return {"prior_plan": prior_plan, "prior_source": prior_source,
            "prior_approval": prior_approval, "prior_receipt": prior_receipt,
            "records_verified": [{"path": rel, "sha256": digests[rel]}
                                 for rel in PRIOR_RECORD_PATHS]}


# Moved verbatim to scripts/_gch/assessment_draft/existing_source.py (re-exported at the top of this file).


def _verify_content_origin(resolved, input_root, prior_root, *, new_source=None):
    """The successor's complete verification in the fixed order (proposal and activation already
    corroborated inside resolve_plan): grant → prior root → named material → prior records →
    lineage → plan material → (when a source is supplied) the canonical source diff. Returns the
    run-local observation the receipt records, the frozen-copy bytes the staging tree freezes,
    and the ephemeral origin facts the approval summary states (the mapping itself is serialized
    into no record; the account of where its underlying values are already bound and recorded
    sits beside ORIGIN_FACT_KEYS)."""
    block = resolved["content_origin"]
    grant, raw = _load_live_grant(resolved, input_root)
    root, fingerprint = _verify_prior_root(grant, prior_root, input_root,
                                           resolved.get("target_root"))
    lineage = _verify_prior_lineage(resolved, root)
    origin_facts = _origin_facts(grant, lineage)
    changes_observed = []
    if new_source is not None:
        problems, changes_observed = existing_source_diff_problems(
            new_source, lineage["prior_source"], block.get("permitted_changes"))
        if problems:
            _refuse("the assessment source differs from the prior frozen source outside the "
                    "permitted changes: %s" % "; ".join(problems[:8]))
    return {"prior_root": str(root), "fingerprint": fingerprint, "grant": grant,
            "grant_bytes": raw, "records_verified": lineage["records_verified"],
            "changes_observed": list(changes_observed), "prior_source": lineage["prior_source"],
            "origin_facts": origin_facts}


# =====================================================================================================
# PLAN RESOLUTION — read-only, idempotent, standing defaults filled visibly
# =====================================================================================================
def resolve_plan(plan, *, synthetic_visual_authority=None, standing_epoch=None,
                 synthetic_existing_source_authority=None):
    """Resolve one Assessment Draft plan against the recorded standing defaults and canonical
    profile records. Read-only and idempotent: resolving an already-resolved plan reproduces it
    byte-for-byte, so digest equality is the material-drift measurement.

    standing_epoch is an in-process (reference, sha256) pair a PROGRAM resolution threads so its
    children re-measure the program's own epoch instead of the mutable selector; it is consulted
    only for a plan with no recorded resolution, is digest-verified exactly like a recorded
    epoch, and is reachable from no CLI surface."""
    if not isinstance(plan, dict):
        _refuse("the plan is not a mapping")
    resolved = {k: v for k, v in plan.items() if not str(k).startswith("_")}

    # THE STANDING EPOCH RESOLVES FIRST: the recorded one for an already-resolved plan (re-read
    # with digest verification), the program-threaded one for a program child, the mutable
    # selector's current one otherwise. It resolves before structural validation because the
    # epoch may bind the standing visual arrangement the plan inherits below.
    recorded = resolved.get("resolution") if isinstance(resolved.get("resolution"), dict) else {}
    recorded_ref = recorded.get("standing_defaults_source")
    recorded_sha = recorded.get("decision_record_sha256")
    if not recorded_ref and standing_epoch:
        recorded_ref, recorded_sha = standing_epoch
    epoch, epoch_ref, epoch_sha = _standing_defaults(recorded_ref, recorded_sha)
    defaults = epoch.get("standing_defaults") or {}

    # THE STANDING VISUAL ARRANGEMENT (the 2026-08-20 epoch). An epoch that selects the
    # visual-stimulus contract fixes the visual arrangement of every plan resolved from it:
    # omission inherits the recorded pair, an explicit null refuses, and a replaced pair refuses
    # below AFTER the activation gate has corroborated whatever the plan declared. The four
    # pre-visual epochs (the CLOSED path+digest list in the plan checker) carry no selection, so
    # every plan recorded under them keeps resolving byte-for-byte. The in-process synthetic
    # authority exercises the contract machinery against synthetic records; the standing
    # arrangement binds this repository's real governed records, so inheritance is measured only
    # under the governed root.
    standing_visual = (defaults.get("visual_contract")
                       if synthetic_visual_authority is None else None)
    if isinstance(standing_visual, dict):
        if vis.CONTRACT_KEY in resolved and resolved[vis.CONTRACT_KEY] is None:
            _refuse("this plan writes visual_contract as null, but its standing epoch binds the "
                    "visual-stimulus arrangement for every new plan; the standing arrangement "
                    "is inherited, never opted out of, so a null declaration refuses rather "
                    "than silently dropping the arrangement")
        if resolved.get(vis.CONTRACT_KEY) is None:
            resolved[vis.CONTRACT_KEY] = {key: standing_visual[key]
                                          for key in vis.CONTRACT_KEYS}

    problems = plan_check.pre_resolution_problems(resolved)
    if problems:
        _refuse("the plan does not validate: %s" % "; ".join(problems))
    # THE EXISTING-GOVERNED-SOURCE SUCCESSOR (proposed, dormant). A plan that carries content_origin
    # is inert until the technical proposal AND the separate owner activation both corroborate under
    # the governed root — exactly the visual contract's discipline — and it may never be a program
    # child. The derived description is (re)written from the closed vocabulary, so a hand-edited one
    # changes the digest and refuses as drift.
    origin = resolved.get("content_origin")
    if origin is not None:
        if standing_epoch is not None:
            _refuse("a program-derived child plan carries content_origin; the existing-source "
                    "successor is a one-assessment act under its own human grant and its own direct "
                    "approval, never a projection of a program approval")
        authority_root = synthetic_existing_source_authority or ROOT
        found = plan_check.existing_source_authority_problems(origin, authority_root)
        if found:
            _refuse("the existing-source successor is not activated for this plan: %s"
                    % "; ".join(found))
        origin = dict(origin)
        origin["origin_description"] = plan_check.origin_description_for(
            origin.get("permitted_changes"))
        resolved["content_origin"] = origin
    # THE ACTIVATION GATE. A visual contract — declared by the plan or inherited from the
    # standing epoch — is inert until the pinned technical proposal AND the separate owner
    # activation both corroborate under the governed root. Both records exist in this repository
    # (ratified 2026-08-19, standing since the 2026-08-20 epoch); only the in-process
    # synthetic-fixture authority (unreachable from any CLI surface, exactly like the
    # syllabus_like posture) can point corroboration elsewhere, and it exists so the refusal
    # grammar itself stays provable.
    if vis.active(resolved):
        authority_root = synthetic_visual_authority or ROOT
        found = vis.authority_problems(resolved[vis.CONTRACT_KEY], authority_root,
                                       is_link=art._is_link_like)
        if found:
            _refuse("the visual-stimulus successor is not activated for this plan: %s"
                    % "; ".join(found))
    if isinstance(standing_visual, dict):
        standing_pair = {key: standing_visual[key] for key in vis.CONTRACT_KEYS}
        if resolved.get(vis.CONTRACT_KEY) != standing_pair:
            _refuse("this plan declares a visual arrangement different from the standing one "
                    "its epoch binds; the ratified visual-stimulus contract v0.2 is the sole "
                    "standing visual arrangement for new plans, so a replaced or drifted "
                    "declaration refuses — a different arrangement is a new owner decision and "
                    "a new default epoch, never a plan-level substitution")

    family = resolved["assessment"]["family"]

    # --- document structure: the standing family pairing unless the plan explicitly selects -------
    structure = resolved.get("document_structure")
    if structure is None:
        pairing = (defaults.get("family_pairings") or {}).get(family)
        if not isinstance(pairing, dict):
            _refuse("the standing-default epoch pairs no document structure with the %r family; "
                    "an explicit document_structure selection is required" % family)
        structure = {"profile": pairing.get("profile"), "version": str(pairing.get("version")),
                     "resolution": "standing_default"}
    else:
        structure = dict(structure)
        structure["resolution"] = structure.get("resolution") or "plan_override"
        if structure["resolution"] not in ("standing_default", "plan_override"):
            _refuse("document_structure resolution %r is not standing_default or plan_override"
                    % structure["resolution"])
    anatomy, pin_problems = plan_check.resolve_pin("document_structure", structure, ROOT)
    if pin_problems:
        _refuse("the document structure selection does not resolve: %s"
                % "; ".join(pin_problems))
    if anatomy["params"]["document_family"] != family:
        _refuse("the selected document structure is recorded for the %r family but the plan "
                "requests %r; family and structure resolve together"
                % (anatomy["params"]["document_family"], family))
    structure["record_sha256"] = anatomy["sha256"]
    resolved["document_structure"] = structure

    # --- PDF appearance: the standing course-handout selection unless the plan overrides ----------
    appearance = resolved.get("pdf_appearance")
    if appearance is None:
        standing = defaults.get("pdf_appearance")
        if not isinstance(standing, dict):
            _refuse("the standing-default epoch records no PDF appearance selection")
        appearance = {"profile": standing.get("profile"), "version": str(standing.get("version")),
                      "resolution": "standing_default"}
    else:
        appearance = dict(appearance)
        appearance["resolution"] = appearance.get("resolution") or "plan_override"
        if appearance["resolution"] not in ("standing_default", "plan_override"):
            _refuse("pdf_appearance resolution %r is not standing_default or plan_override"
                    % appearance["resolution"])
    style, pin_problems = plan_check.resolve_pin("pdf_appearance", appearance, ROOT)
    if pin_problems:
        _refuse("the PDF appearance selection does not resolve: %s" % "; ".join(pin_problems))
    appearance["record_sha256"] = style["sha256"]
    resolved["pdf_appearance"] = appearance

    # --- response-space policy: 'inherit' resolves from the anatomy, visibly ----------------------
    response = dict(resolved.get("response") or {})
    # HISTORICAL COMPATIBILITY: a plan resolved from a recorded pre-v0.2 epoch (the closed list in
    # the plan checker) keeps its location-free response block byte-for-byte. The location fields
    # did not exist in that epoch's vocabulary; writing them in here would change the plan digest
    # and void its recorded approval. The effective location is derived as on_handout inside
    # effective_anatomy at composition time and is NEVER written back into the plan. Both fields
    # must be absent together; any other shape resolves (and refuses) on the ordinary path below.
    historical = ("location" not in response and "location_resolution" not in response
                  and plan_check.is_pre_location_epoch(epoch_ref, epoch_sha))
    # WHERE the work is done resolves FIRST: on separate paper the space policy is not a free
    # choice, so the order keeps the two from being resolved into a contradiction.
    if historical:
        pass
    elif response.get("location", "inherit") == "inherit":
        response["location"] = adc.anatomy_value(anatomy["params"], "response_location")
        response["location_resolution"] = "standing_default"
    else:
        response["location_resolution"] = response.get("location_resolution") or "plan_override"
    if response.get("response_space_policy", "inherit") == "inherit":
        # .get: a historical (pre-location) plan carries no location key at all
        response["response_space_policy"] = ("declared_only"
                                             if response.get("location") == "separate_paper"
                                             else anatomy["params"]["response_space_policy"])
        response["response_space_resolution"] = "standing_default"
    else:
        response["response_space_resolution"] = response.get("response_space_resolution") \
            or "plan_override"
    if response.get("location") == "separate_paper" \
            and response["response_space_policy"] != "declared_only":
        _refuse("this plan asks for work on separate paper AND working space on the page "
                "(response_space_policy %r); those contradict, so the plan refuses rather than "
                "silently dropping one. Choose one before approving."
                % response["response_space_policy"])
    resolved["response"] = response

    # --- source verification posture: stated on the plan, so the identity carries it -------------
    # Purely derived from each source's declared access, so resolution stays filesystem-free and
    # idempotent; the BYTES behind a byte_bound source are re-derived separately by
    # verify_public_sources, at plan time and again under the approval lock.
    sources = []
    for source in resolved.get("public_sources") or []:
        entry = dict(source)
        entry["verification"] = (plan_check.VERIFICATION_BYTE_BOUND
                                 if entry.get("access") in plan_check.BYTE_BOUND_ACCESS
                                 else plan_check.VERIFICATION_UNVERIFIED)
        sources.append(entry)
    resolved["public_sources"] = sources

    # --- plain-language lift: the intake speaks from the plan, never from a profile lookup --------
    resolved["structure_description"] = _lift_description(
        anatomy["intake"], "structure_summary",
        "numbered questions with lettered parts and working space")
    resolved["appearance_description"] = _lift_description(
        style["intake"], "appearance_summary",
        "a restrained black-and-white Times handout on US Letter paper")
    resolved["spacing_description"] = _lift_description(
        anatomy["intake"], "spacing_summary", "ordinary spacing between questions")

    resolved["resolution"] = {
        "standing_defaults_source": epoch_ref,
        "decision_record_sha256": epoch_sha,
        "family_pairing": structure["resolution"],
        "appearance_selection": appearance["resolution"],
        "note": "standing defaults are versioned; this plan re-measures the exact epoch record it "
                "resolved from, so repointing the selector can never invalidate this approval",
    }

    problems = plan_check.validate_plan(resolved)
    if problems:
        _refuse("the resolved plan does not validate: %s" % "; ".join(problems))
    return resolved, anatomy, style


def _lift_description(intake, key, fallback):
    value = str(intake.get(key) or "").strip()
    return value if value else fallback


# =====================================================================================================
# THE PLAIN-LANGUAGE INTAKE — one readable summary, one question, no machinery
# =====================================================================================================
_FAMILY_LABELS = {"problem_set": "problem set", "quiz_exam": "quiz or exam",
                  "guided_worksheet": "guided worksheet",
                  "analytic_project_brief": "analytic or project brief",
                  "exit_ticket": "exit ticket"}
_BALANCE_LABELS = {"none": "not used", "light": "a light touch", "moderate": "a moderate share",
                   "heavy": "a heavy share"}
# Every course-handout appearance record (course_handout_standard, its _v2 and tagged successors,
# and the compact-header candidate) sets Times type, one-inch margins, US Letter, black and white;
# the summary may restate that look for these records and for no other.
_COURSE_HANDOUT_APPEARANCE_PREFIX = "template_profile:assessment_pdf_style_course_handout_"
_POLICY_WORDS = {"per_item": "working space after every question",
                 "per_part": "working space after every lettered part",
                 "declared_only": "working space only where the content asks for it"}
# WHERE the work is done, said plainly. Under separate paper the space policy is not mentioned as a
# choice, because there is no working space on the page for it to describe.
_LOCATION_WORDS = {
    "on_handout": "on the handout itself",
    "separate_paper": "on separate paper the student supplies, not on the handout",
}
_LOCATION_CONSEQUENCE = {
    "on_handout": "the page carries %s",
    "separate_paper": "the page carries the questions only, with no working space, and prints one "
                      "instruction telling students to work on separate paper and number each "
                      "response",
}
# How each source's evidence is described to the human. Byte-bound sources say the material was
# read; reference-only sources say plainly that nothing about their content was checked. No hash,
# path, manifest, or record name ever appears in this wording.
_ACCESS_WORDS = {
    "local_file": "the actual file was provided with the request and read",
    "local_manifest": "the actual course materials were provided with the request and read",
    "public_url_reference": "named as a web reference only; its content was not checked",
    "described_only": "described in the request only; no material was provided or checked",
}
_RESOLUTION_WORDS = {"standing_default": "the standing selection for this assessment type, "
                                         "applied automatically and shown here",
                     "plan_override": "an explicit selection recorded on this plan"}

CURRENT_SETUP_HEADING = "## Current setup --- change anything below before approving"


def _human_minutes(minutes):
    if minutes < 60:
        return "about %d minutes" % minutes
    hours, rest = divmod(minutes, 60)
    if rest == 0:
        return "about %d hour%s" % (hours, "" if hours == 1 else "s")
    return "about %d hour%s %d minutes" % (hours, "" if hours == 1 else "s", rest)


_VS_ROLE_WORDS = {"interpretation_target": "read directly",
                  "data_reference": "use as presented data",
                  "structure_support": "use as a supporting outline"}


def _require_origin_facts(facts):
    """The closed origin-facts mapping, or a controlled refusal: exactly ORIGIN_FACT_KEYS, every
    value non-empty text, both dates strict YYYY-MM-DD. Nothing is defaulted or inferred."""
    if not isinstance(facts, dict):
        _refuse("this plan carries over an earlier draft, but the origin facts the summary must "
                "state were not supplied as a mapping; the summary is composed only from the "
                "validated grant and the validated prior records, never from the plan alone")
    missing = sorted(set(ORIGIN_FACT_KEYS) - set(facts))
    unknown = sorted(str(k) for k in facts if k not in ORIGIN_FACT_KEYS)
    if missing or unknown:
        _refuse("the origin facts are not the closed set %s (missing %s; unknown %s)"
                % (list(ORIGIN_FACT_KEYS), missing, unknown))
    for key in ORIGIN_FACT_KEYS:
        value = facts[key]
        if not isinstance(value, str) or not value.strip():
            _refuse("origin fact %s is not non-empty text (%r)" % (key, type(value).__name__))
    for key in ("granted_on", "prior_produced_on"):
        if _strict_date_text(facts[key]) is None:
            _refuse("origin fact %s (%r) is not a strict YYYY-MM-DD date" % (key, facts[key]))
    return facts


def approval_summary_text(resolved, origin_facts=None):
    """The complete plain-language summary a human reads before the ONE approval question. Derived
    only from resolved plan values; profile ids, digests, record names, and commands never reach it,
    and the composed text REFUSES ITSELF if machine vocabulary or a second question slips in.

    origin_facts — REQUIRED exactly when the plan carries content_origin, and refused otherwise:
    the closed ephemeral mapping _verify_content_origin built from the validated live grant and
    the validated prior records (see ORIGIN_FACT_KEYS). The carried-over statements are composed
    from those facts, never from the content_origin block, and the same machine-vocabulary and
    one-question screens apply to them, verbatim purpose included."""
    course = resolved["course"]
    assessment = resolved["assessment"]
    coverage = resolved["coverage"]
    expectations = resolved["expectations"]
    balance = resolved["balance"]
    response = resolved["response"]
    lines = []
    lines.append("# Assessment draft plan --- %s" % assessment["title"])
    lines.append("")
    lines.append(CURRENT_SETUP_HEADING)
    lines.append("")
    lines.append("1. **Course and sources.** %s (%s), %s." % (course["title"], course["label"],
                                                              course["term"]))
    unverified = []
    for source in resolved["public_sources"]:
        lines.append("   - %s --- %s; %s." % (source["title"], source["role"].replace("_", " "),
                                              _ACCESS_WORDS[source["access"]]))
        if source.get("verification") != plan_check.VERIFICATION_BYTE_BOUND:
            unverified.append(source["title"])
    if unverified:
        lines.append("   Read but not checked: %s. What this draft says it covers rests on the "
                     "material that WAS provided and read, not on those." % "; ".join(unverified))
    carried = resolved.get("content_origin")
    if carried is None:
        if origin_facts is not None:
            _refuse("origin facts were supplied for a plan that carries no content_origin; the "
                    "ordinary summary states no such facts")
        lines.append("   No private banks, keys, rubrics, prior assessments, or other private material "
                     "are read on this path.")
    else:
        # the existing-source successor: say plainly WHICH earlier draft is carried over and when
        # it was produced (the prior receipt's produced_on stamp — its latest governed production,
        # initial, revision, or recovery — so "produced on", never "created on"), WHO gave the
        # access permission and when, WHO separately wrote it down,
        # and its verbatim purpose — every one of those from the validated grant and prior
        # records, never from the plan — then the permitted kinds of difference as the CEILING
        # they are at planning time, and that anything outside it is refused when the draft is
        # created. Never that nothing private was read; never that changes have already happened.
        facts = _require_origin_facts(origin_facts)
        permitted = [plan_check.PERMITTED_CHANGE_WORDS[change]
                     for change in plan_check.PERMITTED_CHANGES
                     if change in (carried.get("permitted_changes") or [])]
        if not permitted:
            _refuse("the content-origin block permits no kind of difference at all, so no truthful "
                    "boundary can be stated for the human")
        lines.append("   This plan carries over the content of an earlier private draft of this same "
                     "assessment: \"%s\", produced on %s under an earlier approved plan. That earlier "
                     "draft is read only under a separate access permission naming exactly that "
                     "draft; apart from it, no bank, key, rubric, or other private material is "
                     "read on this path." % (facts["prior_title"], facts["prior_produced_on"]))
        lines.append("   The permission was given by %s on %s. It was written down separately by "
                     "%s, a different party from the one who gave it. Its stated purpose, quoted "
                     "exactly from the permission: %s"
                     % (facts["grantor"], facts["granted_on"], facts["recorder"],
                        facts["purpose"]))
        lines.append("   What may differ from that earlier draft is limited in advance. This plan "
                     "permits at most these kinds of difference: %s. That is a ceiling set now, not "
                     "a list of changes already made: when the draft is created, every difference "
                     "from the earlier draft must fall inside that ceiling and everything else must "
                     "match the earlier draft exactly, or the draft is refused rather than created."
                     % "; ".join(permitted))
    lines.append("2. **What this is.** A %s: %s" % (_FAMILY_LABELS[assessment["family"]],
                                                    assessment["purpose"]))
    # COMPLETE, not condensed: the human approves exactly what is listed here, so every unit,
    # topic, and outcome the plan binds is enumerated — nobody should need to open a machine
    # record to discover what an approval covers. Bullets keep long lists readable.
    lines.append("3. **Coverage.** Every unit, topic, and outcome this draft is planned to "
                 "cover, in full:")
    lines.append("   Units:")
    for unit in coverage["units"]:
        lines.append("   - %s" % unit)
    lines.append("   Topics:")
    for topic in coverage["topics"]:
        lines.append("   - %s" % topic)
    lines.append("   Outcomes exercised:")
    for outcome in coverage["outcomes"]:
        lines.append("   - %s" % outcome)
    lines.append("4. **Length and time.** %d questions, planned for %s of student work."
                 % (expectations["item_count"], _human_minutes(expectations["student_time_minutes"])))
    lines.append("   Question styles: %s." % ", ".join(expectations["item_types"]))
    lines.append("5. **Skills balance.** Interpretation: %s. Computation: %s. Visual reasoning: "
                 "%s. Explanation: %s. Transfer: %s."
                 % tuple(_BALANCE_LABELS[balance[key]] for key in
                         ("interpretation", "computation", "visual_reasoning", "explanation",
                          "transfer")))
    if vis.active(resolved):
        lines.append("   Figures follow the standing arrangement for every new assessment: a "
                     "question that points at a chart, plot, or diagram carries that display on "
                     "its own page, planned ahead and checked exactly, or this plan says plainly "
                     "why no figure is needed.")
        stimuli = resolved.get(vis.STIMULI_KEY) or []
        if stimuli:
            lines.append("   Figures: %d planned, each drawn into the page and checked "
                         "byte-for-byte against this plan:" % len(stimuli))
            for entry in stimuli:
                if carried is not None:
                    # the prior plan's stimuli were verified equal, digests included; the figure
                    # BYTES are an enforced condition of creating the draft, stated as such, and a
                    # carried-over figure is never called newly drawn
                    origin = ("it must be carried over byte-for-byte from the earlier draft when "
                              "the draft is created, or the draft is refused")
                elif entry.get("source_relationship") == vis.REL_FRESH:
                    origin = "newly drawn for this assessment"
                else:
                    origin = ("reused directly from the course material named in the "
                              "sources above")
                placement = entry.get("placement") or {}
                where = "question %s" % str(placement.get("item", "")).replace(
                    "item-", "")
                if placement.get("part"):
                    part_number = str(placement["part"]).replace("part-", "")
                    where += ", part %s" % (chr(96 + int(part_number))
                                            if part_number.isdigit() else part_number)
                lines.append("   - a %s in %s, which students %s; %s."
                             % (str(entry.get("display_kind")).replace("_", " "),
                                where,
                                _VS_ROLE_WORDS.get(str(entry.get("role")),
                                                   "work from"),
                                origin))
        waiver = resolved.get(vis.WAIVER_KEY)
        if waiver:
            lines.append("   No figure is planned even though visual reading is expected. "
                         "Reason: %s" % str(waiver.get("rationale")).strip())
    resources = resolved["allowed_resources"]
    lines.append("6. **Allowed resources.** %s."
                 % ("; ".join(resources) if resources else "None beyond pencil and paper"))
    # a pre-v0.2 plan carries no location fields; its effective arrangement is on-handout by that
    # epoch's construction, and the standing-selection wording describes it truthfully
    location = response.get("location") or "on_handout"
    location_resolution = response.get("location_resolution") or "standing_default"
    consequence = _LOCATION_CONSEQUENCE[location]
    if location == "on_handout":
        consequence = consequence % _POLICY_WORDS[response["response_space_policy"]]
    where = _LOCATION_WORDS[location]
    lines.append("7. **Where students write.** %s%s (%s). On paper either way; %s."
                 % (where[:1].upper(), where[1:],
                    _RESOLUTION_WORDS[location_resolution], consequence))
    lines.append("8. **Document structure.** %s (%s)."
                 % (resolved["structure_description"],
                    _RESOLUTION_WORDS[resolved["document_structure"]["resolution"]]))
    lines.append("   Spacing: %s." % resolved["spacing_description"])
    lines.append("9. **Appearance on paper.** %s (%s)."
                 % (resolved["appearance_description"],
                    _RESOLUTION_WORDS[resolved["pdf_appearance"]["resolution"]]))
    adjustments = resolved.get("adjustments") or []
    if adjustments:
        lines.append("10. **Adjustments from the standing setup.**")
        for adjustment in adjustments:
            lines.append("    - %s: %s" % (adjustment["adjustment_id"].replace("_", " "),
                                           adjustment["reason"]))
    else:
        lines.append("10. **Adjustments from the standing setup.** None; everything above is the "
                     "ordinary standing arrangement for this assessment type.")
    lines.append("11. **Where the draft goes, and how far it goes.** A private folder at %s, "
                 "holding the PDF preview and this plan's records. It is a DRAFT for your review "
                 "only: nothing is placed on a course site, handed to students, sent anywhere, or "
                 "uploaded, and nothing produced here is student-ready."
                 % resolved["target_root"])
    qualifications = list(resolved.get("unresolved_assumptions") or [])
    if qualifications:
        lines.append("12. **Assumptions and qualifications.**")
        for qualification in qualifications:
            lines.append("    - %s" % qualification)
    else:
        lines.append("12. **Assumptions and qualifications.** None recorded.")
    lines.append("")
    lines.append("Everything above is a setting, not a decision already taken: say what you would "
                 "like changed and this list is redone before anything is created.")
    lines.append("")
    lines.append("## What one approval creates")
    lines.append("")
    if carried is None:
        lines.append("- The complete key-free assessment content, written fresh for this plan.")
    else:
        lines.append("- The key-free assessment content carried over from the earlier draft, "
                     "differing from it at most in the ways listed above; any other difference is "
                     "refused when the draft is created.")
    # The parenthesis below describes the course-handout records, and only those: every one of
    # them sets Times type with one-inch margins on US Letter in black and white, and that exact
    # sentence is what every summary composed so far says (AD82 pins its bytes). Any other
    # appearance is described in its own words in item 9, so the line points there instead of
    # restating a look the page would not have.
    appearance_ref = str((resolved.get("pdf_appearance") or {}).get("profile") or "")
    if appearance_ref.startswith(_COURSE_HANDOUT_APPEARANCE_PREFIX):
        lines.append("- One typeset PDF preview in the private folder above, in the shared "
                     "course-handout look (Times type, one-inch margins, US Letter, black and "
                     "white).")
    else:
        lines.append("- One typeset PDF preview in the private folder above, in the appearance "
                     "on paper described in item 9.")
    lines.append("- The same approval also covers fixing compilation or layout defects, revising "
                 "the content under this unchanged plan, re-creating the PDF, and rebuilding the "
                 "folder exactly if it is ever lost.")
    lines.append("")
    lines.append("## What this does not create")
    lines.append("")
    lines.append("- No answer material of any kind: no keys, no worked answers, no rubrics, no "
                 "scores, no point values.")
    lines.append("- No due dates, submission directions, or course-system entries.")
    lines.append("- No publication, upload, or release of anything, anywhere.")
    lines.append("- Changing the course, sources, assessment type, coverage, length, timing, "
                 "resources, where students write, the term shown on the page, the folder, or any "
                 "other selection above needs a fresh plan and a fresh approval.")
    lines.append("")
    lines.append(APPROVAL_QUESTION)
    text = "\n".join(lines) + "\n"

    # the one path the summary is REQUIRED to show is the user-chosen private output location;
    # it is data, not machinery, so it is masked before the vocabulary scan (a digest or record
    # name anywhere else still refuses)
    scan_text = text.replace(str(resolved["target_root"]), "(the private output location)")
    hit = adc.machine_term_match(scan_text, exempt=("approval",))
    if hit:
        _refuse("the composed approval summary carries machine vocabulary (%r) and is refused "
                "rather than shown; plain language is a hard requirement of the intake"
                % hit.group(0))
    question_lines = [line for line in text.splitlines()
                      if line.strip().endswith("?") and not line.lstrip().startswith(("-", "*"))
                      and not re.match(r"^\s*\d+\.", line)]
    if question_lines != [APPROVAL_QUESTION]:
        _refuse("the composed approval summary must ask exactly one question, the approval "
                "question; found %d question line(s)" % len(question_lines))
    return text


def _approval_id_for(resolved, digest):
    stem = re.sub(r"[^a-z0-9.-]+", "-", str(resolved.get("plan_id", "")).lower())
    stem = re.sub(r"^adp-", "", stem).strip("-") or "assessment"
    candidate = "ada-%s-%s" % (stem[:60], digest[:8])
    if not APPROVAL_ID_RX.fullmatch(candidate):
        _refuse("the derived approval id %r is outside the safe vocabulary; the plan id must be "
                "an ordinary lowercase slug" % candidate)
    return candidate


def _approval_template_record(resolved, digest, summary_sha):
    return {
        "schema_type": APPROVAL_SCHEMA,
        "approval_id": _approval_id_for(resolved, digest),
        "course_title": resolved["course"]["title"],
        "assessment_title": resolved["assessment"]["title"],
        "assessment_family": resolved["assessment"]["family"],
        "plan_ref": "",
        "plan_digest": digest,
        "summary_ref": "approval_summary.%s.md" % digest[:12],
        "summary_sha256": summary_sha,
        "target_root": resolved["target_root"],
        "approved_by": "",
        "recorded_by": "",
        "approved_on": "",
        "decision_source": "direct_human_approval",
        "approval_question": APPROVAL_QUESTION,
        "response": "",
        "scope": appr_check.SCOPE,
        "covers": list(appr_check.COVERS),
        "grants_no_authority": {key: False for key in appr_check.NO_AUTHORITY_KEYS},
        "template_note": "an unfilled template is not a decision; the recording interface refuses "
                         "it until a named human's affirmative answer fills it",
    }


def _write_scoped(path, content):
    """Digest-scoped artifacts are immutable: identical content is a no-op, different content at the
    same scoped name refuses. Returns True when the file was newly written."""
    path = Path(path)
    if art._is_link_like(path):
        _refuse("refusing to write through the symlinked path %s" % path)
    if path.exists():
        existing = path.read_text(encoding="utf-8")
        if existing == content:
            return False
        _refuse("%s already exists with different content; plan artifacts are immutable and "
                "digest-scoped — a changed plan resolves to a new digest and new artifact names"
                % path.name)
    _write_atomic(path, content)
    return True


def prepare_plan(plan_rel, input_root, *, synthetic_visual_authority=None,
                 standing_epoch=None, prior_root=None,
                 synthetic_existing_source_authority=None):
    """draft-plan: resolve the plan, emit the digest-scoped resolved plan, the plain-language
    summary, and the unfilled approval template. Writes nothing anywhere but beside the plan."""
    input_root = Path(input_root)
    if art._is_link_like(input_root):
        _refuse("the input root is a symlink or junction; refusing to operate through links")
    if not input_root.is_dir():
        _refuse("the input root %s is not an existing directory" % input_root)
    plan_path = _resolve_under(input_root, plan_rel, "the plan", must_exist=True)
    raw = _load_yaml(plan_path, "the plan")
    resolved, _anatomy, _style = resolve_plan(
        raw, synthetic_visual_authority=synthetic_visual_authority,
        standing_epoch=standing_epoch,
        synthetic_existing_source_authority=synthetic_existing_source_authority)
    # measured HERE so a missing, drifted, or unsafe source is reported before a human is asked to
    # approve anything — and measured again under the lock before any write
    verify_public_sources(resolved, input_root)
    origin_facts = None
    if resolved.get("content_origin") is not None:
        # the existing-source successor: the human grant, the run-supplied prior root, and the
        # prior lineage are measured HERE so the human reads a summary about a package that
        # actually reconciles — and measured again under the approval lock before any write.
        # The validated records' human-facing facts are handed to the summary composer ONLY: the
        # facts mapping is serialized into no plan, approval template, or source. Its values are
        # already bound by the plan's grant and prior-record digests, its wording by the summary
        # digest the approval pins; production later records the grantor and grant date in the
        # receipt and freezes the grant bytes beside the frozen approval (see ORIGIN_FACT_KEYS).
        origin_facts = _verify_content_origin(resolved, input_root, prior_root)["origin_facts"]
    if resolved.get("unresolved_blockers"):
        _refuse("the plan carries unresolved blockers and is not summarized for approval: %s"
                % "; ".join(str(b) for b in resolved["unresolved_blockers"]))

    buffer = _dump_yaml(resolved)
    reloaded = yaml.safe_load(buffer)
    digest = plan_digest(reloaded)
    if plan_digest(resolved) != digest:
        _refuse("the resolved plan does not survive its own serialization round-trip; refusing to "
                "emit artifacts whose names would lie about their content")
    d12 = digest[:12]
    summary = approval_summary_text(reloaded, origin_facts=origin_facts)
    summary_sha = hashlib.sha256(summary.encode("utf-8")).hexdigest()
    template = _approval_template_record(reloaded, digest, summary_sha)

    stem = plan_path.name[:-4] if plan_path.name.endswith(".yml") else plan_path.name
    resolved_name = "%s.resolved.%s.yml" % (stem, d12)
    summary_name = "approval_summary.%s.md" % d12
    template_name = "approval_template.%s.yml" % d12
    _write_scoped(plan_path.parent / resolved_name, buffer)
    _write_scoped(plan_path.parent / summary_name, summary)
    _write_scoped(plan_path.parent / template_name, _dump_yaml(template))

    written = _load_yaml(plan_path.parent / resolved_name, "the emitted resolved plan")
    if plan_digest(written) != digest:
        _refuse("the emitted resolved plan re-reads with a different digest; refusing to hand a "
                "human a summary whose scope is wrong")
    return {"resolved_plan": str(plan_path.parent / resolved_name),
            "approval_summary": str(plan_path.parent / summary_name),
            "approval_template": str(plan_path.parent / template_name),
            "plan_digest": digest, "summary_sha256": summary_sha,
            "approval_question": APPROVAL_QUESTION}


_RESOLVED_NAME_RX = re.compile(r"\.resolved\.([0-9a-f]{12})\.yml$")


def record_approval(plan_rel, input_root, approved_by, *, approved_on=None, recorded_by=None,
                    response="", verbatim=None, program_authority=None):
    """draft-approve: RECORD an affirmative decision a named human already made. This interface
    never decides, infers, defaults, or auto-confirms an approval: any response other than the
    exact affirmative refuses and writes nothing.

    program_authority (additive, Assessment Program kernel v0.1): a closed provenance block naming
    the ONE program approval this child approval is a projection of. When present, the record is
    written with the program-projection decision source and the PROGRAM question — the question
    the human actually answered; the per-document question was never posed — and the 0.2.0
    approval checker validates the block. The caller (the program orchestrator) is responsible
    for having verified the program approval before deriving the block; this seam still records
    only what it is handed and refuses anything that does not validate."""
    input_root = Path(input_root)
    if art._is_link_like(input_root):
        _refuse("the input root is a symlink or junction; refusing to operate through links")
    if not input_root.is_dir():
        _refuse("the input root %s is not an existing directory" % input_root)
    plan_path = _resolve_under(input_root, plan_rel, "the resolved plan", must_exist=True)
    resolved = _load_yaml(plan_path, "the resolved plan")
    problems = plan_check.validate_plan(resolved)
    if problems:
        _refuse("the resolved plan does not validate: %s" % "; ".join(problems))
    if program_authority is not None and resolved.get("content_origin") is not None:
        _refuse("a program projection cannot approve a plan that carries content_origin; the "
                "existing-source successor is a one-assessment act under its own human grant and "
                "its own direct approval, never a projection of a program approval")
    digest = plan_digest(resolved)
    d12 = digest[:12]
    match = _RESOLVED_NAME_RX.search(plan_path.name)
    if not match or match.group(1) != d12:
        _refuse("the plan file %s does not carry its own digest scope in its name; approvals are "
                "recorded against the artifact the plan step emitted, not a copy" % plan_path.name)
    summary_path = plan_path.parent / ("approval_summary.%s.md" % d12)
    if not summary_path.is_file():
        _refuse("the digest-scoped summary %s is missing beside the plan; the approval binds the "
                "summary the human read, so a missing summary is a missing binding"
                % summary_path.name)
    if str(response).strip() != AFFIRMATIVE_RESPONSE:
        _refuse("the response %r is not the exact affirmative %r; declining or requesting changes "
                "creates no approval and no production state — NOTHING was recorded"
                % (response, AFFIRMATIVE_RESPONSE))
    summary_bytes = summary_path.read_bytes()
    record = _approval_template_record(resolved, digest,
                                       hashlib.sha256(summary_bytes).hexdigest())
    record.pop("template_note")
    record["plan_ref"] = plan_path.name
    record["approved_by"] = str(approved_by or "").strip()
    record["recorded_by"] = str(recorded_by or "").strip() or \
        "assessment draft recording interface (assessment_production_cli draft-approve)"
    record["approved_on"] = str(approved_on or "").strip() or _today()
    record["response"] = AFFIRMATIVE_RESPONSE
    if verbatim:
        record["response_verbatim"] = str(verbatim)
    if program_authority is not None:
        record["decision_source"] = appr_check.PROJECTION_DECISION_SOURCE
        record["approval_question"] = appr_check.PROGRAM_APPROVAL_QUESTION
        record["program_authority"] = dict(program_authority)
    problems = appr_check.validate_approval(record)
    if problems:
        _refuse("the approval does not validate and was NOT recorded: %s" % "; ".join(problems))
    approval_path = plan_path.parent / ("approval.%s.yml" % d12)
    if art._is_link_like(approval_path):
        _refuse("refusing to write through the symlinked path %s" % approval_path)
    if approval_path.exists():
        _refuse("an approval has already been recorded for this plan (%s). An approval is never "
                "rewritten: if the plan changes it becomes a new plan, and you are asked about "
                "that one separately." % approval_path.name)
    _write_atomic(approval_path, _dump_yaml(record))
    return {"approval": str(approval_path), "approval_id": record["approval_id"],
            "approved_by": record["approved_by"], "approved_on": record["approved_on"],
            "plan_digest": digest}


# =====================================================================================================
# THE ATTEMPT HISTORY — hash-chained, lock-serialized, append-only implementation evidence
# =====================================================================================================
def ledger_path(approval_id):
    if not APPROVAL_ID_RX.fullmatch(str(approval_id or "")):
        _refuse("approval id %r is outside the safe filename vocabulary; refusing to map it onto "
                "a ledger name" % approval_id)
    return os.path.join(ROOT, LEDGER_DIRNAME, approval_id + ".yml")


def load_ledger(approval_id):
    path = ledger_path(approval_id)
    if not os.path.isfile(path):
        return path, {"schema_type": EXERCISE_SCHEMA, "ledger_version": LEDGER_VERSION,
                      "approval_id": approval_id, "events": []}
    record = _load_yaml(path, "the attempt history")
    return path, record


def verify_ledger(record, approval_id):
    """Every way this history could have been edited rather than appended to. Empty list = intact.
    Corruption is REPORTED and the file left byte-identical — never repaired or obeyed."""
    findings = []
    if record.get("schema_type") != EXERCISE_SCHEMA:
        findings.append("history schema_type %r is not %s" % (record.get("schema_type"),
                                                              EXERCISE_SCHEMA))
    if record.get("ledger_version") != LEDGER_VERSION:
        findings.append("history version %r is not %s; foreign versions are reported, never "
                        "normalized" % (record.get("ledger_version"), LEDGER_VERSION))
    if record.get("approval_id") != approval_id:
        findings.append("history names approval %r, not %r" % (record.get("approval_id"),
                                                               approval_id))
    events = record.get("events")
    if not isinstance(events, list):
        return findings + ["history events is not a list"]
    chain = _CHAIN_SEED
    runs, produced_initial = {}, 0
    for n, event in enumerate(events, 1):
        if not isinstance(event, dict):
            findings.append("event %d is not a mapping" % n)
            continue
        if event.get("seq") != n:
            findings.append("event %d carries seq %r; the sequence is contiguous" % (n, event.get("seq")))
        if event.get("event") not in EVENTS:
            findings.append("event %d kind %r is outside the vocabulary" % (n, event.get("event")))
        mode = event.get("mode")
        if mode not in MODES:
            findings.append("event %d mode %r is outside the vocabulary" % (n, mode))
        expected = _chain_link(chain, event)
        if event.get("chain_sha256") != expected:
            findings.append("event %d breaks the hash chain; the history was edited, reordered, or "
                            "truncated rather than appended to" % n)
        chain = event.get("chain_sha256") or expected
        run_id = str(event.get("run_id") or "")
        runs.setdefault(run_id, []).append(event)
        if event.get("event") == E_PRODUCED and mode == MODE_INITIAL:
            produced_initial += 1
            if not re.fullmatch(r"[0-9a-f]{64}", str(event.get("receipt_sha256") or "")):
                findings.append("event %d records no 64-hex receipt digest" % n)
        if event.get("event") == E_PRODUCED and mode == MODE_REVISION \
                and not event.get("revision_of"):
            findings.append("event %d is a revision with no revision_of lineage" % n)
    if produced_initial > 1:
        findings.append("history records %d initial productions; one approval creates one draft"
                        % produced_initial)
    run_ids = list(runs)
    for position, run_id in enumerate(run_ids):
        run_events = runs[run_id]
        starts = [e for e in run_events if e.get("event") == E_ATTEMPT]
        terminals = [e for e in run_events if e.get("event") in (E_PRODUCED, E_FAILED,
                                                                E_RECOGNIZED, E_RERENDERED)]
        if len(starts) > 1:
            findings.append("run %s starts more than once" % run_id)
        if len(terminals) > 1:
            findings.append("run %s carries %d terminals; every attempt has exactly one"
                            % (run_id, len(terminals)))
        if starts and not terminals and position != len(run_ids) - 1:
            findings.append("run %s is unsettled but is not the most recent run" % run_id)
    return findings


def _append_event(approval_id, event):
    path, record = load_ledger(approval_id)
    findings = verify_ledger(record, approval_id)
    if findings:
        _refuse("the attempt history at %s does not verify and is left byte-identical: %s"
                % (path, "; ".join(findings)))
    events = record["events"]
    chain = events[-1]["chain_sha256"] if events else _CHAIN_SEED
    event = dict(event)
    event["seq"] = len(events) + 1
    event["when"] = _now()
    event["chain_sha256"] = _chain_link(chain, event)
    events.append(event)
    _write_atomic(path, _dump_yaml(record))
    return event


class _ApprovalLock:
    """One exclusive lock per approval. Contention fails closed naming the holder; a dead run's
    lock is NEVER auto-released — a human reads the holder information and deletes the file."""

    def __init__(self, approval_id):
        self.path = ledger_path(approval_id) + LOCK_SUFFIX
        self.acquired = False

    def __enter__(self):
        Path(self.path).parent.mkdir(parents=True, exist_ok=True)
        try:
            handle = _locks.create_exclusive(self.path)
        except FileExistsError:
            holder = ""
            try:
                holder = Path(self.path).read_text(encoding="utf-8").strip()
            except OSError:
                pass
            _refuse("another run holds the approval lock (%s). If that run is dead, a human reads "
                    "the holder information and deletes the lock file; it is never auto-released."
                    % (holder or self.path))
        with os.fdopen(handle, "w", encoding="utf-8") as fh:
            fh.write("pid=%d\nstarted=%s\n" % (os.getpid(), _now()))
        self.acquired = True
        return self

    def __exit__(self, exc_type, exc, tb):
        if self.acquired:
            _locks.release(self.path)
        return False


# =====================================================================================================
# WORLD VERIFICATION — measured cheaply outside the lock, authoritatively under it
# =====================================================================================================
def _target_problems(target_root, input_root):
    """Everything wrong with one target root. The target is a PRIVATE draft home: never a public or
    course surface, never inside this repository or the input root, never link-backed."""
    problems = []
    text = str(target_root or "").strip()
    if not text:
        return ["the plan names no target root"]
    lowered = text.replace("\\", "/").lower()
    for token in UNSAFE_TARGET_TOKENS:
        if token in lowered.split("/") or ("/" + token + "/") in lowered or \
                lowered.endswith("/" + token):
            problems.append("the target root carries the publication-surface token %r; an "
                            "Assessment Draft home is private" % token)
    target = Path(text)
    if not target.is_absolute():
        problems.append("the target root must be an absolute path")
        return problems
    resolved = Path(os.path.abspath(target))
    repo = Path(os.path.abspath(ROOT))
    if resolved == repo or repo in resolved.parents:
        problems.append("the target root sits inside this repository")
    if input_root is not None:
        session = Path(os.path.abspath(input_root))
        if resolved == session or session in resolved.parents or resolved in session.parents:
            problems.append("the target root overlaps the session input root")
    probe = resolved
    while True:
        if art._is_link_like(probe):
            problems.append("the target lineage traverses a symlink or junction at %s" % probe)
            break
        for marker in PUBLIC_PROJECT_MARKERS:
            if (probe / marker).exists():
                problems.append("the target lineage carries the public-project marker %r at %s; "
                                "a draft never lands inside a course or publication tree"
                                % (marker, probe))
        if probe.parent == probe:
            break
        probe = probe.parent
    return problems


def approval_problems(approval, plan_path, resolved, digest):
    """Everything wrong with honoring THIS approval against THIS plan. Empty list = honorable."""
    problems = appr_check.validate_approval(approval)
    if problems:
        return problems
    if approval.get("revoked") is True:
        return ["the approval is revoked; a revoked decision authorizes nothing"]
    if approval.get("plan_ref") != plan_path.name:
        return ["the approval binds plan file %r, not %r; one approval, one plan artifact"
                % (approval.get("plan_ref"), plan_path.name)]
    if approval.get("plan_digest") != digest:
        return ["MATERIAL DRIFT: the resolved plan no longer matches the approved plan digest. "
                "A material change to the course, sources, assessment shape, coverage, "
                "expectations, response medium, target, or profile selections requires a revised "
                "plan and a FRESH approval; nothing was produced"]
    for field, value in (("course_title", resolved["course"]["title"]),
                         ("assessment_title", resolved["assessment"]["title"]),
                         ("assessment_family", resolved["assessment"]["family"]),
                         ("target_root", resolved["target_root"])):
        if approval.get(field) != value:
            return ["the approval records %s %r but the plan carries %r" % (field,
                                                                            approval.get(field),
                                                                            value)]
    summary_path = plan_path.parent / str(approval.get("summary_ref") or "")
    if not summary_path.is_file():
        return ["the bound summary %r is missing beside the plan" % approval.get("summary_ref")]
    actual = hashlib.sha256(summary_path.read_bytes()).hexdigest()
    if actual != approval.get("summary_sha256"):
        return ["the bound summary's bytes no longer match the approval; the summary the human "
                "read is the summary the approval covers"]
    return []


def _validate_source(source, resolved, anatomy_params, input_root, semantic=False):
    """Validate the structured assessment source against the approved plan and pinned anatomy.
    Returns (normalized_document, figure_blocks)."""
    if not isinstance(source, dict):
        _refuse("the assessment source is not a mapping")
    extra = sorted(set(source) - {"schema_type", "source_id", "plan_ref", "plan_digest",
                                  "figures_root", "document"})
    if extra:
        _refuse("the assessment source carries unknown field(s) %s; the source grammar is closed"
                % extra)
    if source.get("schema_type") != SOURCE_SCHEMA:
        _refuse("the assessment source schema_type %r is not %s" % (source.get("schema_type"),
                                                                    SOURCE_SCHEMA))
    for field in ("source_id", "plan_ref", "plan_digest", "document"):
        if not source.get(field):
            _refuse("the assessment source is missing %s" % field)
    if source.get("plan_digest") != plan_digest(resolved):
        _refuse("MATERIAL DRIFT: the assessment source binds a different plan digest; the source "
                "is written against exactly one approved plan")
    document = source["document"]
    # the source is judged against the anatomy the RESOLVED plan actually produces, so a response
    # space authored under a separate-paper plan refuses here rather than at compose time
    anatomy_params = adc.effective_anatomy(anatomy_params, resolved.get("response"))
    item_count = adc.validate_document(document, anatomy_params, semantic=semantic)
    expected = resolved["expectations"]["item_count"]
    if item_count != expected:
        _refuse("the approved plan expects %d question(s) but the source carries %d; revise the "
                "source to match, or re-plan and re-approve the changed expectation"
                % (expected, item_count))
    figures = []
    for section in document.get("sections") or []:
        for item in section.get("items") or []:
            blocks = list(item.get("intro") or [])
            for part in item.get("parts") or []:
                blocks.extend(part.get("blocks") or [])
            for block in blocks:
                if isinstance(block, dict) and block.get("kind") == "figure":
                    figures.append(block)
    figures_root = str(source.get("figures_root") or "figures")
    payload_bytes = {}
    for block in figures:
        rel = os.path.join(figures_root, os.path.basename(str(block["source"]))) \
            if os.sep in str(block["source"]) or "/" in str(block["source"]) else None
        # the declared source path is resolved UNDER the input root; traversal, absolute paths,
        # drive letters, and symlinks all refuse inside _resolve_under
        asset = _safe_input_path(input_root, block["source"], "figure asset")
        data = adc.validate_figure_asset(asset, block["format"], block["sha256"],
                                         "figure %s" % block["source"])
        payload_bytes[block["sha256"]] = data
    if vis.active(resolved):
        stimuli = resolved.get(vis.STIMULI_KEY) or []
        found = vis.content_reconciliation_problems(document, stimuli)
        found += vis.relationship_problems(stimuli,
                                           _bound_source_digests(resolved, input_root))
        if found:
            _refuse("the visual-stimulus plan does not reconcile with this content: %s"
                    % "; ".join(found))
    else:
        found = vis.legacy_content_problems(document)
        if found:
            _refuse("; ".join(found))
    return document, figures, payload_bytes


def _verify_world(plan_rel, approval_rel, source_rel, input_root,
                  synthetic_visual_authority=None, tex_toolchain_root=None, prior_root=None,
                  synthetic_existing_source_authority=None):
    """The complete approved input world, measured from fresh reads. Called cheaply outside the
    lock to fail fast, then AGAIN under the lock — only the locked measurement is trusted."""
    input_root = Path(input_root)
    if art._is_link_like(input_root):
        _refuse("the input root is a symlink or junction; refusing to operate through links")
    if not input_root.is_dir():
        _refuse("the input root %s is not an existing directory" % input_root)
    plan_path = _resolve_under(input_root, plan_rel, "the resolved plan", must_exist=True)
    on_disk = _load_yaml(plan_path, "the resolved plan")
    problems = plan_check.validate_plan(on_disk)
    if problems:
        _refuse("the resolved plan does not validate: %s" % "; ".join(problems))
    reresolved, anatomy, style = resolve_plan(
        on_disk, synthetic_visual_authority=synthetic_visual_authority,
        synthetic_existing_source_authority=synthetic_existing_source_authority)
    digest = plan_digest(on_disk)
    if plan_digest(reresolved) != digest:
        _refuse("MATERIAL DRIFT: re-resolving the plan against the current records no longer "
                "reproduces the approved plan; a revised plan and fresh approval are required")
    if on_disk.get("unresolved_blockers"):
        _refuse("the approved plan carries unresolved blockers; nothing is produced past a blocker")
    # every byte-bound source re-derived from disk. _verify_world runs cheaply outside the lock and
    # AGAIN under it, so this measurement lands before any target, ledger, staging, or recovery
    # write — a source that drifted since approval refuses rather than being produced against.
    source_observations = verify_public_sources(on_disk, input_root)
    match = _RESOLVED_NAME_RX.search(plan_path.name)
    if not match or match.group(1) != digest[:12]:
        _refuse("the plan file %s does not carry its own digest scope; production runs only from "
                "the artifact the plan step emitted" % plan_path.name)

    approval_path = _resolve_under(input_root, approval_rel, "the approval", must_exist=True)
    if approval_path.parent != plan_path.parent:
        _refuse("the approval must sit beside the plan it approves")
    approval = _load_yaml(approval_path, "the approval")
    problems = approval_problems(approval, plan_path, on_disk, digest)
    if problems:
        _refuse("the approval cannot be honored: %s" % "; ".join(problems))
    expected_summary = "approval_summary.%s.md" % digest[:12]
    if approval.get("summary_ref") != expected_summary:
        _refuse("the approval binds summary %r but this plan's digest-scoped summary is %r; an "
                "approval is never honored against the summary of a DIFFERENT plan"
                % (approval.get("summary_ref"), expected_summary))

    source_path = _resolve_under(input_root, source_rel, "the assessment source",
                                     must_exist=True)
    source = _load_yaml(source_path, "the assessment source")
    if source.get("plan_ref") != plan_path.name:
        _refuse("the assessment source binds plan file %r, not %r" % (source.get("plan_ref"),
                                                                      plan_path.name))
    # the RESOLVED appearance decides whether the successor source grammar is in force, so a
    # successor-only field is refused under a legacy profile instead of being ignored
    semantic = adc.semantic_renderer(style.get("record") if isinstance(style, dict) else None)
    document, figure_blocks, figure_payloads = _validate_source(
        source, on_disk, anatomy["params"], input_root, semantic=semantic is not None)
    problems = _target_problems(on_disk["target_root"], input_root)
    if problems:
        _refuse("the target root cannot be used: %s" % "; ".join(problems))
    # the existing-source successor: grant, prior root, lineage, plan material, and the canonical
    # source diff — measured here, cheaply outside the lock and again under it
    origin = None
    if on_disk.get("content_origin") is not None:
        origin = _verify_content_origin(on_disk, input_root, prior_root, new_source=source)
    return {
        "content_origin": origin, "prior_root": prior_root,
        "plan_path": plan_path, "plan": on_disk, "plan_digest": digest,
        "approval_path": approval_path, "approval": approval,
        "source_path": source_path, "source": source, "document": document,
        "figure_blocks": figure_blocks, "figure_payloads": figure_payloads,
        "anatomy": anatomy, "style": style,
        "target": Path(os.path.abspath(str(on_disk["target_root"]))),
        "input_root": input_root,
        "synthetic_visual_authority": synthetic_visual_authority,
        "synthetic_existing_source_authority": synthetic_existing_source_authority,
        # supplied per run and recorded as observation; never part of plan identity
        "tex_toolchain_root": tex_toolchain_root,
        "forbidden_names": (approval.get("approved_by"), approval.get("recorded_by")),
        "source_observations": source_observations,
        "authority_source": {"input_root": str(input_root),
                             "approval_ref": approval_path.name,
                             "plan_ref": plan_path.name,
                             "summary_ref": approval.get("summary_ref")},
    }


# =====================================================================================================
# STAGING — the complete draft tree, built and validated before one atomic promotion
# =====================================================================================================
def _staging_path(target):
    return target.parent / (".%s%s" % (target.name, STAGING_SUFFIX))


def _previous_path(target):
    return target.parent / (".%s%s" % (target.name, PREVIOUS_SUFFIX))


def _tree_has_links(root):
    for base, dirs, files in os.walk(root):
        for name in dirs + files:
            if art._is_link_like(Path(base) / name):
                return str(Path(base) / name)
    return None


def _remove_owned_tree(path):
    link = _tree_has_links(path)
    if link:
        _refuse("refusing to remove %s: it contains the link-backed entry %s; nothing symlinked "
                "is ever followed or removed" % (path, link))
    def _force(func, target, _exc):
        os.chmod(target, 0o700)
        func(target)
    shutil.rmtree(path, onerror=_force)


# =====================================================================================================
# THE GOVERNED-DIRECTORY MOVE SEAM — one bounded Windows/Drive ReadOnly repair, nothing broader
# =====================================================================================================
# Moved verbatim to scripts/_gch/assessment_draft/tree_move.py (re-exported at the top of this file).


def _move_governed_tree(source, destination, what):
    """Move ONE already-corroborated governed draft tree between its sibling transaction positions
    (the standing target and its displaced-previous slot) with a bounded ReadOnly repair.

    The Google Drive mirror stamps the Windows ReadOnly attribute onto directories it syncs, and
    on such a root the same atomic os.replace that succeeds everywhere else fails with
    PermissionError / WinError 5 (observed on the first real revision, 2026-08-14). The repair is
    deliberately NARROW: the source is link-swept and refused BEFORE any attribute is touched; an
    existing destination refuses before anything moves (nothing foreign is deleted or
    overwritten); only the SOURCE ROOT's ReadOnly bit is ever cleared — no child, no recursion,
    no shell; the identical atomic rename is retried exactly once; a retry that still fails
    restores the original attribute in place and refuses by name; and a permission failure on a
    root that does NOT carry the attribute — an open handle, an ACL, an indexer — is refused
    untouched, never reinterpreted as the ReadOnly defect.

    Returns move evidence for the caller to settle the tree's final attribute disposition:
    {"readonly_was_set": bool, "readonly_cleared": bool}."""
    source, destination = Path(source), Path(destination)
    if source.parent != destination.parent:
        _refuse("%s: refusing to move %s to %s; a governed tree moves only between sibling "
                "transaction positions under its own parent" % (what, source, destination))
    if art._is_link_like(source):
        _refuse("%s: the source %s is link-backed; nothing link-backed is attribute-changed, "
                "moved, or removed" % (what, source))
    link = _tree_has_links(source)
    if link:
        _refuse("%s: the source %s contains the link-backed entry %s; nothing link-backed is "
                "attribute-changed, moved, or removed" % (what, source, link))
    if destination.exists() or art._is_link_like(destination):
        _refuse("%s: the destination %s already exists; nothing foreign is deleted or "
                "overwritten, and a human inspects it" % (what, destination))
    evidence = {"readonly_was_set": _root_readonly(source), "readonly_cleared": False}
    try:
        os.replace(source, destination)
        return evidence
    except PermissionError as exc:
        first_error = exc
    if not evidence["readonly_was_set"]:
        _refuse("%s: moving %s to %s failed with a permission error (%s) and the source root "
                "does NOT carry the Windows ReadOnly attribute; this is not the known Drive "
                "attribute defect, so no attribute is changed, nothing is retried, and the tree "
                "stays exactly where it is" % (what, source, destination, first_error))
    # the observed Drive-mirror defect: clear ONLY the source root's attribute, retry the same
    # atomic rename exactly once
    _set_root_readonly(source, False, what)
    evidence["readonly_cleared"] = True
    try:
        os.replace(source, destination)
        return evidence
    except OSError as retry_error:
        restore_failure = None
        try:
            # only the owner-write bit changes (see _set_root_readonly)
            os.chmod(source, os.stat(source).st_mode & ~stat.S_IWRITE)
        except OSError as restore_exc:
            restore_failure = str(restore_exc)
        if restore_failure is None and not _root_readonly(source):
            restore_failure = "the attribute change did not take"
        if restore_failure is not None:
            _refuse("%s: moving %s to %s failed (%s), failed again after clearing the root's "
                    "ReadOnly attribute (%s), AND the original attribute could not be restored "
                    "(%s); the tree remains at %s with its ReadOnly attribute CLEARED — STOP AND "
                    "FLAG, a human restores the attribute"
                    % (what, source, destination, first_error, retry_error, restore_failure,
                       source))
        _refuse("%s: moving %s to %s failed (%s) and was retried once after clearing the root's "
                "ReadOnly attribute, and the retry also failed (%s); the attribute was restored "
                "and the tree remains at %s" % (what, source, destination, first_error,
                                                retry_error, source))


# Moved verbatim to scripts/_gch/assessment_draft/tree_move.py (re-exported at the top of this file).


def _layout_evidence_record(world, result, expected):
    return {
        "schema_type": EVIDENCE_SCHEMA,
        "pdf_ref": PREVIEW_NAME,
        "pdf_sha256": result["pdf_sha256"],
        "pdf_reproducible": _observed_reproducibility(result),
        "n_pages": result["n_pages"],
        "margin_in": float(world["style"]["params"]["margin_in"]),
        "expected_marks": list(expected),
        "marks": {mark: dict(info) for mark, info in sorted(result["marks"].items())},
        "log_warnings": result["log_warnings"],
        "rendered_text_screening": "clean",
    }


# Moved verbatim to scripts/_gch/assessment_draft/tree_move.py (re-exported at the top of this file).


def _receipt_record(world, result, item_count, mode, revision_seq, revision_of, figure_inventory,
                    governed, toolchain, check_rows, target, *, semantic_evidence=None):
    record = {
        "schema_type": RECEIPT_SCHEMA,
        "kernel_version": KERNEL_VERSION,
        "runbook": RUNBOOK_REF,
        "approval_id": world["approval"]["approval_id"],
        "plan_digest": world["plan_digest"],
        "course_title": world["plan"]["course"]["title"],
        "assessment_title": world["plan"]["assessment"]["title"],
        "assessment_family": world["plan"]["assessment"]["family"],
        "target_root": str(target),
        "produced_on": _now(),
        "mode": mode,
        "revision_seq": revision_seq,
        "revision_of": revision_of,
        "item_count": item_count,
        "n_pages": result["n_pages"],
        "preview_ref": PREVIEW_NAME,
        "pdf_sha256": result["pdf_sha256"],
        "pdf_reproducible": _observed_reproducibility(result),
        # honest: anything this run allocated and could NOT prove-and-remove is named, never hidden
        "scratch_residue": list(result.get("scratch_residue") or []),
        "tex_sha256": hashlib.sha256(result["tex"].encode("utf-8")).hexdigest(),
        "governed_digest": governed,
        "figures": [dict(entry) for entry in figure_inventory],
        "document_structure": dict(world["plan"]["document_structure"]),
        "pdf_appearance": dict(world["plan"]["pdf_appearance"]),
        "source_observations": [dict(o) for o in world.get("source_observations") or []],
        "toolchain": toolchain,
        "checks": check_rows,
        "authority_source": dict(world["authority_source"]),
        "provenance_label": PROVENANCE_LABEL,
        "limitations": list(KERNEL_LIMITATIONS),
    }
    origin = world.get("content_origin")
    if origin is not None:
        # the existing-source successor: the honest label, the closed lineage echo, the immutable
        # grant binding (linkage evidence, never authority), and the run-local observation
        block = world["plan"]["content_origin"]
        record["provenance_label"] = EXISTING_SOURCE_PROVENANCE_LABEL
        record["limitations"] = [KERNEL_LIMITATIONS[0], EXISTING_SOURCE_LIMITATION] + \
            list(KERNEL_LIMITATIONS[2:])
        record["content_origin"] = dict(block)
        record["access_grant"] = {
            "ref": block["access_grant_ref"], "sha256": block["access_grant_sha256"],
            "grant_id": origin["grant"].get("grant_id"),
            "granted_by": origin["grant"].get("granted_by"),
            "granted_on": origin["grant"].get("granted_on"),
            "frozen_ref": ACCESS_GRANT_COPY_REL,
            "frozen_sha256": hashlib.sha256(origin["grant_bytes"]).hexdigest(),
            "note": "linkage evidence of the grant this production honored, never authority; the "
                    "live external grant is re-read and re-validated before every governed "
                    "operation that depends on it (planning, production, revision, recovery, and "
                    "rerender); recording an approval does not re-read it",
        }
        record["prior_root_observation"] = {
            "note": "observation about THIS run only; the absolute prior root is never plan identity",
            "observed_root": origin["prior_root"],
            "private_root_fingerprint": origin["fingerprint"],
            "records_verified": [dict(entry) for entry in origin["records_verified"]],
            "permitted_changes_observed": list(origin.get("changes_observed") or []),
        }
    if semantic_evidence is not None:
        # bound BY REFERENCE AND DIGEST: the receipt names the record and pins its bytes,
        # so a semantic evidence file edited after production no longer reconciles
        record["semantic_pdf_evidence"] = {
            "ref": SEMANTIC_EVIDENCE_REL.replace("\\", "/"),
            "schema_type": SEMANTIC_EVIDENCE_SCHEMA,
            # Binds the IMMUTABLE portion, not the whole file. The excluded run_local block is
            # exactly what a legitimate relocation of a byte-identical toolchain changes.
            "immutable_sha256": adc.semantic_immutable_digest(semantic_evidence),
            "pdf_sha256": semantic_evidence["pdf_sha256"],
            "renderer": semantic_evidence["renderer"],
            "toolchain_identity": semantic_evidence["toolchain_identity"],
            # The PRODUCTION truth, carried inside the immutable receipt so it stays recoverable
            # after a governed rerender legitimately replaces the standing record. The receipt is
            # never rewritten, so this remains what was true at production, at root A.
            "production_immutable": adc.semantic_immutable_payload(semantic_evidence),
            "production_run_local": dict(semantic_evidence["run_local"]),
            "claim_ceiling": "mechanical PDF structure only; no PDF/UA conformance, no "
                             "accessibility certification, no Ally result, and no "
                             "assistive-technology or human accessibility judgement",
        }
    if vis.active(world["plan"]):
        record["visual_stimulus_review"] = {
            "stimuli": [str(s.get("stimulus_id"))
                        for s in world["plan"].get(vis.STIMULI_KEY) or []],
            "limits": vis.pending_review_statement(),
            "note": "each limit needs a person reading the rendered page; nothing on "
                    "this path reports one as passed",
        }
    return record


# Moved verbatim to scripts/_gch/assessment_draft/tree_move.py (re-exported at the top of this file).


def _stage_draft(world, target, mode, revision_seq, revision_of, *, archive_from=None,
                 recover_governed=None, composed=None):
    """Build the COMPLETE draft tree in owned same-volume staging, validate it there, and return
    the staging path + receipt. Nothing touches the target until the one atomic promotion.

    `recover_governed` (a recovery only) is the governed digest the recorded production carries,
    so a draft produced before CURR-HARNESS-V1-AUDIT-FIX-001, or before the straight quotes were
    paired (CURR-HARNESS-V1-FINAL-POLISH-001), is rebuilt with the composition it was produced with
    (_composition_to_stage). `composed` is that chosen composition, passed only by this function's
    own re-entry inside the earlier scope."""
    staging = _staging_path(target)
    if staging.exists():
        _refuse("staging %s already exists after settlement; a human inspects it" % staging)
    if composed is None:
        composed, earlier = _composition_to_stage(world, recover_governed)
        if earlier:
            # an earlier composition reproduced the recorded draft: it is rendered, screened,
            # recorded and checked inside the scope that composed it
            with adc.earlier_composition(earlier):
                return _stage_draft(world, target, mode, revision_seq, revision_of,
                                    archive_from=archive_from, composed=composed)
    normalized, expected, tex, figure_inventory, payloads = composed
    semantic = _semantic_of(world)
    if semantic is None:
        toolchain = adc.toolchain_record(world["style"]["params"])
        semantic_engine = None
    else:
        # every bound digest is checked BEFORE a compile is attempted; there is no PATH fallback
        bound = adc.resolve_semantic_toolchain(semantic, world.get("tex_toolchain_root"))
        semantic_engine = bound["engine_path"]
        toolchain = adc.semantic_toolchain_record(world["style"]["params"], semantic, bound)
    result = _render_and_screen(world, tex, expected, payloads, semantic_engine=semantic_engine,
                                normalized=normalized)
    item_count = world["plan"]["expectations"]["item_count"]

    staging.mkdir(parents=True)
    state_dir = staging / STATE_DIRNAME
    state_dir.mkdir(parents=True)
    _write_atomic(staging / STAGING_MARKER_REL, _dump_yaml({
        "schema_type": STAGING_MARKER_SCHEMA, "approval_id": world["approval"]["approval_id"],
        "plan_digest": world["plan_digest"], "pid": os.getpid(), "started": _now(),
        "meaning": "an owned Assessment Draft staging tree; reclaimable only by its own approval"}))
    (staging / PREVIEW_NAME).write_bytes(result["pdf_bytes"])
    _write_atomic(staging / PLAN_COPY_REL, _dump_yaml(world["plan"]))
    _write_atomic(staging / APPROVAL_COPY_REL, _dump_yaml(world["approval"]))
    _write_atomic(staging / SOURCE_COPY_REL, _dump_yaml(world["source"]))
    if world.get("content_origin") is not None:
        # the human grant is frozen BYTE-PRESERVED beside the frozen approval: evidence of what was
        # honored, never authority — the live external grant is what every governed operation that
        # depends on it (production, revision, recovery, rerender) re-reads and revalidates
        _write_atomic(staging / ACCESS_GRANT_COPY_REL, world["content_origin"]["grant_bytes"],
                      binary=True)
    _write_atomic(staging / TEX_REL, tex)
    for name, payload in payloads.items():
        figure_path = staging / STATE_DIRNAME / name
        figure_path.parent.mkdir(parents=True, exist_ok=True)
        figure_path.write_bytes(payload)
    evidence = _layout_evidence_record(world, result, expected)
    _write_atomic(staging / EVIDENCE_REL, _dump_yaml(evidence))
    semantic_evidence = None
    if semantic is not None:
        semantic_evidence = _semantic_evidence_record(world, result, semantic, toolchain)
        _write_atomic(staging / SEMANTIC_EVIDENCE_REL, _dump_yaml(semantic_evidence))
    if archive_from is not None:
        old_receipts = archive_from / RECEIPTS_DIRNAME
        if old_receipts.is_dir():
            shutil.copytree(old_receipts, staging / RECEIPTS_DIRNAME)
        displaced = archive_from / RECEIPT_REL
        if displaced.is_file():
            digest = file_digest(displaced)
            lineage = staging / RECEIPTS_DIRNAME
            lineage.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(displaced, lineage / ("receipt-%03d-%s.yml"
                                                  % (revision_seq - 1, digest[:12])))
    governed = _governed_digest(staging)
    check_rows = [
        {"check": "check:assessment_draft_plan_structure", "errors": [],
         "status": "passed_automated"},
        {"check": "check:assessment_draft_approval_structure", "errors": [],
         "status": "passed_automated"},
        {"check": "check:assessment_draft_package", "errors": [], "status": "passed_automated"},
    ]
    findings, _ledger = acct.reconcile(DECLARED_CHECKS, check_rows)
    if findings:
        _refuse("check accounting does not close: %s" % "; ".join(findings))
    receipt = _receipt_record(world, result, item_count, mode, revision_seq, revision_of,
                              figure_inventory, governed, toolchain, check_rows, target,
                              semantic_evidence=semantic_evidence)
    _write_atomic(staging / RECEIPT_REL, _dump_yaml(receipt))
    _write_atomic(staging / REPORT_REL, _run_report(world, receipt, result))
    problems = package_check.validate_path(
        staging, expected_target=str(target),
        synthetic_visual_authority=world.get("synthetic_visual_authority"),
        synthetic_existing_source_authority=world.get("synthetic_existing_source_authority"))
    if problems:
        _refuse("the staged draft does not validate and is not promoted: %s"
                % "; ".join(problems))
    return staging, receipt, result


# =====================================================================================================
# SETTLEMENT — explain what is on disk from disk alone; decide nothing
# =====================================================================================================
def _read_marker(tree):
    marker_path = tree / STAGING_MARKER_REL
    if not marker_path.is_file():
        return None
    try:
        marker = yaml.safe_load(marker_path.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError):
        return None
    return marker if isinstance(marker, dict) else None


def _reclaim_staging(world, target):
    staging = _staging_path(target)
    if not staging.exists():
        return
    if art._is_link_like(staging):
        _refuse("staging path %s is link-backed; nothing is removed and a human inspects it"
                % staging)
    link = _tree_has_links(staging)
    if link:
        _refuse("staging %s contains the link-backed entry %s; nothing is removed" % (staging, link))
    marker = _read_marker(staging)
    if not marker or marker.get("schema_type") != STAGING_MARKER_SCHEMA or \
            marker.get("approval_id") != world["approval"]["approval_id"]:
        _refuse("staging %s carries no ownership marker for this approval; it is somebody's work — "
                "nothing is deleted, and a human inspects it" % staging)
    _remove_owned_tree(staging)


def _last_produced_event(events):
    produced = [e for e in events if isinstance(e, dict) and e.get("event") == E_PRODUCED]
    return produced[-1] if produced else None


def _receipt_matches_ledger(tree, events):
    """The tree's receipt corroborated against the recorded history: bytes hash to the receipt the
    last produced event recorded. An edited receipt earns no trust."""
    receipt_path = tree / RECEIPT_REL
    if not receipt_path.is_file():
        return None, "the tree carries no receipt"
    last = _last_produced_event(events)
    if last is None:
        return None, "the history records no production"
    actual = file_digest(receipt_path)
    if actual != last.get("receipt_sha256"):
        return None, ("the receipt's bytes do not hash to the receipt the recorded history "
                      "produced; an edited receipt re-points nothing")
    receipt = _load_yaml(receipt_path, "the production receipt")
    return receipt, None


def _superseded_lineage_problems(world, target, previous, receipt, events):
    """Everything that stops the displaced tree from being THE exact superseded tree of the
    target's completed revision. Empty list = that one lineage, and nothing else, may be removed.

    Corrective 008: a corroborated target authorizes NOTHING about a sibling directory. The old
    rule deleted whatever stood at the displaced-previous path once the target corroborated,
    which would have destroyed a foreign tree that merely carried the reserved name. Removal now
    requires the whole recorded lineage: the target's receipt and the latest produced event agree
    on the superseded receipt's digest (revision_of), the displaced tree is link-free, its receipt
    hashes to EXACTLY that digest, that digest is a receipt an EARLIER produced event of this
    same approval actually recorded, and the displaced receipt names this approval, plan, and
    target root. Anything else is STOP AND FLAG with both trees byte-identical — no chmod, no
    move, no removal."""
    problems = []
    last = _last_produced_event(events)
    revision_of = (last or {}).get("revision_of")
    if last is None or not re.fullmatch(r"[0-9a-f]{64}", str(revision_of or "")):
        problems.append("the latest produced event records no superseded-receipt digest "
                        "(revision_of), so no displaced tree is a completed revision's leftover")
        return problems
    if receipt.get("revision_of") != revision_of:
        problems.append("the target receipt and the latest produced event disagree on "
                        "revision_of, so the revision this leftover would belong to is not "
                        "coherently recorded")
    if art._is_link_like(previous):
        problems.append("the displaced tree is link-backed")
    else:
        link = _tree_has_links(previous)
        if link:
            problems.append("the displaced tree contains the link-backed entry %s" % link)
    displaced_receipt_path = previous / RECEIPT_REL
    if not displaced_receipt_path.is_file():
        problems.append("the displaced tree carries no receipt, so its lineage cannot be "
                        "established")
        return problems
    actual = file_digest(displaced_receipt_path)
    if actual != revision_of:
        problems.append("the displaced tree's receipt does not hash to the superseded receipt "
                        "the recorded revision displaced; an edited or foreign receipt earns no "
                        "removal")
        return problems
    earlier_produced = [e for e in events
                        if isinstance(e, dict) and e.get("event") == E_PRODUCED and e is not last]
    if not any(e.get("receipt_sha256") == revision_of for e in earlier_produced):
        problems.append("no earlier produced event of this approval ever recorded the displaced "
                        "receipt's digest, so the tree is not recorded history")
    displaced_receipt = _load_yaml(displaced_receipt_path, "the displaced tree's receipt")
    if displaced_receipt.get("approval_id") != world["approval"]["approval_id"]:
        problems.append("the displaced receipt names a different approval")
    if displaced_receipt.get("plan_digest") != world["plan_digest"]:
        problems.append("the displaced receipt names a different plan")
    if Path(str(displaced_receipt.get("target_root") or "")) != target:
        problems.append("the displaced receipt names a different target root")
    return problems


def _restore_displaced_previous(world, target, events):
    previous = _previous_path(target)
    if not previous.exists():
        return
    if target.exists():
        receipt, problem = _receipt_matches_ledger(target, events)
        if receipt is None:
            _refuse("both a target and a displaced tree exist and the target does not "
                    "corroborate against the history; STOP AND FLAG — nothing is moved or "
                    "removed, a human inspects %s and %s" % (target, previous))
        lineage_problems = _superseded_lineage_problems(world, target, previous, receipt, events)
        if lineage_problems:
            _refuse("a tree stands at the displaced-previous position beside a corroborated "
                    "target, and it is NOT the recorded revision's exact superseded tree (%s); "
                    "STOP AND FLAG — nothing is attribute-changed, moved, or removed, and a "
                    "human inspects %s and %s" % ("; ".join(lineage_problems), target, previous))
        _remove_owned_tree(previous)
        return
    receipt, problem = _receipt_matches_ledger(previous, events)
    if receipt is None:
        _refuse("the displaced tree %s does not corroborate against the history (%s); STOP AND "
                "FLAG — nothing is moved or removed" % (previous, problem))
    # the same governed move the displacement performed, run in reverse: link-swept, ReadOnly-
    # aware, and foreign-destination-refusing. A displaced tree the Drive mirror re-stamped
    # ReadOnly restores without manual intervention, and the disposition it was found with is
    # put back once it stands at the target again.
    restore_move = _move_governed_tree(previous, target, "the interrupted-revision restoration")
    if restore_move["readonly_was_set"] and not _root_readonly(target):
        _set_root_readonly(target, True, "the interrupted-revision restoration")


def _settle_dangling(world, target):
    """After a hard interruption: record what already happened, decide nothing.

    ORDER MATTERS (atomic-write corrective 011): the unsettled run's terminal is classified and
    recorded BEFORE the displaced-tree pass, because a completed revision whose terminal append
    was denied leaves the NEW tree at the target and the superseded tree beside it — the target
    corroborates against the recorded history only once its deferred terminal exists, and only
    then may the superseded-lineage rule judge the displaced sibling."""
    path, ledger = load_ledger(world["approval"]["approval_id"])
    findings = verify_ledger(ledger, world["approval"]["approval_id"])
    if findings:
        _refuse("the attempt history does not verify and is left byte-identical: %s"
                % "; ".join(findings))
    events = ledger["events"]
    if events:
        last_run = events[-1].get("run_id")
        run_events = [e for e in events if e.get("run_id") == last_run]
        has_terminal = any(e.get("event") in (E_PRODUCED, E_FAILED, E_RECOGNIZED, E_RERENDERED)
                           for e in run_events)
        if not has_terminal:
            _settle_unfinished_run(world, target, events, last_run,
                                   run_events[0].get("mode"))
            path, ledger = load_ledger(world["approval"]["approval_id"])
            events = ledger["events"]
    _restore_displaced_previous(world, target, events)


def _settle_unfinished_run(world, target, events, last_run, mode):
    """Classify ONE unsettled run from disk evidence alone and record its truthful terminal."""
    if mode == MODE_RERENDER:
        _recover_render_transaction(world, target, events, settling_run=last_run)
        return
    if target.exists():
        receipt_path = target / RECEIPT_REL
        last = _last_produced_event(events)
        if receipt_path.is_file():
            actual = file_digest(receipt_path)
            if last is not None and actual == last.get("receipt_sha256"):
                # the interrupted attempt promoted nothing; the standing tree is the PRIOR one
                _append_event(world["approval"]["approval_id"],
                              {"event": E_FAILED, "run_id": last_run, "mode": mode,
                               "meaning": "settled after interruption: the prior tree stands "
                                          "unchanged and this attempt promoted nothing"})
                return
            receipt = _load_yaml(receipt_path, "the candidate receipt")
            if receipt.get("approval_id") == world["approval"]["approval_id"] and \
                    receipt.get("plan_digest") == world["plan_digest"] and \
                    receipt.get("governed_digest") == _governed_digest(target):
                _append_event(world["approval"]["approval_id"],
                              {"event": E_PRODUCED, "run_id": last_run, "mode": mode,
                               "receipt_sha256": actual,
                               "pdf_sha256": receipt.get("pdf_sha256"),
                               "pdf_reproducible": receipt.get("pdf_reproducible"),
                               "governed_digest": receipt.get("governed_digest"),
                               "revision_seq": receipt.get("revision_seq"),
                               "revision_of": receipt.get("revision_of"),
                               "meaning": "terminal settlement: the promotion completed but the "
                                          "terminal was never recorded; recorded now, decided "
                                          "nothing"})
                return
        _refuse("a tree stands at %s but does not corroborate against this approval's history; "
                "STOP AND FLAG — nothing is deleted, a human inspects it" % target)
    _append_event(world["approval"]["approval_id"],
                  {"event": E_FAILED, "run_id": last_run, "mode": mode,
                   "meaning": "settled after interruption: no tree was promoted"})


def _semantic_terminal_fields(target):
    """`{"semantic_evidence_sha256": <digest>}` for a semantic package, or `{}` for a legacy one.

    Returning an EMPTY MAPPING for the legacy path matters: writing the key with a null value
    would change the recorded shape of every historical event, and legacy histories keep exactly
    the shape they have always had."""
    digest = _semantic_evidence_digest(target)
    return {"semantic_evidence_sha256": digest} if digest is not None else {}


def _semantic_evidence_digest(target):
    """The standing semantic evidence digest for one tree, or None on a legacy package.

    Producing terminals bind this so a later governed operation can tell whether the record now
    on disk is the one the lifecycle actually installed. A legacy package has no such file and
    binds nothing, which is exactly its historical shape."""
    path = Path(target) / SEMANTIC_EVIDENCE_REL
    return file_digest(path) if path.is_file() else None


def _latest_semantic_binding(events):
    """The semantic-evidence digest the most recent applicable terminal bound, or None.

    A rerender terminal supersedes the production terminal, because a governed rerender
    legitimately replaces the standing record."""
    for event in reversed(list(events or [])):
        if not isinstance(event, dict):
            continue
        if event.get("event") in (E_PRODUCED, E_RERENDERED):
            return event.get("semantic_evidence_sha256")
    return None


def _verify_semantic_binding(target, events, what):
    """Refuse when the standing semantic evidence is not what the latest terminal bound.

    THE BOUNDARY, STATED PLAINLY: the standalone package checker cannot authenticate this ledger
    — it lives outside the draft tree — so the checker never claims to. The GOVERNED caller,
    which already holds the approval lock and has just verified the hash-chained ledger, is the
    one that performs this comparison. That is where the tamper detection actually is."""
    bound = _latest_semantic_binding(events)
    if bound is None:
        return
    standing = _semantic_evidence_digest(target)
    if standing is None:
        _refuse("%s: this history binds semantic evidence but none stands in the draft tree; a "
                "removed record is refused, never rebuilt on a guess" % what)
    if standing != bound:
        _refuse("%s: the standing semantic evidence (%s) is not the record the latest governed "
                "terminal bound (%s); a run-local record edited outside the lifecycle refuses"
                % (what, standing[:16], str(bound)[:16]))


def _recover_render_transaction(world, target, events, settling_run=None):
    marker_path = target / RENDER_TX_REL
    if not marker_path.is_file():
        if settling_run:
            _append_event(world["approval"]["approval_id"],
                          {"event": E_FAILED, "run_id": settling_run, "mode": MODE_RERENDER,
                           "meaning": "settled after interruption: no preview swap had begun"})
        return
    marker = _load_yaml(marker_path, "the render transaction marker")
    if marker.get("schema_type") != RENDER_TX_SCHEMA:
        _refuse("the render transaction marker is malformed; STOP AND FLAG")
    preview = target / PREVIEW_NAME
    previous = target / PREVIOUS_PREVIEW_REL
    staged = target / STAGED_PREVIEW_REL
    staged_evidence = target / STAGED_EVIDENCE_REL
    run_id = settling_run or marker.get("run_id")
    approval_id = world["approval"]["approval_id"]

    def _sha(path):
        return hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else None

    def _needs_terminal():
        return run_id and not any(e.get("run_id") == run_id and
                                  e.get("event") in (E_RERENDERED, E_FAILED)
                                  for e in events)

    # A SEMANTIC transaction promotes three artifacts, and the marker says so. Recovery finishes
    # whatever the interruption left half-done, and the terminal is appended only once every
    # current artifact agrees — so the marker is never removed over an inconsistent package.
    semantic_tx = bool(marker.get("semantic"))
    staged_semantic = target / STAGED_SEMANTIC_EVIDENCE_REL
    semantic_evidence = target / SEMANTIC_EVIDENCE_REL
    if semantic_tx and not marker.get("staged_semantic_sha256"):
        _refuse("the render transaction marker declares a semantic swap but records no staged "
                "semantic evidence digest; STOP AND FLAG — nothing was removed")

    def _finish_semantic():
        """Promote the staged semantic evidence if the interruption landed before it, then prove
        the standing record is the one this transaction meant to install."""
        if not semantic_tx:
            return None
        if staged_semantic.is_file():
            os.replace(staged_semantic, semantic_evidence)
        if not semantic_evidence.is_file():
            _refuse("the semantic package is incomplete: the transaction promoted a preview but "
                    "no semantic evidence stands; STOP AND FLAG — nothing was removed")
        standing = file_digest(semantic_evidence)
        if standing != marker.get("staged_semantic_sha256"):
            _refuse("the standing semantic evidence (%s) is not the record this transaction "
                    "staged (%s); STOP AND FLAG — the package is inconsistent and nothing was "
                    "removed" % (standing[:16], str(marker.get("staged_semantic_sha256"))[:16]))
        return standing

    if _sha(preview) == marker.get("staged_pdf_sha256"):
        # promotion completed; finish any artifact the interruption left behind, then settle
        if (target / STAGED_EVIDENCE_REL).is_file():
            os.replace(staged_evidence, target / EVIDENCE_REL)
        semantic_sha = _finish_semantic()
        for leftover in (previous, staged):
            if leftover.is_file():
                leftover.unlink()
        if _needs_terminal():
            terminal = {"event": E_RERENDERED, "run_id": run_id, "mode": MODE_RERENDER,
                        "pdf_sha256": marker.get("staged_pdf_sha256"),
                        "evidence_sha256": file_digest(target / EVIDENCE_REL),
                        "meaning": "settled after interruption: the preview swap had completed"}
            if semantic_sha is not None:
                terminal["semantic_evidence_sha256"] = semantic_sha
            _append_event(approval_id, terminal)
        marker_path.unlink()
        return
    if _sha(previous) == marker.get("displaced_pdf_sha256"):
        os.replace(previous, preview)
        # ROLLBACK: the previous PDF is restored, so the PREVIOUS matching evidence must stand
        # beside it. Staged replacements are discarded rather than promoted.
        if semantic_tx:
            standing = file_digest(semantic_evidence) if semantic_evidence.is_file() else None
            if standing != marker.get("displaced_semantic_sha256"):
                _refuse("rollback restored the previous preview but the standing semantic "
                        "evidence is not the record that accompanied it; STOP AND FLAG — nothing "
                        "further was removed")
        for leftover in (staged, staged_evidence, staged_semantic):
            if leftover.is_file():
                leftover.unlink()
        marker_path.unlink()
        if _needs_terminal():
            _append_event(approval_id,
                          {"event": E_FAILED, "run_id": run_id, "mode": MODE_RERENDER,
                           "meaning": "settled after interruption: the previous good preview was "
                                      "restored and the staged output discarded"})
        return
    if _sha(preview) == marker.get("displaced_pdf_sha256"):
        # the swap never displaced the preview; discard remnants. The standing semantic evidence
        # must still be the one that belongs with this untouched preview.
        if semantic_tx:
            standing = file_digest(semantic_evidence) if semantic_evidence.is_file() else None
            if standing != marker.get("displaced_semantic_sha256"):
                _refuse("the preview was never displaced but the standing semantic evidence is "
                        "not the record that accompanied it; STOP AND FLAG — nothing was removed")
        for leftover in (staged, staged_evidence, staged_semantic, previous):
            if leftover.is_file():
                leftover.unlink()
        marker_path.unlink()
        if _needs_terminal():
            _append_event(approval_id,
                          {"event": E_FAILED, "run_id": run_id, "mode": MODE_RERENDER,
                           "meaning": "settled after interruption: the good preview was never "
                                      "displaced"})
        return
    _refuse("the render transaction at %s is not uniquely explainable; STOP AND FLAG — nothing "
            "was removed and a human inspects the tree" % target)


# =====================================================================================================
# PRODUCE — one approval, one draft; idempotent recognition; exact recovery
# =====================================================================================================
def _recognize_prior(world, target, events):
    _verify_semantic_binding(target, events, "recognition")
    receipt, problem = _receipt_matches_ledger(target, events)
    if receipt is None:
        return None
    if receipt.get("schema_type") != RECEIPT_SCHEMA or \
            receipt.get("kernel_version") != KERNEL_VERSION:
        return None
    if receipt.get("approval_id") != world["approval"]["approval_id"] or \
            receipt.get("plan_digest") != world["plan_digest"]:
        return None
    if receipt.get("governed_digest") != _governed_digest(target):
        return None
    return receipt


def _verify_world_deferring_svg_refusal(*args):
    """_verify_world for draft-produce, the one command that may RECOVER a production recorded
    before CURR-HARNESS-V1-AUDIT-FIX-001. When the measurement stops on one of the SVG refusals
    that mission added (adc.NewlyRefusedSvgFeature), the world is measured once more against the
    earlier SVG subset. When that measurement completes, the world is returned holding the first
    refusal under "deferred_svg_refusal", and draft-produce raises it word for word unless it
    recognizes a standing recorded draft or recovers a recorded one exactly; when it stops on
    anything, the first refusal stands. Nothing else is admitted: the mathematics, the text
    screens and every other check are measured exactly as _verify_world measures them."""
    try:
        return _verify_world(*args)
    except adc.NewlyRefusedSvgFeature as refusal:
        try:
            with adc.pre_audit_fix_svg_subset():
                world = _verify_world(*args)
        except AssessmentDraftError:
            raise refusal from None
        world["deferred_svg_refusal"] = refusal
        return world


def _raise_deferred_unless_recorded(world):
    """Raise the world's deferred SVG refusal, word for word, unless this approval's history
    records a production: only then can a draft made before the refusal existed stand at the
    target or be recovered. An unreadable history leaves the refusal standing too."""
    deferred = world.get("deferred_svg_refusal")
    if deferred is None:
        return
    try:
        _path, ledger = load_ledger(world["approval"]["approval_id"])
    except AssessmentDraftError:
        raise deferred from None
    events = ledger.get("events") if isinstance(ledger, dict) else None
    if _last_produced_event(events if isinstance(events, list) else []) is None:
        raise deferred


def produce(plan_rel, approval_rel, source_rel, input_root,
            synthetic_visual_authority=None, *, fail_point=None, tex_toolchain_root=None,
            prior_root=None, synthetic_existing_source_authority=None):
    """draft-produce: create the approved private draft and its PDF preview. Retries are technical;
    a matching completed run is recognized idempotently rather than spending a second decision."""
    early = _verify_world_deferring_svg_refusal(plan_rel, approval_rel, source_rel, input_root,
                                                synthetic_visual_authority, tex_toolchain_root,
                                                prior_root, synthetic_existing_source_authority)
    _raise_deferred_unless_recorded(early)  # fail fast, unlocked
    made_staging = False
    with _ApprovalLock_from(plan_rel, approval_rel, source_rel, input_root,
                            synthetic_visual_authority,
                            tex_toolchain_root, prior_root,
                            synthetic_existing_source_authority,
                            verify=_verify_world_deferring_svg_refusal) as (lock, world):
        target = world["target"]
        _settle_dangling(world, target)
        _reclaim_staging(world, target)
        path, ledger = load_ledger(world["approval"]["approval_id"])
        events = ledger["events"]
        deferred = world.get("deferred_svg_refusal")
        if target.exists():
            prior = _recognize_prior(world, target, events)
            if prior is not None:
                _append_event(world["approval"]["approval_id"],
                              {"event": E_RECOGNIZED, "run_id": "ad-%s-recognize-%03d"
                               % (world["approval"]["approval_id"], len(events) + 1),
                               "mode": prior.get("mode", MODE_INITIAL),
                               "meaning": "a completed matching draft already stands; recognized "
                                          "idempotently, no second authorization spent"})
                return {"idempotent": True, "draft_root": str(target),
                        "preview": str(target / PREVIEW_NAME)}
            if deferred is not None:
                raise deferred
            _refuse("a tree already stands at %s and does not match this approval's recorded "
                    "production; nothing is deleted or overwritten — a human inspects it" % target)
        last = _last_produced_event(events)
        if deferred is not None and last is None:
            raise deferred
        mode = MODE_RECOVERY if last is not None else MODE_INITIAL
        revision_seq = int(last.get("revision_seq") or 1) if last is not None else 1
        revision_of = last.get("revision_of") if last is not None else None
        run_id = "ad-%s-attempt-%03d" % (world["approval"]["approval_id"], len(events) + 1)
        _append_event(world["approval"]["approval_id"],
                      {"event": E_ATTEMPT, "run_id": run_id, "mode": mode,
                       "meaning": "a governed production attempt began"})
        staging = None
        promoted = False
        try:
            recover_governed = last.get("governed_digest") if mode == MODE_RECOVERY else None
            staging, receipt, result = _stage_draft(world, target, mode, revision_seq,
                                                    revision_of, recover_governed=recover_governed)
            made_staging = True
            if mode == MODE_RECOVERY:
                if receipt.get("governed_digest") != last.get("governed_digest"):
                    _refuse("RECOVERY MISMATCH: the rebuild does not reproduce the recorded draft "
                            "byte-for-byte in its governed inputs; only the exact approved draft "
                            "is reconstructed under the old approval — a changed draft takes a "
                            "revised plan and fresh approval")
                if last.get("pdf_reproducible") and \
                        receipt.get("pdf_sha256") != last.get("pdf_sha256"):
                    _refuse("RECOVERY MISMATCH: the recorded production was byte-reproducible but "
                            "the rebuild's PDF hash differs; the reconstruction is refused")
            if fail_point == "before_promote":
                raise RuntimeError("test seam: interrupted before promotion")
            marker = staging / STAGING_MARKER_REL
            promoted_receipt = staging / RECEIPT_REL
            receipt_sha = file_digest(promoted_receipt)
            art._replace_directory_with_retry(staging, target)
            made_staging = False
            promoted = True
            marker_final = target / STAGING_MARKER_REL
            if marker_final.is_file():
                marker_final.unlink()
            _append_event(world["approval"]["approval_id"],
                          {"event": E_PRODUCED, "run_id": run_id, "mode": mode,
                           "receipt_sha256": file_digest(target / RECEIPT_REL),
                           "pdf_sha256": receipt.get("pdf_sha256"),
                           "pdf_reproducible": receipt.get("pdf_reproducible"),
                           "governed_digest": receipt.get("governed_digest"),
                           "revision_seq": receipt.get("revision_seq"),
                           "revision_of": revision_of,
                           "meaning": "the approved draft was staged, validated, and promoted "
                                      "atomically",
                           **_semantic_terminal_fields(target)})
            return {"idempotent": False, "draft_root": str(target),
                    "preview": str(target / PREVIEW_NAME),
                    "n_pages": receipt["n_pages"],
                    "pdf_reproducible": receipt["pdf_reproducible"]}
        except AssessmentDraftError:
            raise
        except Exception as exc:
            # ORDINARY failures only: KeyboardInterrupt and SystemExit escape unchanged (an
            # operator's Ctrl-C is not a REFUSED run), and the finally below still settles the
            # attempt in the history exactly as it does for a refusal
            raise AssessmentDraftError("the production attempt failed in a controlled way: %s"
                                       % exc) from exc
        finally:
            if made_staging and staging is not None and staging.exists():
                _remove_owned_tree(staging)
            path, ledger = load_ledger(world["approval"]["approval_id"])
            run_events = [e for e in ledger["events"] if e.get("run_id") == run_id]
            has_terminal = any(e.get("event") in (E_PRODUCED, E_FAILED) for e in run_events)
            if run_events and not has_terminal and not promoted:
                # a PROMOTED draft whose terminal append was denied is deliberately left
                # unsettled (corrective 011): appending attempt_failed here would be FALSE — the
                # tree stands — and the next governed run settles the completed production from
                # disk evidence exactly once
                _append_event(world["approval"]["approval_id"],
                              {"event": E_FAILED, "run_id": run_id, "mode": mode,
                               "meaning": "the attempt ended without promotion; no draft tree was "
                                          "left behind and the approval remains usable"})


class _ApprovalLock_from:
    """Acquire the per-approval lock, then re-measure the world UNDER it — the locked measurement
    is the only one the run trusts. `verify` is the measurement (draft-produce passes
    _verify_world_deferring_svg_refusal); absent, it is _verify_world."""

    def __init__(self, plan_rel, approval_rel, source_rel, input_root,
                 synthetic_visual_authority=None, tex_toolchain_root=None, prior_root=None,
                 synthetic_existing_source_authority=None, *, verify=None):
        self.args = (plan_rel, approval_rel, source_rel, input_root,
                     synthetic_visual_authority, tex_toolchain_root, prior_root,
                     synthetic_existing_source_authority)
        self.verify = verify
        self.lock = None

    def __enter__(self):
        verify = self.verify or _verify_world
        world = verify(*self.args)
        self.lock = _ApprovalLock(world["approval"]["approval_id"])
        self.lock.__enter__()
        world = verify(*self.args)
        return self.lock, world

    def __exit__(self, exc_type, exc, tb):
        if self.lock is not None:
            return self.lock.__exit__(exc_type, exc, tb)
        return False


def revise_draft(plan_rel, approval_rel, source_rel, input_root,
                 synthetic_visual_authority=None, *, fail_point=None,
                 tex_toolchain_root=None, prior_root=None,
                 synthetic_existing_source_authority=None):
    """draft-revise: replace the COMPLETE assessment source under the unchanged approved plan. The
    displaced good tree is retained as rollback state until the swap succeeds."""
    _verify_world(plan_rel, approval_rel, source_rel, input_root,
                  synthetic_visual_authority, tex_toolchain_root, prior_root,
                  synthetic_existing_source_authority)
    with _ApprovalLock_from(plan_rel, approval_rel, source_rel, input_root,
                            synthetic_visual_authority,
                            tex_toolchain_root, prior_root,
                            synthetic_existing_source_authority) as (lock, world):
        target = world["target"]
        _settle_dangling(world, target)
        _reclaim_staging(world, target)
        path, ledger = load_ledger(world["approval"]["approval_id"])
        events = ledger["events"]
        if not target.exists():
            _refuse("no draft stands at %s; a revision replaces an existing draft — produce it "
                    "first under this same approval" % target)
        _verify_semantic_binding(target, events, "revision")
        receipt, problem = _receipt_matches_ledger(target, events)
        if receipt is None:
            _refuse("the standing tree does not corroborate against this approval's history (%s); "
                    "a revision runs only from the governed draft, so nothing is touched"
                    % problem)
        revision_seq = int(receipt.get("revision_seq") or 1) + 1
        revision_of = file_digest(target / RECEIPT_REL)
        run_id = "ad-%s-attempt-%03d" % (world["approval"]["approval_id"], len(events) + 1)
        _append_event(world["approval"]["approval_id"],
                      {"event": E_ATTEMPT, "run_id": run_id, "mode": MODE_REVISION,
                       "meaning": "a governed revision attempt began under the unchanged approval"})
        staging = None
        made_staging = False
        displaced = False
        displaced_move = None
        promoted = False
        previous = _previous_path(target)
        try:
            staging, new_receipt, result = _stage_draft(world, target, MODE_REVISION,
                                                        revision_seq, revision_of,
                                                        archive_from=target)
            made_staging = True
            if fail_point == "before_swap":
                raise RuntimeError("test seam: interrupted before the swap")
            displaced_move = _move_governed_tree(target, previous, "the revision displacement")
            displaced = True
            if fail_point == "between_moves":
                raise RuntimeError("test seam: interrupted between the two moves")
            art._replace_directory_with_retry(staging, target)
            made_staging = False
            promoted = True
            marker_final = target / STAGING_MARKER_REL
            if marker_final.is_file():
                marker_final.unlink()
            # NOTE (corrective 008): the seam's attribute observations are DIAGNOSTIC evidence,
            # not lifecycle state. They live in the seam's returned move evidence and in validator
            # output; the historical event vocabulary is not widened, so every v0.1/v0.2 history
            # keeps verifying against exactly the fields it was written with.
            _append_event(world["approval"]["approval_id"],
                          {"event": E_PRODUCED, "run_id": run_id, "mode": MODE_REVISION,
                           "receipt_sha256": file_digest(target / RECEIPT_REL),
                           "pdf_sha256": new_receipt.get("pdf_sha256"),
                           "pdf_reproducible": new_receipt.get("pdf_reproducible"),
                           "governed_digest": new_receipt.get("governed_digest"),
                           "revision_seq": revision_seq,
                           "revision_of": revision_of,
                           "meaning": "the revised draft was staged, validated, and swapped in; "
                                      "the superseded receipt is preserved as lineage",
                           **_semantic_terminal_fields(target)})
            _remove_owned_tree(previous)
            return {"draft_root": str(target), "preview": str(target / PREVIEW_NAME),
                    "revision_seq": revision_seq,
                    "pdf_reproducible": new_receipt["pdf_reproducible"]}
        except AssessmentDraftError:
            raise
        except Exception as exc:
            # ORDINARY failures only; an interrupt escapes unchanged and the finally below still
            # rolls the displaced tree back and settles the attempt
            raise AssessmentDraftError("the revision attempt failed in a controlled way: %s"
                                       % exc) from exc
        finally:
            rollback_failure = None
            if displaced and not target.exists() and previous.exists():
                # the same governed move, run in reverse. The displaced tree's root attribute was
                # cleared by the displacement (or the platform tolerated it); once the tree stands
                # at the target again, the ReadOnly disposition it started the run with is put
                # back, verified. A rollback that cannot complete is captured and named — never
                # silently swallowed behind the propagating production failure.
                try:
                    _move_governed_tree(previous, target, "the revision rollback")
                    if displaced_move is not None and displaced_move["readonly_was_set"] \
                            and not _root_readonly(target):
                        _set_root_readonly(target, True, "the revision rollback")
                except BaseException as rollback_exc:
                    rollback_failure = rollback_exc
            if made_staging and staging is not None and staging.exists():
                _remove_owned_tree(staging)
            path, ledger = load_ledger(world["approval"]["approval_id"])
            run_events = [e for e in ledger["events"] if e.get("run_id") == run_id]
            has_terminal = any(e.get("event") in (E_PRODUCED, E_FAILED) for e in run_events)
            if run_events and not has_terminal and not promoted:
                # the two terminals differ only in their ORDINARY meaning text (corrective 008):
                # no new event field is minted, and the next governed run settles an unresolved
                # rollback from the DISK state — the displaced tree beside its absent target —
                # never from anything recorded here. A PROMOTED revision whose terminal append
                # was denied is deliberately left unsettled (corrective 011): the swapped-in tree
                # and the superseded tree beside it are the disk evidence the next governed run
                # settles as produced exactly once, and a false attempt_failed here would poison
                # that recovery
                if rollback_failure is not None:
                    _append_event(world["approval"]["approval_id"],
                                  {"event": E_FAILED, "run_id": run_id, "mode": MODE_REVISION,
                                   "meaning": "the revision failed AND the displaced prior draft "
                                              "could not be restored; it remains in its displaced "
                                              "position beside the target — STOP AND FLAG"})
                else:
                    _append_event(world["approval"]["approval_id"],
                                  {"event": E_FAILED, "run_id": run_id, "mode": MODE_REVISION,
                                   "meaning": "the revision ended without a completed swap; the "
                                              "prior good draft stands"})
            if rollback_failure is not None:
                raise AssessmentDraftError(
                    "UNRESOLVED ROLLBACK: the revision attempt failed AND the displaced prior "
                    "draft could not be restored to %s (%s). The prior tree remains at %s with "
                    "its recorded receipt intact — STOP AND FLAG: the next governed run settles "
                    "it from disk, or a human inspects it. Nothing was deleted."
                    % (target, rollback_failure, previous)) from rollback_failure


def render_draft(draft_root, *, approval_path, input_root, fail_point=None,
                 synthetic_visual_authority=None, tex_toolchain_root=None,
                 synthetic_existing_source_authority=None):
    """draft-render: re-create the PDF preview under the LIVE unchanged approval. The frozen copies
    inside the draft are historical evidence; the live records in the session input root are the
    authority, and the last good preview survives any failure."""
    target = Path(os.path.abspath(str(draft_root)))
    if art._is_link_like(target):
        _refuse("the draft root is a symlink or junction; refusing to operate through links")
    if not target.is_dir():
        _refuse("no draft stands at %s" % target)
    input_root = Path(input_root)
    if art._is_link_like(input_root) or not input_root.is_dir():
        _refuse("the input root is missing or link-backed")
    session = Path(os.path.abspath(input_root))
    if session == target or session in target.parents or target in session.parents:
        _refuse("the input root overlaps the draft; a copy planted beside the draft is never "
                "nominated as live authority")
    link = _tree_has_links(target)
    if link:
        _refuse("the draft tree contains the link-backed entry %s; nothing is read through links"
                % link)
    frozen_approval = _load_yaml(target / APPROVAL_COPY_REL, "the frozen approval copy")
    approval_id = str(frozen_approval.get("approval_id") or "")
    with _ApprovalLock(approval_id):
        path, ledger = load_ledger(approval_id)
        findings = verify_ledger(ledger, approval_id)
        if findings:
            _refuse("the attempt history does not verify and is left byte-identical: %s"
                    % "; ".join(findings))
        events = ledger["events"]
        _recover_render_transaction({"approval": {"approval_id": approval_id}}, target, events)
        _, ledger = load_ledger(approval_id)          # recovery may have appended a terminal
        events = ledger["events"]
        _verify_semantic_binding(target, events, "rerender")
        receipt, problem = _receipt_matches_ledger(target, events)
        if receipt is None:
            _refuse("the draft's receipt does not corroborate against the recorded history (%s); "
                    "a rerender runs only over the governed draft" % problem)
        bound = receipt.get("authority_source") or {}
        live_approval_path = _resolve_under(input_root, approval_path, "the live approval",
                                                must_exist=True)
        # the input root is compared as a LOCATION (absolute, case- and separator-folded), never
        # as raw text: the receipt recorded whatever spelling production was given, and the same
        # folder spelled with forward slashes or another drive-letter case is the same folder
        if live_approval_path.name != bound.get("approval_ref") or \
                not _same_location(input_root, bound.get("input_root")):
            _refuse("the live approval must be the bound canonical record (%s in %s); a copied or "
                    "relocated packet does not qualify"
                    % (bound.get("approval_ref"), bound.get("input_root")))
        live_approval = _load_yaml(live_approval_path, "the live approval")
        problems = appr_check.validate_approval(live_approval)
        if problems:
            _refuse("the live approval does not validate: %s" % "; ".join(problems))
        if live_approval.get("revoked") is True:
            _refuse("the live approval is revoked; a revoked decision authorizes nothing")
        for field in ("approval_id", "plan_digest", "plan_ref", "summary_ref", "target_root",
                      "approved_by", "approved_on", "course_title", "assessment_title",
                      "assessment_family"):
            if live_approval.get(field) != frozen_approval.get(field):
                _refuse("the live approval no longer agrees with the frozen copy on %s; the draft "
                        "was approved under a different record" % field)
        # the plan's target_root is the text the human approved, and on Windows a plan written
        # with forward slashes is the ordinary case; the draft root here is the backslashed
        # absolute path, so the two are compared as locations, not as strings
        if not _same_location(target, live_approval.get("target_root")):
            _refuse("this draft does not stand at the approved target root")
        live_plan_path = live_approval_path.parent / str(live_approval.get("plan_ref"))
        if not live_plan_path.is_file():
            _refuse("the bound live plan %r is missing beside the approval"
                    % live_approval.get("plan_ref"))
        live_plan = _load_yaml(live_plan_path, "the live resolved plan")
        if plan_digest(live_plan) != live_approval.get("plan_digest"):
            _refuse("MATERIAL DRIFT: the live resolved plan no longer equals the approval's plan "
                    "digest; a rerender runs only under the unchanged approved plan")

        frozen_plan = _load_yaml(target / PLAN_COPY_REL, "the frozen plan copy")
        if plan_digest(frozen_plan) != live_approval.get("plan_digest"):
            _refuse("the frozen plan copy inside the draft does not match the approved digest")
        source = _load_yaml(target / SOURCE_COPY_REL, "the frozen assessment source")
        resolved, anatomy, style = resolve_plan(
            frozen_plan, synthetic_visual_authority=synthetic_visual_authority,
            synthetic_existing_source_authority=synthetic_existing_source_authority)
        if plan_digest(resolved) != live_approval.get("plan_digest"):
            _refuse("MATERIAL DRIFT: re-resolving the frozen plan no longer reproduces the "
                    "approved plan; a rerender takes a revised plan and fresh approval")
        if frozen_plan.get("content_origin") is not None:
            # A rerender recomposes the FROZEN source and reads no prior record, so it needs no prior
            # root — but the LIVE grant is re-read and re-validated here, so a permission the human
            # has since revoked stops the rerender, and the frozen copy must still be the bound bytes.
            _load_live_grant(frozen_plan, input_root)
            frozen_grant = target / ACCESS_GRANT_COPY_REL
            if not frozen_grant.is_file() or \
                    file_digest(frozen_grant) != frozen_plan["content_origin"]["access_grant_sha256"]:
                _refuse("the frozen access grant copy inside the draft is missing or does not hash "
                        "to the bound grant; a draft whose governed inputs drifted is not rerendered")
        # a rerender is a governed act under the live approval, so the approved plan's byte-bound
        # sources are re-derived here too, under the lock, before the preview is replaced
        verify_public_sources(frozen_plan, input_root)
        document = source.get("document")
        rerender_semantic = adc.semantic_renderer(style.get("record")
                                                  if isinstance(style, dict) else None)
        adc.validate_document(document, adc.effective_anatomy(anatomy["params"],
                                                              frozen_plan.get("response")),
                              semantic=rerender_semantic is not None)
        bindings = [e for e in events if e.get("event") in (E_PRODUCED, E_RERENDERED)
                    and e.get("pdf_sha256")]
        preview_now = target / PREVIEW_NAME
        if bindings and preview_now.is_file():
            actual_preview = hashlib.sha256(preview_now.read_bytes()).hexdigest()
            if actual_preview != bindings[-1]["pdf_sha256"]:
                _refuse("the standing preview does not match the binding the latest recorded "
                        "render or production event recorded; a preview mutated outside the "
                        "lifecycle refuses for human inspection")
        world = {"plan": frozen_plan, "plan_digest": live_approval.get("plan_digest"),
                 "approval": frozen_approval, "source": source, "document": document,
                 "anatomy": anatomy, "style": style, "input_root": input_root,
                 "figure_payloads": _frozen_figure_payloads(target, receipt),
                 "forbidden_names": (frozen_approval.get("approved_by"),
                                     frozen_approval.get("recorded_by")),
                 "authority_source": bound,
                 "tex_toolchain_root": tex_toolchain_root}
        normalized, expected, tex, figure_inventory, payloads, earlier = _compose_frozen(
            world, target, receipt)
        run_id = "ad-%s-attempt-%03d" % (approval_id, len(events) + 1)
        _append_event(approval_id, {"event": E_ATTEMPT, "run_id": run_id, "mode": MODE_RERENDER,
                                    "meaning": "a governed rerender attempt began under the live "
                                               "unchanged approval"})
        try:
            rerender_bound = (adc.resolve_semantic_toolchain(rerender_semantic,
                                                            tex_toolchain_root)
                              if rerender_semantic is not None else None)
            # a draft frozen by an earlier composition is screened and described as it was
            # composed (CURR-HARNESS-V1-AUDIT-FIX-001, CURR-HARNESS-V1-FINAL-POLISH-001); otherwise
            # this scope changes nothing
            with adc.earlier_composition(earlier):
                result = _render_and_screen(
                    world, tex, expected, payloads,
                    semantic_engine=rerender_bound["engine_path"] if rerender_bound else None,
                    normalized=normalized)
            evidence = _layout_evidence_record(world, result, expected)
            # The semantic evidence describes THESE bytes, so a rerender that replaces the
            # preview must replace it too — and in the same transaction. Refreshing only the
            # layout evidence would leave a record describing a preview that no longer
            # exists, which the package check would then reject forever.
            rerender_semantic_evidence = None
            if rerender_semantic is not None:
                rerender_toolchain = adc.semantic_toolchain_record(
                    world["style"]["params"], rerender_semantic, rerender_bound)
                with adc.earlier_composition(earlier):
                    rerender_semantic_evidence = _semantic_evidence_record(
                        world, result, rerender_semantic, rerender_toolchain)
            if fail_point == "before_swap":
                raise RuntimeError("test seam: interrupted before the preview swap")
            preview = target / PREVIEW_NAME
            displaced_sha = hashlib.sha256(preview.read_bytes()).hexdigest() \
                if preview.is_file() else None
            _write_atomic(target / STAGED_PREVIEW_REL, result["pdf_bytes"], binary=True)
            _write_atomic(target / STAGED_EVIDENCE_REL, _dump_yaml(evidence))
            if rerender_semantic_evidence is not None:
                _write_atomic(target / STAGED_SEMANTIC_EVIDENCE_REL,
                              _dump_yaml(rerender_semantic_evidence))
            # THE MARKER DESCRIBES THE WHOLE PACKAGE, not just the PDF. A semantic transaction
            # promotes three artifacts, so recovery needs to know that it was semantic, what the
            # replacement evidence hashes to, and what it displaced — otherwise an interruption
            # between the second and third promotion is not uniquely explainable.
            semantic_evidence_path = target / SEMANTIC_EVIDENCE_REL
            displaced_semantic = file_digest(semantic_evidence_path) \
                if semantic_evidence_path.is_file() else None
            marker = {
                "schema_type": RENDER_TX_SCHEMA, "run_id": run_id,
                "staged_pdf_sha256": result["pdf_sha256"],
                "displaced_pdf_sha256": displaced_sha,
                "semantic": rerender_semantic_evidence is not None,
                "meaning": "a preview swap is in flight; its presence means the swap may be "
                           "unfinished and recovery explains the state from disk alone",
            }
            if rerender_semantic_evidence is not None:
                marker["staged_semantic_sha256"] = file_digest(
                    target / STAGED_SEMANTIC_EVIDENCE_REL)
                marker["displaced_semantic_sha256"] = displaced_semantic
            _write_atomic(target / RENDER_TX_REL, _dump_yaml(marker))
            if fail_point == "mid_swap":
                os.replace(preview, target / PREVIOUS_PREVIEW_REL)
                raise RuntimeError("test seam: interrupted mid-swap")
            if preview.is_file():
                os.replace(preview, target / PREVIOUS_PREVIEW_REL)
            os.replace(target / STAGED_PREVIEW_REL, preview)
            if fail_point == "after_pdf_promotion":
                raise RuntimeError("test seam: interrupted after the PDF was promoted")
            os.replace(target / STAGED_EVIDENCE_REL, target / EVIDENCE_REL)
            if fail_point == "after_layout_promotion":
                raise RuntimeError("test seam: interrupted after the layout evidence was promoted")
            if rerender_semantic_evidence is not None:
                os.replace(target / STAGED_SEMANTIC_EVIDENCE_REL,
                           target / SEMANTIC_EVIDENCE_REL)
                if fail_point == "after_semantic_promotion":
                    raise RuntimeError("test seam: interrupted after the semantic evidence was "
                                       "promoted but before the terminal was appended")
            # TERMINAL BEFORE CLEANUP (atomic-write corrective 011): the transaction marker and
            # the displaced good preview are the DISK EVIDENCE that lets recovery settle this
            # swap as rerendered. They are removed only once the durable terminal exists; a
            # denied append therefore leaves a state _recover_render_transaction classifies as
            # promotion-complete and settles exactly once, instead of a marker-less state that
            # would be misread as "no swap occurred".
            terminal = {"event": E_RERENDERED, "run_id": run_id,
                        "mode": MODE_RERENDER,
                        "pdf_sha256": result["pdf_sha256"],
                        "evidence_sha256": file_digest(target / EVIDENCE_REL),
                        "meaning": "the preview was re-created and swapped in; "
                                   "the previous good preview was preserved "
                                   "until the swap completed"}
            if rerender_semantic_evidence is not None:
                # the terminal binds the REPLACEMENT semantic evidence, so a later run can tell
                # whether the standing record is the one this rerender actually promoted
                terminal["semantic_evidence_sha256"] = file_digest(target / SEMANTIC_EVIDENCE_REL)
            _append_event(approval_id, terminal)
            previous = target / PREVIOUS_PREVIEW_REL
            if previous.is_file():
                previous.unlink()
            (target / RENDER_TX_REL).unlink()
            return {"draft_root": str(target), "preview": str(preview),
                    "n_pages": result["n_pages"],
                    "pdf_reproducible": result["pdf_reproducible"]}
        except AssessmentDraftError:
            raise
        except Exception as exc:
            # ORDINARY failures only; an interrupt escapes unchanged and the finally below still
            # settles an attempt that swapped nothing
            raise AssessmentDraftError("the rerender attempt failed in a controlled way: %s"
                                       % exc) from exc
        finally:
            path, ledger = load_ledger(approval_id)
            run_events = [e for e in ledger["events"] if e.get("run_id") == run_id]
            has_terminal = any(e.get("event") in (E_RERENDERED, E_FAILED) for e in run_events)
            if run_events and not has_terminal:
                marker = target / RENDER_TX_REL
                if not marker.is_file():
                    # nothing was swapped; the standing preview is untouched
                    for leftover in (target / STAGED_PREVIEW_REL, target / STAGED_EVIDENCE_REL,
                                     target / STAGED_SEMANTIC_EVIDENCE_REL):
                        if leftover.is_file():
                            leftover.unlink()
                    _append_event(approval_id, {"event": E_FAILED, "run_id": run_id,
                                                "mode": MODE_RERENDER,
                                                "meaning": "the rerender ended before any swap; "
                                                           "the standing preview is untouched"})


def _frozen_figure_payloads(target, receipt):
    payloads = {}
    for entry in receipt.get("figures") or []:
        staged = target / STATE_DIRNAME / entry["name"]
        if not staged.is_file():
            _refuse("the staged figure %s is missing from the draft tree" % entry["name"])
        payloads[entry["sha256"]] = staged.read_bytes()
    return payloads


def _compose_frozen(world, target, receipt):
    """Recompose from the frozen source and require byte-equality with the frozen TeX — a drifted
    governed source refuses rather than silently rendering something the approval never covered.

    Also returns which composition the frozen TeX is: False for the current one, or the
    adc.EARLIER_COMPOSITIONS name of an earlier one. A draft frozen before
    CURR-HARNESS-V1-AUDIT-FIX-001, or before the straight quotes were paired
    (CURR-HARNESS-V1-FINAL-POLISH-001), may hold TeX the current composition no longer writes (see
    adc.pre_audit_fix_composition and adc.pre_quote_pairing_composition): when the current
    composition does not reproduce the frozen TeX, each earlier one is tried, newest first, and the
    first that reproduces the frozen TeX byte for byte is accepted; the caller then renders and
    screens inside that same scope. When none reproduces it, the refusal is the one it always was."""
    normalized, expected, tex, figure_inventory = _compose_frozen_tex(world)
    frozen_tex = (target / TEX_REL).read_text(encoding="utf-8")
    earlier = False
    if tex != frozen_tex:
        for level in adc.EARLIER_COMPOSITIONS:
            try:
                with adc.earlier_composition(level):
                    candidate = _compose_frozen_tex(world)
            except AssessmentDraftError:
                candidate = None
            if candidate is not None and candidate[2] == frozen_tex:
                break
        else:
            _refuse("recomposing the frozen source no longer reproduces the frozen document "
                    "byte-for-byte; the governed draft drifted and a rerender is refused")
        normalized, expected, tex, figure_inventory = candidate
        earlier = level
    payloads = {}
    recorded_figures = {str(e.get("name")): e for e in (receipt.get("figures") or [])}
    for entry in figure_inventory:
        staged = target / STATE_DIRNAME / entry["name"]
        if not staged.is_file():
            _refuse("the staged figure %s is missing from the draft tree" % entry["name"])
        data = staged.read_bytes()
        # The receipt recorded these bytes at production. Under the semantic renderer a
        # vector figure stages as a TeX fragment the engine \input s, so an unverified
        # staged payload would be executable input; the digest is therefore checked HERE,
        # in the render path, and not only by the separate package check.
        expected_sha = (recorded_figures.get(entry["name"]) or {}).get("staged_sha256")
        actual_sha = hashlib.sha256(data).hexdigest()
        if expected_sha and actual_sha != expected_sha:
            _refuse("the staged figure %s does not match the bytes this draft recorded at "
                    "production; a drifted staged figure is refused, never re-rendered"
                    % entry["name"])
        payloads[entry["name"]] = data
    return normalized, expected, tex, figure_inventory, payloads, earlier


def _compose_frozen_tex(world):
    """The frozen source composed as _compose composes it: (normalized, expected marks, TeX,
    figure inventory), without staging any figure."""
    anatomy_params = adc.effective_anatomy(world["anatomy"]["params"],
                                           world["plan"].get("response"))
    normalized = adc.normalize_for_render(world["document"], anatomy_params)
    expected = adc.expected_marks(normalized, anatomy_params)
    title_lines = adc.compose_title_lines(world["plan"]["course"],
                                          world["plan"]["assessment"]["title"],
                                          world["style"]["params"])
    semantic = _semantic_of(world)
    if semantic is None:
        tex, figure_inventory = adc.build_document_tex(title_lines, normalized, anatomy_params,
                                                       world["style"]["params"])
    else:
        tex, figure_inventory = adc.build_document_tex(
            title_lines, normalized, anatomy_params, world["style"]["params"],
            semantic=semantic,
            document_title=" ".join(str(line) for line in title_lines).strip(),
            plan_digest=world["plan_digest"])
    return normalized, expected, tex, figure_inventory
