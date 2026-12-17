#!/usr/bin/env python3
"""Bounded v3 Assessment Production runtime: private, key-free student drafts.

This is a v3-native rewrite of the safe core of the frozen v2 draft generator.
It has no v2 runtime dependency.  It plans before writing, confines every read
and write to explicit roots, writes transactionally, and produces only a
private key-free student-draft package.  Verification, keying, secure
variants, student-final, instructor companion, PDF, delivery, LMS, and
release are intentionally outside this executor.
"""
from __future__ import annotations

import hashlib
import os
import re
import shutil
import tempfile
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent

import _name_screen  # noqa: E402  (the shared name matcher every name screen applies)
import check_ap_access_grant as access_check  # noqa: E402
import check_ap_package_structure as package_check  # noqa: E402
import check_ap_private_boundary as boundary_check  # noqa: E402
import check_ap_private_draft_runtime as runtime_check  # noqa: E402
import check_public_assessment_outline_structure as outline_check  # noqa: E402
import check_public_boundary_scan as public_boundary_check  # noqa: E402
import check_run_report_structure as report_check  # noqa: E402
from _boundary_terms import PUBLIC_RENDER_SEGMENTS  # noqa: E402
from _key_free_draft_safety import (  # noqa: E402
    FORBIDDEN_DRAFT_TEXT_RX, canonical_field_name, forbidden_match, is_held_ref, is_opaque_card_id,
    is_opaque_prompt_id, is_reason_code, unsafe_visible_markup_match,
)
import polish_resolver as resolver  # noqa: E402


RUNBOOK = "runbook:assessment_production:produce_private_drafts_core"
AUTOMATION_MARKERS = {"agent", "automation", "automated", "bot", "engine", "model", "runtime", "script", "system"}
UNSAFE_PATH_SEGMENTS = frozenset(PUBLIC_RENDER_SEGMENTS) | {
    "lms", "lms_export", "lms_exports", "rendered_site",
}
UNSAFE_PATH_TOKENS = {re.sub(r"[^a-z0-9]+", "", value.casefold()) for value in UNSAFE_PATH_SEGMENTS} | {
    "publicsite", "siteoutput", "renderedsite", "lmsexport", "lmsexports",
}
LMS_TARGET_TOKENS = {
    "lms", "lmsstage", "lmsstaging", "lmsexport", "lmsexports",
    "canvas", "canvasexport", "canvasexports", "canvasimport", "canvasimports", "canvasstaging",
    "blackboard", "blackboardexport", "blackboardexports", "blackboardstaging",
    "moodle", "moodleexport", "moodleexports", "moodlestaging",
    "gradebook", "gradebooks", "brightspace", "brightspaceexport", "brightspaceexports", "d2l", "d2lexport", "d2lexports",
}
SAFE_ID_RX = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]*$")
FORBIDDEN_CONTENT_RX = FORBIDDEN_DRAFT_TEXT_RX
FORBIDDEN_DRAFT_FIELD_NAMES = {
    "answer", "answers", "answer_key", "answer_keys", "answer_sheet", "correct_answer", "correct_answers",
    "correct_option", "correct_options", "correct_choice", "correct_choices", "correct_response", "correct_responses",
    "expected_answer", "expected_answers", "expected_result", "expected_results", "expected_response", "expected_responses",
    "mark_scheme", "mark_schemes", "marking_scheme", "marking_schemes",
    "final_answer", "model_answer", "model_answers", "worked_solution", "worked_solutions", "solution",
    "solutions", "key", "keys", "rubric", "rubric_detail", "scoring", "scoring_detail", "grading_key",
    "grading_rubric", "points", "point_value", "point_values", "points_per_item", "due_date", "due_dates",
    "secure_exam", "secure_variant", "lms", "lms_id", "canvas", "blackboard", "moodle", "gradebook",
    "delivery", "student_final",
}
FORBIDDEN_DRAFT_FIELD_COMPACT = {name.replace("_", "") for name in FORBIDDEN_DRAFT_FIELD_NAMES}


class AssessmentRuntimeError(RuntimeError):
    """A fail-closed refusal; transaction cleanup is handled by execute()."""


def load_yaml(path: Path):
    try:
        with path.open(encoding="utf-8") as f:
            data = yaml.safe_load(f)
    except (OSError, yaml.YAMLError) as e:
        raise AssessmentRuntimeError("cannot read YAML record %s: %s" % (path, e)) from e
    if not isinstance(data, dict):
        raise AssessmentRuntimeError("YAML record is not a mapping: %s" % path)
    return data


