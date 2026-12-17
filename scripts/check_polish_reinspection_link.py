#!/usr/bin/env python3
"""Read-only structural check of a reinspection link and the append-only link index. Evidence, not
certification. Exit 0 = clean; exit 1 = structural findings. Writes nothing into the tracked tree.

The rules are NOT re-implemented here: this executable is a thin front end over
`polish_supersession.link_problems` and `polish_supersession.index_problems`, which are the same functions
the runtime calls before it believes a linkage. A second copy of the rules is how a static check and a
runtime check come to disagree about the same record.

`--self-test` builds its world in a unique temporary directory rather than reading a committed fixture
corpus. A linkage record is a statement ABOUT two run directories — it names them, and it re-verifies a
digest over one of them — so a detached fixture file would be rejected for the wrong reason (a missing
run) no matter what defect it was written to carry. Each bad case therefore carries ONE intended defect
over an otherwise-valid world, and the case passes only when the record is rejected FOR THAT DEFECT.
"""
import os
import shutil
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import polish_closure as pc  # noqa: E402
import polish_supersession as sup  # noqa: E402
import polish_workbench as wb  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def validate(path, root=ROOT):
    """Structural + authority-safety errors for ONE reinspection link record ([] = clean)."""
    if not os.path.exists(path):
        return ["reinspection link not found: %s" % path]
    try:
        link = wb.load_yaml(path)
    except wb.WorkbenchError as e:
        return [str(e)]
    return sup.link_problems(link, root)


def validate_index(path):
    """Chain + shape errors for ONE append-only reinspection index ([] = clean)."""
    if not os.path.exists(path):
        return ["reinspection index not found: %s" % path]
    try:
        idx = wb.load_yaml(path)
    except wb.WorkbenchError as e:
        return [str(e)]
    return sup.index_problems(idx)


# ============================ the self-test world ================================================
def _run_dir(base, name, workspace_id, entry_type, findings=()):
    run = os.path.join(base, name)
    os.makedirs(run, exist_ok=True)
    wb.dump_yaml({"workspace_id": workspace_id, "entry_type": entry_type,
                  "course_ref": {"artifact_root": "synthetic"},
                  "target_artifacts": [{"artifact_ref": "working/a.qmd", "owner": "authoring"}],
                  "selected_tools": ["T1_format_and_course_consistency"],
                  "authorization": {"value": "diagnose", "granted_by": "A Human", "date": "synthetic"},
                  "current_focus": "synthetic", "findings_ledger_ref": wb.LEDGER},
                 os.path.join(run, wb.WORKSPACE))
    wb.dump_yaml({"ledger_id": "%s-ledger" % workspace_id, "workspace_ref": workspace_id,
                  "ledger_mode": "inspection", "findings": list(findings),
                  "original_finding_ids": sorted(f["finding_id"] for f in findings),
                  "inspected_artifact_set": [], "no_change_ledger": [], "linked_change_groups": []},
                 os.path.join(run, wb.LEDGER))
    return run


def _good_link(base):
    hist = _run_dir(base, "hist", "op-a-workspace", "format_consistency_operation",
                    findings=[{"finding_id": "FC-x-0000000000aa", "disposition": "open",
                               "evidence": "synthetic"}])
    cur = _run_dir(base, "hist_r2", "op-a_r2-workspace", "format_consistency_operation",
                   findings=[{"finding_id": "FC-x-0000000000aa", "disposition": "open",
                              "evidence": "synthetic"}])
    classification = {"state": sup.PLAN_SUPERSEDED,
                      "reasons": ["control policy:synthetic was revised 0.1.0 -> 0.2.0"],
                      "delta": {"version_movements": [{"kind": "control", "ref": "policy:synthetic",
                                                       "from": "0.1.0", "to": "0.2.0"}],
                                "added_refs": [], "removed_refs": []}}
    link = sup.build_link(
        historical={"run": hist, "operation_id": "op-a", "workspace_id": "op-a-workspace",
                    "entry_type": "format_consistency_operation", "generation": 1,
                    "authorization_recorded": {"value": "diagnose", "granted_by": "A Human"},
                    "pins": {}, "evidence_digest": sup.evidence_digest(hist),
                    "outcome": sup.outcome_snapshot(hist)},
        current={"run": cur, "operation_id": "op-a_r2", "workspace_id": "op-a_r2-workspace",
                 "entry_type": "format_consistency_operation", "generation": 2, "pins": {},
                 "outcome": sup.outcome_snapshot(cur)},
        classification=classification,
        artifact_basis={"re_established": True, "method": "synthetic"},
        carry_rows=[{"finding_ref": "FC-x-0000000000aa", "answer_id": "HA1",
                     "carried_as": sup.CARRY_HISTORICAL_CONTEXT, "reopened": True,
                     "basis_failures": ["the exercised control policy:synthetic was revised"],
                     "historical_answer": {"answered_by": "A Human"}}],
        generation=2, prev_link_digest=None, date="synthetic")
    return link, hist, cur


