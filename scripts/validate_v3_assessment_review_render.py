#!/usr/bin/env python3
"""Synthetic end-to-end validation for the bounded Assessment private-review render vertical.

All inputs are the repository's fixed wholly synthetic, key-free fixture.  The
validator never opens real/private assessment material and creates temporary
state only under _state/.
"""
from __future__ import annotations

import copy
import functools
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import _scratch as scratch  # noqa: E402
import _validator_runtime as rt  # noqa: E402  (the shared validator scaffolding)

import _assessment_review_render as runtime  # noqa: E402
import _pdf_render as pdf  # noqa: E402
import check_assessment_private_review_render as focused_check  # noqa: E402


FIXTURES = ROOT / "examples" / "assessment_review_render_fixtures"
STYLE_CASES = (
    ("department", "template_profile:assessment_pdf_style_department_standard"),
    ("compact", "template_profile:assessment_pdf_style_compact_exam"),
    # Keep staged synthetic paths short on Windows; the resolver pin below remains the full canonical profile ID.
    ("guided", "template_profile:assessment_pdf_style_guided_worksheet_lab"),
    ("analytic", "template_profile:assessment_pdf_style_analytic_brief"),
)


def _load(path):
    with Path(path).open(encoding="utf-8") as handle:
        return yaml.safe_load(handle)


_write = functools.partial(rt.write_yaml, allow_unicode=True)


def _expect_refusal(errors, label, fn, contains=None):
    try:
        fn()
    except runtime.AssessmentReviewRenderError as exc:
        if contains and contains not in str(exc):
            errors.append("%s refused with unexpected message: %s" % (label, exc))
    except Exception as exc:  # noqa: BLE001
        errors.append("%s raised unexpected exception %r" % (label, exc))
    else:
        errors.append("%s was not refused" % label)


def _run_cli(arguments):
    return subprocess.run(
        [sys.executable, str(HERE / "assessment_production_cli.py"), *map(str, arguments)], cwd=str(ROOT),
        text=True, encoding="utf-8", errors="replace", stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False,
    )


def _run_cli_env(arguments, **env):
    """The CLI as a subprocess with extra environment values (CURR-HARNESS-V1-AUDIT-FIX-001)."""
    import os
    return subprocess.run(
        [sys.executable, str(HERE / "assessment_production_cli.py"), *map(str, arguments)], cwd=str(ROOT),
        text=True, encoding="utf-8", errors="replace", stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False,
        env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1", **env),
    )


# a pdftotext location that names nothing, so _pdf_programs refuses it without running anything
_BOGUS_PDFTOTEXT = str(Path(tempfile.gettempdir()) / "no-such-folder-ap-review" / "pdftotext.exe")


