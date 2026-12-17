#!/usr/bin/env python3
"""Read-only filesystem and Markdown validator for the bounded v3 AP core."""
from __future__ import annotations

import argparse
import hashlib
import re
import sys
import tempfile
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import _check_accounting as acct  # noqa: E402
import _name_screen  # noqa: E402  (the shared name matcher every name screen applies)
import check_ap_package_structure as package_check  # noqa: E402
import check_ap_private_boundary as boundary_check  # noqa: E402
import check_ap_access_grant as access_check  # noqa: E402
import check_run_report_structure as report_check  # noqa: E402
from _boundary_terms import PUBLIC_RENDER_SEGMENTS  # noqa: E402
from _key_free_draft_safety import (  # noqa: E402
    FORBIDDEN_DRAFT_TEXT_RX, forbidden_match, is_held_ref, is_opaque_card_id,
    is_reason_code, unsafe_visible_markup_match,
)

UNSAFE_SEGMENTS = frozenset(PUBLIC_RENDER_SEGMENTS) | {
    "lms", "lms_export", "lms_exports", "rendered_site",
}
UNSAFE_TOKENS = {re.sub(r"[^a-z0-9]+", "", value.casefold()) for value in UNSAFE_SEGMENTS} | {
    "publicsite", "siteoutput", "renderedsite", "lmsexport", "lmsexports",
}
LMS_TARGET_TOKENS = {
    "lms", "lmsstage", "lmsstaging", "lmsexport", "lmsexports",
    "canvas", "canvasexport", "canvasexports", "canvasimport", "canvasimports", "canvasstaging",
    "blackboard", "blackboardexport", "blackboardexports", "blackboardstaging",
    "moodle", "moodleexport", "moodleexports", "moodlestaging",
    "gradebook", "gradebooks", "brightspace", "brightspaceexport", "brightspaceexports", "d2l", "d2lexport", "d2lexports",
}
FORBIDDEN_DRAFT_RX = FORBIDDEN_DRAFT_TEXT_RX
NUMBERED_PROMPT_RX = re.compile(r"(?m)^\d+\.\s+\S")
STUDENT_DRAFT_FRONT_FIELDS = {"schema_type", "draft_id", "card_ref", "held_answers", "boundary_statement"}
BOUNDED_DEFERRED_VERTICALS = [
    "verification/keying", "secure variants", "student-final", "instructor companion",
    "PDF/render", "delivery", "LMS", "release",
]
BOUNDED_RUNTIME_LIMITATIONS = [
    "No correctness claim.", "No accessibility conformance claim.", "No source-rights claim.",
    "No security, delivery, LMS, promotion, or release authority.",
    "A neutral target directory's private classification remains an explicit operator/human scope decision; this runtime does not infer it.",
]
TRUSTED_GRANT_FIELDS = {
    "grant_id", "private_root_identity", "private_root_fingerprint", "named_material",
    "purpose", "read_permission", "scope", "granted_by", "boundary_statement",
}
SAFE_PRIVATE_ROOT_ID_RX = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]*$")
AUTOMATION_MARKERS = {"agent", "automation", "automated", "bot", "engine", "model", "runtime", "script", "system"}


def _load(path: Path):
    with path.open(encoding="utf-8") as f:
        data = yaml.safe_load(f)
    if not isinstance(data, dict):
        raise ValueError("not a YAML mapping")
    return data


def _front_matter(text):
    if not text.startswith("---\n"):
        raise ValueError("missing YAML front matter")
    parts = text.split("\n---\n", 1)
    if len(parts) != 2:
        raise ValueError("unterminated YAML front matter")
    head = yaml.safe_load(parts[0][4:])
    if not isinstance(head, dict):
        raise ValueError("front matter is not a mapping")
    return head, parts[1]


def _safe_rel(value):
    path = Path(str(value or ""))
    return bool(str(value or "").strip()) and not path.is_absolute() and ".." not in path.parts and not any(
        (token := re.sub(r"[^a-z0-9]+", "", str(part).casefold())) in UNSAFE_TOKENS or token in LMS_TARGET_TOKENS
        for part in path.parts
    )


def _is_link_like(path: Path):
    try:
        junction = getattr(path, "is_junction", None)
        return path.is_symlink() or bool(junction and junction())
    except OSError:
        return True


