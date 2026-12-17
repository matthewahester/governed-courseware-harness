#!/usr/bin/env python3
"""check:instructor_guide_program_runtime_records — the program's own history, marker, receipt.

Checker for the active Instructor Guide Program, originated under mission
CURR-INSTRUCTOR-GUIDE-PROGRAM-KERNEL-V01-001. Validates the PROGRAM attempt history,
the incompleteness marker, and the program receipt against
contract:instructor_guide_program_runtime_records. This module is also the family's VERSION
AUTHORITY: PROGRAM_KERNEL_VERSION, the ledger schema/version, and the chain seed are declared
here once and imported everywhere else, exactly as the weekly family does — and every one of
them is this family's OWN. No weekly runtime constant is read, restated, or moved.
Evidence, not certification. Exit 0 = clean. Writes nothing.
"""
import argparse
import copy
import os
import re
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import authoring_draft_grant as _adg  # noqa: E402  (THE one chain primitive)

CHECK_ID = "check:instructor_guide_program_runtime_records"

# THE FAMILY'S VERSION AUTHORITY. Declared once, imported everywhere (the program kernel, the
# other program checkers, the validator). It moves only when what a program record MEANS moves.
#
# MOVED AT V01-002, honestly and together: the start event now DURABLY BINDS the exact
# incompleteness-marker digest (marker_sha256 became a REQUIRED start-event field), and the
# recognized terminal began binding the receipt bytes beside the manifest's — both changes to
# what a ledger event MEANS, so LEDGER_VERSION and CHAIN_SEED move together (0.1.0 -> 0.2.0)
# and PROGRAM_KERNEL_VERSION moved with them. ACTIVATION on 2026-08-29 moves only
# PROGRAM_KERNEL_VERSION to 0.3.0 because the resolved plan's governed posture and selection gate
# changed; the ledger/event grammar did not, so LEDGER_VERSION and CHAIN_SEED stay 0.2.0.
PROGRAM_KERNEL_VERSION = "0.3.0"
LEDGER_SCHEMA = "instructor_guide_program_attempt_history"
LEDGER_VERSION = "0.2.0"
CHAIN_SEED = "instructor_guide_program_approval_exercise/0.2.0"
EVENTS = ("program_attempt_started", "program_produced", "program_attempt_failed",
          "program_recognized_prior_success")
TERMINAL_EVENTS = ("program_produced", "program_attempt_failed",
                   "program_recognized_prior_success")

MARKER_SCHEMA = "instructor_guide_program_incomplete_marker"
MARKER_KEYS = ("schema_type", "approval_id", "plan_digest", "target_root", "records_staging",
               "pid", "started", "meaning")
MARKER_MEANING = ("this Instructor Guide Program is INCOMPLETE and safe to resume; no partial "
                  "program validates, is recognized, or is reported complete while this marker "
                  "stands, and it is removed only after the parent records promote")

RECEIPT_SCHEMA = "instructor_guide_program_receipt"
RECEIPT_KEYS = ("schema_type", "program_kernel_version", "approval_id", "plan_ref",
                "plan_digest", "produced_on", "manifest_sha256", "checks")

APPROVAL_ID_RX = re.compile(r"^igpa-[a-z0-9][a-z0-9.-]{2,80}$")
SHA256_RX = re.compile(r"^[0-9a-f]{64}$")
PLAN_REF_RX = re.compile(r"^[A-Za-z0-9._-]+\.resolved\.([0-9a-f]{12})\.yml$")


def _closed(mapping, allowed, where, errs):
    for k in mapping:
        if str(k) not in allowed:
            errs.append("%s carries unknown field %r; the record shape is closed" % (where, k))


def _hex(value, where, errs):
    if not SHA256_RX.match(str(value or "")):
        errs.append("%s must be 64 lowercase hex (found %r)" % (where, value))


