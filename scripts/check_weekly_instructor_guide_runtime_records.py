#!/usr/bin/env python3
"""check:weekly_instructor_guide_runtime_records — the runtime evidence, closed and cross-checked.

CANDIDATE checker of the Weekly Instructor Guide kernel v0.1 (corrective mission
CURR-WEEKLY-INSTRUCTOR-GUIDE-KERNEL-V01-002). THE authority for the kernel's runtime record
shapes: the production receipt, the render evidence, the staging marker, the rerender transaction,
and the append-only hash-chained attempt ledger — validated as closed shapes and as a
cross-consistent set (receipt-to-ledger binding, evidence-to-preview binding, archive lineage
proven by parsed identity and recorded digests; filename prefixes are never lineage proof). The
kernel imports this module's constants and verifier rather than keeping private copies. Evidence,
not certification. Exit 0 = clean. Writes nothing.
"""
import argparse
import os
import pathlib
import re
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import _authoring_runtime as art  # noqa: E402  (THE canonical link/junction/reparse detector)
import authoring_draft_grant as _adg  # noqa: E402

ROOT = os.path.dirname(HERE)
CHECK_ID = "check:weekly_instructor_guide_runtime_records"

# V01-008 moved KERNEL_VERSION to 0.6.0 because post-terminal CLEANUP SEMANTICS changed
# materially: closure over the complete standing package is proven before the first mutation, and a
# staging sibling or a foreign/malformed target marker refuses even when it is the only anomaly.
# The transaction and ledger grammars did NOT change shape or event vocabulary at V01-008, so
# DELIVERY_TX_VERSION, LEDGER_VERSION, and CHAIN_SEED deliberately stayed at 0.3.0 — a version is
# moved by what a record MEANS, never by the fact that a mission ran.
# V01-009 moved THREE grammars together, each for a stated reason. The RENDER TRANSACTION became a
# versioned TWO-PHASE bracket that records its attempt-owned private scratch root BEFORE the first
# byte is printed. The LEDGER's rerendered terminal now binds the exact bytes of the render
# transaction it completed, exactly as every delivery-bearing terminal has bound its delivery
# bracket since V01-007 — that changes what a terminal MEANS, so the ledger version and its chain
# seed moved together. The KERNEL moved because both belong to its record set.
# V01-010 moved the KERNEL alone, to 0.8.0: rerender failure handling, recursive-removal ordering,
# lineage ordering, and admission grammar all changed materially, while NO record shape and NO
# ledger event grammar moved.
# V01-014 moves the KERNEL alone, to 0.12.0: link-ancestry authority closed — ONE canonical
# ancestry-aware chain classification (grounded in the one detector and the one direct-entry
# classifier) now guards marker deletion (root, every intervening component, and the marker,
# before any read and again immediately before chmod/unlink), the post-terminal authority
# carriers (target-root ancestry and the cleanup-transaction and standing-receipt component
# chains, re-established after every mutation hook, plus predecessor-root ancestry before
# reconciliation), the reconciliation walk (link-, special-, unrecorded-, and wrong-kind
# directories are pruned before descent — nothing below them is enumerated, opened, or hashed),
# and every per-operation destruction (the complete root-to-member chain immediately before
# every hash/chmod/unlink/rmdir, stopping deletion on an ancestry change with prior removals
# reported and the durable authority standing). No record shape and no event grammar moved, so
# every record version below is unchanged.
# V01-013 moves the KERNEL alone, to 0.11.0: cleanup and recovery SEMANTICS moved — every direct
# staging-marker deletion now structurally requires the marker's exact identity; the destructive
# boundary closes over exact direct-entry kinds through one canonical classifier (absent |
# ordinary file | ordinary directory | link/reparse-backed | special), with special entries never
# opened or hashed and per-operation reclassification stopping deletion immediately on change;
# post-evidence cleanup is genuinely non-enumerating; and post-terminal verification is one
# canonical contextual verifier, distinct from the complete-world composer that serves creation
# and pre-terminal adoption only. The CLEANUP TRANSACTION stays 0.2.0 — its serialized shape and
# canonical meaning did not change — and no ledger event grammar moved, so LEDGER_VERSION and
# CHAIN_SEED stay at 0.5.0; the render and delivery transaction shapes are unchanged.
# V01-012 moves the KERNEL to 0.10.0 and the CLEANUP TRANSACTION to 0.2.0: the transaction is now
# resolved through ONE deterministic composer whose byte-exact recomposition makes every declared
# field material (adoption is byte equality; `meaning` is the one canonical literal), and every
# exact record's identity is precomputed from its INTENDED serialized bytes before writing rather
# than measured from whatever stands afterwards. No ledger event grammar moved, so LEDGER_VERSION
# and CHAIN_SEED stay at 0.5.0; the render and delivery transaction shapes are unchanged. No
# tolerant reader for cleanup-transaction 0.1.0 exists and none may be added.
# V01-011 introduced the CLEANUP TRANSACTION (0.1.0) — durable, digest-bound predecessor-cleanup
# authority written before the first destructive predecessor byte — and every produced terminal
# now carries `cleanup_transaction_sha256` as a REQUIRED key (64-hex for mode revision, explicit
# null for modes that cannot own predecessor cleanup; absence is not null). That changes what a
# produced terminal MEANS, so LEDGER_VERSION and CHAIN_SEED move together, and the KERNEL moves
# with its record set. The render and delivery transaction shapes did not change and keep their
# versions.
KERNEL_VERSION = "0.14.0"      # V01-019A: the projection freeze became binary-exact AND the
                               # standing selection became a four-fact pin (path + digest), so
                               # both the runtime behaviour and the plan grammar moved
RECEIPT_SCHEMA = "weekly_instructor_guide_production_receipt"
EVIDENCE_SCHEMA = "weekly_instructor_guide_render_evidence"
STAGING_MARKER_SCHEMA = "weekly_instructor_guide_staging_marker"
RENDER_TX_SCHEMA = "weekly_instructor_guide_render_transaction"
DELIVERY_TX_SCHEMA = "weekly_instructor_guide_delivery_transaction"
LEDGER_SCHEMA = "weekly_instructor_guide_approval_exercise"
# THE LEDGER GRAMMAR CHANGED MATERIALLY, SO ITS VERSION AND ITS CHAIN SEED MOVE TOGETHER (V01-005).
# V01-004 added the `delivery_recovered` event and the `delivery_recovery` mode, and made the
# delivered-PDF bindings MANDATORY on every delivery-bearing terminal, while leaving the version at
# 0.1.0 — so a history written under the older grammar declared the same version as one written
# under the newer and could not be told apart. The seed embeds the version deliberately: bumping it
# re-seeds every chain, which is the honest consequence of changing what a terminal means.
# V01-007 replaced the ambiguous two-valued `prior_delivery_sha256` with two exact,
# separately named facts and made every delivery-bearing terminal bind the exact bytes of
# the delivered bracket. That changes what a bracket and a terminal MEAN, so the record,
# ledger, chain seed, and kernel versions move together. This candidate is
# synthetic-fixture-only and has no real history to strand; no tolerant reader for an
# earlier candidate grammar exists, and none may be added.
DELIVERY_TX_VERSION = "0.3.0"      # unchanged at V01-009: the delivery bracket's shape did not move
RENDER_TX_VERSION = "0.2.0"        # V01-009: versioned, two-phase, and scratch-bound
RENDER_TX_STATES = ("rendering", "swapping")
CLEANUP_TX_SCHEMA = "weekly_instructor_guide_cleanup_transaction"
CLEANUP_TX_VERSION = "0.2.0"       # V01-012: composer-canonical; adoption is byte equality
# THE CLEANUP TRANSACTION IS IMMUTABLE AND COMPLETE. Written once, atomically, OUTSIDE the
# predecessor it governs, BEFORE the first destructive predecessor byte; never updated in place;
# removed only after the predecessor root is verified absent, with its exact terminal-bound digest
# rechecked immediately before the unlink. Its manifest is the closed deterministic topology of
# the complete predecessor: every directory recorded, every regular file bound by canonical
# relative path and SHA-256. Missing manifest members at re-entry mean this attributed cleanup
# already removed them; an EXTRA or CHANGED member means the remainder is unattributable.
CLEANUP_TX_KEYS = ("schema_type", "record_version", "approval_id", "plan_digest", "run_id",
                   "mode", "target_root", "predecessor_root", "standing_receipt_sha256",
                   "predecessor_receipt_sha256", "predecessor_revision_seq",
                   "predecessor_governed_digest", "predecessor_pdf_sha256", "manifest", "meaning")
MANIFEST_ENTRY_KEYS = ("path", "kind", "sha256")
LEDGER_VERSION = "0.5.0"
CHAIN_SEED = "weekly_instructor_guide_approval_exercise/0.5.0"
# `delivery_recovered` is its OWN terminal: a package that already carries a recorded terminal but
# whose approved external PDF is absent is NOT ordinary idempotent success, and settling it is a
# governed act with its own event rather than a silent repeat.
EVENTS = ("attempt_started", "produced", "attempt_failed", "recognized_prior_success",
          "rerendered", "delivery_recovered")