def _public_project_markers_in_lineage(path: Path):
    found, current, initial = [], path.resolve(), path.resolve()
    while True:
        markers = ("_quarto.yml", "public_surface_manifest.yml")
        if current == initial:
            markers += ("_site", "_book", "_freeze")
        for marker in markers:
            if (current / marker).exists():
                found.append("%s/%s" % (current, marker))
        if current.parent == current:
            break
        current = current.parent
    return found


def _reasoned(items):
    return isinstance(items, list) and all(
        isinstance(x, dict) and is_opaque_card_id(x.get("card_ref") or x.get("ref"))
        and is_reason_code(x.get("hold_reason") or x.get("reason")) for x in items
    )


def _artifact_digest(root: Path, relative_paths):
    rows = []
    for rel in sorted(relative_paths):
        path = root / rel
        if not path.is_file():
            raise ValueError("missing digest member %s" % rel)
        rows.append("%s %s" % (rel, hashlib.sha256(path.read_bytes()).hexdigest()))
    return hashlib.sha256("\n".join(rows).encode("utf-8")).hexdigest()


def _substantive(value, minimum_words=3):
    return len([part for part in re.split(r"\W+", str(value or "")) if part]) >= minimum_words


def _validate_trusted_private_read_grant(errs, plan, package, receipt, private_reads,
                                         trusted_access_grant, trusted_private_root):
    """Cross-check private-read evidence against an out-of-package grant/root.

    The package receipt is intentionally excluded from its own artifact digest,
    so self-consistent package files cannot authenticate a historical private
    read by themselves.  A caller must supply the named grant and declared
    root from an explicit trusted scope; this function examines only grant
    metadata and canonical root identity, never private content.
    """
    if not isinstance(trusted_access_grant, dict):
        errs.append("private-read package requires an out-of-package trusted named access grant for validation")
        return
    if trusted_private_root is None:
        errs.append("private-read package requires its declared trusted private_root for grant validation")
        return
    grant = trusted_access_grant
    extra_fields = set(grant) - TRUSTED_GRANT_FIELDS
    if extra_fields:
        errs.append("trusted access grant carries unsupported/content-bearing field(s): %s" % sorted(extra_fields))
    grant_id = grant.get("grant_id")
    if not isinstance(grant_id, str) or not grant_id.strip():
        errs.append("trusted access grant has no grant_id")
    else:
        for label, record in (("production plan", plan), ("private package", package), ("runtime receipt", receipt)):
            if record.get("access_grant_ref") != grant_id:
                errs.append("%s access_grant_ref does not match the trusted named grant" % label)
    if not SAFE_PRIVATE_ROOT_ID_RX.fullmatch(str(grant.get("private_root_identity") or "")):
        errs.append("trusted access grant has an unsafe private_root_identity")
    expected_identity = plan.get("private_root_identity")
    if grant.get("private_root_identity") != expected_identity:
        errs.append("trusted access grant private_root_identity does not match package evidence")
    if str(grant.get("read_permission") or "").lower() != "granted":
        errs.append("trusted access grant does not grant read_permission")
    for field in ("purpose", "scope"):
        if not _substantive(grant.get(field)):
            errs.append("trusted access grant has no substantive %s" % field)
    human = str(grant.get("granted_by") or "").strip()
    # rule B (scripts/_name_screen.py): the substring test AND the shared name matcher, so "Jo Agentson" passes
    if not human or (any(marker in human.lower() for marker in AUTOMATION_MARKERS)
                     and _name_screen.matches(human, AUTOMATION_MARKERS)):
        errs.append("trusted access grant is not named as a human grant")
    if not isinstance(grant.get("boundary_statement"), str) or not grant["boundary_statement"].strip():
        errs.append("trusted access grant has no boundary_statement")
    named_material = grant.get("named_material")
    grant_paths = []
    if not isinstance(named_material, list) or not named_material:
        errs.append("trusted access grant has no named_material list")
    else:
        for index, material in enumerate(named_material, start=1):
            if not isinstance(material, dict) or set(material) != {"path", "role", "status"} \
                    or not all(isinstance(material.get(field), str) and material[field].strip()
                               for field in ("path", "role", "status")):
                errs.append("trusted access grant named_material[%d] must be exactly {path, role, status}" % index)
                continue
            path_value = material["path"].replace("\\", "/")
            if not _safe_rel(path_value):
                errs.append("trusted access grant names an unsafe material path: %s" % material["path"])
                continue
            grant_paths.append(path_value)
    if sorted(grant_paths) != sorted(private_reads) or len(set(grant_paths)) != len(grant_paths):
        errs.append("trusted access grant named_material does not exactly match declared private_reads")
    try:
        raw_root = Path(trusted_private_root)
        if _is_link_like(raw_root):
            raise ValueError("trusted private_root may not be a symlink or junction")
        canonical_root = raw_root.resolve()
        if not canonical_root.is_dir():
            raise ValueError("trusted private_root must exist and be a directory")
    except (OSError, TypeError, ValueError) as exc:
        errs.append("cannot validate trusted private_root: %s" % exc)
    else:
        if any((token := re.sub(r"[^a-z0-9]+", "", str(part).casefold())) in UNSAFE_TOKENS
               or token in LMS_TARGET_TOKENS for part in canonical_root.parts):
            errs.append("trusted private_root is public/_site/render/export/LMS-like")
        public_markers = _public_project_markers_in_lineage(canonical_root)
        if public_markers:
            errs.append("trusted private_root is inside a public course/render tree: %s" % ", ".join(public_markers))
        fingerprint = hashlib.sha256(canonical_root.as_posix().casefold().encode("utf-8")).hexdigest()
        if grant.get("private_root_fingerprint") != fingerprint:
            errs.append("trusted access grant does not bind to the canonical declared private_root")
        if plan.get("private_root_fingerprint") != fingerprint:
            errs.append("private package evidence does not bind to the supplied trusted private_root")
    access_errors = access_check.validate({
        "run": {"authorization": "produce_private", "state_claim": {}},
        "grant": grant,
        "ap_content_refs": private_reads,
    })
    errs.extend("trusted access grant: %s" % error for error in access_errors)


