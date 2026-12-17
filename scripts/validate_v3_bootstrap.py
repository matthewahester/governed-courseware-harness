#!/usr/bin/env python3
"""Read-only BOOTSTRAP integrity validator for curriculum-agent-v3.

Establishes that the v3 FOUNDATION SKELETON is internally coherent. It builds nothing, writes nothing,
renders nothing, and certifies no human-reserved decision. Exit 0 = clean; exit 1 = one or more findings.

It is the executable for check:foundation_integrity (checks/bootstrap/foundation_integrity.yml) and is
the ONLY executable in the foundation. It reads files; it never modifies the workspace.
"""
import os
import re
import sys

try:
    import yaml
except ImportError:
    sys.stderr.write("ERROR: PyYAML is required (pip install pyyaml)\n")
    sys.exit(2)

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # scripts/ lives one level below the v3 root
ERRORS = []


def err(msg):
    ERRORS.append(msg)


def rp(*parts):
    return os.path.join(ROOT, *parts)


def load_yaml(relpath):
    with open(rp(relpath), encoding="utf-8") as f:
        return yaml.safe_load(f)


def read_text(relpath):
    with open(rp(relpath), encoding="utf-8") as f:
        return f.read()


# --- 1. required foundation files exist ---------------------------------------------------------
REQUIRED = [
    "OPERATING_RULES.md", "README.md", ".gitignore",
    "docs/architecture.md", "docs/run-model.md", "docs/vocabulary.md",
    "docs/authority-model.md", "docs/polish-model.md",
    "controls/policy/polish_change_envelope.yml", "controls/policy/polish_route_and_disposition.yml",
    "contracts/polish/polish_workspace.yml", "contracts/polish/polish_findings_ledger.yml",
    "contracts/polish/polish_change_batch.yml",
    "runbooks/polish/polish_inspect.yml", "runbooks/polish/polish_repair_authoring.yml",
    "runbooks/polish/polish_repair_assessment.yml",
    "checks/bootstrap/foundation_integrity.yml", "registries/available_foundation.v3.yml",
    "scripts/validate_v3_bootstrap.py", "migration/provenance.v3.yml", "migration/PROVENANCE.md",
    # --- canonical invariant control floor + control-profile model (Tranche 3) ---
    "controls/boundary/public_private_lms_boundary.yml", "controls/release/human_release_authority.yml",
    "controls/source/source_authority.yml", "controls/accessibility/rendered_accessibility_review.yml",
    "controls/policy/narrative_charter_wins.yml", "contracts/shared/control_profile.yml",
    "control_profiles/base_invariant.yml", "checks/shared/control_profile_structure.yml",
    "scripts/check_control_profile_structure.py", "docs/control-floor.md",
    # --- Intake + source + instruction-integrity substrate (Tranche 4A) ---
    "contracts/intake/course_brief.yml", "contracts/intake/course_charter.yml",
    "contracts/intake/derived_course_model.yml", "contracts/intake/production_strategy.yml",
    "contracts/intake/source_authority_map.yml", "runbooks/intake/intake_diagnose.yml",
    "checks/intake/course_brief_structure.yml", "checks/intake/derived_model_charter_consistency.yml",
    "checks/source/source_authority_map_structure.yml", "checks/security/instruction_integrity_scan.yml",
    "docs/intake-model.md", "docs/security-model.md",
    # --- Authoring shell/outline structural foundation (Tranche 4B1) ---
    "contracts/authoring/course_site_shell.yml", "contracts/authoring/course_navigation.yml",
    "contracts/authoring/public_syllabus_stub.yml", "contracts/authoring/assessment_plan_public_outline.yml",
    "controls/profile/course_site_family_profile.yml", "controls/assessment/assessment_before_lessons.yml",
    "runbooks/authoring/author_course_shell.yml", "runbooks/authoring/author_public_assessment_outline.yml",
    "template_profiles/site_layout.quarto_public_course.yml",
    "template_profiles/assessment_layout.continuous_practice_exams.yml",
    "checks/authoring/course_shell_structure.yml", "checks/authoring/public_boundary_scan.yml",
    "checks/authoring/public_assessment_outline_structure.yml", "checks/authoring/accessibility_static_lint.yml",
    "checks/authoring/authoring_runtime.yml", "scripts/check_authoring_runtime.py",
    "contracts/authoring/authoring_execution_request.yml", "contracts/authoring/authoring_runtime_receipt.yml",
    "scripts/_authoring_runtime.py", "scripts/authoring_cli.py", "scripts/validate_v3_authoring_runtime.py",
    "docs/authoring-model.md",
    # --- Authoring week/page/visual core (Tranche 4B2a) ---
    "contracts/authoring/week_plan.yml", "contracts/authoring/visual_plan.yml",
    "contracts/authoring/public_course_page.yml", "controls/pedagogy/worked_examples_cognitive_load.yml",
    "controls/pedagogy/multiple_representations_visual_reasoning.yml",
    "runbooks/authoring/author_week_slice.yml", "checks/authoring/week_plan_structure.yml",
    "checks/authoring/visual_plan_structure.yml", "checks/authoring/week_visual_links.yml",
    "checks/authoring/public_page_structure.yml", "docs/authoring-week-visual-model.md",
    # --- Authoring advanced visual-argument + executable-claims + full-course reports (Tranche 4B2b) ---
    "controls/pedagogy/statistics_visual_argument_standard.yml",
    "contracts/authoring/executable_claims_evidence.yml",
    "checks/authoring/visual_argument_plan.yml", "checks/authoring/executable_claims_evidence.yml",
    "checks/authoring/visual_decision_summary.yml",
    # --- shared control model + three-surface boundary model (Tranche 5A) ---
    "docs/control-model.md", "docs/boundary-model.md",
    "scripts/_control_model.py", "checks/shared/control_model.yml", "scripts/check_control_model.py",
    "checks/shared/boundary_model.yml", "scripts/check_boundary_model.py",
    # --- Assessment Production core (Tranche 5B) ---
    "contracts/assessment_production/ap_production_plan.yml",
    "contracts/assessment_production/private_content_access_grant.yml",
    "contracts/assessment_production/assessment_production_card.yml",
    "contracts/assessment_production/ap_student_draft.yml",
    "contracts/assessment_production/ap_package_manifest.yml",
    "contracts/assessment_production/ap_package_review_checklist.yml",
    "contracts/assessment_production/ap_private_package.yml",
    "runbooks/assessment_production/produce_private_package.yml",
    "checks/assessment_production/ap_package_structure.yml", "scripts/check_ap_package_structure.py",
    "checks/assessment_production/ap_private_boundary.yml", "scripts/check_ap_private_boundary.py",
    "checks/assessment_production/ap_access_grant.yml", "scripts/check_ap_access_grant.py",
    "contracts/assessment_production/ap_private_draft_execution_request.yml",
    "contracts/assessment_production/ap_private_draft_runtime_receipt.yml",
    "runbooks/assessment_production/produce_private_drafts_core.yml",
    "checks/assessment_production/ap_private_draft_runtime.yml", "scripts/check_ap_private_draft_runtime.py",
    "scripts/_assessment_runtime.py", "scripts/assessment_production_cli.py", "scripts/validate_v3_assessment_runtime.py",
    "contracts/assessment_production/assessment_private_review_render_request.yml",
    "contracts/assessment_production/assessment_private_review_render_receipt.yml",
    "runbooks/assessment_production/render_synthetic_private_review_pdf.yml",
    "checks/assessment_production/assessment_private_review_render.yml",
    "scripts/_assessment_review_render.py", "scripts/check_assessment_private_review_render.py",
    "scripts/validate_v3_assessment_review_render.py", "examples/assessment_review_render_fixtures/request.clean.yml",
    "docs/assessment-production-model.md",
    # --- correctness / verification / keying substrate (Tranche 5C1) ---
    "controls/correctness/verification_record_key_audit_trail.yml",
    "contracts/verification/verification_record.yml", "contracts/verification/verification_key_audit_trail.yml",
    "contracts/verification/verification_batch.yml", "contracts/verification/verification_queue.yml",
    "contracts/verification/answer_key_candidate.yml", "contracts/verification/rubric_candidate.yml",
    "contracts/verification/ap_operation_grant.yml",
    "runbooks/assessment_production/verify_and_key.yml",
    "checks/verification/verification_record_integrity.yml", "scripts/check_verification_record_integrity.py",
    "checks/verification/ap_operation_grant.yml", "scripts/check_ap_operation_grant.py",
    "checks/verification/rubric_key_separation.yml", "scripts/check_rubric_key_separation.py",
    "docs/verification-keying-model.md",
    # --- secure / student-final / companion / delivery substrate (Tranche 5C2a) ---
    "contracts/assessment_production/secure_variant_plan.yml",
    "contracts/assessment_production/student_final_candidate.yml",
    "contracts/assessment_production/instructor_companion_package.yml",
    "contracts/delivery/delivery_preparation_plan.yml",
    "contracts/delivery/delivery_package_manifest.yml",
    "runbooks/assessment_production/prepare_secure_variants.yml",
    "runbooks/assessment_production/prepare_student_final.yml",
    "runbooks/assessment_production/assemble_instructor_companion.yml",
    "runbooks/assessment_production/prepare_delivery.yml",
    "checks/assessment_production/secure_variant_boundary.yml", "scripts/check_secure_variant_boundary.py",
    "checks/assessment_production/student_final_boundary.yml", "scripts/check_student_final_boundary.py",
    "checks/assessment_production/instructor_companion_separation.yml", "scripts/check_instructor_companion_separation.py",
    "checks/delivery/delivery_preparation.yml", "scripts/check_delivery_preparation.py",
    "docs/secure-delivery-model.md",
    # --- assessment PDF style + rendered pagination/layout (Tranche 5C2b) ---
    "template_profiles/assessment_pdf_style.department_standard.yml",
    "template_profiles/assessment_pdf_style.compact_exam.yml",
    "template_profiles/assessment_pdf_style.guided_worksheet_lab.yml",
    "template_profiles/assessment_pdf_style.analytic_brief.yml",
    "contracts/assessment_production/assessment_pdf_layout_evidence.yml",
    "checks/assessment_production/pdf_pagination_layout.yml", "scripts/check_pdf_pagination.py",
    "scripts/_pdf_render.py", "examples/assessment_pdf_fixtures/body.tex",
    "examples/assessment_pdf_fixtures/body_bad.tex", "docs/assessment-pdf-style-model.md",
    # --- Release Review seam (Tranche 5D) ---
    "contracts/shared/release_review_evidence_bundle.yml", "contracts/shared/qa_report.yml",
    "contracts/shared/accessibility_report.yml", "contracts/shared/release_checklist.yml",
    "runbooks/review/release_review.yml",
    "checks/shared/qa_report_structure.yml", "scripts/check_qa_report_structure.py",
    "checks/shared/accessibility_report_structure.yml", "scripts/check_accessibility_report_structure.py",
    "checks/shared/release_checklist_structure.yml", "scripts/check_release_checklist_structure.py",
    "checks/shared/release_gate_status_consistency.yml", "scripts/check_release_gate_status_consistency.py",
    "checks/shared/release_review_evidence_bundle.yml", "scripts/check_release_review_evidence_bundle.py",
    "docs/release-review-model.md",
    # --- current operational-migration status classifier ---
    "migration/operational-migration-status.yml", "checks/migration/operational_migration_status.yml",
    "scripts/check_operational_migration_status.py",
    # --- Format and Course Consistency Polish tool family (page-anatomy analyzer) ---
    "controls/policy/polish_format_consistency.yml", "runbooks/polish/polish_format_consistency.yml",
    "contracts/polish/polish_structural_observation.yml",
    "contracts/polish/polish_format_consistency_operation.yml",
    "contracts/authoring/course_family_page_profile.yml",
    "checks/polish/course_family_page_profile.yml", "scripts/check_course_family_page_profile.py",
    "scripts/polish_page_anatomy.py", "scripts/polish_profile_eval.py",
    "scripts/polish_format_consistency.py", "scripts/validate_v3_format_consistency.py",
    "template_profiles/course_family_page_anatomy.reading_guide_unit_note.yml",
    "template_profiles/course_family_page_anatomy.synthetic_contrast_family.yml",
    "docs/format-consistency-model.md",
    "docs/polish-closure-model.md",
    # --- Assessment Draft kernel v0.1 (2026-08-10) ---
    "contracts/assessment_production/assessment_draft_plan.yml",
    "contracts/assessment_production/assessment_draft_approval.yml",
    "contracts/assessment_production/assessment_draft_source.yml",
    "contracts/assessment_production/assessment_draft_runtime_records.yml",
    "runbooks/assessment_production/assessment_draft.yml",
    "checks/assessment_production/assessment_draft_plan_structure.yml",
    "scripts/check_assessment_draft_plan_structure.py",
    "checks/assessment_production/assessment_draft_approval_structure.yml",
    "scripts/check_assessment_draft_approval_structure.py",
    "checks/assessment_production/assessment_draft_package.yml",
    "scripts/check_assessment_draft_package.py",
    "scripts/_assessment_draft.py", "scripts/_assessment_draft_content.py",
    "scripts/validate_v3_assessment_draft.py",
    "template_profiles/assessment_pdf_style.course_handout_standard.yml",
    "template_profiles/assessment_document_anatomy.problem_set.yml",
    "template_profiles/assessment_document_anatomy.quiz_exam.yml",
    "template_profiles/assessment_document_anatomy.guided_worksheet.yml",
    "template_profiles/assessment_document_anatomy.analytic_project_brief.yml",
    "decisions/assessment_production/assessment_draft_default_epoch.2026-08-10.yml",
    "decisions/assessment_production/assessment_draft_current_default.yml",
    "docs/assessment-draft-model.md",
    # --- Assessment Program v0.1 (2026-08-16): the course-program workflow ---
    "contracts/assessment_production/assessment_program_plan.yml",
    "contracts/assessment_production/assessment_program_approval.yml",
    "contracts/assessment_production/assessment_program_package.yml",
    "runbooks/assessment_production/assessment_program.yml",
    "checks/assessment_production/assessment_program_plan_structure.yml",
    "scripts/check_assessment_program_plan_structure.py",
    "checks/assessment_production/assessment_program_approval_structure.yml",
    "scripts/check_assessment_program_approval_structure.py",
    "checks/assessment_production/assessment_program_package.yml",
    "scripts/check_assessment_program_package.py",
    "scripts/_assessment_program.py",
    "scripts/_assessment_program_cadence.py",
    "scripts/_assessment_program_doctrine.py",
    "scripts/validate_v3_assessment_program.py",
    # --- CANDIDATE (CURR-ASSESSMENT-GUIDE-METADATA-V01-001, 2026-09-12): the AP-owned guide
    # planning export and its dedicated validator ---
    "contracts/assessment_production/assessment_program_guide_planning_export.yml",
    "checks/assessment_production/assessment_program_guide_planning_export.yml",
    "scripts/_assessment_program_guide_export.py",
    "scripts/check_assessment_program_guide_planning_export.py",
    "scripts/validate_v3_assessment_guide_metadata.py",
    "examples/assessment_guide_metadata_fixtures/schedule.stat20100_break_term.yml",
    "template_profiles/assessment_document_anatomy.exit_ticket.yml",
    "template_profiles/assessment_document_anatomy.quiz_compact.yml",
    "decisions/assessment_production/assessment_draft_default_epoch.2026-08-16.yml",
    "decisions/assessment_production/assessment_program_kernel_v01.yml",
    "docs/assessment-program-model.md",
    # --- Weekly Instructor Guide kernel v0.1 CANDIDATE (2026-08-21, operating-session proposal,
    # mission CURR-WEEKLY-INSTRUCTOR-GUIDE-KERNEL-V01-001; synthetic-only, unactivated) ---
    "controls/policy/weekly_instructor_guide.yml",
    "decisions/instructor_guide/weekly_instructor_guide_kernel_v01_proposal.yml",
    "docs/weekly-instructor-guide-model.md",
    "contracts/authoring/weekly_instructor_guide_plan.yml",
    "contracts/authoring/weekly_instructor_guide_approval.yml",
    "contracts/authoring/weekly_instructor_guide_document.yml",
    "contracts/authoring/weekly_instructor_guide_assessment_projection.yml",
    "contracts/authoring/weekly_instructor_guide_package.yml",
    "contracts/authoring/weekly_instructor_guide_runtime_records.yml",
    "checks/authoring/weekly_instructor_guide_plan_structure.yml",
    "checks/authoring/weekly_instructor_guide_approval_structure.yml",
    "checks/authoring/weekly_instructor_guide_document.yml",
    "checks/authoring/weekly_instructor_guide_assessment_projection.yml",
    "checks/authoring/weekly_instructor_guide_package.yml",
    "scripts/check_weekly_instructor_guide_plan_structure.py",
    "scripts/check_weekly_instructor_guide_approval_structure.py",
    "scripts/check_weekly_instructor_guide_document.py",
    "scripts/check_weekly_instructor_guide_assessment_projection.py",
    "scripts/check_weekly_instructor_guide_package.py",
    "runbooks/authoring/weekly_instructor_guide.yml",
    "template_profiles/instructor_guide.weekly_guide.yml",
    "scripts/_weekly_instructor_guide.py",
    "scripts/validate_v3_weekly_instructor_guide.py",
    "examples/weekly_instructor_guide_fixtures/course_sources/syllabus.md",
    "examples/weekly_instructor_guide_fixtures/course_sources/schedule.yml",
    "examples/weekly_instructor_guide_fixtures/public_course/week05-comparing-groups.md",
    "examples/weekly_instructor_guide_fixtures/public_course/index.md",
    "examples/weekly_instructor_guide_fixtures/instructor_input/teaching_decisions.yml",
    "examples/weekly_instructor_guide_fixtures/projections/projection.week05.clean.yml",
    "examples/weekly_instructor_guide_fixtures/projections/projection.not_applicable.clean.yml",
    "examples/weekly_instructor_guide_fixtures/plan.weekly_guide.request.yml",
    "examples/weekly_instructor_guide_fixtures/guide_document.week05.yml",
    # --- V01-002 corrective additions ---
    "contracts/authoring/weekly_instructor_guide_profile.yml",
    "contracts/authoring/weekly_instructor_guide_schedule.yml",
    "contracts/authoring/weekly_instructor_guide_instructor_input.yml",
    "checks/authoring/weekly_instructor_guide_profile.yml",
    "checks/authoring/weekly_instructor_guide_schedule.yml",
    "checks/authoring/weekly_instructor_guide_instructor_input.yml",
    "checks/authoring/weekly_instructor_guide_runtime_records.yml",
    "scripts/check_weekly_instructor_guide_profile.py",
    "scripts/check_weekly_instructor_guide_schedule.py",
    "scripts/check_weekly_instructor_guide_instructor_input.py",
    "scripts/check_weekly_instructor_guide_runtime_records.py",
    # --- V01-003 product-reconciliation additions ---
    "contracts/authoring/weekly_instructor_guide_print_profile.yml",
    "contracts/authoring/weekly_instructor_guide_extra_problems.yml",
    "checks/authoring/weekly_instructor_guide_print_profile.yml",
    "checks/authoring/weekly_instructor_guide_extra_problems.yml",
    "scripts/check_weekly_instructor_guide_print_profile.py",
    "scripts/check_weekly_instructor_guide_extra_problems.py",
    "scripts/_weekly_instructor_guide_screens.py",
    "template_profiles/instructor_guide.weekly_guide_print.yml",
    "examples/weekly_instructor_guide_fixtures/problems/problems.week05.clean.yml",
    # --- V01-019 normal-path activation (2026-08-28): the owner/default authority ---
    "contracts/authoring/weekly_instructor_guide_default_authority.yml",
    "checks/authoring/weekly_instructor_guide_default_authority.yml",
    "scripts/check_weekly_instructor_guide_default_authority.py",
    "decisions/instructor_guide/weekly_instructor_guide_default_epoch.2026-08-28.yml",
    "decisions/instructor_guide/weekly_instructor_guide_current_default.yml",
]
for r in REQUIRED:
    if not os.path.exists(rp(r)):
        err("missing required foundation file: %s" % r)


