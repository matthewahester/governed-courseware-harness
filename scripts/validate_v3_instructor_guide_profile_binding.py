#!/usr/bin/env python3
"""Isolated synthetic checks for Instructor Guide resolver/profile binding.

This test deliberately creates its entire world in a temporary directory.  It opens no course fixture, no
instructor-guide decision record, no assessment material, and no Math Stats path.  It proves only the new
mechanical contract:

* the resolver-pinned template profile is the canonical selector and the operation-spec profile id is an
  assertion that must match it; and
* a completed private Guide run emits a template_profile_application record whose safe artifact-shape fields
  bind exactly to the persisted plan, canonical profile digest, and bounded generated outputs.

It is a structural test, not a content, pedagogy, correctness, accessibility, or release test.
"""
from __future__ import annotations

import copy
import os
import sys
import tempfile
from pathlib import Path

import yaml


HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import polish_instructor_guide as ig  # noqa: E402
import polish_workbench as wb  # noqa: E402


PROFILE_ID = "template_profile:synthetic_instructor_guide"
PROFILE_PATH = "template_profiles/synthetic_instructor_guide.yml"
PROFILE_VERSION = "1.2.3"
RUNBOOK = "runbook:polish:polish_instructor_guide"


def _dump(path: Path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump(value, sort_keys=True), encoding="utf-8")


def _profile():
    return {
        "id": PROFILE_ID,
        "version": PROFILE_VERSION,
        "granularity": "one_meeting",
        "audience": "self",
        "presentation_controls": [{
            "control_id": "register_legend",
            "fixed_by_this_profile": "shown",
            "body_marks": "compact_label",
            "drafted_point_of_use_cue": "Synthetic draft cue.",
        }],
        "registers": [{
            "register_id": "derived",
            "display_label": "Derived",
            "compact_label": "D",
            "gloss": "Synthetic observed fact.",
        }],
        "roles": [{
            "role_id": "identity",
            "preferred_label": "Identity",
            "scope": "guide",
            "render_as": "list",
            "register": "derived",
            "applicability": "required",
            "order_index": 1,
        }],
        "output_extent": {
            "preferred_rendered_target": "one-page synthetic guide",
            "counting_basis": "synthetic PDF pages",
        },
        "non_claims": ["Synthetic structure only."],
    }


def _plan():
    return {
        "runbook": {"ref": RUNBOOK},
        "template_profiles": [{
            "ref": PROFILE_ID,
            "resolved_version": PROFILE_VERSION,
            "canonical_path": PROFILE_PATH,
            "template_kind": "instructor_guide_profile",
            "surface": "private",
        }],
        "lane": "authoring",
        "target_surface": "private",
        "authorization": "produce_private",
    }


def _operation(root: Path, run: Path, profile, plan):
    """Build a minimal in-memory operation without opening an external decision or fixture."""
    op = object.__new__(ig.InstructorGuidePrepareOperation)
    op.root = str(root)
    op.run = str(run)
    op.op_id = "synthetic-profile-binding"
    op.public_root = str(root / "synthetic-public")
    op.private_root = str(root / "synthetic-private")
    op.spec = {
        "resolver_selection_request": "synthetic/selection_request.yml",
        "instructor_guide_profile": PROFILE_ID,
    }
    op.plan = plan
    op.profile = profile
    op.tp_path = PROFILE_PATH
    op.profile_pin = plan["template_profiles"][0]
    op.guide = {
        "profile_ref": PROFILE_ID,
        "profile_version": PROFILE_VERSION,
        "granularity": "one_meeting",
        "presentation": op._presentation(),
        "register_legend": op._materialized_registers(profile),
        "roles": [{
            "role_id": "identity",
            "scope": "guide",
            "render_as": "list",
            "preferred_label": "Identity",
            "register": "derived",
            "applicability": "required",
            "order_index": 1,
            "status": "satisfied",
            "claims": [{"claim_id": "identity.1", "register": "derived", "text": "Synthetic fact."}],
        }],
        "rendered": {
            "preferred_rendered_target": "one-page synthetic guide",
            "counting_basis": "synthetic PDF pages",
            "pdf_ref": "render/review.pdf",
        },
    }
    return op


