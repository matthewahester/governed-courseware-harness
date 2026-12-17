#!/usr/bin/env python3
"""curriculum-agent-v3 — Proof 1 validator (public-course repair, Authoring-owned).

A THIN validator: it drives the public_course_repair SCENARIO ADAPTER (scripts/polish_scenarios.py) — which
holds the proof-specific content (fixture, detectors, heading-repair transform, conformance recheck, report
prose) — through the operator lifecycle, then asserts the expected result, exercises the five integration
checks over the regenerated committed evidence, and runs the six required fail-closed negatives. Every Polish
behaviour — durable workspace, finding lifecycle, owner-scoped change batch, authorization/manifest/baseline
validation, the hash-gated apply, the DISK-based exact rollback, and the run-report / trace assembly — is the
workbench's; the scenario content is the adapter's. This validator re-implements neither.

It operates on a live copy under its OWN validation world (`<world>/_state/polish/proof1_run/`, a `_scratch`
allocation off the repository; until 2026-09-19 it was the repository's gitignored `_state/polish/proof1_run/`);
the committed input page is only READ and is never modified. It regenerates the nine produced/ records
deterministically (volatile session fields normalized) INTO THAT WORLD and compares them byte for byte with the
committed `produced/` snapshots - a difference is a failure, and the committed files are not written by a
validation run (until 2026-09-19 they were rewritten byte-identically on every run, which is why this proof
could not run beside a tree-hashing validator). This validator has NO refresh mode: a `--emit` that copied the
regenerated records over the committed ones was introduced on 2026-09-19 and removed on 2026-09-20
(CURR-SUITE-STATE-ISOLATION-V01-002, finding F4); refreshing frozen proof evidence is a separately authorized
operation, not something a validation run can be asked to do, and the flag is refused. The integration checks
run path-mode over the regenerated records, and the negatives follow. Exit 0 only if the full inspect ->
select/defer -> preview -> apply -> recheck -> report -> exact-rollback cycle holds, the regenerated evidence
matches the committed evidence, and every negative fails closed. Certifies no human-reserved decision.
"""
import functools
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _validator_runtime as rt  # noqa: E402  (the shared validator scaffolding)
import polish_engine as pe  # noqa: E402
import polish_workbench as wb  # noqa: E402
import polish_scenarios as ps  # noqa: E402
import check_polish_workspace_structure as cwk  # noqa: E402
import check_polish_findings_ledger as cfl  # noqa: E402
import check_polish_change_batch as ccb  # noqa: E402
import check_run_report_structure as crr  # noqa: E402
import check_trace_evidence_structure as cte  # noqa: E402
import polish_resolver as pr  # noqa: E402
import check_template_profile_structure as ctps  # noqa: E402
import check_control_profile_structure as ccps  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SCN = ps.get("public_course_repair")
PROOF_DIR = "examples/polish_proofs/public_course_repair"
SELECTION = SCN.selection
PRODUCED = os.path.join(ROOT, PROOF_DIR, "produced")
# Everything this proof writes lives in one validation world off the repository (CURR-SUITE-STATE-ISOLATION-
# V01-001): the live run under its `_state/polish/` (the repository's own layout, so `rt.remove_polish_run`'s
# guard holds by the real substring) and the regenerated records under `produced/`.
WORLD = rt.ValidationWorld("proof1-")
RUN = os.path.join(WORLD.state("polish"), "proof1_run")
GENERATED = WORLD.scratch("produced")
ARTIFACT = SCN.artifact_ref
EMIT = [wb.WORKSPACE, wb.LEDGER, wb.CHANGE_BATCH, wb.CHECK_RESULT_TRACE, wb.HUMAN_DECISION_TRACE,
        wb.SELECTED_CONTROL_SET, wb.RESOLVED_RUN_PLAN, wb.RUN_REPORT, wb.SESSION_LOG]
FAILURES = []