# --- source-file inventory ----------------------------------------------------------------------
# A SOURCE file is a file this repository authors. GENERATED and IGNORED output (a Quarto `_site/`
# render, `__pycache__`, durable `_state/`) is not source and owes no provenance row. The exclusion set
# is therefore READ FROM `.gitignore` rather than hand-maintained here: a hand-maintained tuple silently
# diverged from `.gitignore` and let one untracked render dump (`.authoring-render-stage-debug/_site/`,
# 1426 files) fail this validator — and, because `foundation` is the obliged validator for 22 of the 25
# governance surfaces, report every governed surface as unmet at once.
#
# `.gitignore` is TRACKED, so this works identically in the live tree and in a cold `git archive` export
# (no `.git` directory is consulted). The rule is truthful in one direction only — ignored means "not
# source" — and the reverse is GUARDED below: an ignore pattern may never exclude a file that
# `migration/provenance.v3.yml` declares, so `.gitignore` can never be used to hide a governed record.
def _translate(pat):
    """Translate one .gitignore glob into a regex body: `**` crosses `/`, `*`/`?` do not."""
    i, n, out = 0, len(pat), []
    while i < n:
        c = pat[i]
        if c == "*":
            if pat[i:i + 2] == "**":
                out.append(".*")
                i += 2
                if i < n and pat[i] == "/":
                    i += 1  # `**/` — the `.*` already spans the separator
            else:
                out.append("[^/]*")
                i += 1
        elif c == "?":
            out.append("[^/]")
            i += 1
        else:
            out.append(re.escape(c))
            i += 1
    return "".join(out)


