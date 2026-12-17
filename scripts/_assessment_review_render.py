#!/usr/bin/env python3
"""Bounded synthetic-only Assessment private-review PDF renderer.

This is deliberately NOT an extension of ``_assessment_runtime``.  The AP
private-drafts core remains a key-free draft/package executor and does not
render PDFs.  This vertical reads exactly one repository-owned, wholly
synthetic, key-free fixture body; resolver-pins one private PDF style; renders
it locally with shell escape disabled; and records the application/evidence
needed to prove that selected style changed a bounded output.

No caller-provided body, assessment package, private root, public root, item
bank, key, rubric, delivery, LMS, student-final, or release input exists on
this command surface.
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
import _pdf_render as pdf  # noqa: E402
import _pdf_programs as pdf_programs  # noqa: E402  (the one stated way to find pdftotext and pdfinfo)
import _scratch as scratch  # noqa: E402
import check_pdf_pagination as pagination_check  # noqa: E402
import check_run_report_structure as report_check  # noqa: E402
import check_template_profile_application as profile_application_check  # noqa: E402
import polish_resolver as resolver  # noqa: E402
from _boundary_terms import PUBLIC_RENDER_SEGMENTS  # noqa: E402


RUNBOOK = "runbook:assessment_production:render_synthetic_private_review_pdf"
OPERATION = "assessment_private_review_render"
REQUEST_SCHEMA = "assessment_private_review_render_request"
RECEIPT_SCHEMA = "assessment_private_review_render_receipt"
APPLICATION_SCHEMA = "template_profile_application"
FIXTURE_ID = "fixture:assessment_pdf_constant_synthetic_key_free_v1"
FIXTURE_REF = "examples/assessment_pdf_fixtures/body.tex"
FIXTURE_CLASS = "wholly_synthetic_key_free_constant"
FIXTURE_PROVENANCE = "v3_repository_fixture"
RENDER_DIRECTORY = "assessment_private_review"
PDF_NAME = "synthetic-private-review.pdf"
PDF_TRAILER_ID = "0123456789ABCDEF0123456789ABCDEF"
CONTROL_SET_NAME = "selected_control_set.yml"
PLAN_NAME = "resolved_run_plan.yml"
APPLICATION_NAME = "template_profile_application.yml"
LAYOUT_NAME = "layout_evidence.yml"
REPORT_NAME = "run_report.md"
RECEIPT_NAME = "runtime_receipt.yml"
EXPECTED_ARTIFACTS = (PDF_NAME, CONTROL_SET_NAME, PLAN_NAME, APPLICATION_NAME, LAYOUT_NAME, REPORT_NAME, RECEIPT_NAME)
PRE_RECEIPT_ARTIFACTS = tuple(item for item in EXPECTED_ARTIFACTS if item != RECEIPT_NAME)
SAFE_ID_RX = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]*$")
SHA256_RX = re.compile(r"^[0-9a-f]{64}$")
AUTOMATION_MARKERS = {"agent", "automation", "automated", "bot", "engine", "model", "runtime", "script", "system"}
PROTECTED_TEMPLATE_FIELDS = {"boundary", "release", "correctness", "source", "security"}
STYLE_PARAM_KEYS = {
    "fontsize_pt", "margin_in", "line_spacing", "header_label", "footer_shows_page", "draft_marking",
    "response_area_height_cm", "code_block",
}
# ``code_block`` is part of the canonical style grammar but the constant v3 fixture's verbatim block is
# intentionally fixed.  Do not falsely claim it was materialized: the remaining fields are directly passed to
# _pdf_render.build_tex and jointly change the emitted PDF for the retained styles.
CONSUMED_STYLE_PARAM_KEYS = (
    "fontsize_pt", "margin_in", "line_spacing", "header_label", "footer_shows_page", "draft_marking",
    "response_area_height_cm",
)
UNSAFE_PATH_SEGMENTS = frozenset(PUBLIC_RENDER_SEGMENTS) | {
    "lms", "lms_export", "lms_exports", "rendered_site", "delivery", "student_final", "student-final",
}
UNSAFE_PATH_TOKENS = {re.sub(r"[^a-z0-9]+", "", value.casefold()) for value in UNSAFE_PATH_SEGMENTS} | {
    "publicsite", "siteoutput", "renderedsite", "lmsexport", "lmsexports", "canvas", "blackboard",
    "moodle", "gradebook", "release", "publish", "deploy",
}


class AssessmentReviewRenderError(RuntimeError):
    """Fail-closed refusal for the synthetic-only private-review vertical."""


def load_yaml(path: Path):
    try:
        with path.open(encoding="utf-8") as handle:
            data = yaml.safe_load(handle)
    except (OSError, yaml.YAMLError) as exc:
        raise AssessmentReviewRenderError("cannot read YAML record %s: %s" % (path, exc)) from exc
    if not isinstance(data, dict):
        raise AssessmentReviewRenderError("YAML record is not a mapping: %s" % path)
    return data


def dump_yaml(data, path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        yaml.safe_dump(data, handle, sort_keys=False, allow_unicode=True, width=100000)


def write_text(text, path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(str(text).rstrip() + "\n", encoding="utf-8", newline="\n")


def _sha256(path: Path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _is_link_like(path: Path):
    """Treat symlinks and Windows junctions as declared-root/path escapes."""
    try:
        junction = getattr(path, "is_junction", None)
        return path.is_symlink() or bool(junction and junction())
    except OSError:
        return True


def _safe_id(value, label):
    text = str(value or "").strip()
    if not SAFE_ID_RX.fullmatch(text):
        raise AssessmentReviewRenderError("%s must match %s (got %r)" % (label, SAFE_ID_RX.pattern, value))
    return text


def _substantive(value, minimum_words=4):
    return len([part for part in re.split(r"\W+", str(value or "")) if part]) >= minimum_words


def _human(value, label):
    text = str(value or "").strip()
    # rule B (scripts/_name_screen.py): the substring test AND the shared name matcher, so "Jo Agentson" passes
    if not text or (any(marker in text.casefold() for marker in AUTOMATION_MARKERS)
                    and _name_screen.matches(text, AUTOMATION_MARKERS)):
        raise AssessmentReviewRenderError("%s must name a human; automation/state/records may not authorize this run" % label)
    return text


def _paths_overlap(first: Path, second: Path):
    try:
        first.relative_to(second)
        return True
    except ValueError:
        try:
            second.relative_to(first)
            return True
        except ValueError:
            return False


def _unsafe_target_path(path: Path):
    return any(re.sub(r"[^a-z0-9]+", "", part.casefold()) in UNSAFE_PATH_TOKENS for part in path.parts)


def _target_has_public_project_markers(path: Path):
    """Find obvious public-course/render markers without mistaking an unrelated sibling for a marker."""
    found, current, initial = [], path.resolve(), path.resolve()
    while True:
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


def _resolve_under(root: Path, value, label, *, must_exist=False):
    if not isinstance(value, (str, Path)) or not str(value).strip():
        raise AssessmentReviewRenderError("%s must be a non-empty path relative to its declared root" % label)
    raw = Path(str(value))
    if raw.is_absolute() or ".." in raw.parts:
        raise AssessmentReviewRenderError("%s must be a safe root-relative path: %s" % (label, value))
    root = root.resolve()
    candidate = (root / raw).resolve()
    try:
        candidate.relative_to(root)
    except ValueError as exc:
        raise AssessmentReviewRenderError("%s escapes its declared root: %s" % (label, value)) from exc
    if must_exist and not candidate.exists():
        raise AssessmentReviewRenderError("%s does not exist under its declared root: %s" % (label, value))
    return candidate


def _resolve_existing_file_under(root: Path, value, label):
    raw = Path(str(value))
    if raw.is_absolute() or ".." in raw.parts:
        raise AssessmentReviewRenderError("%s must be a safe root-relative path" % label)
    current = root
    for part in raw.parts:
        current = current / part
        if _is_link_like(current):
            raise AssessmentReviewRenderError("%s may not traverse a symlink or junction" % label)
    candidate = _resolve_under(root, raw, label, must_exist=True)
    if not candidate.is_file():
        raise AssessmentReviewRenderError("%s must name an ordinary file" % label)
    return candidate


def _validate_authorization(request):
    auth = request.get("human_authorization")
    allowed = {"value", "grant_ref", "granted_by", "source", "scope"}
    if not isinstance(auth, dict) or set(auth) != allowed:
        raise AssessmentReviewRenderError("human_authorization must be exactly %s" % sorted(allowed))
    if auth.get("value") != "produce_private":
        raise AssessmentReviewRenderError("synthetic private-review rendering requires explicit produce_private authorization")
    if not str(auth.get("grant_ref") or "").strip():
        raise AssessmentReviewRenderError("produce_private authorization has no human grant reference")
    _human(auth.get("granted_by"), "human_authorization.granted_by")
    if auth.get("source") not in {"direct_human_request", "explicit_decision_file"}:
        raise AssessmentReviewRenderError("human_authorization.source must be direct_human_request or explicit_decision_file")
    if not _substantive(auth.get("scope")):
        raise AssessmentReviewRenderError("produce_private authorization has no substantive scope")


def _validate_fixture(request):
    fixture = request.get("synthetic_fixture")
    allowed = {"fixture_id", "canonical_path", "sha256", "content_class", "source_provenance"}
    if not isinstance(fixture, dict) or set(fixture) != allowed:
        raise AssessmentReviewRenderError("synthetic_fixture must be exactly %s" % sorted(allowed))
    expected_hash = pdf.body_hash()
    if fixture.get("fixture_id") != FIXTURE_ID:
        raise AssessmentReviewRenderError("synthetic_fixture.fixture_id is not the one canonical v3 fixture")
    if fixture.get("canonical_path") != FIXTURE_REF:
        raise AssessmentReviewRenderError("synthetic_fixture.canonical_path must be the fixed repository fixture, not caller input")
    if fixture.get("content_class") != FIXTURE_CLASS or fixture.get("source_provenance") != FIXTURE_PROVENANCE:
        raise AssessmentReviewRenderError("synthetic_fixture must explicitly be the wholly synthetic v3 repository fixture")
    if fixture.get("sha256") != expected_hash:
        raise AssessmentReviewRenderError("synthetic_fixture.sha256 does not match the canonical fixed body")
    return {"fixture_id": FIXTURE_ID, "canonical_path": FIXTURE_REF, "sha256": expected_hash,
            "content_class": FIXTURE_CLASS, "source_provenance": FIXTURE_PROVENANCE}


def _validate_request(request):
    allowed = {"schema_type", "request_id", "human_authorization", "resolution", "synthetic_fixture", "output"}
    if not isinstance(request, dict) or set(request) != allowed:
        extras = sorted(set(request or {}) - allowed) if isinstance(request, dict) else []
        raise AssessmentReviewRenderError("request has unsupported/missing fields; non-synthetic input is refused (extras=%s)" % extras)
    if request.get("schema_type") != REQUEST_SCHEMA:
        raise AssessmentReviewRenderError("schema_type must be %s" % REQUEST_SCHEMA)
    request_id = _safe_id(request.get("request_id"), "request_id")
    _validate_authorization(request)
    fixture = _validate_fixture(request)
    output = request.get("output")
    if not isinstance(output, dict) or set(output) != {"render_id"}:
        raise AssessmentReviewRenderError("output must be exactly {render_id}")
    render_id = _safe_id(output.get("render_id"), "output.render_id")
    return request_id, render_id, fixture


def _validate_resolution(request):
    selection = request.get("resolution")
    if not isinstance(selection, dict):
        raise AssessmentReviewRenderError("resolution must be a v3 selection request")
    if selection.get("requested_runbook") != RUNBOOK:
        raise AssessmentReviewRenderError("this executor dispatches only %s" % RUNBOOK)
    operation = selection.get("operation")
    expected_operation = {"lane": "assessment_production", "owner": "assessment_production",
                          "authorization": "produce_private", "target_surface": "private"}
    if not isinstance(operation, dict) or operation != expected_operation:
        raise AssessmentReviewRenderError("resolution.operation must be exactly %s" % expected_operation)
    try:
        resolved = resolver.resolve(selection, root=str(ROOT))
    except Exception as exc:  # resolver errors are intentionally surfaced as a bounded refusal.
        raise AssessmentReviewRenderError("v3 resolver refused synthetic private-review operation: %s" % exc) from exc
    plan = resolved.get("resolved_run_plan")
    profiles = plan.get("template_profiles") if isinstance(plan, dict) else None
    if not isinstance(profiles, list) or len(profiles) != 1:
        raise AssessmentReviewRenderError("resolved synthetic private-review plan must bind exactly one template profile")
    profile = profiles[0]
    if profile.get("template_kind") != "assessment_pdf_style" or profile.get("surface") != "private":
        raise AssessmentReviewRenderError("resolved plan has no private assessment_pdf_style profile")
    return resolved


def _style_param_errors(params):
    if not isinstance(params, dict) or set(params) != STYLE_PARAM_KEYS:
        return ["style_params must be exactly %s" % sorted(STYLE_PARAM_KEYS)]
    errors = []
    if not isinstance(params.get("fontsize_pt"), int) or not 8 <= params["fontsize_pt"] <= 16:
        errors.append("style_params.fontsize_pt must be an integer in [8, 16]")
    for key, low, high in (("margin_in", 0.25, 2.0), ("line_spacing", 0.8, 2.0),
                           ("response_area_height_cm", 1.0, 10.0)):
        value = params.get(key)
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not low <= float(value) <= high:
            errors.append("style_params.%s must be a number in [%s, %s]" % (key, low, high))
    for key in ("header_label", "draft_marking"):
        value = params.get(key)
        if not isinstance(value, str) or not value.strip() or len(value) > 160:
            errors.append("style_params.%s must be non-empty short text" % key)
    if not isinstance(params.get("footer_shows_page"), bool):
        errors.append("style_params.footer_shows_page must be boolean")
    if params.get("code_block") != "framed":
        errors.append("style_params.code_block must be the supported fixed-fixture value 'framed'")
    return errors


def load_pinned_style(pin):
    """Load the resolver-pinned canonical style, never a caller-supplied/literal profile path."""
    if not isinstance(pin, dict):
        raise AssessmentReviewRenderError("resolved template profile descriptor is malformed")
    if pin.get("template_kind") != "assessment_pdf_style" or pin.get("surface") != "private":
        raise AssessmentReviewRenderError("resolved template must be an assessment_pdf_style/private profile")
    ref, path_text, version = pin.get("ref"), pin.get("canonical_path"), pin.get("resolved_version")
    if not isinstance(ref, str) or not ref.startswith("template_profile:"):
        raise AssessmentReviewRenderError("resolved template profile ref is invalid")
    if not isinstance(version, str) or not version:
        raise AssessmentReviewRenderError("resolved template profile has no pinned version")
    path = _resolve_under(ROOT, path_text, "resolved template canonical_path", must_exist=True)
    try:
        path.relative_to((ROOT / "template_profiles").resolve())
    except ValueError as exc:
        raise AssessmentReviewRenderError("resolved template canonical_path is outside template_profiles") from exc
    if _is_link_like(path):
        raise AssessmentReviewRenderError("resolved template canonical_path may not be a symlink or junction")
    record = load_yaml(path)
    if record.get("id") != ref or record.get("kind") != "template_profile":
        raise AssessmentReviewRenderError("canonical template record does not match its resolver pin")
    if record.get("version") != version or record.get("template_kind") != "assessment_pdf_style" \
            or record.get("surface") != "private":
        raise AssessmentReviewRenderError("canonical template record no longer matches its pinned version/kind/surface")
    if record.get("lifecycle") != "active":
        raise AssessmentReviewRenderError("resolved assessment_pdf_style profile must be active for this synthetic review render")
    if record.get("overrides_controls") is not False or not PROTECTED_TEMPLATE_FIELDS.issubset(
            set(record.get("does_not_override") or [])):
        raise AssessmentReviewRenderError("resolved template profile is authority-unsafe")
    params = record.get("style_params")
    errors = _style_param_errors(params)
    if errors:
        raise AssessmentReviewRenderError("unsupported assessment_pdf_style grammar: %s" % "; ".join(errors))
    return {
        "pin": {key: pin.get(key) for key in ("ref", "resolved_version", "canonical_path", "template_kind", "surface")},
        "path": path,
        "profile_sha256": _sha256(path),
        "params": params,
    }


def _consumed_fields(params):
    return [{"profile_field": "style_params.%s" % key, "value": params[key], "output_paths": [PDF_NAME]}
            for key in CONSUMED_STYLE_PARAM_KEYS]


def profile_application_record(plan, binding):
    if not isinstance(plan, dict) or plan.get("runbook", {}).get("ref") != RUNBOOK:
        raise AssessmentReviewRenderError("cannot write profile application without the expected resolved runbook")
    pin = binding["pin"]
    entry = {
        "ref": pin["ref"], "resolved_version": pin["resolved_version"], "canonical_path": pin["canonical_path"],
        "profile_sha256": binding["profile_sha256"], "template_kind": pin["template_kind"], "surface": pin["surface"],
        "consumed_fields": _consumed_fields(binding["params"]), "output_paths": [PDF_NAME],
    }
    return {
        "schema_type": APPLICATION_SCHEMA, "operation": OPERATION, "runbook_ref": RUNBOOK,
        "resolved_plan_ref": PLAN_NAME, "template_profiles": [entry],
    }


def _artifact_digest(root: Path, relative_paths):
    rows = []
    for relative in sorted(str(item).replace("\\", "/") for item in relative_paths):
        path = root / relative
        if not path.is_file():
            raise AssessmentReviewRenderError("generated artifact missing before digest: %s" % relative)
        rows.append("%s %s" % (relative, _sha256(path)))
    return hashlib.sha256("\n".join(rows).encode("utf-8")).hexdigest()


def _toolchain_record():
    pdflatex = shutil.which("pdflatex")
    try:
        pdftotext = pdf_programs.find("pdftotext")
    except pdf_programs.PdfProgramError as exc:
        # CURRICULUM_AGENT_V3_PDFTOTEXT names no program that runs: an explicit choice that cannot
        # be honoured is a refusal of this command, worded as one, never a raw traceback
        raise AssessmentReviewRenderError(str(exc).replace("REFUSED: ", "", 1)) from exc
    if not pdflatex or not pdftotext:
        raise AssessmentReviewRenderError("synthetic private-review rendering requires pdflatex and pdftotext on PATH")
    pdflatex_path, pdftotext_path = Path(pdflatex).resolve(), Path(pdftotext).resolve()
    if not pdflatex_path.is_file() or not pdftotext_path.is_file():
        raise AssessmentReviewRenderError("local PDF toolchain paths are not ordinary files")
    return {
        "renderer": "pdflatex_no_shell_escape_plus_pdftotext", "source_date_epoch": "1",
        "pdflatex": str(pdflatex_path), "pdflatex_sha256": _sha256(pdflatex_path),
        "pdftotext": str(pdftotext_path), "pdftotext_sha256": _sha256(pdftotext_path),
    }


def build_render_tex(params, body):
    """Build the fixed-fixture TeX with a deterministic PDF trailer identifier.

    pdfTeX otherwise derives a trailer ID from process-local entropy even when
    SOURCE_DATE_EPOCH fixes timestamps.  A fixed ID is safe here because this
    command can render only one public/synthetic fixture body and it lets the
    receipt's PDF digest be reproducible evidence rather than a run-time-only
    observation.  This helper is private to the synthetic-only vertical;
    existing fixture rendering behavior stays unchanged.
    """
    tex = pdf.build_tex(params, body, draft=True)
    marker = "\n\\begin{document}\n"
    if marker not in tex:
        raise AssessmentReviewRenderError("shared PDF renderer returned an unexpected TeX document shape")
    return tex.replace(marker, "\n\\pdftrailerid{<%s>}\n\\begin{document}\n" % PDF_TRAILER_ID, 1)


def _render_fixed_fixture(params, destination: Path):
    """Render only the repository-owned constant body in a throwaway directory, then copy its PDF to stage."""
    try:
        toolchain_ok = pdf.TOOLCHAIN_OK
    except pdf_programs.PdfProgramError as exc:
        raise AssessmentReviewRenderError(str(exc).replace("REFUSED: ", "", 1)) from exc
    if not toolchain_ok:
        raise AssessmentReviewRenderError("synthetic private-review rendering requires pdflatex and pdftotext on PATH")
    body, body_sha = pdf.read_body()
    if body_sha != pdf.body_hash():  # defensive: both calls must observe the one fixed canonical file.
        raise AssessmentReviewRenderError("canonical synthetic body changed while rendering")
    # OFF-TREE. This LaTeX working directory used to be allocated inside `destination.parent` — i.e. INSIDE
    # the staged output tree that is about to be validated and digested. There is no adjacency requirement:
    # the PDF is promoted with `shutil.copyfile` below, which works across volumes. The old placement had a
    # real failure mode — if cleanup lost a race and left `.ap-review-pdf-*` behind, the leftover changed the
    # staged tree's digest, so an OS-level file lock surfaced as a governance-check failure. Allocating it in
    # the unsynced scratch root keeps pdflatex's intermediates out of the artifact entirely.
    try:
        temporary = scratch.new_scratch_dir("ap-review-pdf-")
    except scratch.ScratchError as exc:
        # no usable scratch root (an unwritable, unsafe, or synced location): the run refuses
        # before anything is rendered, and the staged output is cleaned up by the caller as for
        # every other refusal
        raise AssessmentReviewRenderError("no working folder could be made for the synthetic "
                                          "private-review render: %s" % exc) from exc
    original_epoch = os.environ.get("SOURCE_DATE_EPOCH")
    try:
        # pdfTeX honors SOURCE_DATE_EPOCH on supported distributions. This fixes the render recipe's time input;
        # the receipt still records the exact PDF hash rather than asserting cross-platform byte identity.
        os.environ["SOURCE_DATE_EPOCH"] = "1"
        rendered = pdf.render(build_render_tex(params, body), str(temporary), name="synthetic_private_review")
        evidence = pdf.extract_page_evidence(rendered)
        if not isinstance(evidence, dict):
            raise AssessmentReviewRenderError("pdftotext could not extract page evidence from the rendered synthetic PDF")
        shutil.copyfile(rendered, destination)
    except pdf.RenderError as exc:
        raise AssessmentReviewRenderError("local synthetic private-review PDF render failed: %s" % exc) from exc
    except pdf_programs.PdfProgramError as exc:
        # page evidence asks _pdf_programs for pdftotext again; a misnamed program is a refusal
        raise AssessmentReviewRenderError(str(exc).replace("REFUSED: ", "", 1)) from exc
    finally:
        if original_epoch is None:
            os.environ.pop("SOURCE_DATE_EPOCH", None)
        else:
            os.environ["SOURCE_DATE_EPOCH"] = original_epoch
        scratch.discard(temporary)
    return body_sha, evidence


def _run_report(plan, render_id):
    return "\n".join([
        "# Synthetic private-review render report", "", "## Run identity", "",
        "- Bounded operation: `%s`." % plan["runbook"]["ref"],
        "- Authorization: explicit named-human `produce_private` for the one fixed synthetic fixture only.",
        "", "## Changed files", "",
        "- One private synthetic-review PDF plus resolver, profile-application, layout, and receipt evidence.",
        "", "## Unresolved issues", "",
        "- No real assessment content was read or rendered; correctness, accessibility, source rights, security, acceptance, delivery, LMS, student-final, and release remain outside this run.",
        "", "## Warnings", "",
        "- Render `%s` is a synthetic private-review artifact, not a student-final candidate." % render_id,
        "", "## Gates", "",
        "- Resolver profile binding, rendered-PDF page evidence, and confined synthetic-only output checks passed.",
        "", "## Human-reserved decisions", "",
        "- Any real assessment render, quality/correctness, accessibility, source rights, security, acceptance, delivery, LMS, student-final, and release decisions.",
    ])


def execute(request_path, input_root, target_root, *, dry_run=False, fail_after_files=None):
    """Render one resolver-selected style over the fixed synthetic body into a new private root.

    ``fail_after_files`` is an internal validator hook only.  It proves the staged transaction cleans up if a
    failure happens after one or more generated evidence artifacts; it is deliberately absent from the CLI.
    """
    raw_input_root, raw_target_root = Path(input_root), Path(target_root)
    if any(_is_link_like(path) for path in (raw_input_root, raw_target_root) if path.exists()):
        raise AssessmentReviewRenderError("declared input_root and target_root may not be symlinks or junctions")
    input_root, target_root = raw_input_root.resolve(), raw_target_root.resolve()
    if not input_root.is_dir() or not target_root.is_dir():
        raise AssessmentReviewRenderError("input_root and target_root must exist and be directories")
    if _paths_overlap(input_root, target_root):
        raise AssessmentReviewRenderError("target_root must be disjoint from input_root")
    if _unsafe_target_path(target_root):
        raise AssessmentReviewRenderError("target_root is public/render/export/LMS/delivery-like and is refused: %s" % target_root)
    markers = _target_has_public_project_markers(target_root)
    if markers:
        raise AssessmentReviewRenderError("target_root carries public course/render marker(s) and is refused: %s" % ", ".join(markers))

    request_file = _resolve_existing_file_under(input_root, request_path, "request path")
    request = load_yaml(request_file)
    request_id, render_id, fixture = _validate_request(request)
    resolved = _validate_resolution(request)
    plan = resolved["resolved_run_plan"]
    binding = load_pinned_style(plan["template_profiles"][0])
    final_relative = Path(RENDER_DIRECTORY) / render_id
    final_root = _resolve_under(target_root, final_relative, "generated render path")
    if final_root.exists():
        raise AssessmentReviewRenderError("refusing to overwrite existing synthetic private-review render: %s" % final_root)
    if dry_run:
        return {"dry_run": True, "render_root": str(final_root), "render_id": render_id,
                "resolved_runbook": plan["runbook"]["ref"], "profile": binding["pin"]["ref"],
                "synthetic_fixture": fixture}

    toolchain = _toolchain_record()
    staging = Path(tempfile.mkdtemp(prefix=".ap-review-stage-", dir=str(target_root)))
    final_parent_created = False
    writes = 0
    try:
        stage_root = staging / final_relative
        stage_root.mkdir(parents=True)

        def count_write():
            nonlocal writes
            writes += 1
            if fail_after_files is not None and writes > fail_after_files:
                raise AssessmentReviewRenderError("synthetic injected private-review staging failure")

        def emit_yaml(data, relative):
            count_write()
            dump_yaml(data, stage_root / relative)

        def emit_text(text, relative):
            count_write()
            write_text(text, stage_root / relative)

        application = profile_application_record(plan, binding)
        application_errors = profile_application_check.validate(application)
        if application_errors:
            raise AssessmentReviewRenderError("shared template-profile application check refused staged evidence: %s" % "; ".join(application_errors))

        # The body comes only from _pdf_render.BODY_PATH under ROOT; no request-provided body/path is read.
        count_write()
        body_sha, page_evidence = _render_fixed_fixture(binding["params"], stage_root / PDF_NAME)
        if body_sha != fixture["sha256"]:
            raise AssessmentReviewRenderError("rendered body hash does not match the request's canonical fixture binding")
        pdf_sha = _sha256(stage_root / PDF_NAME)
        layout = {
            "schema_type": "pdf_layout_evidence", "style_ref": binding["pin"]["ref"], "private_review": True,
            "body_hash": body_sha, "rendered_by": "bounded synthetic private-review renderer: pdflatex + pdftotext",
            "pdf_ref": PDF_NAME, "pdf_sha256": pdf_sha, "profile_application_ref": APPLICATION_NAME,
            "n_pages": page_evidence.get("n_pages"), "sentinels": page_evidence.get("sentinels"),
        }
        layout_errors = pagination_check.validate(layout, private_review=True)
        if layout_errors:
            raise AssessmentReviewRenderError("rendered synthetic PDF failed page-layout evidence: %s" % "; ".join(layout_errors))

        emit_yaml(resolved["selected_control_set"], CONTROL_SET_NAME)
        emit_yaml(plan, PLAN_NAME)
        emit_yaml(application, APPLICATION_NAME)
        emit_yaml(layout, LAYOUT_NAME)
        report = _run_report(plan, render_id)
        emit_text(report, REPORT_NAME)
        report_errors = report_check.validate(stage_root / REPORT_NAME)
        if report_errors:
            raise AssessmentReviewRenderError("check:run_report_structure rejected render report: %s" % "; ".join(report_errors))
        artifact_digest = _artifact_digest(stage_root, PRE_RECEIPT_ARTIFACTS)
        receipt = {
            "schema_type": RECEIPT_SCHEMA, "request_id": request_id, "render_root": final_relative.as_posix(),
            "render_id": render_id, "synthetic_fixture": fixture, "body_sha256": body_sha,
            "resolved_runbook": plan["runbook"]["ref"], "selected_control_set_ref": CONTROL_SET_NAME,
            "resolved_run_plan_ref": PLAN_NAME, "template_profile_application_ref": APPLICATION_NAME,
            "layout_evidence_ref": LAYOUT_NAME, "pdf_ref": PDF_NAME, "pdf_sha256": pdf_sha,
            "artifact_set_digest": artifact_digest, "toolchain": toolchain,
            "checks": [
                {"check": "check:run_resolution", "errors": [], "status": "passed_automated"},
                {"check": "check:template_profile_application", "errors": [], "status": "passed_automated"},
                {"check": "check:pdf_pagination_layout", "errors": [], "status": "passed_automated"},
                {"check": "check:run_report_structure", "errors": [], "status": "passed_automated"},
                {"check": "check:assessment_private_review_render", "errors": [], "status": "passed_automated"},
            ],
            "deferred_verticals": ["real assessment content rendering", "verification/keying", "secure variants",
                                   "student-final", "instructor companion", "delivery", "LMS", "release"],
            "limitations": ["Only the fixed wholly synthetic key-free fixture was rendered.",
                            "No real assessment content was read or rendered.", "No correctness claim.",
                            "No accessibility conformance or source-rights claim.",
                            "No security, acceptance, delivery, LMS, student-final, promotion, or release authority.",
                            "A neutral target directory's private classification remains an explicit operator/human scope decision."],
        }
        emit_yaml(receipt, RECEIPT_NAME)

        # Import here to avoid a module-import cycle: the focused checker imports this module's canonical binding
        # helpers, while this executor invokes it only after a complete staged root exists.
        import check_assessment_private_review_render as focused_check  # noqa: WPS433
        focused_errors = focused_check.validate_path(stage_root)
        if focused_errors:
            raise AssessmentReviewRenderError("check:assessment_private_review_render refused staged render: %s" % "; ".join(focused_errors))

        final_root.parent.mkdir(parents=True, exist_ok=True)
        final_parent_created = True
        os.replace(stage_root, final_root)
        return {"dry_run": False, "render_root": str(final_root), "render_id": render_id,
                "resolved_runbook": plan["runbook"]["ref"], "profile": binding["pin"]["ref"],
                "body_sha256": body_sha, "pdf_sha256": pdf_sha, "artifact_set_digest": artifact_digest,
                "checks": receipt["checks"], "deferred_verticals": receipt["deferred_verticals"]}
    except Exception:
        shutil.rmtree(staging, ignore_errors=True)
        if final_parent_created and final_root.parent.is_dir() and not any(final_root.parent.iterdir()):
            final_root.parent.rmdir()
        raise
    finally:
        if staging.exists():
            shutil.rmtree(staging, ignore_errors=True)