def rp(rel):
    return os.path.join(ROOT, rel)


rmrun = functools.partial(rt.remove_polish_run, RUN)


# ============================ POSITIVE CYCLE (scenario adapter over the workbench) ===============
def positive_cycle():
    rmrun()
    rec = SCN.init(RUN)                                    # init workspace + stage input + resolve plan
    plan, scs = rec["plan"], rec["selected_control_set"]
    rb, tp = plan["runbook"], plan["template_profiles"][0]
    print("  [resolve] check:run_resolution -> runbook %s@%s; control_profile %s; template %s@%s"
          % (rb["ref"], rb["resolved_version"], scs["control_profile"]["ref"], tp["ref"], tp["resolved_version"]))

    SCN.inspect(RUN)                                       # read-only inspection (detectors -> findings)
    led = wb.load_ledger(RUN)
    disp = {f["finding_id"]: f["disposition"] for f in led["findings"]}
    print("    findings: F1 mechanical -> %s ; F2 interpretive -> %s (Q1; not fabricated)"
          % (disp.get("F1"), disp.get("F2")))

    batch, diff = SCN.preview(RUN, SCN.default_selection())   # owner-scoped change batch (preview; no write)
    print("  [preview] unified diff prepared; preimage SHA-256 %s.." % batch["baseline_manifest"][0]["preimage_hash"][:12])
    _batch, ar = SCN.apply(RUN)                            # REAL enforced, hash-gated write
    print("  [apply] purpose: polish, lane: authoring, target public — WROTE %s (postimage %s..)"
          % (ARTIFACT, ar["files_written"][0]["postimage_hash"][:12]))
    _bb, ok, _e = SCN.run_recheck(RUN)                    # recheck (check:template_conformance; raises if non-conformant) then EXACT ROLLBACK
    if not ok:
        FAILURES.append("recheck: the applied page did not conform before rollback")
    SCN.report(RUN)
    wb.append_session(RUN, "run", "single-process inspect -> preview -> apply -> recheck -> report -> exact-rollback "
                      "cycle via the public_course_repair scenario", SCN.date)

    disc = wb.load_baseline(RUN)["discovery_hash"]
    if wb.artifact_hash(RUN, ARTIFACT) != disc:
        FAILURES.append("rollback did not restore the exact preimage")
    led = wb.load_ledger(RUN)
    if wb.get_finding(led, "F1").get("disposition") != "deferred" or not wb.get_finding(led, "F1").get("change_batch_refs"):
        FAILURES.append("F1 not deferred/re-selectable with its demonstrated batch")
    if wb.get_finding(led, "F2").get("disposition") != "awaiting_human":
        FAILURES.append("F2 not awaiting_human/resumable")
    print("  [rollback] exact byte-for-byte restore of the discovery preimage; F1 deferred (re-selectable); F2 awaiting_human")

    # --- regenerate the produced/ records into the world (volatile session fields normalized), compare them with
    #     the committed snapshots, and run the integration checks path-mode over the regenerated records ---
    _regenerate_and_compare()
    for name, mod, fixture in [("polish_workspace_structure", cwk, "workspace.yml"),
                               ("polish_findings_ledger", cfl, "findings_ledger.yml"),
                               ("polish_change_batch", ccb, "change_batch.yml")]:
        errs = mod.validate(os.path.join(GENERATED, fixture))
        FAILURES.extend(["check:%s: %s" % (name, e) for e in errs])
        if not errs:
            print("  [check] check:%s over regenerated produced/%s -> 0 ERROR" % (name, fixture))
    rr_errs = crr.validate(os.path.join(GENERATED, "run_report.md"))
    cr_errs = cte.validate_check_result(os.path.join(GENERATED, "check_result_trace.yml"))
    hd_errs = cte.validate_human_decision(os.path.join(GENERATED, "human_decision_trace.yml"))
    FAILURES.extend(["check:run_report_structure: %s" % e for e in rr_errs])
    FAILURES.extend(["check:trace_evidence_structure: %s" % e for e in (cr_errs + hd_errs)])
    if not (rr_errs or cr_errs or hd_errs):
        print("  [check] check:run_report_structure + trace_evidence_structure over regenerated produced -> 0 ERROR")

    # --- resolver self-test + template/control-profile structure (integration checks) ---
    res_errs = pr.self_test()
    tp_errs = ctps.validate_profile(rp(plan["template_profiles"][0]["canonical_path"])) + ctps.validate_selection(rp(SELECTION))
    cp_errs = ccps.validate_profile(rp("control_profiles/base_invariant.yml"))
    FAILURES.extend(["check:run_resolution: %s" % e for e in res_errs])
    FAILURES.extend(["check:template_profile_structure: %s" % e for e in tp_errs])
    FAILURES.extend(["check:control_profile_structure: %s" % e for e in cp_errs])
    if not (res_errs or tp_errs or cp_errs):
        print("  [check] check:run_resolution + template_profile_structure + control_profile_structure -> 0 ERROR")

    # --- structure: runtime + adapter + this validator route lifecycle through the workbench; runtime is pure ---
    _structure_checks(os.path.abspath(__file__), "Proof-1 validator")