def validate_path(package_root, *, trusted_access_grant=None, trusted_private_root=None):
    """Return findings for a package; malformed evidence is fail-closed."""
    try:
        return _validate_path_impl(
            package_root, trusted_access_grant=trusted_access_grant,
            trusted_private_root=trusted_private_root,
        )
    except Exception as exc:  # noqa: BLE001
        return ["AP runtime checker refused malformed package evidence (%s): %s" %
                (type(exc).__name__, exc)]


def _validate_path_impl(package_root, *, trusted_access_grant=None, trusted_private_root=None):
    errs = []
    raw_root = Path(package_root)
    if raw_root.is_symlink():
        return ["package root may not be a symlink: %s" % raw_root]
    root = raw_root.resolve()
    if not root.is_dir():
        return ["package root does not exist or is not a directory: %s" % root]
    if any((token := re.sub(r"[^a-z0-9]+", "", str(part).casefold())) in UNSAFE_TOKENS or token in LMS_TARGET_TOKENS
           for part in root.parts):
        errs.append("package root is public/_site/render/export/LMS-like: %s" % root)
    symlinks = [path.relative_to(root).as_posix() for path in root.rglob("*") if path.is_symlink()]
    if symlinks:
        return errs + ["private package contains symlink member(s): %s" % ", ".join(sorted(symlinks))]
    required = ("production_plan.yml", "manifest.yml", "review_checklist.yml", "package.yml",
                "selected_control_set.yml", "resolved_run_plan.yml", "run_report.md", "runtime_receipt.yml")
    missing = [name for name in required if not (root / name).is_file()]
    if missing:
        return errs + ["package is missing required member(s): %s" % ", ".join(missing)]
    try:
        plan = _load(root / "production_plan.yml")
        manifest = _load(root / "manifest.yml")
        checklist = _load(root / "review_checklist.yml")
        package = _load(root / "package.yml")
        selected_control_set = _load(root / "selected_control_set.yml")
        resolved_run_plan = _load(root / "resolved_run_plan.yml")
        receipt = _load(root / "runtime_receipt.yml")
    except (OSError, ValueError, yaml.YAMLError) as e:
        return errs + ["cannot read package YAML: %s" % e]
    if plan.get("schema_type") != "ap_production_plan" or plan.get("authorization") != "produce_private":
        errs.append("production plan is not an exact produce_private AP plan")
    if receipt.get("schema_type") != "ap_private_draft_runtime_receipt":
        errs.append("runtime receipt has wrong schema_type")
    # DECLARED vs DISCHARGED, against the resolver-pinned plan persisted beside this receipt — not against a
    # hardcoded list. The old exact-equality assertion pinned the receipt to exactly three entries, so
    # recording the five checks the run really discharged was IMPOSSIBLE without failing this checker: the
    # accounting could not be made truthful while this assertion stood.
    plan_for_checks = _load(root / "resolved_run_plan.yml") if (root / "resolved_run_plan.yml").is_file() else None
    declared = (plan_for_checks or {}).get("checks") or []
    if not declared:
        errs.append("no resolver-pinned resolved_run_plan.yml beside the receipt: the declared check set "
                    "cannot be reconciled against what the run discharged")
    else:
        acct_findings, _ledger = acct.reconcile(declared, receipt.get("checks") or [])
        errs.extend("check accounting: %s" % f for f in acct_findings)
    if receipt.get("selected_control_set_ref") != "selected_control_set.yml" \
            or receipt.get("resolved_run_plan_ref") != "resolved_run_plan.yml":
        errs.append("runtime receipt does not bind the persisted resolver evidence paths")
    if not isinstance(selected_control_set.get("selected_controls"), list) \
            or selected_control_set.get("for_operation") != resolved_run_plan.get("selected_control_set_ref"):
        errs.append("persisted selected_control_set is not cross-bound to the resolved AP plan")
    resolved_runbook = resolved_run_plan.get("runbook")
    resolved_runbook_ref = resolved_runbook.get("ref") if isinstance(resolved_runbook, dict) else None
    if resolved_runbook_ref != "runbook:assessment_production:produce_private_drafts_core" \
            or receipt.get("resolved_runbook") != resolved_runbook_ref:
        errs.append("persisted resolved AP plan/receipt does not bind the bounded AP core runbook")
    errs.extend("AP run report: %s" % error for error in report_check.validate(root / "run_report.md"))
    package_ids = [manifest.get("package_id"), package.get("package_id"), receipt.get("package_id")]
    if not all(isinstance(value, str) and value for value in package_ids) or len(set(package_ids)) != 1:
        errs.append("manifest/package/runtime receipt package_id values must agree exactly")
    package_id = str(manifest.get("package_id") or "")
    expected_package_root = "assessment_production/%s" % package_id if package_id else ""
    if package.get("package_root") != expected_package_root or receipt.get("package_root") != expected_package_root:
        errs.append("package/runtime receipt package_root does not bind to the canonical private package path")
    if not str(receipt.get("artifact_set_digest") or "").strip():
        errs.append("runtime receipt lacks artifact_set_digest")
    private_reads = plan.get("private_reads")
    if not isinstance(private_reads, list) or any(not isinstance(item, str) or not _safe_rel(item) for item in private_reads):
        errs.append("production plan private_reads must be an explicit list of safe relative paths")
        private_reads = []
    if receipt.get("private_reads") != private_reads:
        errs.append("runtime receipt private_reads does not exactly match the production plan")
    if receipt.get("deferred_verticals") != BOUNDED_DEFERRED_VERTICALS:
        errs.append("runtime receipt deferred_verticals does not preserve the bounded deferred verticals")
    if receipt.get("limitations") != BOUNDED_RUNTIME_LIMITATIONS:
        errs.append("runtime receipt limitations do not preserve the bounded no-authority posture")
    if private_reads and not str(plan.get("access_grant_ref") or "").strip():
        errs.append("production plan reads private material without access_grant_ref")
    if not private_reads and plan.get("access_grant_ref"):
        errs.append("production plan carries an access grant despite no declared private read")
    root_id_values = [plan.get("private_root_identity"), package.get("private_root_identity"),
                      receipt.get("private_root_identity")]
    root_fingerprint_values = [plan.get("private_root_fingerprint"), package.get("private_root_fingerprint"),
                               receipt.get("private_root_fingerprint")]
    if private_reads:
        if not all(isinstance(value, str) and value for value in root_id_values) or len(set(root_id_values)) != 1:
            errs.append("private-read package does not preserve one matching private_root_identity across plan/package/receipt")
        if not all(isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value) for value in root_fingerprint_values) \
                or len(set(root_fingerprint_values)) != 1:
            errs.append("private-read package does not preserve one matching canonical private_root_fingerprint across plan/package/receipt")
        _validate_trusted_private_read_grant(errs, plan, package, receipt, private_reads,
                                             trusted_access_grant, trusted_private_root)
    elif any(value not in (None, "") for value in root_id_values + root_fingerprint_values):
        errs.append("no-read package carries an unjustified private-root binding")
    if not private_reads and receipt.get("access_grant_ref") not in (None, ""):
        errs.append("no-read package carries an unjustified runtime receipt access_grant_ref")
    if package.get("schema_type") != "ap_private_package" or package.get("render_excluded") is not True:
        errs.append("private package schema/render_excluded invariant failed")
    if not _safe_rel(package.get("package_root")):
        errs.append("private package_root is unsafe")
    if private_reads != package.get("private_reads"):
        errs.append("package private_reads does not match production plan")
    if private_reads and not str(package.get("access_grant_ref") or "").strip():
        errs.append("private package reads private material without access_grant_ref")
    if not private_reads and package.get("access_grant_ref"):
        errs.append("private package carries an access grant despite no declared private read")

    def opaque_id_inventory(name):
        value = manifest.get(name)
        if not isinstance(value, list):
            errs.append("manifest %s inventory must be a list" % name)
            return []
        if not all(isinstance(item, str) for item in value):
            errs.append("manifest %s inventory must contain string card ids only" % name)
            return []
        return value

    def reasoned_inventory(name):
        value = manifest.get(name)
        if not isinstance(value, list):
            errs.append("manifest %s inventory must be a list" % name)
            return []
        if not all(isinstance(item, dict) for item in value):
            errs.append("manifest %s inventory must contain mapping entries only" % name)
            return []
        return value

    planned = opaque_id_inventory("planned")
    produced = opaque_id_inventory("produced")
    held = reasoned_inventory("held")
    deferred = reasoned_inventory("deferred")
    if not all(is_opaque_card_id(x) for x in planned + produced):
        errs.append("manifest planned/produced ids must use opaque card-<digits> syntax")
    if len(planned) != len(set(planned)) or len(produced) != len(set(produced)):
        errs.append("manifest planned/produced ids may not contain duplicates")
    if not _reasoned(held) or not _reasoned(deferred):
        errs.append("manifest held/deferred entries must be reason-coded")
    if set(planned) != set(produced) | {str(x.get("card_ref") or x.get("ref")) for x in held} | {str(x.get("card_ref") or x.get("ref")) for x in deferred}:
        errs.append("manifest inventory has a silent gap or extra member")
    if plan.get("selected_cards") != planned:
        errs.append("production plan selected_cards does not exactly match manifest planned inventory")
    expected_produce_list = [{"card_ref": card_id, "output_path": "drafts/%s.student.md" % card_id} for card_id in produced]
    if plan.get("produce_list") != expected_produce_list:
        errs.append("production plan produce_list does not exactly bind produced drafts")
    if plan.get("held_list") != held:
        errs.append("production plan held_list does not exactly match manifest holds")
    if not _safe_rel(plan.get("consumed_public_outline_ref")):
        errs.append("production plan consumed_public_outline_ref is unsafe")
    expected_members = [{"card_ref": card_id, "draft_path": "drafts/%s.student.md" % card_id} for card_id in produced]
    if manifest.get("members") != expected_members:
        errs.append("manifest members does not exactly bind produced drafts")
    if receipt.get("produced") != produced or receipt.get("held") != held:
        errs.append("runtime receipt produced/held inventory does not match manifest")
    if package.get("drafts") != ["draft:%s" % card_id for card_id in produced]:
        errs.append("private package draft inventory does not exactly match produced cards")

    cards, cards_by_id = [], {}
    for card_id in planned:
        if not is_opaque_card_id(card_id):
            errs.append("planned card id is not an opaque student-safe identifier: %s" % card_id)
            continue
        card_path = root / "cards" / (str(card_id) + ".yml")
        if not card_path.is_file():
            errs.append("planned card has no card record: %s" % card_id)
            continue
        try:
            card = _load(card_path)
        except (OSError, ValueError, yaml.YAMLError) as e:
            errs.append("cannot read card %s: %s" % (card_id, e))
            continue
        cards.append(card)
        if card.get("card_id") != card_id:
            errs.append("card filename/id mismatch for %s" % card_id)
        if card.get("schema_type") != "assessment_production_card":
            errs.append("card %s has wrong schema_type" % card_id)
        if card.get("status") not in {"produced", "held"}:
            errs.append("card %s has invalid status" % card_id)
        held_refs = card.get("held_answer_refs") or []
        if not isinstance(held_refs, list) or any(
                not isinstance(item, dict) or set(item) != {"ref", "reason"}
                or not is_held_ref(item.get("ref"), card_id) or not is_reason_code(item.get("reason"))
                for item in held_refs):
            errs.append("card %s has an invalid held_answer_refs projection" % card_id)
        numeric_or_model = card.get("produces_numeric_or_model_answer")
        if not isinstance(numeric_or_model, bool):
            errs.append("card %s produces_numeric_or_model_answer must be a boolean" % card_id)
        elif numeric_or_model and not held_refs:
            errs.append("numeric/model card %s must preserve reason-coded held answer refs" % card_id)
        cards_by_id[card_id] = card
    adapter = {
        "public_outline_owner": "authoring", "production_plan": {"planned": planned}, "cards": cards,
        "manifest": {"planned": planned, "produced": produced, "held": held, "deferred": deferred},
        "review_checklist": checklist,
    }
    errs.extend("existing AP package check: %s" % e for e in package_check.validate(adapter))

    for card_id in produced:
        draft_path = root / "drafts" / (str(card_id) + ".student.md")
        if not draft_path.is_file():
            errs.append("produced card has no student draft: %s" % card_id)
            continue
        try:
            front, body = _front_matter(draft_path.read_text(encoding="utf-8"))
        except (OSError, ValueError, yaml.YAMLError) as e:
            errs.append("cannot parse student draft %s: %s" % (card_id, e))
            continue
        if front.get("schema_type") != "ap_student_draft" or front.get("card_ref") != card_id \
                or front.get("draft_id") != "draft:%s" % card_id:
            errs.append("student draft front matter does not bind to card %s" % card_id)
        unexpected_front = set(front) - STUDENT_DRAFT_FRONT_FIELDS
        if unexpected_front:
            errs.append("student draft %s carries unsupported front-matter field(s): %s" %
                        (card_id, ", ".join(sorted(unexpected_front))))
        held_answers = front.get("held_answers") or []
        for item in held_answers:
            if not isinstance(item, dict) or set(item) != {"ref", "reason"} \
                    or not is_held_ref(item.get("ref"), card_id) or not is_reason_code(item.get("reason")):
                errs.append("student draft %s leaks/invalidly shapes a held answer" % card_id)
                break
        if held_answers != (cards_by_id.get(card_id, {}).get("held_answer_refs") or []):
            errs.append("student draft %s held answers do not exactly match its non-secret card hold projection" % card_id)
        if not NUMBERED_PROMPT_RX.search(body):
            errs.append("student draft %s has no real numbered prompt" % card_id)
        front_for_scan = {key: value for key, value in front.items() if key != "held_answers"}
        unsafe_markup = unsafe_visible_markup_match(yaml.safe_dump(front_for_scan, sort_keys=True, allow_unicode=True)) \
            or unsafe_visible_markup_match(body)
        if unsafe_markup:
            errs.append("student draft %s carries forbidden raw HTML or presentation/link TeX markup %r" %
                        (card_id, unsafe_markup.group(0)))
        leak = forbidden_match(yaml.safe_dump(front_for_scan, sort_keys=True, allow_unicode=True)) or forbidden_match(body)
        if leak:
            errs.append("student draft %s leaks forbidden %r in Markdown/front matter" % (card_id, leak.group(0)))
        boundary_adapter = {"artifact_kind": "student_draft", "surface": "private", "paths": ["drafts/%s.student.md" % card_id],
                            "content": {"prompts": [{"text": line} for line in body.splitlines() if NUMBERED_PROMPT_RX.match(line)]},
                            "held_answers": held_answers}
        errs.extend("existing AP boundary check: %s" % e for e in boundary_check.validate(boundary_adapter))
    expected_files = {
        "production_plan.yml", "manifest.yml", "review_checklist.yml", "package.yml", "selected_control_set.yml",
        "resolved_run_plan.yml", "run_report.md", "runtime_receipt.yml",
    }
    expected_files.update("cards/%s.yml" % card_id for card_id in planned)
    expected_files.update("drafts/%s.student.md" % card_id for card_id in produced)
    actual_files = {path.relative_to(root).as_posix() for path in root.rglob("*") if path.is_file()}
    missing_files, extra_files = sorted(expected_files - actual_files), sorted(actual_files - expected_files)
    if missing_files:
        errs.append("private package inventory is missing file member(s): %s" % ", ".join(missing_files))
    if extra_files:
        errs.append("private package contains unlisted file member(s): %s" % ", ".join(extra_files))
    digest_files = sorted(expected_files - {"runtime_receipt.yml"})
    try:
        digest = _artifact_digest(root, digest_files)
    except (OSError, ValueError) as e:
        errs.append("cannot recompute artifact_set_digest: %s" % e)
    else:
        if receipt.get("artifact_set_digest") != digest:
            errs.append("runtime receipt artifact_set_digest does not match the exact package inventory")
    for path in root.rglob("*"):
        rel = path.relative_to(root)
        if any((token := re.sub(r"[^a-z0-9]+", "", str(part).casefold())) in UNSAFE_TOKENS or token in LMS_TARGET_TOKENS
               for part in rel.parts):
            errs.append("private package contains unsafe member path: %s" % rel.as_posix())
            break
        if path.is_file() and ("key" in path.name.lower() or "solution" in path.name.lower() or "rubric" in path.name.lower()):
            errs.append("private package contains forbidden key/solution/rubric filename: %s" % rel.as_posix())
            break
    return errs


