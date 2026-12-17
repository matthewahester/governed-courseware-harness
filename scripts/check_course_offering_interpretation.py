#!/usr/bin/env python3
"""check:course_offering_interpretation - the checker of the course offering interpretation record.

GRAMMAR 0.2.0 (CURR-SYLLABUS-TO-PLAN-V01-001, 2026-09-26): the ordinary scope, the Course Draft plan fields, the chosen
starting configuration and its adjustments, and the ordinary route's gate. The self-test additionally validates the
route's fixture records, its proposal and synthetic evaluation source, asserts that Matt Hester's owner activation of
the route stands in the committed repository, validates against the committed proposal and is what the gate's own read
returns (since 2026-09-27, CURR-SYLLABUS-TO-PLAN-INTEGRATION-ACTIVATION-V01-001), asserts that no synthetic evaluation
authority stands there, and refuses degraded authorities, degraded copies of the actual owner activation among them
(route_self_test). Checking an ordinary record needs no authority; only feeding a derivation or a plan binding does.

GRAMMAR 0.3.0 (CURR-STUDIO-SYLLABUS-START-V01-001, 2026-10-25): converted text as the evidence text (the conversion
block), the reading's proposals and their dispositions, and the reading's provenance, for a record that declares it.
The self-test also validates the committed third-edition records (third_edition_self_test) and runs the OT cases.

CONTRACT 0.4.0 (CURR-STUDIO-THREE-STEPS-V01-001, 2026-10-28, Matt Hester's T1): the third edition's conversion block
admits one optional entry, pdf_stand_ins, for a PDF original only. The self-test also validates the committed record
of the PDF stand-ins (stand_ins_self_test) and runs the OS cases.

First written as a CANDIDATE (mission CURR-OFFERING-INTERPRETATION-RECORD-V01-001, 2026-09-24);
contract:course_offering_interpretation is lifecycle active since that owner activation of 2026-09-27
(decisions/authoring/course_draft_offering_route_activation.yml). The record's rules live in
scripts/_course_offering_interpretation.py - the closed grammar,
the typed corroboration and dependency checks, classification propagation, the mechanical field resolution, and
the question, gap, identity, and revision rules - and this executable applies them:

  * --path <record> --input-root <root>: every finding for ONE record, each with a named code. The input root is
    the directory the record's source paths are relative to (for the committed fixtures, the repository root).
  * --self-test: every committed positive record under examples/course_offering_interpretation_fixtures/records/
    validates clean; one record id and revision carry one content digest across that set; and every committed
    case under cases/ - an in-memory mutation of a positive record, optionally with in-memory source patches -
    produces EXACTLY its declared set of finding codes (an empty set for a positive variant). Nothing is written:
    mutations and patches live in memory, and a patched source is rebound to its patched digest in memory.

Exit 0 = clean; 1 = findings; 2 = a usage error. Evidence, not certification: a clean record is a reading whose
quotes occur in its syllabus, whose typed values those quotes state under bounded rules, and whose classes,
dependencies, and identity obey the admitted rules. It is not a certification that the reading is right.
"""
import argparse
import glob
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import yaml  # noqa: E402

import _course_offering_interpretation as coi  # noqa: E402

ROOT = os.path.dirname(HERE)
CHECK_ID = "check:course_offering_interpretation"
FIXTURES = os.path.join(ROOT, "examples", "course_offering_interpretation_fixtures")
RECORDS = os.path.join(FIXTURES, "records")
CASES = os.path.join(FIXTURES, "cases")
ROUTE_RECORDS = os.path.join(FIXTURES, "route", "records")   # the ordinary route's fixtures (grammar 0.2.0)
# the syllabus start's fixtures (grammar 0.3.0, CURR-STUDIO-SYLLABUS-START-V01-001), kept apart like the route's
THIRD_RECORDS = os.path.join(FIXTURES, "third_edition", "records")
# the PDF stand-ins' fixture (contract 0.4.0, CURR-STUDIO-THREE-STEPS-V01-001), kept apart in the same way
STAND_INS_RECORDS = os.path.join(FIXTURES, "pdf_stand_ins", "records")
CASE_KEYS = ("schema_type", "case_id", "title", "base", "expect_codes")
CASE_OPTIONAL = ("mutations", "source_patches", "rebind_patched_sources", "note")


def validate_record(record, input_root, repo_root=None, overrides=None):
    """Every finding for one record, as {code, where, detail} mappings, in a deterministic order."""
    return coi.validate_record(record, input_root, repo_root or ROOT, overrides)


