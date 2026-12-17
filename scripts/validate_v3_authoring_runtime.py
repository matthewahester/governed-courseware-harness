#!/usr/bin/env python3
"""Synthetic end-to-end validation of the bounded v3 Authoring runtime.

It never touches a course, deploy target, LMS, or protected Polish surface.
All writes are to a unique ignored _state directory and are removed at exit.
"""
from __future__ import annotations

import copy
import inspect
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
import _authoring_runtime as runtime  # noqa: E402
import _validator_runtime as rt  # noqa: E402  (the shared validator scaffolding)
import check_authoring_runtime as runtime_check  # noqa: E402

FIXTURE = ROOT / "examples" / "authoring_runtime_fixtures" / "request.clean.yml"


def _load(path):
    with Path(path).open(encoding="utf-8") as f:
        return yaml.safe_load(f)


_write = rt.write_yaml


def _expect_refusal(errors, label, fn, contains=None):
    try:
        fn()
    except runtime.AuthoringRuntimeError as exc:
        if contains and contains not in str(exc):
            errors.append("%s refused with unexpected message: %s" % (label, exc))
    except Exception as exc:  # noqa: BLE001
        errors.append("%s raised unexpected exception %r" % (label, exc))
    else:
        errors.append("%s was not refused" % label)


def _run_cli(errors, label, arguments):
    """Exercise the installed command surface, not just its imported runtime module."""
    try:
        return subprocess.run(
            [sys.executable, str(HERE / "authoring_cli.py"), *map(str, arguments)],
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


def _exercise_synthetic_alternate_page_profile(errors, request, work):
    """Prove the Authoring compiler consumes a selected anatomy plan, not a literal default path.

    The alternate profile exists only in this temporary public synthetic
    validator sandbox.  It is never registered or written into the v3
    repository, and it carries no course content.
    """
    sandbox = Path(tempfile.mkdtemp(prefix="authoring-profile-sandbox-", dir=str(work)))
    alternate = {
        "id": "template_profile:synthetic_authoring_page_anatomy_alternate",
        "kind": "template_profile",
        "template_kind": "page_anatomy",
        "version": "0.1.0",
        "title": "Synthetic alternate public page anatomy",
        "surface": "public",
        "lifecycle": "active",
        "overrides_controls": False,
        "does_not_override": ["boundary", "release", "correctness", "source", "security"],
        "title_level": 1,
        "required_sections": [
            {"name": "Orientation", "level": 2},
            {"name": "Guided Example", "level": 2},
            {"name": "Try It Yourself", "level": 2},
        ],
    }
    _write(alternate, sandbox / "template_profiles" / "synthetic_page_anatomy.yml")
    old_root = runtime.ROOT
    try:
        runtime.ROOT = sandbox
        alternate_plan = {
            "author_week_slice": {
                "resolved_run_plan": {
                    "template_profiles": [{
                        "ref": alternate["id"], "resolved_version": alternate["version"],
                        "canonical_path": "template_profiles/synthetic_page_anatomy.yml",
                        "template_kind": "page_anatomy", "surface": "public",
                    }],
                },
            },
        }
        selected = runtime._resolve_authoring_template_bindings(alternate_plan)["author_week_slice"][0]
    except Exception as exc:  # noqa: BLE001
        errors.append("temporary alternate page profile could not be selected: %s" % exc)
        return
    finally:
        runtime.ROOT = old_root
    try:
        actual_bindings = runtime._resolve_authoring_template_bindings(runtime._resolve_operations(request))
        site_layout = runtime._bound_template(actual_bindings, "author_course_shell", "site_layout")
        _slug, week, _week_plan, visual_plan, page = runtime._week_records(request, 0, selected, site_layout)
        text = runtime._page_text(week, page, visual_plan, selected)
        expected_sections = alternate["required_sections"]
        if page.get("sections") != expected_sections:
            errors.append("alternate selected page profile did not replace generated page-record anatomy")
        if any(("## " + section["name"]) not in text for section in expected_sections):
            errors.append("alternate selected page profile did not replace generated public headings")
        page_errors = runtime.page_check.validate_page(page, required_anatomy=expected_sections)
        if page_errors:
            errors.append("alternate selected page profile was rejected by profile-aware page validation: %s" %
                          "; ".join(page_errors))
    except Exception as exc:  # noqa: BLE001
        errors.append("alternate selected page profile materialization failed: %s" % exc)


def _quarto_output_decoding(errors, course, work):
    """Quarto writes UTF-8, so render_local decodes its output as UTF-8 whatever the console's code page
    (CURR-HARNESS-V1-AUDIT-FIX-001, 2026-12-12): a failing render's UTF-8 message reaches the refusal intact. The
    system Quarto is replaced by a sentinel whose two calls are answered as subprocess itself answers them - the
    child's bytes decoded with the encoding asked for, else the locale's - and every other subprocess call runs
    unchanged. No Quarto runs here."""
    import locale  # noqa: PLC0415
    candidate = work / "quarto-decoding-candidate"
    shutil.copytree(course, candidate)
    sentinel = str(work / "quarto-decoding-sentinel.exe")
    message = "ERROR: caf\u00e9 \u2013 synthetic render failure (validator-injected)"
    real_run, real_quarto = subprocess.run, runtime._system_quarto

    def answer(cmd, *args, **kwargs):
        if not (isinstance(cmd, (list, tuple)) and cmd and str(cmd[0]) == sentinel):
            return real_run(cmd, *args, **kwargs)
        encoding = kwargs.get("encoding") or locale.getpreferredencoding(False)
        errs = kwargs.get("errors") or "strict"
        if "--version" in cmd:
            return subprocess.CompletedProcess(cmd, 0, b"1.9.9\n".decode(encoding, errs), "")
        return subprocess.CompletedProcess(cmd, 1, "", message.encode("utf-8").decode(encoding, errs))

    runtime._system_quarto = lambda *_a, **_k: Path(sentinel)
    subprocess.run = answer
    try:
        runtime.render_local(candidate, candidate / "_site", "disabled")
        errors.append("a failing local Quarto render was not refused")
    except runtime.AuthoringRuntimeError as exc:
        if message not in str(exc):
            errors.append("a failing local Quarto render's UTF-8 message was not decoded intact: %r" % str(exc)[-200:])
    except Exception as exc:  # noqa: BLE001
        errors.append("the Quarto output decoding check raised %r" % exc)
    finally:
        subprocess.run = real_run
        runtime._system_quarto = real_quarto


def _topic_title_errors():
    """CURR-HARNESS-V1-FINAL-TIDY-001: "Solutions: Concentration" is a chemistry title and "Solutions: 42" is an
    answer. Only an exact title is set aside, and only when it names a topic."""
    errors = []
    good = "Solutions: Concentration and Colligative Properties"
    for title in (good, "Aqueous Solutions: Molarity", "Solutions - Concentration", "Solutions \u2014 Dilution"):
        for text in (title, "# %s\n\nMix two liquids.\n" % title, "[%s](notes/unit-01.qmd)" % title):
            if runtime.private_value_match(text, (title,)):
                errors.append("a topic title is read as an answer: %r in %r" % (title, text))
            if not runtime.private_value_match(text):
                errors.append("the words pass without being named as a title: %r" % text)
    for title in ("Solutions: 42", "Solutions \u2014 42", "Solutions: A, C, B", "Solutions: x = 3",
                  "Solutions: Practice Problems", "Solutions: Homework", "Solutions: Odd Exercises", "Solution: 42",
                  "Solution: Concentration", "Answer key: Concentration", "Worked solutions: Dilution",
                  "Homework Solutions: Dilution", "Answers: Concentration"):
        if not runtime.private_value_match(title, (title,)):
            errors.append("a title that heads answers is set aside: %r" % title)
    for text in (good + "\n\nSolutions: 42", good + " = 0.5 M", good + ": 42", good + " is 42", "Answer: " + good,
                 good + "\n\nSolutions: Mitosis", good + "\n\nAnswer key: B"):
        if not runtime.private_value_match(text, (good,)):
            errors.append("naming a topic title let an answer through: %r" % text)
    return errors


def main():
    errors = _topic_title_errors()
    # UNSYNCED SCRATCH. This work root used to be `tempfile.mkdtemp(dir=ROOT/"_state")`, i.e. inside
    # the Google Drive-synced repository. The bounded runtime stages a candidate beside its target and
    # finishes with an atomic `os.replace`, which raced Drive sync and raised WinError 32 in roughly one
    # run in six. Allocating the root off the mirror fixes it once, for every consumer, with no
    # validator-specific retry (scripts/_scratch.py).
    work = scratch.new_scratch_dir("validate-authoring-runtime-")
    try:
        input_root = work / "input"
        input_root.mkdir()
        request = _load(FIXTURE)
        _write(request, input_root / "request.yml")
        if "quarto" in inspect.signature(runtime.render_local).parameters:
            errors.append("local renderer still accepts a caller-supplied Quarto executable")
        target = work / "draft-target"
        target.mkdir()
        _exercise_synthetic_alternate_page_profile(errors, request, work)
        cli_dry_target = work / "cli-dry-run-target"
        cli_dry_target.mkdir()
        cli_dry = _cli_json(
            errors, "Authoring CLI dry run",
            ["execute", "--request", "request.yml", "--input-root", input_root,
             "--target-root", cli_dry_target, "--dry-run", "--json"],
            0,
        )
        if cli_dry is not None:
            if cli_dry.get("dry_run") is not True:
                errors.append("Authoring CLI dry run did not declare dry_run: true")
            if Path(str(cli_dry.get("course_root") or "")).resolve() != (cli_dry_target / request["output"]["course_root"]).resolve():
                errors.append("Authoring CLI dry run returned the wrong candidate path")
            if any(cli_dry_target.iterdir()):
                errors.append("Authoring CLI dry run wrote artifacts")
        cli_dry_plain = _run_cli(
            errors, "Authoring CLI plain dry run",
            ["execute", "--request", "request.yml", "--input-root", input_root,
             "--target-root", cli_dry_target, "--dry-run"],
        )
        if cli_dry_plain is not None:
            if cli_dry_plain.returncode != 0:
                errors.append("Authoring CLI plain dry run returned %s: %r" % (
                    cli_dry_plain.returncode, cli_dry_plain.stderr))
            elif "AUTHORING DRY RUN:" not in cli_dry_plain.stdout or "DRAFT COURSE CANDIDATE:" in cli_dry_plain.stdout:
                errors.append("Authoring CLI plain dry run claimed a draft candidate: %r" % cli_dry_plain.stdout)
        cli_refusal_target = work / "_site"
        cli_refusal_target.mkdir()
        cli_refusal = _cli_json(
            errors, "Authoring CLI unsafe-target refusal",
            ["execute", "--request", "request.yml", "--input-root", input_root,
             "--target-root", cli_refusal_target, "--dry-run", "--json"],
            2,
        )
        if cli_refusal is not None:
            if cli_refusal.get("refused") is not True or "target_root" not in str(cli_refusal.get("error") or ""):
                errors.append("Authoring CLI unsafe-target refusal was not reason-coded: %r" % cli_refusal)
            if any(cli_refusal_target.iterdir()):
                errors.append("Authoring CLI refusal wrote artifacts")
        try:
            result = runtime.execute("request.yml", input_root, target)
            course = Path(result["course_root"])
            if not course.is_dir():
                errors.append("positive execution produced no course root")
            if (course / "_site").exists():
                errors.append("source generation created _site before the explicit render command")
            errors.extend("positive runtime check: %s" % e for e in runtime_check.validate_path(course))
            _quarto_output_decoding(errors, course, work)
            # A pinned profile must be an executable input, not a receipt-only
            # pointer.  Recompute the source receipt after a chrome mutation so
            # this regression reaches profile-effect validation rather than
            # merely failing on a digest mismatch.
            profile_unused = work / "profile-selected-but-unused"
            shutil.copytree(course, profile_unused)
            profile_config_path = profile_unused / "_quarto.yml"
            profile_config = _load(profile_config_path)
            profile_config["format"]["html"]["theme"] = "journal"
            _write(profile_config, profile_config_path)
            profile_receipt_path = profile_unused / "_state" / "authoring" / "runtime_receipt.yml"
            profile_receipt = _load(profile_receipt_path)
            profile_digest, profile_rows = runtime._source_digest(profile_unused)
            profile_receipt["source_digest"] = profile_digest
            profile_receipt["source_files"] = [row[0] for row in profile_rows]
            _write(profile_receipt, profile_receipt_path)
            profile_errors = runtime_check.validate_path(profile_unused)
            if not profile_errors or not any("site_layout" in error or "profile application" in error
                                             for error in profile_errors):
                errors.append("selected site_layout profile did not reject a materially unused/tampered theme")
            profile_evidence_tampered = work / "tampered-profile-application-evidence"
            shutil.copytree(course, profile_evidence_tampered)
            profile_application_path = profile_evidence_tampered / "_state" / "authoring" / "profile_applications" / \
                "author_course_shell.yml"
            profile_application = _load(profile_application_path)
            profile_application["resolved_plan_ref"] = "_state/resolution/other/resolved_run_plan.yml"
            _write(profile_application, profile_application_path)
            profile_evidence_receipt_path = profile_evidence_tampered / "_state" / "authoring" / "runtime_receipt.yml"
            profile_evidence_receipt = _load(profile_evidence_receipt_path)
            profile_state_digest, profile_state_rows = runtime._state_evidence_digest(profile_evidence_tampered)
            profile_evidence_receipt["state_evidence_digest"] = profile_state_digest
            profile_evidence_receipt["state_evidence_files"] = [row[0] for row in profile_state_rows]
            _write(profile_evidence_receipt, profile_evidence_receipt_path)
            profile_evidence_errors = runtime_check.validate_path(profile_evidence_tampered)
            if not profile_evidence_errors or not any("profile application" in error or "profile-application" in error
                                                      for error in profile_evidence_errors):
                errors.append("tampered persisted profile-application evidence was not detected after a recomputed state digest")
            state_tampered = work / "tampered-private-state"
            shutil.copytree(course, state_tampered)
            (state_tampered / "_state" / "intake" / "course_charter.yml").unlink()
            state_receipt_path = state_tampered / "_state" / "authoring" / "runtime_receipt.yml"
            state_receipt = _load(state_receipt_path)
            state_digest, state_rows = runtime._state_evidence_digest(state_tampered)
            state_receipt["state_evidence_digest"] = state_digest
            state_receipt["state_evidence_files"] = [row[0] for row in state_rows]
            _write(state_receipt, state_receipt_path)
            if not runtime_check.validate_path(state_tampered):
                errors.append("deleted private intake state was not detected after a recomputed receipt digest")
            malformed_receipt = work / "malformed-authoring-receipt"
            shutil.copytree(course, malformed_receipt)
            malformed_receipt_path = malformed_receipt / "_state" / "authoring" / "runtime_receipt.yml"
            malformed_record = _load(malformed_receipt_path)
            malformed_record["operations"] = [{"bad": "object"}]
            _write(malformed_record, malformed_receipt_path)
            try:
                malformed_errors = runtime_check.validate_path(malformed_receipt)
            except Exception as exc:  # noqa: BLE001
                errors.append("malformed Authoring receipt crashed the focused checker: %s" % exc)
            else:
                if not malformed_errors:
                    errors.append("malformed Authoring receipt was not detected by the focused checker")
            malformed_sidecar = work / "malformed-authoring-visual-sidecar"
            shutil.copytree(course, malformed_sidecar)
            reconciliation_paths = sorted((malformed_sidecar / "_state" / "authoring" / "visual_reconciliation").glob("*.yml"))
            if not reconciliation_paths:
                errors.append("synthetic Authoring candidate had no visual reconciliation sidecar for malformed-evidence regression")
            else:
                reconciliation_path = reconciliation_paths[0]
                reconciliation = _load(reconciliation_path)
                reconciliation["page_visual_ids"] = [{"nested": "not-hashable"}]
                _write(reconciliation, reconciliation_path)
                sidecar_receipt_path = malformed_sidecar / "_state" / "authoring" / "runtime_receipt.yml"
                sidecar_receipt = _load(sidecar_receipt_path)
                sidecar_digest, sidecar_rows = runtime._state_evidence_digest(malformed_sidecar)
                sidecar_receipt["state_evidence_digest"] = sidecar_digest
                sidecar_receipt["state_evidence_files"] = [row[0] for row in sidecar_rows]
                _write(sidecar_receipt, sidecar_receipt_path)
                try:
                    malformed_sidecar_errors = runtime_check.validate_path(malformed_sidecar)
                except Exception as exc:  # noqa: BLE001
                    errors.append("malformed Authoring visual sidecar crashed the focused checker: %s" % exc)
                else:
                    if not malformed_sidecar_errors:
                        errors.append("malformed Authoring visual sidecar was not detected by the focused checker")
            malformed_checks = work / "malformed-authoring-checks"
            shutil.copytree(course, malformed_checks)
            malformed_checks_path = malformed_checks / "_state" / "authoring" / "runtime_receipt.yml"
            malformed_checks_record = _load(malformed_checks_path)
            malformed_checks_record["checks"] = ["bad"]
            _write(malformed_checks_record, malformed_checks_path)
            try:
                malformed_check_errors = runtime_check.validate_path(malformed_checks)
            except Exception as exc:  # noqa: BLE001
                errors.append("malformed Authoring check evidence crashed the focused checker: %s" % exc)
            else:
                if not malformed_check_errors or not any("checks" in error for error in malformed_check_errors):
                    errors.append("malformed Authoring check evidence was not detected by the focused checker")
            false_authority = work / "false-authoring-authority"
            shutil.copytree(course, false_authority)
            false_authority_path = false_authority / "_state" / "authoring" / "runtime_receipt.yml"
            false_authority_record = _load(false_authority_path)
            false_authority_record["limitations"] = ["Release authorized; LMS write enabled."]
            _write(false_authority_record, false_authority_path)
            false_authority_errors = runtime_check.validate_path(false_authority)
            if not false_authority_errors or not any("no-authority" in error for error in false_authority_errors):
                errors.append("false Authoring release/LMS authority claim was not detected by the focused checker")
            evidence_one = runtime.render_local(course, course / "_site", "disabled")
            evidence_two = runtime.render_local(course, course / "_site", "disabled")
            if evidence_one.get("source_digest") != evidence_two.get("source_digest"):
                errors.append("repeated disabled-code render changed the source digest")
            if evidence_one.get("output_digest") != evidence_two.get("output_digest"):
                errors.append("repeated disabled-code render was not reproducible")
            errors.extend("rendered runtime check: %s" % e for e in runtime_check.validate_path(course))
            false_render_authority = work / "false-render-authority"
            shutil.copytree(course, false_render_authority)
            false_render_evidence_path = false_render_authority / "_state" / "authoring" / "local_render_evidence.yml"
            false_render_evidence = _load(false_render_evidence_path)
            false_render_evidence["surface"] = "published_release"
            false_render_evidence["limitations"] = ["Release authorized; deployed to LMS."]
            false_render_evidence["extra_authority"] = "release"
            _write(false_render_evidence, false_render_evidence_path)
            false_render_errors = runtime_check.validate_path(false_render_authority)
            if not false_render_errors or not any("local render evidence" in error for error in false_render_errors):
                errors.append("false local-render release/LMS authority evidence was not detected by the focused checker")
            _expect_refusal(errors, "enabled code execution without a sandbox",
                            lambda: runtime.render_local(course, course / "_site", "enabled"), "deferred")
            execution_grant = work / "synthetic-execute-code-grant.yml"
            _write({"authorization": "execute_code", "granted_by": "Synthetic Instructor"}, execution_grant)
            _expect_refusal(errors, "enabled code execution with a grant but no sandbox",
                            lambda: runtime.render_local(course, course / "_site", "enabled", execution_grant=execution_grant), "deferred")
            _expect_refusal(errors, "render output outside _site",
                            lambda: runtime.render_local(course, course / "other-output", "disabled"), "output_root must be")
            # Even a receipt made internally consistent after a source edit may not introduce Quarto hooks.
            tampered = work / "tampered-render-candidate"
            shutil.copytree(course, tampered)
            config = _load(tampered / "_quarto.yml")
            config["project"]["pre-render"] = ["synthetic-forbidden-hook"]
            _write(config, tampered / "_quarto.yml")
            digest, rows = runtime._source_digest(tampered)
            receipt_path = tampered / "_state" / "authoring" / "runtime_receipt.yml"
            receipt = _load(receipt_path)
            receipt["source_digest"], receipt["source_files"] = digest, [row[0] for row in rows]
            _write(receipt, receipt_path)
            _expect_refusal(errors, "tampered Quarto hook",
                            lambda: runtime.render_local(tampered, tampered / "_site", "disabled"), "configuration")
            config["project"].pop("pre-render")
            config["format"]["html"]["css"] = "https://synthetic.invalid/forbidden.css"
            _write(config, tampered / "_quarto.yml")
            digest, rows = runtime._source_digest(tampered)
            receipt = _load(receipt_path)
            receipt["source_digest"], receipt["source_files"] = digest, [row[0] for row in rows]
            _write(receipt, receipt_path)
            _expect_refusal(errors, "tampered Quarto external CSS",
                            lambda: runtime.render_local(tampered, tampered / "_site", "disabled"), "configuration")
            config["format"]["html"]["css"] = "styles.css"
            _write(config, tampered / "_quarto.yml")
            (tampered / "styles.css").write_text("@import url(https://synthetic.invalid/forbidden.css);\n", encoding="utf-8")
            digest, rows = runtime._source_digest(tampered)
            receipt = _load(receipt_path)
            receipt["source_digest"], receipt["source_files"] = digest, [row[0] for row in rows]
            _write(receipt, receipt_path)
            _expect_refusal(errors, "tampered local stylesheet import",
                            lambda: runtime.render_local(tampered, tampered / "_site", "disabled"), "configuration")
            (tampered / "styles.css").write_text(runtime.GENERATED_STYLESHEET, encoding="utf-8")
            config["website"]["title"] = "Answer key: 42"
            _write(config, tampered / "_quarto.yml")
            digest, rows = runtime._source_digest(tampered)
            receipt = _load(receipt_path)
            receipt["source_digest"], receipt["source_files"] = digest, [row[0] for row in rows]
            _write(receipt, receipt_path)
            _expect_refusal(errors, "tampered Quarto title private value",
                            lambda: runtime.render_local(tampered, tampered / "_site", "disabled"), "configuration")
            config["website"]["title"] = "Synthetic Statistics Foundations"
            _write(config, tampered / "_quarto.yml")
            (tampered / "index.qmd").write_text(
                "\ufeff---\nformat:\n  html:\n    html-math-method: mathjax\n---\n\n# Synthetic Statistics Foundations\n",
                encoding="utf-8")
            digest, rows = runtime._source_digest(tampered)
            receipt = _load(receipt_path)
            receipt["source_digest"], receipt["source_files"] = digest, [row[0] for row in rows]
            _write(receipt, receipt_path)
            _expect_refusal(errors, "BOM-prefixed QMD front matter",
                            lambda: runtime.render_local(tampered, tampered / "_site", "disabled"), "front matter")
            static_tampered = work / "tampered-static-member"
            shutil.copytree(course, static_tampered)
            (static_tampered / "unexpected.html").write_text("<p>synthetic unexpected static member</p>\n", encoding="utf-8")
            static_receipt_path = static_tampered / "_state" / "authoring" / "runtime_receipt.yml"
            digest, rows = runtime._source_digest(static_tampered)
            static_receipt = _load(static_receipt_path)
            static_receipt["source_digest"], static_receipt["source_files"] = digest, [row[0] for row in rows]
            _write(static_receipt, static_receipt_path)
            _expect_refusal(errors, "unexpected static source member",
                            lambda: runtime.render_local(static_tampered, static_tampered / "_site", "disabled"),
                            "unsupported source member")
            cache_tampered = work / "tampered-cache-member"
            shutil.copytree(course, cache_tampered)
            (cache_tampered / "_freeze" / "synthetic-cache.txt").parent.mkdir(parents=True)
            (cache_tampered / "_freeze" / "synthetic-cache.txt").write_text("synthetic stale computation", encoding="utf-8")
            _expect_refusal(errors, "cache/freeze source state",
                            lambda: runtime.render_local(cache_tampered, cache_tampered / "_site", "disabled"),
                            "cache/freeze state")
            alias_tampered = work / "tampered-public-key-label"
            shutil.copytree(course, alias_tampered)
            alias_index = alias_tampered / "index.qmd"
            alias_index.write_text(alias_index.read_text(encoding="utf-8") + "\nCorrect option: C\n", encoding="utf-8")
            alias_receipt_path = alias_tampered / "_state" / "authoring" / "runtime_receipt.yml"
            digest, rows = runtime._source_digest(alias_tampered)
            alias_receipt = _load(alias_receipt_path)
            alias_receipt["source_digest"], alias_receipt["source_files"] = digest, [row[0] for row in rows]
            _write(alias_receipt, alias_receipt_path)
            _expect_refusal(errors, "post-write correct-option public leak",
                            lambda: runtime.render_local(alias_tampered, alias_tampered / "_site", "disabled"),
                            "forbidden private/graded")
        except Exception as exc:  # noqa: BLE001
            errors.append("positive authoring execution/render failed: %s" % exc)

        def case(name, mutate, message):
            data = copy.deepcopy(request)
            mutate(data)
            _write(data, input_root / (name + ".yml"))
            _expect_refusal(errors, name, lambda: runtime.execute(name + ".yml", input_root, target), message)

        case("boundary_leak", lambda d: d["course"].update({"answer_key": "synthetic forbidden"}), "forbidden private")
        case("malformed_authority_mapping", lambda d: d.update({"authority": ["synthetic"]}), "authority must be a mapping")
        case("malformed_course_mapping", lambda d: d.update({"course": ["synthetic"]}), "course must be a mapping")
        case("malformed_output_mapping", lambda d: d.update({"output": ["synthetic"]}), "output must be a mapping")
        case("malformed_course_outcome", lambda d: d["course"].update({"outcomes": [{"unexpected": 1}]}), "course.outcomes[1]")
        case("malformed_intake_brief_enum", lambda d: d["intake_brief"].update({"syllabus_status": ["synthetic"]}), "intake_brief.syllabus_status must be text")
        case("malformed_week_visual", lambda d: d["weeks"][0].update({"visual": ["synthetic"]}), "visual must be a mapping")
        case("malformed_week_visual_plan", lambda d: d["weeks"][0]["visual"].update({"plan": ["synthetic"]}), "visual.plan must be a mapping")
        case("spaced_boundary_leak", lambda d: d["course"].update({"answer key": "synthetic forbidden"}), "forbidden private")
        case("public_value_leak", lambda d: d["weeks"][0].update({"overview": "Answer key: synthetic forbidden"}),
             "forbidden private/graded content")
        case("public_obfuscated_value_leak", lambda d: d["weeks"][0].update({"overview": "ans**wer** is 42"}),
             "forbidden private/graded content")
        case("public_soft_hyphen_value_leak", lambda d: d["weeks"][0].update({"overview": "ans\u00adwer is 42"}),
             "forbidden private/graded content")
        case("public_grapheme_joiner_value_leak", lambda d: d["weeks"][0].update({"overview": "ans\u034fwer is 42"}),
             "forbidden private/graded content")
        case("public_pandoc_span_value_leak", lambda d: d["weeks"][0].update({"overview": "ans[wer]{.x} is 42"}),
             "forbidden private/graded content")
        case("public_tex_value_leak", lambda d: d["weeks"][0].update({"overview": "ans$\\text{wer}$ is 42"}),
             "forbidden private/graded content")
        case("public_tex_presentation_markup", lambda d: d["weeks"][0].update({"overview": "ans$\\textcolor{red}{wer}$ is 42"}),
             "unsupported raw HTML or presentation/link TeX")
        case("public_tex_layout_markup", lambda d: d["weeks"][0].update({"overview": "ans$\\hspace{0pt}wer$ is 42"}),
             "unsupported raw HTML or presentation/link TeX")
        case("invisible_private_field_key", lambda d: d["course"].update({"answer\u00adkey": "synthetic forbidden"}),
             "forbidden private")
        case("public_entity_value_leak", lambda d: d["weeks"][0].update({"overview": "ans&#119;er is 42"}),
             "forbidden private/graded content")
        case("public_html_comment", lambda d: d["weeks"][0].update({"overview": "ans<!-- hidden -->wer is 42"}),
             "forbidden private/graded content")
        case("public_due_score_leak", lambda d: d["weeks"][0].update({"overview": "Due: Friday; Score: 5"}),
             "forbidden private/graded content")
        case("public_correct_option_leak", lambda d: d["weeks"][0].update({"overview": "Correct option: C"}),
             "forbidden private/graded content")
        case("public_expected_result_leak", lambda d: d["weeks"][0].update({"overview": "Expected result: 42"}),
             "forbidden private/graded content")
        case("public_mark_scheme_leak", lambda d: d["weeks"][0].update({"overview": "Mark scheme: C"}),
             "forbidden private/graded content")
        case("public_correct_option_em_dash_leak", lambda d: d["weeks"][0].update({"overview": "Correct option \u2014 C"}),
             "forbidden private/graded content")
        case("public_answer_en_dash_leak", lambda d: d["weeks"][0].update({"overview": "Answer \u2013 42"}),
             "forbidden private/graded content")
        case("public_solutions_leak", lambda d: d["weeks"][0].update({"overview": "Solutions: 42"}),
             "forbidden private/graded content")
        case("public_solutions_em_dash_leak", lambda d: d["weeks"][0].update({"overview": "Solutions \u2014 42"}),
             "forbidden private/graded content")
        case("public_rubrics_leak", lambda d: d["weeks"][0].update({"overview": "Rubrics: feedback"}),
             "forbidden private/graded content")
        case("public_mark_scheme_compound_dash_leak", lambda d: d["weeks"][0].update({"overview": "Mark\u2014scheme: C"}),
             "forbidden private/graded content")
        case("public_correct_option_compound_dash_leak", lambda d: d["weeks"][0].update({"overview": "Correct\u2013option: C"}),
             "forbidden private/graded content")
        case("render_directive", lambda d: d["weeks"][0].update({"overview": "{{< include ../../outside.md >}}"}),
             "unsafe render directive")
        case("render_resource_escape", lambda d: d["weeks"][0].update({"overview": "![synthetic](../../outside.png)"}),
             "unsafe render directive")
        case("render_remote_resource", lambda d: d["weeks"][0].update({"overview": "![synthetic](https://example.invalid/outside.png)"}),
             "unsafe render directive")
        case("render_reference_resource", lambda d: d["weeks"][0].update({"overview": "![synthetic][asset]\n\n[asset]: ../../outside.png"}),
             "unsafe render directive")
        case("render_raw_resource", lambda d: d["weeks"][0].update({"overview": "<img src=\"file:///C:/outside.png\">"}),
             "unsupported raw HTML or presentation/link TeX")
        case("target_escape", lambda d: d["output"].update({"course_root": "../outside"}), "traversal")
        case("invented_authority", lambda d: d["authority"].update({"granted_by": "Runtime Agent"}), "may not be invented")
        case("missing_charter_confirmation", lambda d: d.pop("charter_confirmation"), "human-confirmed charter")
        case("unapproved_operation", lambda d: d.update({"operations": d["operations"] + ["release_course"]}), "not approved")
        def duplicate_normalized_week_slug(data):
            duplicate = copy.deepcopy(data["weeks"][0])
            duplicate["week_id"] = "week_01"
            duplicate["slug"] = "week_01_synthetic_summary"
            data["weeks"].append(duplicate)
        case("duplicate_normalized_week_slug", duplicate_normalized_week_slug, "colliding normalized week slug")

        for unsafe in ("_site", "public", "lms", "lms-staging", "canvas", "canvas-export", "blackboard", "moodle", "gradebook",
                       "docs", "dist", "gh-pages", "rendered_site"):
            unsafe_target = work / unsafe
            # The CLI refusal test above deliberately reserves ``_site`` first.
            unsafe_target.mkdir(exist_ok=True)
            _expect_refusal(errors, "unsafe target root %s" % unsafe,
                            lambda t=unsafe_target: runtime.execute("request.yml", input_root, t), "target_root")

        nested_public_course = work / "neutral-course-container"
        nested_public_course.mkdir()
        _write({"project": {"type": "website"}}, nested_public_course / "_quarto.yml")
        nested_public_target = nested_public_course / "private-child"
        nested_public_target.mkdir()
        _expect_refusal(errors, "target nested below a public Quarto course",
                        lambda: runtime.execute("request.yml", input_root, nested_public_target),
                        "public course/render tree")

        # Each supported operation remains dispatchable.  Shell output is a renderable candidate; intake/outline
        # subsets are explicitly structured-records-only rather than malformed pseudo-sites.
        for name, operations, expected_mode, expected_authorization in (
            ("intake_only", ["intake_diagnose"], "structured_records_only", "diagnose"),
            ("outline_only", ["author_public_assessment_outline"], "structured_records_only", "draft"),
            ("shell_bundle", ["intake_diagnose", "author_course_shell"], "draft_course_candidate", "draft"),
        ):
            subset = copy.deepcopy(request)
            subset["operations"] = operations
            subset["resolver_requests"] = {op: subset["resolver_requests"][op] for op in operations}
            if name == "intake_only":
                subset["authority"]["authorization"] = "diagnose"
                subset["intake_brief"]["requested_authorization"] = "diagnose"
                subset.pop("charter_confirmation", None)
            elif name == "outline_only":
                subset.pop("charter_confirmation", None)
            _write(subset, input_root / (name + ".yml"))
            subset_target = work / (name + "-target")
            subset_target.mkdir()
            try:
                subset_result = runtime.execute(name + ".yml", input_root, subset_target)
                subset_root = Path(subset_result["course_root"])
                subset_receipt = _load(subset_root / "_state" / "authoring" / "runtime_receipt.yml")
                if subset_receipt.get("artifact_mode") != expected_mode:
                    errors.append("%s did not declare %s" % (name, expected_mode))
                if subset_receipt.get("authorization") != expected_authorization:
                    errors.append("%s did not retain %s authorization" % (name, expected_authorization))
                if name == "intake_only":
                    charter = _load(subset_root / "_state" / "intake" / "course_charter.yml")
                    if charter.get("human_confirmed_authority_status") != "provisional":
                        errors.append("intake-only diagnosis invented a human-confirmed charter")
                errors.extend("%s runtime check: %s" % (name, e) for e in runtime_check.validate_path(subset_root))
                if name == "shell_bundle" and (subset_root / "assessment-outline.qmd").exists():
                    errors.append("shell bundle emitted an unrequested assessment outline")
                if expected_mode == "structured_records_only":
                    _expect_refusal(errors, name + " render refusal",
                                    lambda r=subset_root: runtime.render_local(r, r / "_site", "disabled"))
                if name in ("intake_only", "shell_bundle"):
                    cli_subset_target = work / ("cli-" + name + "-target")
                    cli_subset_target.mkdir()
                    cli_subset = _run_cli(
                        errors, "Authoring CLI %s output" % name,
                        ["execute", "--request", name + ".yml", "--input-root", input_root,
                         "--target-root", cli_subset_target],
                    )
                    expected_label = "STRUCTURED AUTHORING RECORDS:" if expected_mode == "structured_records_only" \
                        else "DRAFT COURSE CANDIDATE:"
                    other_label = "DRAFT COURSE CANDIDATE:" if expected_mode == "structured_records_only" \
                        else "STRUCTURED AUTHORING RECORDS:"
                    if cli_subset is not None:
                        if cli_subset.returncode != 0:
                            errors.append("Authoring CLI %s output returned %s: %r" % (
                                name, cli_subset.returncode, cli_subset.stderr))
                        elif expected_label not in cli_subset.stdout or other_label in cli_subset.stdout:
                            errors.append("Authoring CLI %s output was not truthful: %r" % (name, cli_subset.stdout))
            except Exception as exc:  # noqa: BLE001
                errors.append("%s subset execution failed: %s" % (name, exc))

        # These compact fixture files deliberately omit resolver data because each must be rejected before a
        # selection can matter. Driving them directly proves that order, not just equivalent in-memory mutations.
        for name, message in (("request.boundary_leak.bad.yml", "forbidden private"),
                              ("request.escape.bad.yml", "traversal"),
                              ("request.invented_authority.bad.yml", "may not be invented")):
            _expect_refusal(errors, "fixture " + name,
                            lambda n=name: runtime.execute(n, ROOT / "examples" / "authoring_runtime_fixtures", target),
                            message)
    finally:
        scratch.discard(work)

    print("validate_v3_authoring_runtime (synthetic draft-only execution + local Quarto render)")
    for error in errors:
        print("  ERROR:", error)
    print("RESULT: %d ERROR" % len(errors))
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
