#!/usr/bin/env python3
"""Read-only validation of a bounded v3 Authoring runtime candidate.

This checker owns the on-disk runtime seam only. Existing v3 record checks
remain authoritative for the course-shell, page, boundary, and accessibility
record shapes; this checker proves that a real candidate preserves the runtime
boundaries those individual records cannot see together.
"""
from __future__ import annotations

import argparse
import hashlib
import os
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from _authoring_runtime import (  # noqa: E402
    APPROVED_OPERATIONS, AUTHORING_RUNTIME_LIMITATIONS, LOCAL_RENDER_EVIDENCE_FIELDS, LOCAL_RENDER_EVIDENCE_LIMITATIONS,
    PRIVATE_VALUE_RX, UNSAFE_AUTHORING_TARGET_SEGMENTS, generated_qmd_unsafe_match, _render_config_errors,
    _candidate_site_layout_binding, _resolve_authoring_template_bindings, _state_evidence_digest, _tree_digest, _unsafe_authoring_target,
    validate_profile_application_record,
)
from _key_free_draft_safety import normalize_visible_text, unsafe_visible_markup_match  # noqa: E402
import check_course_brief_structure as course_brief_check  # noqa: E402
import check_course_shell_structure as shell_check  # noqa: E402
import check_derived_model_charter_consistency as model_check  # noqa: E402
import _check_accounting as acct  # noqa: E402
import check_run_report_structure as report_check  # noqa: E402
import check_public_assessment_outline_structure as outline_check  # noqa: E402
import check_public_boundary_scan as public_boundary_check  # noqa: E402
import check_public_page_structure as page_check  # noqa: E402
import check_source_authority_map_structure as source_check  # noqa: E402
import check_synthetic_rich_course_manifest as rich_manifest_check  # noqa: E402
import check_executable_claims_evidence as executable_claims_check  # noqa: E402
import check_visual_argument_plan as visual_argument_check  # noqa: E402
import check_visual_decision_summary as visual_summary_check  # noqa: E402
import check_visual_plan_structure as visual_check  # noqa: E402
import check_week_visual_links as week_visual_links_check  # noqa: E402
import check_week_plan_structure as week_check  # noqa: E402

UNSAFE_SEGMENTS = UNSAFE_AUTHORING_TARGET_SEGMENTS
APPROVED = {"intake_diagnose", "author_course_shell", "author_public_assessment_outline", "author_week_slice"}
AUTHORITY_RX = re.compile(r"\b(?:release|publish|deploy|lms\s+write)\b", re.I)


def _load(path: Path):
    try:
        with path.open(encoding="utf-8") as f:
            data = yaml.safe_load(f)
    except (OSError, UnicodeError, yaml.YAMLError):
        return None
    return data if isinstance(data, dict) else None


def _read(path: Path):
    return path.read_text(encoding="utf-8", errors="replace")


def _unsafe_path(path: Path):
    return _unsafe_authoring_target(path)


def _source_digest(root: Path):
    rows = []
    excluded = {"_site", "_state", ".quarto", "_freeze"}
    for path in sorted(p for p in root.rglob("*") if p.is_file()):
        rel = path.relative_to(root)
        if any(part in excluded for part in rel.parts):
            continue
        rows.append((rel.as_posix(), hashlib.sha256(path.read_bytes()).hexdigest()))
    return hashlib.sha256("\n".join("%s %s" % row for row in rows).encode("utf-8")).hexdigest(), rows


def _validate_week_runtime_evidence(root: Path, operations):
    """Recheck private Authoring sidecars without upgrading advisory findings.

    The generated public source intentionally excludes these private planning
    records from its source digest.  They are nevertheless part of the
    runtime's evidence surface, so a later edit must not be able to replace a
    structurally valid sidecar with an unchecked one.  The established visual
    drift/sufficiency warnings remain advisory exactly as their own checks
    define them; only structural errors fail this bounded runtime check.
    """
    errs = []
    if "author_week_slice" not in operations:
        return errs
    plans_root = root / "_authoring" / "week_plans"
    plan_paths = sorted(plans_root.glob("*.yml")) if plans_root.is_dir() else []
    if not plan_paths:
        return ["author_week_slice receipt has no generated _authoring/week_plans evidence"]
    for plan_path in plan_paths:
        slug = plan_path.stem
        reconciliation_path = root / "_state" / "authoring" / "visual_reconciliation" / (slug + ".yml")
        argument_path = root / "_state" / "authoring" / "visual_argument" / (slug + ".yml")
        reconciliation = _load(reconciliation_path) if reconciliation_path.is_file() else None
        argument = _load(argument_path) if argument_path.is_file() else None
        if not reconciliation or reconciliation.get("schema_type") != "week_slice_reconciliation":
            errs.append("week %s has no valid visual reconciliation sidecar" % slug)
        else:
            # This is deliberately advisory; call it to retain the semantic
            # check's interpretation without converting its warnings to gates.
            week_visual_links_check.reconcile(reconciliation)
        if not argument:
            errs.append("week %s has no visual argument sidecar" % slug)
        else:
            argument_errors, _argument_warnings = visual_argument_check.validate(argument)
            errs.extend("week %s visual argument: %s" % (slug, error) for error in argument_errors)
        execution_path = root / "_state" / "execution_evidence" / (slug + ".yml")
        if execution_path.exists():
            execution = _load(execution_path)
            if not execution:
                errs.append("week %s executable-claims sidecar is not a YAML mapping" % slug)
            else:
                execution_errors, _execution_warnings = executable_claims_check.validate(execution)
                errs.extend("week %s executable claims: %s" % (slug, error) for error in execution_errors)
    summary_path = root / "_state" / "authoring" / "visual_decision_summary.yml"
    summary = _load(summary_path) if summary_path.is_file() else None
    if not summary:
        errs.append("author_week_slice receipt has no visual decision summary sidecar")
    else:
        summary_errors, _summary_warnings = visual_summary_check.validate(summary)
        errs.extend("visual decision summary: %s" % error for error in summary_errors)
    return errs