MODES = ("initial", "revision", "recovery", "rerender", "delivery_recovery")
# Every terminal that asserts a delivered PDF binds BOTH the approved destination and the exact
# delivered bytes, so "a terminal exists" and "the right PDF is standing there" are one claim.
DELIVERY_BEARING_EVENTS = ("produced", "rerendered", "delivery_recovered")
DELIVERY_TX_STATES = ("delivering", "delivered")
RECEIPT_MODES = ("initial", "revision", "recovery")
DECLARED_CHECKS = ("check:weekly_instructor_guide_plan_structure",
                   "check:weekly_instructor_guide_approval_structure",
                   "check:weekly_instructor_guide_profile",
                   "check:weekly_instructor_guide_print_profile",
                   "check:weekly_instructor_guide_schedule",
                   "check:weekly_instructor_guide_instructor_input",
                   "check:weekly_instructor_guide_document",
                   "check:weekly_instructor_guide_extra_problems",
                   "check:weekly_instructor_guide_assessment_projection",
                   "check:weekly_instructor_guide_runtime_records",
                   "check:weekly_instructor_guide_package")
TOOLCHAIN_RENDERERS = ("edge_headless_print_to_pdf_plus_pdftotext",
                       "synthetic_self_test_stub_no_compile")

RECEIPT_KEYS = ("schema_type", "kernel_version", "approval_id", "plan_ref", "plan_digest",
                "target_root", "delivery_pdf_target", "produced_on", "mode", "revision_seq",
                "revision_of", "governed_digest", "markdown_sha256", "html_sha256", "pdf_sha256",
                "pdf_reproducible", "toolchain", "authority_source", "checks")
# THE COMPOSER REVISION (CURR-HARNESS-V1-AUDIT-FIX-001, Phase 1 decision D4). The 0.2.0 calm layout's composed HTML
# gained visible causal-diagram arrow labels and uncut week-map column labels as a composer REVISION, keyed by the
# receipt: a receipt written from that change on records `composer_revision: 2`, and the package check recomposes
# the HTML with `receipt.get("composer_revision", 1)`, so a package produced before it (whose receipt carries no
# such key) still verifies byte for byte. The key is OPTIONAL and, when present, one of these values exactly.
# Its absence means revision 1. The record shapes, the kernel version, and the ledger grammar did not move.
# Revision 3 (CURR-HARNESS-V1-FINAL-POLISH-001, 2026-12-13) sets the label of a causal arrow in question, between
# adjacent columns, clear of its '?' badge; a receipt written from then on records `composer_revision: 3`, and
# packages at revision 1 or 2 recompose with their own revision as before.
COMPOSER_REVISION_KEY = "composer_revision"
COMPOSER_REVISIONS = (1, 2, 3)
COMPOSER_REVISION_CURRENT = 3
RECEIPT_OPTIONAL_KEYS = (COMPOSER_REVISION_KEY,)
AUTHORITY_SOURCE_KEYS = ("input_root", "plan_ref", "approval_ref", "summary_ref")
EVIDENCE_KEYS = ("schema_type", "pdf_sha256", "n_pages", "pdf_reproducible", "toolchain",
                 "posture", "extent_note")
MARKER_KEYS = ("schema_type", "approval_id", "plan_digest", "pid", "started", "meaning")
# THE RENDER TRANSACTION IS TWO-PHASE AND SCRATCH-BOUND (V01-009). It used to be written only
# AFTER both prints had already landed in an anonymous system-temp directory, so between the first
# printed byte and the swap no governed record said where the private HTML, the two PDFs, and the
# browser profile lived. `rendering` is written before the first print and names the attempt-owned
# scratch root; `swapping` replaces it once the staged preview and evidence exist and the digests
# are real. Every key is always present; the three digests are null in `rendering` and required in
# `swapping`.
TX_KEYS = ("schema_type", "record_version", "approval_id", "run_id", "state", "scratch_root",
           "staged_pdf_sha256", "displaced_pdf_sha256", "evidence_sha256", "meaning")
TX_REQUIRED = TX_KEYS
# THE BRACKET IS CROSS-BOUND, NOT MERELY SHAPED (V01-005). Independent review found that a delivery
# transaction was little more than a shape carrying the right approval id: a stale same-approval
# bracket parsed clean. It now binds the run, the mode, the plan, the target tree it stands in, the
# approved destination, the standing package PDF, the standing receipt (complete-package identity),
# the prior recorded delivery, and — once delivered — the verified delivered bytes. Every one of
# those is checked against the live world before the bracket may be believed.
# THE TWO PRIOR FACTS ARE SEPARATE AND EXACT (V01-007). One optional field that accepted either of
# two meanings is not a binding: it could not distinguish "the ledger's last recorded delivery" from
# "the bytes that actually stood at the destination", and it was allowed to be absent entirely.
#   prior_recorded_delivery_sha256    — the latest delivery-bearing ledger binding BEFORE this run;
#                                       null ONLY when this approval has recorded no earlier delivery.
#   prior_standing_destination_sha256 — the digest standing at the approved destination immediately
#                                       BEFORE this delivery writes; null ONLY when nothing stood.
# Both keys are ALWAYS present. Their values may be null; their absence may not.
DELIVERY_TX_KEYS = ("schema_type", "record_version", "approval_id", "run_id", "mode", "plan_digest",
                    "target_root", "destination", "package_pdf_sha256", "receipt_sha256",
                    "governed_digest", "prior_recorded_delivery_sha256",
                    "prior_standing_destination_sha256", "state", "delivered_sha256", "meaning")
# EVERY key must be PRESENT. `_closed` rejects unknown keys; it never required known ones, so a
# bracket could omit a binding and have `dict.get(...)` return None, which then read as an explicit
# null. Nullable is a property of a VALUE here, never of a key.
DELIVERY_TX_REQUIRED = DELIVERY_TX_KEYS
# What each governed mode may say about the two priors. Anything outside this table is refused
# rather than tolerated: a combination no governed mode explains is unexplained state.
#   (recorded, standing) where "some" = a digest, "null" = explicitly null, "any" = either.
DELIVERY_PRIOR_BY_MODE = {
    "initial":           ("null", "null"),   # a first production displaces nothing
    "revision":          ("some", "equal"),  # replaces its own intact recorded delivery
    "rerender":          ("some", "equal"),  # likewise
    "delivery_recovery": ("some", "null"),   # the recorded delivery is missing from its place
    # `recovery` rebuilds a LOST tree under the unchanged approval. The external PDF may still
    # stand (then it is the recorded one) or may have been lost with it (then nothing stands).
    # Both are governed; anything else is not.
    "recovery":          ("some", "equal_or_null"),
}


def _normcase_path(value):
    """One normalization for every path comparison, so a legitimate casing difference never reads
    as a foreign destination and a foreign destination never reads as a match."""
    return os.path.normcase(os.path.abspath(str(value or ""))).replace("\\", "/")
SHA256_RX = re.compile(r"^[0-9a-f]{64}$")
LINEAGE_RX = re.compile(r"^receipt-\d{3}-([0-9a-f]{12})\.yml$")
# A sentinel distinct from None, because None is a MEANINGFUL expected value for a prior delivery
# (this approval has delivered nothing yet) and must be checkable rather than skipped.
_UNSET = object()


def _sha256_file(path):
    return _adg.file_digest(path)


def _closed(mapping, allowed, where, errs):
    for k in mapping:
        if str(k) not in allowed:
            errs.append("%s carries unknown field %r; the record shape is closed" % (where, k))


def _hex(value, where, errs):
    if not SHA256_RX.match(str(value or "")):
        errs.append("%s must be 64 lowercase hex (found %r)" % (where, value))


