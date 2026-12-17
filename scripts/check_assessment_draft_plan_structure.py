#!/usr/bin/env python3
"""check:assessment_draft_plan_structure — read-only structural check of an Assessment Draft plan,
its profile pins, and the standing-default decision machinery (epoch records + mutable selector).

The plan is the material identity of one Assessment Draft: course and source set, assessment family
and purpose, coverage, expectations, balance, resources, response medium, profile pins, and target.
Everything here is CLOSED — unknown fields refuse, vocabularies are enumerated, and a plan that
names private banks, keys, rubrics, or prior assessments refuses with an honest explanation that
the separately authorized private-material path is not implemented on the normal route.

Evidence, not certification. A clean plan is a well-formed request; it certifies no pedagogy, no
coverage adequacy, and no readiness. Exit 0 = clean. Writes nothing.
"""
from __future__ import annotations

import copy
import datetime
import hashlib
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import yaml  # noqa: E402

import _assessment_draft_content as adc  # noqa: E402
import authoring_draft_grant as _adg  # noqa: E402
import _assessment_visual as vis  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SCHEMA = "assessment_draft_plan"
DECISION_SCHEMA = "assessment_draft_owner_decision"
SELECTOR_SCHEMA = "assessment_draft_default_selector"

PLAN_ID_RX = re.compile(r"^adp-[a-z0-9][a-z0-9-]{2,60}$")
SLUG_RX = re.compile(r"^[a-z0-9][a-z0-9_-]{0,60}$")
SHA256_RX = re.compile(r"^[0-9a-f]{64}$")
PROFILE_REF_RX = re.compile(r"^template_profile:[a-z0-9_]+$")
VERSION_RX = re.compile(r"^\d+\.\d+\.\d+$")

FAMILIES = adc.DOCUMENT_FAMILIES
SOURCE_ROLES = ("coverage_basis", "outcome_basis", "calendar_basis", "topic_reference",
                "style_reference")

# How a public course source is EVIDENCED. The two local forms are BYTE-BOUND: the plan names safe
# relative files inside the session input packet and binds their SHA-256, and the kernel re-derives
# every one of those digests from the bytes on disk — at plan time, and again under the approval
# lock before any target, ledger, staging, or recovery write. The two reference forms are NOT
# byte-observed: nothing about their content is measured, so they are labelled honestly and may
# never carry an alignment role (below).
ACCESS_LOCAL_FILE = "local_file"
ACCESS_LOCAL_MANIFEST = "local_manifest"
ACCESS_URL_REFERENCE = "public_url_reference"
ACCESS_DESCRIBED_ONLY = "described_only"
SOURCE_ACCESS = (ACCESS_LOCAL_FILE, ACCESS_LOCAL_MANIFEST, ACCESS_URL_REFERENCE,
                 ACCESS_DESCRIBED_ONLY)
BYTE_BOUND_ACCESS = (ACCESS_LOCAL_FILE, ACCESS_LOCAL_MANIFEST)

# The roles that assert a source EVIDENCES what the assessment covers. A plan may only make those
# claims from bytes it actually bound: an unverified reference describing coverage or outcomes is
# exactly the "described but not observed" defect this binding exists to close.
ALIGNMENT_ROLES = ("coverage_basis", "outcome_basis")

VERIFICATION_BYTE_BOUND = "byte_bound"
VERIFICATION_UNVERIFIED = "unverified_reference"
VERIFICATIONS = (VERIFICATION_BYTE_BOUND, VERIFICATION_UNVERIFIED)

# The closed shape of a multi-file source manifest. Its OWN bytes are bound by the plan; the files
# it lists are re-derived from it, so neither the manifest nor any listed file can drift unnoticed.
MANIFEST_SCHEMA = "assessment_draft_source_manifest"
MANIFEST_KEYS = ("schema_type", "manifest_id", "title", "files")
MANIFEST_FILE_KEYS = ("path", "sha256")

# Per-access required and optional source fields. Exact sets — an unknown or missing field refuses.
SOURCE_FIELDS = {
    ACCESS_LOCAL_FILE: (("source_id", "title", "role", "access", "path", "sha256"), ()),
    ACCESS_LOCAL_MANIFEST: (("source_id", "title", "role", "access", "manifest_path",
                             "manifest_sha256"), ()),
    ACCESS_URL_REFERENCE: (("source_id", "title", "role", "access", "url"), ()),
    ACCESS_DESCRIBED_ONLY: (("source_id", "title", "role", "access"), ()),
}

URL_RX = re.compile(r"^https://[^\s\"'<>\\]{4,300}$")
BALANCE_KEYS = ("interpretation", "computation", "visual_reasoning", "explanation", "transfer")
BALANCE_LEVELS = ("none", "light", "moderate", "heavy")
RESPONSE_MEDIA = ("on_paper",)
RESPONSE_POLICIES = ("inherit", "per_item", "per_part", "declared_only")
# WHERE the student writes. Distinct from the physical medium above: both values are on paper.
RESPONSE_LOCATIONS = adc.RESPONSE_LOCATIONS

# Epochs recorded BEFORE the response-location vocabulary existed (Assessment Draft v0.2,
# 2026-08-13). A resolved plan whose resolution block binds one of these records legitimately
# carries NO response.location / location_resolution: those fields did not exist when the plan was
# resolved and approved, and writing them in now would change the plan's digest and void its
# recorded approval. Recognition requires the EXACT admitted pair — the normalized record path AND
# its recorded SHA-256 together; a plan carrying the old digest under a different path, or the old
# path with a different digest, gains nothing. The tuple is CLOSED and explicit — recognition of
# specific recorded history, never a permissive fallback: a plan resolved from any later epoch
# that lacks the fields still refuses, and partial presence (one field without the other) refuses
# on every epoch. The effective location of such a plan is derived as on_handout at composition
# time (the vocabulary's pre-v0.2 behavior) and is never written back into the plan.
PRE_LOCATION_EPOCHS = (
    ("decisions/assessment_production/assessment_draft_default_epoch.2026-08-10.yml",
     "29eb86c0c3e8ba4a0d880f21ec6112685c550999b018d6a7a812f1061840290b"),
)

# HISTORICAL FAMILY RECOGNITION. The exit_ticket family (Assessment Program kernel v0.1, 2026-08-16
# epoch) widened DOCUMENT_FAMILIES, but the three earlier immutable epochs pair exactly the original
# four families, and every plan approved under them re-measures ITS OWN epoch record at production,
# revision, rendering, and recovery. Widening the current family tuple must therefore never make a
# recorded epoch invalid. Recognition follows the PRE_LOCATION_EPOCHS discipline exactly: a CLOSED
# tuple of exact (record path, record SHA-256, recorded family set) triples — recognition of
# specific recorded history, never a permissive fallback. A record not recognized by its exact
# path-and-digest pair must pair exactly the CURRENT families; a forged path, a forged digest, or a
# recognized record whose pairings differ from its recorded family set all refuse.
_ORIGINAL_FOUR_FAMILIES = ("problem_set", "quiz_exam", "guided_worksheet",
                           "analytic_project_brief")
HISTORICAL_FAMILY_EPOCHS = (
    ("decisions/assessment_production/assessment_draft_default_epoch.2026-08-10.yml",
     "29eb86c0c3e8ba4a0d880f21ec6112685c550999b018d6a7a812f1061840290b",
     _ORIGINAL_FOUR_FAMILIES),
    ("decisions/assessment_production/assessment_draft_default_epoch.2026-08-13.yml",
     "2e8b450d874698ccc8290430667654118cf002364a0e7f78b1f8a7eef9f46c91",
     _ORIGINAL_FOUR_FAMILIES),
    ("decisions/assessment_production/assessment_draft_default_epoch.2026-08-14.yml",
     "94bb5ee013c34118741dce08fd7ca6e00a303b3fc143655fcdfb156d7157581f",
     _ORIGINAL_FOUR_FAMILIES),
)

# HISTORICAL VISUAL RECOGNITION. The 2026-08-20 epoch made the ratified visual-stimulus contract
# v0.2 the SOLE STANDING visual arrangement: an epoch recorded from then on carries a
# standing_defaults.visual_contract selection, every plan resolved from such an epoch carries the
# pair, and a new plan cannot opt out by omission, null, an empty mapping, or a different pair.
# The four earlier immutable epochs legitimately carry NO visual selection, and every plan
# approved under them re-measures ITS OWN epoch record byte-for-byte — so recognition follows the
# PRE_LOCATION_EPOCHS discipline exactly: a CLOSED tuple of exact (record path, record SHA-256)
# pairs — recognition of specific recorded history, never a permissive fallback. A record not
# recognized by its exact pair must carry the standing visual selection; a forged path or digest
# gains nothing.
PRE_VISUAL_EPOCHS = (
    ("decisions/assessment_production/assessment_draft_default_epoch.2026-08-10.yml",
     "29eb86c0c3e8ba4a0d880f21ec6112685c550999b018d6a7a812f1061840290b"),
    ("decisions/assessment_production/assessment_draft_default_epoch.2026-08-13.yml",
     "2e8b450d874698ccc8290430667654118cf002364a0e7f78b1f8a7eef9f46c91"),
    ("decisions/assessment_production/assessment_draft_default_epoch.2026-08-14.yml",
     "94bb5ee013c34118741dce08fd7ca6e00a303b3fc143655fcdfb156d7157581f"),
    ("decisions/assessment_production/assessment_draft_default_epoch.2026-08-16.yml",
     "2c63f39f65c406243b477144e49cf8d022898897f4f4a99d45cd23952e249ca6"),
)


def is_pre_visual_epoch(record_ref, sha256):
    """True when (record path, digest) is EXACTLY one admitted pre-visual pair.

    The one shared recognition seam for the standing visual arrangement: the plan resolver, the
    structural plan checker, and the program resolution seam all answer through this predicate,
    so they cannot drift semantically."""
    ref = _normalized_record_ref(record_ref)
    digest = str(sha256 or "")
    return any(ref == path and digest == recorded for path, recorded in PRE_VISUAL_EPOCHS)


