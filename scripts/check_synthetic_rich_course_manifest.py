#!/usr/bin/env python3
"""Validate the bounded wholly-synthetic rich-course fixture manifest.

This is deliberately a fixture grammar, not a general course import format.
It permits only declared synthetic/public source records, inert local SVGs,
fixed public route families, and disabled-code lab descriptors.  It writes
nothing and certifies neither course quality nor accessibility/rights/release.
"""
from __future__ import annotations

import hashlib
import re
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import check_source_authority_map_structure as source_check  # noqa: E402

TOP_FIELDS = {
    "schema_type", "fixture_class", "code_execution", "source_authority_map", "assets", "labs",
    "resources", "routes", "visual_plans", "assessment_outline_categories",
}
ASSET_FIELDS = {"asset_id", "source_id", "source_path", "target_path", "sha256", "media_type", "alt_text"}
LAB_FIELDS = {"lab_id", "slug", "title", "overview", "activities", "source_ids", "asset_ids", "execution"}
RESOURCE_FIELDS = {"resource_id", "title", "description", "source_ids"}
ROUTE_FIELDS = {"route_id", "kind", "path", "source_ids", "asset_ids", "links"}
VISUAL_FIELDS = {"visual_id", "asset_id", "source_ids"}
ROUTE_KINDS = {"home", "syllabus", "schedule", "notes_index", "week_note", "labs_index", "lab",
               "resource_index", "assessment_outline"}
FIXED_ROUTE_PATHS = {
    "home": "index.qmd", "syllabus": "syllabus.qmd", "schedule": "schedule.qmd",
    "notes_index": "notes/index.qmd", "labs_index": "labs/index.qmd",
    "resource_index": "resources.qmd", "assessment_outline": "assessment-outline.qmd",
}
SAFE_PUBLIC = {"public", "public_with_rules", "link_only"}
ID_RX = re.compile(r"^[a-z][a-z0-9_:-]{2,95}$")
SLUG_RX = re.compile(r"^[a-z0-9][a-z0-9-]{0,63}$")
SHA_RX = re.compile(r"^[0-9a-f]{64}$")
UNSAFE_TEXT_RX = re.compile(
    r"(?:\{\{[<%]|</?[A-Za-z][A-Za-z0-9:-]*(?:\s|/?>)|javascript\s*:|https?\s*:|\b(?:answer\s*key|rubric|gradebook|submission\s*url|due\s*date|point\s*value|secure\s*exam)\b)",
    re.I,
)
UNSAFE_SVG_RX = re.compile(
    r"(?:<\s*(?:script|foreignObject|iframe|object|embed|image|use)\b|\bon[a-z]+\s*=|\b(?:href|xlink:href)\s*=\s*['\"]\s*(?:https?:|//|data:|javascript:)|\burl\s*\(|<!DOCTYPE|<\?xml)",
    re.I,
)


def _safe_id(value, label, errors):
    if not isinstance(value, str) or not ID_RX.fullmatch(value):
        errors.append("%s must be a bounded lower-case synthetic id" % label)
        return False
    return True


def _safe_text(value, label, errors):
    if not isinstance(value, str) or not value.strip():
        errors.append("%s must be substantive text" % label)
        return False
    if UNSAFE_TEXT_RX.search(value):
        errors.append("%s carries an unsafe/private/remote/active token" % label)
        return False
    return True


def _safe_path(value, label, errors, *, prefix=None, suffix=None):
    if not isinstance(value, str) or not value or "\\" in value:
        errors.append("%s must be a non-empty slash-separated relative path" % label)
        return False
    path = Path(value)
    if path.is_absolute() or ".." in path.parts or value.startswith("/") or any(part in {"", "."} for part in path.parts):
        errors.append("%s may not be absolute, empty, or traverse" % label)
        return False
    if prefix and not value.startswith(prefix):
        errors.append("%s must stay under %s" % (label, prefix))
        return False
    if suffix and path.suffix.lower() != suffix:
        errors.append("%s must end in %s" % (label, suffix))
        return False
    return True