def validate_receipt(receipt, expected_target=None):
    errs = []
    if not isinstance(receipt, dict):
        return ["the receipt is not a mapping"]
    _closed(receipt, RECEIPT_KEYS + RECEIPT_OPTIONAL_KEYS, "the receipt", errs)
    if COMPOSER_REVISION_KEY in receipt:
        rev = receipt.get(COMPOSER_REVISION_KEY)
        if not isinstance(rev, int) or isinstance(rev, bool) or rev not in COMPOSER_REVISIONS:
            errs.append("the receipt's composer_revision %r is not one of %s — the package check "
                        "recomposes the HTML with exactly the composer the receipt names, and no "
                        "other composer exists" % (rev, list(COMPOSER_REVISIONS)))
    if receipt.get("schema_type") != RECEIPT_SCHEMA:
        errs.append("the receipt schema_type is %r" % receipt.get("schema_type"))
    if str(receipt.get("kernel_version")) != KERNEL_VERSION:
        errs.append("the receipt names kernel_version %r; this kernel writes and reads exactly %r"
                    % (receipt.get("kernel_version"), KERNEL_VERSION))
    if receipt.get("mode") not in RECEIPT_MODES:
        errs.append("the receipt mode %r is outside %s" % (receipt.get("mode"), list(RECEIPT_MODES)))
    for f in ("approval_id", "plan_ref", "target_root", "produced_on"):
        if not str(receipt.get(f) or "").strip():
            errs.append("the receipt is missing %s" % f)
    if expected_target is not None and str(receipt.get("target_root")) != str(expected_target):
        errs.append("the receipt binds target %r, not %r — one approval, one target"
                    % (receipt.get("target_root"), expected_target))
    for f in ("plan_digest", "governed_digest", "markdown_sha256", "html_sha256", "pdf_sha256"):
        _hex(receipt.get(f), "the receipt's %s" % f, errs)
    if not str(receipt.get("delivery_pdf_target") or "").strip():
        errs.append("the receipt names no clean-PDF delivery target — the internal package root "
                    "and the private delivery target are recorded separately")
    elif not str(receipt.get("delivery_pdf_target")).lower().endswith(".pdf"):
        errs.append("the receipt's delivery target is not a .pdf file — the delivery surface "
                    "receives the clean PDF and nothing else")
    rs = receipt.get("revision_seq")
    if not isinstance(rs, int) or isinstance(rs, bool) or rs < 0:
        errs.append("the receipt's revision_seq must be a nonnegative integer")
    if receipt.get("mode") == "revision":
        _hex(receipt.get("revision_of"), "a revision receipt's revision_of", errs)
    elif receipt.get("revision_of") is not None and receipt.get("mode") == "initial":
        errs.append("an initial receipt carries revision_of — a first production has no predecessor")
    if not isinstance(receipt.get("pdf_reproducible"), bool):
        errs.append("the receipt's pdf_reproducible must be a real measured boolean — "
                    "reproducibility controls expectations for a REBUILT preview and never "
                    "disables verification of the stored one")
    tc = receipt.get("toolchain")
    if not isinstance(tc, dict) or tc.get("renderer") not in TOOLCHAIN_RENDERERS:
        errs.append("the receipt's toolchain does not name a recognized renderer")
    aus = receipt.get("authority_source")
    if not isinstance(aus, dict):
        errs.append("the receipt is missing authority_source")
    else:
        _closed(aus, AUTHORITY_SOURCE_KEYS, "the receipt's authority_source", errs)
        for f in AUTHORITY_SOURCE_KEYS:
            if not str(aus.get(f) or "").strip():
                errs.append("the receipt's authority_source is missing %s" % f)
    if tuple(receipt.get("checks") or ()) != DECLARED_CHECKS:
        errs.append("the receipt's declared-check list is not exactly the kernel's — a declared "
                    "check with no record is indistinguishable from one that silently never ran")
    return errs


def validate_evidence(evidence):
    errs = []
    if not isinstance(evidence, dict):
        return ["the render evidence is not a mapping"]
    _closed(evidence, EVIDENCE_KEYS, "the render evidence", errs)
    if evidence.get("schema_type") != EVIDENCE_SCHEMA:
        errs.append("the render evidence schema_type is %r" % evidence.get("schema_type"))
    _hex(evidence.get("pdf_sha256"), "the render evidence's pdf_sha256", errs)
    n = evidence.get("n_pages")
    if not isinstance(n, int) or isinstance(n, bool) or n < 1:
        errs.append("the render evidence carries no positive integer page count")
    if not isinstance(evidence.get("pdf_reproducible"), bool):
        errs.append("the render evidence's pdf_reproducible must be a real measured boolean")
    tc = evidence.get("toolchain")
    if not isinstance(tc, dict) or tc.get("renderer") not in TOOLCHAIN_RENDERERS:
        errs.append("the render evidence's toolchain does not name a recognized renderer")
    if evidence.get("posture") != "evidence_only":
        errs.append("the render evidence posture must be evidence_only — measuring a preference "
                    "does not convert it into a ceiling")
    if not str(evidence.get("extent_note") or "").strip():
        errs.append("the render evidence is missing its extent note")
    return errs


def validate_marker(marker, approval_id=None, plan_digest=None):
    errs = []
    if not isinstance(marker, dict):
        return ["the staging marker is not a mapping"]
    _closed(marker, MARKER_KEYS, "the staging marker", errs)
    if marker.get("schema_type") != STAGING_MARKER_SCHEMA:
        errs.append("the staging marker schema_type is %r" % marker.get("schema_type"))
    for f in ("approval_id", "plan_digest", "started", "meaning"):
        if not str(marker.get(f) or "").strip():
            errs.append("the staging marker is missing %s" % f)
    if not isinstance(marker.get("pid"), int) or isinstance(marker.get("pid"), bool):
        errs.append("the staging marker's pid must be an integer")
    if approval_id is not None and marker.get("approval_id") != approval_id:
        errs.append("the staging marker names approval %r, not %r" % (marker.get("approval_id"), approval_id))
    if plan_digest is not None and marker.get("plan_digest") != plan_digest:
        errs.append("the staging marker binds a different plan identity")
    return errs


def validate_transaction(tx, approval_id=None):
    errs = []
    if not isinstance(tx, dict):
        return ["the render transaction is not a mapping"]
    _closed(tx, TX_KEYS, "the render transaction", errs)
    for f in TX_REQUIRED:
        if f not in tx:
            errs.append("the render transaction omits %s — a closed shape is not a complete one, "
                        "and a nullable VALUE is never an optional KEY" % f)
    if tx.get("schema_type") != RENDER_TX_SCHEMA:
        errs.append("the render transaction schema_type is %r" % tx.get("schema_type"))
    if str(tx.get("record_version")) != RENDER_TX_VERSION:
        errs.append("the render transaction names record_version %r; this kernel writes and reads "
                    "exactly %r and never silently normalizes another"
                    % (tx.get("record_version"), RENDER_TX_VERSION))
    if tx.get("state") not in RENDER_TX_STATES:
        errs.append("the render transaction carries state %r, outside %s"
                    % (tx.get("state"), list(RENDER_TX_STATES)))
    for f in ("approval_id", "run_id", "meaning", "scratch_root"):
        if not str(tx.get(f) or "").strip():
            errs.append("the render transaction is missing %s" % f)
    if tx.get("state") == "swapping":
        _hex(tx.get("staged_pdf_sha256"), "the render transaction's staged_pdf_sha256", errs)
        _hex(tx.get("evidence_sha256"), "the render transaction's evidence_sha256", errs)
        displaced = tx.get("displaced_pdf_sha256")
        if displaced is not None:
            _hex(displaced, "the render transaction's displaced_pdf_sha256", errs)
    else:
        for f in ("staged_pdf_sha256", "displaced_pdf_sha256", "evidence_sha256"):
            if tx.get(f) is not None:
                errs.append("a `rendering` render transaction records %s, but nothing has been "
                            "staged or displaced yet — a digest recorded before the bytes it "
                            "describes exist describes nothing" % f)
    if approval_id is not None and tx.get("approval_id") != approval_id:
        errs.append("the render transaction names approval %r, not %r" % (tx.get("approval_id"), approval_id))
    return errs


