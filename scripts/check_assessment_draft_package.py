#!/usr/bin/env python3
"""check:assessment_draft_package — read-only structural + rendered-evidence check of one produced
Assessment Draft tree.

The tree is a clean private handout plus its governed evidence: the student-visible PDF preview,
and — under private state — the frozen plan, the frozen approval, the frozen source, the composed
TeX, the staged figures, the layout evidence, the receipt, and the run report. This check
re-derives everything derivable: the source revalidates against the pinned anatomy, the TeX
recomposes byte-for-byte from the frozen source, the mark inventory recomputes from the source, the
PDF's bytes hash to the recorded digests, and the text EXTRACTED from the rendered PDF re-screens
clean (line-break-collapsed) with the approver and recorder names forbidden. Malformed evidence is
refused, never narrowed.

Evidence, not certification: a clean tree proves the bounded path did what its records say — it is
not correctness, difficulty calibration, accessibility conformance, or readiness of any kind.
Exit 0 = clean. Writes nothing.
"""
from __future__ import annotations

import hashlib
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import yaml  # noqa: E402

import _assessment_draft_content as adc  # noqa: E402
import _pdf_programs as pdf_programs  # noqa: E402  (the one stated way to find pdftotext and pdfinfo)
import _assessment_visual as vis  # noqa: E402
import _pdf_semantics as pdfsem  # noqa: E402
import _authoring_runtime as art  # noqa: E402
import _check_accounting as acct  # noqa: E402
import check_ap_access_grant as access_check  # noqa: E402  (the strict 0.2.0 grant file-record entry point)
import check_assessment_draft_approval_structure as appr_check  # noqa: E402
import check_assessment_draft_plan_structure as plan_check  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

RECEIPT_SCHEMA = "assessment_draft_production_receipt"
EVIDENCE_SCHEMA = "assessment_draft_layout_evidence"
SEMANTIC_EVIDENCE_SCHEMA = "assessment_draft_semantic_pdf_evidence"
# The closed run-local grammar: where THIS run found the toolchain. Deliberately separate
# from the immutable payload, because an absolute root legitimately differs between runs.
SEMANTIC_RUN_LOCAL_KEYS = ("observed_toolchain_root", "engine_path", "resolver_path",
                          "inventory_path", "engine_version", "extractor_path",
                          "effective_resolution")
SOURCE_SCHEMA = "assessment_draft_source"
KERNEL_VERSION = "0.1.0"
RUNBOOK_REF = "runbook:assessment_production:assessment_draft"
PROVENANCE_LABEL = "model_drafted_under_approved_plan"
# the ONLY other honest label: content CARRIED OVER from a prior governed draft under the dormant
# existing-governed-source successor; admissible exactly when the frozen plan carries content_origin
EXISTING_SOURCE_PROVENANCE_LABEL = "existing_governed_source_rerendered_under_approved_plan"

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
# the frozen byte-preserved copy of the human access grant an existing-source production honored
ACCESS_GRANT_COPY_REL = STATE_DIRNAME + "/access_grant_record.yml"
ACCESS_GRANT_BINDING_KEYS = ("ref", "sha256", "grant_id", "granted_by", "granted_on", "frozen_ref",
                             "frozen_sha256", "note")
# the prior records an existing-source production reads, exactly as the kernel names them
PRIOR_RECORD_PATHS = (SOURCE_COPY_REL, PLAN_COPY_REL, APPROVAL_COPY_REL, RECEIPT_REL, PREVIEW_NAME)
STAGING_MARKER_REL = STATE_DIRNAME + "/staging_marker.yml"

DECLARED_CHECKS = ("check:assessment_draft_plan_structure",
                   "check:assessment_draft_approval_structure",
                   "check:assessment_draft_package")
PRODUCED_MODES = ("initial", "revision", "recovery")

# Member names inside a draft tree must never look like answer material.
FORBIDDEN_NAME_TOKENS = ("key", "solution", "rubric", "answer", "score")

SHA256_RX = re.compile(r"^[0-9a-f]{64}$")
RECEIPT_LINEAGE_RX = re.compile(r"^receipt-\d{3}-[0-9a-f]{12}\.yml$")
# STAGED figure names. `.pdf` appears here only as the extension of a vector figure THIS kernel
# generated from a validated SVG — a caller-supplied PDF is not an admitted input format at all.
FIGURE_NAME_RX = re.compile(r"^figures/fig-\d{3}\.(?:png|jpg|pdf|tex)$")
REPORT_HEADINGS = ("## Changed files", "## Unresolved issues", "## Warnings", "## Gates",
                   "## Human-reserved decisions")
# The v0.5 run-report section, present exactly when the pinned structure sets wording budgets.
WORDING_HEADING = "## Wording"


def _report_section(report, heading):
    """The non-blank lines of one run-report section, up to the next heading; None when absent."""
    lines = report.splitlines()
    if heading not in lines:
        return None
    section = []
    for line in lines[lines.index(heading) + 1:]:
        if line.startswith("## "):
            break
        if line.strip():
            section.append(line)
    return section


def _sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _math_alternative_record_problems(record, expected):
    """Validate the new typed, closed source-order mapping without ordering foreign keys."""
    if not isinstance(record, dict):
        return ["the semantic PDF evidence records no math_alternatives mapping; the selected "
                "appearance's renderer contract requires one and it is not optional"]
    problems = []
    keys = {"note", "count", "transcriptions"}
    missing = keys - set(record)
    unknown = set(record) - keys
    if missing:
        problems.append("semantic PDF evidence math_alternatives is missing field(s) %s"
                        % sorted(missing))
    if unknown:
        # YAML admits numeric/bool keys. Compare the sets directly and sort only diagnostic
        # strings, so a mixed-key record yields findings instead of a TypeError escape.
        problems.append("semantic PDF evidence math_alternatives carries unknown field(s) %s; "
                        "the grammar is closed" % sorted(repr(key) for key in unknown))
    note = record.get("note")
    if not isinstance(note, str) or not note.strip():
        problems.append("semantic PDF evidence math_alternatives note must be non-empty text")
    count = record.get("count")
    if isinstance(count, bool) or not isinstance(count, int) or count < 0:
        problems.append("semantic PDF evidence math_alternatives count must be a non-negative "
                        "integer, not a boolean or another type")
    elif count != len(expected):
        problems.append("the semantic PDF evidence records %r formula transcription(s) but the "
                        "frozen source produces %d" % (count, len(expected)))
    transcriptions = record.get("transcriptions")
    if not isinstance(transcriptions, list) or any(
            not isinstance(value, str) or not value.strip() for value in transcriptions):
        problems.append("semantic PDF evidence math_alternatives transcriptions must be a list "
                        "of non-empty text values")
    elif transcriptions != expected:
        problems.append("the semantic PDF evidence records formula transcriptions %r but the "
                        "frozen source produces %r" % (transcriptions, expected))
    return problems


def _math_alternative_payload_problems(payload, expected, math_alt):
    """Formula invariants shared by standing evidence and its production snapshot.

    Only these source-derived fields are compared across lifecycle states. A non-reproducible
    rerender may legitimately change PDF identity and other render observations, so the existing
    lifecycle-specific whole-payload comparisons stay separate and unchanged.
    """
    observation = payload.get("observation")
    source_order = payload.get("source_order")
    if not math_alt:
        problems = []
        newer_fields = (set(observation) & {"formula_alt_texts", "formulas_with_alt"}) \
            if isinstance(observation, dict) else set()
        if newer_fields:
            problems.append("renderer contract 0.1.0 forbids formula alternative "
                            "observation field(s) %s" % sorted(newer_fields))
        if isinstance(source_order, dict) and "math_alternatives" in source_order:
            problems.append("renderer contract 0.1.0 forbids source_order.math_alternatives")
        return problems
    problems = []
    if not isinstance(observation, dict):
        problems.append("formula observations must be a mapping under renderer contract 0.2.0")
    else:
        for field in ("formulas", "formulas_with_alt"):
            count = observation.get(field)
            if isinstance(count, bool) or not isinstance(count, int) or count < 0:
                problems.append("semantic evidence %s must be a non-negative integer, "
                                "not a boolean or another type" % field)
            elif count != len(expected):
                problems.append("semantic evidence %s is %r but the frozen source emits %d "
                                "formula(s)" % (field, count, len(expected)))
        transcriptions = observation.get("formula_alt_texts")
        if not isinstance(transcriptions, list) or any(
                not isinstance(value, str) or not value.strip() for value in transcriptions):
            problems.append("formula_alt_texts must be a list of non-empty text values")
        elif transcriptions != expected:
            problems.append("formula_alt_texts does not match the frozen source transcriptions")
    recorded_alt = source_order.get("math_alternatives") \
        if isinstance(source_order, dict) else None
    problems += _math_alternative_record_problems(recorded_alt, expected)
    return problems