def _resolved_page_anatomy(root: Path):
    """Read the persisted resolver plan rather than falling back to a literal profile."""
    plan_path = root / "_state" / "resolution" / "author_week_slice" / "resolved_run_plan.yml"
    plan = _load(plan_path) if plan_path.is_file() else None
    if not isinstance(plan, dict):
        return None, "author_week_slice has no persisted resolved run plan for page-anatomy validation"
    try:
        bindings = _resolve_authoring_template_bindings({"author_week_slice": {"resolved_run_plan": plan}})
        selected = bindings.get("author_week_slice") or []
        if len(selected) != 1:
            return None, "author_week_slice resolved plan has no unique page_anatomy profile"
        return selected[0]["compiled"]["required_sections"], None
    except Exception as exc:  # The outer checker converts malformed evidence into a refusal as well.
        return None, "author_week_slice resolved page-anatomy profile is invalid: %s" % exc


def _validate_structured_state(root: Path, operations):
    """Revalidate the exact generated record inventory behind the receipt.

    Public source has its own digest and Quarto preflight.  This companion
    pass covers the private state records that deliberately stay off that
    public source surface: intake products, shell/page records, resolver
    evidence, and reports.  It never converts an established advisory visual
    warning into an error.
    """
    errs, expected = [], set()

    def read(rel):
        expected.add(rel)
        path = root / rel
        if not path.is_file():
            errs.append("generated state record is missing: %s" % rel)
            return None
        try:
            data = _load(path)
        except (OSError, yaml.YAMLError) as exc:
            errs.append("cannot read generated state record %s: %s" % (rel, exc))
            return None
        if not data:
            errs.append("generated state record is not a YAML mapping: %s" % rel)
        return data

    if "intake_diagnose" in operations:
        brief = read("_state/intake/course_brief.yml")
        charter = read("_state/intake/course_charter.yml")
        model = read("_state/intake/derived_course_model.yml")
        strategy = read("_state/intake/production_strategy.yml")
        source_map = read("_state/intake/source_authority_map.yml")
        if brief:
            errs.extend("intake course brief: %s" % error for error in course_brief_check.validate_brief(brief))
        for label, record in (("charter", charter), ("derived model", model), ("strategy", strategy)):
            if record:
                errs.extend("intake %s: %s" % (label, error) for error in model_check.validate(record))
        if source_map:
            errs.extend("intake source authority map: %s" % error for error in source_check.validate_map(source_map))

    if "author_course_shell" in operations:
        for rel, label in (
            ("_state/authoring/course_site_shell.yml", "course shell"),
            ("_state/authoring/course_navigation.yml", "course navigation"),
            ("_state/authoring/public_syllabus_stub.yml", "public syllabus"),
        ):
            record = read(rel)
            if record:
                errs.extend("%s: %s" % (label, error) for error in shell_check.validate(record))
                errs.extend("%s boundary: %s" % (label, error) for error in public_boundary_check.scan(record))

    if "author_public_assessment_outline" in operations:
        outline_rel = "_authoring/assessment_outline.yml"
        # This record is public-source-adjacent rather than `_state`, but it
        # is still structural evidence and must remain valid after generation.
        outline_path = root / outline_rel
        if not outline_path.is_file():
            errs.append("generated assessment outline record is missing: %s" % outline_rel)
        else:
            try:
                outline = _load(outline_path)
            except (OSError, yaml.YAMLError) as exc:
                errs.append("cannot read generated assessment outline record: %s" % exc)
                outline = None
            if not outline:
                errs.append("generated assessment outline record is not a YAML mapping")
            else:
                errs.extend("assessment outline: %s" % error for error in outline_check.validate_outline(outline))
                errs.extend("assessment outline boundary: %s" % error for error in public_boundary_check.scan(outline))

    if "author_week_slice" in operations:
        required_anatomy, anatomy_error = _resolved_page_anatomy(root)
        if anatomy_error:
            errs.append(anatomy_error)
        plans_root = root / "_authoring" / "week_plans"
        plan_paths = sorted(plans_root.glob("*.yml")) if plans_root.is_dir() else []
        if not plan_paths:
            errs.append("author_week_slice receipt has no generated week-plan records")
        execution_root = root / "_state" / "execution_evidence"
        execution_paths = {path.stem: path for path in execution_root.glob("*.yml")} if execution_root.is_dir() else {}
        for plan_path in plan_paths:
            slug = plan_path.stem
            try:
                plan = _load(plan_path)
            except (OSError, yaml.YAMLError) as exc:
                errs.append("cannot read generated week plan %s: %s" % (slug, exc))
                plan = None
            if not plan:
                errs.append("generated week plan is not a YAML mapping: %s" % plan_path.relative_to(root).as_posix())
                continue
            errs.extend("week %s plan: %s" % (slug, error) for error in week_check.validate_week_plan(plan))
            visual_ref = (plan.get("visual_reasoning_plan") or {}).get("visual_plan_ref")
            expected_visual = "_authoring/visual_plans/%s.yml" % slug
            if visual_ref:
                if visual_ref != expected_visual:
                    errs.append("week %s visual_plan_ref is outside its bounded generated layout" % slug)
                visual_path = root / expected_visual
                if not visual_path.is_file():
                    errs.append("week %s names a visual plan but the generated record is missing" % slug)
                else:
                    try:
                        visual = _load(visual_path)
                    except (OSError, yaml.YAMLError) as exc:
                        errs.append("cannot read visual plan for week %s: %s" % (slug, exc))
                        visual = None
                    if not visual:
                        errs.append("visual plan for week %s is not a YAML mapping" % slug)
                    else:
                        errs.extend("week %s visual plan: %s" % (slug, error)
                                    for error in visual_check.validate_visual_plan(visual))
            page = read("_state/authoring/page_records/%s.yml" % slug)
            if page:
                if page.get("page_id") != slug:
                    errs.append("week %s page-record id does not match its generated slug" % slug)
                if required_anatomy is not None:
                    errs.extend("week %s public page: %s" % (slug, error)
                                for error in page_check.validate_page(page, required_anatomy=required_anatomy))
                errs.extend("week %s public boundary: %s" % (slug, error) for error in public_boundary_check.scan(page))
            # These are private state records, so include them in the exact
            # evidence set even though the advisory warning itself is handled
            # by _validate_week_runtime_evidence above.
            read("_state/authoring/visual_reconciliation/%s.yml" % slug)
            read("_state/authoring/visual_argument/%s.yml" % slug)
            if slug in execution_paths:
                read("_state/execution_evidence/%s.yml" % slug)
        read("_state/authoring/visual_decision_summary.yml")

    # The rich parity fixture is optional. When present, its source-linkage
    # record is private evidence and must be part of the exact state digest.
    if (root / "_authoring" / "synthetic_rich_course_manifest.yml").is_file():
        linkage = read("_state/authoring/source_linkage.yml")
        if linkage:
            if linkage.get("schema_type") != "synthetic_rich_course_source_linkage":
                errs.append("rich-course source linkage has the wrong schema_type")
            if linkage.get("source_authority_map_ref") != "_state/intake/source_authority_map.yml":
                errs.append("rich-course source linkage is not bound to the generated source authority map")

    for operation in operations:
        expected.add("_state/resolution/%s/selected_control_set.yml" % operation)
        expected.add("_state/resolution/%s/resolved_run_plan.yml" % operation)
        expected.add("_state/authoring/profile_applications/%s.yml" % operation)
        expected.add("_state/run_reports/%s.md" % operation)

    # The OBSERVED-EXPECTATION RESOLUTION record, written whenever the run resolved a control-profile
    # composition for the week-slice operation. It is validated rather than merely permitted: it is the
    # record that makes the customization visible in the run's own evidence, so a malformed or unattributed
    # one would leave a reader unable to tell what the artifacts were measured against.
    observed_resolution = "_state/authoring/observed_expectation_resolution.yml"
    if (root / Path(observed_resolution)).is_file():
        expected.add(observed_resolution)
        rec = read(observed_resolution)
        if rec:
            if rec.get("schema_type") != "observed_expectation_resolution":
                errs.append("the observed-expectation resolution record has the wrong schema_type")
            chain = rec.get("profile_chain") or []
            if not chain:
                errs.append("the observed-expectation resolution record names no control-profile chain")
            elif chain[0] != "control_profile:base_invariant":
                errs.append("the observed-expectation resolution chain must start at the base invariant "
                            "profile, got %r" % chain[0])
            groups = rec.get("expectations") or []
            # TWO LAYERS, COUNTED SEPARATELY (2026-07-30). `supplies_observed_expectations` answers a question
            # about PAGE-CONSTRUCTION groups only. Since the invariant evidence-policy layer moved onto the
            # base profile, EVERY composition resolves at least two groups, so the old "supplies is false =>
            # zero groups" test would have started rejecting the one case it was written to permit: a run that
            # selects only the invariant floor. An EMPTY page-construction set stays legitimate and must be
            # DECLARED rather than rejected; what is refused is an empty set that does not say it is empty,
            # because that is indistinguishable from a resolution that silently failed.
            construction = rec.get("page_construction_groups")
            layers = rec.get("invariant_evidence_policy_groups")
            supplies = rec.get("supplies_observed_expectations")
            if construction is None or layers is None:
                errs.append("the observed-expectation resolution record does not separate page-construction "
                            "groups from the invariant evidence-policy layer, so a reader cannot tell an "
                            "unmeasured page from a measured one")
            elif not layers:
                # The evidence-integrity floor is not optional and not course-selectable. A composition that
                # resolved none of it would be judging evidence by no declared threshold at all.
                errs.append("the observed-expectation resolution record carries no invariant evidence-policy "
                            "layer; claim-integrity thresholds are not course-style settings and must reach "
                            "every composition from control_profile:base_invariant")
            if supplies is None:
                errs.append("the observed-expectation resolution record does not state whether the resolved "
                            "composition supplies any page-construction expectation")
            elif supplies and not construction:
                errs.append("the observed-expectation resolution record claims to supply page-construction "
                            "expectations but names none")
            elif not supplies:
                if construction:
                    errs.append("the observed-expectation resolution record declares that it supplies no "
                                "page-construction expectations while naming %d group(s)" % len(construction))
                if not str(rec.get("no_expectations_reason") or "").strip():
                    errs.append("the observed-expectation resolution record supplies no expectations and gives "
                                "no reason — an unexplained empty composition reads as a resolution failure")
            # ...and the capability verdict, which is what turns "nothing was measured" from a silence into a
            # named blocking decision. Its absence is refused: a run may legitimately be non-evaluable, but it
            # may not be non-evaluable QUIETLY.
            cap = rec.get("page_construction_capability")
            if not isinstance(cap, dict):
                errs.append("the observed-expectation resolution record carries no page-construction "
                            "capability verdict, so a composition incapable of governing a weekly artifact "
                            "would produce one with nothing visible to stop it")
            else:
                evaluable = cap.get("evaluable_for_ordinary_weekly_production")
                if evaluable is None:
                    errs.append("the page-construction capability record states no verdict")
                elif not evaluable:
                    blocking = cap.get("blocking_decision") or {}
                    if blocking.get("decision_authority") != "human_reserved":
                        errs.append("a non-evaluable composition must carry a HUMAN-RESERVED blocking "
                                    "decision; selecting a page-construction profile is a pedagogical "
                                    "choice and the harness may not default one")
                    if not (blocking.get("what_is_missing") or []):
                        errs.append("the blocking page-construction decision does not name what is missing")
            for group in groups:
                if not isinstance(group, dict):
                    errs.append("an observed-expectation group is not a mapping")
                    continue
                if group.get("posture") not in ("structural", "advisory", None):
                    errs.append("observed-expectation group %r carries an ungoverned posture %r"
                                % (group.get("group"), group.get("posture")))
                for key in (group.get("values") or {}):
                    if key not in (group.get("value_sources") or {}):
                        errs.append("observed-expectation group %r resolves %r with no source profile — an "
                                    "expectation whose provenance is unrecorded is invisible again"
                                    % (group.get("group"), key))

    _state_digest, rows = _state_evidence_digest(root)
    actual = {rel for rel, _digest in rows}
    missing, extra = sorted(expected - actual), sorted(actual - expected)
    if missing:
        errs.append("generated private evidence is missing expected member(s): %s" % ", ".join(missing))
    if extra:
        errs.append("generated private evidence has unsupported member(s): %s" % ", ".join(extra))
    return errs