def validate_delivery_transaction(tx, approval_id=_UNSET, expected_run_id=_UNSET,
                                  expected_mode=_UNSET, expected_destination=_UNSET,
                                  expected_plan_digest=_UNSET, expected_target_root=_UNSET,
                                  expected_receipt_sha256=_UNSET, expected_governed_digest=_UNSET,
                                  expected_package_pdf_sha256=_UNSET,
                                  expected_prior_recorded_sha256=_UNSET,
                                  expected_prior_standing_sha256=_UNSET):
    """The delivery bracket, validated as a CROSS-BOUND record rather than a shape.

    Written atomically BEFORE the destination is touched and removed only after a terminal exists,
    it is what lets settlement distinguish `not yet delivered`, `delivered but terminal missing`,
    `prior delivery standing`, and `foreign or ambiguous` from the disk alone. That only works if
    the bracket is tied to the actual lifecycle state: every `expected_*` argument the caller can
    supply is compared, and a mismatch is an ERROR the caller turns into STOP AND FLAG — never a
    silent non-match that degrades into `not ours`.

    EVERY expectation is sentineled (corrected V01-006). Only the prior-delivery expectation used
    `_UNSET`; the other nine defaulted to None and were skipped by `if expected is not None`. That
    is not a stylistic detail: `_package_identity` deliberately returns None for the receipt,
    governed, and package-PDF digests on an ABSENT OR DAMAGED tree, so on precisely the tree where
    the package binding matters most the binding silently turned itself off. A supplied None is now
    a MEANINGFUL expectation — "this world carries no such identity, so no bracket standing in it
    can be corroborated" — and only `_UNSET` means "not supplied"."""
    errs = []
    if not isinstance(tx, dict):
        return ["the delivery transaction is not a mapping"]
    _closed(tx, DELIVERY_TX_KEYS, "the delivery transaction", errs)
    for f in DELIVERY_TX_REQUIRED:
        if f not in tx:
            errs.append("the delivery transaction omits %s — a closed shape is not a complete one, "
                        "and a bracket may not drop a binding to evade it" % f)
    if tx.get("schema_type") != DELIVERY_TX_SCHEMA:
        errs.append("the delivery transaction schema_type is %r" % tx.get("schema_type"))
    if str(tx.get("record_version")) != DELIVERY_TX_VERSION:
        errs.append("the delivery transaction names record_version %r; this kernel writes and reads "
                    "exactly %r and never silently normalizes another"
                    % (tx.get("record_version"), DELIVERY_TX_VERSION))
    for f in ("approval_id", "run_id", "destination", "target_root", "meaning"):
        if not str(tx.get(f) or "").strip():
            errs.append("the delivery transaction is missing %s" % f)
    if tx.get("mode") not in MODES:
        errs.append("the delivery transaction carries mode %r" % tx.get("mode"))
    if tx.get("state") not in DELIVERY_TX_STATES:
        errs.append("the delivery transaction carries state %r, outside %s"
                    % (tx.get("state"), list(DELIVERY_TX_STATES)))
    for f in ("package_pdf_sha256", "receipt_sha256", "governed_digest", "plan_digest"):
        _hex(tx.get(f), "the delivery transaction's %s" % f, errs)
    for f in ("prior_recorded_delivery_sha256", "prior_standing_destination_sha256"):
        value = tx.get(f)
        if value is not None and not SHA256_RX.match(str(value)):
            errs.append("the delivery transaction's %s must be 64 lowercase hex or an explicit "
                        "null (found %r)" % (f, value))
    # PER-MODE PRIOR CONSISTENCY. A combination no governed mode explains is unexplained state,
    # not a tolerated extra.
    rule = DELIVERY_PRIOR_BY_MODE.get(tx.get("mode"))
    if rule is not None:
        recorded = tx.get("prior_recorded_delivery_sha256")
        standing = tx.get("prior_standing_destination_sha256")
        want_rec, want_std = rule
        if want_rec == "null" and recorded is not None:
            errs.append("a %s delivery records a prior recorded delivery — a first production "
                        "displaces nothing" % tx.get("mode"))
        if want_rec == "some" and recorded is None:
            errs.append("a %s delivery records no prior recorded delivery, and that mode exists "
                        "only where one was recorded" % tx.get("mode"))
        if want_std == "null" and standing is not None:
            errs.append("a %s delivery records bytes standing at the destination, and that mode "
                        "exists only where nothing stood" % tx.get("mode"))
        if want_std == "equal" and standing != recorded:
            errs.append("a %s delivery replaces its own recorded delivery, so the bytes standing "
                        "at the destination (%r) must be the recorded one (%r)"
                        % (tx.get("mode"), standing, recorded))
        if want_std == "equal_or_null" and standing is not None and standing != recorded:
            errs.append("a %s delivery may find its recorded delivery standing or find nothing, "
                        "and it found neither (%r vs %r)" % (tx.get("mode"), standing, recorded))
    if tx.get("state") == "delivered":
        _hex(tx.get("delivered_sha256"), "a delivered transaction's delivered_sha256", errs)
        if tx.get("delivered_sha256") != tx.get("package_pdf_sha256"):
            errs.append("the delivery transaction claims delivered bytes that are not the "
                        "package's own PDF — a delivered PDF is the package PDF, exactly")
    elif tx.get("delivered_sha256") is not None:
        errs.append("a transaction still in `delivering` carries a delivered digest")
    if not str(tx.get("destination") or "").lower().endswith(".pdf"):
        errs.append("the delivery transaction's destination is not a .pdf file")

    # --- the cross-bindings: the bracket against the world it claims to belong to ----------------
    for value, expected, what in (
            (tx.get("approval_id"), approval_id, "approval"),
            (tx.get("run_id"), expected_run_id, "run"),
            (tx.get("mode"), expected_mode, "mode"),
            (tx.get("plan_digest"), expected_plan_digest, "plan identity"),
            (tx.get("receipt_sha256"), expected_receipt_sha256, "standing receipt"),
            (tx.get("governed_digest"), expected_governed_digest, "governed-input digest"),
            (tx.get("package_pdf_sha256"), expected_package_pdf_sha256, "standing package PDF")):
        if expected is _UNSET:
            continue
        if expected is None:
            errs.append("this world carries no %s, so no delivery bracket standing in it can be "
                        "corroborated — an absent identity is a refusal, never a skipped check"
                        % what)
        elif value != expected:
            errs.append("the delivery transaction binds %s %r and this world carries %r — a stale "
                        "or foreign bracket is never accepted merely because its fields parse"
                        % (what, value, expected))
    for value, expected, what in ((tx.get("destination"), expected_destination, "destination"),
                                  (tx.get("target_root"), expected_target_root, "target root")):
        if expected is _UNSET:
            continue
        if expected is None or _normcase_path(value) != _normcase_path(expected):
            errs.append("the delivery transaction binds %s %r and this world carries %r"
                        % (what, value, expected))
    # THE THREE-VALUED EXPECTATION DISCIPLINE, applied to both prior facts: `_UNSET` means the
    # caller supplied no expectation; `None` means the caller expects an EXPLICIT null; a digest
    # means it expects that digest. None of the three may silently become another.
    for field, expected, what in (
            ("prior_recorded_delivery_sha256", expected_prior_recorded_sha256,
             "the attempt history's latest delivery binding before this run"),
            ("prior_standing_destination_sha256", expected_prior_standing_sha256,
             "the bytes standing at the approved destination before this delivery wrote")):
        if expected is _UNSET:
            continue
        if tx.get(field) != expected:
            errs.append("the delivery transaction records %s = %r and %s is %r — an exact fact, "
                        "not a field that may mean either of two things"
                        % (field, tx.get(field), what, expected))
    return errs


def validate_lineage_archives(lineage_dir, approval_id=None, plan_digest=None,
                              expected_target=None, ledger=None, revision_seq=None,
                              standing_receipt_sha256=None):
    """THE ONE lineage authority (V01-009; the only one since V01-010, when the independent
    archive-opinion loop inside validate_package_runtime was removed and delegated here). The
    package checker and the runtime cross-checker both call THIS function, so a produced tree and
    a runtime pass cannot hold two different opinions about what an archive is.

    Every PRESENT archive must be a DIRECT, regular, non-link file whose name parses, whose bytes
    hash to the digest its own name carries, whose content validates as a receipt of THIS
    approval, plan, course target, and kernel grammar, whose filename number equals the archived
    receipt's OWN revision_seq and sits strictly below the standing package's, and whose full
    digest and revision number are each unique. A directory or special entry wearing a
    receipt-shaped basename is refused rather than skipped.

    PREDECESSOR ORDER (V01-010). Where attempt history is available, every archive must hash to a
    receipt some produced event of this approval actually recorded, and — when the STANDING
    receipt's digest is supplied and resolves to its own produced event — the archive's event must
    sit STRICTLY EARLIER in ledger order, with the event's recorded revision_seq agreeing with the
    archived receipt's own. A caller that cannot supply a resolvable standing digest (settlement
    validates trees whose terminal does not exist yet, by construction) gets recorded-only
    attribution, and that ceiling is the caller's to state, not this function's to hide.

    WHAT IS DELIBERATELY NOT CLAIMED, and is stated here rather than left to be assumed: lineage
    COMPLETENESS. A package at revision_seq N is not required to carry archives 000..N-1, because
    exact recovery legitimately reconstructs a lost tree from its bound governed bytes and the
    historical archives are not among them. A deleted archive stays invisible to this function."""
    problems = []
    if not os.path.isdir(lineage_dir):
        return problems
    if art._is_link_like(pathlib.Path(lineage_dir)):
        return ["the lineage directory is link-backed — it is never followed, opened, or hashed"]
    produced_index = {}
    if isinstance(ledger, dict):
        for i, e in enumerate(e for e in (ledger.get("events") or [])
                              if e.get("event") == "produced"):
            sha = str(e.get("receipt_sha256") or "")
            if sha and sha not in produced_index:
                produced_index[sha] = (i, e)
    standing_index = None
    if standing_receipt_sha256 is not None and isinstance(ledger, dict):
        if standing_receipt_sha256 in produced_index:
            standing_index = produced_index[standing_receipt_sha256][0]
        else:
            problems.append("the standing receipt hashes to %s.., which resolves to no produced "
                            "event of this approval — predecessor order cannot be established "
                            "over an unrecorded present" % str(standing_receipt_sha256)[:12])
    numbers = []
    digests_seen = {}
    for name in sorted(os.listdir(lineage_dir)):
        p = os.path.join(lineage_dir, name)
        # LINK BEFORE READ, per entry, before any stat-driven branch opens or hashes it.
        if art._is_link_like(pathlib.Path(p)):
            problems.append("the lineage entry %s is link-backed — it is never followed, opened, "
                            "hashed, or removed" % name)
            continue
        if os.path.isdir(p):
            problems.append("the lineage directory carries a nested directory %s — the receipts "
                            "directory holds archive FILES directly and nothing else, and a "
                            "directory wearing an archive's name is not an archive" % name)
            continue
        if not os.path.isfile(p):
            problems.append("the lineage entry %s is not a regular file" % name)
            continue
        m = LINEAGE_RX.match(name)
        if not m:
            problems.append("the lineage file %s is not a receipt-NNN-<12hex>.yml archive" % name)
            continue
        numbers.append(int(name.split("-")[1]))
        digest = _adg.file_digest(p)
        if not digest.startswith(m.group(1)):
            problems.append("the lineage archive %s does not hash to its own name — an edited "
                            "archived receipt earns no trust" % name)
            continue
        try:
            with open(p, encoding="utf-8") as fh:
                record = yaml.safe_load(fh)
        except (OSError, yaml.YAMLError) as e:
            problems.append("the lineage archive %s is unreadable or malformed (%s)"
                            % (name, str(e).splitlines()[0]))
            continue
        if not isinstance(record, dict):
            problems.append("the lineage archive %s is not a mapping" % name)
            continue
        for err in validate_receipt(record, expected_target=expected_target):
            problems.append("lineage archive %s: %s" % (name, err))
        if approval_id is not None and record.get("approval_id") != approval_id:
            problems.append("the lineage archive %s names approval %r, not this package's %r — an "
                            "archive is a predecessor of THIS approval or it is not lineage"
                            % (name, record.get("approval_id"), approval_id))
        if plan_digest is not None and record.get("plan_digest") != plan_digest:
            problems.append("the lineage archive %s binds plan digest %s.. and this package binds "
                            "%s.." % (name, str(record.get("plan_digest"))[:12],
                                      str(plan_digest)[:12]))
        # FILENAME AND CONTENT AGREE ON WHICH REVISION THIS IS (V01-010). Before this, the number
        # in the name was never compared to the receipt's own revision_seq, so any recorded
        # receipt — including the standing one — could wear any archive number it liked.
        seq_a = record.get("revision_seq")
        if seq_a != int(name.split("-")[1]):
            problems.append("the lineage archive %s is numbered %03d and its own receipt declares "
                            "revision_seq %r — the filename and the record must name ONE revision"
                            % (name, int(name.split("-")[1]), seq_a))
        if digest in digests_seen:
            problems.append("the lineage archives %s and %s carry identical bytes — one recorded "
                            "predecessor cannot stand under two archive numbers"
                            % (digests_seen[digest], name))
        digests_seen[digest] = name
        if isinstance(ledger, dict):
            hit = produced_index.get(digest)
            if hit is None:
                problems.append("the lineage archive %s hashes to %s.., which no earlier produced "
                                "event of this approval recorded — an archive that merely "
                                "resembles a predecessor is not one" % (name, digest[:12]))
            else:
                ev_index, ev = hit
                if ev.get("revision_seq") != seq_a:
                    problems.append("the lineage archive %s declares revision_seq %r and the "
                                    "produced event that recorded it declares %r — the archive, "
                                    "its receipt, and its event must name ONE revision"
                                    % (name, seq_a, ev.get("revision_seq")))
                if standing_index is not None and ev_index >= standing_index:
                    problems.append("the lineage archive %s resolves to a produced event that is "
                                    "not strictly earlier than the standing receipt's own — a "
                                    "predecessor precedes; the current or a later receipt wearing "
                                    "an archive's name is not lineage" % name)
    if len(set(numbers)) != len(numbers):
        problems.append("the package carries two lineage archives with the same revision number — "
                        "one predecessor cannot be two")
    if isinstance(revision_seq, int) and not isinstance(revision_seq, bool) and revision_seq >= 0:
        beyond = sorted(n for n in numbers if n >= revision_seq)
        if beyond:
            problems.append("the package declares revision_seq %d and carries lineage archive %03d "
                            "— an archive at or beyond this package's own revision asserts a "
                            "predecessor that cannot exist" % (revision_seq, beyond[0]))
    return problems


