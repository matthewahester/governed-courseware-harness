#!/usr/bin/env python3
"""Read-only structural validation for template-profile application evidence.

The shared check intentionally validates only the portable envelope.  Each
vertical remains responsible for reconciling a record to its resolver plan,
profile grammar, and actual generated outputs.  This module writes nothing.
"""
from __future__ import annotations

import os
import re
import sys
from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parent.parent
SHA256 = re.compile(r"^[0-9a-f]{64}$")
SEMVER = re.compile(r"^\d+\.\d+\.\d+$")
SURFACES = {"public", "private", "lms"}
PROTECTED_FIELD_SEGMENTS = {
    "authority", "authorization", "boundary", "control", "controls", "correctness",
    "delivery", "lms", "private_content", "privatecontent", "projection",
    "assessment_projection", "assessmentprojection", "release", "security", "source",
    "sources", "access_grant", "accessgrant", "teaching_controls",
}


def _load(record_or_path):
    if isinstance(record_or_path, dict):
        return record_or_path, None
    if isinstance(record_or_path, (str, os.PathLike, Path)):
        path = Path(record_or_path)
        try:
            return yaml.safe_load(path.read_text(encoding="utf-8")), path
        except (OSError, yaml.YAMLError) as exc:
            return None, "cannot load %s: %s" % (path, exc)
    return None, "expected a mapping or YAML path"


def _relative_path(value, label, *, template_path=False):
    if not isinstance(value, str) or not value.strip():
        return "%s must be a non-empty relative path" % label
    normalized = value.replace("\\", "/")
    candidate = Path(normalized)
    if candidate.is_absolute() or re.match(r"^[A-Za-z]:", normalized) or "//" in normalized:
        return "%s must not be absolute" % label
    if any(part in {"", ".", ".."} for part in normalized.split("/")):
        return "%s must not contain empty, '.' or '..' segments" % label
    if template_path and not normalized.startswith("template_profiles/"):
        return "%s must be below template_profiles/" % label
    return None


def _protected(profile_field):
    if not isinstance(profile_field, str) or not profile_field.strip():
        return True
    segments = {segment.casefold().replace("-", "_")
                for segment in re.split(r"[./]", profile_field) if segment}
    return bool(segments & PROTECTED_FIELD_SEGMENTS)