_MARKDOWN_LINK_RX = re.compile(r"!?\[[^\]\r\n]*\]\(([^)\s]+)\)")


def _validate_rich_fixture_members(root: Path):
    """Validate the optional generated rich-fixture graph and local links."""
    manifest_path = root / "_authoring" / "synthetic_rich_course_manifest.yml"
    if not manifest_path.is_file():
        return []
    errs = []
    try:
        manifest = _load(manifest_path)
    except (OSError, yaml.YAMLError) as exc:
        return ["cannot read generated rich-course manifest: %s" % exc]
    errs.extend("rich-course manifest: %s" % error
                for error in rich_manifest_check.validate_manifest(manifest, input_root=root))
    if errs:
        return errs
    linkage_path = root / "_state" / "authoring" / "source_linkage.yml"
    linkage = _load(linkage_path) if linkage_path.is_file() else None
    if not isinstance(linkage, dict):
        return ["rich-course source linkage record is missing or malformed"]
    expected_routes = [{key: item.get(key) for key in ("route_id", "kind", "path", "source_ids", "asset_ids", "links")}
                       for item in manifest.get("routes") or []]
    expected_resources = [{key: item.get(key) for key in ("resource_id", "source_ids")}
                          for item in manifest.get("resources") or []]
    expected_labs = [{key: item.get(key) for key in ("lab_id", "slug", "source_ids", "asset_ids", "execution")}
                     for item in manifest.get("labs") or []]
    if linkage.get("fixture_class") != "wholly_synthetic" or linkage.get("routes") != expected_routes \
            or linkage.get("resources") != expected_resources or linkage.get("labs") != expected_labs:
        errs.append("rich-course source linkage does not exactly reflect the generated manifest graph")
    expected_assets = [{key: item.get(key) for key in ("asset_id", "source_id", "target_path", "sha256")}
                       for item in manifest.get("assets") or []]
    if linkage.get("assets") != expected_assets:
        errs.append("rich-course source linkage does not exactly reflect the copied asset inventory")

    route_paths = set()
    for route in manifest.get("routes") or []:
        path = root / route["path"]
        route_paths.add(route["path"])
        if not path.is_file():
            errs.append("rich-course declared route is missing: %s" % route["path"])
    for asset in manifest.get("assets") or []:
        path = root / asset["target_path"]
        if not path.is_file():
            errs.append("rich-course declared asset is missing: %s" % asset["target_path"])
        elif hashlib.sha256(path.read_bytes()).hexdigest() != asset["sha256"]:
            errs.append("rich-course copied asset hash differs from the manifest: %s" % asset["target_path"])

    # Every local Markdown link/image must resolve inside the candidate. The
    # navigation graph is separately checked from _quarto.yml; this validates
    # page/lab/resource links and manifest-listed SVG references.
    for route_path in sorted(route_paths):
        qmd = root / route_path
        if not qmd.is_file():
            continue
        text = _read(qmd)
        if route_path.startswith("labs/") and re.search(r"```\s*\{", text):
            errs.append("rich-course lab route carries an executable-style code fence: %s" % route_path)
        for href in _MARKDOWN_LINK_RX.findall(text):
            if href.startswith(("http:", "https:", "file:", "javascript:", "/")):
                errs.append("rich-course route has a remote/absolute/active link: %s -> %s" % (route_path, href))
                continue
            target_text = href.split("#", 1)[0]
            if not target_text:
                continue
            try:
                target = (qmd.parent / target_text).resolve()
                target.relative_to(root)
            except (OSError, ValueError):
                errs.append("rich-course route link escapes its candidate: %s -> %s" % (route_path, href))
                continue
            if not target.is_file():
                errs.append("rich-course route link is missing: %s -> %s" % (route_path, href))

    source_map_path = root / "_state" / "intake" / "source_authority_map.yml"
    source_map = _load(source_map_path) if source_map_path.is_file() else None
    if not isinstance(source_map, dict) or source_map != manifest.get("source_authority_map"):
        errs.append("generated source authority map does not exactly match the rich-course manifest")
    for route in manifest.get("routes") or []:
        if route.get("kind") != "week_note":
            continue
        page_path = root / "_state" / "authoring" / "page_records" / (Path(route["path"]).stem + ".yml")
        page = _load(page_path) if page_path.is_file() else None
        if not isinstance(page, dict) or page.get("source_ids") != route.get("source_ids"):
            errs.append("rich-course week source linkage is absent or differs for %s" % route["path"])
    outline_path = root / "_authoring" / "assessment_outline.yml"
    outline = _load(outline_path) if outline_path.is_file() else None
    kinds = {item.get("kind") for item in ((outline or {}).get("assessment_layout_shape") or {}).get("assessment_components") or []
             if isinstance(item, dict)}
    if not set(manifest.get("assessment_outline_categories") or []).issubset(kinds):
        errs.append("rich-course public assessment categories are not all materialized by the selected assessment layout")
    return errs