def validate_cleanup_transaction(tx, approval_id=None):
    """The predecessor-cleanup authority, validated as a closed, complete, deterministic record.

    This record is what makes a PARTIALLY removed predecessor recoverable: every byte it
    authorizes deleting is digest-bound here BEFORE the first deletion, so a re-entry can prove
    the remainder is an exact subset of what was validated rather than guessing between `our own
    interrupted cleanup` and `foreign damage`."""
    errs = []
    if not isinstance(tx, dict):
        return ["the cleanup transaction is not a mapping"]
    _closed(tx, CLEANUP_TX_KEYS, "the cleanup transaction", errs)
    for f in CLEANUP_TX_KEYS:
        if f not in tx:
            errs.append("the cleanup transaction omits %s — a closed shape is not a complete one" % f)
    if tx.get("schema_type") != CLEANUP_TX_SCHEMA:
        errs.append("the cleanup transaction schema_type is %r" % tx.get("schema_type"))
    if str(tx.get("record_version")) != CLEANUP_TX_VERSION:
        errs.append("the cleanup transaction names record_version %r; this kernel writes and "
                    "reads exactly %r" % (tx.get("record_version"), CLEANUP_TX_VERSION))
    if tx.get("mode") != "revision":
        errs.append("the cleanup transaction carries mode %r — only a revision displaces a "
                    "predecessor, so only a revision may own its cleanup" % tx.get("mode"))
    for f in ("approval_id", "run_id", "target_root", "predecessor_root", "meaning"):
        if not str(tx.get(f) or "").strip():
            errs.append("the cleanup transaction is missing %s" % f)
    for f in ("plan_digest", "standing_receipt_sha256", "predecessor_receipt_sha256",
              "predecessor_governed_digest", "predecessor_pdf_sha256"):
        _hex(tx.get(f), "the cleanup transaction's %s" % f, errs)
    seq = tx.get("predecessor_revision_seq")
    if not isinstance(seq, int) or isinstance(seq, bool) or seq < 0:
        errs.append("the cleanup transaction's predecessor_revision_seq must be a non-negative "
                    "integer (found %r)" % (seq,))
    manifest = tx.get("manifest")
    if not isinstance(manifest, list) or not manifest:
        errs.append("the cleanup transaction's manifest must be a non-empty list — an authority "
                    "that binds no bytes authorizes nothing")
    else:
        seen = []
        for i, entry in enumerate(manifest):
            tag = "manifest[%d]" % i
            if not isinstance(entry, dict):
                errs.append("%s is not a mapping" % tag)
                continue
            _closed(entry, MANIFEST_ENTRY_KEYS, tag, errs)
            for f in MANIFEST_ENTRY_KEYS:
                if f not in entry:
                    errs.append("%s omits %s" % (tag, f))
            rel = entry.get("path")
            if not isinstance(rel, str) or not rel or "\\" in rel or rel.startswith("/") or \
                    ":" in rel or any(seg in ("", ".", "..") for seg in rel.split("/")):
                errs.append("%s path %r is not a canonical forward-slash relative path — the "
                            "manifest may never steer a read or a removal outside the "
                            "predecessor" % (tag, rel))
                continue
            seen.append(rel)
            kind = entry.get("kind")
            if kind not in ("file", "dir"):
                errs.append("%s kind %r is outside ('file', 'dir') — links, reparse points, and "
                            "special entries are refused at manifest time, never recorded" % (tag, kind))
            if kind == "file":
                _hex(entry.get("sha256"), "%s sha256" % tag, errs)
            elif kind == "dir" and entry.get("sha256") is not None:
                errs.append("%s is a directory carrying a digest — a directory has no bytes to "
                            "bind" % tag)
        if len(set(seen)) != len(seen):
            errs.append("the manifest records one path twice")
        if seen != sorted(seen):
            errs.append("the manifest is not deterministically sorted by path")
    if approval_id is not None and tx.get("approval_id") != approval_id:
        errs.append("the cleanup transaction names approval %r, not %r"
                    % (tx.get("approval_id"), approval_id))
    return errs