class IgnoreRules:
    """The `.gitignore` subset this repository actually uses. A `!` negation is REFUSED rather than
    silently mis-applied — re-including a path would make "ignored" stop meaning "not source"."""

    def __init__(self, text):
        self.rules = []
        for raw in text.splitlines():
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            if line.startswith("!"):
                err("unsupported negated .gitignore pattern (the provenance walk cannot honor it): %s" % line)
                continue
            dir_only = line.endswith("/")
            pat = line.rstrip("/")
            anchored = pat.startswith("/") or "/" in pat.lstrip("/")
            self.rules.append((re.compile(_translate(pat.lstrip("/")) + r"\Z"), dir_only, anchored))

    def matches(self, rel, is_dir):
        base = rel.rsplit("/", 1)[-1]
        for rx, dir_only, anchored in self.rules:
            if dir_only and not is_dir:
                continue
            if rx.match(rel if anchored else base):
                return True
        return False


IGNORE = IgnoreRules(read_text(".gitignore"))


def source_files():
    out = []
    for dirpath, dirnames, filenames in os.walk(ROOT):
        reld = os.path.relpath(dirpath, ROOT).replace(os.sep, "/")
        reld = "" if reld == "." else reld + "/"
        dirnames[:] = [d for d in dirnames
                       if d != ".git" and not IGNORE.matches(reld + d, True)]
        for fn in filenames:
            rel = reld + fn
            if rel == ".git":
                continue  # a linked git worktree records .git as a pointer FILE, not a directory
            if IGNORE.matches(rel, False):
                continue
            out.append(rel)
    return sorted(out)