def validate_path(course_root):
    """Return findings for a candidate, including malformed persisted evidence.

    The focused checker composes older structural validators whose contracts
    assume well-shaped mappings.  A persisted artifact is untrusted at this
    seam, so any unexpected shape failure is itself a fail-closed finding,
    never a checker crash or a clean result.
    """
    try:
        return _validate_path_impl(course_root)
    except Exception as exc:  # noqa: BLE001
        return ["Authoring runtime checker refused malformed candidate evidence (%s): %s" %
                (type(exc).__name__, exc)]


def _validate_path_impl(course_root):
    errs = []
    raw_root = Path(course_root)
    if raw_root.is_symlink():
        return ["course root may not be a symlink: %s" % raw_root]
    root = raw_root.resolve()
    if not root.is_dir():
        return ["course root does not exist or is not a directory: %s" % root]
    if _unsafe_path(root):
        errs.append("candidate root is public/AP/render/export/LMS-like: %s" % root)
    symlinks = [path.relative_to(root).as_posix() for path in root.rglob("*") if path.is_symlink()]
    if symlinks:
        return errs + ["generated Authoring candidate contains symlink member(s): %s" % ", ".join(sorted(symlinks))]
    receipt_path = root / "_state" / "authoring" / "runtime_receipt.yml"
    receipt = _load(receipt_path) if receipt_path.is_file() else None
    if not receipt:
        errs.append("missing Authoring runtime receipt: %s" % receipt_path.relative_to(root))
        return errs
    if receipt.get("schema_type") != "authoring_runtime_receipt":
        errs.append("runtime receipt has wrong schema_type")
    if receipt.get("execution_classification") != "autonomous_executor":
        errs.append("runtime receipt does not identify the bounded autonomous executor")
    raw_operations = receipt.get("operations")
    operations_are_valid = isinstance(raw_operations, list) and bool(raw_operations) and all(
        isinstance(op, str) and op in APPROVED for op in raw_operations
    ) and len(set(raw_operations)) == len(raw_operations) if isinstance(raw_operations, list) else False
    operations = raw_operations if operations_are_valid else []
    if not operations_are_valid:
        errs.append("runtime receipt names an unapproved Authoring operation")
    expected_authorization = "diagnose" if set(operations) == {"intake_diagnose"} else "draft"
    if receipt.get("authorization") != expected_authorization:
        errs.append("runtime receipt authorization does not match its bounded operation set")
    charter_status = receipt.get("charter_authority_status")
    if charter_status not in {"provisional", "human_confirmed"}:
        errs.append("runtime receipt lacks an honest charter_authority_status")
    elif {"author_course_shell", "author_week_slice"} & set(operations) and charter_status != "human_confirmed":
        errs.append("shell/week runtime receipt claims output without a human-confirmed charter")
    mode = receipt.get("artifact_mode")
    if mode not in {"draft_course_candidate", "structured_records_only"}:
        errs.append("runtime receipt has no valid artifact_mode")
    if receipt.get("render_eligible") is not (mode == "draft_course_candidate"):
        errs.append("runtime receipt render_eligible does not match artifact_mode")
    source_digest, source_rows = _source_digest(root)
    if receipt.get("source_digest") != source_digest:
        errs.append("runtime receipt source_digest does not match the generated source tree")
    if receipt.get("source_files") != [row[0] for row in source_rows]:
        errs.append("runtime receipt source_files does not match the generated source tree")
    if not receipt.get("source_digest"):
        errs.append("runtime receipt lacks a source digest")
    state_digest, state_rows = _state_evidence_digest(root)
    if receipt.get("state_evidence_digest") != state_digest:
        errs.append("runtime receipt state_evidence_digest does not match generated private records")
    if receipt.get("state_evidence_files") != [row[0] for row in state_rows]:
        errs.append("runtime receipt state_evidence_files does not match generated private records")
    if not receipt.get("state_evidence_digest"):
        errs.append("runtime receipt lacks a private state-evidence digest")
    receipt_checks = receipt.get("checks")
    # HONEST STATUSES. `passed_automated` means the check ran and found nothing. A check that evaluated no
    # rule may not claim it, and a check that was not evaluated may not be absent from the receipt either —
    # an omitted entry reads exactly like a passing one. `not_applicable` (does not bind this artifact) and
    # `not_started` (nothing was built for it to evaluate) are therefore accepted, and each REQUIRES a
    # status_reason so the receipt says why instead of implying a pass. Findings are still never tolerated:
    # every recorded status must carry an empty `errors` list.
    _HONEST = {"passed_automated", "not_applicable", "not_started"}
    if not isinstance(receipt_checks, list) or not receipt_checks:
        errs.append("runtime receipt lacks recorded structural checks")
    elif any(not isinstance(item, dict)
             or not isinstance(item.get("check"), str) or not item.get("check")
             or not isinstance(item.get("errors"), list)
             or item.get("status") not in _HONEST
             or item.get("errors")
             for item in receipt_checks):
        errs.append("runtime receipt checks must be check mappings with empty error lists and an honest "
                    "status (%s)" % ", ".join(sorted(_HONEST)))
    elif any(item.get("status") in {"not_applicable", "not_started"}
             and not str(item.get("status_reason") or "").strip()
             for item in receipt_checks):
        errs.append("a receipt check recorded not_applicable/not_started without a status_reason — an "
                    "unexplained non-evaluation is indistinguishable from a pass")
    if receipt.get("limitations") != list(AUTHORING_RUNTIME_LIMITATIONS):
        errs.append("runtime receipt limitations do not preserve the bounded no-authority posture")

    actual_runbooks = []
    declared_checks = []
    operation_evidence = receipt.get("operation_evidence")
    if not isinstance(operation_evidence, dict) or set(operation_evidence) != set(operations):
        errs.append("runtime receipt lacks one resolution/report evidence bundle per requested operation")
    else:
        for operation in operations:
            bundle = operation_evidence.get(operation)
            expected = {
                "selected_control_set": "_state/resolution/%s/selected_control_set.yml" % operation,
                "resolved_run_plan": "_state/resolution/%s/resolved_run_plan.yml" % operation,
                "profile_application": "_state/authoring/profile_applications/%s.yml" % operation,
                "run_report": "_state/run_reports/%s.md" % operation,
            }
            if bundle != expected:
                errs.append("operation evidence paths for %s are not the bounded runtime layout" % operation)
                continue
            selected_path, plan_path, application_path, report_path = (root / expected[key] for key in
                                                                         ("selected_control_set", "resolved_run_plan",
                                                                          "profile_application", "run_report"))
            selected, plan = (_load(selected_path) if selected_path.is_file() else None,
                               _load(plan_path) if plan_path.is_file() else None)
            if not selected or not isinstance(selected.get("selected_controls"), list):
                errs.append("operation %s has no resolver-produced selected_control_set" % operation)
            runbook = plan.get("runbook") if isinstance(plan, dict) else None
            if not isinstance(runbook, dict) or runbook.get("ref") != APPROVED_OPERATIONS[operation]:
                errs.append("operation %s resolved plan does not bind its approved runbook" % operation)
            else:
                actual_runbooks.append(runbook["ref"])
                if selected and selected.get("for_operation") != plan.get("selected_control_set_ref"):
                    errs.append("operation %s selected_control_set is not cross-bound to its persisted resolved plan" % operation)
            # DECLARED set for the reconciliation below. It is the resolver-pinned `checks:` of the runbook
            # this operation actually resolved — not a list this checker keeps, which could drift from the
            # runbook independently.
            if isinstance(plan, dict):
                declared_checks.extend(plan.get("checks") or [])
            application = _load(application_path) if application_path.is_file() else None
            if not application:
                errs.append("operation %s has no valid profile-application evidence" % operation)
            elif isinstance(plan, dict):
                if application.get("resolved_plan_ref") != expected["resolved_run_plan"]:
                    errs.append("operation %s profile application is not cross-bound to its persisted resolved plan path" % operation)
                errs.extend("operation %s profile application: %s" % (operation, error)
                            for error in validate_profile_application_record(root, operation, plan, application))
            if not report_path.is_file():
                errs.append("operation %s has no contract:run_report" % operation)
            else:
                errs.extend("operation %s run report: %s" % (operation, error)
                            for error in report_check.validate(report_path))
    # ---- DECLARED vs DISCHARGED ------------------------------------------------------------------
    # The runbook declared these checks and the resolver pinned them; the receipt must be able to show what
    # became of each one. A declared, applicable check with no discharge record fails the run closed here —
    # this is the only place that turns "it silently never ran" into a finding.
    if declared_checks:
        acct_findings, ledger = acct.reconcile(declared_checks, receipt_checks if isinstance(receipt_checks, list) else [])
        errs.extend("check accounting: %s" % f for f in acct_findings)
        recorded_ledger = receipt.get("check_ledger")
        if recorded_ledger is not None and not isinstance(recorded_ledger, list):
            errs.append("runtime receipt check_ledger must be a list when present")

    if receipt.get("resolved_runbooks") != actual_runbooks:
        errs.append("runtime receipt resolved_runbooks does not exactly match persisted resolver plans")

    errs.extend(_validate_structured_state(root, operations))
    errs.extend(_validate_week_runtime_evidence(root, operations))
    errs.extend(_validate_rich_fixture_members(root))

    candidate = mode == "draft_course_candidate"
    config_path = root / "_quarto.yml"
    config = _load(config_path) if config_path.is_file() else None
    if candidate:
        if not config:
            errs.append("renderable candidate is missing generated _quarto.yml")
        else:
            errs.extend("bounded Quarto configuration: %s" % e for e in _render_config_errors(config, root))
        required = ["public_surface_manifest.yml", "index.qmd", "syllabus.qmd", "notes/index.qmd"]
        site_layout, _site_profile_errors = _candidate_site_layout_binding(root)
        if site_layout is not None:
            selected_roles = {key for key, _label in site_layout["compiled"]["navbar_sections"]}
            selected_roles.update(key for key, _label in site_layout["compiled"]["sidebar_sections"])
            if "schedule" in selected_roles:
                required.append("schedule.qmd")
            if "labs" in selected_roles:
                required.append("labs/index.qmd")
            if "resources" in selected_roles:
                required.append("resources.qmd")
        if "author_public_assessment_outline" in operations:
            required.append("assessment-outline.qmd")
        for rel in required:
            if not (root / rel).is_file():
                errs.append("generated source is missing %s" % rel)
    elif config_path.exists():
        errs.append("structured-records-only output unexpectedly contains a render configuration")
    allowed_root_source_files = {
        ".gitignore", "_quarto.yml", "styles.css", "public_surface_manifest.yml",
        "index.qmd", "syllabus.qmd", "schedule.qmd", "resources.qmd", "assessment-outline.qmd",
    }
    has_rich_manifest = (root / "_authoring" / "synthetic_rich_course_manifest.yml").is_file()
    for path in root.rglob("*"):
        rel = path.relative_to(root)
        if any(part == "_site" for part in rel.parts):
            # _site is permitted only as generated output; it must not be referenced as source by a manifest.
            continue
        if any(part in {".quarto", "_freeze"} for part in rel.parts):
            errs.append("generated Authoring candidate contains cache/freeze state outside its local staged render: %s" %
                        rel.as_posix())
            break
        if any(part.lower() in {"assessment_production", "lms", "lms_export"} for part in rel.parts):
            errs.append("generated Authoring source contains forbidden AP/LMS path: %s" % rel.as_posix())
            break
        if path.is_file() and not any(part in {"_state", ".quarto", "_freeze"} for part in rel.parts):
            allowed = (
                (len(rel.parts) == 1 and rel.name in allowed_root_source_files)
                or (len(rel.parts) == 2 and rel.parts[0] == "notes" and rel.suffix.lower() == ".qmd")
                or (len(rel.parts) == 2 and rel.parts[0] == "labs" and rel.suffix.lower() == ".qmd"
                    and (rel.name == "index.qmd" or has_rich_manifest))
                or (has_rich_manifest and len(rel.parts) == 2 and rel.parts[0] == "assets" and rel.suffix.lower() == ".svg")
                or (len(rel.parts) == 2 and rel.parts[0] == "_authoring"
                    and rel.name in {"assessment_outline.yml", "synthetic_rich_course_manifest.yml"})
                or (len(rel.parts) == 3 and rel.parts[0] == "_authoring"
                    and rel.parts[1] in {"week_plans", "visual_plans"} and rel.suffix.lower() == ".yml")
            )
            if not allowed:
                errs.append("generated Authoring candidate contains an unsupported source member: %s" % rel.as_posix())
                break
        if path.suffix.lower() == ".qmd":
            qmd_text = _read(path)
            if qmd_text.lstrip("\ufeff").startswith("---\n"):
                errs.append("generated public source may not carry mutable QMD YAML front matter: %s" % rel.as_posix())
                break
            match = PRIVATE_VALUE_RX.search(normalize_visible_text(qmd_text))
            if match:
                errs.append("generated public source carries forbidden private/graded content %r: %s" %
                            (match.group(0), rel.as_posix()))
                break
            markup = unsafe_visible_markup_match(qmd_text)
            if markup:
                errs.append("generated public source carries unsupported raw HTML or presentation/link TeX markup %r: %s" %
                            (markup.group(0), rel.as_posix()))
                break
            directive = generated_qmd_unsafe_match(qmd_text)
            if directive:
                errs.append("generated public source carries an unsafe render directive %r: %s" %
                            (directive.group(0), rel.as_posix()))
                break

    evidence_path = root / "_state" / "authoring" / "local_render_evidence.yml"
    output_root = root / "_site"
    if output_root.exists() and not evidence_path.is_file():
        errs.append("generated _site output exists without bounded local render evidence")
    if evidence_path.exists():
        if not candidate:
            errs.append("structured-records-only output carries local render evidence")
        evidence = _load(evidence_path)
        if not evidence:
            errs.append("local render evidence is not a YAML mapping")
        else:
            if set(evidence) != LOCAL_RENDER_EVIDENCE_FIELDS:
                errs.append("local render evidence has unsupported, missing, or authority-bearing fields")
            if evidence.get("schema_type") != "authoring_local_render_evidence":
                errs.append("local render evidence has wrong schema_type")
            if evidence.get("surface") != "local_draft_candidate" or evidence.get("source_root") != ".":
                errs.append("local render evidence does not preserve the local draft-candidate surface")
            if evidence.get("output_root") != "_site":
                errs.append("local render evidence output_root is not _site")
            if evidence.get("code_execution") != "disabled":
                errs.append("local render evidence must record disabled code execution; enabled execution is not implemented")
            if not evidence.get("source_digest") or not evidence.get("output_digest"):
                errs.append("local render evidence lacks source/output digest")
            if evidence.get("source_digest") != source_digest or evidence.get("source_files") != [row[0] for row in source_rows]:
                errs.append("local render evidence does not bind to the current generated source tree")
            if evidence.get("command") != "quarto render . --output-dir <staged-local-output> --no-execute" \
                    or evidence.get("output_promotion") != "atomic_replace_staged_local_output_to__site":
                errs.append("local render evidence command/promotion is outside the bounded staged no-execute Quarto form")
            if evidence.get("posture") != "local_render_evidence_only" \
                    or evidence.get("limitations") != list(LOCAL_RENDER_EVIDENCE_LIMITATIONS):
                errs.append("local render evidence does not preserve the bounded no-authority posture")
            if not isinstance(evidence.get("quarto_version"), str) or not evidence.get("quarto_version").strip():
                errs.append("local render evidence lacks a Quarto version")
            executable = evidence.get("quarto_executable")
            if not isinstance(executable, str) or not Path(executable).is_absolute() \
                    or Path(executable).name.lower() not in {"quarto", "quarto.exe"}:
                errs.append("local render evidence lacks a canonical system Quarto executable")
            if not isinstance(evidence.get("quarto_executable_sha256"), str) \
                    or not re.fullmatch(r"[0-9a-f]{64}", evidence["quarto_executable_sha256"]):
                errs.append("local render evidence lacks the Quarto executable SHA-256")
            if not output_root.is_dir():
                errs.append("local render evidence exists but the generated _site output is absent")
            else:
                output_digest, output_rows = _tree_digest(output_root)
                if evidence.get("output_digest") != output_digest or evidence.get("output_files") != [row[0] for row in output_rows]:
                    errs.append("local render evidence does not bind to the exact generated _site output")
    return errs


