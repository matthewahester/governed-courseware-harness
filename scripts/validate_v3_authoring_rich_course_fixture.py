#!/usr/bin/env python3
"""Focused validation of the wholly synthetic rich-course Authoring fixture.

It opens only examples/authoring_rich_course_fixture and temporary directories.
It never reads a real course, Assessment Production material, Instructor Guide
inputs, Math Stats, an LMS, or a release target.
"""
from __future__ import annotations

import copy
import functools
import hashlib
import shutil
import tempfile
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
FIXTURE_ROOT = ROOT / "examples" / "authoring_rich_course_fixture"

import _authoring_runtime as runtime  # noqa: E402
import _validator_runtime as rt  # noqa: E402  (the shared validator scaffolding)
import check_authoring_runtime as runtime_check  # noqa: E402
import check_synthetic_rich_course_manifest as manifest_check  # noqa: E402


def _load(path):
    with Path(path).open(encoding="utf-8") as handle:
        return yaml.safe_load(handle)


_write = functools.partial(rt.write_yaml, allow_unicode=True)


def _expect_refusal(errors, label, callback, contains=None):
    try:
        callback()
    except runtime.AuthoringRuntimeError as exc:
        if contains and contains not in str(exc):
            errors.append("%s refused with an unexpected reason: %s" % (label, exc))
    except Exception as exc:  # noqa: BLE001
        errors.append("%s raised an unexpected exception: %r" % (label, exc))
    else:
        errors.append("%s was not refused" % label)


def _alternative_binding(errors, work, *, kind, record):
    """Load one temporary canonical-style profile without altering the repo."""
    name = "synthetic-%s.yml" % kind
    sandbox = Path(tempfile.mkdtemp(prefix="rich-profile-sandbox-", dir=str(work)))
    _write(record, sandbox / "template_profiles" / name)
    pin = {
        "ref": record["id"], "resolved_version": record["version"],
        "canonical_path": "template_profiles/%s" % name, "template_kind": kind, "surface": "public",
    }
    old_root = runtime.ROOT
    try:
        runtime.ROOT = sandbox
        return runtime._load_pinned_template_profile("synthetic_profile_test", pin, kind)
    except Exception as exc:  # noqa: BLE001
        errors.append("temporary %s profile could not be bound: %s" % (kind, exc))
        return None
    finally:
        runtime.ROOT = old_root


def _exercise_profile_sensitivity(errors, request, work):
    common = {
        "kind": "template_profile", "version": "0.1.0", "surface": "public", "lifecycle": "active",
        "overrides_controls": False, "does_not_override": ["boundary", "release", "correctness", "source", "security"],
    }
    site = _alternative_binding(errors, work, kind="site_layout", record={
        **common, "id": "template_profile:synthetic_rich_site_alternate", "template_kind": "site_layout",
        "title": "Synthetic alternate rich site chrome",
        "site_chrome": {
            "navbar": {"background": "light", "pinned": False, "sections": ["Home", "Notes", "Labs", "Resources"]},
            "sidebar": {"style": "docked", "sections": ["Notes", "Labs"]}, "theme": "journal",
            "footer_note": "synthetic local draft course; the LMS remains authoritative for graded work",
            "math_rendering": "mathml_live_text",
        },
    })
    assessment = _alternative_binding(errors, work, kind="assessment_layout", record={
        **common, "id": "template_profile:synthetic_rich_assessment_alternate", "template_kind": "assessment_layout",
        "title": "Synthetic alternate public assessment layout", "cadence": "one synthetic checkpoint per week",
        "assessment_components": [{"kind": "checkpoint", "cadence": "weekly", "stakes": "low", "weight_bucket": "small"}],
    })
    page = _alternative_binding(errors, work, kind="page_anatomy", record={
        **common, "id": "template_profile:synthetic_rich_page_alternate", "template_kind": "page_anatomy",
        "title": "Synthetic alternate rich page anatomy", "title_level": 1,
        "required_sections": [
            {"name": "Orientation", "level": 2}, {"name": "Guided Example", "level": 2},
            {"name": "Lab route", "level": 2}, {"name": "Practice", "level": 2},
            {"name": "Forward bridge", "level": 2},
        ],
    })
    if not all((site, assessment, page)):
        return
    try:
        config, _shell, _nav, _syllabus, _manifest = runtime._shell_records(request, work / "profile-shape", site)
        if config["format"]["html"]["theme"] != "journal" or config["website"]["navbar"]["pinned"] is not False:
            errors.append("alternate selected site_layout did not materially change generated chrome")
        outline = runtime._outline_record(request, assessment)
        if outline["assessment_layout_shape"]["cadence"] != "one synthetic checkpoint per week":
            errors.append("alternate selected assessment_layout did not materially change the public outline shape")
        _slug, week, _week_plan, visual_plan, page_record = runtime._week_records(request, 0, page, site)
        text = runtime._page_text(week, page_record, visual_plan, page)
        headings = ["## %s" % section["name"] for section in page["compiled"]["required_sections"]]
        if page_record.get("sections") != page["compiled"]["required_sections"] or any(heading not in text for heading in headings):
            errors.append("alternate selected page_anatomy did not materially change rich page headings")
    except Exception as exc:  # noqa: BLE001
        errors.append("alternate rich profile materialization failed: %s" % exc)


