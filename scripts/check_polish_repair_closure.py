#!/usr/bin/env python3
"""check:polish_repair_closure — structural + authority-safety check of the closure-protocol records.

Read-only. Validates a repair HANDOFF, a recheck RECEIPT, or a finding CLOSURE record (dispatched on
`schema_type`), and separately asserts that the trusted check registry itself is well-formed.

It is EVIDENCE, not certification: it verifies that a closure record is well-formed and internally
consistent. It does not re-run the checks, does not read the course, and does not decide whether the checks
a repair required were the right ones to require.
"""
import glob
import io
import os
import sys

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import polish_closure as pc  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHECK_RECORD = os.path.join(ROOT, "checks", "polish", "polish_repair_closure.yml")


def _load(path):
    return yaml.safe_load(io.open(path, encoding="utf-8").read())


def validate_declared_scope(rec=None):
    """Detect DECLARED-SCOPE DRIFT between this executable and its own check record.

    The record must declare exactly the protocol records this executable validates (the DISPATCH schema
    keys) PLUS episode-ledger integrity, at the current runtime protocol. If the executable grows or drops
    a record — or the record forgets one — the two disagree and this fails, the same anti-drift discipline
    `validate_registry` applies to the trusted check registry. `rec` may be supplied (a record dict) to
    exercise the drift detection; by default the executable reads its own canonical record.
    """
    errs = []
    if rec is None:
        try:
            rec = _load(CHECK_RECORD)
        except (OSError, yaml.YAMLError) as e:
            return ["cannot read own check record %s: %s" % (CHECK_RECORD, e)]
    declared = set(rec.get("validates_protocol_records") or [])
    dispatched = set(DISPATCH)  # the four protocol-record schema_types this executable validates
    if declared != dispatched:
        errs.append("declared-scope drift: check record declares validates_protocol_records=%s but the "
                    "executable validates %s" % (sorted(declared), sorted(dispatched)))
    if rec.get("validates_episode_ledger_integrity") is not True:
        errs.append("declared-scope drift: the executable verifies the append-only episode ledger "
                    "(verify_ledger_chain), but the check record does not declare "
                    "validates_episode_ledger_integrity: true")
    if str(rec.get("runtime_protocol_version") or "") != str(pc.PROTOCOL_VERSION):
        errs.append("declared-scope drift: check record declares runtime_protocol_version=%r; the runtime "
                    "protocol is %r" % (rec.get("runtime_protocol_version"), pc.PROTOCOL_VERSION))
    return errs


def validate_registry():
    """The trusted registry must contain only governed ids bound to internal implementations.

    This is the check that keeps the dispatch surface honest: if an entry could name a path, a module, or a
    command, then 'only registered checks run' would be true and meaningless at the same time.
    """
    errs = []
    for cid, entry in sorted(pc.TRUSTED_CHECKS.items()):
        if not pc._CHECK_ID_RE.match(cid):
            errs.append("trusted check id %r does not match the governed shape" % cid)
        if any(ch in cid for ch in ("/", "\\", ";", "|", "&", " ", "..")) or cid.endswith(".py"):
            errs.append("trusted check id %r is shaped like a path or command" % cid)
        impl = (entry or {}).get("impl")
        if not callable(impl):
            errs.append("trusted check %r is not bound to an internal callable" % cid)
        elif getattr(impl, "__module__", None) != pc.__name__:
            errs.append("trusted check %r resolves outside the closure module (%s)"
                        % (cid, getattr(impl, "__module__", "?")))
        if not str((entry or {}).get("version") or "").strip():
            errs.append("trusted check %r declares no version" % cid)
    for alias, target in sorted(pc.LEGACY_CHECK_ALIASES.items()):
        if target not in pc.TRUSTED_CHECKS:
            errs.append("legacy alias %r points at unregistered check %r" % (alias, target))
    return errs


def validate_handoff(d):
    # structural shape only: there is no run here to bind the handoff to, so the run-binding
    # rules (profile presence, artifact root, finding subject) are the runtime path's job
    errs = list(pc.handoff_problems(d, require_profile=False))
    return ["handoff: " + e for e in errs]