# The checks runbooks/assessment_production/produce_private_drafts_core.yml declares. Named once so the
# fixture cannot drift from the runbook silently.
AP_DECLARED_CHECKS = (
    "check:ap_access_grant", "check:ap_package_structure", "check:ap_private_boundary",
    "check:ap_private_draft_runtime", "check:public_assessment_outline_structure",
    "check:public_boundary_scan", "check:run_resolution", "check:run_report_structure",
)


def _emit_clean(root):
    (root / "cards").mkdir(parents=True, exist_ok=True)
    (root / "drafts").mkdir(parents=True, exist_ok=True)
    def put(path, data):
        path.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")
    put(root / "production_plan.yml", {"schema_type": "ap_production_plan", "authorization": "produce_private", "private_reads": [], "selected_cards": ["card-001"], "consumed_public_outline_ref": "outlines/public_outline.yml", "produce_list": [{"card_ref": "card-001", "output_path": "drafts/card-001.student.md"}], "held_list": []})
    put(root / "manifest.yml", {"schema_type": "ap_package_manifest", "package_id": "synthetic", "planned": ["card-001"], "produced": ["card-001"], "held": [], "deferred": [], "members": [{"card_ref": "card-001", "draft_path": "drafts/card-001.student.md"}]})
    put(root / "review_checklist.yml", {"schema_type": "ap_package_review_checklist", "covers_produced": ["card-001"], "review_prompts": ["Human review."]})
    put(root / "package.yml", {"schema_type": "ap_private_package", "package_id": "synthetic", "package_root": "assessment_production/synthetic", "render_excluded": True, "private_reads": [], "drafts": ["draft:card-001"]})
    put(root / "selected_control_set.yml", {"for_operation": "selection_request:synthetic", "selected_controls": []})
    # The DECLARED check set, exactly as the resolver pins it from the runbook. Without it the fixture could
    # not exercise the declared-vs-discharged reconciliation, and the self-test would prove nothing about the
    # accounting it now depends on.
    put(root / "resolved_run_plan.yml", {"runbook": {"ref": "runbook:assessment_production:produce_private_drafts_core"}, "selected_control_set_ref": "selection_request:synthetic",
                                         "checks": [{"ref": c, "resolved_version": "0.1.0"} for c in AP_DECLARED_CHECKS]})
    put(root / "cards" / "card-001.yml", {"schema_type": "assessment_production_card", "card_id": "card-001", "mechanism": "quiz", "attaches_to_families": ["practice"], "status": "produced", "produces_numeric_or_model_answer": False})
    (root / "drafts" / "card-001.student.md").write_text("---\nschema_type: ap_student_draft\ndraft_id: draft:card-001\ncard_ref: card-001\nheld_answers: []\nboundary_statement: Key-free draft.\n---\n\n# Draft\n\n1. State a synthetic observation.\n", encoding="utf-8")
    (root / "run_report.md").write_text(
        "# Run identity\n\nSynthetic AP runtime report.\n\n# Changed files\n\nSynthetic members.\n\n"
        "# Unresolved issues\n\nHuman review remains required.\n\n# Warnings\n\nPrivate draft only.\n\n"
        "# Gates\n\nBounded checks only.\n\n# Human-reserved decisions\n\nHuman scope and release.\n", encoding="utf-8")
    artifact_files = ["production_plan.yml", "manifest.yml", "review_checklist.yml", "package.yml", "selected_control_set.yml", "resolved_run_plan.yml", "run_report.md",
                       "cards/card-001.yml", "drafts/card-001.student.md"]
    put(root / "runtime_receipt.yml", {
        "schema_type": "ap_private_draft_runtime_receipt", "package_id": "synthetic",
        "package_root": "assessment_production/synthetic", "produced": ["card-001"], "held": [],
        "private_reads": [],
        "selected_control_set_ref": "selected_control_set.yml", "resolved_run_plan_ref": "resolved_run_plan.yml",
        "resolved_runbook": "runbook:assessment_production:produce_private_drafts_core", "artifact_set_digest": _artifact_digest(root, artifact_files),
        "checks": [{"check": c, "errors": [], "status": "passed_automated"} for c in AP_DECLARED_CHECKS],
        "deferred_verticals": BOUNDED_DEFERRED_VERTICALS,
        "limitations": BOUNDED_RUNTIME_LIMITATIONS,
    })