SRC = source_files()


# --- 1b. every governance YAML PARSES -------------------------------------------------------------
# A governance record nobody parses is not evidence. Two tracked migration audits
# (final-/followup-semantic-migration-audit.yml) sat committed and MALFORMED, and one of them is cited by
# migration/proof-3-authorization.md as the evidence that unlocked a proof — an authorization resting on a
# file no tool could read. Nothing caught it because the resolver parses only contracts/ (a malformed
# contract there once made every runbook in the repository unresolvable) and nothing parsed migration/.
# This walks every governed surface and fails on the first unparseable record, so "cited as evidence"
# and "machine-readable" cannot drift apart again.
for _surface in ("controls", "control_profiles", "contracts", "checks", "runbooks", "registries",
                 "template_profiles", "decisions", "migration"):
    _sdir = rp(_surface)
    if not os.path.isdir(_sdir):
        continue
    for _dp, _dn, _fns in os.walk(_sdir):
        _dn[:] = [d for d in _dn if d != "__pycache__"]
        for _fn in sorted(_fns):
            if not _fn.endswith((".yml", ".yaml")):
                continue
            _rel = os.path.relpath(os.path.join(_dp, _fn), ROOT).replace(os.sep, "/")
            try:
                load_yaml(_rel)
            except yaml.YAMLError as _e:
                _mk = getattr(_e, "problem_mark", None)
                err("governance record does not parse (line %s): %s — %s"
                    % (_mk.line + 1 if _mk else "?", _rel, getattr(_e, "problem", _e)))