def _reseal(link):
    """Recompute the digest after a mutation, so the case tests the INTENDED defect rather than the
    digest guard catching everything for free."""
    link = {k: v for k, v in link.items() if k != "link_digest"}
    link["link_digest"] = pc._digest(link)
    return link


def _bad_cases(base, link, hist, cur):
    """(label, mutated link, a substring the rejection reason must contain)."""
    def m(fn, reseal=True):
        d = {k: (dict(v) if isinstance(v, dict) else list(v) if isinstance(v, list) else v)
             for k, v in link.items()}
        fn(d)
        return _reseal(d) if reseal else d

    cases = [
        ("a hand-edited record", m(lambda d: d.__setitem__("generation", 9), reseal=False),
         "does not recompute"),
        ("a wrong schema_type", m(lambda d: d.__setitem__("schema_type", "something_else")),
         "is not 'polish_reinspection_link'"),
        ("a link that grants a write authorization",
         m(lambda d: d.__setitem__("write_authorization_ref", "AUTH-1")), "confers nothing"),
        ("a link that repins a historical plan", m(lambda d: d.__setitem__("repin", True)),
         "confers nothing"),
        ("a link that reactivates a superseded control",
         m(lambda d: d.__setitem__("reactivate", "policy:synthetic@0.1.0")), "confers nothing"),
        ("a grants block that is not all-false",
         m(lambda d: d.__setitem__("grants", dict(d["grants"], write_authorization=True))),
         "every key false"),
        ("a plan state that was never superseded",
         m(lambda d: d.__setitem__("supersession", dict(d["supersession"], state="tampered"))),
         "only a SUPERSEDED plan"),
        ("the original operation claiming to be a reinspection",
         m(lambda d: d.__setitem__("generation", 1)), "not a reinspection generation"),
        ("a first reinspection claiming a predecessor",
         m(lambda d: d.__setitem__("prev_link_digest", "0" * 64)), "may not claim a predecessor"),
        ("both sides naming one run",
         m(lambda d: d.__setitem__("current", dict(d["current"], run=hist))), "same run"),
        ("both sides naming one operation identity",
         m(lambda d: d.__setitem__("current", dict(d["current"], operation_id="op-a"))),
         "same operation identity"),
        ("a reinspection that converts the entry type",
         m(lambda d: d.__setitem__("current", dict(d["current"],
                                                   entry_type="curriculum_sweep_operation"))),
         "different entry types"),
        ("a historical run that is not there",
         m(lambda d: d.__setitem__("historical", dict(d["historical"], run=hist + "_gone"))),
         "does not exist"),
        ("a historical side naming the wrong workspace",
         m(lambda d: d.__setitem__("historical", dict(d["historical"], workspace_id="op-z-workspace"))),
         "not the 'op-z-workspace' this link names"),
        ("a historical side with no evidence digest",
         m(lambda d: d.__setitem__("historical",
                                   {k: v for k, v in d["historical"].items()
                                    if k != "evidence_digest"})),
         "records no evidence digest"),
        ("a carry row with an ungoverned mode",
         m(lambda d: d.__setitem__("decision_carry",
                                   [dict(d["decision_carry"][0], carried_as="assumed")])),
         "not a governed carry mode"),
        ("a carry row that binds while recording failures",
         m(lambda d: d.__setitem__("decision_carry",
                                   [dict(d["decision_carry"][0], carried_as=sup.CARRY_BINDING)])),
         "claims to bind while recording basis failures"),
        ("a carry row demoted with no stated reason",
         m(lambda d: d.__setitem__("decision_carry",
                                   [dict(d["decision_carry"][0], basis_failures=[])])),
         "with no stated reason"),
    ]
    return cases


