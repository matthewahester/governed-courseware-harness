#!/usr/bin/env python3
"""curriculum-agent-v3 — semantic-coverage migration governance (read-only). Exit 0 = clean.

Rejects:
  R1/R2  an active/pilot runbook with an unresolved contract/check/trace reference — i.e. an active
         operation governed only by a v2 record (a reference that resolves to no v3 canonical record);
  R3     a coverage entry that is incomplete_blocking WITH an active runtime dependency (runtime axis);
  R4     an unprovenanced migration-control file;
  R5     any operational proof beyond the authorized pilot while the new-operational-proof gate is locked;
  R6     a missing two-axis coverage_model, or an entry marked complete without real backing evidence.
It records runtime safety and migration closure SEPARATELY (a status label alone cannot establish migration
completion) and asserts the Assessment-Production runbooks are visibly active and lifecycle-consistent. Evidence, not
certification; writes nothing.
"""
import glob
import os
import re
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ID_TOKEN = re.compile(r"^(?:contract|control|policy|check|runbook):[a-z0-9_:]+$")
# FROZEN CEILING — the maximum set of operational proofs that may EVER be authorized. Widening
# migration_gates.authorized_proofs beyond this (locked OR unlocked) fails closed; adding a proof requires a
# reviewed change to this constant. polish_discovery_resumption added 2026-07-16 under Matt's explicit, narrow
# authorization (see migration/proof-3-authorization.md); ap_polish_proof_2 added 2026-07-16 under Matt's
# explicit authorization (see migration/proof-2-authorization.md). NO fourth proof is admitted.
AUTHORIZED_PROOFS = {"public_course_repair", "polish_discovery_resumption", "ap_polish_proof_2"}
ERRORS = []


def rp(*p):
    return os.path.join(ROOT, *p)


def load(rel):
    return yaml.safe_load(open(rp(rel), encoding="utf-8"))


def err(m):
    ERRORS.append(m)


def canonical_ids():
    ids = set()
    for sub in ("controls", "contracts", "runbooks", "checks"):
        for f in glob.glob(rp(sub, "**", "*.yml"), recursive=True):
            d = yaml.safe_load(open(f, encoding="utf-8"))
            if isinstance(d, dict) and d.get("id"):
                ids.add(d["id"])
    return ids


IDS = canonical_ids()


def _refs(d):
    out = set()
    for key in ("produces", "governed_by", "checks"):
        v = d.get(key)
        if isinstance(v, list):
            out.update(x for x in v if isinstance(x, str))
        elif isinstance(v, str):
            out.add(v)
    return {r for r in out if ID_TOKEN.match(r)}


def check_runbooks():
    for f in glob.glob(rp("runbooks", "**", "*.yml"), recursive=True):
        d = yaml.safe_load(open(f, encoding="utf-8"))
        name = os.path.relpath(f, ROOT).replace(os.sep, "/")
        runnable = d.get("runnable", True)
        refs = _refs(d)
        if runnable is False:
            for r in refs:
                if r not in IDS:
                    err("deferred runbook %s references unresolved %s" % (name, r))
            continue
        for r in refs:
            if r not in IDS:
                err("ACTIVE/pilot runbook %s has an unresolved or v2-only reference: %s" % (name, r))
    # polish_repair_assessment is NO LONGER in this list: it is the authorized ap_polish_proof_2 proof-gated
    # PILOT (runnable + proof_pilot). Its safe activation is enforced by the resolver (proof_pilot + a recorded,
    # authorized proof_id) + the proof-gate ceiling, not by a blanket non-runnable requirement.
    # The AP-owned Polish repair runbook must be EITHER visibly non-runnable OR a proof-gated PILOT bound to an
    # authorized proof — it may NEVER be an ungated runnable assessment_production/private produce_private write
    # path. This pins the pilot: dropping proof_pilot while keeping runnable:true fails closed here.
    pap = rp("runbooks", "polish", "polish_repair_assessment.yml")
    if os.path.exists(pap):
        d = yaml.safe_load(open(pap, encoding="utf-8"))
        if d.get("runnable") is not False:
            pilot = d.get("proof_pilot")
            if not pilot:
                err("polish_repair_assessment is runnable but carries no proof_pilot (an ungated AP/private write path)")
            elif pilot not in AUTHORIZED_PROOFS:
                err("polish_repair_assessment proof_pilot %r is not in the frozen authorized-proof ceiling" % pilot)
    # Intake, Authoring, Release Review, and Assessment Production are active after the v3 transition.
    # AP is resolver-selectable and operator-guided; named private grants remain the execution authority.
    for rel, label in ((("runbooks", "assessment_production", "produce_private_package.yml"), "produce_private_package"),
                       (("runbooks", "assessment_production", "verify_and_key.yml"), "verify_and_key"),
                       (("runbooks", "assessment_production", "prepare_secure_variants.yml"), "prepare_secure_variants"),
                       (("runbooks", "assessment_production", "prepare_student_final.yml"), "prepare_student_final"),
                       (("runbooks", "assessment_production", "assemble_instructor_companion.yml"), "assemble_instructor_companion"),
                       (("runbooks", "assessment_production", "prepare_delivery.yml"), "prepare_delivery")):
        p = rp(*rel)
        if os.path.exists(p):
            d = yaml.safe_load(open(p, encoding="utf-8"))
            if d.get("runnable") is not True:
                err("%s must be visibly active (runnable: true)" % label)
            if d.get("lifecycle") != "active":
                err("%s lifecycle must be active" % label)