def _figure_blocks(document):
    """Every figure block in one validated document, in document order."""
    found = []
    for section in (document or {}).get("sections") or []:
        for item in section.get("items") or []:
            groups = [item.get("intro") or []]
            groups += [part.get("blocks") or [] for part in (item.get("parts") or [])]
            for blocks in groups:
                for block in blocks:
                    if isinstance(block, dict) and block.get("kind") == "figure":
                        found.append(block)
    return found


def _load(path, what, problems):
    try:
        record = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as exc:
        problems.append("%s is unreadable: %s" % (what, exc))
        return None
    if not isinstance(record, dict):
        problems.append("%s is not a mapping" % what)
        return None
    return record


def _is_link_like(path):
    path = Path(path)
    if path.is_symlink():
        return True
    if os.name == "nt" and path.exists():
        import stat
        attrs = os.stat(path, follow_symlinks=False).st_file_attributes
        return bool(attrs & stat.FILE_ATTRIBUTE_REPARSE_POINT)
    return False


def governed_digest(tree):
    """The byte identity of the governed inputs — the same recipe the kernel records."""
    tree = Path(tree)
    parts = []
    # the frozen grant copy is a governed input of an existing-source draft; a historical tree has
    # no such member and keeps its historical digest exactly (missing members are skipped below)
    members = [PLAN_COPY_REL, APPROVAL_COPY_REL, SOURCE_COPY_REL, TEX_REL, ACCESS_GRANT_COPY_REL]
    figures_dir = tree / FIGURES_DIRNAME
    figure_files = sorted(p.relative_to(tree).as_posix() for p in figures_dir.glob("*")) \
        if figures_dir.is_dir() else []
    for rel in [m.replace("\\", "/") for m in members] + figure_files:
        path = tree / rel
        if path.is_file():
            parts.append("%s:%s" % (rel, _sha(path)))
    return hashlib.sha256("\n".join(parts).encode("utf-8")).hexdigest()


def access_grant_binding_problems(grant_binding):
    """The SHAPE of one receipt's access_grant binding: a mapping carrying exactly
    ACCESS_GRANT_BINDING_KEYS. Empty list = well-shaped; the binding's VALUES are reconciled with
    the frozen plan and the frozen grant copy by validate_path, its only production caller. The
    key set is compared as a SET, never sorted, so a tampered or malformed receipt whose binding
    mixes key types — an integer or null key beside the expected strings, as YAML can spell —
    earns the finding instead of raising a Python ordering TypeError, and no key is coerced to
    text, so a non-string key can never pass as a binding field (V01-006 Correction C). Pure and
    file-free, so the self-test exercises this exact decision without a rendered tree."""
    if not isinstance(grant_binding, dict):
        return ["the receipt's access_grant binding must carry exactly %s (found %s, not a "
                "mapping)" % (list(ACCESS_GRANT_BINDING_KEYS), type(grant_binding).__name__)]
    if set(grant_binding) != set(ACCESS_GRANT_BINDING_KEYS):
        return ["the receipt's access_grant binding must carry exactly %s (found %s)"
                % (list(ACCESS_GRANT_BINDING_KEYS), sorted(repr(k) for k in grant_binding))]
    return []