def plan_is_pre_visual_epoch(plan):
    """True when this plan's recorded standing-default epoch predates the standing visual
    arrangement."""
    resolution = plan.get("resolution") if isinstance(plan, dict) else None
    if not isinstance(resolution, dict):
        return False
    return is_pre_visual_epoch(resolution.get("standing_defaults_source"),
                               resolution.get("decision_record_sha256"))


def recognized_family_set(record_ref, sha256):
    """The family set a decision record must pair: the RECORDED set for an epoch recognized by its
    exact (path, digest) pair, the current families otherwise. The one shared recognition seam for
    family-set validation, mirroring is_pre_location_epoch."""
    ref = _normalized_record_ref(record_ref)
    digest = str(sha256 or "")
    for path, recorded, families in HISTORICAL_FAMILY_EPOCHS:
        if ref == path and digest == recorded:
            return families
    return FAMILIES


def _normalized_record_ref(reference):
    return str(reference or "").strip().replace("\\", "/")


def is_pre_location_epoch(record_ref, sha256):
    """True when (record path, digest) is EXACTLY one admitted pre-location pair.

    The ONE shared recognition seam: the plan resolver, the structural plan checker, and the
    package checker's filesystem corroboration all answer through this predicate, so the three
    cannot drift semantically."""
    ref = _normalized_record_ref(record_ref)
    digest = str(sha256 or "")
    return any(ref == path and digest == recorded for path, recorded in PRE_LOCATION_EPOCHS)


def plan_is_pre_location_epoch(plan):
    """True when this plan's recorded standing-default epoch predates response.location."""
    resolution = plan.get("resolution") if isinstance(plan, dict) else None
    if not isinstance(resolution, dict):
        return False
    return is_pre_location_epoch(resolution.get("standing_defaults_source"),
                                 resolution.get("decision_record_sha256"))


def corroborate_pre_location_epoch(plan, root=None):
    """Filesystem corroboration of a plan's claimed pre-location epoch. Empty list = corroborated.

    The structural predicate above trusts the plan's own resolution fields; this helper makes an
    INDEPENDENT check re-read the nominated record from disk before honoring a location-free
    historical response block: the reference must resolve safely beneath the repository's
    decisions/assessment_production directory (no absolute, UNC, traversing, missing, or
    link/junction-backed reference), its bytes must hash to the plan's recorded
    decision_record_sha256, and the corroborated (path, digest) pair must be an admitted
    historical pair. A forged claim earns a named refusal, never a silent acceptance."""
    root = Path(root or ROOT)
    resolution = plan.get("resolution") if isinstance(plan, dict) else None
    if not isinstance(resolution, dict):
        return ["the plan carries no resolution block to corroborate"]
    ref = _normalized_record_ref(resolution.get("standing_defaults_source"))
    claimed_sha = str(resolution.get("decision_record_sha256") or "")
    if not ref:
        return ["the claimed epoch reference is empty"]
    if re.match(r"^[A-Za-z]:", ref) or ref.startswith("/"):
        return ["the claimed epoch reference %r is absolute or UNC; an epoch record is named "
                "relative to the repository root" % ref]
    parts = ref.split("/")
    if ".." in parts or "." in parts or "" in parts:
        return ["the claimed epoch reference %r traverses or is malformed" % ref]
    if not ref.startswith("decisions/assessment_production/") or len(parts) != 3:
        return ["the claimed epoch reference %r is not a record directly beneath "
                "decisions/assessment_production/" % ref]
    probe = root
    for part in parts:
        probe = probe / part
        if adc.art._is_link_like(probe):
            return ["the claimed epoch reference traverses a symlink or junction at %s; an epoch "
                    "record is read directly, never through links" % probe]
    if not probe.is_file():
        return ["the claimed epoch record %s does not exist beneath the repository" % ref]
    actual = hashlib.sha256(probe.read_bytes()).hexdigest()
    if actual != claimed_sha:
        return ["the claimed epoch record %s does not hash to the plan's recorded "
                "decision_record_sha256; a drifted or forged epoch claim is refused" % ref]
    if not is_pre_location_epoch(ref, actual):
        return ["the corroborated epoch %s is not an admitted pre-location epoch; a location-free "
                "response block is legitimate only for the recorded historical pair" % ref]
    return []
RESOLUTIONS = ("standing_default", "plan_override")
CEILING_KEYS = ("draft_only", "no_publication", "no_lms", "no_release", "no_answer_material")
DECISION_SOURCES = ("explicit_decision_in_session", "authorized_mission_directive")
GRANT_KEYS = ("write_authorization", "correctness_certification", "accessibility_certification",
              "release_authority", "operating_authorization", "profile_activation")

# Top-level keys that unmistakably request private material. They earn the SPECIFIC refusal the
# doctrine promises, before the generic unknown-field message would fire.
PRIVATE_REQUEST_KEYS = ("private_sources", "private_reads", "private_content_access_grant",
                        "item_bank", "question_bank", "prior_assessment", "existing_bank")

PLAN_KEYS = ("schema_type", "plan_id", "kernel_version", "course", "public_sources", "assessment",
             "coverage", "expectations", "balance", "allowed_resources", "response",
             "document_structure", "pdf_appearance", "adjustments", "target_root", "ceiling",
             "unresolved_assumptions", "unresolved_blockers", "resolution",
             "structure_description", "appearance_description", "spacing_description",
             "visual_contract", "visual_stimuli", "visual_waiver", "content_origin")

# =====================================================================================================
# THE EXISTING-GOVERNED-SOURCE SUCCESSOR (proposed, dormant; CURR-ASSESSMENT-DRAFT-EXISTING-SOURCE-
# ORIGIN-V01-002). One OPTIONAL closed block, `content_origin`, whose only mode carries the content of an
# existing governed draft forward under a NEW plan. The block carries IDENTITIES and DIGESTS only — the
# human access grant (by ref + SHA-256), the technical proposal and the SEPARATE owner activation (by
# path + SHA-256), and the prior draft's frozen records (by digest) — plus a closed permitted-change
# vocabulary and ONE derived description. It carries no authority: a plan that names who granted, when,
# or why, or that names an absolute prior location, is refused BY NAME, because a plan attesting to its
# own private-content authority is exactly the self-escalation OPERATING_RULES §5 forbids.
# =====================================================================================================
CONTENT_ORIGIN_MODE = "existing_governed_source"
CONTENT_ORIGIN_REQUIRED = ("mode", "access_grant_ref", "access_grant_sha256", "proposal_ref",
                           "proposal_sha256", "activation_ref", "activation_sha256",
                           "private_root_identity", "prior_source_ref", "prior_source_sha256",
                           "prior_source_id", "prior_plan_digest", "prior_approval_id",
                           "prior_approval_sha256", "prior_receipt_sha256", "prior_pdf_sha256",
                           "permitted_changes")
# both or neither: present exactly when the prior approval was a program projection
CONTENT_ORIGIN_CONDITIONAL = ("prior_program_approval_id", "prior_program_plan_digest")
# derived at resolution from the closed vocabulary, re-derived and compared at every seam
CONTENT_ORIGIN_DERIVED = ("origin_description",)
# refused BY NAME, each with the specific reason: authority lives in the human grant, the prior root is
# supplied at run time, and neither may be written into an immutable plan
CONTENT_ORIGIN_FORBIDDEN = ("authorized_by", "authorized_on", "granted_by", "read_permission",
                            "purpose", "prior_draft_root")
# the CLOSED change vocabulary. Nothing else — no prompt, answer, scenario, table, caption,
# figure-description, figure-byte, workload, coverage, resource, or grading change — is admissible.
PERMITTED_CHANGES = ("plan_binding", "document_language", "figure_alt_text")
PERMITTED_CHANGE_WORDS = {
    "plan_binding": "its binding to this plan in place of the earlier one",
    "document_language": "a statement of the document's language for reading software",
    "figure_alt_text": "alternative text for each figure, for reading software",
}
# the ONE admissible prior source: the frozen record inside a produced draft tree that a package check
# validated — never a loose file, never the input-packet copy
PRIOR_SOURCE_REF = "_state/assessment_draft/assessment_source.yml"
# the successor's own activation grammar names (the closed key set, the no-authority keys, the scope
# keys, and the owner-decision source are the visual contract's, reused rather than restated)
EXISTING_SOURCE_PROPOSAL_ID = "assessment_draft_existing_source_contract_v01"
EXISTING_SOURCE_CONTRACT_VERSION = "0.1.0"
EXISTING_SOURCE_ACTIVATION_SCHEMA = "assessment_draft_existing_source_activation"
EXISTING_SOURCE_SCOPE_ACTIVATES = "existing_governed_source_contract"
PRIOR_APPROVAL_ID_RX = re.compile(r"^ada-[a-z0-9][a-z0-9.-]{2,80}$")
PRIOR_PROGRAM_APPROVAL_ID_RX = re.compile(r"^apa-[a-z0-9][a-z0-9.-]{2,80}$")
PRIVATE_ROOT_ID_RX = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]*$")
_ABSOLUTE_PATH_RX = re.compile(r"^(?:[A-Za-z]:|/|\\\\)")


def origin_description_for(permitted_changes):
    """The ONE derived plain-language description of a carried-over source: a pure function of the
    closed vocabulary, so it is re-derived at every resolution and compared, never freely authored."""
    phrases = [PERMITTED_CHANGE_WORDS[change] for change in PERMITTED_CHANGES
               if change in (permitted_changes or [])]
    return ("carried over from an earlier approved draft of this assessment, changed only by %s"
            % "; ".join(phrases))


def _absolute_paths_in(node):
    found = []
    if isinstance(node, dict):
        for value in node.values():
            found += _absolute_paths_in(value)
    elif isinstance(node, list):
        for value in node:
            found += _absolute_paths_in(value)
    elif isinstance(node, str) and _ABSOLUTE_PATH_RX.match(node.strip()):
        found.append(node)
    return found