RUNTIME_VALUES = {"safe", "blocking"}
CLOSURE_VALUES = {"complete", "required", "not_required"}
OBLIGATION_CLASSES = {"retained_v2_obligation", "v3_native_capability", "runtime_proof_or_executor"}
# KNOWN-DEFERRED retained obligations that MUST stay migration_closure=required until each grows its OWN backing
# block. check_completion_evidence verifies backing only for a hardcoded allowlist, so without this pin a
# relabel of one of these to a completion status would silently drop it from the required set (fail-open toward
# a false CLOSED). Remove a name here ONLY together with authoring its backing block.
# Every retained migration family is now homed; no family is pinned as expected-required. (Migration COMPLETION
# still requires the separate final migration-completeness audit + the proof-gate unlock ceremony — those are
# NOT semantic-coverage families and the new-operational-proof gate stays locked regardless of this set.)
EXPECTED_REQUIRED = set()
CLOSURE_SUMMARY = {}


def _active_yes(e):
    return str(e.get("active_dependency", "")).strip().lower().startswith("yes")


def _runtime_safety(e):
    # runtime axis: does an active op FAIL/leak without it? default blocking iff incomplete_blocking + active
    if e.get("runtime_safety"):
        return e["runtime_safety"]
    return "blocking" if (e.get("status") == "incomplete_blocking" and _active_yes(e)) else "safe"


def _migration_closure(e):
    # closure axis: is a v3 home REQUIRED before migration may be declared complete? (independent of runtime)
    if e.get("migration_closure"):
        return e["migration_closure"]
    # obligation-class axis (Tranche 5A): a v3-native invention or a future runtime proof/executor is never a
    # v2 semantic-migration obligation, so it defaults not_required.
    if e.get("obligation_class") in ("v3_native_capability", "runtime_proof_or_executor"):
        return "not_required"
    s = e.get("status")
    if s in ("complete", "complete_by_consolidation"):
        return "complete"
    if s == "retired_with_reason":
        return "not_required"
    return "required"


def check_coverage():
    cov = load("migration/v2-v3-semantic-coverage.yml")
    req = {"v2_source", "retained_semantic_obligation", "v3_home", "disposition", "evidence",
           "status", "active_dependency", "blocking_reason", "recommended_next_action"}
    valid = {"complete", "complete_by_consolidation", "retired_with_reason", "deferred_nonblocking",
             "incomplete_blocking", "unclear_human_decision"}
    # the two-axis coverage model must be DECLARED — runtime safety and migration closure are recorded
    # separately, so a status label alone cannot establish migration completion.
    cm = cov.get("coverage_model") or {}
    for axis in ("runtime_safety", "migration_closure", "obligation_class"):
        sub = cm.get(axis) or {}
        if not (sub.get("meaning") and sub.get("values")):
            err("coverage_model missing axis definition: %s" % axis)
    required_families, closed = [], True
    for e in cov.get("coverage", []):
        eid = e.get("id")
        miss = req - set(e)
        if miss:
            err("coverage entry %s missing fields %s" % (eid, sorted(miss)))
        if e.get("status") not in valid:
            err("coverage entry %s invalid status %r" % (eid, e.get("status")))
        if "runtime_safety" in e and e["runtime_safety"] not in RUNTIME_VALUES:
            err("coverage entry %s invalid runtime_safety %r" % (eid, e.get("runtime_safety")))
        if "migration_closure" in e and e["migration_closure"] not in CLOSURE_VALUES:
            err("coverage entry %s invalid migration_closure %r" % (eid, e.get("migration_closure")))
        # obligation-class axis (Tranche 5A): a runtime proof/executor may NEVER be migration_closure=required
        # (that would conflate a future demonstration/engine with a retained v2 semantic obligation).
        if "obligation_class" in e and e["obligation_class"] not in OBLIGATION_CLASSES:
            err("coverage entry %s invalid obligation_class %r" % (eid, e.get("obligation_class")))
        if e.get("obligation_class") == "runtime_proof_or_executor" and e.get("migration_closure") == "required":
            err("coverage entry %s is a runtime_proof_or_executor but migration_closure=required (a future "
                "proof/executor may not block semantic migration)" % eid)
        # an explicit migration_closure=complete override may NOT assert closure on a non-completion status —
        # so a relabel/override cannot claim migration-closed without a completion status the backing check reads.
        if e.get("migration_closure") == "complete" and e.get("status") not in ("complete", "complete_by_consolidation"):
            err("coverage entry %s asserts migration_closure=complete but status %r is not a completion status"
                % (eid, e.get("status")))
        # runtime axis (R3): an incomplete_blocking entry may not carry an active runtime dependency,
        # and an explicit runtime_safety=safe may not contradict that.
        if e.get("status") == "incomplete_blocking" and _active_yes(e):
            err("coverage entry %s is incomplete_blocking WITH an active runtime dependency" % eid)
        if _migration_closure(e) == "required":
            required_families.append(eid)
            closed = False
    # pin the known-deferred obligations as required — a status/closure relabel may not silently exempt them.
    entries = {e.get("id"): e for e in cov.get("coverage", [])}
    for rid in EXPECTED_REQUIRED:
        e = entries.get(rid)
        if e is None:
            err("expected-required coverage family %s is missing (a known-deferred obligation may not disappear from the coverage map)" % rid)
        elif _migration_closure(e) != "required":
            err("coverage family %s must remain migration_closure=required until its own backing block is authored "
                "(a relabel may not silently close it)" % rid)
    CLOSURE_SUMMARY["required"] = required_families
    CLOSURE_SUMMARY["closed"] = closed