def validate_path(root, expected_target=None, *, synthetic_visual_authority=None,
                  synthetic_existing_source_authority=None, recompose_outcome=None):
    """Everything wrong with one produced (or staged) Assessment Draft tree. Empty list = clean.
    `expected_target` names the FINAL target when validating a staging tree whose receipt already
    records its post-promotion home.

    A DRAFT FROZEN BEFORE CURR-HARNESS-V1-AUDIT-FIX-001, or before the straight quotes were paired
    (CURR-HARNESS-V1-FINAL-POLISH-001), may hold TeX that the current composition no longer writes
    (see adc.pre_audit_fix_composition and adc.pre_quote_pairing_composition). When the frozen document
    does not recompose under the current composition, the whole tree is read once more inside each
    earlier scope in turn, newest first (adc.EARLIER_COMPOSITIONS), and such a reading is the answer
    only when its recomposition reproduces the frozen document byte for byte; a reading inside a scope
    never retries; otherwise this reading's problems stand, word for word.
    `recompose_outcome`, a list, gains one boolean when THIS reading recomposed the frozen
    document: whether the composition in force reproduced it."""
    problems = []
    root = Path(root)
    if not root.is_dir():
        return ["no draft tree at %s" % root]
    for base, dirs, files in os.walk(root):
        for name in dirs + files:
            if _is_link_like(Path(base) / name):
                problems.append("the tree contains the link-backed entry %s; nothing is read "
                                "through links" % (Path(base) / name))
                return problems

    in_staging = expected_target is not None
    members = set()
    for base, dirs, files in os.walk(root):
        for name in files:
            members.add((Path(base) / name).relative_to(root).as_posix())
    for member in sorted(members):
        lowered = member.lower()
        for token in FORBIDDEN_NAME_TOKENS:
            if token in Path(lowered).name:
                problems.append("member %s carries the forbidden name token %r; a draft tree "
                                "never looks like answer material" % (member, token))

    expected = {PREVIEW_NAME, PLAN_COPY_REL, APPROVAL_COPY_REL, SOURCE_COPY_REL, TEX_REL,
                EVIDENCE_REL, RECEIPT_REL, REPORT_REL}
    expected = {m.replace("\\", "/") for m in expected}
    allowed_extra = set()
    if in_staging:
        allowed_extra.add(STAGING_MARKER_REL.replace("\\", "/"))
    receipt = _load(root / RECEIPT_REL, "the production receipt", problems)
    if receipt is None:
        return problems
    for entry in receipt.get("figures") or []:
        name = str(entry.get("name") or "")
        expected.add((STATE_DIRNAME + "/" + name).replace("\\", "/"))
    # A successor package carries ONE extra member. A historical package binds no semantic
    # evidence, does not carry the file, and is accepted with exactly its original shape.
    semantic_binding = receipt.get("semantic_pdf_evidence")
    if semantic_binding is not None:
        expected.add(SEMANTIC_EVIDENCE_REL.replace("\\", "/"))
    # An existing-source package carries ONE further member: the frozen byte-preserved copy of the
    # human access grant the production honored. A historical package carries none.
    if receipt.get("access_grant") is not None:
        expected.add(ACCESS_GRANT_COPY_REL.replace("\\", "/"))
    lineage = {m for m in members
               if m.startswith(RECEIPTS_DIRNAME.replace("\\", "/") + "/")}
    for member in sorted(lineage):
        if not RECEIPT_LINEAGE_RX.fullmatch(Path(member).name):
            problems.append("lineage member %s is not a preserved receipt" % member)
    missing = sorted(expected - members)
    unexpected = sorted(members - expected - allowed_extra - lineage)
    for member in missing:
        problems.append("expected member %s is missing" % member)
    for member in unexpected:
        problems.append("unexpected member %s; the tree inventory is closed" % member)
    if problems:
        return problems

    # --- the receipt, closed and internally bound ----------------------------------------------------
    if receipt.get("schema_type") != RECEIPT_SCHEMA:
        problems.append("receipt schema_type %r is not %s" % (receipt.get("schema_type"),
                                                              RECEIPT_SCHEMA))
    if receipt.get("kernel_version") != KERNEL_VERSION:
        problems.append("receipt kernel_version %r is not %s" % (receipt.get("kernel_version"),
                                                                 KERNEL_VERSION))
    if receipt.get("runbook") != RUNBOOK_REF:
        problems.append("receipt runbook %r is not %s" % (receipt.get("runbook"), RUNBOOK_REF))
    # THE PROVENANCE LABEL IS STATE-SENSITIVE and closed to two honest values: the historical label
    # for content model-drafted under the approved plan, and the existing-source label exactly when
    # the receipt echoes a content_origin block — which must be the frozen plan's, checked below.
    origin_declared = isinstance(receipt.get("content_origin"), dict)
    expected_label = EXISTING_SOURCE_PROVENANCE_LABEL if origin_declared else PROVENANCE_LABEL
    if receipt.get("provenance_label") != expected_label:
        problems.append("receipt provenance_label %r is not the honest %r"
                        % (receipt.get("provenance_label"), expected_label))
    if receipt.get("mode") not in PRODUCED_MODES:
        problems.append("receipt mode %r is not a producing mode" % receipt.get("mode"))
    seq = receipt.get("revision_seq")
    if isinstance(seq, bool) or not isinstance(seq, int) or seq < 1:
        problems.append("receipt revision_seq %r is not a positive integer" % (seq,))
    lineage_ref = receipt.get("revision_of")
    if lineage_ref is not None and not SHA256_RX.fullmatch(str(lineage_ref)):
        problems.append("receipt revision_of is neither null nor 64-hex")
    target_recorded = str(receipt.get("target_root") or "")
    target_want = str(expected_target if in_staging else root)
    if os.path.abspath(target_recorded) != os.path.abspath(target_want):
        problems.append("receipt records target %r but the tree's governed home is %r"
                        % (target_recorded, target_want))
    # A produced draft exists only when every compile directory was accounted for: each compile
    # owns its own cleanup and STOPS AND FLAGS rather than returning a result it could not tidy,
    # so a receipt that records residue describes a run that should never have promoted.
    residue = receipt.get("scratch_residue")
    if residue is None:
        problems.append("receipt records no scratch_residue field; a produced draft must state "
                        "that its compile working directories were accounted for")
    elif not isinstance(residue, list):
        problems.append("receipt scratch_residue %r is not a list" % (residue,))
    elif residue:
        problems.append("receipt records retained compile working directories %r; a successful "
                        "Assessment Draft leaves none, so this tree was promoted from a run that "
                        "should have refused" % (residue,))
    # The reproducibility observation is a MEASUREMENT: it may honestly be true or false, and the
    # only malformed values are the ones that are not an observation at all.
    reproducible_flag = receipt.get("pdf_reproducible")
    if not isinstance(reproducible_flag, bool):
        problems.append("receipt pdf_reproducible %r is not a real boolean; the measured "
                        "observation is recorded exactly, never coerced or defaulted"
                        % (reproducible_flag,))

    plan = _load(root / PLAN_COPY_REL, "the frozen plan", problems)
    approval = _load(root / APPROVAL_COPY_REL, "the frozen approval", problems)
    source = _load(root / SOURCE_COPY_REL, "the frozen source", problems)
    if plan is None or approval is None or source is None:
        return problems
    problems += ["frozen plan: %s" % p for p in plan_check.validate_plan(plan)]
    problems += ["frozen approval: %s" % p for p in appr_check.validate_approval(approval)]
    digest = None
    try:
        import polish_workbench as wb
        digest = wb.canonical_digest({k: v for k, v in plan.items()
                                      if not str(k).startswith("_")})
    except Exception as exc:  # pragma: no cover - import environment failure is a finding
        problems.append("the plan digest could not be recomputed: %s" % exc)
    if digest is not None:
        if approval.get("plan_digest") != digest:
            problems.append("the frozen approval binds a different plan digest than the frozen "
                            "plan re-digests to")
        if receipt.get("plan_digest") != digest:
            problems.append("the receipt binds a different plan digest than the frozen plan")
        if source.get("plan_digest") != digest:
            problems.append("the frozen source binds a different plan digest than the frozen plan")
    if approval.get("approval_id") != receipt.get("approval_id"):
        problems.append("receipt and approval disagree on the approval id")
    for field, value in (("course_title", plan.get("course", {}).get("title")),
                         ("assessment_title", plan.get("assessment", {}).get("title")),
                         ("assessment_family", plan.get("assessment", {}).get("family"))):
        if receipt.get(field) != value:
            problems.append("receipt %s %r disagrees with the frozen plan" % (field,
                                                                              receipt.get(field)))

    # --- the existing-source successor: lineage echo, frozen grant, and activation, RECONCILED ------
    # STRUCTURAL EVIDENCE ONLY. A frozen in-package grant copy proves what this production HONORED;
    # it creates and authenticates no authority — the governed caller re-reads and re-validates the
    # live external grant (and the run-supplied prior root) before every operation that depends on
    # them, and this standalone check never claims to have done so.
    plan_origin = plan.get("content_origin")
    grant_binding = receipt.get("access_grant")
    observation = receipt.get("prior_root_observation")
    if plan_origin is None:
        for key in ("content_origin", "access_grant", "prior_root_observation"):
            if receipt.get(key) is not None:
                problems.append("the receipt carries %s but the frozen plan declares no "
                                "content_origin; evidence never outruns the plan" % key)
    else:
        if receipt.get("content_origin") != plan_origin:
            problems.append("the receipt's content_origin echo is not the frozen plan's block")
        authority_root = synthetic_existing_source_authority or ROOT
        problems += ["existing-source activation: %s" % p
                     for p in plan_check.existing_source_authority_problems(plan_origin,
                                                                            authority_root)]
        binding_problems = access_grant_binding_problems(grant_binding)
        if binding_problems:
            problems += binding_problems
        else:
            frozen = root / ACCESS_GRANT_COPY_REL
            if not frozen.is_file():
                problems.append("the frozen access grant copy is missing")
            else:
                frozen_sha = _sha(frozen)
                if frozen_sha != plan_origin.get("access_grant_sha256"):
                    problems.append("the frozen access grant copy does not hash to the digest the "
                                    "frozen plan bound")
                if grant_binding.get("sha256") != plan_origin.get("access_grant_sha256") or \
                        grant_binding.get("frozen_sha256") != frozen_sha:
                    problems.append("the receipt's access_grant binding does not agree with the "
                                    "frozen plan and the frozen copy")
                if grant_binding.get("ref") != plan_origin.get("access_grant_ref"):
                    problems.append("the receipt's access_grant ref is not the plan's "
                                    "access_grant_ref")
                if str(grant_binding.get("frozen_ref") or "").replace("\\", "/") != \
                        ACCESS_GRANT_COPY_REL:
                    problems.append("the receipt's frozen_ref is not the frozen grant member")
                grant_record = _load(frozen, "the frozen access grant copy", problems)
                if grant_record is not None:
                    problems += ["frozen access grant: %s" % p
                                 for p in access_check.validate_grant_record(
                                     grant_record, content_refs=PRIOR_RECORD_PATHS)]
                    if grant_record.get("grant_id") != grant_binding.get("grant_id"):
                        problems.append("the receipt's access_grant grant_id is not the frozen "
                                        "grant's")
                    if grant_record.get("private_root_identity") != \
                            plan_origin.get("private_root_identity"):
                        problems.append("the frozen grant's private_root_identity is not the "
                                        "frozen plan's")
        if not isinstance(observation, dict):
            problems.append("the receipt carries no prior_root_observation")
        else:
            if not str(observation.get("observed_root") or "").strip():
                problems.append("prior_root_observation.observed_root is missing")
            if not SHA256_RX.fullmatch(str(observation.get("private_root_fingerprint") or "")):
                problems.append("prior_root_observation.private_root_fingerprint is not 64-hex")
            verified = observation.get("records_verified")
            bound = {SOURCE_COPY_REL: plan_origin.get("prior_source_sha256"),
                     APPROVAL_COPY_REL: plan_origin.get("prior_approval_sha256"),
                     RECEIPT_REL: plan_origin.get("prior_receipt_sha256"),
                     PREVIEW_NAME: plan_origin.get("prior_pdf_sha256")}
            entries = [e for e in (verified or []) if isinstance(e, dict)] \
                if isinstance(verified, list) else []
            if sorted(str(e.get("path")) for e in entries) != sorted(PRIOR_RECORD_PATHS):
                problems.append("prior_root_observation.records_verified does not cover exactly "
                                "the prior records %s" % list(PRIOR_RECORD_PATHS))
            else:
                for entry in entries:
                    want = bound.get(str(entry.get("path")))
                    if want is not None and entry.get("sha256") != want:
                        problems.append("prior_root_observation records %s at a digest the frozen "
                                        "plan does not bind" % entry.get("path"))

    # --- a location-free historical response block is corroborated, never trusted -----------------
    # The structural checker recognizes the claim from the plan's own resolution fields; this
    # independent recheck additionally re-reads the nominated epoch record from disk and requires
    # the exact admitted historical path-and-digest pair before accepting missing location fields.
    response_block = plan.get("response") if isinstance(plan.get("response"), dict) else {}
    if "location" not in response_block and "location_resolution" not in response_block:
        problems += ["historical epoch claim: %s" % p
                     for p in plan_check.corroborate_pre_location_epoch(plan, ROOT)]

    # --- profile pins re-resolve and the source revalidates against them ----------------------------
    anatomy, pin_problems = plan_check.resolve_pin("document_structure",
                                                   plan.get("document_structure"), ROOT)
    problems += pin_problems
    style, pin_problems = plan_check.resolve_pin("pdf_appearance", plan.get("pdf_appearance"),
                                                 ROOT)
    problems += pin_problems
    if anatomy is None or style is None:
        return problems
    # the renderer posture comes from the resolved appearance RECORD, never from its id
    semantic_block = adc.semantic_renderer(style.get("record"))
    if source.get("schema_type") != SOURCE_SCHEMA:
        problems.append("frozen source schema_type %r is not %s" % (source.get("schema_type"),
                                                                    SOURCE_SCHEMA))
    document = source.get("document")
    # the approved plan's RESOLVED response decisions, not the untouched profile mapping, are what
    # the draft was produced under, so the independent recheck must judge it the same way
    try:
        effective = adc.effective_anatomy(anatomy["params"], plan.get("response"))
    except adc.AssessmentDraftError as exc:
        problems.append("the approved plan's response arrangement does not resolve: %s" % exc)
        return problems
    try:
        item_count = adc.validate_document(document, effective,
                                           semantic=semantic_block is not None)
    except adc.AssessmentDraftError as exc:
        problems.append("the frozen source no longer validates against the pinned structure: %s"
                        % exc)
        return problems
    if item_count != plan.get("expectations", {}).get("item_count"):
        problems.append("the frozen source carries %d item(s) but the approved plan expects %r"
                        % (item_count, plan.get("expectations", {}).get("item_count")))
    if receipt.get("item_count") != item_count:
        problems.append("the receipt records a different item count than the source carries")

    # --- the TeX recomposes byte-for-byte -----------------------------------------------------------
    normalized = adc.normalize_for_render(document, effective)
    expected_marks = adc.expected_marks(normalized, effective)
    title_lines = adc.compose_title_lines(plan.get("course", {}),
                                          plan.get("assessment", {}).get("title", ""),
                                          style["params"])
    try:
        if semantic_block is None:
            recomposed, figure_inventory = adc.build_document_tex(title_lines, normalized,
                                                                  effective, style["params"])
        else:
            recomposed, figure_inventory = adc.build_document_tex(
                title_lines, normalized, effective, style["params"], semantic=semantic_block,
                document_title=" ".join(str(line) for line in title_lines).strip(),
                plan_digest=digest)
    except adc.AssessmentDraftError as exc:
        problems.append("the frozen source no longer composes: %s" % exc)
        return problems
    frozen_tex = (root / TEX_REL).read_text(encoding="utf-8")
    if recompose_outcome is not None:
        recompose_outcome.append(recomposed == frozen_tex)
    if recomposed != frozen_tex and not adc.pre_quote_pairing_composition_active():
        for earlier_scope in adc.EARLIER_COMPOSITIONS:
            earlier_outcome = []
            with adc.earlier_composition(earlier_scope):
                earlier = validate_path(
                    root, expected_target, synthetic_visual_authority=synthetic_visual_authority,
                    synthetic_existing_source_authority=synthetic_existing_source_authority,
                    recompose_outcome=earlier_outcome)
            if earlier_outcome == [True]:
                return earlier
    if recomposed != frozen_tex:
        problems.append("the frozen document does not recompose byte-for-byte from the frozen "
                        "source; the governed inputs drifted")
    tex_sha = hashlib.sha256(frozen_tex.encode("utf-8")).hexdigest()
    if receipt.get("tex_sha256") != tex_sha:
        problems.append("the receipt's document digest does not match the frozen document")

    recorded_figures = receipt.get("figures") or []
    if len(recorded_figures) != len(figure_inventory):
        problems.append("the receipt records %d figure(s) but the source composes %d"
                        % (len(recorded_figures), len(figure_inventory)))
    else:
        for recorded, expected_entry in zip(recorded_figures, figure_inventory):
            for field in ("name", "source", "format", "sha256"):
                if recorded.get(field) != expected_entry.get(field):
                    problems.append("figure record %r disagrees with the composed inventory on %s"
                                    % (recorded.get("name"), field))
            if not FIGURE_NAME_RX.fullmatch(str(recorded.get("name") or "")):
                problems.append("figure name %r is not a generated destination"
                                % recorded.get("name"))
            staged = root / STATE_DIRNAME / str(recorded.get("name") or "")
            if not staged.is_file():
                problems.append("staged figure %s is missing" % recorded.get("name"))
            elif recorded.get("staged_sha256") and _sha(staged) != recorded.get("staged_sha256"):
                problems.append("staged figure %s does not hash to its recorded staged digest"
                                % recorded.get("name"))

    if plan.get("visual_contract") is not None:
        authority_root = synthetic_visual_authority or ROOT
        problems += ["package reconciliation: %s" % p for p in vis.authority_problems(
            plan["visual_contract"], authority_root, is_link=art._is_link_like)]
        stimuli = plan.get("visual_stimuli") or []
        problems += vis.content_reconciliation_problems(document, stimuli,
                                                        "package reconciliation:")
        source_digests = {str(s.get("source_id")): {str(s.get("sha256"))}
                          for s in plan.get("public_sources") or []
                          if isinstance(s, dict) and s.get("access") == "local_file"}
        problems += vis.relationship_problems(stimuli, source_digests,
                                              "package reconciliation:")
        review = receipt.get("visual_stimulus_review")
        expected_stimuli = [str(s.get("stimulus_id")) for s in stimuli]
        if not isinstance(review, dict) \
                or review.get("limits") != vis.pending_review_statement() \
                or review.get("stimuli") != expected_stimuli:
            problems.append("the receipt does not record the five rendered-review limits "
                            "as pending human review for exactly the planned stimuli; "
                            "work not performed is named, never omitted and never "
                            "reported passed")
    elif receipt.get("visual_stimulus_review") is not None:
        problems.append("the receipt carries a visual-stimulus review block but the frozen "
                        "plan declares no visual contract; evidence never outruns the plan")
    else:
        problems += vis.legacy_content_problems(document, "package reconciliation:")

    if receipt.get("governed_digest") != governed_digest(root):
        problems.append("the receipt's governed digest does not match the tree; the governed "
                        "inputs were altered after production")

    # --- layout evidence reconciles against the RENDERED bytes --------------------------------------
    evidence = _load(root / EVIDENCE_REL, "the layout evidence", problems)
    if evidence is None:
        return problems
    if evidence.get("schema_type") != EVIDENCE_SCHEMA:
        problems.append("layout evidence schema_type %r is not %s"
                        % (evidence.get("schema_type"), EVIDENCE_SCHEMA))
    pdf_path = root / PREVIEW_NAME
    actual_pdf = _sha(pdf_path)
    if evidence.get("pdf_sha256") != actual_pdf:
        problems.append("the preview's bytes do not hash to the layout evidence's recorded "
                        "digest; the PDF was altered outside the lifecycle")
    # --- the reproducibility observations and PDF digests, STATE-SENSITIVELY ------------------------
    # The evidence's observation is the LATEST render's measurement and the receipt's is the
    # PRODUCTION's. IN STAGING (expected_target given) the tree under check IS the one render
    # result being considered for promotion, so receipt, evidence, and candidate PDF must all
    # describe each other exactly — when the observation is True and when it is False alike: a
    # False observation only means the SECOND independent compile differed; the receipt still
    # records the first compile's PDF, which is the staged preview, so a False observation never
    # makes the receipt digest optional. ON A STANDING TREE the two records are equal at
    # production and legitimately divergent after a governed draft-render under a
    # non-reproducible production, so the evidence binds the current preview unconditionally
    # (checked above) while the receipt's digest binds it exactly when the receipt claims a
    # byte-reproducible production — the one claim the rerender lifecycle itself pins by
    # refusing a differing rebuild. Governed operations corroborate the standing receipt's bytes
    # against the approval ledger before trusting it; this standalone check never claims to
    # authenticate that external ledger. In every state, both digests must be lowercase 64-hex
    # and both observations real booleans.
    receipt_digest = receipt.get("pdf_sha256")
    if not isinstance(receipt_digest, str) or not SHA256_RX.fullmatch(receipt_digest):
        problems.append("receipt pdf_sha256 %r is not a lowercase 64-hex SHA-256 digest"
                        % (receipt_digest,))
    evidence_digest = evidence.get("pdf_sha256")
    if not isinstance(evidence_digest, str) or not SHA256_RX.fullmatch(evidence_digest):
        problems.append("layout evidence pdf_sha256 %r is not a lowercase 64-hex SHA-256 digest"
                        % (evidence_digest,))
    evidence_flag = evidence.get("pdf_reproducible")
    if not isinstance(evidence_flag, bool):
        problems.append("layout evidence pdf_reproducible %r is not a real boolean"
                        % (evidence_flag,))
    if in_staging:
        if receipt_digest != actual_pdf:
            problems.append("staging: the receipt's pdf_sha256 does not hash to the candidate "
                            "preview; before promotion the receipt, evidence, and PDF must "
                            "describe ONE render result, whether the observation is true or "
                            "false")
        if isinstance(reproducible_flag, bool) and isinstance(evidence_flag, bool) \
                and reproducible_flag != evidence_flag:
            problems.append("staging: receipt and layout evidence disagree on the measured "
                            "reproducibility observation; before promotion both records "
                            "describe ONE render result")
    elif receipt.get("pdf_reproducible") is True and receipt_digest != actual_pdf:
        problems.append("the recorded production was byte-reproducible but the standing preview "
                        "does not hash to the receipt; the PDF drifted outside the lifecycle")
    if evidence.get("rendered_text_screening") != "clean":
        problems.append("the layout evidence does not record a clean rendered-text screening")

    # --- successor packages: the semantic evidence is required and RE-DERIVED from the PDF ------
    # The declaration is never taken on trust. The record's own digest must match what the
    # receipt bound, and every structural claim is re-read from the standing preview's bytes, so
    # a hand-edited evidence file or a swapped PDF cannot pass.
    expects_semantic = semantic_block is not None
    if expects_semantic and semantic_binding is None:
        problems.append("the pinned PDF appearance carries a semantic renderer but the receipt "
                        "binds no semantic PDF evidence; a successor draft records its mechanical "
                        "structure or it is not a successor draft")
    if not expects_semantic and semantic_binding is not None:
        problems.append("the receipt binds semantic PDF evidence but the pinned appearance has "
                        "no semantic renderer; evidence never outruns the selected renderer")
    if semantic_binding is not None and not isinstance(semantic_binding, dict):
        problems.append("receipt semantic_pdf_evidence is not a mapping; malformed evidence "
                        "is refused, never narrowed")
        return problems
    if semantic_binding is not None and expects_semantic:
        semantic_path = root / SEMANTIC_EVIDENCE_REL
        semantic_record = _load(semantic_path, "the semantic PDF evidence", problems)
        if semantic_record is None:
            return problems
        # Read ONCE, here, at first need. The production-snapshot cross-check below compares
        # against both of these BEFORE the standing-record checks further down reach them, so
        # binding them at first validation instead of first need left the cross-check reading
        # names that did not exist yet. Each is still VALIDATED at its own place below.
        #
        # THE SHAPE IS CHECKED BEFORE ANY KEY IS READ. `toolchain` is data on disk, so a receipt
        # can carry a truthy NON-mapping there — a string, a list — and `.get()` on it raises
        # AttributeError: a traceback where a package FINDING belongs. A missing block is the
        # same defect from the other side, since every produced receipt records one. The finding
        # is appended FIRST and a safe empty mapping substituted after, so the reconciliation
        # below still runs and reports every other problem in the same pass.
        receipt_toolchain = receipt.get("toolchain")
        if not isinstance(receipt_toolchain, dict):
            problems.append("the production receipt's toolchain is not a mapping (%s); a "
                            "malformed or missing toolchain is refused, never narrowed"
                            % type(receipt_toolchain).__name__)
            receipt_toolchain = {}
        run_local = semantic_record.get("run_local")
        if semantic_record.get("schema_type") != SEMANTIC_EVIDENCE_SCHEMA:
            problems.append("semantic PDF evidence schema_type %r is not %s"
                            % (semantic_record.get("schema_type"), SEMANTIC_EVIDENCE_SCHEMA))
        # STATE-SENSITIVE, exactly like the receipt-to-preview digest rule above. IN STAGING
        # the receipt and the evidence describe ONE render result and must agree exactly. On a
        # STANDING tree a governed rerender legitimately replaces both the preview and this
        # record, so the receipt digest binds only when the receipt claims the production was
        # byte-reproducible. The record must ALWAYS describe the standing preview, which the
        # unconditional pdf_sha256 comparison below enforces.
        # The digest binds the IMMUTABLE portion of the record, never the whole file. The
        # excluded run_local block records where THIS run found the toolchain, and a
        # byte-identical toolchain moved to a different absolute path must not invalidate a
        # governed rerender — while any change to what the render actually is still breaks this.
        if in_staging or receipt.get("pdf_reproducible") is True:
            try:
                standing_digest = adc.semantic_immutable_digest(semantic_record)
            except adc.AssessmentDraftError as exc:
                problems.append("the semantic PDF evidence has no usable immutable portion: %s"
                                % exc)
                standing_digest = None
            if standing_digest is not None \
                    and standing_digest != semantic_binding.get("immutable_sha256"):
                problems.append("the semantic PDF evidence's immutable portion does not hash to "
                                "the digest the receipt bound; the record was altered outside "
                                "the lifecycle")
        # identity, unlike the absolute root, MUST match the receipt: relocation is permitted,
        # rendering through a different toolchain identity is not
        if semantic_record.get("toolchain_identity") != semantic_binding.get("toolchain_identity"):
            problems.append("the semantic PDF evidence and the receipt disagree on the toolchain "
                            "IDENTITY; an absolute root may move, an identity may not")

        # --- the PRODUCTION snapshot: immutable shape, identity and Formula invariants -----
        # The receipt is never rewritten, so this is what was true at production. It stays
        # recoverable after a governed rerender has legitimately replaced the standing record.
        production = semantic_binding.get("production_immutable")
        if not isinstance(production, dict):
            problems.append("the receipt carries no recoverable production semantic evidence")
        else:
            missing_production = [k for k in adc.SEMANTIC_IMMUTABLE_KEYS if k not in production]
            extra_production = sorted(set(production) - set(adc.SEMANTIC_IMMUTABLE_KEYS))
            if missing_production or extra_production:
                problems.append("the receipt's production semantic snapshot is not exactly the "
                                "canonical immutable payload (missing %s, unknown %s)"
                                % (missing_production, extra_production))
            else:
                try:
                    production_digest = adc.semantic_immutable_digest(production)
                except adc.AssessmentDraftError as exc:
                    production_digest = None
                    problems.append("the receipt's production semantic snapshot does not "
                                    "canonicalize: %s" % exc)
                if production_digest is not None \
                        and production_digest != semantic_binding.get("immutable_sha256"):
                    problems.append("the receipt's production semantic snapshot does not hash to "
                                    "the immutable digest the receipt itself binds")
            # the snapshot must agree with the receipt it travels inside
            for field, expected, what in (
                    ("pdf_sha256", receipt.get("pdf_sha256"), "PDF digest"),
                    ("renderer", receipt_toolchain.get("renderer"), "renderer"),
                    ("engine", receipt_toolchain.get("engine"), "engine"),
                    ("toolchain_identity", semantic_binding.get("toolchain_identity"),
                     "toolchain identity"),
                    ("declared_document_language", semantic_block.get("document_language"),
                     "declared language")):
                if production.get(field) != expected:
                    problems.append("the receipt's production semantic snapshot disagrees with "
                                    "the production receipt on the %s" % what)
        production_run_local = semantic_binding.get("production_run_local")
        if not isinstance(production_run_local, dict):
            problems.append("the receipt carries no production run-local observation")
        else:
            for field in SEMANTIC_RUN_LOCAL_KEYS:
                value = production_run_local.get(field)
                if field == "effective_resolution":
                    if not isinstance(value, list) or not value:
                        problems.append("the receipt's production run_local.effective_resolution "
                                        "is not a non-empty list")
                elif not isinstance(value, str) or not value.strip():
                    problems.append("the receipt's production run_local.%s is missing or not text"
                                    % field)
        # IN STAGING nothing has been rerendered yet, so the standing record IS the production
        # record and must equal both snapshots exactly.
        if in_staging and isinstance(production, dict):
            try:
                standing_payload = adc.semantic_immutable_payload(semantic_record)
            except adc.AssessmentDraftError:
                standing_payload = None
            if standing_payload is not None and standing_payload != production:
                problems.append("staging: the standing semantic evidence is not identical to the "
                                "receipt's production snapshot; before promotion they describe "
                                "ONE render result")
            if isinstance(run_local, dict) and isinstance(production_run_local, dict) \
                    and run_local != production_run_local:
                problems.append("staging: the standing run-local observation differs from the "
                                "receipt's production run-local snapshot")
        if semantic_record.get("pdf_sha256") != actual_pdf:
            problems.append("the semantic PDF evidence binds a different PDF than the standing "
                            "preview")
        if not isinstance(semantic_record.get("limitations"), list) or \
                len(semantic_record.get("limitations") or []) < 5:
            problems.append("the semantic PDF evidence does not carry its honest limitations")
        # The observation SHAPE is decided by the pinned appearance's own validated renderer
        # contract, never by what the package happens to have recorded. A package cannot escape
        # the formula-alternative checks by omitting the fields, and a historical package is
        # never asked for observations its contract never promised.
        math_alt = adc.semantic_math_alt(semantic_block)
        try:
            observed = pdfsem.read_semantics(pdf_path.read_bytes(), math_alt=math_alt)
        except pdfsem.PdfSemanticsError as exc:
            problems.append("the standing preview could not be re-read for structure evidence: %s"
                            % exc)
            return problems
        if observed.get("conformance_claims"):
            problems.append("the standing preview asserts PDF/UA or PDF/A conformance (%s); this "
                            "kernel claims no standard"
                            % ", ".join(observed["conformance_claims"]))
        # The RECORD is corroborated too: a hand-edited evidence file that asserts a standard the
        # bytes do not carry is exactly the fabrication this check exists to catch.
        #
        # The field map follows the IMMUTABLE/run_local split. `engine_version` and the observed
        # root live inside run_local and are validated there; requiring them at the top level
        # would demand duplicate path fields the record deliberately no longer carries.
        for field in adc.SEMANTIC_IMMUTABLE_KEYS:
            if semantic_record.get(field) in (None, "", [], {}):
                problems.append("the semantic PDF evidence is missing required immutable field %r"
                                % field)
        if semantic_record.get("pdf_ref") != PREVIEW_NAME:
            problems.append("the semantic PDF evidence names preview %r, not %r"
                            % (semantic_record.get("pdf_ref"), PREVIEW_NAME))
        if semantic_record.get("renderer") != receipt_toolchain.get("renderer"):
            problems.append("the semantic PDF evidence and the receipt disagree on the "
                            "renderer identity")
        if semantic_record.get("engine") != receipt_toolchain.get("engine"):
            problems.append("the semantic PDF evidence and the receipt disagree on the engine")
        # the language the record declares is the one the PROFILE selected and the SOURCE declared
        if semantic_record.get("declared_document_language") != semantic_block.get(
                "document_language"):
            problems.append("the semantic PDF evidence declares language %r but the pinned "
                            "appearance selects %r"
                            % (semantic_record.get("declared_document_language"),
                               semantic_block.get("document_language")))
        if isinstance(document, dict) \
                and document.get("document_language") != semantic_block.get("document_language"):
            problems.append("the frozen source declares language %r but the pinned appearance "
                            "selects %r" % (document.get("document_language"),
                                            semantic_block.get("document_language")))

        # --- the exact run-local shape -----------------------------------------------------
        # Required, typed, and never merged back into the top level: this is where an absolute
        # root legitimately differs between runs.
        if not isinstance(run_local, dict):
            problems.append("the semantic PDF evidence carries no run_local observation mapping; "
                            "the root a render actually used is recorded, never dropped")
        else:
            for field in SEMANTIC_RUN_LOCAL_KEYS:
                value = run_local.get(field)
                if field == "effective_resolution":
                    if not isinstance(value, list) or not value:
                        problems.append("semantic PDF evidence run_local.effective_resolution is "
                                        "not a non-empty list")
                elif not isinstance(value, str) or not value.strip():
                    problems.append("semantic PDF evidence run_local.%s is missing or not text"
                                    % field)
            unknown = sorted(set(run_local) - set(SEMANTIC_RUN_LOCAL_KEYS) - {"note"})
            if unknown:
                problems.append("semantic PDF evidence run_local carries unknown field(s) %s; the "
                                "run-local grammar is closed" % unknown)
        recorded = semantic_record.get("observation")
        if not isinstance(recorded, dict):
            problems.append("the semantic PDF evidence carries no observation mapping")
            return problems
        # every structural claim is corroborated against the bytes, not merely re-read
        # EVERY observed field is compared. Naming a subset would leave the unnamed ones —
        # conformance_claims among them — recorded but uncorroborated.
        uncorroborated = sorted(set(observed) - set(recorded))
        if uncorroborated:
            problems.append("the semantic PDF evidence records no value for %s"
                            % ", ".join(uncorroborated))
        for field in sorted(observed):
            if recorded.get(field) != observed.get(field):
                problems.append("semantic evidence %r (%r) does not match the standing preview "
                                "(%r)" % (field, recorded.get(field), observed.get(field)))
        # the SUBSTANTIVE floor: a successor draft that is not actually tagged is not a
        # successor draft, whatever its records say
        if not observed.get("marked") or not observed.get("struct_tree_root"):
            problems.append("the standing preview is not a tagged PDF; the selected appearance "
                            "renders tagged documents, so an untagged preview refuses")
        if observed.get("language") != semantic_record.get("declared_document_language"):
            problems.append("the preview declares language %r but the evidence records %r"
                            % (observed.get("language"),
                               semantic_record.get("declared_document_language")))
        if not observed.get("fonts_all_embedded"):
            problems.append("the standing preview carries a font that is not embedded")
        figures_declared = sum(
            1 for block in _figure_blocks(document)
            if not block.get("decorative"))
        if observed.get("figures_with_alt") != figures_declared:
            problems.append("the preview carries %d figure(s) with alternative text but the "
                            "source declares %d informative figure(s)"
                            % (observed.get("figures_with_alt"), figures_declared))
        if math_alt:
            # --- the SUBSTANTIVE formula floor, corroborated against the actual PDF bytes -------
            # Not a count and not a search of the composed TeX. The expected transcriptions are
            # recomputed HERE from the frozen source, and compared position by position with the
            # alternatives read back out of the rendered Formula elements. That is what catches a
            # description that is missing, blank, reworded, or attached to the WRONG formula: a
            # swap leaves the count and the multiset intact and only the ORDER wrong.
            try:
                # read in the pinned anatomy's mathematics edition (v0.5), as the kernel read them
                with adc.math_edition_scope(effective):
                    expected_alternatives = [described for _notation, described
                                             in adc.document_math_alternatives(document)]
            except adc.AssessmentDraftError as exc:
                problems.append("the frozen source's formula transcriptions cannot be derived: %s"
                                % exc)
                expected_alternatives = None
            if expected_alternatives is not None:
                actual_alternatives = observed.get("formula_alt_texts")
                if not isinstance(actual_alternatives, list):
                    problems.append("the standing preview could not be read for formula "
                                    "alternative text")
                elif actual_alternatives != expected_alternatives:
                    problems.append(
                        "the preview's Formula alternative text does not match the source: the "
                        "frozen source describes %d formula(s) as %r and the preview's Formula "
                        "elements read %r"
                        % (len(expected_alternatives), expected_alternatives,
                           actual_alternatives))
                if observed.get("formulas") != len(expected_alternatives):
                    problems.append("the preview carries %r Formula element(s) but the frozen "
                                    "source emits %d expression(s)"
                                    % (observed.get("formulas"), len(expected_alternatives)))
                if observed.get("formulas_with_alt") != len(expected_alternatives):
                    problems.append("%r of the preview's Formula element(s) carry a non-blank "
                                    "alternative but the frozen source emits %d expression(s); "
                                    "the selected appearance promises one on every formula"
                                    % (observed.get("formulas_with_alt"),
                                       len(expected_alternatives)))
        else:
            expected_alternatives = None
        # The immutable production snapshot owes the SAME version/type/source invariants even
        # when a legitimate non-reproducible rerender makes its digest differ from standing
        # evidence. Never turn that permitted identity difference into an unvalidated snapshot.
        if not math_alt or expected_alternatives is not None:
            for label, payload in (("standing semantic evidence", semantic_record),
                                   ("production semantic snapshot", production)):
                if isinstance(payload, dict):
                    problems.extend("%s: %s" % (label, finding) for finding in
                                    _math_alternative_payload_problems(
                                        payload, expected_alternatives, math_alt))
    if evidence.get("expected_marks") != expected_marks:
        problems.append("the recorded expected-mark inventory no longer matches the source")
    marks = evidence.get("marks")
    n_pages = evidence.get("n_pages")
    if isinstance(n_pages, bool) or not isinstance(n_pages, int) or n_pages < 1:
        problems.append("layout evidence n_pages %r is not a positive integer" % (n_pages,))
        return problems
    if receipt.get("n_pages") != n_pages:
        problems.append("receipt and layout evidence disagree on the page count")
    if not isinstance(marks, dict) or not marks:
        problems.append("layout evidence carries no marks")
        return problems
    typed_marks = {}
    for mark_id, info in marks.items():
        if not isinstance(info, dict) or sorted(info) != sorted(("page", "x_sp", "y_sp")) or \
                any(isinstance(info[k], bool) or not isinstance(info[k], int) for k in info):
            problems.append("layout mark %r is malformed; malformed evidence is refused, never "
                            "narrowed" % mark_id)
            return problems
        typed_marks[str(mark_id)] = info
    warnings = evidence.get("log_warnings")
    if not isinstance(warnings, list):
        problems.append("layout evidence log_warnings is not a list")
        return problems
    margin = evidence.get("margin_in")
    if margin != style["params"].get("margin_in"):
        problems.append("layout evidence margin %r disagrees with the pinned appearance" % margin)
    layout_problems = adc.validate_layout_marks(typed_marks, expected_marks, n_pages,
                                                float(style["params"]["margin_in"]),
                                                [w for w in warnings if isinstance(w, dict)])
    layout_problems += adc.keep_together_problems(typed_marks, effective, document=normalized)
    layout_problems += adc.right_margin_problems(typed_marks, style["params"],
                                                 float(style["params"]["margin_in"]), warnings)
    problems += ["rendered layout: %s" % p for p in layout_problems]

    # --- the rendered text re-screens clean, with the human names forbidden -------------------------
    if not pdf_programs.find("pdftotext"):
        problems.append("validating a draft tree requires pdftotext; the rendered-text screening "
                        "is part of this check and was NOT performed")
        return problems
    try:
        pages = adc.pdf_text_pages(pdf_path)
        adc.scan_rendered_text(pages, forbidden_names=(approval.get("approved_by"),
                                                       approval.get("recorded_by")))
        with adc.math_edition_scope(effective):
            adc.scan_accessible_strings(document,
                                        (approval.get("approved_by"),
                                         approval.get("recorded_by")),
                                        math_alt=adc.semantic_math_alt(semantic_block))
    except adc.AssessmentDraftError as exc:
        problems.append("the rendered preview does not re-screen clean: %s" % exc)
        return problems
    if len(pages) != n_pages:
        problems.append("the preview extracts %d page(s) but the evidence records %d"
                        % (len(pages), n_pages))
    problems += ["rendered layout: %s" % p
                 for p in adc.unanchored_page_problems(pages, style["params"])]

    # --- check accounting closes --------------------------------------------------------------------
    rows = receipt.get("checks")
    if not isinstance(rows, list):
        problems.append("receipt checks is not a list")
    else:
        for row in rows:
            if not isinstance(row, dict) or row.get("status") != "passed_automated" or \
                    row.get("errors") != [] or row.get("check") not in DECLARED_CHECKS:
                problems.append("receipt check row %r is not a clean discharge of a declared "
                                "check" % (row,))
        findings, _ledger = acct.reconcile(DECLARED_CHECKS, rows)
        problems += ["check accounting: %s" % f for f in findings]

    authority = receipt.get("authority_source")
    if not isinstance(authority, dict) or sorted(authority) != sorted(
            ("input_root", "approval_ref", "plan_ref", "summary_ref")) or \
            not all(str(authority.get(k) or "").strip() for k in authority):
        problems.append("receipt authority_source does not bind the canonical input world")

    report_path = root / REPORT_REL
    report = report_path.read_text(encoding="utf-8")
    for heading in REPORT_HEADINGS:
        if heading not in report:
            problems.append("the run report is missing its %r section" % heading)
    # v0.5 wording: the report's Wording section must be exactly the measures recomputed from the
    # frozen source under the pinned structure, and a structure without wording budgets carries
    # no such section. A report this check cannot reconcile with the source is not passed.
    try:
        expected_wording = adc.wording_report_lines(document, effective)
    except adc.AssessmentDraftError as exc:
        problems.append("the frozen source's wording measures cannot be derived: %s" % exc)
    else:
        found_wording = _report_section(report, WORDING_HEADING)
        if expected_wording is None and found_wording is not None:
            problems.append("the run report carries a Wording section, but the pinned document "
                            "structure sets no wording budgets")
        elif expected_wording is not None and found_wording != expected_wording:
            problems.append("the run report's Wording section does not match the wording "
                            "measured from the frozen source under the pinned structure")
    limitations = receipt.get("limitations")
    if not isinstance(limitations, list) or len(limitations) < 3:
        problems.append("the receipt records no honest limitations")
    return problems