def _regenerate_and_compare():
    """Regenerate the nine durable records into GENERATED (the workbench's own emit: the session log with its
    volatile fields normalized, every other record byte for byte) and compare each with its committed
    counterpart under PRODUCED. The normalization is the one the committed snapshots were made with; nothing
    wider is applied, so a difference is a real difference and is reported as a FAILURE naming the file. The
    committed snapshots are never written by this validator."""
    os.makedirs(GENERATED, exist_ok=True)
    differing = []
    for name in EMIT:
        generated = os.path.join(GENERATED, name)
        wb.emit_record(RUN, name, generated)   # normalizes volatile session fields
        committed = os.path.join(PRODUCED, name)
        if not os.path.exists(committed) or pe.read_bytes(committed) != pe.read_bytes(generated):
            differing.append(name)
    if differing:
        FAILURES.append("regenerated produced/ records differ from the committed snapshots: %s" % differing)
        print("  [regenerate] regenerated %d records into %s; %d DIFFER from committed produced/: %s"
              % (len(EMIT), GENERATED, len(differing), differing))
    else:
        print("  [regenerate] regenerated %d records into scratch; byte-identical to the committed produced/ snapshots "
              "(volatile session fields normalized; committed files not written)" % len(EMIT))


def _structure_checks(driver_path, label):
    pure = wb.runtime_purity_problems()
    if pure:
        FAILURES.append("runtime contains proof-specific tokens: %s" % pure)
    else:
        print("  [structure] polish_workbench.py contains no proof-specific id/path/answer -> OK")
    for path, who in ((driver_path, label), (rp("scripts/polish_scenarios.py"), "scenario adapters"),
                      (rp("scripts/polish_cli.py"), "operator CLI")):
        if not os.path.exists(path):
            continue
        bypass = wb.driver_bypass_problems(path)
        if bypass:
            FAILURES.append("%s bypasses the workbench: %s" % (who, bypass))
        else:
            print("  [structure] %s routes lifecycle/apply/rollback through the workbench -> OK" % who)


