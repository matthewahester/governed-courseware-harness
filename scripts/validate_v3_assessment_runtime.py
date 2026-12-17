#!/usr/bin/env python3
"""Synthetic end-to-end validation of the bounded v3 private AP draft executor."""
from __future__ import annotations

import copy
import functools
import json
import os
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
import _assessment_runtime as runtime  # noqa: E402
import _validator_runtime as rt  # noqa: E402  (the shared validator scaffolding)
import check_ap_private_draft_runtime as runtime_check  # noqa: E402

FIXTURES = ROOT / "examples" / "ap_runtime_fixtures"


def _load(path):
    with Path(path).open(encoding="utf-8") as f:
        return yaml.safe_load(f)


_write = functools.partial(rt.write_yaml, mkdir=False)


def _expect_refusal(errors, label, fn, contains=None):
    try:
        fn()
    except runtime.AssessmentRuntimeError as exc:
        if contains and contains not in str(exc):
            errors.append("%s refused with unexpected message: %s" % (label, exc))
    except Exception as exc:  # noqa: BLE001
        errors.append("%s raised unexpected exception %r" % (label, exc))
    else:
        errors.append("%s was not refused" % label)


def _run_cli(errors, label, arguments):
    """Exercise the command surface in a separate process, as an operator would."""
    try:
        return subprocess.run(
            [sys.executable, str(HERE / "assessment_production_cli.py"), *map(str, arguments)],
            cwd=str(ROOT), text=True, encoding="utf-8", errors="replace",
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False,
        )
    except OSError as exc:
        errors.append("%s could not start: %s" % (label, exc))
        return None


def _cli_json(errors, label, arguments, expected_returncode):
    completed = _run_cli(errors, label, arguments)
    if completed is None:
        return None
    if completed.returncode != expected_returncode:
        errors.append("%s returned %s (expected %s): stdout=%r stderr=%r" % (
            label, completed.returncode, expected_returncode, completed.stdout, completed.stderr))
        return None
    try:
        payload = json.loads(completed.stdout)
    except json.JSONDecodeError as exc:
        errors.append("%s did not emit JSON: %s; stdout=%r" % (label, exc, completed.stdout))
        return None
    if not isinstance(payload, dict):
        errors.append("%s emitted a non-object JSON payload: %r" % (label, payload))
        return None
    return payload


def _package_root(target, package_id):
    return Path(target) / "assessment_production" / package_id