def _ids(value, label, known, errors, *, nonempty=True):
    if not isinstance(value, list) or (nonempty and not value) or any(not isinstance(item, str) for item in value):
        errors.append("%s must be a %s list of ids" % (label, "non-empty" if nonempty else ""))
        return []
    if len(set(value)) != len(value):
        errors.append("%s has duplicate ids" % label)
    unknown = sorted(set(value) - set(known))
    if unknown:
        errors.append("%s references unknown ids: %s" % (label, ", ".join(unknown)))
    return value


def _asset_file_errors(asset, input_root):
    errors = []
    if input_root is None:
        return errors
    root = Path(input_root)
    raw = root / asset["source_path"]
    try:
        path = raw.resolve(strict=True)
        path.relative_to(root.resolve())
    except (OSError, ValueError, RuntimeError):
        return ["asset %s source_path escapes/misses input_root" % asset.get("asset_id")]
    if path.is_symlink() or not path.is_file():
        return ["asset %s source_path must be an ordinary local file" % asset.get("asset_id")]
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != asset["sha256"]:
        errors.append("asset %s sha256 does not match local source" % asset.get("asset_id"))
    try:
        text = path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        errors.append("asset %s SVG is not UTF-8 text" % asset.get("asset_id"))
        return errors
    if "<svg" not in text.lower() or UNSAFE_SVG_RX.search(text):
        errors.append("asset %s SVG is active, external, or outside the inert SVG grammar" % asset.get("asset_id"))
    return errors