def validate_path(path, input_root):
    try:
        record = coi.load_record(path)
    except (OSError, yaml.YAMLError) as exc:
        return [{"code": "NOT_A_RECORD", "where": path, "detail": "unreadable or unparseable: %s" % str(exc)[:200]}]
    return validate_record(record, input_root)


def positive_records():
    """(name, record) for every committed positive record, in name order."""
    out = []
    for path in sorted(glob.glob(os.path.join(RECORDS, "*.yml"))):
        out.append((os.path.relpath(path, FIXTURES).replace("\\", "/"), coi.load_record(path)))
    return out


def load_cases():
    """Every committed case, in file then list order: (source file, case mapping)."""
    out = []
    for path in sorted(glob.glob(os.path.join(CASES, "*.yml"))):
        with open(path, encoding="utf-8") as fh:
            items = yaml.safe_load(fh) or []
        for item in items:
            out.append((os.path.basename(path), item))
    return out


def _source_bytes(record, key):
    srcs = record.get("sources") or {}
    binding = srcs.get("syllabus" if key == "syllabus" else "schedule_calendar") or {}
    with open(os.path.join(ROOT, *str(binding.get("path")).split("/")), "rb") as fh:
        return fh.read()


def materialize_case(case):
    """(record, overrides) for one case: its base record, its in-memory source patches, and its mutations."""
    problems = []
    if not isinstance(case, dict) or case.get("schema_type") != coi.CASE_SCHEMA:
        return None, None, ["a case is a mapping with schema_type %s" % coi.CASE_SCHEMA]
    missing = [k for k in CASE_KEYS if k not in case]
    unknown = [k for k in case if k not in CASE_KEYS + CASE_OPTIONAL]
    if missing or unknown:
        return None, None, ["case keys: missing %s, unknown %s" % (missing, unknown)]
    base = coi.load_record(os.path.join(FIXTURES, *str(case["base"]).split("/")))
    overrides = {}
    for key, patches in sorted((case.get("source_patches") or {}).items()):
        if key not in ("syllabus", "schedule"):
            return None, None, ["source_patches names %r; only syllabus and schedule" % key]
        overrides[key] = coi.patch_bytes(_source_bytes(base, key), patches)
    record = coi.apply_mutations(base, case.get("mutations"))
    if case.get("rebind_patched_sources", True):
        for key, data in overrides.items():
            binding = record["sources"]["syllabus" if key == "syllabus" else "schedule_calendar"]
            binding["sha256"] = coi.bytes_digest(data)
    return record, overrides, problems


def run_case(case):
    """(ok, detail, findings) for one case: the finding codes must equal the declared set exactly."""
    record, overrides, problems = materialize_case(case)
    if problems:
        return False, "; ".join(problems), []
    findings = validate_record(record, ROOT, overrides=overrides)
    got = sorted({f["code"] for f in findings})
    want = sorted(set(case.get("expect_codes") or []))
    if got != want:
        return False, "expected codes %s, got %s: %s" % (want, got, "; ".join(
            "%s at %s (%s)" % (f["code"], f["where"], f["detail"][:140]) for f in findings[:6])), findings
    return True, "codes %s" % (got or "none: the variant validates"), findings


def self_test(verbose=True):
    errors = []

    def say(line):
        if verbose:
            print(line)

    records = positive_records()
    if not records:
        errors.append("no committed positive records under %s" % RECORDS)
    for name, record in records:
        findings = validate_record(record, ROOT)
        if findings:
            errors.append("positive record %s does not validate: %s" % (name, "; ".join(
                "%s at %s (%s)" % (f["code"], f["where"], f["detail"][:120]) for f in findings[:4])))
            say("  FAIL positive %s" % name)
        else:
            say("  ok   positive %s  (%s)" % (name, coi.record_identity(record)["record_digest"][:12]))
    reused = coi.revision_identity_problems(records)
    for f in reused:
        errors.append("%s: %s" % (f["code"], f["detail"]))
    cases = load_cases()
    if not cases:
        errors.append("no committed cases under %s" % CASES)
    seen = set()
    for source, case in cases:
        cid = str((case or {}).get("case_id"))
        if cid in seen:
            errors.append("case id %s repeats" % cid)
        seen.add(cid)
        ok, detail, _findings = run_case(case)
        say("  %s %s %s - %s" % ("ok  " if ok else "FAIL", cid, str(case.get("title"))[:90], detail[:220]))
        if not ok:
            errors.append("case %s (%s): %s" % (cid, source, detail))
    errors.extend(route_self_test(say))
    errors.extend(third_edition_self_test(say))
    errors.extend(stand_ins_self_test(say))
    return errors