def _content_origin_problems(block, *, resolved):
    """Everything structurally wrong with one content_origin block. Empty list = a well-formed
    lineage declaration. Pure: record corroboration (proposal, activation, grant, prior records)
    happens at the kernel and package seams through existing_source_authority_problems below and the
    kernel's own verification."""
    problems = []
    if not isinstance(block, dict):
        return ["is not a mapping"]
    for key in CONTENT_ORIGIN_FORBIDDEN:
        if key in block:
            problems.append("carries %r; a plan never attests to its own private-content authority "
                            "and never names an absolute prior location — the human access grant "
                            "carries who granted, when, and why, and the prior root is supplied at "
                            "run time as an observation" % key)
    allowed = set(CONTENT_ORIGIN_REQUIRED) | set(CONTENT_ORIGIN_CONDITIONAL) | \
        set(CONTENT_ORIGIN_DERIVED)
    unknown = sorted(str(k) for k in block if k not in allowed and k not in CONTENT_ORIGIN_FORBIDDEN)
    if unknown:
        problems.append("carries unknown field(s) %s; the block grammar is closed" % unknown)
    missing = sorted(set(CONTENT_ORIGIN_REQUIRED) - set(block))
    if missing:
        problems.append("is missing %s" % missing)
    for value in _absolute_paths_in(block):
        problems.append("carries the absolute path %r; no absolute location joins plan identity"
                        % value)
    if problems:
        return problems
    if block.get("mode") != CONTENT_ORIGIN_MODE:
        problems.append("mode %r is not %r" % (block.get("mode"), CONTENT_ORIGIN_MODE))
    problems += ["access_grant_ref %s" % p
                 for p in _safe_relative_problems(block.get("access_grant_ref"))]
    for key in ("proposal_ref", "activation_ref"):
        problems += ["%s %s" % (key, p) for p in vis.record_path_problems(block.get(key), key)]
        normalized = str(block.get(key) or "").replace("\\", "/")
        if not normalized.startswith("decisions/assessment_production/") or \
                len(normalized.split("/")) != 3:
            problems.append("%s %r is not a record directly beneath decisions/assessment_production/"
                            % (key, block.get(key)))
    if str(block.get("proposal_ref") or "").replace("\\", "/") == \
            str(block.get("activation_ref") or "").replace("\\", "/"):
        problems.append("proposal_ref and activation_ref name the same file; the technical proposal "
                        "and the owner activation are separate records by construction")
    for key in ("access_grant_sha256", "proposal_sha256", "activation_sha256",
                "prior_source_sha256", "prior_plan_digest", "prior_approval_sha256",
                "prior_receipt_sha256", "prior_pdf_sha256"):
        if not SHA256_RX.fullmatch(str(block.get(key) or "")):
            problems.append("%s is not a lowercase 64-hex digest" % key)
    if not PRIVATE_ROOT_ID_RX.fullmatch(str(block.get("private_root_identity") or "")):
        problems.append("private_root_identity %r is not a safe root identity"
                        % block.get("private_root_identity"))
    if str(block.get("prior_source_ref") or "").replace("\\", "/") != PRIOR_SOURCE_REF:
        problems.append("prior_source_ref %r is not the frozen source of a produced draft (%s); the "
                        "prior content is the frozen record a package check validated, never a "
                        "loose file" % (block.get("prior_source_ref"), PRIOR_SOURCE_REF))
    if not re.fullmatch(r"^[a-z0-9][a-z0-9_-]{0,80}$", str(block.get("prior_source_id") or "")):
        problems.append("prior_source_id is not a slug")
    if not PRIOR_APPROVAL_ID_RX.fullmatch(str(block.get("prior_approval_id") or "")):
        problems.append("prior_approval_id %r is not an Assessment Draft approval id"
                        % block.get("prior_approval_id"))
    conditional = [k for k in CONTENT_ORIGIN_CONDITIONAL if k in block]
    if conditional and len(conditional) != len(CONTENT_ORIGIN_CONDITIONAL):
        problems.append("prior_program_approval_id and prior_program_plan_digest travel together; "
                        "program lineage is recorded whole or not at all")
    if "prior_program_approval_id" in block and not PRIOR_PROGRAM_APPROVAL_ID_RX.fullmatch(
            str(block.get("prior_program_approval_id") or "")):
        problems.append("prior_program_approval_id %r is not an Assessment Program approval id"
                        % block.get("prior_program_approval_id"))
    if "prior_program_plan_digest" in block and not SHA256_RX.fullmatch(
            str(block.get("prior_program_plan_digest") or "")):
        problems.append("prior_program_plan_digest is not a lowercase 64-hex digest")
    permitted = block.get("permitted_changes")
    if not isinstance(permitted, list) or not permitted:
        problems.append("permitted_changes must be a non-empty list drawn from %s"
                        % list(PERMITTED_CHANGES))
        permitted = []
    else:
        unknown = [c for c in permitted if c not in PERMITTED_CHANGES]
        if unknown:
            problems.append("permitted_changes names %s; the closed vocabulary is %s — no prompt, "
                            "answer, scenario, table, caption, figure-description, figure-byte, "
                            "workload, coverage, resource, or grading change is admissible"
                            % (unknown, list(PERMITTED_CHANGES)))
        if len(set(str(c) for c in permitted)) != len(permitted):
            problems.append("permitted_changes repeats an entry")
        if "plan_binding" not in permitted:
            problems.append("permitted_changes must include plan_binding; a carried-over source is "
                            "always rebound to the new plan")
    description = block.get("origin_description")
    expected = origin_description_for(permitted)
    if resolved and description is None:
        problems.append("origin_description is missing; a resolved plan carries the derived "
                        "description")
    if description is not None and description != expected:
        problems.append("origin_description is not the derived text for its permitted changes; the "
                        "description is re-derived from the closed vocabulary, never freely authored")
    return problems


def existing_source_authority_problems(block, authority_root):
    """Corroborate one content_origin block's proposal and activation pins under the governed root.
    Empty list = the successor is truthfully activated for exactly this proposal digest. Shared by
    the kernel (resolution, production, revision, rerender) and the package check, so the gate cannot
    drift between them. Patterned on the visual contract's activation gate and reusing its closed key
    sets and owner-decision source; the schema and the scope name are this successor's own."""
    problems = []
    if not isinstance(block, dict):
        return ["content_origin is not a mapping"]
    proposal = vis._resolve_pinned_record(authority_root, block.get("proposal_ref"),
                                          block.get("proposal_sha256"),
                                          "the pinned existing-source proposal record", problems,
                                          adc.art._is_link_like)
    activation = vis._resolve_pinned_record(authority_root, block.get("activation_ref"),
                                            block.get("activation_sha256"),
                                            "the pinned existing-source activation record",
                                            problems, adc.art._is_link_like)
    proposed_date = None
    if proposal is not None:
        proposed_date = vis._parse_date(proposal.get("proposed_on"))
        if proposed_date is None:
            problems.append("the pinned proposal record carries no valid proposed_on date")
        if proposal.get("schema_type") != vis.PROPOSAL_SCHEMA:
            problems.append("the pinned proposal record is not a technical implementation proposal "
                            "(schema %r)" % proposal.get("schema_type"))
        if str(proposal.get("proposal_id") or "") != EXISTING_SOURCE_PROPOSAL_ID:
            problems.append("the pinned proposal record is %r, not the existing-source proposal %r"
                            % (proposal.get("proposal_id"), EXISTING_SOURCE_PROPOSAL_ID))
        if str(proposal.get("status") or "") != "proposed":
            problems.append("the pinned proposal record carries status %r, not 'proposed'; a "
                            "proposal never records its own acceptance" % proposal.get("status"))
        for key in vis.OWNER_ATTRIBUTION_KEYS:
            if key in proposal:
                problems.append("the pinned proposal record carries %r; a technical proposal carries "
                                "no owner attribution" % key)
        if str(proposal.get("contract_version") or "") != EXISTING_SOURCE_CONTRACT_VERSION:
            problems.append("the pinned proposal record declares contract_version %r, not %r"
                            % (proposal.get("contract_version"), EXISTING_SOURCE_CONTRACT_VERSION))
    if activation is not None:
        have = sorted(str(k) for k in activation)
        if have != sorted(vis.ACTIVATION_KEYS):
            problems.append("the pinned activation record's key set is %s, not exactly %s; the "
                            "activation grammar is closed" % (have, sorted(vis.ACTIVATION_KEYS)))
            return problems
        if activation.get("schema_type") != EXISTING_SOURCE_ACTIVATION_SCHEMA:
            problems.append("the pinned activation record is not an existing-source activation "
                            "(schema %r)" % activation.get("schema_type"))
        if not vis.ACTIVATION_ID_RX.fullmatch(str(activation.get("activation_id") or "")):
            problems.append("the pinned activation record's activation_id %r is not a constrained "
                            "lowercase identifier" % activation.get("activation_id"))
        if str(activation.get("status") or "") != vis.RATIFIED_STATUS:
            problems.append("the pinned activation record carries status %r; the one operable "
                            "meaning is %r, and anything else activates nothing"
                            % (activation.get("status"), vis.RATIFIED_STATUS))
        maker = str(activation.get("decision_maker") or "").strip()
        if not maker or _adg.non_human_author(maker):
            problems.append("the pinned activation record's decision_maker %r fails the union "
                            "human-authorship gate; an activation is an owner's act" % maker)
        if str(activation.get("decision_source") or "") != vis.OWNER_DECISION_SOURCE:
            problems.append("the pinned activation record's decision_source %r is not %r; a mission "
                            "directive ratifies nothing"
                            % (activation.get("decision_source"), vis.OWNER_DECISION_SOURCE))
        activated_date = vis._parse_date(activation.get("activated_on"))
        if activated_date is None:
            problems.append("the pinned activation record's activated_on %r is not a real "
                            "YYYY-MM-DD date" % activation.get("activated_on"))
        elif proposed_date is not None and activated_date < proposed_date:
            problems.append("the pinned activation is dated before the proposal it ratifies")
        scope = activation.get("ratified_scope")
        if not isinstance(scope, dict) or sorted(str(k) for k in scope) != sorted(vis.SCOPE_KEYS):
            problems.append("the pinned activation record's ratified_scope must carry exactly %s"
                            % list(vis.SCOPE_KEYS))
        else:
            if scope.get("activates") != EXISTING_SOURCE_SCOPE_ACTIVATES:
                problems.append("the pinned activation's ratified_scope activates %r, not %r"
                                % (scope.get("activates"), EXISTING_SOURCE_SCOPE_ACTIVATES))
            if str(scope.get("contract_version") or "") != EXISTING_SOURCE_CONTRACT_VERSION:
                problems.append("the pinned activation's ratified_scope names contract_version %r, "
                                "not %r" % (scope.get("contract_version"),
                                            EXISTING_SOURCE_CONTRACT_VERSION))
        grants = activation.get("grants_no_authority")
        if not isinstance(grants, dict) or \
                sorted(str(k) for k in grants) != sorted(vis.NO_AUTHORITY_KEYS):
            problems.append("the pinned activation record's grants_no_authority must declare exactly "
                            "%s" % sorted(vis.NO_AUTHORITY_KEYS))
        else:
            for key in vis.NO_AUTHORITY_KEYS:
                if grants.get(key) is not False:
                    problems.append("the pinned activation record declares %s %r where only false is "
                                    "admissible; a flipped no-authority flag refuses the whole "
                                    "activation" % (key, grants.get(key)))
        activates = activation.get("activates_contract")
        if not isinstance(activates, dict) or \
                sorted(str(k) for k in activates) != sorted(vis.ACTIVATES_KEYS):
            problems.append("the pinned activation record's activates_contract must carry exactly %s"
                            % list(vis.ACTIVATES_KEYS))
        else:
            if str(activates.get("record") or "").replace("\\", "/") != \
                    str(block.get("proposal_ref") or "").replace("\\", "/"):
                problems.append("the pinned activation activates %r, not the pinned proposal record"
                                % activates.get("record"))
            if str(activates.get("sha256") or "") != str(block.get("proposal_sha256") or ""):
                problems.append("the pinned activation authorizes a different proposal digest; an "
                                "activation for another digest activates nothing here")
    return problems