def validate_manifest(manifest, input_root=None):
    errors = []
    if not isinstance(manifest, dict) or set(manifest) != TOP_FIELDS:
        return ["synthetic rich-course manifest must contain exactly %s" % sorted(TOP_FIELDS)]
    if manifest.get("schema_type") != "synthetic_rich_course_manifest":
        errors.append("manifest schema_type must be synthetic_rich_course_manifest")
    if manifest.get("fixture_class") != "wholly_synthetic":
        errors.append("manifest fixture_class must be wholly_synthetic")
    if manifest.get("code_execution") != "disabled":
        errors.append("manifest code_execution must be disabled")

    source_map = manifest.get("source_authority_map")
    if not isinstance(source_map, dict) or source_map.get("schema_type") != "source_authority_map":
        errors.append("manifest source_authority_map must be a source_authority_map record")
        sources = []
    else:
        errors.extend("source_authority_map: %s" % error for error in source_check.validate_map(source_map))
        sources = source_map.get("sources") or []
        if not sources:
            errors.append("rich-course fixture requires at least one declared synthetic source")
    source_ids = []
    for index, source in enumerate(sources):
        if not isinstance(source, dict):
            errors.append("source_authority_map.sources[%d] is not a mapping" % index)
            continue
        sid = source.get("source_id")
        if _safe_id(sid, "source_authority_map.sources[%d].source_id" % index, errors):
            source_ids.append(sid)
        if source.get("public_private_status") not in SAFE_PUBLIC:
            errors.append("source %r is not affirmatively public-safe for the fixture" % sid)
    if len(set(source_ids)) != len(source_ids):
        errors.append("source_authority_map has duplicate source_id values")

    assets = manifest.get("assets")
    if not isinstance(assets, list) or not assets:
        errors.append("manifest assets must be a non-empty list")
        assets = []
    asset_ids, asset_targets = [], []
    for index, asset in enumerate(assets):
        label = "assets[%d]" % index
        if not isinstance(asset, dict) or set(asset) != ASSET_FIELDS:
            errors.append("%s must contain exactly %s" % (label, sorted(ASSET_FIELDS)))
            continue
        if _safe_id(asset.get("asset_id"), label + ".asset_id", errors):
            asset_ids.append(asset["asset_id"])
        _ids([asset.get("source_id")], label + ".source_id", source_ids, errors)
        _safe_path(asset.get("source_path"), label + ".source_path", errors, prefix="assets/", suffix=".svg")
        if _safe_path(asset.get("target_path"), label + ".target_path", errors, prefix="assets/", suffix=".svg"):
            asset_targets.append(asset["target_path"])
        if asset.get("media_type") != "image/svg+xml":
            errors.append("%s.media_type must be image/svg+xml" % label)
        if not isinstance(asset.get("sha256"), str) or not SHA_RX.fullmatch(asset["sha256"]):
            errors.append("%s.sha256 must be a lower-case SHA-256 digest" % label)
        _safe_text(asset.get("alt_text"), label + ".alt_text", errors)
        if input_root is not None and isinstance(asset.get("source_path"), str) and isinstance(asset.get("sha256"), str):
            errors.extend(_asset_file_errors(asset, input_root))
    if len(set(asset_ids)) != len(asset_ids):
        errors.append("manifest assets have duplicate asset_id values")
    if len(set(asset_targets)) != len(asset_targets):
        errors.append("manifest assets have duplicate target_path values")

    labs = manifest.get("labs")
    if not isinstance(labs, list) or not labs:
        errors.append("manifest labs must be a non-empty list")
        labs = []
    lab_ids, lab_slugs = [], []
    for index, lab in enumerate(labs):
        label = "labs[%d]" % index
        if not isinstance(lab, dict) or set(lab) != LAB_FIELDS:
            errors.append("%s must contain exactly %s" % (label, sorted(LAB_FIELDS)))
            continue
        if _safe_id(lab.get("lab_id"), label + ".lab_id", errors):
            lab_ids.append(lab["lab_id"])
        slug = lab.get("slug")
        if not isinstance(slug, str) or not SLUG_RX.fullmatch(slug):
            errors.append("%s.slug must be a bounded route slug" % label)
        else:
            lab_slugs.append(slug)
        _safe_text(lab.get("title"), label + ".title", errors)
        _safe_text(lab.get("overview"), label + ".overview", errors)
        activities = lab.get("activities")
        if not isinstance(activities, list) or not activities:
            errors.append("%s.activities must be a non-empty list" % label)
        else:
            for activity_index, activity in enumerate(activities):
                _safe_text(activity, "%s.activities[%d]" % (label, activity_index), errors)
        _ids(lab.get("source_ids"), label + ".source_ids", source_ids, errors)
        _ids(lab.get("asset_ids"), label + ".asset_ids", asset_ids, errors, nonempty=False)
        if lab.get("execution") != "disabled":
            errors.append("%s.execution must be disabled" % label)
    if len(set(lab_ids)) != len(lab_ids) or len(set(lab_slugs)) != len(lab_slugs):
        errors.append("manifest labs have duplicate ids or slugs")

    resources = manifest.get("resources")
    if not isinstance(resources, list) or not resources:
        errors.append("manifest resources must be a non-empty list")
        resources = []
    resource_ids = []
    for index, resource in enumerate(resources):
        label = "resources[%d]" % index
        if not isinstance(resource, dict) or set(resource) != RESOURCE_FIELDS:
            errors.append("%s must contain exactly %s" % (label, sorted(RESOURCE_FIELDS)))
            continue
        if _safe_id(resource.get("resource_id"), label + ".resource_id", errors):
            resource_ids.append(resource["resource_id"])
        _safe_text(resource.get("title"), label + ".title", errors)
        _safe_text(resource.get("description"), label + ".description", errors)
        _ids(resource.get("source_ids"), label + ".source_ids", source_ids, errors)
    if len(set(resource_ids)) != len(resource_ids):
        errors.append("manifest resources have duplicate resource_id values")

    routes = manifest.get("routes")
    if not isinstance(routes, list) or not routes:
        errors.append("manifest routes must be a non-empty list")
        routes = []
    route_ids, route_paths, route_kinds = [], [], []
    for index, route in enumerate(routes):
        label = "routes[%d]" % index
        if not isinstance(route, dict) or set(route) != ROUTE_FIELDS:
            errors.append("%s must contain exactly %s" % (label, sorted(ROUTE_FIELDS)))
            continue
        if _safe_id(route.get("route_id"), label + ".route_id", errors):
            route_ids.append(route["route_id"])
        kind = route.get("kind")
        if kind not in ROUTE_KINDS:
            errors.append("%s.kind must be one of %s" % (label, sorted(ROUTE_KINDS)))
        else:
            route_kinds.append(kind)
        path = route.get("path")
        if _safe_path(path, label + ".path", errors, suffix=".qmd"):
            route_paths.append(path)
            if kind in FIXED_ROUTE_PATHS and path != FIXED_ROUTE_PATHS[kind]:
                errors.append("%s.path must be the compiler-owned %s route" % (label, FIXED_ROUTE_PATHS[kind]))
            if kind == "week_note" and (not isinstance(path, str) or not path.startswith("notes/")):
                errors.append("%s.path must stay under notes/ for a week_note" % label)
            if kind == "lab" and (not isinstance(path, str) or not path.startswith("labs/")):
                errors.append("%s.path must stay under labs/ for a lab" % label)
        _ids(route.get("source_ids"), label + ".source_ids", source_ids, errors)
        _ids(route.get("asset_ids"), label + ".asset_ids", asset_ids, errors, nonempty=False)
        links = route.get("links")
        if not isinstance(links, list) or any(not isinstance(item, str) for item in links):
            errors.append("%s.links must be a list of symbolic route ids" % label)
    if len(set(route_ids)) != len(route_ids) or len(set(route_paths)) != len(route_paths):
        errors.append("manifest routes have duplicate ids or paths")
    required_paths = {"index.qmd", "resources.qmd", "assessment-outline.qmd"}
    if not required_paths.issubset(set(route_paths)):
        errors.append("manifest routes must declare index.qmd, resources.qmd, and assessment-outline.qmd")
    if route_kinds.count("week_note") < 2 or route_kinds.count("lab") < 1:
        errors.append("manifest routes must include at least two week_note routes and one lab route")
    for index, route in enumerate(routes):
        if isinstance(route, dict) and isinstance(route.get("links"), list):
            _ids(route["links"], "routes[%d].links" % index, route_ids, errors, nonempty=False)

    for lab in labs:
        if isinstance(lab, dict) and isinstance(lab.get("slug"), str) and "labs/%s.qmd" % lab["slug"] not in route_paths:
            errors.append("lab %r has no matching labs/<slug>.qmd route" % lab.get("lab_id"))

    visuals = manifest.get("visual_plans")
    if not isinstance(visuals, list) or not visuals:
        errors.append("manifest visual_plans must be a non-empty list")
        visuals = []
    visual_ids = []
    for index, visual in enumerate(visuals):
        label = "visual_plans[%d]" % index
        if not isinstance(visual, dict) or set(visual) != VISUAL_FIELDS:
            errors.append("%s must contain exactly %s" % (label, sorted(VISUAL_FIELDS)))
            continue
        if _safe_id(visual.get("visual_id"), label + ".visual_id", errors):
            visual_ids.append(visual["visual_id"])
        _ids([visual.get("asset_id")], label + ".asset_id", asset_ids, errors)
        _ids(visual.get("source_ids"), label + ".source_ids", source_ids, errors)
    if len(set(visual_ids)) != len(visual_ids):
        errors.append("manifest visual_plans have duplicate visual_id values")

    categories = manifest.get("assessment_outline_categories")
    if not isinstance(categories, list) or not categories:
        errors.append("manifest assessment_outline_categories must be a non-empty list")
    else:
        for index, category in enumerate(categories):
            _safe_text(category, "assessment_outline_categories[%d]" % index, errors)
    return errors