def check_provenance():
    prov = load("migration/provenance.v3.yml")
    covered = {e["path"] for e in (prov.get("files") or []) if isinstance(e, dict) and "path" in e}
    for f in glob.glob(rp("migration", "*.yml")) + glob.glob(rp("migration", "*.md")):
        rel = os.path.relpath(f, ROOT).replace(os.sep, "/")
        if rel not in covered:
            err("unprovenanced migration-control file: %s" % rel)


def check_proof_gate():
    # Hard gate: new operational proofs stay blocked until a human unlocks them — NOT lifted merely because
    # the resolver/floor now exist. While the gate is not 'unlocked', ONLY the frozen AUTHORIZED_PROOFS
    # constant admits a proof; adding a name to authorized_proofs cannot widen the allow-list without first
    # flipping the gate to 'unlocked' via the recorded unlock_requires ceremony.
    cov = load("migration/v2-v3-semantic-coverage.yml")
    gates = cov.get("migration_gates") or {}
    gate = gates.get("new_operational_proof_gate", "locked")
    listed = set(gates.get("authorized_proofs") or [])
    # (1) authorized_proofs may NEVER exceed the frozen AUTHORIZED_PROOFS ceiling, locked OR unlocked — widening
    # beyond it requires a reviewed change to the constant, not a coverage/state/report edit.
    widen = listed - set(AUTHORIZED_PROOFS)
    if widen:
        err("authorized_proofs lists %s beyond the frozen AUTHORIZED_PROOFS allow-list ceiling %s (widen the reviewed constant first)"
            % (sorted(widen), sorted(AUTHORIZED_PROOFS)))
    # (2) determine the ACTIVE authorized set from the gate value (read ONLY from this coverage record).
    if gate == "unlocked":
        active = (listed & set(AUTHORIZED_PROOFS)) or {"public_course_repair"}
    elif gate == "locked":
        active = {"public_course_repair"}   # while LOCKED, only the original proof is admitted
    else:
        err("new_operational_proof_gate has an invalid value %r (locked | unlocked)" % gate)
        active = {"public_course_repair"}
    # (3) every operational-proof directory must be in the active authorized set (in BOTH gate states).
    proofs = {os.path.basename(d) for d in glob.glob(rp("examples", "polish_proofs", "*")) if os.path.isdir(d)}
    extra = proofs - active
    if extra:
        err("operational proof director(ies) %s are not in the active authorized-proof set %s (gate=%s)"
            % (sorted(extra), sorted(active), gate))