# ============================ NEGATIVE CASES (fail closed, via the workbench) ====================
def negatives():
    good_hash = wb.artifact_hash(RUN, ARTIFACT)

    def base_batch(**over):
        b = {"batch_id": "N", "owner_lane": "authoring", "target_surface": "public",
             "authorization": {"value": "draft", "granted_by": "Matt"},
             "baseline_manifest": [{"target_file": ARTIFACT, "preimage_hash": good_hash, "size": 1}]}
        b.update(over)
        return b

    def n_stale():
        wb.validate_batch(RUN, base_batch(baseline_manifest=[{"target_file": ARTIFACT, "preimage_hash": "0" * 64, "size": 1}]))

    def n_no_auth():
        wb.validate_batch(RUN, base_batch(authorization={}))

    def n_outside_manifest():
        wb.check_manifest_targets(base_batch(), [ARTIFACT, PROOF_DIR + "/working/not_declared.txt"])

    def n_private_on_authoring():
        wb.validate_batch(RUN, base_batch(baseline_manifest=[{"target_file": PROOF_DIR + "/holds/exmp_key.md",
                                                              "preimage_hash": good_hash, "size": 1}]))

    def n_cross_owner():
        wb.validate_batch(RUN, base_batch(baseline_manifest=[
            {"target_file": ARTIFACT, "preimage_hash": good_hash, "size": 1, "owner": "authoring"},
            {"target_file": PROOF_DIR + "/other.qmd", "preimage_hash": good_hash, "size": 1, "owner": "assessment_production"}]))

    def n_bad_rollback():
        with tempfile.TemporaryDirectory() as td:
            run = os.path.join(td, "_state", "polish", "scratch")
            os.makedirs(os.path.join(run, "working"))
            wb.write_text(os.path.join(run, "working", "t.txt"), "ORIGINAL")
            h = pe.sha256_file(os.path.join(run, "working", "t.txt"))
            b = {"batch_id": "BN", "baseline_manifest": [{"target_file": "working/t.txt", "preimage_hash": h, "size": 8}]}
            os.makedirs(wb._preimage_dir(run, "BN"))
            wb.write_text(os.path.join(wb._preimage_dir(run, "BN"), wb._mangle("working/t.txt")), "WRONG-BYTES")
            wb.rollback_change_batch(run, run, b)

    cases = [("stale/mismatched baseline hash", n_stale),
             ("absent write authorization", n_no_auth),
             ("target outside the declared manifest", n_outside_manifest),
             ("AP/private target under an Authoring batch", n_private_on_authoring),
             ("cross-owner batch", n_cross_owner),
             ("rollback cannot restore the exact preimage (from disk)", n_bad_rollback)]
    for name, fn in cases:
        try:
            fn()
        except (wb.WorkbenchError, pe.PolishError):
            print("  [negative] %s -> fail-closed OK" % name)
            continue
        print("  [negative] %s -> DID NOT FAIL CLOSED" % name)
        FAILURES.append("negative case did not fail closed: %s" % name)
    if wb.artifact_hash(RUN, ARTIFACT) != good_hash:
        FAILURES.append("negatives modified the working artifact")


def main():
    if "--emit" in sys.argv[1:]:
        # no refresh mode (finding F4): the flag is refused before anything runs, so it can neither rewrite
        # the committed snapshots nor stand in for the comparison
        print("REFUSED: validate_v3_proofs.py has no --emit mode; the committed produced/ snapshots are frozen "
              "proof evidence and are not refreshed by a validation run")
        WORLD.discard()
        return 2
    print("=== curriculum-agent-v3 Polish proof: public-course repair (Authoring-owned) ===")
    print("-- positive cycle (scenario adapter over polish_workbench) --")
    try:
        positive_cycle()
    except Exception as e:  # noqa: BLE001
        FAILURES.append("positive cycle raised: %r" % e)
    print("-- fail-closed negatives --")
    try:
        negatives()
    except Exception as e:  # noqa: BLE001
        FAILURES.append("negatives raised: %r" % e)
    rmrun()
    if not WORLD.discard():
        print("  WARNING: the validation world %s could not be removed (the runner removes the tool's temp world)"
              % WORLD.path)
    print("=== summary ===")
    if FAILURES:
        for f in FAILURES:
            print("  FAILURE:", f)
        print("RESULT: %d FAILURE" % len(FAILURES))
        print("VERDICT: FAIL")
        return 1
    print("RESULT: 0 FAILURE")
    print("VERDICT: OK (proof executed; negatives fail closed)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