def _selector_assertion_test(op, run, plan, profile):
    """The request selects; the spec profile id only asserts the request's resolver pin."""
    original = wb.resolve_plan
    try:
        wb.resolve_plan = lambda *_args, **_kwargs: ({"selected_controls": []}, plan, profile, PROFILE_PATH)
        op._verify_activation = lambda *_args: {"binding": "synthetic"}
        op.git_report = lambda: {}
        result = op.verify(str(run))
        assert result["resolved_run_plan"]["template_profiles"][0]["ref"] == PROFILE_ID
        assert op.profile_pin["ref"] == PROFILE_ID

        op.spec["instructor_guide_profile"] = "template_profile:other"
        try:
            op.verify(str(run))
        except ig.InstructorGuideError as exc:
            assert "assertion" in str(exc)
        else:
            raise AssertionError("a mismatched operation-spec assertion was accepted")
        op.spec["instructor_guide_profile"] = PROFILE_ID
    finally:
        wb.resolve_plan = original


def _application_test(op, root: Path, run: Path, plan):
    """Build and verify one completely synthetic profile-application record."""
    _dump(run / wb.RESOLVED_RUN_PLAN, plan)
    _dump(run / ig.GUIDE_RECORD, op.guide)
    (run / ig.GUIDE_MARKDOWN).write_text("# Synthetic guide\n", encoding="utf-8")
    _dump(run / ig.RENDER_EVIDENCE, {"schema_type": "synthetic_render_evidence"})
    (run / "render").mkdir(parents=True, exist_ok=True)
    (run / "render" / "review.pdf").write_bytes(b"synthetic-pdf")

    application = op._profile_application_record(str(run))
    assert not op._profile_application_errors(str(run), application), "valid synthetic application rejected"
    fields = [f["profile_field"] for f in application["template_profiles"][0]["consumed_fields"]]
    assert not any("projection" in field or "control" in field and field != "presentation_controls.register_legend"
                   for field in fields), fields

    unsafe = copy.deepcopy(application)
    unsafe["template_profiles"][0]["consumed_fields"][0]["profile_field"] = \
        "assessment_projection.projected_fields"
    errors = op._profile_application_errors(str(run), unsafe)
    assert any("protected governance/boundary/source/projection" in e for e in errors), errors


def _meeting_render_as_test():
    """A synthetic one-meeting role proves the newly materialized list/prose grammar reaches both renders."""
    guide = {
        "granularity": "one_meeting",
        "meeting": {"weekday_label": "Synthetic", "week_theme": "Profile layout"},
        "register_legend": [{"register_id": "derived", "compact_label": "D",
                               "display_label": "Derived", "gloss": "Synthetic observed fact."}],
        "roles": [{
            "role_id": "identity", "preferred_label": "Identity", "scope": "guide",
            "render_as": "list", "register": "derived", "order_index": 1, "status": "satisfied",
            "claims": [{"text": "First synthetic claim", "register": "derived"},
                       {"text": "Second synthetic claim", "register": "derived"}],
        }],
        "open_questions": [], "disclosures": [], "provenance_and_limits": [],
    }
    markdown = ig.igr.render_markdown(guide)
    tex = ig.igr.build_tex(guide)
    assert "- First synthetic claim" in markdown and "- Second synthetic claim" in markdown
    assert r"\begin{itemize}" in tex and r"\item First synthetic claim" in tex


def main():
    with tempfile.TemporaryDirectory(prefix="v3-ig-profile-binding-") as temp:
        root = Path(temp) / "root"
        run = Path(temp) / "run"
        root.mkdir(parents=True)
        run.mkdir()
        profile, plan = _profile(), _plan()
        _dump(root / PROFILE_PATH, profile)
        op = _operation(root, run, profile, plan)
        _selector_assertion_test(op, run, plan, profile)
        _application_test(op, root, run, plan)
        _meeting_render_as_test()
    print("validate_v3_instructor_guide_profile_binding: PASS")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:  # noqa: BLE001 - a standalone structural test should report its actual failure.
        print("validate_v3_instructor_guide_profile_binding: FAIL: %s" % exc)
        raise SystemExit(1)