def _text(value, what, lo, hi, problems):
    if not isinstance(value, str) or not (lo <= len(value.strip()) <= hi):
        problems.append("%s must be text of %d..%d characters" % (what, lo, hi))
        return ""
    return value.strip()


def _student_visible(value, what, limit, problems):
    text = _text(value, what, 1, limit, problems)
    if text:
        try:
            adc.student_text(text, what, limit=limit)
        except adc.AssessmentDraftError as exc:
            problems.append(str(exc))
    return text


def _safe_relative_problems(reference):
    """Everything that makes one declared source reference unsafe to resolve. Empty list = safe to
    hand to the kernel's link-swept resolver (which enforces the same rules again on disk)."""
    text = str(reference or "").strip()
    if not text:
        return ["is empty"]
    if len(text) > 200:
        return ["exceeds 200 characters"]
    normalized = text.replace("\\", "/")
    if normalized.startswith("/") or re.match(r"^[A-Za-z]:", text):
        return ["is absolute; a source is named relative to the session input packet"]
    if normalized.startswith("//"):
        return ["is a UNC path; a source is named relative to the session input packet"]
    if ".." in normalized.split("/"):
        return ["traverses upward out of the session input packet"]
    if any(part in ("", ".") for part in normalized.split("/")):
        return ["carries an empty or '.' path segment"]
    for part in normalized.split("/"):
        if part != part.strip() or part.rstrip(". ") != part:
            return ["carries a path segment with leading/trailing spaces or dots"]
    return []


def manifest_problems(record):
    """Everything wrong with one multi-file source manifest. Empty list = usable. The manifest's own
    bytes are bound by the plan; these are the files it is allowed to enumerate."""
    problems = []
    if not isinstance(record, dict):
        return ["the source manifest is not a mapping"]
    have, want = set(record), set(MANIFEST_KEYS)
    if have != want:
        problems.append("source manifest key set mismatch (missing %s, unknown %s); the manifest "
                        "grammar is closed" % (sorted(want - have), sorted(have - want)))
        return problems
    if record.get("schema_type") != MANIFEST_SCHEMA:
        problems.append("source manifest schema_type %r is not %s" % (record.get("schema_type"),
                                                                      MANIFEST_SCHEMA))
    if not SLUG_RX.fullmatch(str(record.get("manifest_id") or "")):
        problems.append("source manifest manifest_id is not a slug")
    _text(record.get("title"), "source manifest title", 1, 160, problems)
    files = record.get("files")
    if not isinstance(files, list) or not (1 <= len(files) <= 60):
        problems.append("source manifest must list 1..60 files")
        return problems
    seen = set()
    for n, entry in enumerate(files, 1):
        what = "source manifest file %d" % n
        if not isinstance(entry, dict) or sorted(entry) != sorted(MANIFEST_FILE_KEYS):
            problems.append("%s must carry exactly %s" % (what, list(MANIFEST_FILE_KEYS)))
            continue
        problems += ["%s path: %s" % (what, p)
                     for p in _safe_relative_problems(entry.get("path"))]
        key = str(entry.get("path") or "").replace("\\", "/").lower()
        if key in seen:
            problems.append("%s repeats path %r; each file is listed once" % (what,
                                                                              entry.get("path")))
        seen.add(key)
        if not SHA256_RX.fullmatch(str(entry.get("sha256") or "")):
            problems.append("%s sha256 is not a 64-hex digest" % what)
    return problems


def _string_list(value, what, lo, hi, item_hi, problems):
    if not isinstance(value, list) or not (lo <= len(value) <= hi):
        problems.append("%s must be a list of %d..%d entries" % (what, lo, hi))
        return
    for n, item in enumerate(value, 1):
        _text(item, "%s entry %d" % (what, n), 1, item_hi, problems)


def _pin_problems(pin, slot, problems, *, resolved):
    if not isinstance(pin, dict):
        problems.append("%s selection is not a mapping" % slot)
        return
    extra = sorted(set(pin) - {"profile", "version", "resolution", "record_sha256"})
    if extra:
        problems.append("%s selection carries unknown field(s) %s" % (slot, extra))
    if not PROFILE_REF_RX.fullmatch(str(pin.get("profile") or "")):
        problems.append("%s selection names no template_profile reference" % slot)
    if not VERSION_RX.fullmatch(str(pin.get("version") or "")):
        problems.append("%s selection pins no exact version" % slot)
    if resolved:
        if pin.get("resolution") not in RESOLUTIONS:
            problems.append("%s resolution %r is not one of %s" % (slot, pin.get("resolution"),
                                                                   list(RESOLUTIONS)))
        if not SHA256_RX.fullmatch(str(pin.get("record_sha256") or "")):
            problems.append("%s selection binds no 64-hex record digest" % slot)
    elif pin.get("resolution") not in (None,) + RESOLUTIONS:
        problems.append("%s resolution %r is not one of %s" % (slot, pin.get("resolution"),
                                                               list(RESOLUTIONS)))