def verify_ledger(ledger, approval_id):
    """The complete chained-history verification. Returns problems; the caller decides whether
    to refuse. Corruption is reported, never repaired."""
    errs = []
    if not isinstance(ledger, dict):
        return ["the program attempt history is not a mapping"]
    if ledger.get("schema_type") != LEDGER_SCHEMA:
        errs.append("the program attempt history carries schema_type %r; corrupted evidence is "
                    "reported and left byte-identical — never repaired or obeyed"
                    % ledger.get("schema_type"))
        return errs
    if str(ledger.get("ledger_version")) != LEDGER_VERSION:
        errs.append("the program attempt history carries ledger_version %r; this kernel writes "
                    "and reads exactly %r and never silently normalizes another"
                    % (ledger.get("ledger_version"), LEDGER_VERSION))
        return errs
    if ledger.get("approval_id") != approval_id:
        errs.append("the program attempt history names approval %r, not %r"
                    % (ledger.get("approval_id"), approval_id))
    events = ledger.get("events") or []
    link = CHAIN_SEED
    runs = {}
    order = []
    for i, e in enumerate(events):
        if not isinstance(e, dict):
            errs.append("program attempt history event %d is not a mapping" % (i + 1))
            return errs
        if e.get("seq") != i + 1:
            errs.append("program attempt history seq is not contiguous at event %d — a gap, "
                        "jump, or repeat means the history was edited rather than appended to"
                        % (i + 1))
        if e.get("event") not in EVENTS:
            errs.append("program attempt history carries unknown event %r" % e.get("event"))
        expected = _adg._chain_link(link, {k: v for k, v in e.items() if k != "chain_sha256"})
        if e.get("chain_sha256") != expected:
            errs.append("program attempt history chain breaks at seq %d — the history was "
                        "edited, reordered, or truncated rather than appended to" % (i + 1))
            return errs
        link = expected
        rid = str(e.get("run_id") or "")
        if rid not in runs:
            order.append(rid)
        runs.setdefault(rid, []).append(e)
        if e.get("event") == "program_attempt_started":
            # THE DURABLE MARKER BINDING (V01-002): every attempt names the exact
            # incompleteness-marker bytes it consumed, so settlement can only ever land on
            # the attempt that actually held the marker.
            _hex(e.get("marker_sha256"), "program_attempt_started.marker_sha256", errs)
            _hex(e.get("plan_digest"), "program_attempt_started.plan_digest", errs)
            if not str(e.get("target_root") or "").strip():
                errs.append("program_attempt_started at seq %d names no target_root" % (i + 1))
        if e.get("event") == "program_produced":
            _hex(e.get("manifest_sha256"), "program_produced.manifest_sha256", errs)
            _hex(e.get("receipt_sha256"), "program_produced.receipt_sha256", errs)
        if e.get("event") == "program_recognized_prior_success":
            _hex(e.get("manifest_sha256"),
                 "program_recognized_prior_success.manifest_sha256", errs)
            _hex(e.get("receipt_sha256"),
                 "program_recognized_prior_success.receipt_sha256", errs)
        if e.get("event") == "program_attempt_failed" and \
                not str(e.get("detail") or "").strip():
            errs.append("program_attempt_failed at seq %d names no detail — a failure is "
                        "recorded honestly or not at all" % (i + 1))
    if events and ledger.get("chain_head") != link:
        errs.append("the program attempt history chain_head does not equal the last event's "
                    "chain — the head was edited or the tail truncated")
    for rid in order:
        evs = runs[rid]
        starts = [e for e in evs if e.get("event") == "program_attempt_started"]
        terms = [e for e in evs if e.get("event") in TERMINAL_EVENTS]
        if len(starts) > 1:
            errs.append("run %s carries %d program_attempt_started events — a run begins once"
                        % (rid, len(starts)))
        if len(terms) > 1:
            errs.append("run %s carries %d terminal events — exactly one terminal per attempt"
                        % (rid, len(terms)))
    for rid in order[:-1]:
        evs = runs[rid]
        started = any(e.get("event") == "program_attempt_started" for e in evs)
        terminated = any(e.get("event") in TERMINAL_EVENTS for e in evs)
        if started and not terminated:
            errs.append("run %s stands unsettled and is not the most recent run — only the "
                        "latest attempt may dangle, and settlement handles exactly that one"
                        % rid)
    return errs