def _clean_fixture():
    source = {
        "source_id": "source:synthetic_seed", "source_role": "example_ecology", "license_status": "verified synthetic-fixture authorization for bounded test use only; not a rights certification",
        "allowed_operations": ["adapt_with_attribution"], "public_private_status": "public", "source_tier": 1,
        "assessment_use_rule": "public shape only", "unresolved_license_questions": "human rights confirmation remains reserved; no production or release determination",
    }
    return {
        "schema_type": "synthetic_rich_course_manifest", "fixture_class": "wholly_synthetic", "code_execution": "disabled",
        "source_authority_map": {"schema_type": "source_authority_map", "sources": [source]},
        "assets": [{"asset_id": "asset:synthetic_svg", "source_id": "source:synthetic_seed", "source_path": "assets/example.svg",
                    "target_path": "assets/example.svg", "sha256": "0" * 64, "media_type": "image/svg+xml", "alt_text": "Synthetic diagram"}],
        "labs": [{"lab_id": "lab:synthetic", "slug": "synthetic-lab", "title": "Synthetic lab", "overview": "A wholly synthetic lab.",
                  "activities": ["Inspect the supplied synthetic pattern."], "source_ids": ["source:synthetic_seed"],
                  "asset_ids": ["asset:synthetic_svg"], "execution": "disabled"}],
        "resources": [{"resource_id": "resource:synthetic", "title": "Synthetic resource", "description": "A wholly synthetic resource note.",
                       "source_ids": ["source:synthetic_seed"]}],
        "routes": [
            {"route_id": "route:home", "kind": "home", "path": "index.qmd", "source_ids": ["source:synthetic_seed"], "asset_ids": [], "links": []},
            {"route_id": "route:week_one", "kind": "week_note", "path": "notes/week-one.qmd", "source_ids": ["source:synthetic_seed"], "asset_ids": ["asset:synthetic_svg"], "links": ["route:lab"]},
            {"route_id": "route:week_two", "kind": "week_note", "path": "notes/week-two.qmd", "source_ids": ["source:synthetic_seed"], "asset_ids": [], "links": []},
            {"route_id": "route:lab", "kind": "lab", "path": "labs/synthetic-lab.qmd", "source_ids": ["source:synthetic_seed"], "asset_ids": ["asset:synthetic_svg"], "links": []},
            {"route_id": "route:resources", "kind": "resource_index", "path": "resources.qmd", "source_ids": ["source:synthetic_seed"], "asset_ids": [], "links": []},
            {"route_id": "route:outline", "kind": "assessment_outline", "path": "assessment-outline.qmd", "source_ids": ["source:synthetic_seed"], "asset_ids": [], "links": []},
        ],
        "visual_plans": [{"visual_id": "visual:synthetic", "asset_id": "asset:synthetic_svg", "source_ids": ["source:synthetic_seed"]}],
        "assessment_outline_categories": ["checkpoint"],
    }