def _plan_problems(plan, *, resolved):
    problems = []
    if not isinstance(plan, dict):
        return ["the plan is not a mapping"]
    for key in plan:
        if str(key).startswith("_"):
            continue
        if key in PRIVATE_REQUEST_KEYS:
            problems.append("the plan names private material (%s); the Assessment Draft normal "
                            "path supports public course sources plus newly authored key-free "
                            "content only — reading an existing private bank, key, rubric, or "
                            "prior assessment is a separately authorized path that is not "
                            "implemented here" % key)
        elif key not in PLAN_KEYS:
            problems.append("the plan carries unknown field %r; the plan grammar is closed" % key)
    if plan.get("schema_type") != SCHEMA:
        problems.append("schema_type %r is not %s" % (plan.get("schema_type"), SCHEMA))
    if not PLAN_ID_RX.fullmatch(str(plan.get("plan_id") or "")):
        problems.append("plan_id %r is not an adp-<slug> identifier" % plan.get("plan_id"))
    _text(plan.get("kernel_version"), "kernel_version", 1, 20, problems)

    course = plan.get("course")
    if not isinstance(course, dict) or sorted(course) != sorted(("title", "label", "term")):
        problems.append("course must carry exactly title, label, and term")
    else:
        _text(course.get("title"), "course title", 1, 120, problems)
        _student_visible(course.get("label"), "course label", 40, problems)
        _text(course.get("term"), "course term", 1, 40, problems)

    sources = plan.get("public_sources")
    if not isinstance(sources, list) or not (1 <= len(sources) <= 10):
        problems.append("public_sources must list 1..10 public course sources")
    else:
        seen_ids, seen_paths, byte_bound_alignment = set(), set(), 0
        for n, source in enumerate(sources, 1):
            what = "public source %d" % n
            if not isinstance(source, dict):
                problems.append("%s is not a mapping" % what)
                continue
            access = source.get("access")
            if isinstance(access, str) and "private" in access.lower():
                problems.append("%s requests private access; the Assessment Draft normal path "
                                "reads public course sources only — the separately authorized "
                                "private-material path is not implemented here" % what)
                continue
            if access not in SOURCE_ACCESS:
                problems.append("%s access %r is not one of %s" % (what, access,
                                                                   list(SOURCE_ACCESS)))
                continue
            required, optional = SOURCE_FIELDS[access]
            # `verification` is resolution-computed. It is TOLERATED before resolution so that
            # re-resolving an already-resolved plan stays idempotent (which is exactly how material
            # drift is measured), and its VALUE is enforced below once the plan is resolved.
            allowed = set(required) | set(optional) | {"verification"}
            missing = sorted(set(required) - set(source))
            extra = sorted(set(source) - allowed)
            if missing:
                problems.append("%s (%s) is missing %s; a %s source is evidenced by exactly its "
                                "recorded fields" % (what, access, missing, access))
            if extra:
                problems.append("%s carries unknown field(s) %s; the source grammar is closed"
                                % (what, extra))
            source_id = str(source.get("source_id") or "")
            if not SLUG_RX.fullmatch(source_id):
                problems.append("%s source_id is not a slug" % what)
            elif source_id in seen_ids:
                problems.append("%s repeats source_id %r; each source is listed once" % (what,
                                                                                         source_id))
            else:
                seen_ids.add(source_id)
            _text(source.get("title"), "%s title" % what, 1, 160, problems)
            role = source.get("role")
            if role not in SOURCE_ROLES:
                problems.append("%s role %r is not one of %s" % (what, role, list(SOURCE_ROLES)))

            if access in BYTE_BOUND_ACCESS:
                path_key = "path" if access == ACCESS_LOCAL_FILE else "manifest_path"
                hash_key = "sha256" if access == ACCESS_LOCAL_FILE else "manifest_sha256"
                reference = str(source.get(path_key) or "")
                problems += ["%s %s: %s" % (what, path_key, p)
                             for p in _safe_relative_problems(reference)]
                if reference:
                    key = reference.replace("\\", "/").lower()
                    if key in seen_paths:
                        problems.append("%s reuses the source file %r already bound by another "
                                        "entry; one file, one source" % (what, reference))
                    seen_paths.add(key)
                if not SHA256_RX.fullmatch(str(source.get(hash_key) or "")):
                    problems.append("%s %s is not a 64-hex digest; a local source is bound by its "
                                    "bytes" % (what, hash_key))
                if role in ALIGNMENT_ROLES:
                    byte_bound_alignment += 1
            else:
                if role in ALIGNMENT_ROLES:
                    problems.append("%s claims the alignment role %r but nothing about its content "
                                    "is observed; a %s reference is honest evidence of intent, not "
                                    "of coverage or outcomes — bind the material locally or record "
                                    "a reference role" % (what, role, access))
                if access == ACCESS_URL_REFERENCE and \
                        not URL_RX.fullmatch(str(source.get("url") or "")):
                    problems.append("%s url is not a plain https reference" % what)

            if resolved:
                expected = (VERIFICATION_BYTE_BOUND if access in BYTE_BOUND_ACCESS
                            else VERIFICATION_UNVERIFIED)
                if source.get("verification") != expected:
                    problems.append("%s verification is %r; a resolved plan records %r for a %s "
                                    "source" % (what, source.get("verification"), expected, access))
        if not byte_bound_alignment:
            problems.append("no public source is BOTH byte-bound and carries an alignment role "
                            "(%s); an Assessment Draft states what it covers, so at least one "
                            "source whose bytes are actually measured must support that claim"
                            % list(ALIGNMENT_ROLES))

    assessment = plan.get("assessment")
    if not isinstance(assessment, dict) or sorted(assessment) != sorted(("family", "title",
                                                                         "purpose")):
        problems.append("assessment must carry exactly family, title, and purpose")
    else:
        if assessment.get("family") not in FAMILIES:
            problems.append("assessment family %r is not one of %s" % (assessment.get("family"),
                                                                       list(FAMILIES)))
        _student_visible(assessment.get("title"), "assessment title", 80, problems)
        _text(assessment.get("purpose"), "assessment purpose", 1, 400, problems)

    coverage = plan.get("coverage")
    if not isinstance(coverage, dict) or sorted(coverage) != sorted(("units", "topics",
                                                                     "outcomes")):
        problems.append("coverage must carry exactly units, topics, and outcomes")
    else:
        _string_list(coverage.get("units"), "coverage units", 1, 12, 80, problems)
        _string_list(coverage.get("topics"), "coverage topics", 1, 30, 120, problems)
        _string_list(coverage.get("outcomes"), "coverage outcomes", 1, 20, 200, problems)

    expectations = plan.get("expectations")
    if not isinstance(expectations, dict) or sorted(expectations) != sorted(
            ("student_time_minutes", "item_count", "item_types")):
        problems.append("expectations must carry exactly student_time_minutes, item_count, and "
                        "item_types")
    else:
        minutes = expectations.get("student_time_minutes")
        if isinstance(minutes, bool) or not isinstance(minutes, int) or not (5 <= minutes <= 600):
            problems.append("student_time_minutes %r is outside 5..600" % (minutes,))
        count = expectations.get("item_count")
        if isinstance(count, bool) or not isinstance(count, int) or not (1 <= count <= 60):
            problems.append("item_count %r is outside 1..60" % (count,))
        _string_list(expectations.get("item_types"), "item_types", 1, 8, 40, problems)

    balance = plan.get("balance")
    if not isinstance(balance, dict) or sorted(balance) != sorted(BALANCE_KEYS):
        problems.append("balance must carry exactly %s" % list(BALANCE_KEYS))
    else:
        for key in BALANCE_KEYS:
            if balance.get(key) not in BALANCE_LEVELS:
                problems.append("balance %s %r is not one of %s" % (key, balance.get(key),
                                                                    list(BALANCE_LEVELS)))

    resources = plan.get("allowed_resources")
    if not isinstance(resources, list) or len(resources) > 10:
        problems.append("allowed_resources must be a list of at most 10 entries")
    else:
        for n, item in enumerate(resources, 1):
            _text(item, "allowed resource %d" % n, 1, 80, problems)

    response = plan.get("response")
    if not isinstance(response, dict):
        problems.append("response is not a mapping")
    else:
        extra = sorted(set(response) - {"medium", "response_space_policy",
                                        "response_space_resolution", "location",
                                        "location_resolution"})
        if extra:
            problems.append("response carries unknown field(s) %s" % extra)
        if response.get("medium") not in RESPONSE_MEDIA:
            problems.append("response medium %r is not one of %s; other media remain future work"
                            % (response.get("medium"), list(RESPONSE_MEDIA)))
        if response.get("response_space_policy", "inherit") not in RESPONSE_POLICIES:
            problems.append("response_space_policy %r is not one of %s"
                            % (response.get("response_space_policy"), list(RESPONSE_POLICIES)))
        if resolved and response.get("response_space_resolution") not in RESOLUTIONS:
            problems.append("response_space_resolution is unresolved")
        # WHERE the work is done, kept separate from the physical medium above
        if response.get("location", "inherit") not in ("inherit",) + RESPONSE_LOCATIONS:
            problems.append("response location %r is not one of %s"
                            % (response.get("location"), list(RESPONSE_LOCATIONS)))
        if resolved:
            # HISTORICAL COMPATIBILITY: a plan resolved from a recorded pre-v0.2 epoch keeps its
            # location-free response block (see PRE_LOCATION_EPOCHS). Both fields must be
            # absent together — partial presence is malformed on every epoch — and a plan from any
            # other epoch still refuses when the fields are missing.
            historical = ("location" not in response
                          and "location_resolution" not in response
                          and plan_is_pre_location_epoch(plan))
            if not historical:
                if response.get("location") not in RESPONSE_LOCATIONS:
                    problems.append("response location is unresolved")
                if response.get("location_resolution") not in RESOLUTIONS:
                    problems.append("response location_resolution is unresolved")
            if response.get("location") == "separate_paper" \
                    and response.get("response_space_policy") != "declared_only":
                problems.append("a separate-paper assessment must resolve response_space_policy "
                                "'declared_only'; laying out working space on a page whose work "
                                "happens elsewhere is a contradiction")

    for slot in ("document_structure", "pdf_appearance"):
        pin = plan.get(slot)
        if pin is None:
            if resolved:
                problems.append("%s is unresolved; a resolved plan pins both profiles" % slot)
            continue
        _pin_problems(pin, slot, problems, resolved=resolved)

    problems += vis.visual_plan_problems(
        plan,
        balance=plan.get("balance") if isinstance(plan.get("balance"), dict) else {},
        declared_source_ids=[s.get("source_id") for s in plan.get("public_sources") or []
                             if isinstance(s, dict)])

    # the existing-governed-source successor: OPTIONAL, closed, authority-free, absolute-path-free
    if plan.get("content_origin") is not None:
        problems += ["content_origin %s" % p
                     for p in _content_origin_problems(plan.get("content_origin"),
                                                       resolved=resolved)]

    adjustments = plan.get("adjustments")
    if adjustments is not None:
        if not isinstance(adjustments, list) or len(adjustments) > 10:
            problems.append("adjustments must be a list of at most 10 entries")
        else:
            for n, adjustment in enumerate(adjustments, 1):
                what = "adjustment %d" % n
                if not isinstance(adjustment, dict) or \
                        sorted(adjustment) != sorted(("adjustment_id", "reason")):
                    problems.append("%s must carry exactly adjustment_id and reason" % what)
                    continue
                if not SLUG_RX.fullmatch(str(adjustment.get("adjustment_id") or "")):
                    problems.append("%s adjustment_id is not a slug" % what)
                _text(adjustment.get("reason"), "%s reason" % what, 1, 300, problems)

    target = plan.get("target_root")
    if not isinstance(target, str) or not target.strip():
        problems.append("target_root is empty")
    elif ".." in target.replace("\\", "/").split("/"):
        problems.append("target_root traverses upward")

    ceiling = plan.get("ceiling")
    if not isinstance(ceiling, dict) or sorted(ceiling) != sorted(CEILING_KEYS) or \
            any(ceiling.get(key) is not True for key in CEILING_KEYS):
        problems.append("ceiling must assert exactly %s, every one true" % list(CEILING_KEYS))

    for key, hi in (("unresolved_assumptions", 10), ("unresolved_blockers", 10)):
        value = plan.get(key)
        if value is None:
            continue
        if not isinstance(value, list) or len(value) > hi:
            problems.append("%s must be a list of at most %d entries" % (key, hi))
        else:
            for n, item in enumerate(value, 1):
                _text(item, "%s entry %d" % (key, n), 1, 300, problems)

    if resolved:
        resolution = plan.get("resolution")
        if not isinstance(resolution, dict):
            problems.append("resolution is missing; a resolved plan records how its standing "
                            "defaults were filled")
        else:
            extra = sorted(set(resolution) - {"standing_defaults_source", "decision_record_sha256",
                                              "family_pairing", "appearance_selection", "note"})
            if extra:
                problems.append("resolution carries unknown field(s) %s" % extra)
            source_ref = str(resolution.get("standing_defaults_source") or "")
            if not source_ref.replace("\\", "/").startswith("decisions/"):
                problems.append("resolution.standing_defaults_source is outside decisions/")
            if not SHA256_RX.fullmatch(str(resolution.get("decision_record_sha256") or "")):
                problems.append("resolution binds no 64-hex decision record digest")
            for key in ("family_pairing", "appearance_selection"):
                if resolution.get(key) not in RESOLUTIONS:
                    problems.append("resolution.%s %r is not one of %s"
                                    % (key, resolution.get(key), list(RESOLUTIONS)))
            # THE STANDING VISUAL ARRANGEMENT: a plan resolved from any epoch OUTSIDE the closed
            # pre-visual list carries the visual-contract pair — the resolver fills it from the
            # epoch when the request omits it, so a resolved plan without one was stripped or
            # forged, never legitimately resolved. Plans recorded under the four pre-visual
            # epochs keep their recorded shape byte-for-byte.
            if not plan_is_pre_visual_epoch(plan) and plan.get("visual_contract") is None:
                problems.append("this plan resolved from an epoch that binds the standing visual "
                                "arrangement but carries no visual_contract; the standing "
                                "arrangement is inherited, never silently omitted")
        for key in ("structure_description", "appearance_description", "spacing_description"):
            _text(plan.get(key), key, 1, 400, problems)
    return problems