def main():
    errors = []
    # UNSYNCED SCRATCH. This work root used to be `tempfile.mkdtemp(dir=ROOT/"_state")`, i.e. inside
    # the Google Drive-synced repository. The bounded runtime stages a candidate beside its target and
    # finishes with an atomic `os.replace`, which raced Drive sync and raised WinError 32 in roughly one
    # run in six. Allocating the root off the mirror fixes it once, for every consumer, with no
    # validator-specific retry (scripts/_scratch.py).
    work = scratch.new_scratch_dir("validate-ap-runtime-")
    try:
        input_root = work / "input"
        shutil.copytree(FIXTURES, input_root)
        public_root, private_root = input_root / "public", input_root / "private"
        no_read = _load(input_root / "request.no_private_read.clean.yml")
        private_read = _load(input_root / "request.private_read.clean.yml")
        private_read["private_content_access_grant"]["private_root_fingerprint"] = runtime._private_root_fingerprint(private_root)
        _write(private_read, input_root / "request.private_read.clean.yml")

        target_a, target_b, target_private = work / "private-a", work / "private-b", work / "private-granted"
        for target in (target_a, target_b, target_private):
            target.mkdir()
        cli_dry_target = work / "cli-dry-run-target"
        cli_dry_target.mkdir()
        cli_dry = _cli_json(
            errors, "AP CLI dry run",
            ["produce-private-drafts", "--request", "request.no_private_read.clean.yml",
             "--input-root", input_root, "--public-root", public_root,
             "--target-root", cli_dry_target, "--dry-run", "--json"],
            0,
        )
        if cli_dry is not None:
            if cli_dry.get("dry_run") is not True:
                errors.append("AP CLI dry run did not declare dry_run: true")
            expected_package = _package_root(cli_dry_target, no_read["package"]["package_id"]).resolve()
            if Path(str(cli_dry.get("package_root") or "")).resolve() != expected_package:
                errors.append("AP CLI dry run returned the wrong package path")
            if any(cli_dry_target.iterdir()):
                errors.append("AP CLI dry run wrote artifacts")
        cli_dry_plain = _run_cli(
            errors, "AP CLI plain dry run",
            ["produce-private-drafts", "--request", "request.no_private_read.clean.yml",
             "--input-root", input_root, "--public-root", public_root,
             "--target-root", cli_dry_target, "--dry-run"],
        )
        if cli_dry_plain is not None:
            if cli_dry_plain.returncode != 0:
                errors.append("AP CLI plain dry run returned %s: %r" % (
                    cli_dry_plain.returncode, cli_dry_plain.stderr))
            elif "AP DRAFT DRY RUN:" not in cli_dry_plain.stdout or "PRIVATE KEY-FREE DRAFT PACKAGE:" in cli_dry_plain.stdout:
                errors.append("AP CLI plain dry run claimed a generated package: %r" % cli_dry_plain.stdout)
        try:
            first = runtime.execute("request.no_private_read.clean.yml", input_root, public_root, target_a)
            second = runtime.execute("request.no_private_read.clean.yml", input_root, public_root, target_b)
            if first.get("artifact_set_digest") != second.get("artifact_set_digest"):
                errors.append("identical no-read inputs did not produce a deterministic artifact digest")
            errors.extend("no-read runtime check: %s" % e for e in runtime_check.validate_path(
                _package_root(target_a, no_read["package"]["package_id"])))
            granted = runtime.execute("request.private_read.clean.yml", input_root, public_root, target_private,
                                      private_root=private_root)
            errors.extend("granted-read runtime check: %s" % e for e in runtime_check.validate_path(
                _package_root(target_private, private_read["package"]["package_id"]),
                trusted_access_grant=private_read["private_content_access_grant"], trusted_private_root=private_root))
            untrusted_private_read_errors = runtime_check.validate_path(
                _package_root(target_private, private_read["package"]["package_id"]))
            if not untrusted_private_read_errors or not any("trusted named access grant" in error
                                                            for error in untrusted_private_read_errors):
                errors.append("standalone private-read package validation did not require an out-of-package trusted grant")
            if granted.get("private_reads") != ["synthetic/private_cards.yml"]:
                errors.append("granted private read was not recorded exactly")
        except Exception as exc:  # noqa: BLE001
            errors.append("positive AP execution failed: %s" % exc)

        malformed_plan = work / "malformed-resolved-plan"
        shutil.copytree(_package_root(target_a, no_read["package"]["package_id"]), malformed_plan)
        _write({"runbook": "malformed"}, malformed_plan / "resolved_run_plan.yml")
        try:
            malformed_errors = runtime_check.validate_path(malformed_plan)
        except Exception as exc:  # noqa: BLE001
            errors.append("malformed AP resolver evidence crashed the focused checker: %s" % exc)
        else:
            if not malformed_errors:
                errors.append("malformed AP resolver evidence was not detected by the focused checker")

        for label, field, malformed_value in (
            ("malformed-planned-inventory", "planned", "bad"),
            ("malformed-produced-inventory", "produced", {"bad": 1}),
            ("malformed-held-inventory", "held", "bad"),
            ("malformed-deferred-inventory", "deferred", "bad"),
        ):
            malformed_inventory = work / label
            shutil.copytree(_package_root(target_b, no_read["package"]["package_id"]), malformed_inventory)
            malformed_manifest = _load(malformed_inventory / "manifest.yml")
            malformed_manifest[field] = malformed_value
            _write(malformed_manifest, malformed_inventory / "manifest.yml")
            try:
                malformed_inventory_errors = runtime_check.validate_path(malformed_inventory)
            except Exception as exc:  # noqa: BLE001
                errors.append("%s crashed the focused AP checker: %s" % (label, exc))
            else:
                if not malformed_inventory_errors or not any(field in error for error in malformed_inventory_errors):
                    errors.append("%s was not detected by the focused AP checker" % label)

        false_ap_authority = work / "false-ap-authority"
        shutil.copytree(_package_root(target_b, no_read["package"]["package_id"]), false_ap_authority)
        false_ap_receipt_path = false_ap_authority / "runtime_receipt.yml"
        false_ap_receipt = _load(false_ap_receipt_path)
        false_ap_receipt["private_reads"] = ["invented/private.yml"]
        false_ap_receipt["deferred_verticals"] = []
        false_ap_receipt["limitations"] = ["Keys are implemented and release is authorized."]
        _write(false_ap_receipt, false_ap_receipt_path)
        try:
            false_ap_authority_errors = runtime_check.validate_path(false_ap_authority)
        except Exception as exc:  # noqa: BLE001
            errors.append("false AP authority receipt crashed the focused checker: %s" % exc)
        else:
            expected_evidence_errors = ("private_reads", "deferred_verticals", "no-authority")
            if not false_ap_authority_errors or not all(
                    any(token in error for error in false_ap_authority_errors) for token in expected_evidence_errors):
                errors.append("false AP read/deferred/authority claims were not all detected by the focused checker")

        fabricated_private_read = work / "fabricated-private-read-evidence"
        shutil.copytree(_package_root(target_b, no_read["package"]["package_id"]), fabricated_private_read)
        fabricated_ref = "invented/private-card-bundle.yml"
        fabricated_root_id, fabricated_fingerprint, fabricated_grant_id = (
            "invented-private-root", "0" * 64, "grant:invented-private-read",
        )
        fabricated_plan = _load(fabricated_private_read / "production_plan.yml")
        fabricated_package = _load(fabricated_private_read / "package.yml")
        fabricated_receipt = _load(fabricated_private_read / "runtime_receipt.yml")
        for record in (fabricated_plan, fabricated_package, fabricated_receipt):
            record["private_reads"] = [fabricated_ref]
            record["access_grant_ref"] = fabricated_grant_id
            record["private_root_identity"] = fabricated_root_id
            record["private_root_fingerprint"] = fabricated_fingerprint
        _write(fabricated_plan, fabricated_private_read / "production_plan.yml")
        _write(fabricated_package, fabricated_private_read / "package.yml")
        fabricated_manifest = _load(fabricated_private_read / "manifest.yml")
        fabricated_paths = [
            "production_plan.yml", "manifest.yml", "review_checklist.yml", "package.yml",
            "selected_control_set.yml", "resolved_run_plan.yml", "run_report.md",
        ]
        fabricated_paths.extend("cards/%s.yml" % card_id for card_id in fabricated_manifest["planned"])
        fabricated_paths.extend("drafts/%s.student.md" % card_id for card_id in fabricated_manifest["produced"])
        fabricated_receipt["artifact_set_digest"] = runtime._artifact_digest(fabricated_private_read, fabricated_paths)
        _write(fabricated_receipt, fabricated_private_read / "runtime_receipt.yml")
        fabricated_private_read_errors = runtime_check.validate_path(fabricated_private_read)
        if not fabricated_private_read_errors or not any("trusted named access grant" in error
                                                         for error in fabricated_private_read_errors):
            errors.append("self-consistent fabricated private-read evidence was accepted without trusted grant/root inputs")
        unsafe_trusted_root = work / "synthetic-public-root" / "_site"
        unsafe_trusted_root.mkdir(parents=True)
        unsafe_fingerprint = runtime._private_root_fingerprint(unsafe_trusted_root)
        for record in (fabricated_plan, fabricated_package, fabricated_receipt):
            record["private_root_fingerprint"] = unsafe_fingerprint
        _write(fabricated_plan, fabricated_private_read / "production_plan.yml")
        _write(fabricated_package, fabricated_private_read / "package.yml")
        fabricated_receipt["artifact_set_digest"] = runtime._artifact_digest(fabricated_private_read, fabricated_paths)
        _write(fabricated_receipt, fabricated_private_read / "runtime_receipt.yml")
        unsafe_trusted_grant = {
            "grant_id": fabricated_grant_id,
            "private_root_identity": fabricated_root_id,
            "private_root_fingerprint": unsafe_fingerprint,
            "named_material": [{"path": fabricated_ref, "role": "synthetic_bundle", "status": "referenced"}],
            "purpose": "Validate synthetic private access evidence only.",
            "read_permission": "granted",
            "scope": "Synthetic AP validator trusted grant scope.",
            "granted_by": "Synthetic Instructor",
            "boundary_statement": "Synthetic grant only; no release authority.",
        }
        unsafe_trusted_root_errors = runtime_check.validate_path(
            fabricated_private_read, trusted_access_grant=unsafe_trusted_grant,
            trusted_private_root=unsafe_trusted_root,
        )
        if not unsafe_trusted_root_errors or not any("public/_site/render/export/LMS-like" in error
                                                      for error in unsafe_trusted_root_errors):
            errors.append("public/_site trusted private root was not rejected by the focused AP checker")

        numeric_hold_tamper = work / "numeric-hold-tamper"
        shutil.copytree(_package_root(target_b, no_read["package"]["package_id"]), numeric_hold_tamper)
        numeric_card_path = numeric_hold_tamper / "cards" / "card-001.yml"
        numeric_card = _load(numeric_card_path)
        numeric_card["produces_numeric_or_model_answer"] = True
        numeric_card.pop("held_answer_refs", None)
        _write(numeric_card, numeric_card_path)
        numeric_manifest = _load(numeric_hold_tamper / "manifest.yml")
        numeric_paths = [
            "production_plan.yml", "manifest.yml", "review_checklist.yml", "package.yml",
            "selected_control_set.yml", "resolved_run_plan.yml", "run_report.md",
        ]
        numeric_paths.extend("cards/%s.yml" % card_id for card_id in numeric_manifest["planned"])
        numeric_paths.extend("drafts/%s.student.md" % card_id for card_id in numeric_manifest["produced"])
        numeric_receipt_path = numeric_hold_tamper / "runtime_receipt.yml"
        numeric_receipt = _load(numeric_receipt_path)
        numeric_receipt["artifact_set_digest"] = runtime._artifact_digest(numeric_hold_tamper, numeric_paths)
        _write(numeric_receipt, numeric_receipt_path)
        numeric_hold_errors = runtime_check.validate_path(numeric_hold_tamper)
        if not numeric_hold_errors or not any("numeric/model" in error for error in numeric_hold_errors):
            errors.append("numeric/model card without reason-coded hold refs was not detected after recomputed digest")

        numeric_type_tamper = work / "numeric-type-tamper"
        shutil.copytree(_package_root(target_b, no_read["package"]["package_id"]), numeric_type_tamper)
        numeric_type_card_path = numeric_type_tamper / "cards" / "card-001.yml"
        numeric_type_card = _load(numeric_type_card_path)
        numeric_type_card["produces_numeric_or_model_answer"] = "true"
        _write(numeric_type_card, numeric_type_card_path)
        numeric_type_manifest = _load(numeric_type_tamper / "manifest.yml")
        numeric_type_paths = [
            "production_plan.yml", "manifest.yml", "review_checklist.yml", "package.yml",
            "selected_control_set.yml", "resolved_run_plan.yml", "run_report.md",
        ]
        numeric_type_paths.extend("cards/%s.yml" % card_id for card_id in numeric_type_manifest["planned"])
        numeric_type_paths.extend("drafts/%s.student.md" % card_id for card_id in numeric_type_manifest["produced"])
        numeric_type_receipt_path = numeric_type_tamper / "runtime_receipt.yml"
        numeric_type_receipt = _load(numeric_type_receipt_path)
        numeric_type_receipt["artifact_set_digest"] = runtime._artifact_digest(numeric_type_tamper, numeric_type_paths)
        _write(numeric_type_receipt, numeric_type_receipt_path)
        numeric_type_errors = runtime_check.validate_path(numeric_type_tamper)
        if not numeric_type_errors or not any("must be a boolean" in error for error in numeric_type_errors):
            errors.append("non-boolean numeric/model flag was not detected after recomputed digest")

        def write_case(name, data):
            path = input_root / (name + ".yml")
            _write(data, path)
            return path.name

        bad_auth = copy.deepcopy(no_read)
        bad_auth["human_authorization"]["value"] = "draft"
        auth_name = write_case("bad_authorization", bad_auth)
        target = work / "negative-auth"; target.mkdir()
        _expect_refusal(errors, "missing produce_private authorization",
                        lambda: runtime.execute(auth_name, input_root, public_root, target), "produce_private")

        for label, mutate, expected in (
            ("malformed_human_authorization", lambda data: data.update({"human_authorization": ["synthetic"]}), "human_authorization must be a mapping"),
            ("malformed_resolution_operation", lambda data: data["resolution"].update({"operation": ["synthetic"]}), "resolution.operation must be a mapping"),
            ("malformed_inputs", lambda data: data.update({"inputs": ["synthetic"]}), "inputs must be a mapping"),
            ("malformed_package", lambda data: data.update({"package": ["synthetic"]}), "package must be a mapping"),
        ):
            malformed_request = copy.deepcopy(no_read)
            mutate(malformed_request)
            malformed_name = write_case(label, malformed_request)
            malformed_target = work / ("negative-" + label); malformed_target.mkdir()
            _expect_refusal(errors, label,
                            lambda n=malformed_name, t=malformed_target: runtime.execute(n, input_root, public_root, t),
                            expected)

        malformed_card_family = copy.deepcopy(no_read)
        malformed_card_family["package"]["cards"][0]["attaches_to_families"] = {"synthetic": 1}
        malformed_card_family_name = write_case("malformed_card_family", malformed_card_family)
        malformed_card_family_target = work / "negative-malformed-card-family"; malformed_card_family_target.mkdir()
        _expect_refusal(errors, "malformed card family list",
                        lambda: runtime.execute(malformed_card_family_name, input_root, public_root, malformed_card_family_target),
                        "attaches_to_families must be a non-empty list")
        cli_refusal_target = work / "cli-refusal-target"
        cli_refusal_target.mkdir()
        cli_refusal = _cli_json(
            errors, "AP CLI produce_private refusal",
            ["produce-private-drafts", "--request", auth_name, "--input-root", input_root,
             "--public-root", public_root, "--target-root", cli_refusal_target, "--dry-run", "--json"],
            2,
        )
        if cli_refusal is not None:
            if cli_refusal.get("refused") is not True or "produce_private" not in str(cli_refusal.get("error") or ""):
                errors.append("AP CLI produce_private refusal was not reason-coded: %r" % cli_refusal)
            if any(cli_refusal_target.iterdir()):
                errors.append("AP CLI refusal wrote artifacts")

        no_source = copy.deepcopy(no_read)
        no_source["human_authorization"].pop("source", None)
        no_source_name = write_case("missing_authorization_source", no_source)
        no_source_target = work / "negative-authorization-source"; no_source_target.mkdir()
        _expect_refusal(errors, "missing produce_private authorization source",
                        lambda: runtime.execute(no_source_name, input_root, public_root, no_source_target),
                        "human_authorization.source")

        bad_grant = copy.deepcopy(private_read)
        bad_grant["private_content_access_grant"] = None
        grant_name = write_case("missing_grant", bad_grant)
        target = work / "negative-grant"; target.mkdir()
        _expect_refusal(errors, "missing named private-read grant",
                        lambda: runtime.execute(grant_name, input_root, public_root, target, private_root=private_root),
                        "access grant")

        substituted_private_root = work / "private-root-substitution"
        shutil.copytree(private_root, substituted_private_root)
        identity_target = work / "negative-root-identity"; identity_target.mkdir()
        _expect_refusal(errors, "substituted private root",
                        lambda: runtime.execute("request.private_read.clean.yml", input_root, public_root, identity_target,
                                                private_root=substituted_private_root),
                        "canonical declared private_root")

        redirected_private_root = work / "private-root-symlink-redirection"
        shutil.copytree(private_root, redirected_private_root)
        approved_private = redirected_private_root / "synthetic" / "private_cards.yml"
        secret_private = redirected_private_root / "synthetic" / "other_cards.yml"
        shutil.copy2(approved_private, secret_private)
        approved_private.unlink()
        try:
            os.symlink(secret_private.name, approved_private)
        except OSError as exc:
            errors.append("could not create synthetic private-read symlink for the containment test: %s" % exc)
        else:
            redirected_request = copy.deepcopy(private_read)
            redirected_request["private_content_access_grant"]["private_root_fingerprint"] = \
                runtime._private_root_fingerprint(redirected_private_root)
            redirected_name = write_case("private_read_symlink_redirection", redirected_request)
            redirected_target = work / "negative-private-symlink"; redirected_target.mkdir()
            _expect_refusal(errors, "private-read symlink redirection",
                            lambda: runtime.execute(redirected_name, input_root, public_root, redirected_target,
                                                    private_root=redirected_private_root), "symlink or junction")

        for unsafe in ("public", "_site", "lms", "docs", "_book", "dist", "site", "gh-pages", "_output", "_freeze"):
            unsafe_target = work / unsafe
            unsafe_target.mkdir()
            _expect_refusal(errors, "unsafe target root %s" % unsafe,
                            lambda t=unsafe_target: runtime.execute("request.no_private_read.clean.yml", input_root, public_root, t),
                            "target_root")

        public_project_target = work / "neutral-course-source"
        public_project_target.mkdir()
        _write({"project": {"type": "website"}}, public_project_target / "_quarto.yml")
        _expect_refusal(errors, "detectable public project target root",
                        lambda: runtime.execute("request.no_private_read.clean.yml", input_root, public_root, public_project_target),
                        "public course/render marker")

        nested_public_target = public_project_target / "private-child"
        nested_public_target.mkdir()
        _expect_refusal(errors, "target nested below a public Quarto course",
                        lambda: runtime.execute("request.no_private_read.clean.yml", input_root, public_root,
                                                nested_public_target), "public course/render marker")

        # Keep a distinct spelling from the unsafe-target fixture above while retaining a path token that
        # models a rendered public input root.
        rendered_public_root = work / "rendered-site"
        shutil.copytree(public_root, rendered_public_root)
        rendered_public_target = work / "private-rendered-public-root"; rendered_public_target.mkdir()
        _expect_refusal(errors, "rendered public outline root",
                        lambda: runtime.execute("request.no_private_read.clean.yml", input_root, rendered_public_root,
                                                rendered_public_target), "public_root")

        overlap_target = work / "overlap-target"
        overlap_target.mkdir()
        _expect_refusal(errors, "target overlap public root",
                        lambda: runtime.execute("request.no_private_read.clean.yml", input_root, public_root, public_root),
                        "target_root")

        _expect_refusal(errors, "key/rubric leakage input",
                        lambda: runtime.execute("request.key_leak.bad.yml", input_root, public_root, work / "private-a"),
                        "forbidden")

        prompt_leak = copy.deepcopy(no_read)
        prompt_leak["package"]["cards"][0]["prompts"][0]["text"] = "Solution: synthetic forbidden value"
        prompt_name = write_case("solution_prompt_leak", prompt_leak)
        prompt_target = work / "negative-prompt-leak"; prompt_target.mkdir()
        _expect_refusal(errors, "solution-labelled prompt leakage",
                        lambda: runtime.execute(prompt_name, input_root, public_root, prompt_target), "leaks")

        # Card/prompt ids are student-visible in draft front matter and held refs. They must be ordinal-only,
        # rather than a convenient-looking label that could encode an answer or solution.
        card_id_leak = copy.deepcopy(no_read)
        card_id_leak["package"]["cards"][0]["card_id"] = "answer_is_42"
        card_id_name = write_case("answer_card_id_leak", card_id_leak)
        card_id_target = work / "negative-card-id-leak"; card_id_target.mkdir()
        _expect_refusal(errors, "answer-bearing card id",
                        lambda: runtime.execute(card_id_name, input_root, public_root, card_id_target), "opaque card")

        prompt_id_leak = copy.deepcopy(no_read)
        prompt_id_leak["package"]["cards"][0]["prompts"][0]["id"] = "solution_is_42"
        prompt_id_name = write_case("answer_prompt_id_leak", prompt_id_leak)
        prompt_id_target = work / "negative-prompt-id-leak"; prompt_id_target.mkdir()
        _expect_refusal(errors, "answer-bearing prompt id",
                        lambda: runtime.execute(prompt_id_name, input_root, public_root, prompt_id_target), "opaque prompt")

        title_leak = copy.deepcopy(no_read)
        title_leak["package"]["cards"][0]["title"] = "answer_is_42"
        title_name = write_case("answer_title_leak", title_leak)
        title_target = work / "negative-title-leak"; title_target.mkdir()
        _expect_refusal(errors, "answer-bearing visible title",
                        lambda: runtime.execute(title_name, input_root, public_root, title_target), "leaks")

        for label, value, message in (
            ("html_split_answer", "ans<em>wer</em> is 42", "raw HTML"),
            ("html_split_solution", "solu<span>tion</span>: 42", "raw HTML"),
            ("html_quoted_attribute_answer", "ans<em title=\">\">wer</em> is 42", "raw HTML"),
            ("pandoc_split_answer", "ans^wer^ is 42", "leaks"),
            ("pandoc_bracketed_span_answer", "ans[wer]{.x} is 42", "leaks"),
            ("tex_split_answer", "ans$\\text{wer}$ is 42", "leaks"),
            ("tex_operator_answer", "$\\operatorname{answer}\\ is\\ 42$", "leaks"),
            ("soft_hyphen_answer", "ans\u00adwer is 42", "leaks"),
            ("grapheme_joiner_answer", "ans\u034fwer is 42", "leaks"),
            ("variation_selector_answer", "answer\ufe0f is 42", "leaks"),
            ("balanced_markdown_link_answer", "ans[wer](https://example.invalid/a_(b)) is 42", "leaks"),
            ("shortcut_reference_answer", "ans[wer] is 42\n\n[wer]: https://example.invalid/synthetic", "leaks"),
            ("correct_option_key_label", "Correct option: C", "leaks"),
            ("correct_choice_key_label", "Correct choice: C", "leaks"),
            ("correct_response_key_label", "Correct response is C", "leaks"),
            ("expected_result_key_label", "Expected result: 42", "leaks"),
            ("mark_scheme_key_label", "Mark scheme: C", "leaks"),
            ("correct_option_em_dash_key_label", "Correct option \u2014 C", "leaks"),
            ("answer_en_dash_key_label", "Answer \u2013 42", "leaks"),
            ("solutions_key_label", "Solutions: 42", "leaks"),
            ("solutions_em_dash_key_label", "Solutions \u2014 42", "leaks"),
            ("rubrics_key_label", "Rubrics: feedback", "leaks"),
            ("mark_scheme_compound_dash_label", "Mark\u2014scheme: C", "leaks"),
            ("due_date_compound_dash_label", "Due\u2013date: Friday", "leaks"),
            ("correct_option_compound_dash_label", "Correct\u2013option: C", "leaks"),
        ):
            markup_leak = copy.deepcopy(no_read)
            markup_leak["package"]["cards"][0]["title"] = value
            markup_name = write_case(label, markup_leak)
            markup_target = work / ("negative-" + label)
            markup_target.mkdir()
            _expect_refusal(errors, label,
                            lambda n=markup_name, t=markup_target: runtime.execute(n, input_root, public_root, t),
                            message)

        tex_presentation = copy.deepcopy(no_read)
        tex_presentation["package"]["cards"][0]["title"] = r"ans$\textcolor{red}{wer}$ is 42"
        tex_presentation_name = write_case("tex_presentation_answer", tex_presentation)
        tex_presentation_target = work / "negative-tex-presentation-answer"; tex_presentation_target.mkdir()
        _expect_refusal(errors, "tex_presentation_answer",
                        lambda: runtime.execute(tex_presentation_name, input_root, public_root, tex_presentation_target),
                        "presentation/link TeX")

        for label, value in (("tex_layout_hspace", r"ans$\hspace{0pt}wer$ is 42"),
                             ("tex_layout_allowbreak", r"ans$\allowbreak wer$ is 42")):
            tex_layout = copy.deepcopy(no_read)
            tex_layout["package"]["cards"][0]["title"] = value
            tex_layout_name = write_case(label, tex_layout)
            tex_layout_target = work / ("negative-" + label); tex_layout_target.mkdir()
            _expect_refusal(errors, label,
                            lambda n=tex_layout_name, t=tex_layout_target: runtime.execute(n, input_root, public_root, t),
                            "presentation/link TeX")

        invisible_key = copy.deepcopy(no_read)
        invisible_key["package"]["cards"][0]["answer\u00adkey"] = "synthetic forbidden"
        invisible_key_name = write_case("invisible_key_name", invisible_key)
        invisible_key_target = work / "negative-invisible-key-name"; invisible_key_target.mkdir()
        _expect_refusal(errors, "invisible key field name",
                        lambda: runtime.execute(invisible_key_name, input_root, public_root, invisible_key_target),
                        "forbidden field")

        hold_leak = copy.deepcopy(no_read)
        hold_leak["package"]["cards"][0]["held_answers"][0]["reason"] = "solution: synthetic forbidden value"
        hold_name = write_case("held_reason_leak", hold_leak)
        hold_target = work / "negative-hold-leak"; hold_target.mkdir()
        _expect_refusal(errors, "held-answer reason leakage",
                        lambda: runtime.execute(hold_name, input_root, public_root, hold_target), "opaque ref and reason code")

        hold_ref_leak = copy.deepcopy(no_read)
        hold_ref_leak["package"]["cards"][0]["held_answers"][0]["ref"] = "card-001:answer_is_42"
        hold_ref_name = write_case("held_ref_leak", hold_ref_leak)
        hold_ref_target = work / "negative-hold-ref-leak"; hold_ref_target.mkdir()
        _expect_refusal(errors, "held-answer ref leakage",
                        lambda: runtime.execute(hold_ref_name, input_root, public_root, hold_ref_target), "opaque ref and reason code")

        # The checker must inspect front matter as well as the Markdown body; a reason-shaped front-matter
        # side channel is not an acceptable key-free draft even under the private root.
        front_leak_draft = _package_root(target_a, no_read["package"]["package_id"]) / "drafts" / "card-001.student.md"
        front_leak_draft.write_text(front_leak_draft.read_text(encoding="utf-8").replace(
            "Private key-free student draft; later gates remain unavailable.", "Solution: synthetic forbidden value"), encoding="utf-8")
        if not runtime_check.validate_path(_package_root(target_a, no_read["package"]["package_id"])):
            errors.append("front-matter key/solution leakage was not detected by the focused AP runtime check")

        postwrite_alias_draft = _package_root(target_b, no_read["package"]["package_id"]) / "drafts" / "card-001.student.md"
        postwrite_alias_draft.write_text(postwrite_alias_draft.read_text(encoding="utf-8") + "\nCorrect option: C\n",
                                          encoding="utf-8")
        if not runtime_check.validate_path(_package_root(target_b, no_read["package"]["package_id"])):
            errors.append("post-write correct-option key leakage was not detected by the focused AP runtime check")

        extra_draft = _package_root(target_private, private_read["package"]["package_id"]) / "drafts" / "unlisted.student.md"
        extra_draft.write_text("---\nschema_type: ap_student_draft\ndraft_id: draft:unlisted\ncard_ref: unlisted\nheld_answers: []\nboundary_statement: Private key-free student draft.\n---\n\n1. State a synthetic observation.\n", encoding="utf-8")
        if not runtime_check.validate_path(
                _package_root(target_private, private_read["package"]["package_id"]),
                trusted_access_grant=private_read["private_content_access_grant"], trusted_private_root=private_root):
            errors.append("unlisted student draft was not detected by the focused AP runtime check")

        # The new runtime checker must catch an accounting corruption after generation, not just trust the writer.
        corrupt = _package_root(target_b, no_read["package"]["package_id"])
        manifest_path = corrupt / "manifest.yml"
        manifest = _load(manifest_path)
        manifest["produced"] = []
        _write(manifest, manifest_path)
        if not runtime_check.validate_path(corrupt):
            errors.append("incorrect inventory accounting was not detected by the focused AP runtime check")

        cleanup_target = work / "private-cleanup"
        cleanup_target.mkdir()
        _expect_refusal(errors, "injected staging failure",
                        lambda: runtime.execute("request.no_private_read.clean.yml", input_root, public_root, cleanup_target,
                                                fail_after_files=1), "synthetic injected staging failure")
        package = _package_root(cleanup_target, no_read["package"]["package_id"])
        if package.exists() or list(cleanup_target.glob(".ap-stage-*")):
            errors.append("failed AP generation left a final package or staging directory")
    finally:
        scratch.discard(work)

    print("validate_v3_assessment_runtime (synthetic private key-free AP draft core)")
    for error in errors:
        print("  ERROR:", error)
    print("RESULT: %d ERROR" % len(errors))
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