def validate_receipt(d):
    errs = []
    if d.get("schema_type") != pc.RECEIPT_SCHEMA:
        errs.append("schema_type %r is not %r" % (d.get("schema_type"), pc.RECEIPT_SCHEMA))
    pp = pc.protocol_problem(d.get("protocol_version"), "recheck receipt")
    if pp:
        errs.append(pp)
    for f in ("check_id", "check_impl", "check_version", "source_finding_ref", "source_operation_id",
              "handoff_digest", "repair_operation_id", "repair_batch_ref", "artifact_root_id",
              "live_target", "live_postimage_sha256", "receipt_digest"):
        if d.get(f) in (None, ""):
            errs.append("missing %s" % f)
    if d.get("live_postimage_sha256") not in (None, "") and not pc._is_sha256(d.get("live_postimage_sha256")):
        errs.append("live_postimage_sha256 %r is not a valid SHA-256 — the bytes the check saw must be "
                    "recorded as a real digest" % d.get("live_postimage_sha256"))
    try:
        pc.resolve_check_id(d.get("check_id"))
    except pc.ClosureError as e:
        errs.append(str(e))
    if d.get("result") not in pc.CHECK_RESULTS:
        errs.append("result %r is not governed %s" % (d.get("result"), list(pc.CHECK_RESULTS)))
    if "executed" not in d:
        errs.append("carries no `executed` flag — 'ran and failed' and 'never ran' must stay distinguishable")
    if d.get("checked_live_artifact") is not True:
        errs.append("checked_live_artifact is not true — a check against a sandbox copy proves nothing "
                    "about the course")
    stored = d.get("receipt_digest")
    recomputed = pc._digest({k: v for k, v in d.items() if k != "receipt_digest"})
    if stored and stored != recomputed:
        errs.append("receipt_digest does not recompute — the receipt was edited after it was issued")
    return ["receipt: " + e for e in errs]


def validate_episode(d):
    """Structural shape of ONE append-only recheck episode.

    There is no run to bind it to here, so the BASIS is checked for presence and shape only — whether the
    basis still matches reality is the runtime path's job (`pc.episode_problems` with a handoff/batch/
    profile), and conflating the two would let a structurally-fine stale episode look verified.
    """
    errs = []
    if d.get("schema_type") != pc.EPISODE_SCHEMA:
        errs.append("schema_type %r is not %r" % (d.get("schema_type"), pc.EPISODE_SCHEMA))
    pp = pc.protocol_problem(d.get("protocol_version"), "recheck episode")
    if pp:
        errs.append(pp)
    if not isinstance(d.get("episode_seq"), int) or d.get("episode_seq") < 0:
        errs.append("episode_seq %r is not a non-negative integer — an unordered episode cannot be "
                    "superseded by a later one" % d.get("episode_seq"))
    basis = d.get("basis")
    if not isinstance(basis, dict):
        errs.append("carries no basis — an episode that does not say what it ran against cannot be shown "
                    "to be stale, and an episode that cannot go stale is trusted forever")
    else:
        for f in ("handoff_digest", "repair_batch_ref", "live_target", "live_postimage_sha256"):
            if basis.get(f) in (None, ""):
                errs.append("basis is missing %s" % f)
        if basis.get("live_postimage_sha256") not in (None, "") \
                and not pc._is_sha256(basis.get("live_postimage_sha256")):
            errs.append("basis live_postimage_sha256 is not a valid SHA-256")
    receipts = d.get("receipts")
    if not isinstance(receipts, list) or not receipts:
        errs.append("carries no receipts — an episode that dispatched nothing records nothing")
    else:
        for r in receipts:
            errs += [e.replace("receipt: ", "receipt in episode: ", 1)
                     for e in validate_receipt(r if isinstance(r, dict) else {})]
    stored = d.get("episode_digest")
    recomputed = pc._digest({k: v for k, v in d.items() if k != "episode_digest"})
    if not stored:
        errs.append("carries no episode_digest")
    elif stored != recomputed:
        errs.append("episode_digest does not recompute — the episode was edited after it was recorded")
    return ["episode: " + e for e in errs]