# =====================================================================================================
FIXDIR = os.path.join(ROOT, "examples", "assessment_draft_fixtures", "evidence_cases")


def _run_case(record, name):
    """Dispatch one evidence-case fixture by schema_type. Returns the error string or None."""
    schema = record.get("schema_type")
    try:
        if schema == "assessment_draft_math_case":
            # `math_vocabulary` (v0.5) names the edition a case is translated in; absent is the
            # closed core, so every case written before the edition tests exactly what it tested
            if "math_vocabulary" in record:
                with adc.math_edition_scope({"math_vocabulary": record["math_vocabulary"]}):
                    tex = adc.translate_math(record.get("notation"), "case")
            else:
                tex = adc.translate_math(record.get("notation"), "case")
            expect = record.get("expect_tex")
            if expect is not None and tex != expect:
                return "translated %r, expected %r" % (tex, expect)
        elif schema == "assessment_draft_text_case":
            adc.student_text(record.get("text"), "case", limit=2000)
        elif schema == "assessment_draft_source_case":
            # `semantic: true` exercises the successor grammar; absent is the historical grammar,
            # so every case written before the successor keeps testing exactly what it tested
            adc.validate_document(record.get("document"), record.get("anatomy_params"),
                                  semantic=bool(record.get("semantic")))
        elif schema == "assessment_draft_semantic_renderer_case":
            problems = adc.semantic_renderer_errors(record.get("semantic_renderer"))
            expect = record.get("expect_problem_contains")
            if expect:
                if not any(expect in p for p in problems):
                    return "expected a renderer problem containing %r, found %s" % (expect, problems)
            elif problems:
                return "clean renderer case produced %s" % problems
            return None
        elif schema == "assessment_draft_tikz_case":
            body = adc.svg_to_tikz_bytes(str(record.get("svg") or "").encode("utf-8"), "case")
            for token in record.get("expect_contains") or []:
                if token.encode("utf-8") not in body:
                    return "converted TikZ body does not contain %r" % token
            for token in record.get("expect_absent") or []:
                if token.encode("utf-8") in body:
                    return "converted TikZ body unexpectedly contains %r" % token
        elif schema == "assessment_draft_figure_case":
            adc.svg_to_pdf_bytes(str(record.get("svg") or "").encode("utf-8"), "case")
        elif schema == "assessment_draft_pdf_asset_case":
            asset = os.path.join(ROOT, "examples", "assessment_draft_fixtures",
                                 *str(record.get("asset") or "").split("/"))
            adc.validate_figure_asset(asset, record.get("format"), record.get("sha256"), "case")
        elif schema == "assessment_draft_layout_case":
            found = adc.validate_layout_marks(record.get("marks"), record.get("expected_marks"),
                                              record.get("n_pages"), record.get("margin_in"),
                                              record.get("log_warnings") or [])
            expect = record.get("expect_problem_contains")
            if expect:
                if not any(expect in p for p in found):
                    return "expected a layout problem containing %r, found %s" % (expect, found)
            elif found:
                return "clean layout case produced %s" % found
            return None
        else:
            return "unknown evidence-case schema %r" % schema
    except adc.AssessmentDraftError as exc:
        expect = record.get("expect_error_contains")
        if expect and expect in str(exc):
            return None
        return "case %s refused unexpectedly: %s" % (name, exc)
    expect = record.get("expect_error_contains")
    if expect:
        return "case %s expected a refusal containing %r but was accepted" % (name, expect)
    return None