def _audit_fix_cases(errors, work, input_root):
    """CURR-HARNESS-V1-AUDIT-FIX-001 W1-8: a misnamed pdftotext and a missing scratch root are
    REFUSALS of this command, never raw tracebacks, and the command line answers --help even
    when CURRICULUM_AGENT_V3_PDFTOTEXT names nothing (the PDF probe is lazy since that mission)."""
    import _pdf_programs as pdf_programs
    # 1. PdfProgramError from the toolchain record becomes the typed refusal, worded once
    real_find = runtime.pdf_programs.find

    def misnamed(program):
        raise pdf_programs.PdfProgramError(
            "REFUSED: CURRICULUM_AGENT_V3_PDFTOTEXT is set to %r, which names no %s that runs: injected"
            % (_BOGUS_PDFTOTEXT, program))
    runtime.pdf_programs.find = misnamed
    try:
        _expect_refusal(errors, "AF1 misnamed pdftotext refuses as the typed error", runtime._toolchain_record,
                        "names no pdftotext that runs")
        try:
            runtime._toolchain_record()
        except runtime.AssessmentReviewRenderError as exc:
            if str(exc).startswith("REFUSED"):
                errors.append("AF1 the translated refusal repeats its REFUSED prefix: %s" % exc)
        except Exception:  # noqa: BLE001 - reported by the case above
            pass
    finally:
        runtime.pdf_programs.find = real_find
    # 2. ScratchError from the working-folder allocation becomes the typed refusal, and the staged
    #    output is withdrawn exactly as for any other refusal
    scratch_target = work / "private-no-scratch"
    scratch_target.mkdir()
    real_new = runtime.scratch.new_scratch_dir

    def no_scratch(prefix):
        raise scratch.ScratchError("injected: no usable scratch root for %s" % prefix)
    runtime.scratch.new_scratch_dir = no_scratch
    try:
        _expect_refusal(errors, "AF2 missing scratch root refuses as the typed error",
                        lambda: runtime.execute("request.clean.yml", input_root, scratch_target),
                        "no working folder could be made")
    finally:
        runtime.scratch.new_scratch_dir = real_new
    if any(scratch_target.iterdir()):
        errors.append("AF2 a refused render left %s behind" % sorted(p.name for p in scratch_target.iterdir()))
    # 3. the command line, with CURRICULUM_AGENT_V3_PDFTOTEXT naming nothing: --help answers, and
    #    the render refuses in its own words (exit 2), with no traceback on either stream
    helped = _run_cli_env(["--help"], CURRICULUM_AGENT_V3_PDFTOTEXT=_BOGUS_PDFTOTEXT)
    if helped.returncode != 0 or "usage" not in helped.stdout.lower() or "Traceback" in helped.stderr:
        errors.append("AF3 --help with a misnamed pdftotext did not answer: exit=%s stderr=%r"
                      % (helped.returncode, helped.stderr[-300:]))
    if shutil.which("pdflatex") is None:
        errors.append("AF3 pdflatex is not on PATH, so the --help case did not run under its stated condition")
    cli_target = work / "private-cli-misnamed"
    cli_target.mkdir()
    refused = _run_cli_env(["render-synthetic-private-review", "--request", "request.clean.yml",
                            "--input-root", input_root, "--target-root", cli_target, "--json"],
                           CURRICULUM_AGENT_V3_PDFTOTEXT=_BOGUS_PDFTOTEXT)
    try:
        answer = json.loads(refused.stdout)
    except ValueError:
        answer = None
    if refused.returncode != 2 or not isinstance(answer, dict) or answer.get("refused") is not True \
            or "Traceback" in refused.stdout + refused.stderr or any(cli_target.iterdir()):
        errors.append("AF4 the render with a misnamed pdftotext did not refuse cleanly: exit=%s stdout=%r stderr=%r"
                      % (refused.returncode, refused.stdout[-300:], refused.stderr[-300:]))


def _render_root(target, render_id):
    return Path(target) / runtime.RENDER_DIRECTORY / render_id


def _request_with(input_root, name, mutate):
    request = copy.deepcopy(_load(input_root / "request.clean.yml"))
    mutate(request)
    path = input_root / name
    _write(request, path)
    return path.name, request


def _assert_style_binding(errors, label, result, render_root, expected_profile):
    """Return consumed evidence after proving one resolver-selected style was materialized.

    This deliberately reads only the synthetic render's emitted evidence and
    canonical public-in-repository style record.  It does not accept a style
    path or body from the caller.
    """
    application = _load(render_root / runtime.APPLICATION_NAME)
    plan = _load(render_root / runtime.PLAN_NAME)
    layout = _load(render_root / runtime.LAYOUT_NAME)
    if result.get("profile") != expected_profile:
        errors.append("%s-style request did not bind %s" % (label, expected_profile))
    try:
        pin = plan["template_profiles"][0]
        entry = application["template_profiles"][0]
        binding = runtime.load_pinned_style(pin)
        expected_fields = {
            "style_params.%s" % key: binding["params"][key]
            for key in runtime.CONSUMED_STYLE_PARAM_KEYS
        }
        actual_fields = {
            field["profile_field"]: field["value"]
            for field in entry["consumed_fields"]
        }
    except (KeyError, TypeError, runtime.AssessmentReviewRenderError) as exc:
        errors.append("%s-style application evidence is malformed: %s" % (label, exc))
        return application, ()
    if pin.get("ref") != expected_profile or entry.get("ref") != expected_profile:
        errors.append("%s-style resolver pin/application evidence does not name the selected profile" % label)
    if actual_fields != expected_fields:
        errors.append("%s-style application evidence does not exactly record consumed style values" % label)
    if isinstance(layout, dict) and layout.get("style_ref") != expected_profile:
        errors.append("%s-style layout evidence does not name the selected profile" % label)
    if not isinstance(layout, dict):
        errors.append("%s-style layout evidence is malformed" % label)
    return application, tuple(sorted(actual_fields.items()))