def self_test():
    with tempfile.TemporaryDirectory(prefix="ap-runtime-check-") as tmp:
        root = Path(tmp) / "private-package"
        _emit_clean(root)
        errs = validate_path(root)
        if errs:
            return ["clean synthetic package rejected: %s" % "; ".join(errs)]
        draft = root / "drafts" / "card-001.student.md"
        draft.write_text(draft.read_text(encoding="utf-8") + "\nAnswer key: 7\n", encoding="utf-8")
        if not validate_path(root):
            return ["key-leak negative was not rejected"]
        _emit_clean(root)
        draft = root / "drafts" / "card-001.student.md"
        draft.write_text(draft.read_text(encoding="utf-8").replace("Key-free draft.", "Solution: 7"), encoding="utf-8")
        if not validate_path(root):
            return ["front-matter solution-leak negative was not rejected"]
        _emit_clean(root)
        (root / "drafts" / "unlisted.student.md").write_text("1. Synthetic extra.\n", encoding="utf-8")
        if not validate_path(root):
            return ["unlisted draft negative was not rejected"]
        (root / "drafts" / "unlisted.student.md").unlink()
        (root / "run_report.md").write_text("Tampered report.\n", encoding="utf-8")
        if not validate_path(root):
            return ["artifact-digest tamper negative was not rejected"]
        # DECLARED vs DISCHARGED: a check the runbook declares, and that this runtime really invokes, silently
        # dropped from the receipt. This is the AP mirror of the Authoring negative, and it is the whole reason
        # the hardcoded three-entry equality had to go — under that assertion this mutation was unreachable,
        # because the receipt could not name the five package/boundary/grant checks in the first place.
        _emit_clean(root)
        receipt = _load(root / "runtime_receipt.yml")
        receipt["checks"] = [c for c in receipt["checks"] if c.get("check") != "check:ap_private_boundary"]
        (root / "runtime_receipt.yml").write_text(yaml.safe_dump(receipt, sort_keys=False), encoding="utf-8")
        found = validate_path(root)
        if not any("carries NO discharge record" in f for f in found):
            return ["dropped-discharge negative was not rejected for the right reason: %s" % found]
    return []


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--path")
    ap.add_argument("--trusted-access-grant", help="out-of-package YAML grant record required to validate private_reads")
    ap.add_argument("--trusted-private-root", help="declared private root bound by --trusted-access-grant")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args(argv)
    if not args.self_test and not args.path:
        ap.error("--path or --self-test is required")
    if bool(args.trusted_access_grant) != bool(args.trusted_private_root):
        ap.error("--trusted-access-grant and --trusted-private-root must be supplied together")
    if args.self_test:
        errs = self_test()
    else:
        try:
            trusted_grant = _load(Path(args.trusted_access_grant)) if args.trusted_access_grant else None
        except (OSError, ValueError, yaml.YAMLError) as exc:
            errs = ["cannot read trusted access grant: %s" % exc]
        else:
            errs = validate_path(args.path, trusted_access_grant=trusted_grant,
                                 trusted_private_root=args.trusted_private_root)
    print("check:ap_private_draft_runtime")
    for err in errs:
        print("  ERROR:", err)
    print("RESULT: %d ERROR" % len(errs))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