def validate_closure(d):
    errs = list(pc.closure_problems(d))
    if "original_observation" not in d:
        errs.append("carries no original_observation — the finding's history must survive its closure")
    if d.get("current_disposition") == pc.VERIFIED_CLOSED:
        if not d.get("handoff_digest"):
            errs.append("is verified_closed with no handoff")
        if not d.get("repair_batch_ref"):
            errs.append("is verified_closed with no applied change batch")
        got = {r.get("check_id") for r in (d.get("receipts") or [])
               if r.get("result") == pc.RESULT_PASSED and r.get("executed")}
        missing = [c for c in (d.get("required_checks") or []) if c not in got]
        if missing:
            errs.append("is verified_closed but required check(s) have no executed passing receipt: %s"
                        % missing)
        if not (d.get("required_checks") or []):
            errs.append("is verified_closed with no required checks — nothing was verified")
    return ["closure: " + e for e in errs]


DISPATCH = {
    pc.HANDOFF_SCHEMA: validate_handoff,
    pc.RECEIPT_SCHEMA: validate_receipt,
    pc.EPISODE_SCHEMA: validate_episode,
    pc.CLOSURE_SCHEMA: validate_closure,
}


def validate(path):
    if not os.path.exists(path):
        return ["closure record not found: %s" % path]
    try:
        d = _load(path)
    except yaml.YAMLError as e:
        return ["malformed YAML (%s)" % str(e).splitlines()[0]]
    if not isinstance(d, dict):
        return ["closure record is not a mapping"]
    # A CONTAINER file (recheck_receipts.yml / finding_closures.yml) holds a list and carries no
    # schema_type of its own. A closure RECORD also has a `receipts` key — but those are summary rows, not
    # full receipts — so the schema_type must be consulted FIRST or a closure would be validated as a
    # malformed receipt container.
    if not d.get("schema_type"):
        # `episodes` is checked BEFORE `receipts`: a recheck ledger carries both (the flat receipt list is
        # a projection of the governing episode), and validating it as a bare receipt container would skip
        # the append-only chain entirely.
        if isinstance(d.get("episodes"), list):
            out = []
            for item in d["episodes"]:
                out += validate_episode(item if isinstance(item, dict) else {})
            out += ["ledger: " + c for c in pc.verify_ledger_chain(d["episodes"])]
            return out
        for key, schema in (("receipts", pc.RECEIPT_SCHEMA), ("closures", pc.CLOSURE_SCHEMA)):
            if isinstance(d.get(key), list):
                out = []
                for item in d[key]:
                    out += DISPATCH[schema](item if isinstance(item, dict) else {})
                return out
    fn = DISPATCH.get(d.get("schema_type"))
    if fn is None:
        return ["schema_type %r is not a closure-protocol record (%s)"
                % (d.get("schema_type"), sorted(DISPATCH))]
    return fn(d)


def self_test():
    errs = validate_registry() + validate_declared_scope()
    fixtures = sorted(glob.glob(os.path.join(ROOT, "examples", "polish_closure_fixtures", "*.yml")))
    good = [p for p in fixtures if not os.path.basename(p).endswith(".bad.yml")]
    bad = [p for p in fixtures if os.path.basename(p).endswith(".bad.yml")]
    if not good:
        errs.append("self-test found no good closure fixtures")
    if not bad:
        errs.append("self-test found no bad closure fixtures")
    for p in good:
        e = validate(p)
        if e:
            errs.append("clean closure fixture rejected: %s: %s" % (os.path.basename(p), e))
    for p in bad:
        if not validate(p):
            errs.append("bad closure fixture %s was NOT rejected" % os.path.basename(p))
    return errs


def main(argv):
    import argparse
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--path")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args(argv)
    errs = self_test() if a.self_test else (validate(a.path) if a.path else self_test())
    print("check:polish_repair_closure")
    for e in errs:
        print("  ERROR:", e)
    print("RESULT: %d ERROR" % len(errs))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