def main():
    errors = []
    if not pdf.TOOLCHAIN_OK:
        print("RESULT: 1 ERROR")
        print("  ERROR: this bounded local-PDF runtime validator requires pdflatex and pdftotext on PATH")
        return 1
    # UNSYNCED SCRATCH. This work root used to be `tempfile.mkdtemp(dir=ROOT/"_state")`, i.e. inside
    # the Google Drive-synced repository. The bounded runtime stages a candidate beside its target and
    # finishes with an atomic `os.replace`, which raced Drive sync and raised WinError 32 in roughly one
    # run in six. Allocating the root off the mirror fixes it once, for every consumer, with no
    # validator-specific retry (scripts/_scratch.py).
    work = scratch.new_scratch_dir("validate-ap-review-render-")
    try:
        input_root = work / "input"
        shutil.copytree(FIXTURES, input_root)
        style_targets = {label: work / ("private-" + label) for label, _ in STYLE_CASES}
        target_a, target_repeat = style_targets["department"], work / "private-repeat"
        for target in (*style_targets.values(), target_repeat):
            target.mkdir()

        # Command surface: a dry run resolves/pins but writes nothing.
        cli_dry = _run_cli([
            "render-synthetic-private-review", "--request", "request.clean.yml", "--input-root", input_root,
            "--target-root", target_a, "--dry-run", "--json",
        ])
        if cli_dry.returncode != 0:
            errors.append("review-render CLI dry run failed: stdout=%r stderr=%r" % (cli_dry.stdout, cli_dry.stderr))
        else:
            try:
                dry = json.loads(cli_dry.stdout)
            except json.JSONDecodeError as exc:
                errors.append("review-render CLI dry run did not emit JSON: %s" % exc)
                dry = None
            if isinstance(dry, dict):
                expected = _render_root(target_a, "synthetic-review-render-001").resolve()
                if dry.get("dry_run") is not True or Path(str(dry.get("render_root") or "")).resolve() != expected:
                    errors.append("review-render CLI dry run did not report the bounded expected output")
            if any(target_a.iterdir()):
                errors.append("review-render CLI dry run wrote output")

        first = runtime.execute("request.clean.yml", input_root, target_a)
        first_root = _render_root(target_a, "synthetic-review-render-001")
        errors.extend("first render checker: %s" % error for error in focused_check.validate_path(first_root))
        first_application, first_consumed = _assert_style_binding(
            errors, "department", first, first_root, dict(STYLE_CASES)["department"]
        )

        # Reproducibility: same canonical body + same selected pin + fixed-time recipe => same local PDF hash.
        repeat_name, _ = _request_with(
            input_root, "request.repeat.clean.yml",
            lambda request: request["output"].update({"render_id": "synthetic-review-render-repeat"}),
        )
        repeat = runtime.execute(repeat_name, input_root, target_repeat)
        repeat_root = _render_root(target_repeat, "synthetic-review-render-repeat")
        errors.extend("repeat render checker: %s" % error for error in focused_check.validate_path(repeat_root))
        if first.get("pdf_sha256") != repeat.get("pdf_sha256"):
            errors.append("identical fixed-fixture/profile renders did not produce the same PDF hash")

        # Every retained private style is selected through the resolver over the exact same fixed synthetic body.
        # Different pins must materially change both the persisted application evidence and the rendered PDF.
        style_results = {"department": (first, first_application, first_consumed)}
        for label, profile_ref in STYLE_CASES[1:]:
            render_id = "synthetic-review-render-" + label
            request_name, _ = _request_with(
                input_root, "request.%s.clean.yml" % label,
                lambda request, render_id=render_id, profile_ref=profile_ref: (
                    request["output"].update({"render_id": render_id}),
                    request["resolution"]["template_profile_selection"].__setitem__(0, {
                        "template_profile": profile_ref,
                        "expected_kind": "assessment_pdf_style",
                        "expected_surface": "private",
                    }),
                ),
            )
            rendered = runtime.execute(request_name, input_root, style_targets[label])
            rendered_root = _render_root(style_targets[label], render_id)
            errors.extend("%s render checker: %s" % (label, error)
                          for error in focused_check.validate_path(rendered_root))
            application, consumed = _assert_style_binding(errors, label, rendered, rendered_root, profile_ref)
            style_results[label] = (rendered, application, consumed)

        profile_hashes = {result.get("pdf_sha256") for result, _, _ in style_results.values()}
        consumed_shapes = {consumed for _, _, consumed in style_results.values()}
        if len(profile_hashes) != len(STYLE_CASES):
            errors.append("switching retained PDF styles did not produce four distinct synthetic rendered PDF hashes")
        if len(consumed_shapes) != len(STYLE_CASES):
            errors.append("switching retained PDF styles did not produce four distinct consumed-style evidence shapes")

        # ``code_block`` is deliberately not a false application claim: the fixed fixture's verbatim environment
        # supports only its existing ``framed`` form.  A future grammar value is refused rather than silently
        # accepted as a user-selectable style option that leaves output unchanged.
        claimed_fields = {field.get("profile_field") for field in first_application["template_profiles"][0]["consumed_fields"]}
        if "style_params.code_block" in claimed_fields:
            errors.append("profile application falsely claims the fixed-fixture code_block field was consumed")
        pinned_style = _load(first_root / runtime.PLAN_NAME)["template_profiles"][0]
        binding = runtime.load_pinned_style(pinned_style)
        unsupported_params = dict(binding["params"])
        unsupported_params["code_block"] = "plain"
        if not any("code_block" in error for error in runtime._style_param_errors(unsupported_params)):
            errors.append("unsupported non-framed code_block grammar was not refused")

        # The executor itself rejects a second write to the same bounded root.
        _expect_refusal(errors, "existing output overwrite", lambda: runtime.execute("request.clean.yml", input_root, target_a),
                        "refusing to overwrite")

        # Resolver and synthetic-input boundaries.
        missing_name, _ = _request_with(input_root, "request.missing_style.bad.yml",
                                        lambda request: request["resolution"].update({"template_profile_selection": []}))
        missing_target = work / "missing-target"; missing_target.mkdir()
        _expect_refusal(errors, "missing required profile", lambda: runtime.execute(missing_name, input_root, missing_target),
                        "runbook-required template profile")
        wrong_surface_name, _ = _request_with(
            input_root, "request.wrong_surface.bad.yml",
            lambda request: request["resolution"]["template_profile_selection"].__setitem__(0, {
                "template_profile": "template_profile:assessment_pdf_style_department_standard",
                "expected_kind": "assessment_pdf_style", "expected_surface": "public",
            }),
        )
        wrong_surface_target = work / "wrong-surface-target"; wrong_surface_target.mkdir()
        _expect_refusal(errors, "wrong style surface", lambda: runtime.execute(wrong_surface_name, input_root, wrong_surface_target),
                        "template surface mismatch")
        # A proposed template can be resolver-pinned as a record, but this render vertical deliberately admits
        # only an ACTIVE PDF style. Exercise that vertical-specific lifecycle gate in an isolated temp root.
        proposed_root = work / "proposed-style-root"
        proposed_profile = {
            "id": "template_profile:synthetic_proposed_pdf_style", "kind": "template_profile",
            "template_kind": "assessment_pdf_style", "version": "0.1.0", "surface": "private",
            "lifecycle": "proposed", "overrides_controls": False,
            "does_not_override": ["boundary", "release", "correctness", "source", "security"],
            "style_params": {
                "fontsize_pt": 11, "margin_in": 1.0, "line_spacing": 1.1, "header_label": "Synthetic",
                "footer_shows_page": True, "draft_marking": "PRIVATE REVIEW DRAFT",
                "response_area_height_cm": 4, "code_block": "framed",
            },
        }
        _write(proposed_profile, proposed_root / "template_profiles" / "proposed.yml")
        old_runtime_root = runtime.ROOT
        try:
            runtime.ROOT = proposed_root
            _expect_refusal(errors, "proposed style lifecycle", lambda: runtime.load_pinned_style({
                "ref": proposed_profile["id"], "resolved_version": "0.1.0",
                "canonical_path": "template_profiles/proposed.yml", "template_kind": "assessment_pdf_style",
                "surface": "private",
            }), "must be active")
        finally:
            runtime.ROOT = old_runtime_root
        body_name, _ = _request_with(
            input_root, "request.external_body.bad.yml",
            lambda request: request["synthetic_fixture"].update({"canonical_path": "outside/body.tex"}),
        )
        body_target = work / "body-target"; body_target.mkdir()
        _expect_refusal(errors, "caller supplied body", lambda: runtime.execute(body_name, input_root, body_target),
                        "fixed repository fixture")
        future_name, _ = _request_with(
            input_root, "request.future_input.bad.yml",
            lambda request: request.update({"private_reads": []}),
        )
        future_target = work / "future-target"; future_target.mkdir()
        _expect_refusal(errors, "future non-synthetic input", lambda: runtime.execute(future_name, input_root, future_target),
                        "non-synthetic input")
        overlap_target = input_root
        _expect_refusal(errors, "input/target overlap", lambda: runtime.execute("request.clean.yml", input_root, overlap_target),
                        "disjoint")
        public_target = work / "public-marker-target"; public_target.mkdir(); (public_target / "_site").mkdir()
        _expect_refusal(errors, "public render target", lambda: runtime.execute("request.clean.yml", input_root, public_target),
                        "marker")
        lms_target = work / "lms"; lms_target.mkdir()
        _expect_refusal(errors, "LMS target", lambda: runtime.execute("request.clean.yml", input_root, lms_target),
                        "LMS/delivery-like")

        # Atomic cleanup is a runtime property, not merely a claim in the runbook.
        failure_target = work / "failure-target"; failure_target.mkdir()
        _expect_refusal(errors, "staging cleanup", lambda: runtime.execute("request.clean.yml", input_root, failure_target,
                                                                             fail_after_files=2), "injected")
        if any(failure_target.iterdir()):
            errors.append("failed staged private-review render left output behind")

        # Persisted evidence is revalidated against the actual PDF and canonical pin; a recomputed digest alone
        # cannot bless a false profile/application or a modified PDF.
        app_tampered = work / "tampered-application"
        shutil.copytree(first_root, app_tampered)
        application = _load(app_tampered / runtime.APPLICATION_NAME)
        application["template_profiles"][0]["consumed_fields"][0]["value"] = 99
        _write(application, app_tampered / runtime.APPLICATION_NAME)
        if not focused_check.validate_path(app_tampered):
            errors.append("tampered profile-application evidence was not detected")
        unsafe_application = work / "unsafe-application"
        shutil.copytree(first_root, unsafe_application)
        application = _load(unsafe_application / runtime.APPLICATION_NAME)
        application["template_profiles"][0]["consumed_fields"][0]["output_paths"] = ["../lms/export.pdf"]
        _write(application, unsafe_application / runtime.APPLICATION_NAME)
        if not focused_check.validate_path(unsafe_application):
            errors.append("unsafe profile-application output path was not detected")
        pin_tampered = work / "tampered-resolver-pin"
        shutil.copytree(first_root, pin_tampered)
        persisted_plan = _load(pin_tampered / runtime.PLAN_NAME)
        persisted_plan["template_profiles"][0]["canonical_path"] = "template_profiles/assessment_pdf_style.compact_exam.yml"
        _write(persisted_plan, pin_tampered / runtime.PLAN_NAME)
        if not focused_check.validate_path(pin_tampered):
            errors.append("resolver pin/canonical-path mismatch was not detected")
        pdf_tampered = work / "tampered-pdf"
        shutil.copytree(first_root, pdf_tampered)
        with (pdf_tampered / runtime.PDF_NAME).open("ab") as handle:
            handle.write(b"tamper")
        if not focused_check.validate_path(pdf_tampered):
            errors.append("tampered rendered PDF was not detected")
        _audit_fix_cases(errors, work, input_root)
    finally:
        scratch.discard(work)

    print("=== v3 synthetic Assessment private-review render validation ===")
    for error in errors:
        print("  ERROR:", error)
    print("RESULT: %d ERROR" % len(errors))
    print("VERDICT:", "OK (synthetic-only profile-bound render evidence; not assessment/release certification)" if not errors else "FAIL")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
