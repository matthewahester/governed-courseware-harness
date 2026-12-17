#!/usr/bin/env python3
"""curriculum-agent-v3 — read-only cross-set reconciliation of a PRIVATE verification set (records + key
candidates/audit trails + batch + queue). Evidence, not authority. Exit 0 = clean. Writes nothing.

IT EXECUTES NO ASSESSMENT COMPUTATION and asserts no real answers — it reconciles RECORDED evidence over
SYNTHETIC values. A record of an unverified answer is still unverified; the math/stat correctness sign-off is
HUMAN-RESERVED (never passed_automated). Render/lint/generation is not correctness.

It enforces (fail-closed): a record's structure (script/tool provenance + inputs + environment/version +
captured output + faithfulness review); reproduction-not-theater (computed_and_reproduced needs substantive
captured evidence); a `passing` record is genuinely reproduced + human-signed + not stale/superseded; a
superseded record is archived + LINKED; a key is backed by a PASSING record whose captured values include the
asserted key values (no key without a record; no key backed by a failed/held/stale/superseded/incomplete
record; no key value absent from captured); a batch rollup may not overstate its members; a queue may not
claim completion while unresolved work remains; and every artifact stays PRIVATE (shared boundary core).

Self-tests over examples/verification_fixtures/ (schema_type: verification_set).
"""
import glob
import os
import re
import sys

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _boundary_terms import on_public_render_surface  # noqa: E402  the shared boundary core (no competing scanner)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIXDIR = os.path.join(ROOT, "examples", "verification_fixtures")
CHECK_KEY = "verification_record_integrity"
SCHEMA = "verification_set"

VERIF_STATUS = {"passing", "failed", "held", "stale", "superseded", "incomplete"}
COMPUTED_STATUS = {"not_run", "computed_and_reproduced", "computation_failed"}
SIGNOFF_OK = {"ready_for_human_review", "passed_by_human", "blocked"}
KEY_STATUS = {"drafted", "record_backed", "held", "rejected"}
RECORD_REQUIRED = ("target_ref", "verification_method", "script_provenance", "inputs", "environment",
                   "captured_output", "captured_values", "faithfulness_review", "computed_evidence_status",
                   "verification_status", "correctness_signoff_status", "boundary_statement")


def _load(p):
    with open(p, encoding="utf-8") as f:
        return yaml.safe_load(f)


def _s(v):
    return str(v if v is not None else "").strip()


def _norm(v):
    return re.sub(r"\s+", " ", _s(v)).strip().lower()


def _subst(v, n=12, w=3):
    t = _s(v)
    return len(t) >= n and not t.startswith("<") and len({x for x in re.split(r"\W+", t.lower()) if x}) >= w


def _captured_set(rec):
    out = set()
    for cv in (rec.get("captured_values") or []):
        if isinstance(cv, dict) and _s(cv.get("value")):
            out.add(_norm(cv.get("value")))
        elif _s(cv):
            out.add(_norm(cv))
    return out


def _asserted_values(block):
    # FAIL CLOSED on every shape: the canonical {relation, values:[...]} dict, a bare list of scalars, OR a
    # bare scalar — an unrecognized asserted block must NOT silently skip the subset gate.
    if isinstance(block, dict):
        return [_norm(x) for x in (block.get("values") or []) if _s(x)]
    if isinstance(block, list):
        return [_norm(x) for x in block if _s(x)]
    if _s(block):
        return [_norm(block)]
    return []


def _boundary_errs(art, label):
    errs = []
    surf = _norm(art.get("surface"))
    if surf and surf != "private":
        errs.append("%s on a non-private surface %r — every verification/key/rubric/batch/queue artifact is PRIVATE"
                    % (label, art.get("surface")))
    for pth in (art.get("paths") or []):
        if on_public_render_surface(pth):
            errs.append("%s on a public/render/export surface: %r" % (label, pth))
    return errs


def _superseded_ok(art):
    # A record/key that is superseded (BY STATUS) or that carries a predecessor link MUST archive + LINK it.
    # Fail closed on a non-dict supersedes (a bare string can't carry an archived_path) and on a
    # verification_status: superseded record that omits/none's its supersedes block.
    vst = _norm(art.get("verification_status"))
    sup = art.get("supersedes")
    has_pred = isinstance(sup, dict) or (sup not in (None, "none", "None", ""))
    if vst != "superseded" and not has_pred:
        return True
    return isinstance(sup, dict) and bool(_s(sup.get("archived_path")))