def validate_marker(marker, approval_id=None, plan_digest=None):
    errs = []
    if not isinstance(marker, dict):
        return ["the incompleteness marker is not a mapping"]
    _closed(marker, MARKER_KEYS, "the incompleteness marker", errs)
    if marker.get("schema_type") != MARKER_SCHEMA:
        errs.append("the incompleteness marker carries schema_type %r, not %s"
                    % (marker.get("schema_type"), MARKER_SCHEMA))
    for k in MARKER_KEYS:
        v = marker.get(k)
        if v is None or (isinstance(v, str) and not v.strip()):
            errs.append("the incompleteness marker is missing %s" % k)
    if marker.get("meaning") != MARKER_MEANING:
        errs.append("the incompleteness marker's meaning is not the exact literal — arbitrary "
                    "prose is not this record's meaning")
    if approval_id is not None and marker.get("approval_id") != approval_id:
        errs.append("the incompleteness marker names approval %r, not %r"
                    % (marker.get("approval_id"), approval_id))
    if plan_digest is not None and marker.get("plan_digest") != plan_digest:
        errs.append("the incompleteness marker binds plan digest %s.., not %s.."
                    % (str(marker.get("plan_digest"))[:12], str(plan_digest)[:12]))
    aid = str(marker.get("approval_id") or "")
    if aid and not APPROVAL_ID_RX.match(aid):
        errs.append("the incompleteness marker's approval id %r is outside the igpa- vocabulary"
                    % aid)
    if marker.get("plan_digest") is not None:
        _hex(marker.get("plan_digest"), "marker.plan_digest", errs)
    return errs


def validate_receipt(receipt, approval_id=None, plan_digest=None):
    errs = []
    if not isinstance(receipt, dict):
        return ["the program receipt is not a mapping"]
    _closed(receipt, RECEIPT_KEYS, "the program receipt", errs)
    if receipt.get("schema_type") != RECEIPT_SCHEMA:
        errs.append("the program receipt carries schema_type %r, not %s"
                    % (receipt.get("schema_type"), RECEIPT_SCHEMA))
    if str(receipt.get("program_kernel_version")) != PROGRAM_KERNEL_VERSION:
        errs.append("the program receipt carries program_kernel_version %r; this family writes "
                    "and reads exactly %r" % (receipt.get("program_kernel_version"),
                                              PROGRAM_KERNEL_VERSION))
    for k in RECEIPT_KEYS:
        v = receipt.get(k)
        if v is None or (isinstance(v, str) and not v.strip()):
            errs.append("the program receipt is missing %s" % k)
    aid = str(receipt.get("approval_id") or "")
    if aid and not APPROVAL_ID_RX.match(aid):
        errs.append("the program receipt's approval id %r is outside the igpa- vocabulary" % aid)
    if approval_id is not None and receipt.get("approval_id") != approval_id:
        errs.append("the program receipt names approval %r, not %r"
                    % (receipt.get("approval_id"), approval_id))
    pref = str(receipt.get("plan_ref") or "")
    if pref and not PLAN_REF_RX.match(pref):
        errs.append("the program receipt's plan_ref %r is not a bare digest-scoped resolved-plan "
                    "filename" % pref)
    if receipt.get("plan_digest") is not None:
        _hex(receipt.get("plan_digest"), "receipt.plan_digest", errs)
    if plan_digest is not None and receipt.get("plan_digest") != plan_digest:
        errs.append("the program receipt binds plan digest %s.., not %s.."
                    % (str(receipt.get("plan_digest"))[:12], str(plan_digest)[:12]))
    if receipt.get("manifest_sha256") is not None:
        _hex(receipt.get("manifest_sha256"), "receipt.manifest_sha256", errs)
    checks = receipt.get("checks")
    if checks is not None:
        if not isinstance(checks, list) or not checks or \
                any(not str(c).startswith("check:instructor_guide_program_") for c in checks):
            errs.append("the program receipt's checks list must name this family's own checks "
                        "and nothing else")
    return errs