def validate(record_or_path):
    """Return a list of structural errors for a mapping or YAML path."""
    record, source = _load(record_or_path)
    if isinstance(source, str):
        return [source]
    if not isinstance(record, dict):
        return ["profile-application record is not a mapping"]

    errors = []
    if record.get("schema_type") != "template_profile_application":
        errors.append("schema_type must be template_profile_application")
    if not isinstance(record.get("operation"), str) or not record["operation"].strip():
        errors.append("operation must be a non-empty string")
    runbook = record.get("runbook_ref")
    if not isinstance(runbook, str) or not runbook.startswith("runbook:"):
        errors.append("runbook_ref must be a runbook: reference")
    err = _relative_path(record.get("resolved_plan_ref"), "resolved_plan_ref")
    if err:
        errors.append(err)
    profiles = record.get("template_profiles")
    if not isinstance(profiles, list):
        return errors + ["template_profiles must be a list"]

    seen_refs, seen_kinds = set(), set()
    for index, profile in enumerate(profiles):
        label = "template_profiles[%d]" % index
        if not isinstance(profile, dict):
            errors.append("%s must be a mapping" % label)
            continue
        ref = profile.get("ref")
        if not isinstance(ref, str) or not ref.startswith("template_profile:"):
            errors.append("%s.ref must be a template_profile: reference" % label)
        elif ref in seen_refs:
            errors.append("%s.ref duplicates %s" % (label, ref))
        else:
            seen_refs.add(ref)
        version = profile.get("resolved_version")
        if not isinstance(version, str) or not SEMVER.match(version):
            errors.append("%s.resolved_version must be semantic version text" % label)
        err = _relative_path(profile.get("canonical_path"), label + ".canonical_path", template_path=True)
        if err:
            errors.append(err)
        digest = profile.get("profile_sha256")
        if not isinstance(digest, str) or not SHA256.match(digest):
            errors.append("%s.profile_sha256 must be a lowercase SHA-256 digest" % label)
        kind = profile.get("template_kind")
        if not isinstance(kind, str) or not kind:
            errors.append("%s.template_kind must be a non-empty string" % label)
        elif kind in seen_kinds:
            errors.append("%s.template_kind duplicates %s" % (label, kind))
        else:
            seen_kinds.add(kind)
        if profile.get("surface") not in SURFACES:
            errors.append("%s.surface must be one of %s" % (label, sorted(SURFACES)))

        output_paths = profile.get("output_paths")
        if not isinstance(output_paths, list) or not output_paths:
            errors.append("%s.output_paths must be a non-empty list" % label)
            output_set = set()
        else:
            output_set = set()
            for path_index, output_path in enumerate(output_paths):
                err = _relative_path(output_path, "%s.output_paths[%d]" % (label, path_index))
                if err:
                    errors.append(err)
                elif output_path in output_set:
                    errors.append("%s.output_paths duplicates %r" % (label, output_path))
                else:
                    output_set.add(output_path)

        consumed = profile.get("consumed_fields")
        if not isinstance(consumed, list) or not consumed:
            errors.append("%s.consumed_fields must be a non-empty list" % label)
            continue
        seen_fields = set()
        for field_index, field in enumerate(consumed):
            field_label = "%s.consumed_fields[%d]" % (label, field_index)
            if not isinstance(field, dict):
                errors.append("%s must be a mapping" % field_label)
                continue
            profile_field = field.get("profile_field")
            if not isinstance(profile_field, str) or not profile_field.strip():
                errors.append("%s.profile_field must be a non-empty string" % field_label)
            elif profile_field in seen_fields:
                errors.append("%s.profile_field duplicates %r" % (field_label, profile_field))
            else:
                seen_fields.add(profile_field)
                if _protected(profile_field):
                    errors.append("%s.profile_field names protected governance/boundary/source/projection data" % field_label)
            if "value" not in field:
                errors.append("%s.value is required" % field_label)
            field_outputs = field.get("output_paths")
            if not isinstance(field_outputs, list) or not field_outputs:
                errors.append("%s.output_paths must be a non-empty list" % field_label)
                continue
            for output_index, output_path in enumerate(field_outputs):
                err = _relative_path(output_path, "%s.output_paths[%d]" % (field_label, output_index))
                if err:
                    errors.append(err)
                elif output_path not in output_set:
                    errors.append("%s.output_paths[%d] is not declared by the profile" % (field_label, output_index))
    return errors


def self_test():
    """Exercise the portable envelope without reading or writing course material."""
    clean = {
        "schema_type": "template_profile_application",
        "operation": "synthetic_operation",
        "runbook_ref": "runbook:synthetic:profile_test",
        "resolved_plan_ref": "_state/resolution/synthetic/resolved_run_plan.yml",
        "template_profiles": [{
            "ref": "template_profile:synthetic_style",
            "resolved_version": "0.1.0",
            "canonical_path": "template_profiles/synthetic_style.yml",
            "profile_sha256": "0" * 64,
            "template_kind": "synthetic_style",
            "surface": "private",
            "consumed_fields": [{
                "profile_field": "style_params.margin_in",
                "value": 1.0,
                "output_paths": ["_state/synthetic/output.pdf"],
            }],
            "output_paths": ["_state/synthetic/output.pdf"],
        }],
    }
    errors = []
    if validate(clean):
        errors.append("clean in-memory envelope was rejected: %s" % validate(clean))
    blocked = yaml.safe_load(yaml.safe_dump(clean))
    blocked["template_profiles"][0]["consumed_fields"][0]["profile_field"] = "assessment_projection.manifest_path"
    if not validate(blocked):
        errors.append("protected projection field was accepted")
    mismatched = yaml.safe_load(yaml.safe_dump(clean))
    mismatched["template_profiles"][0]["consumed_fields"][0]["output_paths"] = ["outside.pdf"]
    if not validate(mismatched):
        errors.append("unbound consumed-field output path was accepted")
    return errors


def main(argv):
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("record", nargs="?", help="template-profile application YAML record")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args(argv)
    if not args.self_test and not args.record:
        parser.error("record is required unless --self-test is used")
    errors = self_test() if args.self_test else validate(args.record)
    print("check:template_profile_application")
    for error in errors:
        print("  ERROR:", error)
    print("RESULT: %d ERROR" % len(errors))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