# --- 2. provenance covers every source file -----------------------------------------------------
prov = load_yaml("migration/provenance.v3.yml") or {}
prov_entries = {e["path"]: e for e in (prov.get("files") or []) if isinstance(e, dict) and "path" in e}
for rel in SRC:
    e = prov_entries.get(rel)
    if e is None:
        err("provenance missing for source file: %s" % rel)
        continue
    if not (e.get("v3_native") or e.get("source")):
        err("provenance entry lacks a source or v3_native flag: %s" % rel)
    if not e.get("disposition"):
        err("provenance entry lacks a disposition: %s" % rel)
for p in prov_entries:
    if not os.path.exists(rp(p)):
        err("provenance lists a non-existent file: %s" % p)

# GUARD (the reverse direction): honoring `.gitignore` above means "ignored => not source". That is only
# safe while the converse cannot be abused. A declared-source file that an ignore pattern would exclude
# is a governed record being HIDDEN from its own validator, so it is an error here rather than a silent
# shrink of SRC. This is what keeps the exclusion rule from becoming a way to make findings disappear.
for p in sorted(prov_entries):
    if IGNORE.matches(p, False) or any(IGNORE.matches("/".join(p.split("/")[:i + 1]), True)
                                       for i in range(len(p.split("/")) - 1)):
        err("a .gitignore pattern excludes a provenance-declared source file (governed records may not "
            "be hidden from the provenance walk): %s" % p)


# --- 3. run grammar: purpose polish, two-owner lane enum, no ACTIVE refine/refinement ------------
def grammar_line(text, key):
    for line in text.splitlines():
        s = line.strip()
        if s.startswith(key + ":") and "|" in s:
            return s.split("#", 1)[0]  # strip inline comment (prose may mention retired terms)
    return None


voc = read_text("docs/vocabulary.md")
pl = grammar_line(voc, "purpose")
ll = grammar_line(voc, "lane")
if not pl or "polish" not in pl:
    err("vocabulary purpose enum missing 'polish'")
if pl and re.search(r"\brefine\b", pl):
    err("vocabulary purpose enum still lists the retired 'refine'")
if not ll:
    err("vocabulary lane enum not found")
else:
    if "authoring" not in ll or "assessment_production" not in ll:
        err("vocabulary lane enum missing the two owner lanes")
    if "refinement" in ll:
        err("vocabulary lane enum still lists the retired 'refinement'")


# --- 4/5. records well-formed; no retired semantics in run_attributes ----------------------------
def check_record(relpath, kind):
    d = load_yaml(relpath)
    if not isinstance(d, dict):
        err("record is not a mapping: %s" % relpath)
        return None
    if not d.get("id"):
        err("record missing id: %s" % relpath)
    if d.get("kind") != kind:
        err("record kind is not '%s': %s" % (kind, relpath))
    pv = d.get("provenance")
    if not (isinstance(pv, dict) and (pv.get("v3_native") or pv.get("v2_source"))):
        err("record missing provenance source/v3_native: %s" % relpath)
    return d


for c in ("controls/policy/polish_change_envelope.yml", "controls/policy/polish_route_and_disposition.yml"):
    check_record(c, "policy_control")
for c, k in (("controls/boundary/public_private_lms_boundary.yml", "boundary_control"),
             ("controls/release/human_release_authority.yml", "release_control"),
             ("controls/source/source_authority.yml", "source_authority"),
             ("controls/accessibility/rendered_accessibility_review.yml", "accessibility_control"),
             ("controls/policy/narrative_charter_wins.yml", "policy_control")):
    check_record(c, k)
check_record("contracts/shared/control_profile.yml", "artifact_contract")
check_record("control_profiles/base_invariant.yml", "control_profile")
for c in ("contracts/intake/course_brief.yml", "contracts/intake/course_charter.yml",
          "contracts/intake/derived_course_model.yml", "contracts/intake/production_strategy.yml",
          "contracts/intake/source_authority_map.yml"):
    check_record(c, "artifact_contract")
_intake = check_record("runbooks/intake/intake_diagnose.yml", "runbook")
if _intake:
    _ra = _intake.get("run_attributes") or {}
    if _ra.get("purpose") != "diagnose":
        err("intake_diagnose purpose must be 'diagnose' (found %r)" % _ra.get("purpose"))
    if _ra.get("lane") != "authoring":
        err("intake_diagnose lane must be 'authoring' (found %r)" % _ra.get("lane"))
    if _intake.get("runnable") is not True:
        err("intake_diagnose must be active (runnable: true)")
    if _intake.get("lifecycle") != "active":
        err("intake_diagnose lifecycle must be active")

# --- Authoring shell/outline structural foundation (Tranche 4B1) ---
for c in ("contracts/authoring/course_site_shell.yml", "contracts/authoring/course_navigation.yml",
          "contracts/authoring/public_syllabus_stub.yml", "contracts/authoring/assessment_plan_public_outline.yml"):
    check_record(c, "artifact_contract")
for c in ("contracts/authoring/authoring_execution_request.yml",
          "contracts/authoring/authoring_runtime_receipt.yml"):
    check_record(c, "artifact_contract")