def validate_path(path, approval_id=None):
    try:
        with open(path, encoding="utf-8") as fh:
            d = yaml.safe_load(fh)
    except yaml.YAMLError as e:
        return ["malformed YAML (%s)" % str(e).splitlines()[0]]
    except OSError as e:
        return ["unreadable record: %s" % e]
    if isinstance(d, dict) and d.get("schema_type") == LEDGER_SCHEMA:
        return verify_ledger(d, approval_id if approval_id is not None
                             else d.get("approval_id"))
    if isinstance(d, dict) and d.get("schema_type") == MARKER_SCHEMA:
        return validate_marker(d)
    if isinstance(d, dict) and d.get("schema_type") == RECEIPT_SCHEMA:
        return validate_receipt(d)
    return ["the record declares schema_type %r, which this checker does not govern"
            % (d.get("schema_type") if isinstance(d, dict) else None)]


def _clean_history():
    aid = "igpa-selftest-program-%s" % ("c" * 8)
    events = []
    link = CHAIN_SEED
    rows = (
        {"event": "program_attempt_started", "run_id": "igp-%s-attempt-001" % aid,
         "at": "2099-09-01T09:00:00", "plan_digest": "c" * 64, "target_root": "D:/synthetic",
         "marker_sha256": "d" * 64},
        {"event": "program_produced", "run_id": "igp-%s-attempt-001" % aid,
         "at": "2099-09-01T10:00:00", "manifest_sha256": "a" * 64, "receipt_sha256": "b" * 64},
    )
    for i, row in enumerate(rows):
        e = dict(row)
        e["seq"] = i + 1
        e["chain_sha256"] = _adg._chain_link(link, {k: v for k, v in e.items()
                                                    if k != "chain_sha256"})
        link = e["chain_sha256"]
        events.append(e)
    return {"schema_type": LEDGER_SCHEMA, "ledger_version": LEDGER_VERSION,
            "approval_id": aid, "events": events, "chain_head": link,
            "meaning": "the append-only, hash-chained program attempt history of %s" % aid}, aid


def _clean_marker():
    return {"schema_type": MARKER_SCHEMA, "approval_id": "igpa-selftest-program-%s" % ("c" * 8),
            "plan_digest": "c" * 64, "target_root": "D:/synthetic",
            "records_staging": "_state/instructor_guide_program/records.staging",
            "pid": 4242, "started": "2099-09-01T09:00:00", "meaning": MARKER_MEANING}


def _clean_receipt():
    return {"schema_type": RECEIPT_SCHEMA, "program_kernel_version": PROGRAM_KERNEL_VERSION,
            "approval_id": "igpa-selftest-program-%s" % ("c" * 8),
            "plan_ref": "program.resolved.%s.yml" % ("c" * 12), "plan_digest": "c" * 64,
            "produced_on": "2099-09-01", "manifest_sha256": "a" * 64,
            "checks": ["check:instructor_guide_program_package"]}


