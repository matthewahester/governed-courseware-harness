#!/usr/bin/env python3
"""Read-only validation of a completed synthetic Assessment private-review render root.

The shared template-profile-application checker owns only portable envelope
shape.  This focused checker additionally reconciles the one resolver-pinned
PDF style to the exact canonical profile, the fixed synthetic body, the
actual PDF, its page evidence, and this vertical's confined artifact set.
It never opens an assessment package or accepts a real-content input.
"""
from __future__ import annotations

import argparse
import hashlib
import os
import shutil
import sys
import tempfile
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))

import _assessment_review_render as runtime  # noqa: E402
import _pdf_render as pdf  # noqa: E402
import check_pdf_pagination as pagination_check  # noqa: E402
import check_run_report_structure as report_check  # noqa: E402
import check_template_profile_application as profile_application_check  # noqa: E402


def _load(path: Path):
    try:
        with path.open(encoding="utf-8") as handle:
            data = yaml.safe_load(handle)
    except (OSError, UnicodeError, yaml.YAMLError):
        return None
    return data if isinstance(data, dict) else None


def _sha256(path: Path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _render_expected_pdf_sha(params):
    """Re-render the fixed body in temporary storage and return its deterministic local PDF hash.

    This is the materialization proof: a changed application record alone is
    insufficient.  The output must be the PDF the pinned style produces over
    the exact canonical synthetic body under the recorded fixed-time recipe.
    """
    if not pdf.TOOLCHAIN_OK:
        raise runtime.AssessmentReviewRenderError("pdflatex and pdftotext are required to revalidate rendered PDF evidence")
    temporary = Path(tempfile.mkdtemp(prefix="v3-ap-review-check-"))
    original_epoch = os.environ.get("SOURCE_DATE_EPOCH")
    try:
        os.environ["SOURCE_DATE_EPOCH"] = "1"
        body, body_sha = pdf.read_body()
        rendered = pdf.render(runtime.build_render_tex(params, body), str(temporary), name="expected")
        actual = pdf.extract_page_evidence(rendered)
        if not isinstance(actual, dict):
            raise runtime.AssessmentReviewRenderError("could not extract page evidence from canonical re-render")
        return _sha256(Path(rendered)), body_sha, actual
    except pdf.RenderError as exc:
        raise runtime.AssessmentReviewRenderError("canonical re-render failed: %s" % exc) from exc
    finally:
        if original_epoch is None:
            os.environ.pop("SOURCE_DATE_EPOCH", None)
        else:
            os.environ["SOURCE_DATE_EPOCH"] = original_epoch
        shutil.rmtree(temporary, ignore_errors=True)


def _fixture_errors(fixture):
    expected_hash = pdf.body_hash()
    expected = {
        "fixture_id": runtime.FIXTURE_ID, "canonical_path": runtime.FIXTURE_REF, "sha256": expected_hash,
        "content_class": runtime.FIXTURE_CLASS, "source_provenance": runtime.FIXTURE_PROVENANCE,
    }
    return [] if fixture == expected else ["receipt synthetic_fixture does not exactly bind the canonical wholly synthetic body"]


def _expected_checks():
    return {
        "check:run_resolution", "check:template_profile_application", "check:pdf_pagination_layout",
        "check:run_report_structure", "check:assessment_private_review_render",
    }


def _check_record_errors(receipt):
    entries = receipt.get("checks")
    if not isinstance(entries, list):
        return ["receipt checks must be a list"]
    actual = set()
    errors = []
    for index, entry in enumerate(entries):
        if not isinstance(entry, dict) or set(entry) != {"check", "errors", "status"}:
            errors.append("receipt checks[%d] must be exactly {check, errors, status}" % index)
            continue
        if entry.get("errors") != [] or entry.get("status") != "passed_automated":
            errors.append("receipt checks[%d] is not a clean automated result" % index)
        actual.add(entry.get("check"))
    if actual != _expected_checks() or len(entries) != len(_expected_checks()):
        errors.append("receipt checks do not exactly record this vertical's required checks")
    return errors


def _plan_errors(plan, control_set):
    errors = []
    if not isinstance(plan, dict):
        return ["resolved_run_plan.yml is not a mapping"]
    runbook = plan.get("runbook")
    if not isinstance(runbook, dict) or runbook.get("ref") != runtime.RUNBOOK:
        errors.append("resolved plan does not bind the synthetic private-review runbook")
    if plan.get("lane") != "assessment_production" or plan.get("authorization") != "produce_private" \
            or plan.get("target_surface") != "private" or plan.get("owner") != "assessment_production":
        errors.append("resolved plan has wrong lane/owner/authorization/target surface")
    profiles = plan.get("template_profiles")
    if not isinstance(profiles, list) or len(profiles) != 1:
        errors.append("resolved plan must bind exactly one template profile")
    elif profiles[0].get("template_kind") != "assessment_pdf_style" or profiles[0].get("surface") != "private":
        errors.append("resolved plan profile must be assessment_pdf_style/private")
    elif profiles[0].get("ref") not in set(plan.get("trace_obligations") or []):
        errors.append("resolved plan omits selected PDF style from trace_obligations")
    if not isinstance(control_set, dict):
        errors.append("selected_control_set.yml is not a mapping")
    elif control_set.get("for_operation") != plan.get("selected_control_set_ref"):
        errors.append("selected control set does not bind the persisted resolved plan selection")
    return errors


def validate_path(root):
    """Return all structural/materialization errors for one completed render root."""
    errors = []
    root = Path(root)
    try:
        if not root.is_dir() or runtime._is_link_like(root):
            return ["render root must be an ordinary directory"]
        if root.parent.name != runtime.RENDER_DIRECTORY or root.name == "":
            errors.append("render root is not under the bounded assessment_private_review/<render-id> layout")
        files = sorted(path.relative_to(root).as_posix() for path in root.rglob("*") if path.is_file())
        if files != sorted(runtime.EXPECTED_ARTIFACTS):
            errors.append("render root has an unexpected or missing artifact set: %s" % files)

        receipt = _load(root / runtime.RECEIPT_NAME)
        plan = _load(root / runtime.PLAN_NAME)
        control_set = _load(root / runtime.CONTROL_SET_NAME)
        application = _load(root / runtime.APPLICATION_NAME)
        layout = _load(root / runtime.LAYOUT_NAME)
        if not receipt:
            return errors + ["runtime receipt is missing or malformed"]
        if not plan or not control_set or not application or not layout:
            return errors + ["one or more resolver/application/layout YAML evidence records are missing or malformed"]

        if receipt.get("schema_type") != runtime.RECEIPT_SCHEMA:
            errors.append("receipt schema_type is wrong")
        if not runtime.SAFE_ID_RX.fullmatch(str(receipt.get("request_id") or "")):
            errors.append("receipt request_id is unsafe")
        if not runtime.SAFE_ID_RX.fullmatch(str(receipt.get("render_id") or "")):
            errors.append("receipt render_id is unsafe")
        expected_render_root = "%s/%s" % (runtime.RENDER_DIRECTORY, receipt.get("render_id"))
        if receipt.get("render_root") != expected_render_root or root.name != receipt.get("render_id"):
            errors.append("receipt render_root/render_id does not match the bounded output location")
        errors.extend(_fixture_errors(receipt.get("synthetic_fixture")))
        if receipt.get("body_sha256") != pdf.body_hash():
            errors.append("receipt body_sha256 does not match the canonical synthetic body")
        if receipt.get("resolved_runbook") != runtime.RUNBOOK:
            errors.append("receipt resolved_runbook is wrong")
        for field, expected in (("selected_control_set_ref", runtime.CONTROL_SET_NAME),
                                ("resolved_run_plan_ref", runtime.PLAN_NAME),
                                ("template_profile_application_ref", runtime.APPLICATION_NAME),
                                ("layout_evidence_ref", runtime.LAYOUT_NAME), ("pdf_ref", runtime.PDF_NAME)):
            if receipt.get(field) != expected:
                errors.append("receipt %s is not the bounded expected artifact ref" % field)
        errors.extend(_check_record_errors(receipt))

        errors.extend(_plan_errors(plan, control_set))
        binding = None
        profiles = plan.get("template_profiles") if isinstance(plan, dict) else None
        if isinstance(profiles, list) and len(profiles) == 1:
            try:
                binding = runtime.load_pinned_style(profiles[0])
            except runtime.AssessmentReviewRenderError as exc:
                errors.append("resolved style pin is invalid: %s" % exc)

        shared_application_errors = profile_application_check.validate(application)
        errors.extend("profile application: %s" % error for error in shared_application_errors)
        if binding is not None:
            try:
                expected_application = runtime.profile_application_record(plan, binding)
                if application != expected_application:
                    errors.append("profile application does not exactly describe the resolved pinned style's consumed fields/output")
            except runtime.AssessmentReviewRenderError as exc:
                errors.append("cannot reconstruct expected profile application: %s" % exc)

        pdf_path = root / runtime.PDF_NAME
        actual_pdf_sha = _sha256(pdf_path) if pdf_path.is_file() else None
        if receipt.get("pdf_sha256") != actual_pdf_sha:
            errors.append("receipt pdf_sha256 does not match the actual PDF")
        if not isinstance(layout, dict) or layout.get("schema_type") != "pdf_layout_evidence":
            errors.append("layout evidence schema_type is wrong")
        else:
            if binding is not None and layout.get("style_ref") != binding["pin"]["ref"]:
                errors.append("layout evidence style_ref does not match the resolved pinned profile")
            for field, expected in (("private_review", True), ("body_hash", pdf.body_hash()),
                                    ("pdf_ref", runtime.PDF_NAME), ("pdf_sha256", actual_pdf_sha),
                                    ("profile_application_ref", runtime.APPLICATION_NAME)):
                if layout.get(field) != expected:
                    errors.append("layout evidence %s does not bind the actual bounded artifact" % field)
            errors.extend("layout evidence: %s" % error for error in pagination_check.validate(layout, private_review=True))
            actual_evidence = pdf.extract_page_evidence(str(pdf_path)) if pdf_path.is_file() else None
            if not isinstance(actual_evidence, dict):
                errors.append("actual PDF cannot be read into page-level evidence")
            elif layout.get("n_pages") != actual_evidence.get("n_pages") or layout.get("sentinels") != actual_evidence.get("sentinels"):
                errors.append("persisted layout evidence does not match page evidence extracted from the actual PDF")

        if binding is not None and actual_pdf_sha:
            try:
                expected_pdf_sha, expected_body_sha, expected_evidence = _render_expected_pdf_sha(binding["params"])
                if expected_body_sha != pdf.body_hash():
                    errors.append("canonical re-render body hash drifted")
                if expected_pdf_sha != actual_pdf_sha:
                    errors.append("actual PDF hash does not reproduce from the resolver-pinned profile and fixed synthetic body")
                if isinstance(layout, dict) and (layout.get("n_pages") != expected_evidence.get("n_pages")
                                                 or layout.get("sentinels") != expected_evidence.get("sentinels")):
                    errors.append("layout evidence does not reproduce from the resolver-pinned profile and fixed synthetic body")
            except runtime.AssessmentReviewRenderError as exc:
                errors.append("cannot reproduce expected synthetic PDF: %s" % exc)

        expected_digest = runtime._artifact_digest(root, runtime.PRE_RECEIPT_ARTIFACTS)
        if receipt.get("artifact_set_digest") != expected_digest:
            errors.append("receipt artifact_set_digest does not match its complete pre-receipt artifact set")
        toolchain = receipt.get("toolchain")
        if not isinstance(toolchain, dict) or toolchain.get("renderer") != "pdflatex_no_shell_escape_plus_pdftotext" \
                or toolchain.get("source_date_epoch") != "1":
            errors.append("receipt toolchain record is missing the bounded fixed-time no-shell-escape recipe")
        else:
            for field in ("pdflatex", "pdftotext", "pdflatex_sha256", "pdftotext_sha256"):
                if not str(toolchain.get(field) or "").strip():
                    errors.append("receipt toolchain is missing %s" % field)
            for field in ("pdflatex_sha256", "pdftotext_sha256"):
                if not runtime.SHA256_RX.fullmatch(str(toolchain.get(field) or "")):
                    errors.append("receipt toolchain %s is not a SHA-256 digest" % field)
        deferred = receipt.get("deferred_verticals")
        expected_deferred = ["real assessment content rendering", "verification/keying", "secure variants",
                             "student-final", "instructor companion", "delivery", "LMS", "release"]
        if deferred != expected_deferred:
            errors.append("receipt does not explicitly preserve the required deferred delivery/LMS/release boundary")
        if not isinstance(receipt.get("limitations"), list) or not receipt["limitations"]:
            errors.append("receipt limitations must be a non-empty list")
        report_path = root / runtime.REPORT_NAME
        if report_path.is_file():
            errors.extend("run report: %s" % error for error in report_check.validate(report_path))
    except Exception as exc:  # A malformed completed artifact must fail closed, never crash the caller.
        errors.append("checker could not complete bounded validation: %s" % exc)
    return errors


def self_test():
    """Exercise the most important fail-closed envelope paths without writing a render root."""
    malformed = {
        "schema_type": "template_profile_application", "operation": runtime.OPERATION,
        "runbook_ref": runtime.RUNBOOK, "resolved_plan_ref": "../escape.yml", "template_profiles": [],
    }
    errors = profile_application_check.validate(malformed)
    if not errors:
        return ["shared profile-application checker accepted a traversal record in private-review self-test"]
    return []


def main(argv=None):
    parser = argparse.ArgumentParser(description="Validate a synthetic Assessment private-review render root.")
    parser.add_argument("--path", help="completed assessment_private_review/<render-id> directory")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args(argv)
    if bool(args.path) == bool(args.self_test):
        parser.error("provide exactly one of --path or --self-test")
    errors = self_test() if args.self_test else validate_path(args.path)
    print("check:assessment_private_review_render")
    for error in errors:
        print("  ERROR:", error)
    print("RESULT: %d ERROR" % len(errors))
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