def check_completion_evidence():
    # Status labels alone cannot establish completion: a coverage entry marked complete for the bounded
    # resolver must be backed by real canonical records, registry resolution, executable evidence, and the
    # governed produced plan.
    cov = load("migration/v2-v3-semantic-coverage.yml")
    ev = {e.get("id"): e for e in cov.get("coverage", [])}
    sc = ev.get("selected_control_set_and_resolution")
    if sc and _migration_closure(sc) == "complete":
        need = ["contracts/shared/selected_control_set.yml", "contracts/shared/resolved_run_plan.yml",
                "scripts/polish_resolver.py", "checks/shared/run_resolution.yml",
                "examples/polish_proofs/public_course_repair/produced/selected_control_set.yml",
                "examples/polish_proofs/public_course_repair/produced/resolved_run_plan.yml"]
        for p in need:
            if not os.path.exists(rp(p)):
                err("selected_control_set marked complete but missing backing evidence: %s" % p)
        reg = load("registries/available_foundation.v3.yml")
        if not any(c.get("id") == "check:run_resolution" for c in (reg.get("checks") or [])):
            err("selected_control_set marked complete but check:run_resolution is not registered")

    floor = ev.get("invariant_control_floor")
    if floor and _migration_closure(floor) == "complete":
        need = ["controls/boundary/public_private_lms_boundary.yml", "controls/release/human_release_authority.yml",
                "controls/source/source_authority.yml", "controls/accessibility/rendered_accessibility_review.yml",
                "controls/policy/narrative_charter_wins.yml", "control_profiles/base_invariant.yml",
                "docs/control-floor.md"]
        for p in need:
            if not os.path.exists(rp(p)):
                err("invariant_control_floor marked complete but missing backing evidence: %s" % p)
        reg = load("registries/available_foundation.v3.yml")
        cids = {c.get("id") for c in (reg.get("controls") or [])}
        for cid in ("control:boundary_public_private_lms", "control:release_human_authority",
                    "control:source_authority_classification", "control:accessibility_rendered_review",
                    "policy:narrative_charter_wins"):
            if cid not in cids:
                err("invariant_control_floor marked complete but %s is not registered" % cid)

    cp = ev.get("control_profiles")
    if cp and _migration_closure(cp) == "complete":
        need = ["contracts/shared/control_profile.yml", "control_profiles/base_invariant.yml",
                "checks/shared/control_profile_structure.yml", "scripts/check_control_profile_structure.py"]
        for p in need:
            if not os.path.exists(rp(p)):
                err("control_profiles marked complete but missing backing evidence: %s" % p)
        reg = load("registries/available_foundation.v3.yml")
        if not any(c.get("id") == "control_profile:base_invariant" for c in (reg.get("control_profiles") or [])):
            err("control_profiles marked complete but control_profile:base_invariant is not registered")

    # Tranche 4A: intake / source-authority / instruction-integrity complete entries must be backed
    intake = ev.get("intake")
    if intake and _migration_closure(intake) == "complete":
        need = ["contracts/intake/course_brief.yml", "contracts/intake/course_charter.yml",
                "contracts/intake/derived_course_model.yml", "contracts/intake/production_strategy.yml",
                "contracts/intake/source_authority_map.yml", "runbooks/intake/intake_diagnose.yml",
                "checks/intake/course_brief_structure.yml", "checks/intake/derived_model_charter_consistency.yml",
                "docs/intake-model.md"]
        for p in need:
            if not os.path.exists(rp(p)):
                err("intake marked complete but missing backing evidence: %s" % p)
        rb = load("runbooks/intake/intake_diagnose.yml")
        if rb.get("runnable") is not True or rb.get("lifecycle") != "active":
            err("intake marked complete but intake_diagnose is not active (runnable: true; lifecycle: active)")

    src = ev.get("source_authority")
    if src and _migration_closure(src) == "complete":
        need = ["controls/source/source_authority.yml", "contracts/intake/source_authority_map.yml",
                "checks/source/source_authority_map_structure.yml", "scripts/check_source_authority_map_structure.py",
                "docs/security-model.md"]
        for p in need:
            if not os.path.exists(rp(p)):
                err("source_authority marked complete but missing backing evidence: %s" % p)

    sec = ev.get("security_instruction_integrity")
    if sec and _migration_closure(sec) == "complete":
        need = ["docs/security-model.md", "checks/security/instruction_integrity_scan.yml",
                "scripts/check_instruction_integrity_scan.py",
                "examples/security_fixtures/poisoned_source_excerpt.yml",
                "examples/security_fixtures/poisoned_state_claim.yml",
                "examples/security_fixtures/clean_control.yml"]
        for p in need:
            if not os.path.exists(rp(p)):
                err("security_instruction_integrity marked complete but missing backing evidence: %s" % p)

    # Tranche 4B1: the Authoring shell + public-outline structural slice must be backed by active runbooks.
    aso = ev.get("authoring_shell_and_outline")
    if aso and _migration_closure(aso) == "complete":
        need = ["contracts/authoring/course_site_shell.yml", "contracts/authoring/course_navigation.yml",
                "contracts/authoring/public_syllabus_stub.yml", "contracts/authoring/assessment_plan_public_outline.yml",
                "controls/profile/course_site_family_profile.yml", "controls/assessment/assessment_before_lessons.yml",
                "runbooks/authoring/author_course_shell.yml", "runbooks/authoring/author_public_assessment_outline.yml",
                "checks/authoring/course_shell_structure.yml", "checks/authoring/public_boundary_scan.yml",
                "checks/authoring/public_assessment_outline_structure.yml", "checks/authoring/accessibility_static_lint.yml",
                "template_profiles/site_layout.quarto_public_course.yml",
                "template_profiles/assessment_layout.continuous_practice_exams.yml", "docs/authoring-model.md"]
        for p in need:
            if not os.path.exists(rp(p)):
                err("authoring_shell_and_outline marked complete but missing backing evidence: %s" % p)
        for rb in ("runbooks/authoring/author_course_shell.yml", "runbooks/authoring/author_public_assessment_outline.yml"):
            if os.path.exists(rp(rb)) and (load(rb).get("runnable") is not True or load(rb).get("lifecycle") != "active"):
                err("authoring_shell_and_outline marked complete but %s is not active" % rb)

    wpv = ev.get("authoring_week_page_visual_core")
    if wpv and _migration_closure(wpv) == "complete":
        need = ["contracts/authoring/week_plan.yml", "contracts/authoring/visual_plan.yml",
                "contracts/authoring/public_course_page.yml", "controls/pedagogy/worked_examples_cognitive_load.yml",
                "controls/pedagogy/multiple_representations_visual_reasoning.yml",
                "runbooks/authoring/author_week_slice.yml", "checks/authoring/week_plan_structure.yml",
                "checks/authoring/visual_plan_structure.yml", "checks/authoring/week_visual_links.yml",
                "checks/authoring/public_page_structure.yml", "docs/authoring-week-visual-model.md",
                "template_profiles/page_anatomy.public_course_page.yml"]   # REUSED (not duplicated)
        for p in need:
            if not os.path.exists(rp(p)):
                err("authoring_week_page_visual_core marked complete but missing backing evidence: %s" % p)
        if os.path.exists(rp("runbooks/authoring/author_week_slice.yml")) \
                and (load("runbooks/authoring/author_week_slice.yml").get("runnable") is not True
                     or load("runbooks/authoring/author_week_slice.yml").get("lifecycle") != "active"):
            err("authoring_week_page_visual_core marked complete but author_week_slice is not active")

    # Tranche 4B2b: the advanced stats visual-argument + executable-claims + full-course visual-summary layer
    # is complete only when backed by its canonical standard, private evidence contract, 3 checks, and fixtures,
    # and author_week_slice remains an active, bounded authoring runbook.
    adv = ev.get("authoring_advanced_visual_and_reports")
    if adv and _migration_closure(adv) == "complete":
        need = ["controls/pedagogy/statistics_visual_argument_standard.yml",
                "contracts/authoring/executable_claims_evidence.yml",
                "checks/authoring/visual_argument_plan.yml", "scripts/check_visual_argument_plan.py",
                "checks/authoring/executable_claims_evidence.yml", "scripts/check_executable_claims_evidence.py",
                "checks/authoring/visual_decision_summary.yml", "scripts/check_visual_decision_summary.py",
                "examples/authoring_fixtures/visual_argument.clean.yml",
                "examples/authoring_fixtures/executable_claims.clean_required.yml",
                "examples/authoring_fixtures/visual_decision_summary.clean_full_course.yml",
                "examples/run_reports/author_week_slice.visual_projections.md"]
        for p in need:
            if not os.path.exists(rp(p)):
                err("authoring_advanced_visual_and_reports marked complete but missing backing evidence: %s" % p)
        reg = load("registries/available_foundation.v3.yml")
        creg = {c.get("id") for c in (reg.get("checks") or [])}
        for cid in ("check:visual_argument_plan", "check:executable_claims_evidence", "check:visual_decision_summary"):
            if cid not in creg:
                err("authoring_advanced_visual_and_reports marked complete but %s is not registered" % cid)
        if not any(c.get("id") == "control:statistics_visual_argument_standard" for c in (reg.get("controls") or [])):
            err("authoring_advanced_visual_and_reports marked complete but the stats visual standard is not registered")
        if os.path.exists(rp("runbooks/authoring/author_week_slice.yml")) \
                and (load("runbooks/authoring/author_week_slice.yml").get("runnable") is not True
                     or load("runbooks/authoring/author_week_slice.yml").get("lifecycle") != "active"):
            err("authoring_advanced_visual_and_reports marked complete but author_week_slice is not active")

    # Tranche 5A: the general control model is complete only when backed by its shared model core + doc +
    # static check, and the check must be registered (the resolver reads the SAME core at runtime).
    cmdl = ev.get("control_model")
    if cmdl and _migration_closure(cmdl) == "complete":
        need = ["docs/control-model.md", "scripts/_control_model.py", "checks/shared/control_model.yml",
                "scripts/check_control_model.py"]
        for p in need:
            if not os.path.exists(rp(p)):
                err("control_model marked complete but missing backing evidence: %s" % p)
        reg = load("registries/available_foundation.v3.yml")
        if not any(c.get("id") == "check:control_model" for c in (reg.get("checks") or [])):
            err("control_model marked complete but check:control_model is not registered")

    # Tranche 5A: the three-surface boundary model is complete only when backed by the shared boundary core +
    # doc + BOTH the decision-model check and the leak scan reading that ONE core.
    bnd = ev.get("boundary_control_and_scan")
    if bnd and _migration_closure(bnd) == "complete":
        need = ["docs/boundary-model.md", "scripts/_boundary_terms.py", "checks/shared/boundary_model.yml",
                "scripts/check_boundary_model.py", "checks/authoring/public_boundary_scan.yml",
                "scripts/check_public_boundary_scan.py", "controls/boundary/public_private_lms_boundary.yml"]
        for p in need:
            if not os.path.exists(rp(p)):
                err("boundary_control_and_scan marked complete but missing backing evidence: %s" % p)
        reg = load("registries/available_foundation.v3.yml")
        creg = {c.get("id") for c in (reg.get("checks") or [])}
        for cid in ("check:boundary_model", "check:public_boundary_scan"):
            if cid not in creg:
                err("boundary_control_and_scan marked complete but %s is not registered" % cid)

    # Tranche 5B: the AP CORE is complete only when backed by its 7 contracts, the active operator-guided AP
    # runbook, 3 checks, and the model doc.
    apm = ev.get("assessment_production_module")
    if apm and _migration_closure(apm) == "complete":
        need = ["contracts/assessment_production/ap_production_plan.yml",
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
                "docs/assessment-production-model.md"]
        for p in need:
            if not os.path.exists(rp(p)):
                err("assessment_production_module marked complete but missing backing evidence: %s" % p)
        reg = load("registries/available_foundation.v3.yml")
        creg = {c.get("id") for c in (reg.get("checks") or [])}
        for cid in ("check:ap_package_structure", "check:ap_private_boundary", "check:ap_access_grant"):
            if cid not in creg:
                err("assessment_production_module marked complete but %s is not registered" % cid)
        if os.path.exists(rp("runbooks/assessment_production/produce_private_package.yml")):
            rb = load("runbooks/assessment_production/produce_private_package.yml")
            if rb.get("runnable") is not True or rb.get("lifecycle") != "active":
                err("assessment_production_module marked complete but the AP runbook is not active")

    # Tranche 5C1: the correctness/verification/keying substrate is complete only when backed by the correctness
    # control + the verification/key/rubric contracts + the active operator-guided verify/key runbook + 3 checks.
    cav = ev.get("correctness_and_verification")
    if cav and _migration_closure(cav) == "complete":
        need = ["controls/correctness/verification_record_key_audit_trail.yml",
                "contracts/verification/verification_record.yml", "contracts/verification/verification_key_audit_trail.yml",
                "contracts/verification/verification_batch.yml", "contracts/verification/verification_queue.yml",
                "contracts/verification/answer_key_candidate.yml", "contracts/verification/rubric_candidate.yml",
                "contracts/verification/ap_operation_grant.yml",
                "runbooks/assessment_production/verify_and_key.yml",
                "checks/verification/verification_record_integrity.yml", "scripts/check_verification_record_integrity.py",
                "checks/verification/ap_operation_grant.yml", "scripts/check_ap_operation_grant.py",
                "checks/verification/rubric_key_separation.yml", "scripts/check_rubric_key_separation.py",
                "docs/verification-keying-model.md"]
        for p in need:
            if not os.path.exists(rp(p)):
                err("correctness_and_verification marked complete but missing backing evidence: %s" % p)
        reg = load("registries/available_foundation.v3.yml")
        creg = {c.get("id") for c in (reg.get("checks") or [])}
        for cid in ("check:verification_record_integrity", "check:ap_operation_grant", "check:rubric_key_separation"):
            if cid not in creg:
                err("correctness_and_verification marked complete but %s is not registered" % cid)
        if not any(c.get("id") == "control:verification_record_key_audit_trail" for c in (reg.get("controls") or [])):
            err("correctness_and_verification marked complete but the correctness control is not registered")
        if os.path.exists(rp("runbooks/assessment_production/verify_and_key.yml")):
            rb = load("runbooks/assessment_production/verify_and_key.yml")
            if rb.get("runnable") is not True or rb.get("lifecycle") != "active":
                err("correctness_and_verification marked complete but the verify/key runbook is not active")

    # Tranche 5C2a: the secure-variant / student-final / instructor-companion / Delivery-Preparation semantics
    # are complete only when backed by the 5 contracts + 4 active operator-guided runbooks + 4 checks + the model doc.
    sd = ev.get("secure_studentfinal_delivery_semantics")
    if sd and _migration_closure(sd) == "complete":
        need = ["contracts/assessment_production/secure_variant_plan.yml",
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
                "docs/secure-delivery-model.md"]
        for p in need:
            if not os.path.exists(rp(p)):
                err("secure_studentfinal_delivery_semantics marked complete but missing backing evidence: %s" % p)
        reg = load("registries/available_foundation.v3.yml")
        creg = {c.get("id") for c in (reg.get("checks") or [])}
        for cid in ("check:secure_variant_boundary", "check:student_final_boundary",
                    "check:instructor_companion_separation", "check:delivery_preparation"):
            if cid not in creg:
                err("secure_studentfinal_delivery_semantics marked complete but %s is not registered" % cid)
        for rb in ("runbooks/assessment_production/prepare_secure_variants.yml",
                   "runbooks/assessment_production/prepare_student_final.yml",
                   "runbooks/assessment_production/assemble_instructor_companion.yml",
                   "runbooks/assessment_production/prepare_delivery.yml"):
            if os.path.exists(rp(rb)):
                record = load(rb)
                if record.get("runnable") is not True or record.get("lifecycle") != "active":
                    err("secure_studentfinal_delivery_semantics marked complete but %s is not active" % rb)

    # Tranche 5C2b: the assessment PDF-style + rendered pagination/layout family is complete only when backed by
    # the 4 canonical style profiles + the layout-evidence contract + the pagination check + the render module +
    # the constant body + actual rendered evidence + the model doc, with the check + all four profiles registered.
    pdf = ev.get("assessment_pdf_styles_and_pagination")
    if pdf and _migration_closure(pdf) == "complete":
        need = ["template_profiles/assessment_pdf_style.department_standard.yml",
                "template_profiles/assessment_pdf_style.compact_exam.yml",
                "template_profiles/assessment_pdf_style.guided_worksheet_lab.yml",
                "template_profiles/assessment_pdf_style.analytic_brief.yml",
                "contracts/assessment_production/assessment_pdf_layout_evidence.yml",
                "checks/assessment_production/pdf_pagination_layout.yml", "scripts/check_pdf_pagination.py",
                "scripts/_pdf_render.py", "examples/assessment_pdf_fixtures/body.tex",
                "examples/assessment_pdf_fixtures/rendered/department_standard.layout_evidence.yml",
                "examples/assessment_pdf_fixtures/rendered/compact_exam.layout_evidence.yml",
                "examples/assessment_pdf_fixtures/rendered/guided_worksheet_lab.layout_evidence.yml",
                "examples/assessment_pdf_fixtures/rendered/analytic_brief.layout_evidence.yml",
                "docs/assessment-pdf-style-model.md"]
        for p in need:
            if not os.path.exists(rp(p)):
                err("assessment_pdf_styles_and_pagination marked complete but missing backing evidence: %s" % p)
        reg = load("registries/available_foundation.v3.yml")
        if not any(c.get("id") == "check:pdf_pagination_layout" for c in (reg.get("checks") or [])):
            err("assessment_pdf_styles_and_pagination marked complete but check:pdf_pagination_layout is not registered")
        tpids = {t.get("id") for t in (reg.get("template_profiles") or [])}
        for tid in ("template_profile:assessment_pdf_style_department_standard",
                    "template_profile:assessment_pdf_style_compact_exam",
                    "template_profile:assessment_pdf_style_guided_worksheet_lab",
                    "template_profile:assessment_pdf_style_analytic_brief"):
            if tid not in tpids:
                err("assessment_pdf_styles_and_pagination marked complete but %s is not registered" % tid)

    # Tranche 5D: the release bar + the Release Review seam are complete only when backed by the 4 report
    # contracts + the active, lane-less review runbook + 5 checks + the model doc, with the checks + the
    # review runbook + the release control registered.
    rr_backing = ["contracts/shared/release_review_evidence_bundle.yml", "contracts/shared/qa_report.yml",
                  "contracts/shared/accessibility_report.yml", "contracts/shared/release_checklist.yml",
                  "runbooks/review/release_review.yml",
                  "checks/shared/qa_report_structure.yml", "scripts/check_qa_report_structure.py",
                  "checks/shared/accessibility_report_structure.yml", "scripts/check_accessibility_report_structure.py",
                  "checks/shared/release_checklist_structure.yml", "scripts/check_release_checklist_structure.py",
                  "checks/shared/release_gate_status_consistency.yml", "scripts/check_release_gate_status_consistency.py",
                  "checks/shared/release_review_evidence_bundle.yml", "scripts/check_release_review_evidence_bundle.py",
                  "docs/release-review-model.md"]
    rr_check_ids = ("check:qa_report_structure", "check:accessibility_report_structure",
                    "check:release_checklist_structure", "check:release_gate_status_consistency",
                    "check:release_review_evidence_bundle")
    for entry_id in ("release", "release_review_seam"):
        e = ev.get(entry_id)
        if not (e and _migration_closure(e) == "complete"):
            continue
        for p in rr_backing:
            if not os.path.exists(rp(p)):
                err("%s marked complete but missing backing evidence: %s" % (entry_id, p))
        reg = load("registries/available_foundation.v3.yml")
        creg = {c.get("id") for c in (reg.get("checks") or [])}
        for cid in rr_check_ids:
            if cid not in creg:
                err("%s marked complete but %s is not registered" % (entry_id, cid))
        if not any(c.get("id") == "runbook:review:release_review" for c in (reg.get("runbooks") or [])):
            err("%s marked complete but runbook:review:release_review is not registered" % entry_id)
        if not any(c.get("id") == "control:release_human_authority" for c in (reg.get("controls") or [])):
            err("%s marked complete but control:release_human_authority is not registered" % entry_id)
        if os.path.exists(rp("runbooks/review/release_review.yml")) \
                and (load("runbooks/review/release_review.yml").get("runnable") is not True
                     or load("runbooks/review/release_review.yml").get("lifecycle") != "active"):
            err("%s marked complete but the release_review runbook is not active" % entry_id)


