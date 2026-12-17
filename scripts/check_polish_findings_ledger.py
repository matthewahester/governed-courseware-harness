#!/usr/bin/env python3
"""Read-only structural check of a produced polish_findings_ledger. Evidence, not certification.
Exit 0 = clean; exit 1 = findings. Writes nothing."""
import sys
import yaml

DISPOSITIONS = {"open", "awaiting_human", "answered", "selected", "deferred", "suppressed", "resolved",
                "rejected", "routed"}
NEED_REASON = {"deferred", "suppressed", "rejected", "routed"}
# awaiting_human — a RESUMABLE (non-terminal) state: an active question is open and the run stops for a real
# human answer, never fabricated. It carries an active question, not a disposition_reason.
RESUMABLE = ("open", "awaiting_human", "answered", "selected", "deferred")
# generic (non-scenario) over-broad-scope lexicon: a human answer may govern ONLY its named finding.
OVERBROAD = ("all findings", "every finding", "any finding", "entire course", "whole course", "real course",
             "all artifacts", "everything")
# a human answer may not confer operating/proof/write authority (it decides a finding, never grants a grant).
AUTHORITY_CLAIM = ("authoriz", "grant ", "granting", "unlock", "release", "produce_private", "promote_public",
                   "proof 2", "proof_2", "ap polish", "private content", "write access")


def validate(path):
    errs = []
    d = yaml.safe_load(open(path, encoding="utf-8"))
    if not isinstance(d, dict):
        return ["ledger is not a mapping"]
    findings = d.get("findings") or []
    # A ledger is produced either by a REPAIR operation (which must evidence a real applied batch) or by a
    # READ-ONLY INSPECTION (which by definition cannot repair anything). `ledger_mode` distinguishes them;
    # its ABSENCE means `repair`, so every previously-produced ledger is judged exactly as before.
    mode = d.get("ledger_mode", "repair")
    if mode not in ("repair", "inspection"):
        errs.append("unknown ledger_mode %r (repair | inspection)" % mode)
        mode = "repair"
    if not findings:
        errs.append("ledger records no findings")
    elif mode == "repair" and len(findings) < 2:
        errs.append("expected at least two findings (one mechanical selected, one deferred/awaiting)")
    classes, disps = [], []
    for f in findings:
        fid = f.get("finding_id")
        disp = f.get("disposition")
        cls = f.get("finding_class")
        classes.append(cls)
        disps.append(disp)
        if disp not in DISPOSITIONS:
            errs.append("finding %s: invalid disposition %r" % (fid, disp))
        if disp in NEED_REASON and not f.get("disposition_reason"):
            errs.append("finding %s (%s) lacks a disposition_reason" % (fid, disp))
        if disp == "resolved" and not f.get("change_batch_refs"):
            errs.append("finding %s resolved without a change_batch ref" % fid)
        # a repaired (resolved) finding must point to its recheck evidence, not only a batch (obligation:
        # a resolved finding points to its applied batch AND recheck evidence)
        if disp == "resolved" and not f.get("recheck_history"):
            errs.append("finding %s resolved without recheck evidence (recheck_history empty)" % fid)
        if not cls:
            errs.append("finding %s lacks a finding_class" % fid)
        # an interpretive finding may NOT be resolved without a recorded human answer (no fabrication)
        if cls == "interpretive" and disp == "resolved" and not f.get("human_answers"):
            errs.append("interpretive finding %s resolved without a recorded human answer" % fid)
        # findings cannot lose their evidence (a finding without evidence is not resumable/auditable)
        if not str(f.get("evidence") or "").strip():
            errs.append("finding %s lost/lacks its evidence" % fid)
        # a recorded human answer stays scoped to its finding: human-supplied, naming its finding, not broadened
        for ha in (f.get("human_answers") or []):
            scope = str(ha.get("scope") or "")
            if not ha.get("human_supplied"):
                errs.append("finding %s carries an answer not marked human-supplied" % fid)
            if fid and fid not in scope:
                errs.append("finding %s answer scope does not name it (reassigned)" % fid)
            if any(p in scope.lower() for p in OVERBROAD):
                errs.append("finding %s answer scope is over-broad" % fid)
            if any(p in scope.lower() for p in AUTHORITY_CLAIM):
                errs.append("finding %s answer scope claims broader operating/proof/write authority" % fid)
    if mode == "repair":
        if "mechanical" not in classes:
            errs.append("no mechanical finding present")
        if "interpretive" not in classes:
            errs.append("no interpretive (awaiting-human) finding present")
        if not any(f.get("change_batch_refs") for f in findings):
            errs.append("no finding references an applied change batch (no real repair evidenced)")
    else:
        # An inspection has no writer, so the STRONGER property holds: it may neither resolve a finding nor
        # attach one to a change batch. (A resolved finding still needs batch + recheck evidence above.)
        for f in findings:
            if f.get("change_batch_refs"):
                errs.append("finding %s references a change batch in an INSPECTION ledger (an inspection "
                            "has no writer)" % f.get("finding_id"))
            if f.get("disposition") == "resolved":
                errs.append("finding %s is resolved in an INSPECTION ledger (resolution requires an "
                            "applied, rechecked batch from a separate owner-scoped repair)" % f.get("finding_id"))
    # at least one finding remains resumable (non-terminal): open/awaiting_human/answered/selected/deferred
    if not any(x in RESUMABLE for x in disps):
        errs.append("no resumable (non-terminal) finding remains")
    return errs


def main(argv):
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--path", required=True)
    a = ap.parse_args(argv)
    errs = validate(a.path)
    print("check:polish_findings_ledger -- %s" % a.path)
    for e in errs:
        print("  ERROR:", e)
    print("RESULT: %d ERROR" % len(errs))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