def dump_yaml(data, path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as f:
        yaml.safe_dump(data, f, sort_keys=False, allow_unicode=True)


def write_text(text, path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(str(text).rstrip() + "\n", encoding="utf-8", newline="\n")


def _is_link_like(path: Path):
    """Treat symlinks and Windows junctions as root-containment escapes."""
    try:
        junction = getattr(path, "is_junction", None)
        return path.is_symlink() or bool(junction and junction())
    except OSError:
        # A failed link-status query is not safe evidence that a declared path
        # is ordinary; fail closed before reading or writing it.
        return True


def _resolve_under(root: Path, value, label, *, must_exist=False):
    if not isinstance(value, (str, Path)) or not str(value).strip():
        raise AssessmentRuntimeError("%s must be a non-empty path relative to its declared root" % label)
    raw = Path(str(value))
    if raw.is_absolute():
        raise AssessmentRuntimeError("%s must be root-relative, not absolute: %s" % (label, value))
    if ".." in raw.parts:
        raise AssessmentRuntimeError("%s contains a traversal segment: %s" % (label, value))
    root = root.resolve()
    candidate = (root / raw).resolve()
    try:
        candidate.relative_to(root)
    except ValueError as e:
        raise AssessmentRuntimeError("%s escapes its declared root: %s" % (label, value)) from e
    if must_exist and not candidate.exists():
        raise AssessmentRuntimeError("%s does not exist under its declared root: %s" % (label, value))
    return candidate


def _resolve_private_read_under(private_root: Path, value):
    """Resolve one named private read while refusing link/junction redirection.

    Canonical containment alone is insufficient for a named-material grant:
    ``approved.yml`` could be a symlink to another file *inside* the same
    private root.  The grant names the logical file, so every component from
    the declared root to that logical path must be an ordinary directory/file
    before content can be read.
    """
    if private_root is None:
        raise AssessmentRuntimeError("private_root is required before resolving a private read")
    if not isinstance(value, (str, Path)) or not str(value).strip():
        raise AssessmentRuntimeError("private read must be a non-empty path relative to private_root")
    raw = Path(str(value))
    if raw.is_absolute() or ".." in raw.parts:
        raise AssessmentRuntimeError("private read has an unsafe path: %s" % value)
    current = private_root
    for part in raw.parts:
        current = current / part
        if _is_link_like(current):
            raise AssessmentRuntimeError("private read path may not traverse a symlink or junction: %s" % value)
    return _resolve_under(private_root, raw, "private read", must_exist=True)


def _substantive(value, minimum_words=4):
    return len([part for part in re.split(r"\W+", str(value or "")) if part]) >= minimum_words


def _human(name, label):
    text = str(name or "").strip()
    # rule B (scripts/_name_screen.py): the substring test AND the shared name matcher, so "Jo Agentson" passes
    if not text or (any(marker in text.lower() for marker in AUTOMATION_MARKERS)
                    and _name_screen.matches(text, AUTOMATION_MARKERS)):
        raise AssessmentRuntimeError("%s must name a human; automation/state/records may not authorize this run" % label)
    return text


def _safe_id(value, label):
    text = str(value or "").strip()
    if not SAFE_ID_RX.fullmatch(text):
        raise AssessmentRuntimeError("%s must match %s (got %r)" % (label, SAFE_ID_RX.pattern, value))
    return text


def _opaque_card_id(value, label="card_id"):
    """Validate a card id that can safely appear in student-draft metadata."""
    text = _safe_id(value, label)
    if not is_opaque_card_id(text):
        raise AssessmentRuntimeError("%s must use opaque card-<digits> syntax; semantic student-visible ids are refused" % label)
    return text


def _opaque_prompt_id(value, label):
    """Validate a prompt id that can safely appear in student-draft hold refs."""
    text = _safe_id(value, label)
    if not is_opaque_prompt_id(text):
        raise AssessmentRuntimeError("%s must use opaque prompt-<digits> syntax; semantic student-visible ids are refused" % label)
    return text


def _unsafe_path(path: Path):
    return any((token := re.sub(r"[^a-z0-9]+", "", str(part).casefold())) in UNSAFE_PATH_TOKENS
               or token in LMS_TARGET_TOKENS for part in path.parts)


def _paths_overlap(first: Path, second: Path):
    """True when two canonical roots are equal or one contains the other."""
    try:
        first.relative_to(second)
        return True
    except ValueError:
        try:
            second.relative_to(first)
            return True
        except ValueError:
            return False


def _public_read_root_is_unsafe(path: Path):
    """Reject non-public operational roots without treating a public source dir as a write target."""
    forbidden = {"lms", "lmsexport", "lmsexports", "assessmentproduction", "renderedsite", "siteoutput",
                 "site", "render", "rendered", "export", "exports", "dist", "book", "freeze", "output"}
    return any((token := re.sub(r"[^a-z0-9]+", "", str(part).casefold())) in forbidden
               or token in LMS_TARGET_TOKENS for part in path.parts)


def _target_has_public_project_markers(path: Path):
    """Refuse an obvious public course/render tree as an AP private write root.

    A neutral directory name alone cannot prove private classification; that
    residual operator attestation is recorded in the receipt limitations. This
    guard nevertheless closes both direct targeting and a neutral child nested
    below a Quarto/public course root.
    """
    found, current, initial = [], path.resolve(), path.resolve()
    while True:
        # A Quarto/manifest marker identifies a public course root at every
        # lineage level. A render-output child is relevant only on the declared
        # target/private root itself; an unrelated sibling `_site` below a
        # common temporary parent is not evidence that this root is public.
        markers = ("_quarto.yml", "public_surface_manifest.yml")
        if current == initial:
            markers += ("_site", "_book", "_freeze")
        for marker in markers:
            if (current / marker).exists():
                found.append("%s/%s" % (current, marker))
        if current.name in {"_site", "_book", "_freeze"}:
            found.append(str(current))
        if current.parent == current:
            break
        current = current.parent
    return found


def _scan_forbidden_content(node, where="input"):
    if isinstance(node, dict):
        for key, value in node.items():
            key_text = canonical_field_name(key)
            if key_text in FORBIDDEN_DRAFT_FIELD_NAMES or key_text.replace("_", "") in FORBIDDEN_DRAFT_FIELD_COMPACT:
                raise AssessmentRuntimeError("key-free student-draft input has forbidden field %r at %s" % (key, where))
            _scan_forbidden_content(value, "%s.%s" % (where, key))
    elif isinstance(node, list):
        for index, value in enumerate(node):
            _scan_forbidden_content(value, "%s[%d]" % (where, index))
    elif isinstance(node, str):
        match = forbidden_match(node)
        if match:
            raise AssessmentRuntimeError("key-free student-draft input leaks %r at %s" % (match.group(0), where))


def _validate_authorization(request):
    auth = request.get("human_authorization")
    if not isinstance(auth, dict):
        raise AssessmentRuntimeError("human_authorization must be a mapping with explicit named-human produce_private authority")
    if auth.get("value") != "produce_private":
        raise AssessmentRuntimeError("Assessment Production requires explicit produce_private authorization")
    if not str(auth.get("grant_ref") or "").strip():
        raise AssessmentRuntimeError("produce_private authorization has no human grant reference")
    _human(auth.get("granted_by"), "human_authorization.granted_by")
    if not _substantive(auth.get("scope")):
        raise AssessmentRuntimeError("produce_private authorization has no substantive scope")
    if str(auth.get("source") or "").strip() not in {"direct_human_request", "explicit_decision_file"}:
        raise AssessmentRuntimeError("human_authorization.source must be direct_human_request or explicit_decision_file")


def _validate_resolution(request):
    selection = request.get("resolution")
    if not isinstance(selection, dict):
        raise AssessmentRuntimeError("resolution must be a v3 selection request")
    if selection.get("requested_runbook") != RUNBOOK:
        raise AssessmentRuntimeError("this executor dispatches only %s" % RUNBOOK)
    operation = selection.get("operation")
    if not isinstance(operation, dict):
        raise AssessmentRuntimeError("resolution.operation must be a mapping")
    expected = {"lane": "assessment_production", "owner": "assessment_production",
                "authorization": "produce_private", "target_surface": "private"}
    for field, value in expected.items():
        if operation.get(field) != value:
            raise AssessmentRuntimeError("resolution.operation.%s must be %r" % (field, value))
    try:
        return resolver.resolve(selection, root=str(ROOT))
    except Exception as e:
        raise AssessmentRuntimeError("v3 resolver refused private-draft core operation: %s" % e) from e


def _private_root_fingerprint(private_root: Path):
    """A stable local-root binding for a named private-read grant.

    It deliberately fingerprints the canonical declared root path, not private
    content.  A grant for root A therefore fails before any read if an operator
    substitutes root B with the same relative filenames.
    """
    canonical = private_root.resolve().as_posix().casefold()
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def _read_grant(request, private_reads, private_root):
    grant = request.get("private_content_access_grant")
    if not private_reads:
        if grant not in (None, {}, ""):
            raise AssessmentRuntimeError("private_content_access_grant is present but private_reads is empty; no grant may be synthesized or implied")
        return None
    if private_root is None:
        raise AssessmentRuntimeError("private_root is required when private_reads is non-empty")
    if not isinstance(grant, dict):
        raise AssessmentRuntimeError("named private-content access grant is required before reading private material")
    allowed_grant_fields = {"grant_id", "private_root_identity", "private_root_fingerprint", "named_material",
                            "purpose", "read_permission", "scope", "granted_by", "boundary_statement"}
    extra_fields = set(grant) - allowed_grant_fields
    if extra_fields:
        raise AssessmentRuntimeError("private-content access grant carries unsupported/content-bearing field(s): %s" % sorted(extra_fields))
    _human(grant.get("granted_by"), "private_content_access_grant.granted_by")
    if not str(grant.get("grant_id") or "").strip():
        raise AssessmentRuntimeError("private-content access grant has no grant_id")
    _safe_id(grant.get("private_root_identity"), "private_content_access_grant.private_root_identity")
    if str(grant.get("private_root_fingerprint") or "") != _private_root_fingerprint(private_root):
        raise AssessmentRuntimeError("private-content access grant does not bind to the canonical declared private_root")
    if str(grant.get("read_permission") or "").lower() != "granted":
        raise AssessmentRuntimeError("private-content access grant does not grant read_permission")
    if not _substantive(grant.get("purpose")):
        raise AssessmentRuntimeError("private-content access grant has no substantive purpose")
    if not _substantive(grant.get("scope")):
        raise AssessmentRuntimeError("private-content access grant has no substantive scope")
    if not isinstance(grant.get("boundary_statement"), str) or not grant["boundary_statement"].strip():
        raise AssessmentRuntimeError("private-content access grant has no boundary_statement")
    named_material = grant.get("named_material")
    if not isinstance(named_material, list) or not named_material:
        raise AssessmentRuntimeError("private-content access grant has no named_material list")
    grant_paths = []
    for index, material in enumerate(named_material, start=1):
        if not isinstance(material, dict) or set(material) != {"path", "role", "status"} \
                or not all(isinstance(material.get(field), str) and material[field].strip() for field in ("path", "role", "status")):
            raise AssessmentRuntimeError("private-content access grant named_material[%d] must be exactly {path, role, status}" % index)
        path_value = material["path"].replace("\\", "/")
        if Path(path_value).is_absolute() or ".." in Path(path_value).parts:
            raise AssessmentRuntimeError("private-content access grant names an unsafe material path: %s" % material["path"])
        grant_paths.append(path_value)
    declared_paths = [str(item.get("path") if isinstance(item, dict) else item).replace("\\", "/") for item in private_reads]
    if sorted(grant_paths) != sorted(declared_paths) or len(set(grant_paths)) != len(grant_paths):
        raise AssessmentRuntimeError("private-content access grant named_material must exactly match declared private_reads")
    _scan_forbidden_content(grant, "private_content_access_grant")
    adapter = {"run": {"authorization": "produce_private", "state_claim": {}}, "grant": grant,
               "ap_content_refs": [str(item.get("path") if isinstance(item, dict) else item) for item in private_reads]}
    errs = access_check.validate(adapter)
    if errs:
        raise AssessmentRuntimeError("check:ap_access_grant refused private read: %s" % "; ".join(errs))
    return grant


def _private_read_paths(private_reads, private_root):
    paths = []
    for item in private_reads:
        ref = item.get("path") if isinstance(item, dict) else item
        paths.append(_resolve_private_read_under(private_root, ref))
    return paths


def _load_cards(request, private_paths, private_root):
    inputs = request.get("inputs")
    if not isinstance(inputs, dict):
        raise AssessmentRuntimeError("inputs must be a mapping")
    bundle_ref = inputs.get("private_card_bundle_ref")
    if bundle_ref:
        if private_root is None:
            raise AssessmentRuntimeError("private_root is required for private_card_bundle_ref")
        bundle_path = _resolve_private_read_under(private_root, bundle_ref)
        if bundle_path not in private_paths:
            raise AssessmentRuntimeError("private_card_bundle_ref is not declared in private_reads")
        bundle = load_yaml(bundle_path)
        cards = bundle.get("cards")
    else:
        package = request.get("package")
        if not isinstance(package, dict):
            raise AssessmentRuntimeError("package must be a mapping")
        cards = package.get("cards")
    if not isinstance(cards, list) or not cards:
        raise AssessmentRuntimeError("package.cards (or an authorized private card bundle) must be a non-empty list")
    return cards


def _validate_card(card, private_read_refs):
    if not isinstance(card, dict):
        raise AssessmentRuntimeError("card is not a mapping")
    cid = _opaque_card_id(card.get("card_id"))
    status = str(card.get("disposition") or card.get("status") or "").lower()
    if status not in {"produced", "held"}:
        raise AssessmentRuntimeError("card %s disposition must be produced or held" % cid)
    mechanism = card.get("mechanism")
    if not isinstance(mechanism, str) or not mechanism.strip():
        raise AssessmentRuntimeError("card %s mechanism must be non-empty text" % cid)
    families = card.get("attaches_to_families")
    if not isinstance(families, list) or not families \
            or not all(isinstance(family, str) and family.strip() for family in families):
        raise AssessmentRuntimeError("card %s attaches_to_families must be a non-empty list of text labels" % cid)
    if status == "held" and not is_reason_code(card.get("hold_reason")):
        raise AssessmentRuntimeError("held card %s has no reason-coded hold_reason" % cid)
    if status == "produced":
        for field in ("title", "instructions"):
            if field in card and not isinstance(card.get(field), str):
                raise AssessmentRuntimeError("produced card %s %s must be plain text, not structured content" % (cid, field))
            if field in card and unsafe_visible_markup_match(card.get(field)):
                raise AssessmentRuntimeError("produced card %s %s may not carry raw HTML or presentation/link TeX in the bounded key-free draft core" % (cid, field))
        prompts = card.get("prompts") or []
        if not isinstance(prompts, list) or not prompts:
            raise AssessmentRuntimeError("produced card %s has no real numbered prompts" % cid)
        prompt_ids = []
        for index, prompt in enumerate(prompts, start=1):
            if not isinstance(prompt, dict) or not isinstance(prompt.get("text"), str) or not prompt["text"].strip():
                raise AssessmentRuntimeError("produced card %s prompt %d must have id and text" % (cid, index))
            if unsafe_visible_markup_match(prompt["text"]):
                raise AssessmentRuntimeError("produced card %s prompt %d may not carry raw HTML or presentation/link TeX in the bounded key-free draft core" % (cid, index))
            if "starter_code" in prompt and not isinstance(prompt.get("starter_code"), str):
                raise AssessmentRuntimeError("produced card %s prompt %d starter_code must be plain text" % (cid, index))
            prompt_ids.append(_opaque_prompt_id(prompt.get("id"), "card %s prompt %d id" % (cid, index)))
        if len(prompt_ids) != len(set(prompt_ids)):
            raise AssessmentRuntimeError("produced card %s has duplicate prompt ids" % cid)
        if card.get("produces_numeric_or_model_answer") and not (card.get("held_answers") or []):
            raise AssessmentRuntimeError("produced numeric/model card %s must hold unverified answers with a reason" % cid)
    else:
        prompt_ids = []
    mode = str(card.get("source_mode") or "newly_authored_for_this_authorized_run")
    bank = card.get("bank_reference")
    if bank is not None:
        if not isinstance(bank, dict) or not all(str(bank.get(k) or "").strip() for k in ("path", "role", "status")):
            raise AssessmentRuntimeError("card %s bank_reference must be {path, role, status}" % cid)
        if str(bank["path"]).replace("\\", "/") not in private_read_refs:
            raise AssessmentRuntimeError("card %s bank_reference is not covered by declared private_reads" % cid)
    elif mode != "newly_authored_for_this_authorized_run":
        raise AssessmentRuntimeError("card %s has source_mode %r but no covered bank_reference" % (cid, mode))
    # Hold entries are handled immediately below as opaque ref/reason-code
    # pairs.  Do not lexical-scan their codes as prose; their restricted shape
    # is what prevents a hold from becoming an answer side channel.
    _scan_forbidden_content({k: v for k, v in card.items() if k != "held_answers"}, "card:%s" % cid)
    held_refs = set()
    for held in (card.get("held_answers") or []):
        if not isinstance(held, dict) or not is_held_ref(held.get("ref"), cid) \
                or str(held.get("ref")) not in {"%s:%s" % (cid, prompt_id) for prompt_id in prompt_ids} \
                or not is_reason_code(held.get("reason")):
            raise AssessmentRuntimeError("card %s has a held answer without opaque ref and reason code" % cid)
        extras = set(held) - {"ref", "reason"}
        if extras:
            raise AssessmentRuntimeError("held answer for %s emits a value/extra field %s; holds record ref+reason only"
                                        % (cid, sorted(extras)))
        held_refs.add(str(held["ref"]))
    if status == "produced" and card.get("produces_numeric_or_model_answer"):
        expected_held_refs = {"%s:%s" % (cid, prompt_id) for prompt_id in prompt_ids}
        if held_refs != expected_held_refs:
            raise AssessmentRuntimeError("produced numeric/model card %s must hold every prompt's unverified answer by opaque ref" % cid)
    return cid, status


def _student_markdown(card):
    cid = card["card_id"]
    front = {
        "schema_type": "ap_student_draft", "draft_id": "draft:%s" % cid, "card_ref": cid,
        "held_answers": card.get("held_answers") or [],
        "boundary_statement": "Private key-free student draft; later gates remain unavailable.",
    }
    header = yaml.safe_dump(front, sort_keys=False, allow_unicode=True).rstrip()
    lines = ["---", header, "---", "", "# %s" % str(card.get("title") or cid), "", str(card.get("instructions") or "Answer each numbered prompt and show your reasoning."), ""]
    for number, prompt in enumerate(card.get("prompts") or [], start=1):
        if not isinstance(prompt, dict) or not str(prompt.get("text") or "").strip():
            raise AssessmentRuntimeError("card %s has a malformed prompt" % cid)
        lines += ["%d. %s" % (number, prompt["text"])]
        starter = str(prompt.get("starter_code") or "").strip()
        if starter:
            lines += ["", "```text", starter, "```"]
        lines += [""]
    return "\n".join(lines)


def _native_card(card, status):
    out = {
        "schema_type": "assessment_production_card", "card_id": card["card_id"], "mechanism": card["mechanism"],
        "attaches_to_families": card["attaches_to_families"], "status": status,
        "produces_numeric_or_model_answer": bool(card.get("produces_numeric_or_model_answer")),
        "boundary_statement": "Private planning record. It carries no item text, key, solution, rubric, points, dates, secure variants, or LMS mechanics.",
    }
    if status == "held":
        out["hold_reason"] = card["hold_reason"]
    elif card.get("held_answers"):
        out["held_answer_refs"] = [{"ref": item["ref"], "reason": item["reason"]}
                                   for item in card["held_answers"]]
    if card.get("bank_reference") is not None:
        out["bank_reference"] = card["bank_reference"]
    return out


def _check_adapters(public_outline, cards, outputs, package_rel, grant, private_reads):
    """Invoke the runbook-declared package checks AND return one discharge record per check.

    These five checks were always genuinely invoked here, and they were recorded NOWHERE: the receipt
    hardcoded a three-entry `checks` list naming only run-resolution, run-report and the focused staged-package
    check. So the AP receipt under-reported its own verification, and a reader could not tell an invoked check
    from one that had been quietly dropped. Returning the records is what lets the receipt say what happened.
    """
    errs = []
    records = []

    def discharge(check_id, findings, reason=None):
        """Record one check's discharge. Findings still raise below; the record is written either way."""
        findings = list(findings or [])
        entry = {"check": check_id, "errors": findings,
                 "status": "passed_automated" if not findings else "blocked"}
        if findings:
            entry["status_reason"] = reason or "the checker returned findings"
        records.append(entry)
        return findings

    public_errors = outline_check.validate_outline(public_outline)
    boundary_errors = public_boundary_check.scan(public_outline)
    discharge("check:public_assessment_outline_structure", public_errors)
    discharge("check:public_boundary_scan", boundary_errors)
    public_errors = public_errors + boundary_errors
    if public_errors:
        errs.extend("public outline: %s" % e for e in public_errors)
    native_cards = outputs["native_cards"]
    manifest = outputs["manifest"]
    package_adapter = {
        "public_outline_owner": "authoring", "production_plan": {"planned": manifest["planned"]},
        "cards": native_cards, "manifest": {"planned": manifest["planned"], "produced": manifest["produced"],
                                                "held": manifest["held"], "deferred": manifest["deferred"]},
        "review_checklist": outputs["checklist"],
    }
    errs.extend("package: %s" % e for e in discharge("check:ap_package_structure",
                                                     package_check.validate(package_adapter)))
    all_paths = [str(Path(package_rel) / p) for p in outputs["relative_paths"]]
    package_boundary = {"artifact_kind": "private_package", "surface": "private", "render_excluded": True,
                        "paths": all_paths, "content": {}}
    errs.extend("package boundary: %s" % e for e in discharge("check:ap_private_boundary",
                                                              boundary_check.validate(package_boundary)))
    for card in cards:
        if str(card.get("disposition") or card.get("status")).lower() != "produced":
            continue
        cid = card["card_id"]
        draft_adapter = {"artifact_kind": "student_draft", "surface": "private",
                         "paths": [str(Path(package_rel) / "drafts" / (cid + ".student.md"))],
                         "content": {"prompts": card.get("prompts") or []}, "held_answers": card.get("held_answers") or []}
        errs.extend("draft %s: %s" % (cid, e) for e in discharge("check:ap_private_boundary",
                                                                 boundary_check.validate(draft_adapter)))
    if private_reads:
        adapter = {"run": {"authorization": "produce_private", "state_claim": {}}, "grant": grant,
                   "ap_content_refs": private_reads}
    else:
        # Explicitly exercise the checker\'s no-read branch: private draft writing is not a private-content
        # read, and the absence of a grant is intentional rather than a bypass.
        adapter = {"run": {"authorization": "produce_private", "state_claim": {}}, "grant": {},
                   "private_reads_declared": [], "ap_content_refs": []}
    errs.extend("access grant: %s" % e for e in discharge("check:ap_access_grant",
                                                          access_check.validate(adapter)))
    if errs:
        raise AssessmentRuntimeError("existing v3 checks refused generated package: %s" % "; ".join(errs))
    return records


def _artifact_digest(root: Path, relative_paths):
    """Digest the generated artifact set by path and content, excluding its later receipt.

    The receipt records this digest, so including the receipt itself would create a self-reference. The
    artifact set is otherwise complete and deterministic: every planned generated member is named by the
    runtime before the transaction commits.
    """
    rows = []
    for rel in sorted(str(item).replace("\\", "/") for item in relative_paths):
        path = root / rel
        if not path.is_file():
            raise AssessmentRuntimeError("generated artifact missing before digest: %s" % rel)
        rows.append("%s %s" % (rel, hashlib.sha256(path.read_bytes()).hexdigest()))
    return hashlib.sha256("\n".join(rows).encode("utf-8")).hexdigest()


def execute(request_path, input_root, public_root, target_root, *, private_root=None, dry_run=False,
            fail_after_files=None):
    """Generate the bounded core package transactionally.

    ``fail_after_files`` is an internal validator hook; it is deliberately not
    exposed by the CLI and proves staging cleanup when a write fails mid-run.
    """
    raw_input_root = Path(input_root)
    raw_public_root = Path(public_root)
    raw_target_root = Path(target_root)
    raw_private_root = Path(private_root) if private_root else None
    if any(_is_link_like(path) for path in (raw_input_root, raw_public_root, raw_target_root) if path.exists()) \
            or raw_private_root is not None and raw_private_root.exists() and _is_link_like(raw_private_root):
        raise AssessmentRuntimeError("declared input/public/private/target roots may not be symlinks")
    input_root = raw_input_root.resolve()
    public_root = raw_public_root.resolve()
    target_root = raw_target_root.resolve()
    private_root = raw_private_root.resolve() if raw_private_root else None
    if not input_root.is_dir() or not public_root.is_dir():
        raise AssessmentRuntimeError("input_root and public_root must exist and be directories")
    if not target_root.exists() or not target_root.is_dir():
        raise AssessmentRuntimeError("target_root must exist and be a directory")
    if _unsafe_path(target_root):
        raise AssessmentRuntimeError("target_root is public/_site/render/export/LMS-like and is refused: %s" % target_root)
    public_markers = _target_has_public_project_markers(target_root)
    if public_markers:
        raise AssessmentRuntimeError("target_root carries public course/render marker(s) and cannot receive a private AP package: %s"
                                     % ", ".join(public_markers))
    if _public_read_root_is_unsafe(public_root):
        raise AssessmentRuntimeError("public_root is not an allowed Authoring public-input root: %s" % public_root)
    if private_root is not None:
        if not private_root.is_dir():
            raise AssessmentRuntimeError("private_root must exist and be a directory when supplied")
        if _unsafe_path(private_root):
            raise AssessmentRuntimeError("private_root is public/_site/render/export/LMS-like and is refused: %s" % private_root)
        private_markers = _target_has_public_project_markers(private_root)
        if private_markers:
            raise AssessmentRuntimeError("private_root is inside a public course/render tree and cannot supply private material: %s"
                                         % ", ".join(private_markers))
    if _paths_overlap(target_root, input_root) or _paths_overlap(target_root, public_root) \
            or private_root is not None and _paths_overlap(target_root, private_root):
        raise AssessmentRuntimeError("target_root must be disjoint from input_root, public_root, and private_root")
    if private_root is not None and _paths_overlap(public_root, private_root):
        raise AssessmentRuntimeError("public_root and private_root must be disjoint declared scopes")
    request = load_yaml(_resolve_under(input_root, request_path, "request path", must_exist=True))
    if request.get("schema_type") != "ap_private_draft_request":
        raise AssessmentRuntimeError("schema_type must be ap_private_draft_request")
    _safe_id(request.get("request_id"), "request_id")
    _validate_authorization(request)
    resolved = _validate_resolution(request)
    resolved_plan = resolved["resolved_run_plan"]
    inputs = request.get("inputs")
    if not isinstance(inputs, dict):
        raise AssessmentRuntimeError("inputs must be a mapping")
    public_outline_ref = inputs.get("public_outline_ref")
    outline_path = _resolve_under(public_root, public_outline_ref, "inputs.public_outline_ref", must_exist=True)
    public_outline = load_yaml(outline_path)
    private_reads = request.get("private_reads")
    if not isinstance(private_reads, list):
        raise AssessmentRuntimeError("private_reads must be an explicit list (use [] when no existing private material is read)")
    private_refs = [str(item.get("path") if isinstance(item, dict) else item).replace("\\", "/") for item in private_reads]
    grant = _read_grant(request, private_reads, private_root)
    private_root_identity = grant.get("private_root_identity") if grant else None
    private_root_fingerprint = _private_root_fingerprint(private_root) if grant else None
    private_paths = _private_read_paths(private_reads, private_root) if private_reads else []
    if inputs.get("private_card_bundle_ref"):
        bundle = _resolve_private_read_under(private_root, inputs["private_card_bundle_ref"])
        if bundle not in private_paths:
            raise AssessmentRuntimeError("private_card_bundle_ref must be named in private_reads and covered by the grant")
    cards = _load_cards(request, private_paths, private_root)
    ids, statuses = [], {}
    for card in cards:
        cid, status = _validate_card(card, private_refs)
        if cid in ids:
            raise AssessmentRuntimeError("duplicate card_id %s" % cid)
        ids.append(cid)
        statuses[cid] = status
    package = request.get("package")
    if not isinstance(package, dict):
        raise AssessmentRuntimeError("package must be a mapping")
    package_id = _safe_id(package.get("package_id"), "package.package_id")
    package_rel = Path("assessment_production") / package_id
    final_package = _resolve_under(target_root, package_rel, "generated package path")
    if final_package.exists():
        raise AssessmentRuntimeError("refusing to overwrite existing private package: %s" % final_package)
    if dry_run:
        return {"dry_run": True, "package_root": str(final_package), "cards": ids, "private_reads": private_refs,
                "private_root_identity": private_root_identity, "private_root_fingerprint": private_root_fingerprint}

    staging = Path(tempfile.mkdtemp(prefix=".ap-stage-", dir=str(target_root)))
    writes = 0
    try:
        stage_package = staging / package_rel
        stage_package.mkdir(parents=True)

        def emit_yaml(data, relative):
            nonlocal writes
            writes += 1
            if fail_after_files is not None and writes > fail_after_files:
                raise AssessmentRuntimeError("synthetic injected staging failure")
            dump_yaml(data, stage_package / relative)

        def emit_text(text, relative):
            nonlocal writes
            writes += 1
            if fail_after_files is not None and writes > fail_after_files:
                raise AssessmentRuntimeError("synthetic injected staging failure")
            write_text(text, stage_package / relative)

        produced, held, native_cards, relative_paths = [], [], [], []
        for card in cards:
            cid, status = card["card_id"], statuses[card["card_id"]]
            native = _native_card(card, status)
            native_cards.append(native)
            card_rel = Path("cards") / (cid + ".yml")
            emit_yaml(native, card_rel)
            relative_paths.append(card_rel.as_posix())
            if status == "produced":
                draft_rel = Path("drafts") / (cid + ".student.md")
                emit_text(_student_markdown(card), draft_rel)
                relative_paths.append(draft_rel.as_posix())
                produced.append(cid)
            else:
                held.append({"card_ref": cid, "hold_reason": card["hold_reason"]})
        plan = {
            "schema_type": "ap_production_plan", "plan_id": "plan:%s" % package_id,
            "authorization": "produce_private", "private_reads": private_refs,
            "consumed_public_outline_ref": str(public_outline_ref).replace("\\", "/"), "selected_cards": ids,
            "produce_list": [{"card_ref": cid, "output_path": "drafts/%s.student.md" % cid} for cid in produced],
            "held_list": held, "boundary_statement": "Private plan; no item/key content and no public/_site/LMS output.",
        }
        if grant:
            plan["access_grant_ref"] = grant.get("grant_id")
            plan["private_root_identity"] = private_root_identity
            plan["private_root_fingerprint"] = private_root_fingerprint
        manifest = {
            "schema_type": "ap_package_manifest", "package_id": package_id, "planned": ids,
            "produced": produced, "held": held, "deferred": [],
            "members": [{"card_ref": cid, "draft_path": "drafts/%s.student.md" % cid} for cid in produced],
        }
        checklist = {
            "schema_type": "ap_package_review_checklist", "package_id": package_id, "covers_produced": produced,
            "review_prompts": ["Human review: assess clarity, appropriateness, correctness, accessibility, and source/legal posture before any later gate."],
            "boundary_statement": "Neutral review checklist; it contains no scored rubric, key, point value, delivery, or release decision.",
        }
        package_record = {
            "schema_type": "ap_private_package", "package_id": package_id,
            "package_root": package_rel.as_posix(), "production_plan_ref": "production_plan.yml",
            "drafts": ["draft:%s" % cid for cid in produced], "manifest_ref": "manifest.yml",
            "review_checklist_ref": "review_checklist.yml", "render_excluded": True,
            "private_reads": private_refs,
            "boundary_statement": "Private by construction; excluded from public render/export/LMS surfaces.",
        }
        if grant:
            package_record["access_grant_ref"] = grant.get("grant_id")
            package_record["private_root_identity"] = private_root_identity
            package_record["private_root_fingerprint"] = private_root_fingerprint
        artifact_paths = relative_paths + [
            "production_plan.yml", "manifest.yml", "review_checklist.yml", "package.yml",
            "selected_control_set.yml", "resolved_run_plan.yml", "run_report.md",
        ]
        outputs = {"native_cards": native_cards, "manifest": manifest, "checklist": checklist,
                   "relative_paths": artifact_paths + ["runtime_receipt.yml"]}
        adapter_checks = _check_adapters(public_outline, cards, outputs, package_rel.as_posix(),
                                         grant, private_refs)
        emit_yaml(plan, "production_plan.yml")
        emit_yaml(manifest, "manifest.yml")
        emit_yaml(checklist, "review_checklist.yml")
        emit_yaml(package_record, "package.yml")
        report = "\n".join([
            "# Private student-draft runtime report", "", "## Run identity", "",
            "- Bounded operation: `%s`." % resolved_plan["runbook"]["ref"],
            "- Authorization: explicit named-human `produce_private`; no verification, delivery, LMS, or release authority.",
            "", "## Changed files", "", "- Key-free student drafts, cards, plan, manifest, neutral review checklist, and resolver evidence.",
            "", "## Unresolved issues", "", "- Verification, keying, security, correctness, accessibility, source rights, student-final, delivery, LMS, and release are deferred or human-reserved.",
            "", "## Warnings", "", "- Generated drafts are private candidates, not student-final artifacts.",
            "", "## Gates", "", "- produce_private authorization and private-boundary/accounting checks passed for this bounded core.",
            "", "## Human-reserved decisions", "", "- Private assessment scope, correctness review, accessibility review, source rights, security, acceptance, and release.",
        ])
        emit_yaml(resolved["selected_control_set"], "selected_control_set.yml")
        emit_yaml(resolved_plan, "resolved_run_plan.yml")
        emit_text(report, "run_report.md")
        report_errors = report_check.validate(stage_package / "run_report.md")
        if report_errors:
            raise AssessmentRuntimeError("check:run_report_structure rejected AP runtime report: %s" % "; ".join(report_errors))
        artifact_digest = _artifact_digest(stage_package, artifact_paths)
        receipt = {
            "schema_type": "ap_private_draft_runtime_receipt", "package_root": package_rel.as_posix(),
            "package_id": package_id, "produced": produced, "held": held, "private_reads": private_refs,
            "access_grant_ref": grant.get("grant_id") if grant else None,
            "private_root_identity": private_root_identity, "private_root_fingerprint": private_root_fingerprint,
            "resolved_runbook": resolved_plan["runbook"]["ref"], "selected_control_set_ref": "selected_control_set.yml",
            "resolved_run_plan_ref": "resolved_run_plan.yml", "artifact_set_digest": artifact_digest,
            # EVERY declared check this run discharged, not a hardcoded three. The five package/boundary/
            # grant checks in `_check_adapters` were always invoked and never recorded, so the receipt
            # under-reported the run's own verification and check:ap_private_draft_runtime enforced exact
            # equality against the short list — which made truthful reporting impossible.
            "checks": [
                {"check": "check:run_resolution", "errors": [], "status": "passed_automated"},
                {"check": "check:run_report_structure", "errors": [], "status": "passed_automated"},
                {"check": "check:ap_private_draft_runtime", "errors": [], "status": "passed_automated"},
            ] + adapter_checks,
            "deferred_verticals": ["verification/keying", "secure variants", "student-final", "instructor companion",
                                  "PDF/render", "delivery", "LMS", "release"],
            "limitations": ["No correctness claim.", "No accessibility conformance claim.", "No source-rights claim.",
                            "No security, delivery, LMS, promotion, or release authority.",
                            "A neutral target directory's private classification remains an explicit operator/human scope decision; this runtime does not infer it."],
        }
        emit_yaml(receipt, "runtime_receipt.yml")
        focused_errors = runtime_check.validate_path(
            stage_package, trusted_access_grant=grant, trusted_private_root=private_root,
        )
        if focused_errors:
            raise AssessmentRuntimeError("check:ap_private_draft_runtime refused staged package: %s" % "; ".join(focused_errors))
        final_package.parent.mkdir(parents=True, exist_ok=True)
        os.replace(stage_package, final_package)
        return {"dry_run": False, "package_root": str(final_package), "package_id": package_id,
                 "produced": produced, "held": held, "private_reads": private_refs,
                "private_root_identity": private_root_identity, "private_root_fingerprint": private_root_fingerprint,
                 "resolved_runbook": resolved_plan["runbook"]["ref"], "artifact_set_digest": artifact_digest,
                "checks": receipt["checks"],
                "deferred_verticals": ["verification/keying", "secure variants", "student-final", "instructor companion", "PDF/render", "delivery", "LMS", "release"]}
    except Exception:
        shutil.rmtree(staging, ignore_errors=True)
        raise
    finally:
        if staging.exists():
            shutil.rmtree(staging, ignore_errors=True)