def validate(d):
    errs = []
    records = {(_s(r.get("record_id")) or "<r?>"): r for r in (d.get("records") or []) if isinstance(r, dict)}

    # --- verification records ---
    for rid, rec in records.items():
        for f in RECORD_REQUIRED:
            if rec.get(f) in (None, "", [], {}):
                errs.append("record %s missing required field: %s (provenance/inputs/environment/faithfulness)" % (rid, f))
        cst = _norm(rec.get("computed_evidence_status"))
        vst = _norm(rec.get("verification_status"))
        sig = _norm(rec.get("correctness_signoff_status"))
        if cst and cst not in COMPUTED_STATUS:
            errs.append("record %s invalid computed_evidence_status %r" % (rid, rec.get("computed_evidence_status")))
        if vst and vst not in VERIF_STATUS:
            errs.append("record %s invalid verification_status %r" % (rid, rec.get("verification_status")))
        if sig and sig not in SIGNOFF_OK:
            errs.append("record %s correctness_signoff_status %r is not in %s — the correctness sign-off is "
                        "HUMAN-RESERVED; passed_automated is not representable" % (rid, rec.get("correctness_signoff_status"), sorted(SIGNOFF_OK)))
        # script/tool provenance + environment completeness
        sp = rec.get("script_provenance") or {}
        if isinstance(sp, dict) and not (_s(sp.get("script_ref")) and _s(sp.get("tool")) and _s(sp.get("version"))):
            errs.append("record %s script_provenance missing script_ref/tool/version (provenance incomplete)" % rid)
        env = rec.get("environment") or {}
        if isinstance(env, dict) and not (_s(env.get("runtime")) and _s(env.get("version"))):
            errs.append("record %s environment missing runtime/version" % rid)
        if not _subst(rec.get("faithfulness_review")):
            errs.append("record %s faithfulness_review is missing/weak (a substantive faithfulness note is required)" % rid)
        # reproduction-not-theater
        captured_substantive = _subst(rec.get("captured_output"), n=3, w=1) or bool(_captured_set(rec))
        if cst == "computed_and_reproduced" and not captured_substantive:
            errs.append("record %s claims computed_and_reproduced with no substantive captured evidence (theater)" % rid)
        # asserted subset of captured (within the record)
        cap = _captured_set(rec)
        for av in _asserted_values(rec.get("asserted_values")):
            if av not in cap:
                errs.append("record %s asserts value %r not in its captured_values (asserted must be a subset of captured)" % (rid, av))
        # a `passing` record must be genuinely reproduced + human-signed + not stale/superseded + substantive
        if vst == "passing":
            if cst != "computed_and_reproduced" or sig != "passed_by_human" or not captured_substantive:
                errs.append("record %s marked verification_status: passing but is not reproduced + human-signed + "
                            "substantive (overstated status)" % rid)
        # superseded archived + linked
        if not _superseded_ok(rec):
            errs.append("record %s is superseded but carries no supersedes.archived_path dict (archived + LINKED, never deleted)" % rid)
        errs += _boundary_errs(rec, "verification record %s" % rid)

    # --- key candidates / audit trails ---
    for key in (d.get("keys") or []):
        if not isinstance(key, dict):
            continue
        kid = _s(key.get("key_id") or key.get("candidate_id")) or "<k?>"
        ref = _s(key.get("verification_record_ref"))
        ks = _norm(key.get("key_status"))
        if not ref:
            errs.append("key %s has no verification_record_ref — no key without a verification record" % kid)
            rec = None
        else:
            rec = records.get(ref)
            if rec is None:
                errs.append("key %s references verification record %r not present in the set" % (kid, ref))
        if _norm(key.get("human_acceptance_status")) not in SIGNOFF_OK and _s(key.get("human_acceptance_status")):
            errs.append("key %s human_acceptance_status %r is not human-reserved (passed_automated is not representable)"
                        % (kid, key.get("human_acceptance_status")))
        backed = str(key.get("backed_by_passed_record") or "").strip().lower() in ("true", "yes", "1")
        rec_passing = bool(rec) and _norm(rec.get("verification_status")) == "passing"
        if (backed or ks == "record_backed") and not rec_passing:
            errs.append("key %s claims record_backed / backed_by_passed_record but its record is not PASSING "
                        "(a failed/held/stale/superseded/incomplete record cannot back a verified key)" % kid)
        if ks and ks not in KEY_STATUS:
            errs.append("key %s invalid key_status %r" % (kid, key.get("key_status")))
        # asserted key values subset of the record's captured values — BOTH shapes count. A clean
        # asserted_key_values must NEVER short-circuit past an unverified assertions[] value (the
        # answer_key_candidate contract's canonical answer field); validate the UNION, not an `or` alternation.
        akv = _asserted_values(key.get("asserted_key_values"))
        assertions = [a for a in (key.get("assertions") or []) if isinstance(a, dict)]
        assertion_vals = [_norm(a.get("asserted_value")) for a in assertions if _s(a.get("asserted_value"))]
        if rec is not None:
            cap = _captured_set(rec)
            for av in akv + assertion_vals:
                if av not in cap:
                    errs.append("key %s asserts value %r absent from / inconsistent with the record's captured output" % (kid, av))
        # a per-assertion verification_record_ref may not ride on the key-level ref: if named, it must resolve to
        # a PASSING record whose captured values include that assertion's asserted value (no dangling/non-passing ref).
        for a in assertions:
            aref = _s(a.get("verification_record_ref"))
            aval = _norm(a.get("asserted_value"))
            if not aval or not aref:
                continue
            arec = records.get(aref)
            if arec is None:
                errs.append("key %s assertion references verification record %r not present in the set" % (kid, aref))
            elif _norm(arec.get("verification_status")) != "passing":
                errs.append("key %s assertion %r is backed by a non-PASSING record %r (a failed/held/stale/"
                            "superseded/incomplete record cannot back a key answer)" % (kid, a.get("asserted_value"), aref))
            elif aval not in _captured_set(arec):
                errs.append("key %s assertion %r absent from / inconsistent with its record %r captured output" % (kid, a.get("asserted_value"), aref))
        if not _superseded_ok(key):
            errs.append("key %s is superseded but carries no supersedes.archived_path dict (archived + LINKED)" % kid)
        errs += _boundary_errs(key, "key candidate %s" % kid)

    # --- batch: rollup may not overstate members ---
    batch = d.get("batch")
    if isinstance(batch, dict):
        bid = _s(batch.get("batch_id")) or "<b?>"
        if _norm(batch.get("rollup_status")) == "verified":
            held = [h for h in (batch.get("holds") or []) if h]
            member_ok = True
            for t in (batch.get("targets") or []):
                # fail closed on a malformed member: a non-dict target, or one with no verification_record_ref,
                # cannot satisfy a 'verified' rollup (a bare-string member is not a passing-record reference)
                if not isinstance(t, dict) or not _s(t.get("verification_record_ref")):
                    member_ok = False
                    continue
                rr = records.get(_s(t.get("verification_record_ref")))
                if rr is None or _norm(rr.get("verification_status")) != "passing":
                    member_ok = False
            if held or not member_ok:
                errs.append("batch %s claims rollup_status: verified while a member is held/failed or lacks a passing "
                            "record (a batch may not overstate its members)" % bid)
        errs += _boundary_errs(batch, "batch %s" % bid)

    # --- queue: completion requires no unresolved work ---
    queue = d.get("queue")
    if isinstance(queue, dict):
        qid = _s(queue.get("queue_id")) or "<q?>"
        if _norm(queue.get("queue_status")) == "complete":
            # completion is DERIVED from the actual work, not trusted from a summary field: an empty
            # pending_and_blocks does NOT excuse a discovered_target still carrying unresolved work
            # (any queue_action other than skip_already_verified is unresolved: verify_now / blocked_* / held_*).
            unresolved = [x for x in (queue.get("pending_and_blocks") or []) if x]
            for dt in (queue.get("discovered_targets") or []):
                act = _norm(dt.get("queue_action")) if isinstance(dt, dict) else _norm(dt)
                if act and act != "skip_already_verified":
                    unresolved.append(dt)
            if unresolved:
                errs.append("queue %s claims queue_status: complete while unresolved pending/blocked work remains "
                            "(a discovered_target still carries a non-skip_already_verified action, or a "
                            "pending/blocked entry) — a queue may not overstate completion" % qid)
        errs += _boundary_errs(queue, "queue %s" % qid)
    return errs


def self_test():
    errs = []
    fx = [p for p in sorted(glob.glob(os.path.join(FIXDIR, "*.yml")))
          if (_load(p) or {}).get("schema_type") == SCHEMA]
    if not fx:
        return ["self-test found no verification_set fixtures"]
    for p in fx:
        d = _load(p)
        e = validate(d)
        b = os.path.basename(p)
        bad = CHECK_KEY in (d.get("bad_for") or [])
        want = d.get("expect_error_contains")
        if bad and not e:
            errs.append("bad fixture %s produced no ERROR" % b)
        if bad and want and not any(want in x for x in e):
            errs.append("bad fixture %s did not raise the expected error containing %r (errors=%s)" % (b, want, e))
        if not bad and e:
            errs.append("clean fixture %s rejected: %s" % (b, e))
    return errs


def main(argv):
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--path")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args(argv)
    print("check:verification_record_integrity (reconciles recorded evidence; executes NO computation)")
    errs = validate(_load(a.path)) if a.path else self_test()
    for e in errs:
        print("  ERROR:", e)
    print("RESULT: %d ERROR" % len(errs))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