def self_test():
    errs = []
    ledger, aid = _clean_history()
    found = verify_ledger(ledger, aid)
    if found:
        errs.append("clean in-memory history rejected: %s" % found)
    if validate_marker(_clean_marker()):
        errs.append("clean in-memory marker rejected: %s" % validate_marker(_clean_marker()))
    if validate_receipt(_clean_receipt()):
        errs.append("clean in-memory receipt rejected: %s" % validate_receipt(_clean_receipt()))

    def _mutated_ledger(name, mutate):
        m = copy.deepcopy(ledger)
        mutate(m)
        if not verify_ledger(m, aid):
            errs.append("ledger mutation not caught: %s" % name)

    _mutated_ledger("edited event", lambda m: m["events"][0].update({"at": "2099-09-01T09:00:01"}))
    _mutated_ledger("reordered events", lambda m: m["events"].reverse())
    _mutated_ledger("unknown event", lambda m: m["events"][1].update({"event": "produced"}))
    _mutated_ledger("seq gap", lambda m: m["events"][1].update({"seq": 3}))
    _mutated_ledger("foreign approval id", lambda m: m.update({"approval_id": "igpa-other-%s"
                                                               % ("d" * 8)}))
    _mutated_ledger("foreign ledger version", lambda m: m.update({"ledger_version": "9.9.9"}))
    _mutated_ledger("edited chain head", lambda m: m.update({"chain_head": "e" * 64}))
    # V01-002: an attempt that never bound its marker is not a valid start
    m2 = _clean_history()[0]
    started = dict(m2["events"][0])
    started.pop("marker_sha256")
    started.pop("chain_sha256")
    import authoring_draft_grant as _adg2
    started["chain_sha256"] = _adg2._chain_link(CHAIN_SEED, started)
    m2["events"] = [dict(started)]
    m2["chain_head"] = started["chain_sha256"]
    found2 = verify_ledger(m2, m2["approval_id"])
    if not any("marker_sha256" in x for x in found2):
        errs.append("a start event without its marker binding was not caught: %s" % found2)
    _mutated_ledger("failure without detail", lambda m: (
        m["events"].append(dict(m["events"][1], seq=3, event="program_attempt_failed",
                                detail="", chain_sha256=_adg._chain_link(
                                    m["chain_head"],
                                    {**{k: v for k, v in m["events"][1].items()
                                        if k != "chain_sha256"},
                                     "seq": 3, "event": "program_attempt_failed",
                                     "detail": ""}))),
        m.update({"chain_head": m["events"][2]["chain_sha256"]})))

    # two terminals in one run: append a second terminal chained correctly, so ONLY the
    # one-terminal rule can be the refusal
    m = copy.deepcopy(ledger)
    e = {"event": "program_recognized_prior_success", "run_id": m["events"][0]["run_id"],
         "at": "2099-09-01T11:00:00", "manifest_sha256": "a" * 64, "seq": 3}
    e["chain_sha256"] = _adg._chain_link(m["chain_head"],
                                         {k: v for k, v in e.items() if k != "chain_sha256"})
    m["events"].append(e)
    m["chain_head"] = e["chain_sha256"]
    found = verify_ledger(m, aid)
    if not any("terminal" in x for x in found):
        errs.append("two terminals in one run not caught: %s" % found)

    def _mutated(clean, validator, name, mutate):
        m = copy.deepcopy(clean)
        mutate(m)
        if not validator(m):
            errs.append("mutation not caught: %s" % name)

    _mutated(_clean_marker(), validate_marker, "marker with drifted meaning",
             lambda m: m.update({"meaning": "a marker"}))
    _mutated(_clean_marker(), validate_marker, "marker with unknown key",
             lambda m: m.update({"note": "extra"}))
    _mutated(_clean_marker(), validate_marker, "marker missing staging",
             lambda m: m.update({"records_staging": ""}))
    _mutated(_clean_receipt(), validate_receipt, "receipt with unknown key",
             lambda m: m.update({"released": True}))
    _mutated(_clean_receipt(), validate_receipt, "receipt with foreign kernel version",
             lambda m: m.update({"program_kernel_version": "9.9.9"}))
    _mutated(_clean_receipt(), validate_receipt, "receipt with foreign check id",
             lambda m: m.update({"checks": ["check:weekly_instructor_guide_package"]}))
    _mutated(_clean_receipt(), validate_receipt, "receipt with bad manifest digest",
             lambda m: m.update({"manifest_sha256": "xyz"}))
    return errs


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--path", help="a program runtime record YAML to validate "
                                       "(history, marker, or receipt, by schema_type)")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args(argv)
    if args.self_test:
        errs = self_test()
        for e in errs:
            print("SELF-TEST FAIL: %s" % e)
        print("check_instructor_guide_program_runtime_records self-test: %s"
              % ("FAIL" if errs else "OK"))
        return 1 if errs else 0
    if args.path:
        errs = validate_path(args.path)
        print(CHECK_ID)
        for e in errs:
            print("  ERROR: %s" % e)
        print("RESULT: %d ERROR" % len(errs))
        return 1 if errs else 0
    parser.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