def stand_ins_records():
    """(name, record) for every committed record of the PDF stand-ins (contract 0.4.0), in name order (kept apart from
    the other records so the earlier proofs' counts are unchanged)."""
    return [(os.path.relpath(p, FIXTURES).replace("\\", "/"), coi.load_record(p))
            for p in sorted(glob.glob(os.path.join(STAND_INS_RECORDS, "*.yml")))]


def stand_ins_self_test(say):
    """Contract 0.4.0 (CURR-STUDIO-THREE-STEPS-V01-001, T1): each committed record of the PDF stand-ins validates clean,
    declares grammar 0.3.0 in the ordinary scope, and binds a converted text by a conversion block from a PDF original
    whose pdf_stand_ins entry holds both counts; one record id and revision carry one content. Reads only."""
    errors = []
    records = stand_ins_records()
    if not records:
        errors.append("no committed stand-ins records under %s" % STAND_INS_RECORDS)
    for name, record in records:
        findings = validate_record(record, ROOT)
        say("  %s stand-ins %s" % ("ok  " if not findings else "FAIL", name))
        if findings:
            errors.append("stand-ins record %s does not validate: %s" % (name, "; ".join(
                "%s at %s" % (f["code"], f["where"]) for f in findings[:4])))
        conversion = ((record.get("sources") or {}).get("syllabus") or {}).get("conversion") or {}
        entry = conversion.get("pdf_stand_ins")
        if record.get("grammar_version") != coi.THIRD_EDITION or record.get("scope") != coi.ORDINARY_SCOPE \
                or (conversion.get("original") or {}).get("format") != "pdf" or not isinstance(entry, dict) \
                or sorted(entry) != sorted(coi.PDF_STAND_INS_KEYS):
            errors.append("stand-ins record %s is not an ordinary record of grammar %s from a PDF original carrying "
                          "pdf_stand_ins" % (name, coi.THIRD_EDITION))
    for f in coi.revision_identity_problems(records):
        errors.append("%s: %s" % (f["code"], f["detail"]))
    return errors


def third_edition_records():
    """(name, record) for every committed grammar-0.3.0 fixture record, in name order (kept apart from the positive and
    route records so the earlier proofs' counts are unchanged)."""
    return [(os.path.relpath(p, FIXTURES).replace("\\", "/"), coi.load_record(p))
            for p in sorted(glob.glob(os.path.join(THIRD_RECORDS, "*.yml")))]


def third_edition_self_test(say):
    """The syllabus start's committed records (CURR-STUDIO-SYLLABUS-START-V01-001): each validates clean, declares
    grammar 0.3.0 in the ordinary scope and binds a converted text by a conversion block; one record id and revision
    carry one content; and every later revision supersedes its predecessor by canonical digest. Reads only."""
    errors = []
    records = third_edition_records()
    if not records:
        errors.append("no committed third-edition records under %s" % THIRD_RECORDS)
    for name, record in records:
        findings = validate_record(record, ROOT)
        say("  %s third edition %s" % ("ok  " if not findings else "FAIL", name))
        if findings:
            errors.append("third-edition record %s does not validate: %s" % (name, "; ".join(
                "%s at %s" % (f["code"], f["where"]) for f in findings[:4])))
        syllabus = (record.get("sources") or {}).get("syllabus") or {}
        if record.get("grammar_version") != coi.THIRD_EDITION or record.get("scope") != coi.ORDINARY_SCOPE \
                or not isinstance(syllabus.get("conversion"), dict):
            errors.append("third-edition record %s is not an ordinary record of grammar %s with a conversion block"
                          % (name, coi.THIRD_EDITION))
        later = record.get("supersedes")
        if record.get("revision", 1) > 1 and not (isinstance(later, dict) and later.get("record_digest") == (
                coi.record_identity(coi.load_record(os.path.join(ROOT, *str(later.get("path")).split("/"))))
                ["record_digest"])):
            errors.append("third-edition record %s does not supersede its predecessor by canonical digest" % name)
    for f in coi.revision_identity_problems(records):
        errors.append("%s: %s" % (f["code"], f["detail"]))
    return errors


def route_records():
    """(name, record) for every committed ordinary-route fixture record, in name order (kept apart from the positive
    records above so the earlier proofs' counts are unchanged)."""
    return [(os.path.relpath(p, FIXTURES).replace("\\", "/"), coi.load_record(p))
            for p in sorted(glob.glob(os.path.join(ROUTE_RECORDS, "*.yml")))]