def self_test():
    errs = []
    import glob
    cases = sorted(glob.glob(os.path.join(FIXDIR, "*.yml")))
    if len(cases) < 10:
        errs.append("expected at least 10 evidence-case fixtures under %s, found %d"
                    % (FIXDIR, len(cases)))
    for path in cases:
        record = yaml.safe_load(open(path, encoding="utf-8"))
        if not isinstance(record, dict):
            errs.append("%s is not a mapping" % os.path.basename(path))
            continue
        found = _run_case(record, os.path.basename(path))
        if found:
            errs.append("%s: %s" % (os.path.basename(path), found))
    # --- the access_grant binding SHAPE decision, directly (V01-006 Correction C) --------------------
    # The expected key set is written out here independently of the module constant — it is the
    # closed binding the runtime-records contract enumerates — so this test does not merely echo
    # the implementation; a clean mapping stays clean, and every malformed shape (a missing key,
    # an extra key, an integer or null key beside the expected strings, only non-text keys, a
    # non-mapping) earns the finding. A traceback here is exactly the defect under test.
    expected_binding_keys = ("ref", "sha256", "grant_id", "granted_by", "granted_on", "frozen_ref",
                             "frozen_sha256", "note")
    if set(expected_binding_keys) != set(ACCESS_GRANT_BINDING_KEYS):
        errs.append("ACCESS_GRANT_BINDING_KEYS drifted from the contract's closed binding key set")
    clean_binding = {key: "synthetic" for key in expected_binding_keys}

    def binding_with(key, value="not a field"):
        shaped = dict(clean_binding)
        shaped[key] = value
        return shaped
    shape_cases = (
        ("clean binding", dict(clean_binding), False),
        ("missing key", {k: v for k, v in clean_binding.items() if k != "note"}, True),
        ("extra text key", binding_with("purpose"), True),
        ("integer key beside the expected fields", binding_with(7), True),
        ("null key beside the expected fields", binding_with(None), True),
        ("only non-text keys", {1: "a", 2: "b"}, True),
        ("list instead of mapping", list(expected_binding_keys), True),
        ("null instead of mapping", None, True),
    )
    for label, binding, want_finding in shape_cases:
        try:
            found = access_grant_binding_problems(binding)
        except Exception as exc:  # noqa: BLE001  a traceback here is exactly the defect under test
            errs.append("access_grant binding shape case %r raised %s instead of returning "
                        "findings: %s" % (label, type(exc).__name__, exc))
            continue
        if want_finding and not any("must carry exactly" in f for f in found):
            errs.append("access_grant binding shape case %r produced no 'must carry exactly' "
                        "finding (findings=%s)" % (label, found))
        if not want_finding and found:
            errs.append("access_grant binding shape case %r was refused: %s" % (label, found))
    # the helper is the ONE production decision: validate_path reaches it by name, and no sorted-key
    # comparison of the binding survives anywhere in this module (the literal is split so this
    # check does not match itself)
    import inspect
    module_source = Path(__file__).read_text(encoding="utf-8")
    if "access_grant_binding_problems(grant_binding)" not in inspect.getsource(validate_path):
        errs.append("validate_path no longer decides the access_grant binding shape through "
                    "access_grant_binding_problems")
    if ("sorted(" + "grant_binding)") in module_source:
        errs.append("a sorted-key comparison of the access_grant binding survives in this module")
    return errs


def main(argv=None):
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--path", help="a produced draft tree to validate")
    args = parser.parse_args(argv)
    if args.self_test:
        errs = self_test()
        for err in errs:
            print("SELF-TEST FAIL: %s" % err)
        print("check_assessment_draft_package self-test: %s" % ("FAIL" if errs else "OK"))
        return 1 if errs else 0
    if args.path:
        problems = validate_path(args.path)
        for problem in problems:
            print("FINDING: %s" % problem)
        print("draft tree: %s" % ("FAIL" if problems else "OK"))
        return 1 if problems else 0
    parser.print_help()
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