def pre_resolution_problems(plan):
    """Structural validation BEFORE standing defaults are filled. Empty list = resolvable."""
    return _plan_problems(plan, resolved=False)


def validate_plan(plan):
    """Structural validation of a RESOLVED plan. Empty list = clean."""
    return _plan_problems(plan, resolved=True)


# =====================================================================================================
# PROFILE PINS — resolved through the canonical records, digest-bound
# =====================================================================================================
SLOT_EXPECTATIONS = {
    "document_structure": {"template_kind": "assessment_document_anatomy", "surface": "private",
                           "params_key": "anatomy_params", "grammar": adc.anatomy_param_errors},
    "pdf_appearance": {"template_kind": "assessment_pdf_style", "surface": "private",
                       "params_key": "handout_params", "grammar": adc.handout_param_errors},
}


def profile_path_for(ref, root=None):
    """template_profile:<snake_id> -> exactly one canonical record path."""
    root = Path(root or ROOT)
    candidates = []
    registry = root / "registries" / "available_foundation.v3.yml"
    try:
        indexed = yaml.safe_load(registry.read_text(encoding="utf-8")) or {}
        for entry in indexed.get("template_profiles") or []:
            if entry.get("id") == ref and entry.get("canonical_path"):
                candidates.append(root / entry["canonical_path"])
    except (OSError, yaml.YAMLError):
        pass
    if not candidates:
        for probe in sorted((root / "template_profiles").glob("*.yml")):
            try:
                head = yaml.safe_load(probe.read_text(encoding="utf-8")) or {}
            except yaml.YAMLError:
                continue
            if head.get("id") == ref:
                candidates.append(probe)
    return candidates