def _manifest_negatives(errors, request, input_root, work):
    manifest = request["rich_course_manifest"]
    bad = copy.deepcopy(manifest)
    bad["labs"][0]["execution"] = "enabled"
    if not manifest_check.validate_manifest(bad, input_root=input_root):
        errors.append("enabled-code lab manifest was not refused")
    bad = copy.deepcopy(manifest)
    bad["source_authority_map"]["sources"][0]["public_private_status"] = "private"
    if not manifest_check.validate_manifest(bad, input_root=input_root):
        errors.append("private source linkage was not refused")
    bad = copy.deepcopy(manifest)
    bad["routes"][0]["path"] = "_state/escaped.qmd"
    if not manifest_check.validate_manifest(bad, input_root=input_root):
        errors.append("private route boundary was not refused")
    active_root = work / "active-svg-input"
    shutil.copytree(input_root, active_root)
    active_svg = active_root / "assets" / "relationship-map.svg"
    active_svg.write_text('<svg xmlns="http://www.w3.org/2000/svg"><script>synthetic</script></svg>', encoding="utf-8")
    bad = copy.deepcopy(manifest)
    bad["assets"][0]["sha256"] = hashlib.sha256(active_svg.read_bytes()).hexdigest()
    active_errors = manifest_check.validate_manifest(bad, input_root=active_root)
    if not any("active" in error or "outside the inert SVG grammar" in error for error in active_errors):
        errors.append("active SVG was not specifically refused")


def main():
    errors = []
    # Keep disposable course/output trees outside the synced repository. The
    # runtime still resolves its canonical records from ROOT, while this avoids
    # a transient Windows/OneDrive lock during the staged atomic promotion.
    work = Path(tempfile.mkdtemp(prefix="validate-authoring-rich-course-"))
    try:
        input_root = work / "input"
        shutil.copytree(FIXTURE_ROOT, input_root)
        request = _load(input_root / "request.rich.yml")
        manifest_errors = manifest_check.validate_manifest(request.get("rich_course_manifest"), input_root=input_root)
        errors.extend("fixture manifest: %s" % error for error in manifest_errors)
        _exercise_profile_sensitivity(errors, request, work)
        _manifest_negatives(errors, request, input_root, work)

        target = work / "draft-target"
        target.mkdir()
        try:
            result = runtime.execute("request.rich.yml", input_root, target)
        except Exception as exc:  # noqa: BLE001
            errors.append("positive rich Authoring execution failed: %s" % exc)
            result = None
        if result:
            course = Path(result["course_root"])
            manifest = request["rich_course_manifest"]
            route_paths = [item["path"] for item in manifest["routes"]]
            for rel in route_paths:
                if not (course / rel).is_file():
                    errors.append("rich fixture omitted declared route %s" % rel)
            for asset in manifest["assets"]:
                if not (course / asset["target_path"]).is_file():
                    errors.append("rich fixture omitted declared local asset %s" % asset["target_path"])
            if len(list((course / "notes").glob("*.qmd"))) < 4 or len(list((course / "labs").glob("*.qmd"))) < 3:
                errors.append("rich fixture did not materialize multi-week notes and multiple lab routes")
            applications = {
                operation: _load(course / "_state" / "authoring" / "profile_applications" / (operation + ".yml"))
                for operation in ("author_course_shell", "author_public_assessment_outline", "author_week_slice")
            }
            expected_profiles = {
                "author_course_shell": "template_profile:site_layout_quarto_public_course",
                "author_public_assessment_outline": "template_profile:assessment_layout_continuous_practice_exams",
                "author_week_slice": "template_profile:page_anatomy_rich_course_notes_labs",
            }
            for operation, expected_ref in expected_profiles.items():
                profiles = applications[operation].get("template_profiles") or []
                if len(profiles) != 1 or profiles[0].get("ref") != expected_ref or not profiles[0].get("consumed_fields"):
                    errors.append("%s does not persist the expected materially consumed profile evidence" % operation)
            rich_heading = "## Resources and source note"
            if rich_heading not in (course / "notes" / "week-01-framing-an-interpretation.qmd").read_text(encoding="utf-8"):
                errors.append("canonical rich page anatomy was not materialized on a note page")
            errors.extend("generated rich fixture: %s" % error for error in runtime_check.validate_path(course))

            try:
                evidence_one = runtime.render_local(course, course / "_site", "disabled")
                evidence_two = runtime.render_local(course, course / "_site", "disabled")
                if evidence_one.get("source_digest") != evidence_two.get("source_digest") \
                        or evidence_one.get("output_digest") != evidence_two.get("output_digest"):
                    errors.append("repeated disabled-code rich render was not deterministic")
                for asset in manifest["assets"]:
                    if not (course / "_site" / asset["target_path"]).is_file():
                        errors.append("local Quarto render did not retain manifest-listed asset %s" % asset["target_path"])
            except Exception as exc:  # noqa: BLE001
                errors.append("disabled-code rich local render failed: %s" % exc)
            errors.extend("rendered rich fixture: %s" % error for error in runtime_check.validate_path(course))
            _expect_refusal(errors, "enabled code execution", lambda: runtime.render_local(course, course / "_site", "enabled"), "deferred")
    finally:
        shutil.rmtree(work, ignore_errors=True)
    print("=== v3 representative synthetic rich-course fixture validation ===")
    for error in errors:
        print("  ERROR:", error)
    print("RESULT: %d ERROR" % len(errors))
    print("VERDICT: %s" % ("OK (structural parity evidence only; not course/release certification)" if not errors else "FAILED"))
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