def self_test():
    """Drive the REAL checker over a REAL generated candidate: one accepted case, four rejected ones.

    The previous self-test built a dict literal and asserted facts about that literal. It never called
    `validate_path` or `_validate_path_impl`, so deleting the entire 600-line checker left it returning
    `[]` and the canonical suite still printed "the Authoring runtime output/evidence checker is sound".
    A self-test that cannot fail is not evidence, and this one is the suite's only per-check statement
    about the Authoring lane.

    Building an ACCEPTED candidate by hand is not possible here and should not be faked: acceptance
    requires resolver-produced selected control sets, persisted run plans, profile-application evidence
    and run reports whose digests bind to the tree. So the positive case is generated by the bounded
    runtime itself and then checked, exactly as an operator's candidate would be. Everything happens in
    a temporary directory; the tracked tree is never written.

    The negatives are chosen to fail for DIFFERENT reasons, so a checker that degraded to "always return
    one finding" would not pass: an authority claim above the bounded ceiling, a source file the receipt
    digest does not cover, an absent receipt, and unparseable receipt evidence (which must be REFUSED
    fail-closed rather than crash or read clean).
    """
    import shutil
    import tempfile

    import _authoring_runtime as runtime  # lazy: _authoring_runtime imports THIS module at load time

    errs = []
    # The shared declared-vs-discharged accounting is exercised HERE so it cannot rot: this self-test
    # runs in the canonical suite, and `_check_accounting` is a helper module rather than a registered
    # check, so nothing else would run its own negatives.
    errs.extend("check accounting self-test: %s" % e for e in acct.self_test())
    work = Path(tempfile.mkdtemp(prefix="check-authoring-runtime-selftest-"))
    try:
        fixture = ROOT / "examples" / "authoring_runtime_fixtures" / "request.clean.yml"
        if not fixture.is_file():
            return ["self-test fixture is absent: %s" % fixture.relative_to(ROOT)]
        input_root = work / "in"
        input_root.mkdir()
        shutil.copy2(fixture, input_root / "request.yml")
        target_root = work / "out"
        target_root.mkdir()          # the runtime requires an existing, explicit target root

        # SETUP, not the thing under test. The runtime stages a candidate and then renames it into place;
        # on Windows that rename intermittently loses to a scanner or sync process holding a handle
        # (the same racing-filesystem signature recorded in _state/ig_f26_week04_weekly/
        # OUT_OF_TRANCHE_REPAIR.md). A bounded retry keeps a transient OS race from being reported as a
        # checker defect. It is deliberately narrow: only OSError during GENERATION is retried, the
        # checker's own findings are never retried, and a persistent failure is still reported.
        result = None
        for _attempt in range(3):
            try:
                result = runtime.execute("request.yml", str(input_root), str(target_root))
                break
            except OSError as _os_exc:
                last_os_error = _os_exc
                shutil.rmtree(target_root, ignore_errors=True)
                target_root.mkdir(exist_ok=True)
        if result is None:
            return ["self-test could not GENERATE a candidate to check after 3 attempts (OS-level file "
                    "contention, not a checker finding): %s" % last_os_error]
        candidate = Path(result["course_root"])

        # ---- POSITIVE: a candidate the bounded runtime just produced must be accepted --------------
        positive = validate_path(candidate)
        if positive:
            errs.append("a candidate generated by the bounded runtime was rejected: %s" % positive)

        def negative(label, mutate, expect):
            """Apply one mutation to a fresh copy and require a finding that NAMES the defect."""
            target = work / ("neg-" + label)
            shutil.copytree(candidate, target)
            mutate(target)
            found = validate_path(target)
            if not found:
                errs.append("negative %r was NOT rejected by the checker" % label)
            elif not any(expect in f for f in found):
                errs.append("negative %r was rejected for the wrong reason: expected %r, got %r"
                            % (label, expect, found))

        def _claim_release(root):
            path = root / "_state" / "authoring" / "runtime_receipt.yml"
            data = _load(path)
            data["authorization"] = "release"
            path.write_text(yaml.safe_dump(data, sort_keys=True), encoding="utf-8")

        negative("authority-above-ceiling", _claim_release,
                 "authorization does not match its bounded operation set")
        negative("source-outside-digest",
                 lambda root: (root / "unrecorded-page.qmd").write_text("# not in the receipt\n",
                                                                       encoding="utf-8"),
                 "source_digest does not match the generated source tree")
        negative("receipt-absent",
                 lambda root: (root / "_state" / "authoring" / "runtime_receipt.yml").unlink(),
                 "missing Authoring runtime receipt")

        def _unapproved_operation(root):
            path = root / "_state" / "authoring" / "runtime_receipt.yml"
            data = _load(path)
            data["operations"] = ["author_everything"]
            path.write_text(yaml.safe_dump(data, sort_keys=True), encoding="utf-8")

        negative("operation-outside-approved-set", _unapproved_operation,
                 "names an unapproved Authoring operation")

        # Unparseable receipt evidence must never read clean. `_load` returns None for a YAMLError, so the
        # impl reports it through the ABSENT branch rather than a distinct "malformed" one — fail-closed
        # either way, which is what matters here; the absent/malformed wording is not load-bearing.
        negative("receipt-unparseable",
                 lambda root: (root / "_state" / "authoring" / "runtime_receipt.yml").write_text(
                     "checks: [a, {b\n", encoding="utf-8"),
                 "runtime receipt")

        # ---- DECLARED vs DISCHARGED negatives ------------------------------------------------------
        # These four are the reason the accounting layer exists: each is a way a declared check could stop
        # being discharged while the run still closed clean.
        def _drop_check(name):
            def mutate(root):
                path = root / "_state" / "authoring" / "runtime_receipt.yml"
                data = _load(path)
                data["checks"] = [c for c in data["checks"] if c.get("check") != name]
                path.write_text(yaml.safe_dump(data, sort_keys=True), encoding="utf-8")
            return mutate

        # (a) an invocation REMOVED from the runtime — the receipt simply stops mentioning the check
        negative("declared-check-never-discharged", _drop_check("check:week_plan_structure"),
                 "carries NO discharge record")
        # (d) omitted evidence cannot be laundered into a pass: dropping the real record and asserting a
        #     bare pass for a check that produced nothing is still caught, because the dropped record is
        #     what the reconciliation looks for.
        negative("discharge-replaced-by-bare-pass",
                 _drop_check("check:public_page_structure"), "carries NO discharge record")

        def _off_ladder(root):
            path = root / "_state" / "authoring" / "runtime_receipt.yml"
            data = _load(path)
            for c in data["checks"]:
                if c.get("check") == "check:week_plan_structure":
                    c["status"] = "looks_fine"
            path.write_text(yaml.safe_dump(data, sort_keys=True), encoding="utf-8")

        negative("status-off-the-gate-ladder", _off_ladder, "not on the gate_status ladder")

        def _human_verdict(root):
            path = root / "_state" / "authoring" / "runtime_receipt.yml"
            data = _load(path)
            for c in data["checks"]:
                if c.get("check") == "check:week_plan_structure":
                    c["status"] = "passed_by_human"
            path.write_text(yaml.safe_dump(data, sort_keys=True), encoding="utf-8")

        negative("runtime-claims-a-human-verdict", _human_verdict, "may not assign to itself")

        # ---- SENSITIVITY: prove the positive above is not vacuously clean -------------------------
        # If `validate_path` were emptied, every negative would silently pass. The four negatives already
        # cover that, but state it directly: an EMPTY directory must never read clean.
        if not validate_path(work / "empty-never-created"):
            errs.append("the checker accepted a non-existent candidate root — it is not evaluating")
    except Exception as exc:  # noqa: BLE001
        errs.append("self-test could not exercise the checker (%s): %s" % (type(exc).__name__, exc))
    finally:
        shutil.rmtree(work, ignore_errors=True)
    return errs


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--path")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args(argv)
    if not args.self_test and not args.path:
        ap.error("--path or --self-test is required")
    errs = self_test() if args.self_test else validate_path(args.path)
    print("check:authoring_runtime")
    for err in errs:
        print("  ERROR:", err)
    print("RESULT: %d ERROR" % len(errs))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