def self_test():
    errs = []
    base = tempfile.mkdtemp(prefix="reinspect_link_")
    try:
        link, hist, cur = _good_link(base)
        probs = sup.link_problems(link, ROOT)
        if probs:
            errs.append("a well-formed reinspection link did not verify: %s" % probs[:4])

        for label, bad, needle in _bad_cases(base, link, hist, cur):
            got = sup.link_problems(bad, ROOT)
            if not got:
                errs.append("NOT REFUSED: %s" % label)
            elif not any(needle in p for p in got):
                errs.append("%s was refused for the wrong reason (wanted %r, got %s)"
                            % (label, needle, got[:2]))

        # The historical operation CHANGING invalidates the link — its whole claim is that the earlier
        # operation was carried forward intact.
        led = wb.load_ledger(hist)
        led["findings"][0]["evidence"] = "edited after the link was written"
        wb.save_ledger(hist, led)
        got = sup.link_problems(link, ROOT)
        if not any("has CHANGED" in p for p in got):
            errs.append("a historical operation edited after the link was written did not invalidate it")

        # --- the append-only index ---
        idx_root = os.path.join(base, "state")
        os.makedirs(idx_root, exist_ok=True)
        sup.append_index(idx_root, link, os.path.join(cur, sup.LINK_FILE))
        second = _reseal(dict(link, generation=3, prev_link_digest=link["link_digest"]))
        sup.append_index(idx_root, second, os.path.join(cur, sup.LINK_FILE))
        idx = sup.load_index(idx_root)
        if sup.index_problems(idx):
            errs.append("a well-formed append-only index did not verify: %s"
                        % sup.index_problems(idx)[:3])

        for label, mutate, needle in (
                ("a rewound index", lambda d: d["entries"].pop(0), "not append-only"),
                ("an edited index entry",
                 lambda d: d["entries"][0].__setitem__("new_run", "somewhere_else"),
                 "does not recompute"),
                ("an index truncated to its final entry",
                 lambda d: d.__setitem__("entries", d["entries"][1:]), "claims a predecessor")):
            import copy
            d = copy.deepcopy(idx)
            mutate(d)
            got = sup.index_problems(d)
            if not got:
                errs.append("NOT REFUSED: %s" % label)
            elif not any(needle in p for p in got):
                errs.append("%s was refused for the wrong reason (wanted %r, got %s)"
                            % (label, needle, got[:2]))
    finally:
        shutil.rmtree(base, ignore_errors=True)
    return errs


def main(argv):
    import argparse
    ap = argparse.ArgumentParser(description="Check a reinspection link or the append-only link index.")
    ap.add_argument("--path", default=None, help="a reinspection_link.yml to validate")
    ap.add_argument("--index", default=None, help="a reinspection_index.yml to validate")
    ap.add_argument("--root", default=ROOT, help="the repository root the link's runs are relative to")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args(argv)
    errs = []
    if a.self_test:
        print("check:polish_reinspection_link -- self-test (synthetic world; nothing tracked is written)")
        errs += self_test()
    if a.path:
        print("check:polish_reinspection_link -- %s" % a.path)
        errs += validate(a.path, a.root)
    if a.index:
        print("check:polish_reinspection_link -- index %s" % a.index)
        errs += validate_index(a.index)
    if not (a.self_test or a.path or a.index):
        print("check:polish_reinspection_link -- nothing named (pass --self-test, --path, or --index)")
    for e in errs:
        print("  ERROR:", e)
    print("RESULT: %d ERROR" % len(errs))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