def route_self_test(say):
    """The route's committed records (CURR-SYLLABUS-TO-PLAN-V01-001) and its owner activation
    (CURR-SYLLABUS-TO-PLAN-INTEGRATION-ACTIVATION-V01-001): its fixture records validate clean; its proposal and its
    synthetic evaluation source validate; Matt Hester's owner activation stands at its fixed path in the committed
    repository, validates against the committed proposal, and is exactly what the gate's own read returns; NO synthetic
    evaluation authority stands there (synthetic evaluation lives only in disposable validation worlds); and degraded
    authority records are refused, degraded copies of the actual owner activation among them. Reads only; nothing is
    written."""
    errors = []
    records = route_records()
    if not records:
        errors.append("no committed route records under %s" % ROUTE_RECORDS)
    for name, record in records:
        findings = validate_record(record, ROOT)
        say("  %s route %s" % ("ok  " if not findings else "FAIL", name))
        if findings:
            errors.append("route record %s does not validate: %s" % (name, "; ".join(
                "%s at %s" % (f["code"], f["where"]) for f in findings[:4])))
        if record.get("scope") != coi.ORDINARY_SCOPE or record.get("grammar_version") != coi.GRAMMAR_VERSION:
            errors.append("route record %s is not an ordinary-scope record of grammar %s" % (name, coi.GRAMMAR_VERSION))
    proposal_path = os.path.join(ROOT, *coi.ROUTE_PROPOSAL_PATH.split("/"))
    proposal = coi.load_record(proposal_path) if os.path.isfile(proposal_path) else None
    for e in coi.validate_route_proposal(proposal):
        errors.append("the route proposal: %s" % e)
    synthetic = coi.load_record(os.path.join(ROOT, *coi.ROUTE_SYNTHETIC_SOURCE.split("/")))
    for e in coi.validate_route_authority(synthetic, root=ROOT, expected_kind="synthetic_evaluation"):
        errors.append("the route's synthetic evaluation source: %s" % e)
    # The committed authorities (2026-09-27): Matt Hester's owner activation stands and validates, and the gate's own
    # read returns exactly it; no synthetic evaluation authority stands in the committed repository.
    synthetic_rel = coi.ROUTE_AUTHORITY_PATHS["synthetic_evaluation"]
    if os.path.exists(os.path.join(ROOT, *synthetic_rel.split("/"))):
        errors.append("a route synthetic_evaluation record stands at %s in the committed repository; synthetic "
                      "evaluation lives only in disposable validation worlds" % synthetic_rel)
    owner_rel = coi.ROUTE_AUTHORITY_PATHS["ordinary_activation"]
    owner_path = os.path.join(ROOT, *owner_rel.split("/"))
    actual, unreadable = None, None
    if os.path.isfile(owner_path):
        try:
            actual = coi.load_record(owner_path)
        except (OSError, UnicodeDecodeError, yaml.YAMLError) as exc:
            unreadable = " ".join(str(exc).split())[:160]
    if unreadable is not None:
        errors.append("the committed owner activation at %s is not readable YAML (%s)" % (owner_rel, unreadable))
        actual = None
    elif not isinstance(actual, dict):
        errors.append("no owner activation of the route stands at %s as a record; Matt Hester activated the route on "
                      "2026-09-27" % owner_rel)
        actual = None
    else:
        for e in coi.validate_route_authority(actual, root=ROOT, expected_kind="ordinary_activation"):
            errors.append("the committed owner activation: %s" % e)
        try:
            read = coi.route_authority({"scope": coi.ORDINARY_SCOPE}, ROOT)
        except coi.InterpretationError as exc:
            errors.append("the gate's own read refused the committed owner activation: %s"
                          % " ".join(str(exc).split())[:300])
        else:
            want = {"kind": "ordinary_activation", "record": owner_rel, "sha256": coi.file_digest(owner_path)}
            if read != want:
                errors.append("the gate's own read returned %r, not the committed owner activation %r" % (read, want))
    ordinary = {"schema_type": coi.ROUTE_AUTHORITY_SCHEMA, "authority_id": "cdo-activation-self-test",
                "authority_kind": "ordinary_activation", "status": "ratified", "decision_maker": "Casey Human Owner",
                "recorded_by": "self-test (in memory)", "decision_source": "explicit_decision_in_session",
                "activated_on": "2099-01-01", "capability": dict(synthetic.get("capability") or {}),
                "grants_no_authority": {k: False for k in coi.ROUTE_NO_AUTHORITY_KEYS},
                "meaning": "an in-memory activation shape; not an activation of anything"}
    if coi.validate_route_authority(ordinary, root=ROOT, expected_kind="ordinary_activation"):
        errors.append("a sound in-memory ordinary activation shape was refused: %s"
                      % coi.validate_route_authority(ordinary, root=ROOT)[:2])
    degradations = {
        "non-human decider": dict(ordinary, decision_maker="the offering route kernel"),
        "recorder equals decider": dict(ordinary, recorded_by="Casey Human Owner"),
        "other decision source": dict(ordinary, decision_source="inferred_from_context"),
        "changed proposal digest": dict(ordinary, capability={"record": coi.ROUTE_PROPOSAL_PATH, "sha256": "0" * 64}),
        "flipped flag": dict(ordinary, grants_no_authority=dict(ordinary["grants_no_authority"], real_course_run=True)),
        "unknown key": dict(ordinary, admits=[]),
        "missing key": {k: v for k, v in ordinary.items() if k != "meaning"},
        "date before the proposal": dict(ordinary, activated_on="2020-01-01"),
        "synthetic claims a decision": dict(synthetic, decision_maker="Casey Human Owner"),
        "synthetic admits a real syllabus": dict(synthetic, admits=[dict((synthetic.get("admits") or [{}])[0],
                                                                         syllabus="Teaching/offering-records/x.tex")]),
        "synthetic admits a real label": dict(synthetic, admits=[dict((synthetic.get("admits") or [{}])[0],
                                                                      course_label="MATH 21003")]),
        "synthetic drifted syllabus digest": dict(synthetic, admits=[dict((synthetic.get("admits") or [{}])[0],
                                                                          syllabus_sha256="0" * 64)]),
        "self-named decider": dict(ordinary, decision_maker="cdo-activation-self-test"),
        "null document": None,
        "synthetic admits a non-Markdown syllabus": dict(synthetic, admits=[dict(
            (synthetic.get("admits") or [{}])[0],
            syllabus=coi.ROUTE_SYNTHETIC_ROUTE + "inputs/syllabus.syn-4101-statistics.txt")]),
    }
    if actual is not None:
        # degraded copies of the ACTUAL owner activation, in memory only: each one refuses
        flags = dict(actual.get("grants_no_authority") or {})
        degradations.update({
            "the actual activation with a machine decider": dict(actual, decision_maker="the offering route kernel"),
            "the actual activation recorded by its decider": dict(actual, recorded_by=actual.get("decision_maker")),
            "the actual activation from another source": dict(actual, decision_source="inferred_from_context"),
            "the actual activation over a changed proposal": dict(actual, capability={
                "record": coi.ROUTE_PROPOSAL_PATH, "sha256": "0" * 64}),
            "the actual activation with a flipped flag": dict(actual, grants_no_authority=dict(
                flags, course_plan_approval=True)),
            "the actual activation with an unknown key": dict(actual, admits=[]),
            "the actual activation without its meaning": {k: v for k, v in actual.items() if k != "meaning"},
            "the actual activation dated before the proposal": dict(actual, activated_on="2020-01-01"),
            "the actual activation relabelled synthetic": dict(actual, authority_kind="synthetic_evaluation"),
        })
    for label, record in degradations.items():
        if not coi.validate_route_authority(record, root=ROOT):
            errors.append("a degraded route authority (%s) was NOT refused" % label)
    say("  %s route proposal, synthetic source, the committed owner activation, no committed synthetic authority, "
        "%d degraded authorities refused" % ("ok  " if not errors else "FAIL", len(degradations)))
    return errors


def main(argv=None):
    ap = argparse.ArgumentParser(description="Check a course offering interpretation record (read-only).")
    ap.add_argument("--path", help="one record to check")
    ap.add_argument("--input-root", help="the directory the record's source paths are relative to")
    ap.add_argument("--self-test", action="store_true", help="the committed positive records and cases")
    a = ap.parse_args(argv)
    if a.self_test:
        errors = self_test()
        print("=== %s self-test ===" % CHECK_ID)
        for e in errors:
            print("  ERROR: %s" % e)
        print("RESULT: %d ERROR" % len(errors))
        print("VERDICT: %s" % ("OK (evidence, not certification)" if not errors else "FAIL"))
        return 1 if errors else 0
    if not a.path or not a.input_root:
        ap.print_usage()
        print("ERROR: --path and --input-root are both required outside --self-test")
        return 2
    findings = validate_path(a.path, a.input_root)
    for f in findings:
        print("  %s at %s: %s" % (f["code"], f["where"], f["detail"]))
    print("RESULT: %d ERROR" % len(findings))
    print("VERDICT: %s" % ("OK (evidence, not certification)" if not findings else "FAIL"))
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