def verify_ledger(ledger, approval_id):
    """The complete chained-history verification. Returns a list of problems; the caller decides
    whether to refuse. Corruption is reported, never repaired."""
    errs = []
    if not isinstance(ledger, dict):
        return ["the attempt history is not a mapping"]
    if ledger.get("schema_type") != LEDGER_SCHEMA:
        errs.append("the attempt history carries schema_type %r; corrupted evidence is reported "
                    "and left byte-identical — never repaired or obeyed" % ledger.get("schema_type"))
        return errs
    if str(ledger.get("ledger_version")) != LEDGER_VERSION:
        errs.append("the attempt history carries ledger_version %r; this kernel writes and reads "
                    "exactly %r and never silently normalizes another"
                    % (ledger.get("ledger_version"), LEDGER_VERSION))
        return errs
    if ledger.get("approval_id") != approval_id:
        errs.append("the attempt history names approval %r, not %r"
                    % (ledger.get("approval_id"), approval_id))
    events = ledger.get("events") or []
    link = CHAIN_SEED
    runs = {}
    order = []
    produced_initial = 0
    for i, e in enumerate(events):
        if not isinstance(e, dict):
            errs.append("attempt history event %d is not a mapping" % (i + 1))
            return errs
        if e.get("seq") != i + 1:
            errs.append("attempt history seq is not contiguous at event %d — a gap, jump, or "
                        "repeat means the history was edited rather than appended to" % (i + 1))
        if e.get("event") not in EVENTS:
            errs.append("attempt history carries unknown event %r" % e.get("event"))
        expected = _adg._chain_link(link, {k: v for k, v in e.items() if k != "chain_sha256"})
        if e.get("chain_sha256") != expected:
            errs.append("attempt history chain breaks at seq %d — the history was edited, "
                        "reordered, or truncated rather than appended to" % (i + 1))
            return errs
        link = expected
        rid = str(e.get("run_id") or "")
        if rid not in runs:
            order.append(rid)
        runs.setdefault(rid, []).append(e)
        if e.get("event") == "produced":
            # REQUIRED-BUT-NULLABLE, WITH ABSENCE DISTINGUISHED FROM NULL (V01-011). A revision
            # owes predecessor cleanup, so it must bind the exact cleanup-transaction bytes; a
            # mode that cannot own such cleanup must record an EXPLICIT null; a missing key is a
            # grammar refusal, never read as null.
            if "cleanup_transaction_sha256" not in e:
                errs.append("a produced event omits cleanup_transaction_sha256 — the key is "
                            "required, and absence is not null")
            elif e.get("mode") == "revision":
                if not SHA256_RX.match(str(e.get("cleanup_transaction_sha256") or "")):
                    errs.append("a revision terminal owes predecessor cleanup and carries no "
                                "64-hex cleanup-transaction binding")
            elif e.get("cleanup_transaction_sha256") is not None:
                errs.append("a %r-mode produced terminal cannot own predecessor cleanup and must "
                            "record an explicit null cleanup_transaction_sha256, not %r"
                            % (e.get("mode"), e.get("cleanup_transaction_sha256")))
            if not SHA256_RX.match(str(e.get("receipt_sha256") or "")):
                errs.append("a produced event carries no 64-hex receipt binding")
            if not SHA256_RX.match(str(e.get("governed_digest") or "")):
                errs.append("a produced event carries no 64-hex governed-input binding")
            if e.get("mode") == "initial":
                produced_initial += 1
            if e.get("mode") == "revision" and not SHA256_RX.match(str(e.get("revision_of") or "")):
                errs.append("a revision terminal carries no 64-hex revision_of predecessor binding")
            if e.get("mode") not in RECEIPT_MODES:
                errs.append("a produced event carries mode %r" % e.get("mode"))
            if not SHA256_RX.match(str(e.get("evidence_sha256") or "")):
                errs.append("a produced event carries no 64-hex render-evidence binding — an "
                            "unbound evidence record is an editable one")
        if e.get("event") != "produced" and "cleanup_transaction_sha256" in e:
            errs.append("a %s event carries cleanup_transaction_sha256 — only a produced terminal "
                        "may own or disown predecessor cleanup" % e.get("event"))
        if e.get("event") == "rerendered":
            if not SHA256_RX.match(str(e.get("evidence_sha256") or "")):
                errs.append("a rerendered terminal carries no evidence binding")
            if not SHA256_RX.match(str(e.get("pdf_sha256") or "")):
                errs.append("a rerendered terminal carries no preview binding")
            # THE RERENDER BRACKET IS BOUND EXACTLY AS THE DELIVERY BRACKET IS (V01-009). Cleanup
            # used to derive the render transaction's expected digest by hashing that same file at
            # cleanup-plan construction — self-measurement, which proves only that a file hashes to
            # its own hash. The terminal now names the exact bytes it completed, so the bracket's
            # identity survives the very terminal that makes it removable.
            if not SHA256_RX.match(str(e.get("render_transaction_sha256") or "")):
                errs.append("a rerendered terminal carries no 64-hex render-transaction binding — "
                            "the bracket a terminal makes removable is the bracket that terminal "
                            "names, never whatever happens to be standing")
        if e.get("event") in DELIVERY_BEARING_EVENTS:
            # A SUCCESSFUL TERMINAL MEANS THE PDF WAS DELIVERED. Binding both the approved
            # destination and the delivered bytes is what makes that one claim rather than two.
            if not str(e.get("delivery_pdf_target") or "").strip():
                errs.append("a %s terminal names no approved delivery target — a successful "
                            "terminal asserts a delivered PDF, so it binds where it went"
                            % e.get("event"))
            if not SHA256_RX.match(str(e.get("delivery_pdf_sha256") or "")):
                errs.append("a %s terminal carries no 64-hex delivered-PDF binding"
                            % e.get("event"))
            # THE TERMINAL BINDS THE EXACT DELIVERED BRACKET (V01-007). The pre-replacement standing
            # digest is not observable after replacement, so its integrity after the terminal comes
            # from this binding — the exact bytes of the delivered transaction file — and never from
            # accepting one of several values.
            if not SHA256_RX.match(str(e.get("delivery_transaction_sha256") or "")):
                errs.append("a %s terminal carries no 64-hex delivery_transaction_sha256 binding — "
                            "a successful terminal names the exact delivered bracket it completed"
                            % e.get("event"))
            elif e.get("pdf_sha256") and e.get("delivery_pdf_sha256") != e.get("pdf_sha256"):
                errs.append("a %s terminal binds delivered bytes that differ from the package "
                            "preview it also binds" % e.get("event"))
    if produced_initial > 1:
        errs.append("the attempt history carries more than one initial production — one approval "
                    "creates one guide, and a matching success is recognized idempotently")
    if events and ledger.get("chain_head") != link:
        errs.append("the attempt history's chain head does not match its events — truncation")
    for j, rid in enumerate(order):
        evs = runs[rid]
        if len(evs) == 1 and evs[0].get("event") == "recognized_prior_success":
            continue  # recognition is not an attempt: it spends nothing and needs no start
        starts = [e for e in evs if e.get("event") == "attempt_started"]
        terminals = [e for e in evs if e.get("event") in ("produced", "attempt_failed",
                                                          "recognized_prior_success", "rerendered",
                                                          "delivery_recovered")]
        if len(starts) != 1:
            errs.append("run %r does not carry exactly one attempt_started" % rid)
            continue
        if len(terminals) > 1:
            errs.append("run %r carries more than one terminal — exactly one terminal per attempt" % rid)
        if len(terminals) == 0 and j != len(order) - 1:
            errs.append("run %r is unsettled but is not the most recent run — only the most "
                        "recent run may be unsettled" % rid)
        if starts[0].get("mode") == "rerender":
            if any(e.get("event") == "produced" for e in evs):
                errs.append("run %r produced inside a rerender attempt" % rid)
        elif any(e.get("event") == "rerendered" for e in evs):
            errs.append("run %r rerendered outside a rerender attempt" % rid)
        if starts[0].get("mode") == "delivery_recovery":
            if any(e.get("event") in ("produced", "rerendered") for e in evs):
                errs.append("run %r produced or rerendered inside a delivery-recovery attempt" % rid)
        elif any(e.get("event") == "delivery_recovered" for e in evs):
            errs.append("run %r recovered a delivery outside a delivery-recovery attempt" % rid)
        if starts[0].get("mode") not in MODES:
            errs.append("run %r carries mode %r" % (rid, starts[0].get("mode")))
    return errs


def latest_delivery_binding(ledger):
    """The last recorded (destination, delivered digest) this approval actually delivered."""
    for e in reversed(ledger.get("events") or []):
        if e.get("event") in DELIVERY_BEARING_EVENTS and e.get("delivery_pdf_sha256"):
            return {"target": e.get("delivery_pdf_target"),
                    "sha256": e.get("delivery_pdf_sha256")}
    return None


def validate_package_runtime(root, ledger, approval_id, state_dir, receipt_rel, evidence_rel,
                             pdf_rel, receipts_dirname):
    """Cross-record consistency between a standing package and its attempt history. Filename
    prefixes are NEVER lineage proof: every archive is corroborated by parsed identity and by a
    digest an earlier produced event actually recorded."""
    errs = list(verify_ledger(ledger, approval_id))
    produced = [e for e in (ledger.get("events") or []) if e.get("event") == "produced"]
    if not produced:
        errs.append("the history records no production, so no standing package can be corroborated")
        return errs
    last = produced[-1]
    receipt_path = os.path.join(root, receipt_rel)
    if not os.path.isfile(receipt_path):
        errs.append("the standing package carries no receipt")
        return errs
    receipt_sha = _sha256_file(receipt_path)
    if receipt_sha != last.get("receipt_sha256"):
        errs.append("the standing receipt does not hash to the last produced event's binding — an "
                    "edited receipt earns no trust")
    try:
        with open(receipt_path, encoding="utf-8") as fh:
            receipt = yaml.safe_load(fh)
    except (OSError, yaml.YAMLError):
        receipt = None
    if isinstance(receipt, dict):
        bindings = [e for e in (ledger.get("events") or [])
                    if e.get("event") in ("produced", "rerendered") and e.get("pdf_sha256")]
        latest_pdf = bindings[-1].get("pdf_sha256") if bindings else None
        pdf_path = os.path.join(root, pdf_rel)
        if latest_pdf and os.path.isfile(pdf_path) and _sha256_file(pdf_path) != latest_pdf:
            errs.append("the standing preview does not hash to the latest recorded binding — PDF "
                        "integrity is mandatory whether or not the production was reproducible")
        evidence_path = os.path.join(root, evidence_rel)
        ev_bindings = [e for e in (ledger.get("events") or [])
                       if e.get("event") in ("produced", "rerendered") and e.get("evidence_sha256")]
        latest_ev = ev_bindings[-1].get("evidence_sha256") if ev_bindings else None
        if os.path.isfile(evidence_path):
            if latest_ev and _sha256_file(evidence_path) != latest_ev:
                errs.append("the standing render evidence does not hash to the latest recorded "
                            "binding — an edited evidence record earns no trust")
            try:
                with open(evidence_path, encoding="utf-8") as fh:
                    ev = yaml.safe_load(fh)
            except (OSError, yaml.YAMLError):
                ev = None
            if isinstance(ev, dict) and latest_pdf and ev.get("pdf_sha256") != latest_pdf:
                errs.append("the render evidence does not bind the latest recorded preview")
        # ONE LINEAGE AUTHORITY (V01-010). The independent archive-opinion loop that stood here
        # duplicated — and disagreed with — validate_lineage_archives: it never checked names
        # against content, numbers against revision_seq, digests against each other, or events
        # against ledger order. Every consumer now delegates to the single authority, with the
        # standing receipt's digest supplied so predecessor order is established exactly.
        earlier_digests = {e.get("receipt_sha256") for e in produced[:-1]}
        errs.extend(validate_lineage_archives(
            os.path.join(root, receipts_dirname),
            approval_id=receipt.get("approval_id"), plan_digest=receipt.get("plan_digest"),
            expected_target=receipt.get("target_root"), ledger=ledger,
            revision_seq=receipt.get("revision_seq"),
            standing_receipt_sha256=receipt_sha))
        if receipt.get("mode") == "revision":
            if receipt.get("revision_of") not in earlier_digests:
                errs.append("the receipt's revision_of digest was never recorded by an earlier "
                            "produced event — a fabricated predecessor is refused")
    return errs