check_record("controls/profile/course_site_family_profile.yml", "course_profile")
check_record("controls/assessment/assessment_before_lessons.yml", "assessment_control")
for c, k in (("contracts/authoring/week_plan.yml", "artifact_contract"),
             ("contracts/authoring/visual_plan.yml", "artifact_contract"),
             ("contracts/authoring/public_course_page.yml", "artifact_contract"),
             ("controls/pedagogy/worked_examples_cognitive_load.yml", "pedagogy_pattern"),
             ("controls/pedagogy/multiple_representations_visual_reasoning.yml", "pedagogy_pattern"),
             # --- Authoring advanced visual + executable-evidence layer (Tranche 4B2b) ---
             ("controls/pedagogy/statistics_visual_argument_standard.yml", "pedagogy_pattern"),
             ("contracts/authoring/executable_claims_evidence.yml", "artifact_contract")):
    check_record(c, k)
for rb, purp in (("runbooks/authoring/author_course_shell.yml", "author"),
                 ("runbooks/authoring/author_public_assessment_outline.yml", "assess"),
                 ("runbooks/authoring/author_week_slice.yml", "author")):
    _d = check_record(rb, "runbook")
    if _d:
        _ra = _d.get("run_attributes") or {}
        if _ra.get("purpose") != purp:
            err("%s purpose must be %r (found %r)" % (rb, purp, _ra.get("purpose")))
        if _ra.get("lane") != "authoring":
            err("%s lane must be 'authoring' (found %r)" % (rb, _ra.get("lane")))
        if _d.get("runnable") is not True:
            err("%s must be active (runnable: true)" % rb)
        if _d.get("lifecycle") != "active":
            err("%s lifecycle must be active" % rb)
# --- Assessment Production core (Tranche 5B): 7 contracts + the active operator-guided AP runbook ---
for c in ("contracts/assessment_production/ap_production_plan.yml",
          "contracts/assessment_production/private_content_access_grant.yml",
          "contracts/assessment_production/assessment_production_card.yml",
          "contracts/assessment_production/ap_student_draft.yml",
          "contracts/assessment_production/ap_package_manifest.yml",
          "contracts/assessment_production/ap_package_review_checklist.yml",
          "contracts/assessment_production/ap_private_package.yml"):
    check_record(c, "artifact_contract")
for c in ("contracts/assessment_production/ap_private_draft_execution_request.yml",
          "contracts/assessment_production/ap_private_draft_runtime_receipt.yml"):
    check_record(c, "artifact_contract")
for c in ("contracts/assessment_production/assessment_private_review_render_request.yml",
          "contracts/assessment_production/assessment_private_review_render_receipt.yml"):
    check_record(c, "artifact_contract")
_ap = check_record("runbooks/assessment_production/produce_private_package.yml", "runbook")
if _ap:
    _ra = _ap.get("run_attributes") or {}
    if _ra.get("purpose") != "assess":
        err("produce_private_package purpose must be 'assess' (found %r)" % _ra.get("purpose"))
    if _ra.get("lane") != "assessment_production":
        err("produce_private_package lane must be 'assessment_production' (found %r)" % _ra.get("lane"))
    if _ra.get("authorization") != "produce_private":
        err("produce_private_package authorization must be 'produce_private' (found %r)" % _ra.get("authorization"))
    if _ra.get("target_surface") != "private":
        err("produce_private_package target_surface must be 'private' (found %r)" % _ra.get("target_surface"))
    if _ap.get("runnable") is not True:
        err("produce_private_package must be active (runnable: true)")
    if _ap.get("lifecycle") != "active":
        err("produce_private_package lifecycle must be active")
_ap_core = check_record("runbooks/assessment_production/produce_private_drafts_core.yml", "runbook")
if _ap_core:
    _ra = _ap_core.get("run_attributes") or {}
    for _field, _value in (("purpose", "assess"), ("lane", "assessment_production"),
                           ("authorization", "produce_private"), ("target_surface", "private")):
        if _ra.get(_field) != _value:
            err("produce_private_drafts_core %s must be %r (found %r)" % (_field, _value, _ra.get(_field)))
    if _ap_core.get("runnable") is not True or _ap_core.get("lifecycle") != "active":
        err("produce_private_drafts_core must be active and runnable")
    if _ap_core.get("execution_classification") != "autonomous_executor":
        err("produce_private_drafts_core must declare execution_classification autonomous_executor")
    if not os.path.exists(rp("scripts/assessment_production_cli.py")):
        err("produce_private_drafts_core executor script is missing")
_ap_review = check_record("runbooks/assessment_production/render_synthetic_private_review_pdf.yml", "runbook")
if _ap_review:
    _ra = _ap_review.get("run_attributes") or {}
    for _field, _value in (("purpose", "assess"), ("lane", "assessment_production"),
                           ("authorization", "produce_private"), ("target_surface", "private")):
        if _ra.get(_field) != _value:
            err("render_synthetic_private_review_pdf %s must be %r (found %r)" % (_field, _value, _ra.get(_field)))
    if _ap_review.get("runnable") is not True or _ap_review.get("lifecycle") != "active":
        err("render_synthetic_private_review_pdf must be active and runnable")
    if _ap_review.get("execution_classification") != "autonomous_executor":
        err("render_synthetic_private_review_pdf must declare execution_classification autonomous_executor")
    if _ap_review.get("required_template_profiles") != [{"template_kind": "assessment_pdf_style", "surface": "private"}]:
        err("render_synthetic_private_review_pdf must require exactly one assessment_pdf_style/private profile slot")
    if _ap_review.get("runtime_command") != "scripts/assessment_production_cli.py render-synthetic-private-review":
        err("render_synthetic_private_review_pdf runtime_command is wrong")
check_record("checks/assessment_production/assessment_private_review_render.yml", "check")
# --- correctness / verification / keying substrate (Tranche 5C1): the correctness control + 7 contracts +
# the active operator-guided verify/key runbook ---
check_record("controls/correctness/verification_record_key_audit_trail.yml", "correctness_control")
for c in ("contracts/verification/verification_record.yml", "contracts/verification/verification_key_audit_trail.yml",
          "contracts/verification/verification_batch.yml", "contracts/verification/verification_queue.yml",
          "contracts/verification/answer_key_candidate.yml", "contracts/verification/rubric_candidate.yml",
          "contracts/verification/ap_operation_grant.yml"):
    check_record(c, "artifact_contract")