def resolve_pin(slot, pin, root=None):
    """Resolve one profile pin to (record, params, sha256, path, intake). Returns (result, problems);
    problems non-empty means the pin does not resolve."""
    expectation = SLOT_EXPECTATIONS[slot]
    problems = []
    _pin_problems(pin if isinstance(pin, dict) else None, slot, problems, resolved=False)
    if problems:
        return None, problems
    ref, version = str(pin["profile"]), str(pin["version"])
    candidates = profile_path_for(ref, root)
    if len(candidates) != 1:
        return None, ["profile %s does not resolve to exactly one canonical record (found %d)"
                      % (ref, len(candidates))]
    path = candidates[0]
    try:
        record = yaml.safe_load(path.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as exc:
        return None, ["profile record %s is unreadable: %s" % (path.name, exc)]
    if not isinstance(record, dict):
        return None, ["profile record %s is not a mapping" % path.name]
    for field, want in (("id", ref), ("kind", "template_profile"),
                        ("template_kind", expectation["template_kind"]),
                        ("surface", expectation["surface"]), ("version", version)):
        if record.get(field) != want:
            problems.append("%s profile %s field %s is %r, expected %r"
                            % (slot, ref, field, record.get(field), want))
    if record.get("lifecycle") not in ("active", "supported"):
        problems.append("%s profile %s lifecycle %r is not selectable"
                        % (slot, ref, record.get("lifecycle")))
    if record.get("overrides_controls") is not False:
        problems.append("%s profile %s is not authority-safe" % (slot, ref))
    params = record.get(expectation["params_key"])
    problems += ["%s: %s" % (slot, p) for p in expectation["grammar"](params)]
    # A PDF-appearance record MAY carry a semantic_renderer block. Absence is the historical
    # XeLaTeX path and is never an error; presence is validated against the closed grammar here,
    # so a malformed successor block refuses at RESOLUTION rather than at compile time.
    semantic = adc.semantic_renderer(record) if slot == "pdf_appearance" else None
    if semantic is not None:
        problems += ["%s: %s" % (slot, p) for p in adc.semantic_renderer_errors(semantic)]
    elif slot == "pdf_appearance" and "semantic_renderer" in (record or {}):
        problems.append("%s profile %s carries a semantic_renderer that is not a mapping" % (slot, ref))
    if problems:
        return None, problems
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    expected_sha = pin.get("record_sha256")
    if expected_sha and digest != expected_sha:
        return None, ["PROFILE DRIFT: %s record %s no longer matches the digest the plan bound; "
                      "an edited profile is a material change and takes a revised plan and fresh "
                      "approval" % (slot, ref)]
    intake = record.get("intake") if isinstance(record.get("intake"), dict) else {}
    return {"record": record, "params": params, "sha256": digest, "path": path,
            "intake": intake}, []


# =====================================================================================================
# STANDING-DEFAULT DECISION MACHINERY — immutable epochs, one mutable selector
# =====================================================================================================
def _visual_selection_problems(selection):
    """Everything structurally wrong with one epoch's standing visual-contract selection. The
    shape is EXACTLY the plan-level visual_contract declaration, so the resolver injects the
    recorded pair verbatim; the pins themselves are corroborated by the activation gate at every
    resolution, production, and package seam, never merely trusted here."""
    problems = []
    if not isinstance(selection, dict):
        return ["standing_defaults.visual_contract is missing; since the 2026-08-20 epoch the "
                "standing defaults select the visual-stimulus contract, and an epoch without "
                "that selection steers no new plan"]
    if sorted(str(k) for k in selection) != sorted(vis.CONTRACT_KEYS):
        return ["standing_defaults.visual_contract must carry exactly %s; the standing selection "
                "binds the technical contract record AND the separate owner activation record, "
                "each by safe path and SHA-256" % sorted(vis.CONTRACT_KEYS)]
    if not VERSION_RX.fullmatch(str(selection.get("version") or "")):
        problems.append("standing_defaults.visual_contract.version %r is not an exact version"
                        % selection.get("version"))
    for key in ("contract_record", "activation_record"):
        problems += ["standing_defaults.visual_contract %s" % p
                     for p in vis.record_path_problems(selection.get(key), key)]
    for key in ("contract_sha256", "activation_sha256"):
        if not SHA256_RX.fullmatch(str(selection.get(key) or "")):
            problems.append("standing_defaults.visual_contract %s is not a 64-hex digest; the "
                            "standing pins are byte-bound" % key)
    if str(selection.get("contract_record") or "").replace("\\", "/") == \
            str(selection.get("activation_record") or "").replace("\\", "/"):
        problems.append("standing_defaults.visual_contract pins the same file as contract and "
                        "activation; the proposal and the owner activation are separate records")
    return problems


def decision_record_problems(record, record_ref=None, record_sha256=None):
    """Everything wrong with one standing-default epoch record. The optional (record_ref,
    record_sha256) pair identifies WHICH record is being validated so the family-pairing rule can
    recognize the closed historical epochs recorded before the family tuple widened; callers that
    omit the pair validate against the current families."""
    problems = []
    if not isinstance(record, dict):
        return ["the decision record is not a mapping"]
    expected_families = recognized_family_set(record_ref, record_sha256)
    if record.get("schema_type") != DECISION_SCHEMA:
        problems.append("decision schema_type %r is not %s" % (record.get("schema_type"),
                                                               DECISION_SCHEMA))
    if not SLUG_RX.fullmatch(str(record.get("decision_id") or "")):
        problems.append("decision_id is not a slug")
    maker = str(record.get("decision_maker") or "")
    if not maker.strip():
        problems.append("decision_maker is empty")
    elif _adg.non_human_author(maker):
        problems.append("decision_maker %r does not read as a named human; standing defaults are "
                        "human decisions" % maker)
    if record.get("decision_source") not in DECISION_SOURCES:
        problems.append("decision_source %r is not one of %s" % (record.get("decision_source"),
                                                                 list(DECISION_SOURCES)))
    try:
        datetime.datetime.strptime(str(record.get("decided_on") or ""), "%Y-%m-%d")
    except ValueError:
        problems.append("decided_on %r is not a YYYY-MM-DD date" % record.get("decided_on"))
    recorded_by = str(record.get("recorded_by") or "")
    if not recorded_by.strip():
        problems.append("recorded_by is empty")
    elif recorded_by.strip() == maker.strip():
        problems.append("recorded_by equals decision_maker; the recording interface is never the "
                        "decider")
    if record.get("status") != "recorded":
        problems.append("status %r is not 'recorded'" % record.get("status"))
    defaults = record.get("standing_defaults")
    if not isinstance(defaults, dict):
        problems.append("standing_defaults is missing")
    else:
        appearance = defaults.get("pdf_appearance")
        if not isinstance(appearance, dict) or \
                not PROFILE_REF_RX.fullmatch(str(appearance.get("profile") or "")) or \
                not VERSION_RX.fullmatch(str(appearance.get("version") or "")):
            problems.append("standing_defaults.pdf_appearance pins no exact profile@version")
        pairings = defaults.get("family_pairings")
        if not isinstance(pairings, dict) or sorted(pairings) != sorted(expected_families):
            problems.append("standing_defaults.family_pairings must pair exactly the families %s"
                            % list(expected_families))
        else:
            for family, pairing in pairings.items():
                if not isinstance(pairing, dict) or \
                        not PROFILE_REF_RX.fullmatch(str(pairing.get("profile") or "")) or \
                        not VERSION_RX.fullmatch(str(pairing.get("version") or "")):
                    problems.append("family pairing %s pins no exact profile@version" % family)
        # THE STANDING VISUAL ARRANGEMENT. Since the 2026-08-20 epoch, an epoch record must
        # select the visual-stimulus contract: a versioned pair binding the technical contract
        # record AND the separate owner activation record, each by safe path and SHA-256. The
        # four earlier epochs — recognized ONLY by their exact recorded (path, digest) pairs —
        # legitimately predate the arrangement and carry none.
        if not is_pre_visual_epoch(record_ref, record_sha256):
            problems += _visual_selection_problems(defaults.get("visual_contract"))
    if not isinstance(record.get("human_reserved"), list) or not record.get("human_reserved"):
        problems.append("human_reserved is empty; a decision record names what stays with the human")
    grants = record.get("grants_no_authority")
    if not isinstance(grants, dict) or sorted(grants) != sorted(GRANT_KEYS) or \
            any(grants.get(key) is not False for key in GRANT_KEYS):
        problems.append("grants_no_authority must assert exactly %s, every one false"
                        % list(GRANT_KEYS))
    if not str(record.get("limitations") or "").strip():
        problems.append("limitations is empty; a decision record states its own ceiling")
    return problems


def selector_problems(selector, root=None):
    root = Path(root or ROOT)
    problems = []
    if not isinstance(selector, dict):
        return ["the default selector is not a mapping"]
    if selector.get("schema_type") != SELECTOR_SCHEMA:
        problems.append("selector schema_type %r is not %s" % (selector.get("schema_type"),
                                                               SELECTOR_SCHEMA))
    if not str(selector.get("selector_version") or "").strip():
        problems.append("selector_version is empty")

    def entry_problems(entry, what):
        found = []
        if not isinstance(entry, dict):
            return ["%s is not a mapping" % what]
        if not SLUG_RX.fullmatch(str(entry.get("decision_id") or "")):
            found.append("%s decision_id is not a slug" % what)
        reference = str(entry.get("record") or "").replace("\\", "/")
        if not reference.startswith("decisions/") or ".." in reference.split("/"):
            found.append("%s record %r is outside the governed decisions/ route" % (what,
                                                                                    reference))
            return found
        path = root / Path(*reference.split("/"))
        if not path.is_file():
            found.append("%s record %s does not exist" % (what, reference))
            return found
        actual = hashlib.sha256(path.read_bytes()).hexdigest()
        if actual != entry.get("sha256"):
            found.append("%s record %s does not hash to its pinned digest; epoch records are "
                         "IMMUTABLE, so a drifted record is a defect, not an update"
                         % (what, reference))
        try:
            record = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        except yaml.YAMLError:
            return found + ["%s record %s is unreadable" % (what, reference)]
        if record.get("schema_type") != DECISION_SCHEMA:
            found.append("%s record %s is not an %s record" % (what, reference, DECISION_SCHEMA))
        if record.get("decision_id") != entry.get("decision_id"):
            found.append("%s names one epoch and identifies another" % what)
        return found

    problems += entry_problems(selector.get("current_epoch"), "current_epoch")
    known = selector.get("known_epochs")
    if not isinstance(known, list) or not known:
        problems.append("known_epochs is empty")
        return problems
    current_count = 0
    listed = set()
    for n, entry in enumerate(known, 1):
        what = "known epoch %d" % n
        problems += entry_problems(entry, what)
        if isinstance(entry, dict):
            listed.add(str(entry.get("record") or "").replace("\\", "/"))
            if entry.get("status") == "current":
                current_count += 1
            elif entry.get("status") != "superseded":
                problems.append("%s status %r is not current or superseded" % (what,
                                                                               entry.get("status")))
    if current_count != 1:
        problems.append("known_epochs must mark exactly one epoch current (found %d)"
                        % current_count)
    current = selector.get("current_epoch")
    if isinstance(current, dict) and \
            str(current.get("record") or "").replace("\\", "/") not in listed:
        problems.append("the current epoch is not listed among known_epochs")
    epoch_dir = root / "decisions" / "assessment_production"
    if epoch_dir.is_dir():
        for probe in sorted(epoch_dir.glob("*.yml")):
            try:
                record = yaml.safe_load(probe.read_text(encoding="utf-8")) or {}
            except yaml.YAMLError:
                continue
            if record.get("schema_type") == DECISION_SCHEMA and record.get("standing_defaults"):
                reference = "decisions/assessment_production/" + probe.name
                if reference not in listed:
                    problems.append("epoch record %s carries standing defaults but is not listed "
                                    "in the selector; an unlisted epoch is a default nobody can "
                                    "audit" % reference)
    return problems


# =====================================================================================================
def _valid_plan_fixture():
    return {
        "schema_type": SCHEMA, "plan_id": "adp-synthetic-check", "kernel_version": "0.1.0",
        "course": {"title": "Introductory Statistics (synthetic)", "label": "STAT 20100",
                   "term": "Fall 2026"},
        "public_sources": [
            {"source_id": "syllabus", "title": "Course outline (synthetic)",
             "role": "coverage_basis", "access": ACCESS_LOCAL_FILE,
             "path": "course_sources/syllabus.md", "sha256": "ab" * 32},
            {"source_id": "notes", "title": "Public unit notes (synthetic)",
             "role": "topic_reference", "access": ACCESS_LOCAL_MANIFEST,
             "manifest_path": "course_sources/notes.manifest.yml",
             "manifest_sha256": "cd" * 32},
            {"source_id": "page", "title": "Department page (synthetic)",
             "role": "style_reference", "access": ACCESS_URL_REFERENCE,
             "url": "https://example.edu/synthetic"}],
        "assessment": {"family": "problem_set", "title": "Unit Review",
                       "purpose": "Ordinary synthetic review practice."},
        "coverage": {"units": ["Unit 2"], "topics": ["Descriptive measures"],
                     "outcomes": ["Compute and interpret summary measures."]},
        "expectations": {"student_time_minutes": 45, "item_count": 4,
                         "item_types": ["short_answer", "multi_part"]},
        "balance": {"interpretation": "moderate", "computation": "heavy",
                    "visual_reasoning": "light", "explanation": "moderate", "transfer": "none"},
        "allowed_resources": ["Calculator"],
        "response": {"medium": "on_paper", "response_space_policy": "inherit"},
        "adjustments": [],
        "target_root": "D:/synthetic-draft-home/unit-review",
        "ceiling": {key: True for key in CEILING_KEYS},
        "unresolved_assumptions": [], "unresolved_blockers": [],
    }


def _visual_fixture_block(**over):
    """One structurally valid successor declaration for the self-test mutations."""
    stimulus = {"stimulus_id": "vs-1", "display_kind": "histogram",
                "role": "interpretation_target",
                "source_relationship": "fresh_course_grammar",
                "description": "Histogram of six bars for the reading questions.",
                "format": "png", "sha256": "ab" * 32,
                "print_constraints": {"width_fraction": 0.6,
                                       "grayscale": "designed_for_grayscale"},
                "placement": {"item": "item-1"}}
    stimulus.update(over)
    return {"visual_contract": _visual_contract_fixture(),
            "visual_stimuli": [stimulus]}


def _visual_contract_fixture():
    """Shape-valid dummy pins: the structural checker is PURE, so record corroboration
    (the activation gate) is exercised at the kernel and package seams, never here."""
    return {"version": "0.2.0",
            "contract_record": "decisions/synthetic/visual_contract_proposal.yml",
            "contract_sha256": "ab" * 32,
            "activation_record": "decisions/synthetic/visual_contract_activation.yml",
            "activation_sha256": "cd" * 32}


def _content_origin_fixture(**over):
    """One structurally valid existing-source block (dummy digests; corroboration is a kernel and
    package seam, never this pure checker)."""
    block = {"mode": CONTENT_ORIGIN_MODE,
             "access_grant_ref": "access_grant.synthetic.yml", "access_grant_sha256": "ab" * 32,
             "proposal_ref": "decisions/assessment_production/"
                             "assessment_draft_existing_source_contract_v01_proposal.yml",
             "proposal_sha256": "cd" * 32,
             "activation_ref": "decisions/assessment_production/"
                               "synthetic_existing_source_activation.yml",
             "activation_sha256": "ef" * 32,
             "private_root_identity": "synthetic-prior-root",
             "prior_source_ref": PRIOR_SOURCE_REF, "prior_source_sha256": "12" * 32,
             "prior_source_id": "ads-synthetic-prior", "prior_plan_digest": "34" * 32,
             "prior_approval_id": "ada-synthetic-prior-12345678",
             "prior_approval_sha256": "56" * 32, "prior_receipt_sha256": "78" * 32,
             "prior_pdf_sha256": "9a" * 32,
             "permitted_changes": ["plan_binding", "document_language", "figure_alt_text"]}
    for key, value in over.items():
        if value is None:
            block.pop(key, None)
        else:
            block[key] = value
    return block


def self_test():
    errs = []
    clean = _valid_plan_fixture()
    found = pre_resolution_problems(clean)
    if found:
        errs.append("clean pre-resolution plan rejected: %s" % found)
    if not validate_plan(clean):
        errs.append("an unresolved plan passed the resolved-plan gate")
    visual = _valid_plan_fixture()
    visual["balance"] = dict(visual["balance"], visual_reasoning="moderate")
    visual.update(_visual_fixture_block())
    found = pre_resolution_problems(visual)
    if found:
        errs.append("clean visual-successor plan rejected: %s" % found)
    mutations = (
        ("unknown field", lambda p: p.update({"surprise": 1})),
        ("visual stimuli without a contract",
         lambda p: p.update({"visual_stimuli": []})),
        ("decorative stimulus role",
         lambda p: p.update(_visual_fixture_block(role="decorative"))),
        ("unresolved visual commitment",
         lambda p: (p["balance"].update({"visual_reasoning": "moderate"}),
                    p.update({"visual_contract": _visual_contract_fixture()}))),
        ("contract without its authority pins",
         lambda p: p.update({"visual_contract": {"version": "0.2.0"}})),
        ("traversal pinned record path",
         lambda p: p.update({"visual_contract": dict(
             _visual_contract_fixture(),
             contract_record="decisions/../secrets.yml")})),
        ("stimulus without a placement",
         lambda p: p.update(_visual_fixture_block(placement=None))
         or p["visual_stimuli"][0].pop("placement")),
        ("interpretation target under a none balance",
         lambda p: (p["balance"].update({"visual_reasoning": "none"}),
                    p.update(_visual_fixture_block()))),
        ("raw pdf stimulus format",
         lambda p: p.update(_visual_fixture_block(format="pdf"))),
        ("reuse without a named source",
         lambda p: p.update(_visual_fixture_block(
             source_relationship="direct_teaching_reuse"))),
        ("waiver with nothing to waive",
         lambda p: (p["balance"].update({"visual_reasoning": "none"}),
                    p.update({"visual_contract": _visual_contract_fixture(),
                              "visual_waiver": {"rationale":
                                                "there is no visual commitment on this "
                                                "plan so this waiver waives nothing"}}))),
        ("private bank", lambda p: p.update({"question_bank": "spring"})),
        ("private access", lambda p: p["public_sources"][0].update({"access": "private_folder"})),
        ("no byte-bound alignment source",
         lambda p: p["public_sources"][0].update({"role": "style_reference"})),
        ("url reference claiming coverage",
         lambda p: p["public_sources"][2].update({"role": "coverage_basis"})),
        ("described-only claiming outcomes",
         lambda p: p["public_sources"].append(
             {"source_id": "hearsay", "title": "Described (synthetic)", "role": "outcome_basis",
              "access": ACCESS_DESCRIBED_ONLY})),
        ("source missing its digest", lambda p: p["public_sources"][0].pop("sha256")),
        ("source digest not hex", lambda p: p["public_sources"][0].update({"sha256": "nope"})),
        ("traversing source path",
         lambda p: p["public_sources"][0].update({"path": "../outside/syllabus.md"})),
        ("absolute source path",
         lambda p: p["public_sources"][0].update({"path": "D:/elsewhere/syllabus.md"})),
        ("unc source path",
         lambda p: p["public_sources"][0].update({"path": "//server/share/syllabus.md"})),
        ("trailing-dot source segment",
         lambda p: p["public_sources"][0].update({"path": "course_sources./syllabus.md"})),
        ("duplicate source id",
         lambda p: p["public_sources"][1].update({"source_id": "syllabus"})),
        ("two sources bound to one file",
         lambda p: p["public_sources"].__setitem__(1, {
             "source_id": "second", "title": "Second (synthetic)", "role": "topic_reference",
             "access": ACCESS_LOCAL_FILE, "path": "course_sources/syllabus.md",
             "sha256": "ef" * 32})),
        ("unknown source field", lambda p: p["public_sources"][0].update({"snapshot": "x"})),
        ("manifest source missing its manifest",
         lambda p: p["public_sources"][1].pop("manifest_path")),
        ("url source with no url", lambda p: p["public_sources"][2].pop("url")),
        ("url source not https",
         lambda p: p["public_sources"][2].update({"url": "http://example.edu/x"})),
        ("bad family", lambda p: p["assessment"].update({"family": "oral_exam"})),
        ("bad balance", lambda p: p["balance"].update({"computation": "extreme"})),
        ("bad ceiling", lambda p: p["ceiling"].update({"no_lms": False})),
        ("traversing target", lambda p: p.update({"target_root": "D:/a/../b"})),
        ("machine label", lambda p: p["course"].update({"label": "runbook alpha"})),
        ("bad minutes", lambda p: p["expectations"].update({"student_time_minutes": 2})),
        ("bad medium", lambda p: p["response"].update({"medium": "online_form"})),
    )
    for label, mutate in mutations:
        plan = copy.deepcopy(clean)
        mutate(plan)
        if not pre_resolution_problems(plan):
            errs.append("mutation not caught: %s" % label)

    # --- the existing-governed-source block: a clean declaration passes, every forbidden authority
    # field, every absolute path, and every widened vocabulary refuses BY NAME
    origin_plan = _valid_plan_fixture()
    origin_plan["content_origin"] = _content_origin_fixture()
    found = pre_resolution_problems(origin_plan)
    if found:
        errs.append("clean existing-source plan rejected: %s" % found)
    origin_plan["content_origin"]["origin_description"] = origin_description_for(
        origin_plan["content_origin"]["permitted_changes"])
    if pre_resolution_problems(origin_plan):
        errs.append("a plan carrying its own derived origin_description was rejected")
    if not _content_origin_problems(_content_origin_fixture(), resolved=True):
        errs.append("a resolved existing-source block without origin_description was not caught")
    origin_mutations = [
        ("forbidden %s" % key, {key: "Morgan Reviewer" if key != "prior_draft_root"
                                else "D:/prior/draft"})
        for key in CONTENT_ORIGIN_FORBIDDEN
    ] + [
        ("unknown field", {"surprise": 1}),
        ("bad mode", {"mode": "fresh"}),
        ("absolute grant ref", {"access_grant_ref": "D:/grants/access.yml"}),
        ("unc grant ref", {"access_grant_ref": "//server/share/access.yml"}),
        ("traversing grant ref", {"access_grant_ref": "../access.yml"}),
        ("activation outside decisions", {"activation_ref": "controls/activation.yml"}),
        ("proposal nested too deep",
         {"proposal_ref": "decisions/assessment_production/sub/proposal.yml"}),
        ("proposal equals activation",
         {"activation_ref": "decisions/assessment_production/"
                            "assessment_draft_existing_source_contract_v01_proposal.yml"}),
        ("short digest", {"prior_pdf_sha256": "abc"}),
        ("uppercase digest", {"prior_plan_digest": "AB" * 32}),
        ("bad root identity", {"private_root_identity": "D:/root"}),
        ("loose prior source", {"prior_source_ref": "children/homework.source.yml"}),
        ("bad prior approval id", {"prior_approval_id": "apa-not-a-draft-approval"}),
        ("half program pair", {"prior_program_approval_id": "apa-synthetic-program-12345678"}),
        ("bad program id", {"prior_program_approval_id": "ada-wrong-kind",
                            "prior_program_plan_digest": "bc" * 32}),
        ("widened vocabulary", {"permitted_changes": ["plan_binding", "prompt_text"]}),
        ("missing plan_binding", {"permitted_changes": ["figure_alt_text"]}),
        ("empty vocabulary", {"permitted_changes": []}),
        ("repeated vocabulary", {"permitted_changes": ["plan_binding", "plan_binding"]}),
        ("forged description", {"origin_description": "written fresh for this plan"}),
        ("absolute path inside a value", {"prior_source_id": "C:/anything"}),
    ]
    for label, over in origin_mutations:
        plan = copy.deepcopy(origin_plan)
        plan["content_origin"] = _content_origin_fixture(**over)
        if not pre_resolution_problems(plan):
            errs.append("existing-source mutation not caught: %s" % label)
    missing_required = _content_origin_fixture()
    del missing_required["prior_receipt_sha256"]
    if not _content_origin_problems(missing_required, resolved=False):
        errs.append("an existing-source block missing a required field was not caught")

    clean_manifest = {"schema_type": MANIFEST_SCHEMA, "manifest_id": "synthetic-notes",
                      "title": "Synthetic notes",
                      "files": [{"path": "notes/unit-02.md", "sha256": "ab" * 32}]}
    found = manifest_problems(clean_manifest)
    if found:
        errs.append("clean source manifest rejected: %s" % found)
    for label, mutate in (
            ("unknown manifest field", lambda m: m.update({"extra": 1})),
            ("manifest wrong schema", lambda m: m.update({"schema_type": "other"})),
            ("manifest traversing path", lambda m: m["files"][0].update({"path": "../x.md"})),
            ("manifest absolute path", lambda m: m["files"][0].update({"path": "/etc/x"})),
            ("manifest bad digest", lambda m: m["files"][0].update({"sha256": "nope"})),
            ("manifest duplicate file", lambda m: m["files"].append(dict(m["files"][0]))),
            ("manifest empty file list", lambda m: m.update({"files": []}))):
        candidate = copy.deepcopy(clean_manifest)
        mutate(candidate)
        if not manifest_problems(candidate):
            errs.append("manifest mutation not caught: %s" % label)

    selector_path = Path(ROOT) / "decisions" / "assessment_production" / \
        "assessment_draft_current_default.yml"
    if selector_path.is_file():
        selector = yaml.safe_load(selector_path.read_text(encoding="utf-8"))
        found = selector_problems(selector, ROOT)
        if found:
            errs.append("the recorded default selector does not validate: %s" % found)
        current = selector.get("current_epoch") or {}
        epoch_path = Path(ROOT) / str(current.get("record") or "")
        if epoch_path.is_file():
            record = yaml.safe_load(epoch_path.read_text(encoding="utf-8"))
            found = decision_record_problems(record)
            if found:
                errs.append("the recorded current epoch does not validate: %s" % found)
            bad = dict(record)
            bad["decision_maker"] = "the harness"
            if not decision_record_problems(bad):
                errs.append("a machine decision_maker was not caught")
            stripped = dict(record)
            stripped["standing_defaults"] = {
                k: v for k, v in record["standing_defaults"].items()
                if k != "visual_contract"}
            if not decision_record_problems(stripped):
                errs.append("a current epoch missing its standing visual selection was not "
                            "caught")
            hollow = dict(record)
            hollow["standing_defaults"] = dict(record["standing_defaults"],
                                               visual_contract={"version": "0.2.0"})
            if not decision_record_problems(hollow):
                errs.append("a standing visual selection without its authority pins was not "
                            "caught")
    return errs


def main(argv=None):
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--path", help="a plan YAML to validate as a resolved plan")
    args = parser.parse_args(argv)
    if args.self_test:
        errs = self_test()
        for err in errs:
            print("SELF-TEST FAIL: %s" % err)
        print("check_assessment_draft_plan_structure self-test: %s"
              % ("FAIL" if errs else "OK"))
        return 1 if errs else 0
    if args.path:
        plan = yaml.safe_load(open(args.path, encoding="utf-8"))
        problems = validate_plan(plan)
        for problem in problems:
            print("FINDING: %s" % problem)
        print("plan: %s" % ("FAIL" if problems else "OK"))
        return 1 if problems else 0
    parser.print_help()
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