def _clean_world():
    """A coherent in-memory runtime set for the self-test."""
    h = lambda c: c * 64  # noqa: E731
    receipt = {
        "schema_type": RECEIPT_SCHEMA, "kernel_version": KERNEL_VERSION,
        "approval_id": "wiga-selftest-aaaaaaaa", "plan_ref": "plan.resolved.aaaaaaaaaaaa.yml",
        "plan_digest": h("a"), "target_root": "D:/synthetic-wig-home/week05-guide",
        "delivery_pdf_target": "D:/synthetic-wig-home/STAT_20100_Week_05_Instructor_Guide.pdf",
        "produced_on": "2099-09-02T09:00:00", "mode": "initial", "revision_seq": 0,
        "governed_digest": h("b"), "markdown_sha256": h("c"), "html_sha256": h("e"),
        "pdf_sha256": h("d"), "pdf_reproducible": False,
        "toolchain": {"renderer": "synthetic_self_test_stub_no_compile"},
        "authority_source": {"input_root": "synthetic", "plan_ref": "plan.resolved.aaaaaaaaaaaa.yml",
                             "approval_ref": "approval.aaaaaaaaaaaa.yml",
                             "summary_ref": "approval_summary.aaaaaaaaaaaa.md"},
        "checks": list(DECLARED_CHECKS),
    }
    evidence = {"schema_type": EVIDENCE_SCHEMA, "pdf_sha256": h("d"), "n_pages": 3,
                "pdf_reproducible": False,
                "toolchain": {"renderer": "synthetic_self_test_stub_no_compile"},
                "posture": "evidence_only", "extent_note": "measured as evidence; never a gate"}
    marker = {"schema_type": STAGING_MARKER_SCHEMA, "approval_id": receipt["approval_id"],
              "plan_digest": h("a"), "pid": 123, "started": "2099-09-02T09:00:00",
              "meaning": "an owned staging tree"}
    tx = {"schema_type": RENDER_TX_SCHEMA, "record_version": RENDER_TX_VERSION,
          "approval_id": receipt["approval_id"], "run_id": "wig-x-attempt-002",
          "state": "swapping",
          "scratch_root": "_state/weekly_instructor_guide/render-scratch",
          "staged_pdf_sha256": h("e"),
          "displaced_pdf_sha256": h("d"), "evidence_sha256": h("f"),
          "meaning": "an owned rerender transaction"}
    events = []
    link = CHAIN_SEED
    for payload in (
            {"seq": 1, "event": "attempt_started", "run_id": "wig-x-attempt-001",
             "mode": "initial", "at": "t1", "plan_digest": h("a"),
             "target_root": receipt["target_root"]},
            {"seq": 2, "event": "produced", "run_id": "wig-x-attempt-001", "mode": "initial",
             "at": "t2", "receipt_sha256": h("1"), "governed_digest": h("b"),
             "pdf_sha256": h("d"), "evidence_sha256": h("f"), "pdf_reproducible": False,
             "revision_seq": 0, "cleanup_transaction_sha256": None,
             "delivery_pdf_target": "D:/synthetic-wig-home/STAT_20100_Week_05_Instructor_Guide.pdf",
             "delivery_pdf_sha256": h("d"), "delivery_transaction_sha256": h("8")},
            {"seq": 3, "event": "attempt_started", "run_id": "wig-x-attempt-002",
             "mode": "rerender", "at": "t3", "plan_digest": h("a"),
             "target_root": receipt["target_root"]},
            {"seq": 4, "event": "rerendered", "run_id": "wig-x-attempt-002", "at": "t4",
             "evidence_sha256": h("f"), "pdf_sha256": h("d"), "pdf_reproducible": False,
             "render_transaction_sha256": h("9"),
             "delivery_pdf_target": "D:/synthetic-wig-home/STAT_20100_Week_05_Instructor_Guide.pdf",
             "delivery_pdf_sha256": h("d"), "delivery_transaction_sha256": h("8")},
    ):
        e = dict(payload)
        link = _adg._chain_link(link, e)
        e["chain_sha256"] = link
        events.append(e)
    ledger = {"schema_type": LEDGER_SCHEMA, "ledger_version": LEDGER_VERSION,
              "approval_id": receipt["approval_id"], "events": events, "chain_head": link,
              "meaning": "the append-only attempt history"}
    dtx = {"schema_type": DELIVERY_TX_SCHEMA, "record_version": DELIVERY_TX_VERSION,
           "approval_id": receipt["approval_id"], "run_id": "wig-x-attempt-001", "mode": "initial",
           "plan_digest": h("a"), "target_root": receipt["target_root"],
           "destination": receipt["delivery_pdf_target"], "package_pdf_sha256": h("d"),
           "receipt_sha256": h("1"), "governed_digest": h("b"),
           "prior_recorded_delivery_sha256": None,
           "prior_standing_destination_sha256": None,
           "state": "delivered", "delivered_sha256": h("d"),
           "meaning": "an owned delivery bracket"}
    return receipt, evidence, marker, tx, ledger, dtx