# `deferred_not_homed` ADDED 2026-07-29 (repair-closure addendum). The other four classes between them could
# not express a RETAINED v2 obligation that is honestly NOT YET HOMED: `direct_home`/`complete_consolidation`
# require the coverage entry to be migration_closure=complete, `justified_retirement` requires a
# retired_with_reason status, and `safe_runtime_deferral` is refused for a retained obligation by the R3
# mislabel guard. So a retained obligation could be recorded only as done, retired, or reclassified as
# not-retained — and the sole honest option for `authoring_page_observed_evidence` (the page-observed
# evidence half of the week/visual/page chain, whose detector migrated but whose INPUT did not) was absent
# from the model. That is why the unsupported completeness claim had nowhere truthful to go.
#
# It is NOT a loophole: its guards below are at least as strict as the others. It requires the coverage entry
# to be a retained obligation, to be migration_closure=required (so it keeps the migration OPEN and cannot be
# used to claim closure), to carry a non-completion status, and to record a justification AND a named
# restoration path.
INVENTORY_CLASSES = {"direct_home", "complete_consolidation", "justified_retirement", "safe_runtime_deferral",
                     "deferred_not_homed"}
HOME_CLASSES = ("direct_home", "complete_consolidation")
NON_COMPLETION_STATUSES = ("deferred_nonblocking", "incomplete_blocking", "unclear_human_decision")