_vk = check_record("runbooks/assessment_production/verify_and_key.yml", "runbook")
if _vk:
    _ra = _vk.get("run_attributes") or {}
    if _ra.get("purpose") != "assess":
        err("verify_and_key purpose must be 'assess' (found %r)" % _ra.get("purpose"))
    if _ra.get("lane") != "assessment_production":
        err("verify_and_key lane must be 'assessment_production' (found %r)" % _ra.get("lane"))
    if _ra.get("authorization") != "produce_private":
        err("verify_and_key authorization must be 'produce_private' (found %r)" % _ra.get("authorization"))
    if _ra.get("target_surface") != "private":
        err("verify_and_key target_surface must be 'private' (found %r)" % _ra.get("target_surface"))
    if _vk.get("runnable") is not True:
        err("verify_and_key must be active (runnable: true)")
    if _vk.get("lifecycle") != "active":
        err("verify_and_key lifecycle must be active")
# --- secure / student-final / companion / delivery substrate (Tranche 5C2a): 5 contracts + 4 active operator-guided runbooks ---
for c in ("contracts/assessment_production/secure_variant_plan.yml",
          "contracts/assessment_production/student_final_candidate.yml",
          "contracts/assessment_production/instructor_companion_package.yml",
          "contracts/delivery/delivery_preparation_plan.yml",
          "contracts/delivery/delivery_package_manifest.yml"):
    check_record(c, "artifact_contract")
for rb in ("runbooks/assessment_production/prepare_secure_variants.yml",
           "runbooks/assessment_production/prepare_student_final.yml",
           "runbooks/assessment_production/assemble_instructor_companion.yml",
           "runbooks/assessment_production/prepare_delivery.yml"):
    _d = check_record(rb, "runbook")
    if _d:
        _ra = _d.get("run_attributes") or {}
        if _ra.get("purpose") != "assess":
            err("%s purpose must be 'assess' (found %r)" % (rb, _ra.get("purpose")))
        if _ra.get("lane") != "assessment_production":
            err("%s lane must be 'assessment_production' (found %r)" % (rb, _ra.get("lane")))
        if _ra.get("authorization") != "produce_private":
            err("%s authorization must be 'produce_private' (found %r)" % (rb, _ra.get("authorization")))
        if _ra.get("target_surface") != "private":
            err("%s target_surface must be 'private' (found %r)" % (rb, _ra.get("target_surface")))
        if _d.get("runnable") is not True:
            err("%s must be active (runnable: true)" % rb)
        if _d.get("lifecycle") != "active":
            err("%s lifecycle must be active" % rb)
# --- assessment PDF layout evidence contract (Tranche 5C2b) ---
check_record("contracts/assessment_production/assessment_pdf_layout_evidence.yml", "artifact_contract")
# --- Release Review seam (Tranche 5D): 4 contracts + the non-runnable, lane-less review runbook ---
for c in ("contracts/shared/release_review_evidence_bundle.yml", "contracts/shared/qa_report.yml",
          "contracts/shared/accessibility_report.yml", "contracts/shared/release_checklist.yml"):
    check_record(c, "artifact_contract")
_rr = check_record("runbooks/review/release_review.yml", "runbook")
if _rr:
    _ra = _rr.get("run_attributes") or {}
    if _ra.get("purpose") != "review":
        err("release_review purpose must be 'review' (found %r)" % _ra.get("purpose"))
    if _ra.get("lane") not in (None, "none"):
        err("release_review lane must be 'none' (a lane-less review phase; found %r)" % _ra.get("lane"))
    if _ra.get("authorization") != "draft":
        err("release_review authorization must be 'draft' (prepares release evidence; release is human-reserved; found %r)" % _ra.get("authorization"))
    if _ra.get("target_surface") != "private":
        err("release_review target_surface must be 'private' (found %r)" % _ra.get("target_surface"))
    if _rr.get("runnable") is not True:
        err("release_review must be active (runnable: true)")
    if _rr.get("lifecycle") != "active":
        err("release_review lifecycle must be active")
for c in ("contracts/polish/polish_workspace.yml", "contracts/polish/polish_findings_ledger.yml",
          "contracts/polish/polish_change_batch.yml"):
    check_record(c, "artifact_contract")
for c in ("contracts/polish/polish_structural_observation.yml",
          "contracts/polish/polish_format_consistency_operation.yml",
          "contracts/polish/polish_reinspection_link.yml",
          "contracts/authoring/course_family_page_profile.yml"):
    check_record(c, "artifact_contract")
check_record("controls/policy/polish_format_consistency.yml", "policy_control")
# --- Accessibility Readiness (Tranche II): doctrine control + read-only operation + activation-decision contracts ---
check_record("controls/policy/accessibility_readiness.yml", "policy_control")
for c in ("contracts/polish/polish_accessibility_readiness_operation.yml",
          "contracts/accessibility/artifact_accessibility_activation_decision.yml"):
    check_record(c, "artifact_contract")
# --- Instructor Guide PREPARE (implementation tranche): the operation spec, the produced guide, and the
# closed assessment projection. The doctrine control is checked by check:control_model via the suite.
for c in ("contracts/polish/polish_instructor_guide_operation.yml",
          "contracts/polish/instructor_meeting_guide.yml",
          "contracts/polish/instructor_guide_assessment_projection.yml"):
    check_record(c, "artifact_contract")
_fcp = check_record("template_profiles/course_family_page_anatomy.reading_guide_unit_note.yml",
                    "template_profile")
if _fcp and _fcp.get("template_kind") != "course_family_page_anatomy":
    err("the first real course-family profile does not declare template_kind: course_family_page_anatomy")
for rb in ("runbooks/polish/polish_inspect.yml", "runbooks/polish/polish_repair_authoring.yml",
           "runbooks/polish/polish_repair_assessment.yml",
           "runbooks/polish/polish_format_consistency.yml",
           "runbooks/polish/polish_accessibility_readiness.yml",
           # the family's first OWNER-SCOPED runbook (authoring on a private surface); named here so it
           # cannot silently escape the purpose/lane assertions below
           "runbooks/polish/polish_instructor_guide.yml"):
    d = check_record(rb, "runbook")
    if not d:
        continue
    ra = d.get("run_attributes") or {}
    lane = ra.get("lane")
    if lane is None:
        lane = "none"  # YAML may leave an unset/none lane; treat as lane-less inspection
    purpose = ra.get("purpose")
    if purpose != "polish":
        err("runbook purpose is not 'polish' (found %r): %s" % (purpose, rb))
    if purpose == "refine":
        err("runbook declares the retired 'refine' purpose: %s" % rb)
    if lane not in ("none", "authoring", "assessment_production"):
        err("runbook lane is invalid (found %r): %s" % (lane, rb))
    if lane == "refinement":
        err("runbook declares the retired 'refinement' lane: %s" % rb)