def self_test():
    errors = []
    clean = _clean_fixture()
    found = validate_manifest(clean)
    if found:
        errors.append("in-memory clean manifest rejected: %s" % "; ".join(found))
    bad = _clean_fixture()
    bad["labs"][0]["execution"] = "enabled"
    if not validate_manifest(bad):
        errors.append("enabled-code lab was not refused")
    bad = _clean_fixture()
    bad["assets"][0]["source_path"] = "../escape.svg"
    if not validate_manifest(bad):
        errors.append("asset traversal was not refused")
    bad = _clean_fixture()
    bad["source_authority_map"]["sources"][0]["public_private_status"] = "private"
    if not validate_manifest(bad):
        errors.append("non-public source was not refused")
    return errors


def _load(path):
    with Path(path).open(encoding="utf-8") as handle:
        return yaml.safe_load(handle)


def main(argv=None):
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--path")
    parser.add_argument("--input-root")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args(argv)
    if not args.self_test and not args.path:
        parser.error("--path or --self-test is required")
    if args.self_test:
        errors = self_test()
    else:
        record = _load(args.path)
        # Convenience for the repository fixture: accept either the manifest
        # record itself or its enclosing bounded Authoring request.
        manifest = record.get("rich_course_manifest") if isinstance(record, dict) and "rich_course_manifest" in record else record
        errors = validate_manifest(manifest, args.input_root)
    print("check:synthetic_rich_course_manifest")
    for error in errors:
        print("  ERROR:", error)
    print("RESULT: %d ERROR" % len(errors))
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