def self_test():
    import copy
    errs = []
    receipt, evidence, marker, tx, ledger, dtx = _clean_world()
    h = lambda c: c * 64  # noqa: E731  (the same synthetic digit-digest the clean world uses)
    for what, found in (("receipt", validate_receipt(receipt)),
                        ("evidence", validate_evidence(evidence)),
                        ("marker", validate_marker(marker, receipt["approval_id"])),
                        ("transaction", validate_transaction(tx, receipt["approval_id"])),
                        ("delivery transaction",
                         validate_delivery_transaction(dtx, receipt["approval_id"])),
                        ("ledger", verify_ledger(ledger, receipt["approval_id"]))):
        if found:
            errs.append("clean %s rejected: %s" % (what, found[:3]))
    # (CURR-HARNESS-V1-AUDIT-FIX-001) the optional composer revision: absent, 1, 2, and 3 are admitted
    # (3 since CURR-HARNESS-V1-FINAL-POLISH-001)
    for rev in (1, 2, 3):
        found = validate_receipt(dict(receipt, composer_revision=rev))
        if found:
            errs.append("a receipt naming composer_revision %d was rejected: %s" % (rev, found[:3]))

    def _reledger(events_mutator):
        lg = copy.deepcopy(ledger)
        events_mutator(lg["events"])
        return lg

    mutations = {
        "receipt unknown key": lambda: validate_receipt(dict(receipt, extra="x")),
        "receipt naming composer revision 4": lambda: validate_receipt(dict(receipt, composer_revision=4)),
        "receipt naming composer revision true": lambda: validate_receipt(
            dict(receipt, composer_revision=True)),
        "receipt foreign kernel": lambda: validate_receipt(dict(receipt, kernel_version="9.9.9")),
        "receipt coerced reproducibility": lambda: validate_receipt(
            dict(receipt, pdf_reproducible="false")),
        "receipt short digest": lambda: validate_receipt(dict(receipt, pdf_sha256="abc")),
        "receipt check list drifted": lambda: validate_receipt(
            dict(receipt, checks=list(DECLARED_CHECKS)[:3])),
        "receipt wrong target": lambda: validate_receipt(receipt, expected_target="D:/elsewhere"),
        "receipt without delivery target": lambda: validate_receipt(
            {k: v for k, v in receipt.items() if k != "delivery_pdf_target"}),
        "receipt delivering a non-PDF": lambda: validate_receipt(
            dict(receipt, delivery_pdf_target="D:/synthetic-wig-home/guide.html")),
        "receipt without html binding": lambda: validate_receipt(
            {k: v for k, v in receipt.items() if k != "html_sha256"}),
        "delivery transaction with a foreign approval": lambda: validate_delivery_transaction(
            dtx, "wiga-somebody-else-00000000"),
        "delivery transaction delivering non-package bytes": lambda: validate_delivery_transaction(
            dict(dtx, delivered_sha256="9" * 64)),
        "delivery transaction to a non-PDF": lambda: validate_delivery_transaction(
            dict(dtx, destination="D:/somewhere/guide.html")),
        "delivery transaction in an unknown state": lambda: validate_delivery_transaction(
            dict(dtx, state="maybe")),
        "delivering transaction claiming delivered bytes": lambda: validate_delivery_transaction(
            dict(dtx, state="delivering")),
        # THE CROSS-BINDINGS (V01-005). Each of these parsed clean before this repair.
        "delivery transaction of a foreign record version": lambda: validate_delivery_transaction(
            dict(dtx, record_version="0.1.0")),
        "delivery transaction omitting a binding": lambda: validate_delivery_transaction(
            {k: v for k, v in dtx.items() if k != "receipt_sha256"}),
        "delivery transaction of another run": lambda: validate_delivery_transaction(
            dtx, receipt["approval_id"], expected_run_id="wig-x-attempt-009"),
        "delivery transaction of another mode": lambda: validate_delivery_transaction(
            dtx, receipt["approval_id"], expected_mode="rerender"),
        "delivery transaction of another plan": lambda: validate_delivery_transaction(
            dtx, receipt["approval_id"], expected_plan_digest=h("9")),
        "delivery transaction of another target": lambda: validate_delivery_transaction(
            dtx, receipt["approval_id"], expected_target_root="D:/elsewhere/week05-guide"),
        "delivery transaction naming an unapproved destination":
            lambda: validate_delivery_transaction(
                dtx, receipt["approval_id"],
                expected_destination="D:/synthetic-wig-home/Somebody_Else.pdf"),
        "delivery transaction over another package": lambda: validate_delivery_transaction(
            dtx, receipt["approval_id"], expected_package_pdf_sha256=h("9")),
        "delivery transaction over another receipt": lambda: validate_delivery_transaction(
            dtx, receipt["approval_id"], expected_receipt_sha256=h("9")),
        "delivery transaction over other governed inputs": lambda: validate_delivery_transaction(
            dtx, receipt["approval_id"], expected_governed_digest=h("9")),
        "delivery transaction misreporting the prior delivery":
            lambda: validate_delivery_transaction(
                dtx, receipt["approval_id"], expected_prior_recorded_sha256=h("7")),
        "initial with predecessor": lambda: validate_receipt(dict(receipt, revision_of="9" * 64)),
        "evidence no pages": lambda: validate_evidence(dict(evidence, n_pages=0)),
        "evidence wrong posture": lambda: validate_evidence(dict(evidence, posture="gate")),
        "marker foreign approval": lambda: validate_marker(marker, "wiga-somebody-else-00000000"),
        "marker missing meaning": lambda: validate_marker(
            {k: v for k, v in marker.items() if k != "meaning"}, receipt["approval_id"]),
        "transaction short staged digest": lambda: validate_transaction(
            dict(tx, staged_pdf_sha256="xyz"), receipt["approval_id"]),
        "ledger chain break": lambda: verify_ledger(
            _reledger(lambda ev: ev[1].update({"pdf_sha256": "9" * 64})), receipt["approval_id"]),
        "ledger seq gap": lambda: verify_ledger(
            _reledger(lambda ev: ev[2].update({"seq": 9})), receipt["approval_id"]),
        "ledger truncated head": lambda: verify_ledger(
            dict(ledger, chain_head="9" * 64), receipt["approval_id"]),
        "ledger foreign version": lambda: verify_ledger(
            dict(ledger, ledger_version="0.9.0"), receipt["approval_id"]),
        "ledger wrong approval": lambda: verify_ledger(ledger, "wiga-somebody-else-00000000"),
        "terminal without a delivery binding": lambda: verify_ledger(
            _reledger(lambda ev: ev[1].pop("delivery_pdf_sha256")), receipt["approval_id"]),
        "terminal without a delivery target": lambda: verify_ledger(
            _reledger(lambda ev: ev[1].pop("delivery_pdf_target")), receipt["approval_id"]),
        "terminal delivering bytes that are not the preview": lambda: verify_ledger(
            _reledger(lambda ev: ev[1].update({"delivery_pdf_sha256": "7" * 64})),
            receipt["approval_id"]),
    }
    for name, run in mutations.items():
        if not run():
            errs.append("mutation not caught: %s" % name)

    # THE POSITIVE HALF. A cross-binding check that only ever refuses proves nothing about what it
    # accepts: the same bracket, measured against the world it actually belongs to, must be clean.
    clean_cross = validate_delivery_transaction(
        dtx, receipt["approval_id"], expected_run_id="wig-x-attempt-001", expected_mode="initial",
        expected_destination=receipt["delivery_pdf_target"], expected_plan_digest=h("a"),
        expected_target_root=receipt["target_root"], expected_receipt_sha256=h("1"),
        expected_governed_digest=h("b"), expected_package_pdf_sha256=h("d"),
        expected_prior_recorded_sha256=None, expected_prior_standing_sha256=None)
    if clean_cross:
        errs.append("the fully cross-bound bracket refused its own world: %s" % clean_cross[:2])
    # ... including when the approval has genuinely delivered nothing yet: None is a MEANINGFUL
    # expected prior delivery, not an unchecked one.
    if not validate_delivery_transaction(dict(dtx, prior_recorded_delivery_sha256=h("5")),
                                         receipt["approval_id"],
                                         expected_prior_recorded_sha256=None):
        errs.append("a bracket claiming a prior delivery this approval never recorded was accepted")
    # THE TWO PRIORS ARE SEPARATE FACTS: an initial delivery may claim neither, and each key must
    # be PRESENT even when its value is null.
    for field in ("prior_recorded_delivery_sha256", "prior_standing_destination_sha256"):
        if not validate_delivery_transaction({k: v for k, v in dtx.items() if k != field},
                                             receipt["approval_id"]):
            errs.append("a bracket OMITTING %s was accepted — a nullable value is not an "
                        "optional key" % field)
        if not validate_delivery_transaction(dict(dtx, **{field: h("5")}),
                                             receipt["approval_id"]):
            errs.append("an initial-mode bracket claiming %s was accepted" % field)

    # structural chain mutations that must be caught by RE-CHAINING (a mutation that re-links
    # honestly still violates a grammar rule)
    def _rechain(events):
        link = CHAIN_SEED
        out = []
        for e in events:
            e = {k: v for k, v in e.items() if k != "chain_sha256"}
            link = _adg._chain_link(link, e)
            e["chain_sha256"] = link
            out.append(e)
        return out, link

    receipt2 = dict(receipt)
    base_events = [dict(e) for e in ledger["events"]]

    def _grammar_case(name, mutate):
        evs = [dict(e) for e in base_events]
        mutate(evs)
        for i, e in enumerate(evs):
            e["seq"] = i + 1
        chained, head = _rechain(evs)
        lg = {"schema_type": LEDGER_SCHEMA, "ledger_version": LEDGER_VERSION,
              "approval_id": receipt2["approval_id"], "events": chained, "chain_head": head,
              "meaning": "x"}
        if not verify_ledger(lg, receipt2["approval_id"]):
            errs.append("grammar mutation not caught: %s" % name)

    _grammar_case("two terminals in one run", lambda evs: evs.append(dict(
        evs[1], event="attempt_failed", run_id="wig-x-attempt-001", detail="x")))
    _grammar_case("second initial production", lambda evs: evs.extend([
        dict(evs[0], run_id="wig-x-attempt-003"),
        dict(evs[1], run_id="wig-x-attempt-003")]))
    _grammar_case("revision without predecessor", lambda evs: evs.extend([
        dict(evs[0], run_id="wig-x-attempt-003", mode="revision"),
        {"event": "produced", "run_id": "wig-x-attempt-003", "mode": "revision", "at": "t9",
         "receipt_sha256": "2" * 64, "governed_digest": "3" * 64, "pdf_sha256": "4" * 64,
         "evidence_sha256": "5" * 64, "pdf_reproducible": False, "revision_seq": 1}]))
    _grammar_case("produced inside rerender run", lambda evs: evs.append(
        {"event": "produced", "run_id": "wig-x-attempt-002", "mode": "initial", "at": "t9",
         "receipt_sha256": "2" * 64, "governed_digest": "3" * 64, "pdf_sha256": "4" * 64,
         "evidence_sha256": "5" * 64, "pdf_reproducible": False, "revision_seq": 0}))
    _grammar_case("unsettled run not last", lambda evs: evs.insert(2, dict(
        evs[0], run_id="wig-x-attempt-009")))
    return errs


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--receipt", help="a production receipt YAML to validate")
    parser.add_argument("--ledger", help="an attempt-history YAML to verify")
    parser.add_argument("--delivery-transaction",
                        help="a delivery-bracket YAML to validate (a human told to inspect a "
                             "STOP-AND-FLAGGED bracket needs a supported command to run)")
    parser.add_argument("--expect-run-id", help="the run a --delivery-transaction must name")
    parser.add_argument("--expect-mode", help="the mode a --delivery-transaction must name")
    parser.add_argument("--expect-destination",
                        help="the approved destination a --delivery-transaction must name")
    parser.add_argument("--approval-id", help="the approval id a --ledger or "
                                              "--delivery-transaction must name")
    args = parser.parse_args(argv)
    if args.self_test:
        errs = self_test()
        for e in errs:
            print("SELF-TEST FAIL: %s" % e)
        print("check_weekly_instructor_guide_runtime_records self-test: %s"
              % ("FAIL" if errs else "OK"))
        return 1 if errs else 0
    if args.receipt or args.ledger or args.delivery_transaction:
        errs = []
        if args.receipt:
            with open(args.receipt, encoding="utf-8") as fh:
                errs += validate_receipt(yaml.safe_load(fh))
        if args.ledger:
            if not args.approval_id:
                errs += ["--ledger requires --approval-id"]
            else:
                with open(args.ledger, encoding="utf-8") as fh:
                    errs += verify_ledger(yaml.safe_load(fh), args.approval_id)
        if args.delivery_transaction:
            with open(args.delivery_transaction, encoding="utf-8") as fh:
                errs += validate_delivery_transaction(
                    yaml.safe_load(fh), args.approval_id,
                    expected_run_id=args.expect_run_id, expected_mode=args.expect_mode,
                    expected_destination=args.expect_destination)
        print(CHECK_ID)
        for e in errs:
            print("  ERROR: %s" % e)
        print("RESULT: %d ERROR" % len(errs))
        return 1 if errs else 0
    parser.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