# --- current active-runbook execution classification -----------------------------------------------
# `runnable: true` means the resolver may select the procedure. It is not an executor claim: every active
# non-Polish runbook must say whether it is operator-guided or has a bounded autonomous command.
for _sub in ("intake", "authoring", "assessment_production", "review"):
    for _path in os.listdir(rp("runbooks", _sub)):
        if not _path.endswith(".yml"):
            continue
        _rel = os.path.join("runbooks", _sub, _path)
        _runbook = load_yaml(_rel) or {}
        if _runbook.get("runnable") is True and _runbook.get("lifecycle") == "active":
            _classification = _runbook.get("execution_classification")
            if _classification not in ("operator_guided", "autonomous_executor"):
                err("active runbook lacks a valid execution_classification: %s" % _rel)

# --- runbook GOVERNANCE SHAPE (every runbook, not a named subset) ---------------------------------
# The resolver enforces a runbook's declared governance by ITERATING these fields:
#   `for rc in (rbrec.get("governed_by") or []): if rc.split(":",1)[0] in ("policy","control"): ...`
# Iterating a YAML SCALAR yields single CHARACTERS, so a `governed_by: policy:x` written without a list
# dash silently required NOTHING — the record still reads as governed, the resolver still reports
# success, and nothing failed. That is the shape this block exists to make impossible. It is checked
# here, for every runbook in the tree, because a runbook is a governance record and there was no
# runbook-shape check anywhere: the 1:1:1 reconciliation guards the CHECK axis and had no counterpart
# on the RUNBOOK axis.
_LIST_FIELDS = ("governed_by", "produces", "checks", "required_inputs", "entry_conditions",
                "stop_conditions", "forbidden_actions", "human_reserved", "steps",
                "required_template_profiles")
_ID_PREFIXED = {"governed_by": ("policy", "control"), "produces": ("contract",), "checks": ("check",)}
for _sub in sorted(os.listdir(rp("runbooks"))):
    _subdir = rp("runbooks", _sub)
    if not os.path.isdir(_subdir):
        continue
    for _path in sorted(os.listdir(_subdir)):
        if not _path.endswith(".yml"):
            continue
        _rel = "runbooks/%s/%s" % (_sub, _path)
        _rb = load_yaml(_rel) or {}
        for _f in _LIST_FIELDS:
            if _f not in _rb or _rb.get(_f) is None:
                continue
            if not isinstance(_rb[_f], list):
                err("runbook field %r must be a LIST, not %s — a scalar here is iterated character by "
                    "character and silently enforces nothing: %s"
                    % (_f, type(_rb[_f]).__name__, _rel))
                continue
            for _entry in _rb[_f]:
                if _f in _ID_PREFIXED:
                    if not isinstance(_entry, str):
                        err("runbook %r entry must be an id string (got %s): %s"
                            % (_f, type(_entry).__name__, _rel))
                    elif _entry.split(":", 1)[0] not in _ID_PREFIXED[_f]:
                        err("runbook %r entry %r does not carry a %s prefix, so the resolver's gate "
                            "skips it: %s" % (_f, _entry, "/".join(_ID_PREFIXED[_f]), _rel))

# --- 6/7. registry: 1:1:1 for checks; every entry resolves; every record indexed -----------------
reg = load_yaml("registries/available_foundation.v3.yml") or {}
reg_checks = reg.get("checks") or []

check_record_files = []
for dirpath, _dirs, filenames in os.walk(rp("checks")):
    for fn in filenames:
        if fn.endswith(".yml"):
            check_record_files.append(os.path.relpath(os.path.join(dirpath, fn), ROOT).replace(os.sep, "/"))

execs = set()
for e in reg_checks:
    cp, ex = e.get("canonical_path"), e.get("executable")
    if not cp or not os.path.exists(rp(cp)):
        err("registry check canonical_path missing: %s" % cp)
    if not ex or not os.path.exists(rp(ex)):
        err("registry check executable missing: %s" % ex)
    if ex:
        execs.add(ex)
if not (len(reg_checks) == len(check_record_files) == len(execs)):
    err("1:1:1 identity broken: %d registry check entries, %d check records, %d distinct executables"
        % (len(reg_checks), len(check_record_files), len(execs)))

indexed = set()
for section in ("controls", "contracts", "runbooks", "checks", "template_profiles", "control_profiles"):
    for e in (reg.get(section) or []):
        cp = e.get("canonical_path")
        if not cp or not os.path.exists(rp(cp)):
            err("registry %s entry canonical_path missing: %s" % (section, cp))
        if cp:
            indexed.add(cp)

for sub in ("controls", "contracts", "runbooks", "checks", "template_profiles", "control_profiles"):
    for dirpath, _dirs, filenames in os.walk(rp(sub)):
        for fn in filenames:
            if fn.endswith(".yml"):
                rel = os.path.relpath(os.path.join(dirpath, fn), ROOT).replace(os.sep, "/")
                if rel not in indexed:
                    err("foundation record not indexed in the registry: %s" % rel)


# --- report -------------------------------------------------------------------------------------
print("=== curriculum-agent-v3 bootstrap integrity (read-only) ===")
print("root:", ROOT)
print("source files inventoried:", len(SRC))
print("foundation records: %d controls-checks-contracts-runbooks indexed" % len(indexed))
if ERRORS:
    print("RESULT: %d ERROR" % len(ERRORS))
    for e in ERRORS:
        print("  ERROR:", e)
    print("VERDICT: FAIL")
    sys.exit(1)
print("RESULT: 0 ERROR")
print("VERDICT: OK (foundation skeleton coherent)")
sys.exit(0)