def check_retained_inventory():
    # Universe-completeness + classification-CONSISTENCY guard. Reconciles the v3-LOCAL, hash-pinned
    # retained-obligation inventory against the coverage map: every retained frozen-v2 family maps EXACTLY ONCE to a
    # v3 disposition_class + a coverage entry whose obligation_class / migration_closure / runtime_safety / status
    # are CONSISTENT with that disposition, and a home/consolidation is backed by real records + registered checks.
    # Rejects missing, duplicate, unbacked, unmapped, or MISLABELED retained families (R2 unique ownership; R3
    # classification consistency). It reads ONLY v3-local files (inventory + coverage + registry + filesystem) and
    # NEVER the sibling v2 root at validation time — frozen-v2 blob-hash verification is the separate, explicit,
    # non-runtime scripts/verify_inventory_hashes.py audit tool (R1), not part of normal/cold-root validation.
    inv_path = "migration/retained-obligation-inventory.v2.yml"
    if not os.path.exists(rp(inv_path)):
        err("retained-obligation inventory is missing: %s (the universe-completeness guard needs it)" % inv_path)
        return
    inv = load(inv_path)
    cov = load("migration/v2-v3-semantic-coverage.yml")
    entries = {e.get("id"): e for e in cov.get("coverage", [])}
    reg = load("registries/available_foundation.v3.yml")
    reg_check_ids = {c.get("id") for c in (reg.get("checks") or [])}
    fams = inv.get("families") or []
    if not fams:
        err("retained-obligation inventory declares no families")
        return
    seen_obj = {}
    coverage_owners = {}   # coverage_ref -> [family_id]   (R2: one-to-one ownership)
    referenced = set()
    for fam in fams:
        fid = fam.get("id") or "<no id>"
        dc = fam.get("disposition_class")
        cref = fam.get("coverage_ref")
        if dc not in INVENTORY_CLASSES:
            err("inventory family %s has an invalid disposition_class %r (must be one of %s)" % (fid, dc, sorted(INVENTORY_CLASSES)))
        if not isinstance(cref, str) or not cref:
            err("inventory family %s must map to exactly ONE coverage_ref (a single coverage family id)" % fid)
            cref = None
        else:
            referenced.add(cref)
            coverage_owners.setdefault(cref, []).append(fid)
            if cref not in entries:
                err("inventory family %s maps to coverage_ref %r that does not exist (missing mapping)" % (fid, cref))
        for obj in (fam.get("v2_objects") or []):
            path = obj.get("path") if isinstance(obj, dict) else obj
            if not path:
                continue
            if path in seen_obj:
                err("v2 object %s is mapped to multiple inventory families (%s and %s) — a retained object maps EXACTLY ONCE" % (path, seen_obj[path], fid))
            else:
                seen_obj[path] = fid
        e = entries.get(cref) or {}
        oc = e.get("obligation_class", "retained_v2_obligation")
        mc = _migration_closure(e)
        status = e.get("status")
        rts = e.get("runtime_safety")
        # --- R3: disposition_class must be CONSISTENT with the coverage entry's obligation_class / closure /
        # runtime_safety / status. This generalizes to ANY retained family (no family id is hard-coded). ---
        if dc in HOME_CLASSES:
            if e and oc != "retained_v2_obligation":
                err("inventory family %s is %s but coverage %s is obligation_class=%s (a home/consolidation must be a RETAINED v2 obligation)" % (fid, dc, cref, oc))
            if e and mc != "complete":
                err("inventory family %s is %s but coverage %s is not migration_closure=complete (a home/consolidation must map to a completed retained family)" % (fid, dc, cref))
            bp = fam.get("backing_paths") or []
            if not bp:
                err("inventory family %s is %s but declares no backing_paths (unbacked)" % (fid, dc))
            for p in bp:
                if not os.path.exists(rp(p)):
                    err("inventory family %s backing path missing (unbacked): %s" % (fid, p))
            for cid in (fam.get("backing_checks") or []):
                if cid not in reg_check_ids:
                    err("inventory family %s backing check %s is not registered (unbacked)" % (fid, cid))
        elif dc == "justified_retirement":
            if e and status != "retired_with_reason":
                err("inventory family %s is justified_retirement but coverage %s status is %r (a retirement maps to a retired_with_reason coverage entry)" % (fid, cref, status))
            if not str(fam.get("justification") or "").strip():
                err("inventory family %s is justified_retirement but records no justification (a retirement must state its reason)" % fid)
        elif dc == "safe_runtime_deferral":
            # R3 CORE (the F1 mislabel class): a RETAINED v2 obligation that still REQUIRES a home may NOT be
            # dispositioned as runtime-only. A genuine runtime deferral maps to a runtime_proof_or_executor /
            # v3_native_capability coverage entry with migration_closure not_required.
            if oc == "retained_v2_obligation" and mc in ("complete", "required"):
                err("inventory family %s is safe_runtime_deferral but coverage %s is a RETAINED v2 obligation with migration_closure=%s — a retained semantic obligation may not be labeled runtime-only without a home/consolidation/retirement (R3 mislabel guard)" % (fid, cref, mc))
            if rts == "blocking":
                err("inventory family %s is safe_runtime_deferral but coverage %s is runtime_safety=blocking (a blocking runtime concern is not safely deferred)" % (fid, cref))
            if not str(fam.get("justification") or "").strip():
                err("inventory family %s is safe_runtime_deferral but records no justification (a runtime deferral must state why it is a runtime concern, not a retained semantic)" % fid)
        elif dc == "deferred_not_homed":
            # A retained v2 obligation openly NOT yet homed. It must keep the migration OPEN, say why, and
            # name where the home is coming from — otherwise it is just an unsupported claim with a nicer label.
            if e and oc != "retained_v2_obligation":
                err("inventory family %s is deferred_not_homed but coverage %s is obligation_class=%s (only a RETAINED v2 obligation can be not-yet-homed; a v3-native capability or a future proof/executor is not a migration debt)" % (fid, cref, oc))
            if e and mc != "required":
                err("inventory family %s is deferred_not_homed but coverage %s is migration_closure=%s — a not-yet-homed obligation MUST remain migration_closure=required so it keeps the migration OPEN" % (fid, cref, mc))
            if e and status not in NON_COMPLETION_STATUSES:
                err("inventory family %s is deferred_not_homed but coverage %s status is %r (must be one of %s — a completion status contradicts 'not homed')" % (fid, cref, status, list(NON_COMPLETION_STATUSES)))
            if not str(fam.get("justification") or "").strip():
                err("inventory family %s is deferred_not_homed but records no justification (a deferral must state WHAT is missing, not merely that something is)" % fid)
            if not str(fam.get("restoration_path") or "").strip():
                err("inventory family %s is deferred_not_homed but names no restoration_path (a deferral without a named way back is an abandonment recorded as a plan)" % fid)
    # --- R2: one-to-one coverage ownership — no coverage family claimed by two retained-inventory families ---
    for cref, owners in sorted(coverage_owners.items()):
        if len(owners) > 1:
            err("coverage family %s is claimed by MULTIPLE retained-inventory families %s (one-to-one ownership required; R2)" % (cref, sorted(owners)))
    # reverse guard: every RETAINED coverage family that requires a home must be mapped by an inventory family
    # (silent-omission guard) — an orphaned retained-v2 coverage family with no inventory source fails closed.
    for eid, e in entries.items():
        oc = e.get("obligation_class", "retained_v2_obligation")
        if oc == "retained_v2_obligation" and _migration_closure(e) in ("complete", "required") and eid not in referenced:
            err("retained coverage family %s has no retained-obligation-inventory mapping (a retained family may not be unmapped — silent-omission guard)" % eid)


def main():
    check_runbooks()
    check_coverage()
    check_provenance()
    check_proof_gate()
    check_completion_evidence()
    check_retained_inventory()
    print("check:semantic_coverage (migration governance)")
    print("v3 canonical ids:", len(IDS))
    req = CLOSURE_SUMMARY.get("required", [])
    print("migration closure: %s; runtime-safe-but-migration-required families: %d"
          % ("CLOSED" if CLOSURE_SUMMARY.get("closed") else "OPEN (partial migration)", len(req)))
    if req:
        print("  migration_closure=required:", ", ".join(req))
    for e in ERRORS:
        print("  ERROR:", e)
    print("RESULT: %d ERROR" % len(ERRORS))
    print("VERDICT:", "OK" if not ERRORS else "FAIL")
    return 1 if ERRORS else 0


if __name__ == "__main__":
    sys.exit(main())
