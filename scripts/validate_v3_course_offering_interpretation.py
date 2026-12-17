#!/usr/bin/env python3
"""validate_v3_course_offering_interpretation - the focused synthetic proof of the course offering interpretation
record (first a CANDIDATE, mission CURR-OFFERING-INTERPRETATION-RECORD-V01-001, 2026-09-24, corrected by
CURR-OFFERING-INTERPRETATION-RECORD-V01-002 and again by CURR-OFFERING-INTERPRETATION-RECORD-V01-003 after Codex's
reviews; active since Matt Hester's owner activation of the ordinary Course Draft route on 2026-09-27).

Evidence, not certification. Exit 0 = clean; prints RESULT: N ERROR. Everything it proves is over SYNTHETIC
fixtures: the two new synthetic syllabi copied into examples/course_offering_interpretation_fixtures/inputs/, the
synthetic HIST 3190 schedule record written beside them, the corrective's synthetic MATH 101 syllabus and schedule,
and three COMMITTED fixture syllabi it references by path and digest without rewriting
(examples/course_draft_fixtures/syllabus.standard_three_credit.md,
examples/instructor_guide_program_fixtures/course_sources/{syllabus.md,schedule.yml}, and
examples/assessment_program_fixtures/syllabus.synthetic_full_term.md). No real course, plan, generated course,
assessment, key, rubric, or student material is read.

ISOLATION. Every world it builds is allocated through scripts/_scratch.py, off this repository, and discarded.
The receiving workflows are exercised in those worlds through THEIR OWN VALIDATORS' committed-fixture preparation:
validate_v3_course_draft.build_world (standard mode), validate_v3_assessment_program.Session with the full-term
declarations, and validate_v3_instructor_guide_program._new_world - imported, not copied. The Assessment Program
validator allocates its own validation world at import (and points the program kernels' ledgers into it); it is
imported once, on first use, and its world is discarded at the end of the run. The weekly kernel's
synthetic-validation seam (EXECUTION_ROOT) is re-pointed into the world for the Program resolution and restored.
The repository tree digest and `git status --porcelain` are proved unchanged.

COVERAGE (CONTROL.md section 4 evidence items):
  item 1  OI01 positive records, identities, all entry kinds   ON01-ON86 one negative case per rule code
          OV01-OV08 positive variants   OI02 every finding code exercised   OI03 validator-level refusals
  item 2  OI04 quote-occurrence parity with both kernels   OI05 no normalizer or digest of its own
          OI06 typed values: positive, wrong value, wrong association   OI07 bounded precedence and conflicts
  item 3  OI08 Course Draft plan.clean.yml   OI09 Assessment Program full-term calendar
          OI10 Instructor Guide Program request   OI11 a fragment is never a plan
  item 4  OI12 coherent labels   OI13 hyphenated label   OI14 a spelling decision is not syllabus words
          OI15 the Week 6 shape refuses; the existing checker's rule is keys only
  item 5  OI16 direct   OI17 indirect paraphrase   OI18 approved transform   OI19 shared number and words
          OI20 Assessment Program scope   OI21 passage re-check   OI22 provenance and allowlist
  item 6  OI23 sparse outline   OI24 missing credits   OI25 optional instructor   OI26 missing schedule
          OI27 proposed outcomes   OI28 one workflow completes   OI29 carried blockers   OI30 other blockers
  item 7  OI31 deterministic derivation   OI32 immutable revision identities, wrong predecessor digest
  item 8  OI33 contract and module agree   OI34 registration and pins   OI35 blocker codes exercised
          OI36 zero-write proof

CORRECTIVE V01-002 (CONTROL.md section 2 of that mission; the new committed cases are in cases/corrective_cases.yml):
  R1  OI37 one resolved weight per component: association, swaps, a component asserted twice, duplicate supporting
          evidence, a component without a weight, one percentage claimed twice (typed rows in OI06 as well)
  R2  OI39 confirmed label, title, term, week count keep the guide derivable and unchanged
      OI40 confirmed term boundaries keep the Assessment Program calendar; receiving checks pass
      OI41 confirmed boundaries keep the guide's term-boundary rows   OI42 changed values have no support
      OI43 private and mismatched support
  R3  OI44 MATH 101 with section 101 in three outputs; receiving checkers   OI45 MATH-101, a coincident suffix
      OI46 explicit combination refuses by named components; an unresolved ambiguity blocks; a decision settles it
      OI47 the existing fixture identities are unchanged
  R4  OI48 every direct import and binding of this proof is registered in the suite obligations
  receiving  OI38 the MATH 101 fragments pass the Course Draft, Assessment Program, and Program checks
Changed expectations of the first candidate's cases, each for the stated reason: OI01 (nine positive records; every
revision above 1 names its predecessor), OI12/OI13/OI18/OI20/OI24/OI29 (hist-3190.r2's Assessment Program calendar end
has no source support, so those cases use the successor r3 and assert the r2 outcome explicitly), OI13 (the
doubled-offering ending check applies only where the label's final component is not the offering; otherwise the
explicit components decide), OI31 (the derivation count), and OI09 (the Assessment Program world is discarded at the
end of the run rather than inside the case).

CORRECTIVE V01-003 (CONTROL.md sections 2-5 of that mission; the new committed cases are in
cases/corrective_v01_003_cases.yml):
  C1  OI49 privacy through the source-support relation: the required counterexample OV26, its public contrast OV27, a
          longer chain OV28, direct confirmation privacy ON93/OV29, an unrelated equal value OV30, coalesced facts OV31
      OI50 every emitted field's origins are exactly its support-aware closure (the call-site audit, all derivations)
  C2  OI51 calendar rows keep governors and full support (OV14, OV12); a private governor OV32, mixed support OV33, and
          private-only boundaries OV34 refuse by name; the changed-boundary and absent-boundary behaviour is retained
  C3  OI52 a bounded identity battery; combinations ON94-ON98 by named components; the unresolved OV35 blocks; its
          human settlement OV36 is disclosed as such; section_free rests only on affirmative evidence
  C4  OI53 eligible attached quotes: the extended program calendar OV37, decision-only no-class dates OV38, OV21's guide,
          a guide row OV39, a changed end with fresh evidence OV40, confirmations that keep citing facts OV41, with the
          receiving checks   OI54 wrong value, role, absence, partial date, weekday, range, sitting, stale evidence,
          private direct and indirect support   OI55 evidence kinds recorded; an attached quote is never a fact
Changed expectations of V01-002's cases, each for the stated reason: OI43 (OV21's guide now derives, the approved C4
change: its attached quote passes the typed term rule), OI12/OI13/OI44/OI45 (the display check reads the label's
final alphanumeric component, since the joiner list is retired; their assertions are unchanged), OI31 (174 derivations),
and OI33 (two more contract tables compared).

GRAMMAR 0.2.0 (CURR-SYLLABUS-TO-PLAN-V01-001, 2026-09-26): every case above runs unchanged (the committed records
declare the first edition they need, and ON03's first-edition record relabelled 0.2.0 still refuses); the ordinary
route's own proof is scripts/validate_v3_course_draft_offering_route.py, and the committed cases OR01-OR16 run here
with the rest.
  0.2.0  OI56 the contract states the second edition's tables as the module holds them: the edition rule, the second-
          edition fields, the route gate's fixed paths, and the plan request's blocker codes; the check record is 0.2.0

OWNER ACTIVATION (CURR-SYLLABUS-TO-PLAN-INTEGRATION-ACTIVATION-V01-001, 2026-09-27): OI56 also finds the contract and
check record active, and corroborates Matt Hester's owner activation at the path the contract's route gate names: it
stands with no carriage return, validates against the committed proposal, records his in-session decision of
2026-09-27, and is exactly what the gate's own read returns, while no synthetic evaluation authority stands in the
committed repository; the activation and the proposal it re-measures are the records OI56 reads, and it asserts they
oblige this proof. The lifecycle clauses of OI33 (the contract) and OI34 (the check record) now expect `active`, each
for that reason; every other assertion of both cases is unchanged.

GRAMMAR 0.3.0 (CURR-STUDIO-SYLLABUS-START-V01-001, 2026-10-25): every case above runs unchanged; the committed cases
OT01-OT34 (cases/third_edition_cases.yml, on the third-edition records under third_edition/records/) run here with the
rest, and OI02 finds the thirteen new finding codes among them.
  0.3.0  OI56 now finds the contract and check record at 0.3.0 and the module's three editions (the one assertion that
          changes with the version; the second edition's tables and the owner activation are read as before)
         OI57 the third edition's tables as the module holds them; its three records validate with their conversions
          (a Word and a PDF original); positive records stay first edition and route records second
         OI58 an undisposed proposal blocks the complete derivation (PROPOSAL_UNDISPOSED) and resolves no value;
          dispositions let the same reading derive

CONTRACT 0.4.0 (CURR-STUDIO-THREE-STEPS-V01-001, 2026-10-28, Matt Hester's T1): every case above runs unchanged, but
OI56, whose version assertion moves to 0.4.0; the committed cases OS01-OS09 (cases/pdf_stand_ins_cases.yml) run here
with the rest, and need no new finding code.
  0.4.0  OI59 the third edition's conversion block's one optional entry, pdf_stand_ins, as the module holds it; the
          committed record under pdf_stand_ins/records/ validates with both counts; no earlier record carries one

D6 (CURR-HARNESS-V1-AUDIT-FIX-001, 2026-12-12, Matt Hester's Phase 2 approval): the typed rules admit five more syllabus
shapes; the contract version is unchanged.
  D6     OI06 new typed rows: a headed three-column table, decimal weights, a parenthetical before the connector,
          abbreviated months, and day-range endpoints, each with its refusals (a header naming two weight columns, a
          component labelling two rows, three decimal places, a percentage or a conjunction in the parenthetical, a
          day inside a range, a cross-month range, a non-standard abbreviation)
         OI60 whole records: abbreviated months admitted and never cited by the Assessment Program (it blocks
          AP_CALENDAR_EVIDENCE_MISSING by name); a day range's endpoints reach the program calendar and its receiving
          checks; decimal weights in a headed table sum exactly to 100
Changed expectations, each for that reason: OI06's "Jan. 11, 2027" row is now admitted, and its rule that every admitted
date is one the Assessment Program's rule admits exempts exactly the abbreviated-month passages (which OI60 proves the
program never cites); OI54's hist-3190.r2 row now names May 7 as a range endpoint under the start cue "run", so r2
stays blocked for that stated reason.
"""
import ast
import copy
import os
import re
import shutil
import subprocess
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import yaml  # noqa: E402

import _assessment_program as prog  # noqa: E402
import _course_draft as cd  # noqa: E402
import _course_offering_interpretation as coi  # noqa: E402
import _instructor_guide_program as igp  # noqa: E402
import _scratch as scratch  # noqa: E402
import _validator_runtime as rt  # noqa: E402
import _weekly_instructor_guide as wig  # noqa: E402
import authoring_draft_grant as adg  # noqa: E402
import check_assessment_program_plan_structure as ap_plan  # noqa: E402
import check_course_draft_plan_structure as cd_plan  # noqa: E402
import check_course_offering_interpretation as coi_check  # noqa: E402
import check_instructor_guide_program_plan_structure as igp_plan  # noqa: E402
import polish_engine as pe  # noqa: E402
import polish_workbench as wb  # noqa: E402
import validate_v3_course_draft as vcd  # noqa: E402  (its committed-fixture world preparation)
import validate_v3_instructor_guide_program as vigp  # noqa: E402  (its committed-fixture world preparation)

ROOT = os.path.dirname(HERE)
FIXTURES = coi_check.FIXTURES
CONTRACT = os.path.join(ROOT, "contracts", "shared", "course_offering_interpretation.yml")
CHECK_RECORD = os.path.join(ROOT, "checks", "shared", "course_offering_interpretation.yml")
PREDECESSOR_INPUT_DIGESTS = {   # CURR-SYLLABUS-CONFIGURATION-DESIGN-V01-001 worker/inputs, as copied
    "inputs/hist-3190-seminar-syllabus.md": "b265926850b24d0adb392132c2d12bd23554a190d9db43f43231ec699187a9d1",
    "inputs/data-2990-outline.md": "37e7e006f99ea714b0aff662137a3d3509dbc6b3dd732ff3ec5c5a8ab4940db4",
}
PINNED_INPUTS = ("inputs/hist-3190-seminar-syllabus.md", "inputs/data-2990-outline.md", "inputs/hist-3190-schedule.yml",
                 "inputs/math-101-syllabus.md", "inputs/math-101-schedule.yml")
VALIDATOR_LEVEL_CODES = ("NOT_A_RECORD", "SOURCE_NOT_UTF8", "REVISION_IDENTITY_REUSED")
R3_BASE = "records/hist-3190.r3.yml"
PROOF_KEY, CHECK_KEY = "course_offering_interpretation", "course_offering_interpretation_check"

ERRORS = []
COUNT = [0]
_cases = rt.PrintingCases(COUNT, ERRORS, detail_excerpt=700)
SEEN_BLOCKERS = set()
_WORK = {}
_AP = {}


# =====================================================================================================
# helpers
# =====================================================================================================
def work(name):
    """A fresh directory for one case inside this run's one scratch allocation."""
    if "root" not in _WORK:
        _WORK["root"] = str(scratch.new_scratch_dir("coi-validation-"))
    path = os.path.join(_WORK["root"], name)
    os.makedirs(path)
    return path


def record(name):
    return coi.load_record(os.path.join(FIXTURES, "records", name))


def case(case_id):
    for _source, c in coi_check.load_cases():
        if c.get("case_id") == case_id:
            rec, overrides, problems = coi_check.materialize_case(c)
            assert not problems, problems
            return rec, overrides
    raise AssertionError("no committed case %s" % case_id)


def case_on(case_id, base):
    """A committed case's scenario - its mutations and source patches, unchanged - applied to another committed base
    record. Used where a scenario written against hist-3190.r2 concerns something other than r2's unsupported program
    calendar end, and the successor r3 carries every entry the scenario touches."""
    for _source, c in coi_check.load_cases():
        if c.get("case_id") == case_id:
            rec, overrides, problems = coi_check.materialize_case(dict(c, base=base))
            assert not problems, problems
            return rec, overrides
    raise AssertionError("no committed case %s" % case_id)


def ap_session(tag):
    """A fresh Assessment Program validator session over the full-term fixture syllabus, prepared by that validator's
    own Session. The validator is imported once, on first use (it allocates its validation world at import), and its
    world is discarded at the end of the run."""
    import validate_v3_assessment_program as vap   # allocates its own validation world at import
    _AP["module"] = vap
    return vap.Session(work("ap-" + tag), "session", "app-coi-%s" % tag,
                       syllabus_fixture="syllabus.synthetic_full_term.md")


def scheme(rec, overrides=None):
    return coi.analyze(rec, ROOT, overrides=overrides)["pseudo"]["assessment_program.grading_scheme"]


def pairs(result):
    return [(b["code"], b["where"]) for b in result["blockers"]]


def identity_status(rec, overrides=None):
    return coi.analyze(rec, ROOT, overrides=overrides)["label_offering"]["status"]


def without_blockers(fragment):
    return {k: v for k, v in (fragment or {}).items() if k != "unresolved_blockers"}


def derive(rec, destination, overrides=None, choices=None):
    result = coi.derive(rec, destination, input_root=ROOT, overrides=overrides, choices=choices)
    SEEN_BLOCKERS.update(b["code"] for b in result["blockers"])
    return result


def codes(result):
    return sorted({b["code"] for b in result["blockers"]})


def expect(condition, message):
    if not condition:
        raise AssertionError(message)


def get(mapping, dotted):
    node = mapping
    for part in dotted.split("."):
        node = node[part]
    return node


def all_derivations():
    """Every committed positive record and variant, derived for every destination with default choices."""
    out = []
    for name, rec in coi_check.positive_records():
        for d in coi.DESTINATIONS:
            out.append((name, d, rec, None, derive(rec, d)))
    for _source, c in coi_check.load_cases():
        if c.get("case_id", "").startswith("OV"):
            rec, overrides = case(c["case_id"])
            for d in coi.DESTINATIONS:
                out.append((c["case_id"], d, rec, overrides, derive(rec, d, overrides=overrides)))
    return out


# =====================================================================================================
# item 1 - grammar, bindings, five classes, revision linkage, capability gaps
# =====================================================================================================
def oi01():
    records = coi_check.positive_records()
    # nine since V01-002: the first candidate's seven, preserved unchanged, plus the successor hist-3190.r3 and the
    # corrective's math-101.r1
    expect(len(records) == 9, "expected nine committed positive records, found %d" % len(records))
    for name, rec in records:
        findings = coi.validate_record(rec, ROOT)
        expect(not findings, "%s: %s" % (name, findings[:3]))
    expect(not coi.revision_identity_problems(records), "a record id and revision carry two contents")
    kinds = {cls for _n, rec in records for cls, section, _k in coi.SECTIONS if rec.get(section)}
    expect(kinds == {"fact", "interpretation", "default", "decision", "question", "gap"},
           "the positive records do not exercise every entry kind: %s" % sorted(kinds))
    linked = [rec for _n, rec in records if rec.get("revision", 1) > 1]
    expect(len(linked) == 3 and all(r["supersedes"]["record_digest"] == coi.record_identity(
        coi.load_record(os.path.join(ROOT, *r["supersedes"]["path"].split("/"))))["record_digest"] for r in linked),
        "the three later revisions (two revision 2, one revision 3) must name their predecessors by canonical digest")


def battery_case(c):
    def body():
        ok, detail, _findings = coi_check.run_case(c)
        expect(ok, detail)
    return body


def oi02():
    declared = set(coi.FINDING_CODES)
    exercised = set()
    for _source, c in coi_check.load_cases():
        for code in c.get("expect_codes") or []:
            expect(code in declared, "case %s expects an undeclared code %s" % (c["case_id"], code))
            exercised.add(code)
    missing = sorted(declared - exercised - set(VALIDATOR_LEVEL_CODES))
    expect(not missing, "finding codes no committed case exercises: %s" % missing)


def oi03():
    got = sorted({f["code"] for f in coi.validate_record(["not", "a", "mapping"], ROOT)})
    expect(got == ["NOT_A_RECORD"], "a list is not a record: %s" % got)
    rec = record("hist-3190.r1.yml")
    bad = b"\xff\xfe not utf-8"
    rec = copy.deepcopy(rec)
    rec["sources"]["syllabus"]["sha256"] = coi.bytes_digest(bad)
    got = sorted({f["code"] for f in coi.validate_record(rec, ROOT, overrides={"syllabus": bad})})
    expect(got == ["SOURCE_NOT_UTF8"], "undecodable syllabus bytes: %s" % got)


# =====================================================================================================
# item 2 - quote-occurrence parity, typed values, bounded conflicts
# =====================================================================================================
PARITY_TEXT = "Credits: 3 (three lecture\n   hours per week).\tTerm: Fall 2099. Delivery: in-person lecture"
PARITY_BATTERY = (
    ("Credits: 3 (three lecture hours per week).", True, "line break and indentation collapse"),
    ("Credits:   3\n(three lecture hours per week).", True, "whitespace-only difference in the quote"),
    ("Term: Fall 2099.", True, "a tab and a no-break space are whitespace"),
    ("  Delivery: in-person lecture  ", True, "outer whitespace"),
    ("credits: 3", False, "case is kept"),
    ("Delivery: in person lecture", False, "a hyphen is not whitespace"),
    ("Credits: 3 (three lecture hours per week) Term", False, "punctuation is kept"),
)


def oi04():
    for quote, want, why in PARITY_BATTERY:
        mine = coi.normalize_quote(quote) in coi.normalize_quote(PARITY_TEXT)
        ap = prog._normalize_ws(quote) in prog._normalize_ws(PARITY_TEXT)
        weekly = wig._normalize_ws(quote) in wig._normalize_ws(PARITY_TEXT)
        try:
            prog._verify_quotes([quote], prog._normalize_ws(PARITY_TEXT), "parity")
            ap_kernel = True
        except prog.AssessmentProgramError:
            ap_kernel = False
        expect(mine == ap == weekly == ap_kernel == want,
               "%s: record %s, Assessment Program %s, weekly %s, AP kernel %s, expected %s"
               % (why, mine, ap, weekly, ap_kernel, want))
    rec = copy.deepcopy(record("hist-3190.r1.yml"))
    for f in rec["facts"]:
        if f["fact_id"] == "F-credits":
            f["evidence"] = ["Credit   hours:\n  3"]
    expect(not coi.validate_record(rec, ROOT), "a whitespace-only quote variant must validate in a record")


def oi05():
    for path in (os.path.join(HERE, "_course_offering_interpretation.py"),
                 os.path.join(HERE, "check_course_offering_interpretation.py")):
        with open(path, encoding="utf-8") as fh:
            tree = ast.parse(fh.read())
        imported = {a.name.split(".")[0] for n in ast.walk(tree) if isinstance(n, (ast.Import, ast.ImportFrom))
                    for a in n.names} | {n.module.split(".")[0] for n in ast.walk(tree)
                                         if isinstance(n, ast.ImportFrom) and n.module}
        expect(not imported & {"hashlib", "json", "unicodedata"},
               "%s imports %s" % (os.path.basename(path), sorted(imported & {"hashlib", "json", "unicodedata"})))
        names = [n.name.lower() for n in ast.walk(tree)
                 if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))]
        own = [n for n in names if re.search(r"normaliz|digest|sha\d|hexdig", n)]
        expect(not own, "%s defines %s" % (os.path.basename(path), own))
        calls = {n.func.attr for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)}
        expect(not calls & {"hexdigest", "sha256", "dumps"}, "%s calls %s" % (os.path.basename(path),
                                                                          sorted(calls & {"hexdigest", "sha256", "dumps"})))
    expect(coi.normalize_quote is wig._normalize_ws, "the quote normalizer is not the weekly kernel's own")
    expect(coi.file_digest is adg.file_digest, "the file digest is not authoring_draft_grant.file_digest")
    expect(coi.canonical_digest is wb.canonical_digest, "the canonical digest is not polish_workbench's")
    expect(coi.bytes_digest is pe.sha256_bytes, "the bytes digest is not polish_engine.sha256_bytes")
    expect(coi.NUMBER_WORDS == igp_plan.NUMBER_WORDS, "the number words are not the Program checker's")


HEADING = "Course: STAT 20100 — Foundations of Statistical Reasoning"
HIST_TERM = "Classes begin Monday, January 11, 2027, and end Friday, April 30, 2027."
HEADED = "| Category | Count | Weight | |---|---|---| | Quizzes | 10 | 15% | | Exams | 3 | 60% | | Homework | 12 | 25% |"
TYPED_BATTERY = (
    # (field, value, passage, expected, kwargs, why)
    ("course.label", "STAT 20100", HEADING, True, {}, "the label as a complete identifier"),
    ("course.label", "STAT 2010", HEADING, False, {}, "a partial identifier"),
    ("course.label", "MATH 21003", "Course: MATH 21003-01 — Calculus", False, {}, "no suffix is stripped"),
    ("course.label", "STAT 20100", "see XSTAT 20100 notes", False, {}, "no prefix is stripped"),
    ("course.label", "STAT-20100", HEADING, False, {}, "a hyphen spelling without the declared conversion"),
    ("course.label", "STAT-20100", HEADING, True, {"conversion": "subject_number_separator"}, "declared conversion"),
    ("course.label", "STAT 20100", "Course: STAT-20100", True, {"conversion": "subject_number_separator"},
     "declared conversion, other direction"),
    ("offering.section", "01", "Spring 2027, Section 01.", True, {}, "a section after its keyword"),
    ("offering.section", "01", "Harlan Hall, Room 01", False, {}, "a room number is not a section"),
    ("offering.section", "01", "Sections 01 and 02", False, {}, "a plural list names no one section"),
    ("offering.section", "1", "Section 01", False, {}, "1 is not 01"),
    ("offering.term", "Fall 2099", "Term: Fall 2099", True, {}, "a term token"),
    ("offering.term", "Spring 2027", "Fall 2027", False, {}, "another season"),
    ("offering.course_version", "v1", "course v1.2", False, {}, "a version prefix"),
    ("offering.credit_hours", 3, "Credit hours: 3", True, {}, "a count after its label"),
    ("offering.credit_hours", 3, "Credits: 13", False, {}, "3 is not corroborated by 13"),
    ("offering.credit_hours", 3, "Credits: 3.5", False, {}, "3 is not 3.5"),
    ("offering.credit_hours", 3, "a three-credit course", True, {}, "a number word before its label"),
    ("offering.credit_hours", 3, "3 credit hours", True, {}, "a numeral before its label"),
    ("offering.credit_hours", 3, "three lecture hours per week; Credits: 4", False, {}, "3 counts lecture hours"),
    ("offering.credit_hours", 3, "Credits: 4 (3 lecture hours)", False, {}, "the credit label names 4"),
    ("calendar.week_count", 15, "The seminar meets fifteen weeks.", True, {}, "a count of weeks"),
    ("calendar.week_count", 5, "The term runs five instructional weeks", True, {}, "one closed qualifier"),
    ("calendar.week_count", 15, "a fifteen-week course", True, {}, "a hyphenated count"),
    ("calendar.week_count", 15, "Unit 2 (weeks 8-15): Interval estimates", False, {}, "a range end is no count"),
    ("calendar.week_count", 8, "Unit 2 (weeks 8-15): Interval estimates", False, {}, "a range start is no count"),
    ("calendar.week_count", 4, "fourteen weeks", False, {}, "four is not inside fourteen"),
    ("calendar.week_count", 5, "worth 5 points over the weeks", False, {}, "5 counts points"),
    ("assessment.weight", 15, "| Seminar participation | 15% |", True, {"component": "Seminar participation"},
     "a percentage with its component"),
    ("assessment.weight", 10, "| Seminar participation | 15% |", False, {"component": "Seminar participation"},
     "another percentage"),
    ("assessment.weight", 15, "| Discussion leading | 15% |", False, {"component": "Seminar participation"},
     "another component's row"),
    ("assessment.weight", 20, "Quizzes together count for twenty percent of the course grade.", True,
     {"component": "Quizzes"}, "a number word and 'percent'"),
    # V01-002 R1: the percentage is BOUND to its own component, in a two-column row or at the head of its clause
    ("assessment.weight", 20, "Quizzes 20%; Homework 80%", True, {"component": "Quizzes"},
     "the review's passage: each component binds its own percentage"),
    ("assessment.weight", 80, "Quizzes 20%; Homework 80%", True, {"component": "Homework"}, "the second clause"),
    ("assessment.weight", 80, "Quizzes 20%; Homework 80%", False, {"component": "Quizzes"},
     "SWAPPED: 80 is Homework's percentage, although both words occur in the passage"),
    ("assessment.weight", 20, "Quizzes 20%; Homework 80%", False, {"component": "Homework"}, "SWAPPED, the other way"),
    ("assessment.weight", 20, "Quizzes count for 20%. Homework counts for 80%.", True, {"component": "Quizzes"},
     "two sentences in one passage"),
    ("assessment.weight", 80, "Quizzes count for 20%. Homework counts for 80%.", False, {"component": "Quizzes"},
     "two sentences, swapped"),
    ("assessment.weight", 80, "| Quizzes | 20% | | Homework | 80% |", True, {"component": "Homework"},
     "a two-row table: the second row"),
    ("assessment.weight", 80, "| Quizzes | 20% | | Homework | 80% |", False, {"component": "Quizzes"},
     "a two-row table, swapped"),
    ("assessment.weight", 20, "Quizzes and homework count for 20%.", False, {"component": "Quizzes"},
     "a shared subject binds neither component"),
    ("assessment.weight", 20, "Quizzes and homework count for 20%.", False, {"component": "homework"},
     "a shared subject, the second noun"),
    ("assessment.weight", 20, "Quizzes count for 20% (10% for each half).", False, {"component": "Quizzes"},
     "a second percentage in the clause is ambiguous"),
    ("assessment.weight", 20, "Quizzes count for 20%. Quizzes count for 30%.", False, {"component": "Quizzes"},
     "one component bound to two percentages"),
    ("assessment.weight", 20, "Twenty percent of the grade comes from quizzes.", False, {"component": "quizzes"},
     "a percentage before its component is not a supported form"),
    ("assessment.weight", 20, "Quizzes: 20%", True, {"component": "Quizzes"}, "a colon connector"),
    ("assessment.weight", 20, "- Quizzes: 20%", True, {"component": "Quizzes"}, "a list bullet"),
    ("assessment.weight", 15, "| Seminar participation | 15% | 20% |", False, {"component": "Seminar participation"},
     "a third column: not a two-column row"),
    ("assessment.weight", 15, "| Week 3 | Seminar participation | 15% |", False,
     {"component": "Seminar participation"}, "the component's cell is not the first cell of its row"),
    ("assessment.weight", 20, "| Quizzes (lowest 10% dropped) | 20% |", True, {"component": "Quizzes"},
     "a qualifier inside the component's own cell"),
    ("assessment.weight", 10, "| Quizzes (lowest 10% dropped) | 20% |", False, {"component": "Quizzes"},
     "the qualifier's percentage is not the weight"),
    ("assessment.weight", 20, "| Quizzes and homework | 20% |", False, {"component": "Quizzes"},
     "a shared row label binds neither component"),
    ("assessment.weight", 20, "Quizzes count for 120%.", False, {"component": "Quizzes"}, "20 is not inside 120"),
    ("assessment.weight", 2, "Quizzes count for 12%.", False, {"component": "Quizzes"}, "2 is not inside 12"),
    # D6 (CURR-HARNESS-V1-AUDIT-FIX-001, 2026-12-12): a HEADED table of three or more columns binds the cell in the
    # column its header names; decimal weights; a parenthetical between the component and its connector
    ("assessment.weight", 15, HEADED, True, {"component": "Quizzes"},
     "D6 headed table: the cell in the header-named Weight column, past a delimiter row"),
    ("assessment.weight", 60, HEADED, True, {"component": "Exams"}, "D6 headed table: another row's own weight"),
    ("assessment.weight", 10, HEADED, False, {"component": "Quizzes"},
     "D6 headed table: the Count column is not the weight column"),
    ("assessment.weight", 60, HEADED, False, {"component": "Quizzes"}, "D6 headed table: SWAPPED rows"),
    ("assessment.weight", 15, "| Category | Weight | Percent | | Quizzes | 15% | 20% |", False,
     {"component": "Quizzes"}, "D6: a header naming two weight columns is ambiguous"),
    ("assessment.weight", 15, "| Category | Count | Weight | | Quizzes | 10 | 15% | | Quizzes | 3 | 20% |", False,
     {"component": "Quizzes"}, "D6: a component labelling two rows of a headed table"),
    ("assessment.weight", 15, "| Category | Count | Weight | | Quizzes | 10 | 15% | Exams |", False,
     {"component": "Quizzes"}, "D6: rows that do not fit the header"),
    ("assessment.weight", 15, "| Week | Component | Weight | | 3 | Quizzes | 15% |", False,
     {"component": "Quizzes"}, "D6: in a headed table too, the component opens its row"),
    ("assessment.weight", 15, "| Category | Count | Weight | | Quizzes | 10 | 15%, 20% |", False,
     {"component": "Quizzes"}, "D6: the weight cell holds exactly one percentage"),
    ("assessment.weight", 12.5, "Quizzes: 12.5%", True, {"component": "Quizzes"}, "D6: a decimal weight"),
    ("assessment.weight", 12.5, "Quizzes count for 12.5 percent.", True, {"component": "Quizzes"},
     "D6: a decimal weight and 'percent'"),
    ("assessment.weight", 87.5, "| Quizzes | 12.5% | | Homework | 87.50% |", True, {"component": "Homework"},
     "D6: a two-place decimal in a two-column row"),
    ("assessment.weight", 12, "Quizzes: 12.5%", False, {"component": "Quizzes"}, "D6: 12 is not 12.5"),
    ("assessment.weight", 5, "Quizzes: 12.5%", False, {"component": "Quizzes"}, "D6: 5 is not inside 12.5"),
    ("assessment.weight", 12.5, "Quizzes count for 12.555%.", False, {"component": "Quizzes"},
     "D6: three decimal places are not a supported form"),
    ("assessment.weight", 15, "Quizzes (drop 2): 15%", True, {"component": "Quizzes"},
     "D6: a parenthetical before the connector"),
    ("assessment.weight", 15, "Quizzes (two lowest dropped) count for 15%.", True, {"component": "Quizzes"},
     "D6: a parenthetical before a word connector"),
    ("assessment.weight", 2, "Quizzes (drop 2): 15%", False, {"component": "Quizzes"},
     "D6: the parenthetical's number is not the weight"),
    ("assessment.weight", 15, "Quizzes (lowest 10% dropped): 15%", False, {"component": "Quizzes"},
     "D6: a percentage inside the parenthetical is ambiguous"),
    ("assessment.weight", 20, "Quizzes (and homework): 20%", False, {"component": "Quizzes"},
     "D6: a parenthetical opening with a conjunction is a shared subject"),
    ("calendar.term_start", "2027-01-11", HIST_TERM, True, {}, "the start date after its cue"),
    ("calendar.term_start", "2027-01-30", HIST_TERM, False, {}, "a nearby date"),
    ("calendar.term_start", "2027-04-30", HIST_TERM, False, {}, "the end date is not a start"),
    ("calendar.term_end", "2027-04-30", HIST_TERM, True, {}, "the end date after its cue"),
    ("calendar.term_end", "2027-01-11", HIST_TERM, False, {}, "the start date is not an end"),
    ("calendar.term_start", "2099-08-24", "Term runs 2099-08-24 through 2099-12-11.", True, {}, "ISO start"),
    ("calendar.term_end", "2099-12-11", "Term runs 2099-08-24 through 2099-12-11.", True, {}, "ISO end"),
    # D6 (2026-12-12) changed expectation: an abbreviated month is now a supported form; the Assessment Program,
    # whose own rule names a month only in full, cites no such passage (OI60)
    ("calendar.term_start", "2027-01-11", "Classes begin Jan. 11, 2027.", True, {},
     "D6: an abbreviated month with its period"),
    ("calendar.term_start", "2027-01-11", "Classes begin Jan 11, 2027.", True, {}, "D6: an abbreviation, no period"),
    ("calendar.term_start", "2027-09-07", "Classes begin Tuesday, Sept. 7, 2027.", True, {},
     "D6: Sept. with its weekday"),
    ("calendar.term_start", "2027-01-11", "Classes begin Ja. 11, 2027.", False, {},
     "D6: not a standard abbreviation"),
    ("calendar.term_start", "2027-01-11", "Classes begin Jan. 11.", False, {}, "D6: an abbreviation with no year"),
    ("calendar.term_start", "2027-01-11", "Classes begin Tuesday, January 11, 2027.", False, {}, "a wrong weekday"),
    ("calendar.term_start", "2027-01-11", "Classes begin January 11.", False, {}, "no year names no date"),
    ("calendar.no_class_date", "2099-09-07", "There is no class on 2099-09-07.", True, {}, "a no-class date"),
    ("calendar.no_class_date", "2027-03-11", "Spring break is March 8–14, 2027.", False, {},
     "a day inside a day range (D6: a range names only its endpoints)"),
    ("calendar.no_class_date", "2027-03-22", "No classes March 22-26, 2027.", True, {},
     "D6: a day range's first endpoint"),
    ("calendar.no_class_date", "2027-03-26", "No classes March 22–26, 2027.", True, {},
     "D6: a day range's last endpoint, with an en dash"),
    ("calendar.no_class_date", "2027-03-24", "No classes March 22-26, 2027.", False, {},
     "D6: a day inside the range is not an endpoint"),
    ("calendar.no_class_date", "2027-03-22", "The seminar does not meet Monday, March 22–26, 2027.", True, {},
     "D6: a weekday before the range is its first endpoint's"),
    ("calendar.no_class_date", "2027-03-22", "The seminar does not meet Tuesday, March 22–26, 2027.", False, {},
     "D6: a wrong weekday before the range"),
    ("calendar.no_class_date", "2027-03-08", "Spring break is March 8–14, 2027.", False, {},
     "D6: an endpoint still needs a no-class cue"),
    ("calendar.no_class_date", "2027-03-29", "No classes March 29-April 2, 2027.", False, {},
     "D6: a range across months names no date"),
    ("calendar.term_end", "2027-05-07", "Final examinations run May 3–7, 2027.", False, {},
     "D6: a range's last endpoint keeps the cue before the range (here 'run', a start cue)"),
    ("calendar.no_class_date", "2099-10-09", "The midterm sitting is held on 2099-10-09.", False, {},
     "a dated sitting is not a no-class day"),
    ("course.title", "Foundations of Statistical Reasoning", HEADING, True, {}, "verbatim text"),
    ("course.title", "Foundations of Statistical Reason", HEADING, False, {}, "a word cut short"),
)


def _abbreviated_only(value, passage):
    """True when the passage names this date only through a month abbreviation (D6): no full month name of it, and
    an abbreviation of its month directly before its day."""
    day = coi._date(value)
    full = coi.MONTHS[day.month - 1]
    abbreviations = [k for k, n in getattr(coi, "MONTH_ABBREVIATIONS", {}).items() if n == day.month]
    return bool(abbreviations) and full not in passage.lower() and bool(
        re.search(r"(?i)(?<![A-Za-z])(?:%s)\.?\s+%d(?![0-9])" % ("|".join(abbreviations), day.day), passage))


def oi06():
    import _assessment_program_cadence as cadence
    for field, value, passage, want, kwargs, why in TYPED_BATTERY:
        ok, detail, _conv = coi.corroborate(field, value, coi.normalize_quote(passage), **kwargs)
        expect(ok == want, "%s: %s %r in %r -> %s (%s)" % (why, field, value, passage, ok, detail))
        expect(ok or detail, "%s: a refusal must state its reason" % why)
        # every value the record accepts, the receiving workflow's own (looser) rule accepts as well
        if ok and coi.FIELDS[field]["type"] == "week_count":
            expect(igp_plan.week_count_supported(value, passage),
                   "%s: the Program checker's week-count rule refuses what the record accepts" % why)
        if ok and coi.FIELDS[field]["type"] in ("date_start", "date_end", "date_no_class"):
            # D6 (2026-12-12): the one admitted form that rule refuses is an abbreviated month, which the program's
            # derivation never cites (OI60); every ISO or full-name date the record admits, that rule admits
            expect(cadence.date_tokens_present(coi._date(value), passage) or _abbreviated_only(value, passage),
                   "%s: the Assessment Program's date rule refuses what the record accepts" % why)
    pairs = {}
    for field, _value, _passage, want, _kwargs, _why in TYPED_BATTERY:
        pairs.setdefault(coi.FIELDS[field]["type"], set()).add(want)
    for ftype in ("identity_label", "section", "credit_hours", "week_count", "percent", "date_start", "date_end",
                  "date_no_class", "text", "term"):
        expect(pairs.get(ftype) == {True, False}, "field type %s lacks a positive and a negative" % ftype)


def oi07():
    ctx = coi.analyze(record("stat-20100-cd.r1.yml"), ROOT)
    label = ctx["resolution"][("course.label", None)]
    expect(label["class"] == "decision" and label["value"] == "STAT-20100", "the departing decision governs")
    ctx = coi.analyze(record("stat-20100-igp.r1.yml"), ROOT)
    reserve = ctx["resolution"][("guide.extra_problem_reserve_min", None)]
    expect(reserve["class"] == "default" and reserve["value"] == 2, "an unopposed default governs")
    rec, overrides = case("OV08")
    ctx = coi.analyze(rec, ROOT, overrides=overrides)
    reserve = ctx["resolution"][("guide.extra_problem_reserve_min", None)]
    expect(reserve["class"] == "decision" and reserve["value"] == 3, "the decision governs over the default")
    expect(reserve["displaced_defaults"] == [{"default": "D-reserve", "displaced_by": "M-reserve",
                                             "reason": "a proposed default never replaces a decision"}],
           "the displaced default is reported: %s" % reserve["displaced_defaults"])
    result = derive(rec, "instructor_guide_program", overrides=overrides)
    expect(result["status"] == "derived" and result["fragment"]["extra_problem_reserve"] == {"min_per_meeting": 3},
           "the derived reserve is the decision's")
    expect(result["defaults_not_applied"] == reserve["displaced_defaults"], "the result lists the displaced default")
    for cid in ("ON49", "ON50", "ON51", "ON53", "ON55"):
        rec, overrides = case(cid)
        first = coi.validate_record(rec, ROOT, overrides=overrides)
        second = coi.validate_record(rec, ROOT, overrides=overrides)
        expect(first == second and first, "%s: the conflict report is deterministic" % cid)
    rec, overrides = case("OV04")
    expect(not coi.validate_record(rec, ROOT, overrides=overrides),
           "the documented limit: a free-text semantic contradiction is not discovered")


# =====================================================================================================
# item 3 - reproduce existing fixture plans; receiving checkers and resolvers in isolated worlds
# =====================================================================================================
CD_SUPPORTED = ("course.title", "course.course_id", "course.credits", "course.contact_pattern", "course.delivery_mode",
                "syllabus.path", "syllabus.sha256", "syllabus.status", "syllabus_facts.credit_hours",
                "syllabus_facts.delivery_pattern", "syllabus_facts.meeting_pattern", "syllabus_facts.term",
                "syllabus_facts.calendar.start_date", "syllabus_facts.calendar.end_date", "outcomes",
                "unresolved_blockers")
NOTES = {}


def _overlay_course_draft(plan, fragment):
    out = copy.deepcopy(plan)
    out["course"] = copy.deepcopy(fragment["course"])
    out["syllabus"] = copy.deepcopy(fragment["syllabus"])
    calendar = dict(out["syllabus_facts"]["calendar"])
    calendar.update(fragment["syllabus_facts"]["calendar"])
    out["syllabus_facts"] = dict(copy.deepcopy(fragment["syllabus_facts"]), calendar=calendar)
    for key in ("course_intent", "outcomes", "unresolved_blockers"):
        if key in fragment:
            out[key] = copy.deepcopy(fragment[key])
    return out


def oi08():
    result = derive(record("stat-20100-cd.r1.yml"), "course_draft")
    expect(result["status"] == "derived", "the Course Draft derivation must complete: %s" % result["blockers"])
    fragment = result["fragment"]
    with open(os.path.join(ROOT, "examples", "course_draft_fixtures", "plan.clean.yml"), encoding="utf-8") as fh:
        committed = yaml.safe_load(fh)
    for path in CD_SUPPORTED:
        expect(get(fragment, path) == get(committed, path), "%s: derived %r, plan.clean.yml %r"
               % (path, get(fragment, path), get(committed, path)))
    expect(committed["course_intent"] == fragment["course_intent"] + "\n",
           "course_intent differs from plan.clean.yml by more than its YAML block scalar's final newline")
    world = vcd.build_world(work("course-draft"), mode="standard")
    with open(os.path.join(world["input_root"], "plan.yml"), encoding="utf-8") as fh:
        prepared = yaml.safe_load(fh)
    fixture_digest = cd.plan_digest(cd.resolve_plan(copy.deepcopy(prepared), world["input_root"]))
    overlaid = _overlay_course_draft(prepared, fragment)
    resolved = cd.resolve_plan(copy.deepcopy(overlaid), world["input_root"])
    expect(not cd_plan.validate_plan(resolved), "the Course Draft plan checker refuses the overlaid plan")
    derived_digest = cd.plan_digest(resolved)
    normalized = copy.deepcopy(prepared)
    normalized["course_intent"] = coi.normalize_quote(normalized["course_intent"])
    normalized_digest = cd.plan_digest(cd.resolve_plan(normalized, world["input_root"]))
    expect(derived_digest == normalized_digest, "the overlaid plan resolves to %s..., the prepared fixture with "
           "course_intent whitespace-normalized to %s..." % (derived_digest[:12], normalized_digest[:12]))
    expect(derived_digest != fixture_digest, "the unnormalized fixture digest was expected to differ (final newline)")
    NOTES["course_draft"] = {"fixture_resolved_digest": fixture_digest, "derived_resolved_digest": derived_digest,
                             "fixture_with_normalized_intent_digest": normalized_digest}


def _ap_overlay(plan, fragment):
    """The fixture session's plan with the derived course block, syllabus binding, calendar, and blockers laid over."""
    overlaid = copy.deepcopy(plan)
    overlaid["syllabus"] = copy.deepcopy(fragment["syllabus"])
    overlaid["syllabus_declarations"]["calendar"] = copy.deepcopy(fragment["syllabus_declarations"]["calendar"])
    overlaid["course"] = copy.deepcopy(fragment["course"])
    overlaid["unresolved_blockers"] = list(fragment["unresolved_blockers"])
    return overlaid


def oi09():
    session = ap_session("syn201-full-term")
    plan = session.plan(declarations=session.full_term_declarations())
    result = derive(record("syn-201-ap.r1.yml"), "assessment_program", choices={"syllabus_path": "syllabus.md"})
    expect(result["status"] == "derived", "the Assessment Program derivation must complete: %s" % result["blockers"])
    fragment = result["fragment"]
    expect(fragment["syllabus_declarations"]["calendar"] == plan["syllabus_declarations"]["calendar"],
           "the derived calendar differs from the full-term session's declared calendar")
    expect(fragment["syllabus"] == plan["syllabus"], "the syllabus binding differs")
    expect(plan["course"] == {"title": "Introduction to Synthetic Statistics", "label": "SYN 101",
                              "term": "Fall 2099"}, "the fixture's course block changed")
    expect(fragment["course"] == {"title": "Synthetic Statistics, Full Term", "label": "SYN 201",
                                  "term": "Fall 2099"}, "the derived course block is the syllabus header's")
    calendar_only = copy.deepcopy(plan)
    calendar_only["syllabus"] = copy.deepcopy(fragment["syllabus"])
    calendar_only["syllabus_declarations"]["calendar"] = copy.deepcopy(fragment["syllabus_declarations"]["calendar"])
    expect(wb.canonical_digest(calendar_only) == wb.canonical_digest(plan),
           "the calendar-and-binding overlay changes the fixture plan's canonical digest")
    overlaid = _ap_overlay(plan, fragment)
    problems = ap_plan.pre_resolution_problems(overlaid)
    expect(not problems, "the Assessment Program plan checker refuses the overlaid plan: %s" % problems[:3])
    prog.verify_syllabus(overlaid, str(session.inputs))
    NOTES["assessment_program"] = {"fixture_request_digest": wb.canonical_digest(plan),
                                   "calendar_overlay_digest": wb.canonical_digest(calendar_only),
                                   "fixture_course_block": plan["course"], "derived_course_block": fragment["course"]}


def _overlay_guide(plan, fragment):
    out = copy.deepcopy(plan)
    out["course"] = copy.deepcopy(fragment["course"])
    out["sources"]["official_syllabus"] = copy.deepcopy(fragment["sources"]["official_syllabus"])
    out["sources"]["schedule_calendar"] = copy.deepcopy(fragment["sources"]["schedule_calendar"])
    out["term_calendar"] = copy.deepcopy(fragment["term_calendar"])
    if "extra_problem_reserve" in fragment:
        out["extra_problem_reserve"] = copy.deepcopy(fragment["extra_problem_reserve"])
    out["unresolved_blockers"] = list(fragment["unresolved_blockers"])
    return out


GUIDE_CHOICES = {"syllabus_path": "course_sources/syllabus.md", "schedule_path": "course_sources/schedule.yml",
                 "guide_facts": ["grading-quizzes", "exit-tickets", "outcome-compare", "materials-open"]}


def _guide_world(tag):
    """The Program validator's own committed-fixture preparation: the synthetic corpus copied into a fresh input
    root, every PATCHED-AT-RUN-TIME digest computed there, and absolute target and delivery roots."""
    base = work("guide-%s" % tag)
    homes, delivered = os.path.join(base, "homes"), os.path.join(base, "delivered")
    input_root, _target, _droot, plan = vigp._new_world(base, homes, delivered, tag)
    return base, input_root, plan


def oi10():
    base, input_root, plan = _guide_world("a")
    result = derive(record("stat-20100-igp.r1.yml"), "instructor_guide_program", choices=GUIDE_CHOICES)
    expect(result["status"] == "derived", "the guide derivation must complete: %s" % result["blockers"])
    fragment = result["fragment"]
    expect(fragment["course"] == plan["course"], "course differs: %s vs %s" % (fragment["course"], plan["course"]))
    syl, fsyl = fragment["sources"]["official_syllabus"], plan["sources"]["official_syllabus"]
    for key in ("path", "sha256", "identity"):
        expect(syl[key] == fsyl[key], "official_syllabus.%s differs: %r vs %r" % (key, syl[key], fsyl[key]))
    public = [f for f in fsyl["facts"] if f["fact_id"] != "weights-quizzes"]
    expect(syl["facts"] == public, "the guide facts differ from the fixture's public facts")
    expect(len(fsyl["facts"]) == len(public) + 1, "the fixture's private weight fact is the only one left out")
    for key in ("term_calendar", "extra_problem_reserve", "unresolved_blockers"):
        expect(fragment[key] == plan[key], "%s differs: %r vs %r" % (key, fragment[key], plan[key]))
    expect(fragment["sources"]["schedule_calendar"] == plan["sources"]["schedule_calendar"], "schedule differs")
    expect(result["excluded_private_facts"] == ["weights-quizzes"], "the private weight fact is excluded by name")
    without_private = copy.deepcopy(plan)
    without_private["sources"]["official_syllabus"]["facts"] = public
    overlaid = _overlay_guide(plan, fragment)
    expect(not igp_plan.validate_record(overlaid, resolved=False), "the Program plan checker refuses the overlay")
    # Each request resolves in its OWN copy of the corpus: the child working artifacts are byte-scoped files, and
    # the derived facts list its keys in another order than the fixture's (the same content), so two requests in
    # one input root would collide on a file name. Target and delivery strings are shared, so the digests compare.
    _base_b, input_root_b, _plan_b = _guide_world("b")
    # (2026-10-02 activation) the Program validator's corpus is a FIRST format corpus, so both requests
    # resolve under that validator's r1-current authority world: the selector as it stood at canonical
    # 639caf7 and byte copies of every record the kernels read through ROOT, built here before anything is
    # re-pointed, with the weekly kernel's ROOT restored
    authority = vigp.r1_current_authority_world(os.path.join(base, "authority-r1"))
    real = wig.EXECUTION_ROOT
    real_root = wig.ROOT
    wig.EXECUTION_ROOT = os.path.join(base, "harness-mirror")
    os.makedirs(wig.EXECUTION_ROOT)
    try:
        wig.ROOT = authority
        resolved_a = igp.resolve_plan(copy.deepcopy(without_private), input_root)
        resolved_b = igp.resolve_plan(copy.deepcopy(overlaid), input_root_b)
        digest_a = igp.plan_digest(resolved_a)
        digest_b = igp.plan_digest(resolved_b)
    finally:
        wig.ROOT = real_root
        wig.EXECUTION_ROOT = real
    for resolved in (resolved_a, resolved_b):
        expect(resolved["program_profile_epoch"]["epoch"]["decision_id"] == vigp.R1_CURRENT_EPOCHS[0][0],
               "a request resolved outside the r1-current world: %s" % resolved["program_profile_epoch"])
    expect(digest_a == digest_b, "the overlaid request resolves to %s..., the fixture without its private fact "
           "to %s..." % (digest_b[:12], digest_a[:12]))
    NOTES["instructor_guide_program"] = {"fixture_without_private_fact_resolved_digest": digest_a,
                                         "derived_overlay_resolved_digest": digest_b}


def oi11():
    fragments = {
        "course_draft": derive(record("stat-20100-cd.r1.yml"), "course_draft")["fragment"],
        "assessment_program": derive(record("syn-201-ap.r1.yml"), "assessment_program")["fragment"],
        "instructor_guide_program": derive(record("stat-20100-igp.r1.yml"), "instructor_guide_program",
                                           choices=GUIDE_CHOICES)["fragment"],
    }
    expect(cd_plan.validate_plan(fragments["course_draft"]), "a Course Draft fragment passed as a plan")
    expect(ap_plan.pre_resolution_problems(fragments["assessment_program"]), "an Assessment Program fragment passed")
    expect(igp_plan.validate_record(fragments["instructor_guide_program"]), "a guide fragment passed as a plan")
    for name, d, _rec, _ov, result in all_derivations():
        expect(result["fragment_kind"] == "partial_request_fragment" and result["executable_plan"] is False,
               "%s %s is labelled other than a partial fragment" % (name, d))
        expect(all(v is False for v in result["grants_no_authority"].values()), "%s %s claims authority" % (name, d))
        if result["status"] == "derived":
            expect(result["still_required_from_session"], "%s %s names nothing still required" % (name, d))
        else:
            expect(result["fragment"] is None and result["blockers"], "%s %s: a blocked result carries a fragment"
                   % (name, d))


# =====================================================================================================
# item 4 - coherent course and offering labels
# =====================================================================================================
def _three(rec, overrides=None):
    out = {d: derive(rec, d, overrides=overrides) for d in coi.DESTINATIONS}
    for d, r in out.items():
        expect(r["status"] == "derived", "%s must derive: %s" % (d, r["blockers"]))
    return out["course_draft"]["fragment"], out["assessment_program"]["fragment"], \
        out["instructor_guide_program"]["fragment"]


def _coherent(cdf, apf, igf, label, term, offering, status):
    labels = [cdf["course"]["course_id"], apf["course"]["label"], igf["course"]["label"],
              igf["sources"]["official_syllabus"]["identity"]["course_label"]]
    expect(labels == [label] * 4, "labels differ across the three outputs: %s" % labels)
    expect([cdf["syllabus_facts"]["term"], apf["course"]["term"], igf["course"]["term"]] == [term] * 3, "terms differ")
    expect("offering" not in cdf["course"] and "offering" not in apf["course"], "an offering leaked outside the guide")
    expect(igf["course"]["offering"] == offering, "the guide offering is %r" % igf["course"]["offering"])
    composed = coi.composed_guide_identity(igf)
    expect(composed == "%s-%s" % (label, offering), "composed guide identity %r" % composed)
    # (V01-003 C3) the label's final COMPONENT, whatever punctuation separates it; the retired joiner list played no part
    if coi.label_components(label)[-1] != offering:
        expect(not composed.endswith("-%s-%s" % (offering, offering)), "the composed identity doubles the offering")
    # (V01-002 R3) when the catalog number itself equals the offering, an ending cannot tell a doubled offering from
    # a coincidence, so the explicit identity components decide, as every derivation result discloses
    expect(status in ("section_free", "catalog_number_coincidence", "confirmed_by_decision"),
           "a coherent identity has a section-free or explicitly settled label, not %r" % status)
    return composed


def oi12():
    r3 = record("hist-3190.r3.yml")
    cdf, apf, igf = _three(r3)
    composed = _coherent(cdf, apf, igf, "HIST 3190", "Spring 2027", "01", identity_status(r3))
    NOTES["identity_hist_3190"] = composed
    # CHANGED OUTCOME (V01-002 R2). hist-3190.r2's program calendar end is decision M-ap-calendar-end, whose only quote
    # is the day range "Final examinations run May 3-7, 2027", which states no complete date. A decision's attached
    # quote is not source evidence, so r2's Assessment Program derivation now blocks on exactly that boundary; its
    # Course Draft and guide fragments equal r3's apart from the revision number in the carried blocker strings.
    r2 = record("hist-3190.r2.yml")
    ap = derive(r2, "assessment_program")
    expect(ap["status"] == "blocked" and pairs(ap) == [("AP_CALENDAR_EVIDENCE_MISSING", "term_end")],
           "hist-3190.r2's Assessment Program derivation must block on its unsupported calendar end only: %s"
           % pairs(ap))
    for d in ("course_draft", "instructor_guide_program"):
        a, b = derive(r2, d), derive(r3, d)
        expect(a["status"] == b["status"] == "derived" and without_blockers(a["fragment"]) ==
               without_blockers(b["fragment"]) and _carried_ids(a) == _carried_ids(b),
               "hist-3190.r2 and r3 must derive the same %s" % d)


def oi13():
    rec, overrides = case_on("OV01", R3_BASE)
    cdf, apf, igf = _three(rec, overrides)
    composed = _coherent(cdf, apf, igf, "HIST-3190", "Spring 2027", "01", identity_status(rec, overrides))
    rec2, ov2 = case("OV01")      # the committed variant on r2: still valid; only r2's calendar end blocks its program
    expect(not coi.validate_record(rec2, ROOT, overrides=ov2) and
           pairs(derive(rec2, "assessment_program", overrides=ov2)) == [("AP_CALENDAR_EVIDENCE_MISSING", "term_end")],
           "OV01 on hist-3190.r2 must validate, its program blocked only by r2's unsupported calendar end")
    expect(igf["sources"]["official_syllabus"]["identity"]["evidence"] ==
           "HIST 3190: Public Memory and the Built Environment", "the identity evidence is the syllabus's words")
    _base, _root, request = _guide_world("hyphen")
    problems = igp_plan.validate_record(_overlay_guide(request, igf), resolved=False)
    expect(not problems, "the Program plan checker refuses the hyphenated guide identity: %s" % problems[:3])
    with open(os.path.join(ROOT, "examples", "course_draft_fixtures", "plan.clean.yml"), encoding="utf-8") as fh:
        clean = yaml.safe_load(fh)
    expect(not cd_plan.validate_plan(_overlay_course_draft(clean, cdf)),
           "the Course Draft plan checker refuses the hyphenated course id")
    NOTES["identity_hyphenated"] = composed


def oi14():
    rec = record("stat-20100-cd.r1.yml")
    result = derive(rec, "course_draft")
    expect(result["fragment"]["course"]["course_id"] == "STAT-20100", "the spelling decision governs the course id")
    prov = result["provenance"]["course.course_id"]
    expect(prov["class"] == "decision" and "F-label" in prov["origins"], "provenance shows the departed fact")
    guide = derive(rec, "instructor_guide_program")
    expect("GUIDE_IDENTITY_REQUIRES_SYLLABUS_WORDS" in codes(guide),
           "a spelling decision may not stand in for the syllabus identity: %s" % codes(guide))


def oi15():
    rec, overrides = case("ON72")
    try:
        coi.derive(rec, "instructor_guide_program", input_root=ROOT, overrides=overrides)
    except coi.InterpretationError as exc:
        expect("LABEL_CARRIES_OFFERING" in str(exc), "refused for another reason: %s" % exc)
    else:
        raise AssertionError("a record whose label carries its section was derived")
    _base, _root, request = _guide_world("week6")
    expect(not igp_plan.validate_record(request, resolved=False), "the prepared fixture request must validate")
    request["course"]["label"] = "STAT 20100-02"
    request["sources"]["official_syllabus"]["identity"]["course_label"] = "STAT 20100-02"
    existing = igp_plan.validate_record(request, resolved=False)
    expect(not existing, "the EXISTING Program checker refuses an embedded section, so the rule is not new: %s" % existing)
    with open(os.path.join(HERE, "check_weekly_instructor_guide_plan_structure.py"), encoding="utf-8") as fh:
        source = fh.read()
    expect('if "offering" in ident or "section" in ident:' in source,
           "the weekly checker's KEYS rule the contract cites is no longer where it was")


# =====================================================================================================
# item 5 - privacy through derivation
# =====================================================================================================
def oi16():
    rec = record("stat-20100-igp.r1.yml")
    blocked = derive(rec, "instructor_guide_program",
                     choices=dict(GUIDE_CHOICES, guide_facts=GUIDE_CHOICES["guide_facts"] + ["weights-quizzes"]))
    expect(blocked["status"] == "blocked" and "PRIVATE_FACT_EXCLUDED" in codes(blocked), "a private fact was admitted")
    default = derive(rec, "instructor_guide_program", choices={"syllabus_path": "course_sources/syllabus.md"})
    ids = [f["fact_id"] for f in default["fragment"]["sources"]["official_syllabus"]["facts"]]
    expect("weights-quizzes" not in ids and default["excluded_private_facts"] == ["weights-quizzes"],
           "the default selection must exclude the private fact by rule: %s" % ids)
    for name, d, _rec, _ov, result in all_derivations():
        if result["status"] != "derived" or d == "assessment_program":
            continue
        private = [p for p, v in result["provenance"].items() if v["classification"] != "public_eligible"]
        expect(not private, "%s %s emits private-dependent fields %s" % (name, d, private))


def oi17():
    rec, overrides = case("OV05")
    result = derive(rec, "instructor_guide_program", overrides=overrides)
    hits = [b for b in result["blockers"] if b["code"] == "PRIVATE_DEPENDENCY"]
    expect(result["status"] == "blocked" and hits and "statement" in hits[0]["where"],
           "the paraphrase of private weights reached the guide: %s" % result["blockers"])
    expect(derive(rec, "course_draft", overrides=overrides)["status"] == "derived",
           "the Course Draft does not use the guide statement, so it still derives")


def oi18():
    rec, overrides = case_on("OV06", R3_BASE)
    result = derive(rec, "course_draft", overrides=overrides)
    expect(result["status"] == "blocked" and any(b["code"] == "PRIVATE_DEPENDENCY" and
                                                 b["where"] == "course.contact_pattern" for b in result["blockers"]),
           "an approved transform of a private due entry reached the Course Draft: %s" % result["blockers"])
    for d in ("assessment_program", "instructor_guide_program"):
        expect(derive(rec, d, overrides=overrides)["status"] == "derived", "%s does not use the contact pattern" % d)
    rec2, ov2 = case("OV06")      # the committed variant on r2: the same Course Draft refusal; no private dependency
    expect([b["code"] for b in derive(rec2, "course_draft", overrides=ov2)["blockers"]] == ["PRIVATE_DEPENDENCY"] and
           pairs(derive(rec2, "assessment_program", overrides=ov2)) == [("AP_CALENDAR_EVIDENCE_MISSING", "term_end")],
           "OV06 on hist-3190.r2: the Course Draft refuses the private transform; the program blocks only on r2's "
           "unsupported calendar end")


def oi19():
    rec = record("hist-3190.r2.yml")
    result = derive(rec, "instructor_guide_program")
    fragment = result["fragment"]
    private_weight = next(f for f in rec["facts"] if f["fact_id"] == "W-participation")
    expect(fragment["term_calendar"]["weeks_declared"] == 15 == private_weight["value"],
           "the shared-number case needs the public week count and a private weight to share 15")
    serialized = yaml.safe_dump(fragment, sort_keys=True)
    expect(re.search(r"(?<![0-9])15(?![0-9])", serialized), "a literal scan for the private value would find it")
    prov = result["provenance"]["term_calendar.weeks_declared"]
    expect(prov["origins"] == ["F-weeks"] and prov["classification"] == "public_eligible",
           "the week count's dependency closure is public: %s" % prov)
    # shared TEXT as well: a public outcome and a private component row both say "5,000 words"
    course = derive(rec, "course_draft")
    outcome_row = next(n for n, o in enumerate(course["fragment"]["outcomes"]) if "5,000 words" in o["outcome"])
    private_row = next(f for f in rec["facts"] if f["fact_id"] == "C-paper")
    expect("5,000 words" in private_row["evidence"][0] and private_row["classification"] == "private_lms",
           "the shared-text case needs a private quote carrying the same words")
    prov = course["provenance"]["outcomes[%d]" % outcome_row]
    expect(prov["origins"] == ["F-out-5"] and prov["classification"] == "public_eligible",
           "the outcome sharing words with a private row has a public dependency closure: %s" % prov)


def oi20():
    for name in ("syn-201-ap.r1.yml", "hist-3190.r3.yml", "math-101.r1.yml"):
        result = derive(record(name), "assessment_program")
        fragment = result["fragment"]
        expect(set(fragment) == {"course", "syllabus", "syllabus_declarations", "unresolved_blockers"},
               "%s: Assessment Program fragment keys %s" % (name, sorted(fragment)))
        expect(set(fragment["syllabus_declarations"]) == {"calendar"}, "%s maps more than the calendar" % name)
        private = [p for p, v in result["provenance"].items() if v["classification"] != "public_eligible"]
        expect(not private, "%s: the approved metadata scope maps no private value: %s" % (name, private))


def oi21():
    rec = record("hist-3190.r2.yml")
    ctx = coi.analyze(rec, ROOT)
    build = coi._Build(rec, ctx, "instructor_guide_program")
    build.passage("probe", coi.normalize_quote("| Seminar participation | 15% |"))
    SEEN_BLOCKERS.update(b["code"] for b in build.blockers)
    expect({b["code"] for b in build.blockers} == {"EVIDENCE_PASSAGE_PRIVATE"} and
           sorted(b["detail"].rsplit(" ", 2)[-2] for b in build.blockers) == ["C-participation", "W-participation"],
           "a passage overlapping private text must refuse, naming each private entry: %s" % build.blockers)
    clean = coi._Build(rec, ctx, "instructor_guide_program")
    clean.passage("probe", coi.normalize_quote("The seminar meets fifteen weeks."))
    expect(not clean.blockers, "a public passage refused")


def _leaves(node, prefix=""):
    if isinstance(node, dict):
        for k, v in node.items():
            yield from _leaves(v, "%s.%s" % (prefix, k) if prefix else k)
    elif isinstance(node, list) and node and isinstance(node[0], dict):
        for n, v in enumerate(node):
            yield from _leaves(v, "%s[%d]" % (prefix, n))
    else:
        yield prefix


def oi22():
    for name, d, _rec, _ov, result in all_derivations():
        if result["status"] != "derived":
            continue
        allowed = coi.OUTPUT_FIELDS[d]
        for leaf in _leaves(result["fragment"]):
            bare = re.sub(r"\[\d+\]", "", leaf)
            expect(any(bare == a or bare.startswith(a + ".") for a in allowed),
                   "%s %s emits %s, outside the allowlist" % (name, d, leaf))
            covered = [p for p in result["provenance"] if leaf == p or leaf.startswith(p + ".")
                       or leaf.startswith(p + "[")]
            expect(covered, "%s %s: %s carries no provenance" % (name, d, leaf))
        expect(not any("provenance" in k for k in _leaves(result["fragment"])), "provenance leaked into a fragment")


# =====================================================================================================
# item 6 - dependency-specific blockers
# =====================================================================================================
def oi23():
    rec = record("data-2990.r1.yml")
    ctx = coi.analyze(rec, ROOT)
    blocks = {q["question_id"]: coi.question_blocks(q, ctx["index"]) for q in rec["questions"]}
    expect(blocks["Q-C1"] == ["course_draft"], "credit hours must block the Course Draft only: %s" % blocks["Q-C1"])
    expect(blocks["Q-C4"] == [], "missing outcomes block nothing")
    expect(blocks["Q-C7"] == ["instructor_guide_program"] and blocks["Q-C10"] == ["instructor_guide_program"],
           "schedule, week count, section, and version block the guide only")
    for d in coi.DESTINATIONS:
        result = derive(rec, d)
        expect(result["status"] == "blocked", "%s derived from the sparse outline" % d)
        credit = [b for b in result["blockers"] if b["where"] == "offering.credit_hours"]
        expect(bool(credit) == (d == "course_draft"), "%s is blocked on credit hours: %s" % (d, credit))


def oi24():
    rec, overrides = case_on("OV03", R3_BASE)
    course = derive(rec, "course_draft", overrides=overrides)
    expect(course["status"] == "blocked" and [(b["code"], b["where"]) for b in course["blockers"]] ==
           [("MISSING_REQUIRED_FIELD", "offering.credit_hours")], "Course Draft blockers %s" % course["blockers"])
    for d in ("assessment_program", "instructor_guide_program"):
        expect(derive(rec, d, overrides=overrides)["status"] == "derived", "%s is blocked by credit hours" % d)


def oi25():
    guide = derive(record("hist-3190.r2.yml"), "instructor_guide_program")
    expect(guide["status"] == "derived" and "instructor" not in guide["fragment"]["course"],
           "an omitted optional instructor stays omitted without blocking")
    rec, overrides = case("OV02")
    guide = derive(rec, "instructor_guide_program", overrides=overrides)
    expect(guide["fragment"]["course"].get("instructor") == "Dr. R. Sample", "a supplied instructor is carried")


def oi26():
    rec = record("hist-3190.r1.yml")
    guide = derive(rec, "instructor_guide_program")
    where = sorted(b["where"] for b in guide["blockers"])
    expect(guide["status"] == "blocked" and where == ["offering.course_version", "sources.schedule_calendar"],
           "the guide blockers are %s" % where)
    for d in ("course_draft", "assessment_program"):
        expect(derive(rec, d)["status"] == "derived", "%s is blocked by the missing schedule" % d)


def oi27():
    result = derive(record("data-2990.r2.yml"), "course_draft")
    expect(result["status"] == "derived" and len(result["fragment"]["outcomes"]) == 3, "proposed outcomes derive")
    classes = {result["provenance"]["outcomes[%d]" % n]["class"] for n in range(3)}
    expect(classes == {"proposal"}, "outcomes must be marked proposals, never facts: %s" % classes)
    rec, overrides = case("OV07")
    course = derive(rec, "course_draft", overrides=overrides)
    guide = derive(rec, "instructor_guide_program", overrides=overrides)
    expect([o["outcome"] for o in course["fragment"]["outcomes"]] ==
           ["Read a monument as evidence about the people who built it.", "Explain the argument a museum exhibit makes."],
           "the Course Draft carries the proposals")
    kinds = [f["kind"] for f in guide["fragment"]["sources"]["official_syllabus"]["facts"]]
    expect("learning_outcome" not in kinds, "a proposal became a guide learning outcome")


def oi28():
    rec = record("data-2990.r2.yml")
    course = derive(rec, "course_draft")
    expect(course["status"] == "derived", "the Course Draft completes")
    for d in ("assessment_program", "instructor_guide_program"):
        expect(derive(rec, d)["status"] == "blocked", "%s must stay blocked" % d)
    expect({"Q-C5", "Q-C6", "Q-C7", "Q-C10"} <= set(course["open_questions_not_blocking"]),
           "the other workflows' open questions are named as not blocking the Course Draft")


def _carried_ids(result):
    return sorted(re.search(r": (?:question|capability gap) (\S+) is", s).group(1) for s in result["fragment"]
                  ["unresolved_blockers"])


def oi29():
    rec = record("hist-3190.r3.yml")
    want = {"course_draft": ["GAP-B1", "GAP-B2", "Q-B1", "Q-B2"], "assessment_program": ["GAP-B3", "Q-B4"],
            "instructor_guide_program": ["GAP-B4", "Q-B5"]}
    for d, ids in want.items():
        result = derive(rec, d)
        expect(_carried_ids(result) == ids, "%s carries %s" % (d, _carried_ids(result)))
        expect(all(len(s) <= 400 for s in result["fragment"]["unresolved_blockers"]), "a carried blocker is too long")
    course = derive(record("data-2990.r2.yml"), "course_draft")
    expect(course["fragment"]["unresolved_blockers"] == [] and course["accepted_capability_gaps"][0]["gap"] == "GAP-C1",
           "a gap disposed proceed_without is accepted, not carried")


def oi30():
    rec = record("hist-3190.r2.yml")
    patched = coi.patch_bytes(open(os.path.join(ROOT, *rec["sources"]["schedule_calendar"]["path"].split("/")),
                                   "rb").read(), [{"find": "course_label: HIST 3190", "replace": "course_label: HIST 3190X"}])
    variant = copy.deepcopy(rec)
    variant["sources"]["schedule_calendar"]["sha256"] = coi.bytes_digest(patched)
    guide = derive(variant, "instructor_guide_program", overrides={"schedule": patched})
    expect("SCHEDULE_IDENTITY_CONFLICT" in codes(guide), "schedule identity: %s" % codes(guide))
    igp_rec = copy.deepcopy(record("stat-20100-igp.r1.yml"))
    igp_rec["interpretations"] = [i for i in igp_rec["interpretations"] if i["interpretation_id"] != "I-family-quizzes"]
    guide = derive(igp_rec, "instructor_guide_program", choices=GUIDE_CHOICES)
    expect("GUIDE_FAMILY_MISSING" in codes(guide), "family: %s" % codes(guide))
    guide = derive(record("stat-20100-igp.r1.yml"), "instructor_guide_program", choices={"guide_facts": ["F-credits"]})
    expect("NOT_A_GUIDE_FACT" in codes(guide), "not a guide fact: %s" % codes(guide))
    far = copy.deepcopy(rec)
    for m in far["decisions"]:
        if m["decision_id"] == "M-ap-calendar-end":
            m["value"] = "2027-09-30"
            m["words"] = "End the Assessment Program calendar on September 30, 2027."
    program = derive(far, "assessment_program")
    expect("AP_CALENDAR_OUT_OF_BOUNDS" in codes(program), "calendar bounds: %s" % codes(program))
    many = copy.deepcopy(rec)
    for n in range(10):
        many["capability_gaps"].append({"gap_id": "GAP-X%d" % n, "workflow": "assessment_program",
                                        "requirement": ["C-participation"], "harness_rule": "a synthetic probe gap",
                                        "disposition": "open"})
    program = derive(many, "assessment_program")
    expect("TOO_MANY_BLOCKERS" in codes(program), "blocker ceiling: %s" % codes(program))
    expect("QUOTED_WEEK_COUNT_REQUIRED" in codes(derive(record("stat-20100-cd.r1.yml"), "instructor_guide_program")),
           "an interpreted week count cannot evidence the Program's completeness")
    expect("AP_CALENDAR_EVIDENCE_MISSING" in codes(derive(record("data-2990.r2.yml"), "assessment_program")),
           "decided dates without syllabus passages cannot feed the Assessment Program calendar")


# =====================================================================================================
# item 7 - determinism, immutable revisions, predecessor digests
# =====================================================================================================
def oi31():
    runs = 0
    for name, d, rec, overrides, first in all_derivations():
        second = coi.derive(rec, d, input_root=ROOT, overrides=overrides)
        expect(wb.canonical_digest(first) == wb.canonical_digest(second), "%s %s: two derivations differ" % (name, d))
        expect(yaml.safe_dump(first, sort_keys=True) == yaml.safe_dump(second, sort_keys=True),
               "%s %s: two derivations serialize differently" % (name, d))
        expect(first["record"] == coi.record_identity(rec), "%s %s does not pin its record identity" % (name, d))
        runs += 1
    # 174 since V01-003: nine positive records and 49 positive variants (the first candidate's 15, V01-002's 19, and
    # V01-003's 24 in cases/corrective_v01_003_cases.yml), each derived for three destinations (102 at V01-002)
    expect(runs == 174, "expected 174 derivations (58 records and variants x 3 destinations), ran %d" % runs)


def oi32():
    base = work("revisions")
    for rel in ("examples/course_offering_interpretation_fixtures/inputs/hist-3190-seminar-syllabus.md",
                "examples/course_offering_interpretation_fixtures/inputs/hist-3190-schedule.yml",
                "examples/course_offering_interpretation_fixtures/records/hist-3190.r1.yml",
                "examples/course_offering_interpretation_fixtures/records/hist-3190.r2.yml"):
        target = os.path.join(base, *rel.split("/"))
        os.makedirs(os.path.dirname(target), exist_ok=True)
        shutil.copyfile(os.path.join(ROOT, *rel.split("/")), target)
    r2 = record("hist-3190.r2.yml")
    expect(not coi.validate_record(r2, base), "the unedited predecessor must verify in the copied world")
    r1_path = os.path.join(base, "examples", "course_offering_interpretation_fixtures", "records", "hist-3190.r1.yml")
    edited = coi.load_record(r1_path)
    edited["questions"][0]["question"] = edited["questions"][0]["question"] + " (edited)"
    with open(r1_path, "w", encoding="utf-8", newline="\n") as fh:
        yaml.safe_dump(edited, fh, sort_keys=False, allow_unicode=True)
    got = sorted({f["code"] for f in coi.validate_record(r2, base)})
    expect(got == ["PREDECESSOR_DIGEST"], "an edited predecessor must refuse: %s" % got)
    reused = coi.revision_identity_problems([("r1", record("hist-3190.r1.yml")), ("r1-edited", edited)])
    expect([f["code"] for f in reused] == ["REVISION_IDENTITY_REUSED"], "one revision, two contents: %s" % reused)
    rec, overrides = case("ON74")
    try:
        coi.derive(rec, "course_draft", input_root=ROOT, overrides=overrides)
    except coi.InterpretationError as exc:
        expect("PREDECESSOR_DIGEST" in str(exc), "refused for another reason: %s" % exc)
    else:
        raise AssertionError("a record naming a wrong predecessor digest was derived")


# =====================================================================================================
# CORRECTIVE V01-002 - R1 weights, R2 source support, R3 identity components, R4 registrations
# =====================================================================================================
def oi37():
    rec = record("math-101.r1.yml")
    ctx = coi.analyze(rec, ROOT)
    s = ctx["pseudo"]["assessment_program.grading_scheme"]
    expect(s["status"] == "resolved" and s["total"] == 100 and
           [(r["component"], r["weight"]) for r in s["components"]] == [("C-quizzes", 20), ("C-homework", 80)],
           "math-101: one resolved weight per declared component, summing to 100: %s" % s)
    for wid in ("W-quizzes", "W-homework"):
        expect(len(ctx["corroborating"][wid]) == 2, "%s must be bound by both the prose passage and the two-row table "
               "(each names both components): %s" % (wid, ctx["corroborating"][wid]))
    rec87, ov87 = case("ON87")
    found = coi.validate_record(rec87, ROOT, overrides=ov87)
    expect({f["code"] for f in found} == {"TYPED_VALUE_NOT_CORROBORATED"} and
           sorted(f["where"] for f in found) == ["W-homework", "W-quizzes"],
           "swapped weights totalling 100 must refuse at both weights: %s" % found)
    rec9, ov9 = case("OV09")
    s9 = scheme(rec9, ov9)
    expect(s9["status"] == "unresolved" and s9["total"] == 50 and s9["components"] ==
           [{"component": "C-quizzes", "weight": 50, "governing": ["W-quizzes", "W-quizzes-table"]}],
           "one 50-percent component asserted twice is one weight of 50, not a scheme of 100: %s" % s9)
    ap9 = derive(rec9, "assessment_program", overrides=ov9)
    expect(ap9["status"] == "blocked" and ("MISSING_REQUIRED_FIELD", "assessment_program.grading_scheme") in pairs(ap9),
           "the Assessment Program must block on the unresolved grading scheme: %s" % pairs(ap9))
    rec10, ov10 = case("OV10")
    ctx10 = coi.analyze(rec10, ROOT, overrides=ov10)
    s10 = ctx10["pseudo"]["assessment_program.grading_scheme"]
    expect(s10["status"] == "resolved" and s10["total"] == 100 and
           s10["components"][0]["governing"] == ["W-quizzes", "W-quizzes-again"],
           "duplicate supporting evidence coalesces: two assertions, one weight, still 100: %s" % s10)
    expect(ctx10["corroborating"]["W-quizzes-again"] == ["Quizzes count for 20%. Homework counts for 80%."],
           "an identical quote repeated in one entry coalesces")
    expect(derive(rec10, "assessment_program", overrides=ov10)["status"] == "derived", "OV10's program derives")
    rec11, ov11 = case("OV11")
    s11 = scheme(rec11, ov11)
    expect(s11["status"] == "unresolved" and s11["unweighted"] == ["C-project"] and s11["total"] == 100,
           "a declared component without a weight leaves the scheme unresolved although the others total 100: %s" % s11)
    expect(("MISSING_REQUIRED_FIELD", "assessment_program.grading_scheme") in
           pairs(derive(rec11, "assessment_program", overrides=ov11)), "OV11's program blocks on the grading scheme")
    rec88, ov88 = case("ON88")
    found = coi.validate_record(rec88, ROOT, overrides=ov88)
    expect([f["code"] for f in found] == ["WEIGHT_EVIDENCE_REUSED"] and "W-quizzes" in found[0]["detail"]
           and "W-quizzes-weekly" in found[0]["detail"], "one percentage claimed by two components: %s" % found)
    _o, _r, offsets = coi.weight_binding(20, "Quizzes", coi.normalize_quote("Quizzes 20%; Homework 80%"))
    _o, _r, other = coi.weight_binding(80, "Homework", coi.normalize_quote("Quizzes 20%; Homework 80%"))
    expect(offsets == [8] and other == [22], "each component binds its own percentage position: %s %s"
           % (offsets, other))


def oi38():
    rec = record("math-101.r1.yml")
    cdf = derive(rec, "course_draft")["fragment"]
    with open(os.path.join(ROOT, "examples", "course_draft_fixtures", "plan.clean.yml"), encoding="utf-8") as fh:
        clean = yaml.safe_load(fh)
    problems = cd_plan.validate_plan(_overlay_course_draft(clean, cdf))
    expect(not problems, "the Course Draft plan checker refuses the MATH 101 overlay: %s" % problems[:3])
    _base, _root, request = _guide_world("math101")
    igf = derive(rec, "instructor_guide_program")["fragment"]
    problems = igp_plan.validate_record(_overlay_guide(request, igf), resolved=False)
    expect(not problems, "the Program plan checker refuses the MATH 101 guide: %s" % problems[:3])
    result = derive(rec, "assessment_program", choices={"syllabus_path": "syllabus.md"})
    expect(result["status"] == "derived", "the MATH 101 program must derive: %s" % result["blockers"])
    fragment = result["fragment"]
    session = ap_session("math101")
    plan = session.plan(declarations=session.full_term_declarations())
    course_only = copy.deepcopy(plan)
    course_only["course"] = copy.deepcopy(fragment["course"])
    problems = ap_plan.pre_resolution_problems(course_only)
    expect(not problems, "the Assessment Program plan checker refuses the MATH 101 course block: %s" % problems[:3])
    root = work("ap-math101-syllabus")
    shutil.copyfile(os.path.join(FIXTURES, "inputs", "math-101-syllabus.md"), os.path.join(root, "syllabus.md"))
    calendar_plan = {"syllabus": copy.deepcopy(fragment["syllabus"]),
                     "syllabus_declarations": {"calendar": copy.deepcopy(fragment["syllabus_declarations"]["calendar"])}}
    prog.verify_syllabus(calendar_plan, root)
    cal = fragment["syllabus_declarations"]["calendar"]
    expect(len(cal["weeks"]) == 5 and cal["no_class_dates"][0]["date"] == "2099-06-19",
           "the MATH 101 calendar is five weeks with its one no-class date: %s" % cal)


def oi39():
    base = derive(record("stat-20100-igp.r1.yml"), "instructor_guide_program", choices=GUIDE_CHOICES)
    rec, overrides = case("OV12")
    confirmed = derive(rec, "instructor_guide_program", overrides=overrides, choices=GUIDE_CHOICES)
    expect(confirmed["status"] == "derived" and confirmed["fragment"] == base["fragment"],
           "confirming unchanged values must leave the guide fragment unchanged: %s" % pairs(confirmed))
    ident = confirmed["provenance"]["sources.official_syllabus.identity"]
    expect(ident["class"] == "decision" and ident["governing"] == ["M-confirm-label", "M-confirm-term", "M-confirm-title"]
           and ident["support"] == ["F-label", "F-term", "F-title"],
           "the identity provenance keeps the decisions as governing and the facts as support: %s" % ident)
    weeks = confirmed["provenance"]["term_calendar.weeks_declared"]
    expect(weeks["governing"] == ["M-confirm-weeks"] and weeks["support"] == ["term-week-count"],
           "the week count keeps its quoted fact as support: %s" % weeks)
    ctx = coi.analyze(rec, ROOT, overrides=overrides)
    label = ctx["resolution"][("course.label", None)]
    expect(label["class"] == "decision" and label["governing"] == ["M-confirm-label"] and label["support"] == ["F-label"],
           "the resolution keeps both: %s" % label)
    _base, _root, request = _guide_world("confirmed")
    problems = igp_plan.validate_record(_overlay_guide(request, confirmed["fragment"]), resolved=False)
    expect(not problems, "the Program plan checker refuses the confirmed guide: %s" % problems[:3])


def oi40():
    session = ap_session("confirmed")
    plan = session.plan(declarations=session.full_term_declarations())
    choices = {"syllabus_path": "syllabus.md"}
    base = derive(record("syn-201-ap.r1.yml"), "assessment_program", choices=choices)
    rec, overrides = case("OV13")
    result = derive(rec, "assessment_program", overrides=overrides, choices=choices)
    expect(result["status"] == "derived" and result["fragment"] == base["fragment"],
           "confirming the unchanged boundaries must leave the program fragment unchanged: %s" % pairs(result))
    expect(result["fragment"]["syllabus_declarations"]["calendar"] == plan["syllabus_declarations"]["calendar"],
           "the confirmed calendar equals the full-term session's declared calendar")
    prov = result["provenance"]
    expect(prov["syllabus_declarations.calendar.term_start"]["governing"] == ["M-confirm-start"] and
           prov["syllabus_declarations.calendar.term_start"]["support"] == ["F-term-start"] and
           prov["syllabus_declarations.calendar.term_evidence"]["support"] == ["F-term-end", "F-term-start"],
           "the calendar provenance keeps the decisions and names the supporting facts: %s"
           % {k: v for k, v in prov.items() if "term_" in k})
    overlaid = _ap_overlay(plan, result["fragment"])
    problems = ap_plan.pre_resolution_problems(overlaid)
    expect(not problems, "the Assessment Program plan checker refuses the confirmed calendar: %s" % problems[:3])
    prog.verify_syllabus(overlaid, str(session.inputs))


def oi41():
    r3 = record("hist-3190.r3.yml")
    rec, overrides = case("OV14")
    for d in coi.DESTINATIONS:
        a, b = derive(r3, d), derive(rec, d, overrides=overrides)
        expect(b["status"] == "derived" and a["fragment"] == b["fragment"],
               "%s: confirming the unchanged term boundaries must change nothing in the fragment: %s" % (d, pairs(b)))
    guide = derive(rec, "instructor_guide_program", overrides=overrides)
    rows = [(f["fact_id"], f["kind"]) for f in guide["fragment"]["term_calendar"]["facts"]]
    expect(rows == [("F-weeks", "week_count"), ("F-term-start", "term_boundary"), ("F-term-end", "term_boundary")],
           "the guide keeps both term-boundary rows: %s" % rows)


def oi42():
    rec, overrides = case("OV15")
    ap = derive(rec, "assessment_program", overrides=overrides)
    expect(pairs(ap) == [("AP_CALENDAR_EVIDENCE_MISSING", "term_end")],
           "a changed term end has no source support in the program: %s" % pairs(ap))
    guide = derive(rec, "instructor_guide_program", overrides=overrides)
    rows = [f["fact_id"] for f in guide["fragment"]["term_calendar"]["facts"]]
    expect(guide["status"] == "derived" and rows == ["F-weeks", "F-term-start"] and
           any(o.get("field") == "calendar.term_end" and "M-end-later" in o["reason"] for o in guide["omitted_with_reason"]),
           "the guide carries no term-end row and says why: %s %s" % (rows, guide["omitted_with_reason"]))
    course = derive(rec, "course_draft", overrides=overrides)
    end = course["provenance"]["syllabus_facts.calendar.end_date"]
    expect(course["fragment"]["syllabus_facts"]["calendar"]["end_date"] == "2027-05-07" and
           end["governing"] == ["M-end-later"] and end["support"] == [],
           "the Course Draft takes the decided date, with no departed fact as support: %s" % end)
    rec, overrides = case("OV16")
    guide = derive(rec, "instructor_guide_program", overrides=overrides, choices=GUIDE_CHOICES)
    expect(pairs(guide) == [("GUIDE_IDENTITY_REQUIRES_SYLLABUS_WORDS", "course.title"),
                            ("QUOTED_WEEK_COUNT_REQUIRED", "calendar.week_count")],
           "a changed title and week count have no syllabus support: %s" % pairs(guide))
    rec, overrides = case("OV17")
    ap = derive(rec, "assessment_program", overrides=overrides)
    expect(pairs(ap) == [("AP_CALENDAR_EVIDENCE_MISSING", "M-no-class-sitting")],
           "a decided no-class date does not borrow its attached quote: %s" % pairs(ap))


def oi43():
    rec, overrides = case("OV18")
    guide = derive(rec, "instructor_guide_program", overrides=overrides, choices=GUIDE_CHOICES)
    private = [b for b in guide["blockers"] if b["code"] == "PRIVATE_DEPENDENCY"]
    expect(guide["status"] == "blocked" and any(b["where"] == "term_calendar.weeks_declared" for b in private),
           "a public confirmation must not launder a private supporting fact: %s" % pairs(guide))
    unconfirmed = coi.apply_mutations(rec, [{"op": "remove", "target": "M-confirm-weeks"}])
    control = derive(unconfirmed, "instructor_guide_program", overrides=overrides, choices=GUIDE_CHOICES)
    expect(any(b == ("PRIVATE_DEPENDENCY", "term_calendar.weeks_declared") for b in pairs(control)),
           "the same private fact, unconfirmed, is refused in the same place: %s" % pairs(control))
    for cid, where in (("OV19", "course.title"), ("OV20", "course.label")):
        rec, overrides = case(cid)
        guide = derive(rec, "instructor_guide_program", overrides=overrides, choices=GUIDE_CHOICES)
        expect(pairs(guide) == [("GUIDE_IDENTITY_REQUIRES_SYLLABUS_WORDS", where)],
               "%s: mismatched support must not stand in for the syllabus's words: %s" % (cid, pairs(guide)))
    # CHANGED OUTCOME (V01-003 C4, approved by Matt): OV21's scenario is unchanged - no term fact, and the governing
    # decision attaches "Term: Fall 2099" - and that quote now passes the same typed term rule a fact's quote passes, so
    # it supplies the identity's syllabus words and the guide derives the unchanged fragment. V01-002 asserted
    # GUIDE_IDENTITY_REQUIRES_SYLLABUS_WORDS at offering.term here, when attached quotes were never evidence.
    rec, overrides = case("OV21")
    guide = derive(rec, "instructor_guide_program", overrides=overrides, choices=GUIDE_CHOICES)
    base = derive(record("stat-20100-igp.r1.yml"), "instructor_guide_program", choices=GUIDE_CHOICES)
    expect(guide["status"] == "derived" and guide["fragment"] == base["fragment"],
           "OV21: an eligible attached quote supplies the term's syllabus words: %s" % pairs(guide))


def oi44():
    rec = record("math-101.r1.yml")
    status = identity_status(rec)
    expect(status == "catalog_number_coincidence", "MATH 101 with section 101 is a catalog-number coincidence: %s"
           % status)
    cdf, apf, igf = _three(rec)
    composed = _coherent(cdf, apf, igf, "MATH 101", "Summer 2099", "101", status)
    expect(composed == "MATH 101-101", "the display keeps the complete catalog identity and the separate offering")
    for d in coi.DESTINATIONS:
        disclosed = derive(rec, d)["catalog_identity"]
        expect(disclosed["status"] == "catalog_number_coincidence" and "MATH 101-101" in disclosed["detail"],
               "%s discloses how the label and section were settled: %s" % (d, disclosed))
    NOTES["identity_math_101"] = composed


def oi45():
    rec, overrides = case("OV22")
    status = identity_status(rec, overrides)
    cdf, apf, igf = _three(rec, overrides)
    composed = _coherent(cdf, apf, igf, "MATH-101", "Summer 2099", "101", status)
    expect(status == "catalog_number_coincidence" and composed == "MATH-101-101",
           "a hyphenated catalog identifier whose number equals the section is admitted: %s %s" % (status, composed))
    with open(os.path.join(ROOT, "examples", "course_draft_fixtures", "plan.clean.yml"), encoding="utf-8") as fh:
        clean = yaml.safe_load(fh)
    expect(not cd_plan.validate_plan(_overlay_course_draft(clean, cdf)), "the Course Draft checker refuses MATH-101")
    _base, _root, request = _guide_world("hyphen101")
    expect(not igp_plan.validate_record(_overlay_guide(request, igf), resolved=False),
           "the Program plan checker refuses the MATH-101 guide")
    NOTES["identity_hyphenated_coincident"] = composed


def oi46():
    wants = {"ON72": "is the recorded catalog label 'HIST 3190' (F-label) joined to the offering's section '01'",
             "ON89": "is the recorded catalog label 'MATH 101' (F-label) joined to the offering's section '101'",
             "ON90": "is the recorded catalog label 'HIST 3190' (the bound schedule record's course_label) joined",
             "ON91": "names the offering's section '01' after a section keyword",
             "ON92": "is the recorded catalog label 'HIST 3190' (F-label) joined to the offering's section '01'"}
    for cid, phrase in wants.items():
        rec, overrides = case(cid)
        found = coi.validate_record(rec, ROOT, overrides=overrides)
        expect([f["code"] for f in found] == ["LABEL_CARRIES_OFFERING"] and phrase in found[0]["detail"],
               "%s must refuse by its named components: %s" % (cid, found))
    for cid in ("OV23", "OV25"):    # a hyphen and a period between the catalog number and the section
        rec, overrides = case(cid)
        expect(not coi.validate_record(rec, ROOT, overrides=overrides), "%s: an unresolved ambiguity is valid" % cid)
        for d in coi.DESTINATIONS:
            result = derive(rec, d, overrides=overrides)
            expect(result["status"] == "blocked" and ("LABEL_OFFERING_AMBIGUOUS", "course.label") in pairs(result)
                   and result["catalog_identity"]["status"] == "ambiguous",
                   "%s %s must block on the unresolved label ambiguity and disclose it: %s" % (cid, d, pairs(result)))
        for d in ("course_draft", "assessment_program"):
            expect(pairs(derive(rec, d, overrides=overrides)) == [("LABEL_OFFERING_AMBIGUOUS", "course.label")],
                   "%s %s blocks on the ambiguity alone" % (cid, d))
    rec, overrides = case("OV24")
    for d in ("course_draft", "assessment_program"):
        result = derive(rec, d, overrides=overrides)
        expect(result["status"] == "derived" and result["catalog_identity"]["status"] == "confirmed_by_decision" and
               "M-label-confirm" in result["catalog_identity"]["detail"],
               "%s derives once a named decision settles the catalog label: %s" % (d, pairs(result)))
    expect(derive(rec, "course_draft", overrides=overrides)["fragment"]["course"]["course_id"] == "HIST 3190-01",
           "the confirmed catalog label is carried whole")


def oi47():
    expected = {  # name: (identity status, {destination: label carried}, composed guide line or None)
        "stat-20100-cd.r1.yml": ("not_applicable", {"course_draft": "STAT-20100"}, None),
        "stat-20100-igp.r1.yml": ("section_free", {}, "STAT 20100-02"),
        "syn-201-ap.r1.yml": ("not_applicable", {"assessment_program": "SYN 201"}, None),
        "hist-3190.r1.yml": ("section_free", {"course_draft": "HIST 3190", "assessment_program": "HIST 3190"}, None),
        "hist-3190.r2.yml": ("section_free", {"course_draft": "HIST 3190"}, "HIST 3190-01"),
        "data-2990.r1.yml": ("not_applicable", {}, None),
        "data-2990.r2.yml": ("not_applicable", {"course_draft": "DATA 2990"}, None),
    }
    for name, (status, labels, composed) in expected.items():
        rec = record(name)
        expect(identity_status(rec) == status, "%s identity status %s" % (name, identity_status(rec)))
        for d, label in labels.items():
            fragment = derive(rec, d)["fragment"] or {}
            carried = fragment.get("course", {}).get("course_id" if d == "course_draft" else "label")
            expect(carried == label, "%s %s carries %r" % (name, d, carried))
        if composed:
            choices = GUIDE_CHOICES if name.startswith("stat-20100-igp") else None
            guide = derive(rec, "instructor_guide_program", choices=choices)
            expect(guide["status"] == "derived" and coi.composed_guide_identity(guide["fragment"]) == composed,
                   "%s composes %r" % (name, composed))


def _direct_imports(path):
    """The repository scripts a file imports (at module level or inside a function), by AST."""
    with open(path, encoding="utf-8") as fh:
        tree = ast.parse(fh.read())
    names = {a.name.split(".")[0] for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names}
    names |= {n.module.split(".")[0] for n in ast.walk(tree) if isinstance(n, ast.ImportFrom) and n.module}
    return sorted("scripts/%s.py" % m for m in names if os.path.isfile(os.path.join(HERE, m + ".py")))


def oi48():
    import validate_v3_suite as suite

    def obliged(path):
        return {k for surface, keys, _w in suite.GOVERNANCE_OBLIGATIONS
                if path == surface.rstrip("/") or path.startswith(surface.rstrip("/") + "/") for k in keys}

    own = {"scripts/_course_offering_interpretation.py", "scripts/check_course_offering_interpretation.py",
           "scripts/validate_v3_course_offering_interpretation.py"}
    both = set(_direct_imports(os.path.join(HERE, "_course_offering_interpretation.py")))
    both |= set(_direct_imports(os.path.join(HERE, "check_course_offering_interpretation.py")))
    proof = set(_direct_imports(os.path.join(HERE, "validate_v3_course_offering_interpretation.py")))
    bound = set()
    for _name, rec in list(coi_check.positive_records()) + list(coi_check.route_records()):
        for key in ("syllabus", "schedule_calendar"):
            binding = rec["sources"].get(key)
            if isinstance(binding, dict):
                bound.add(binding["path"])
        bound.update(d["source"]["path"] for d in rec.get("defaults") or [])
        bound.update(d["value"]["configuration"] for d in rec.get("decisions") or []
                     if d.get("field") == "course_draft.starting_configuration" and isinstance(d.get("value"), dict))
    governance = {"contracts/shared/course_offering_interpretation.yml", "checks/shared/course_offering_interpretation.yml",
                  "registries/available_foundation.v3.yml", ".gitattributes", "scripts/validate_v3_suite.py",
                  "examples/course_draft_fixtures/plan.clean.yml"}
    missing = []
    for path in sorted((both | bound) - own):
        lacking = {PROOF_KEY, CHECK_KEY} - obliged(path)
        if lacking:
            missing.append("%s lacks %s" % (path, sorted(lacking)))
    for path in sorted((proof | governance) - own - both - bound):
        if PROOF_KEY not in obliged(path):
            missing.append("%s lacks %s" % (path, PROOF_KEY))
    expect(not missing, "direct dependencies of this proof that no suite obligation registers: %s" % missing)
    NOTES["registered_dependencies"] = {"module_and_checker": len((both | bound) - own),
                                        "validator_only": len((proof | governance) - own - both - bound)}


# =====================================================================================================
# CORRECTIVE V01-003 - C1 support privacy, C2 calendar rows, C3 identity components, C4 attached quotes
# (the new committed cases are in cases/corrective_v01_003_cases.yml)
# =====================================================================================================
C1_CD = ("course.contact_pattern", "syllabus_facts.delivery_pattern")
AP_CHOICES = {"syllabus_path": "syllabus.md"}


def _private_hits(result):
    return {b["where"]: b["detail"] for b in result["blockers"] if b["code"] == "PRIVATE_DEPENDENCY"}


def oi49():
    rec, overrides = case("OV26")
    expect(not coi.validate_record(rec, ROOT, overrides=overrides),
           "OV26 is a valid reading: the support relation is inferred, so a restrictive implicit dependency does not "
           "refuse at admission")
    ctx = coi.analyze(rec, ROOT, overrides=overrides)
    expect(ctx["entry_support"].get("M-confirm-weeks") == ["F-weeks"],
           "the confirmation is supported by F-weeks: %s" % ctx["entry_support"])
    expect(ctx["admission_classes"]["M-confirm-weeks"] == "public_eligible" and
           ctx["effective"]["M-confirm-weeks"] == ctx["effective"]["I-contact"] ==
           ctx["effective"]["I-cd-pattern"] == "private_lms",
           "admission keeps the declared classes; derivations read the support-aware classes")
    cd = derive(rec, "course_draft", overrides=overrides)
    hits = _private_hits(cd)
    expect(cd["status"] == "blocked" and set(hits) == set(C1_CD) and all("F-weeks" in d for d in hits.values()),
           "OV26: the Course Draft must refuse both readings, naming F-weeks: %s" % cd["blockers"])
    guide = derive(rec, "instructor_guide_program", overrides=overrides)
    expect({("PRIVATE_DEPENDENCY", "term_calendar.weeks_declared"), ("PRIVATE_DEPENDENCY", "term_calendar.facts[0]")}
           <= set(pairs(guide)), "the guide refuses the confirmed private week count and its row: %s" % pairs(guide))
    expect(derive(rec, "assessment_program", overrides=overrides)["status"] == "derived",
           "the Assessment Program (ceiling private_lms, no week count) still derives")
    rec, overrides = case("OV27")
    cd = derive(rec, "course_draft", overrides=overrides)
    expect(cd["status"] == "derived", "OV27 derives: %s" % pairs(cd))
    for path in C1_CD:
        p = cd["provenance"][path]
        expect({"M-confirm-weeks", "F-weeks", "F-meetings"} <= set(p["origins"]) and
               p["classification"] == "public_eligible",
               "%s: the origins name the confirmation and its supporting fact: %s" % (path, p))
    rec, overrides = case("OV28")
    expect(not coi.validate_record(rec, ROOT, overrides=overrides), "OV28 is valid")
    cd = derive(rec, "course_draft", overrides=overrides)
    hits = _private_hits(cd)
    expect(cd["status"] == "blocked" and set(hits) == set(C1_CD) and all("F-weeks" in d for d in hits.values()),
           "OV28: a longer chain and a further confirmation declassify nothing: %s" % cd["blockers"])
    ctx = coi.analyze(rec, ROOT, overrides=overrides)
    chain = coi.closure(ctx["index"], ["I-cd-pattern"], ctx["entry_support"])
    expect({"M-contact", "M-reconfirm-weeks", "M-confirm-weeks", "F-weeks"} <= set(chain) and
           "F-weeks" not in coi.closure(ctx["index"], ["I-cd-pattern"]),
           "only the source-support relation reaches F-weeks from I-cd-pattern: %s" % chain)
    rec, overrides = case("ON93")
    found = coi.validate_record(rec, ROOT, overrides=overrides)
    expect({f["code"] for f in found} == {"CLASSIFICATION_DOWNGRADE"} and
           sorted(f["where"] for f in found) == ["I-cd-pattern", "I-contact"],
           "explicit dependants of a private confirmation still refuse at admission: %s" % found)
    rec, overrides = case("OV29")
    cd, guide = derive(rec, "course_draft", overrides=overrides), derive(rec, "instructor_guide_program",
                                                                         overrides=overrides)
    expect(set(_private_hits(cd)) == set(C1_CD) and "term_calendar.weeks_declared" in _private_hits(guide),
           "OV29: declared private, the readings and the week count stay private: %s %s" % (pairs(cd), pairs(guide)))
    rec, overrides = case("OV30")
    ctx = coi.analyze(rec, ROOT, overrides=overrides)
    cd = derive(rec, "course_draft", overrides=overrides)
    origins = set(cd["provenance"]["course.contact_pattern"]["origins"]) if cd["status"] == "derived" else set()
    expect(cd["status"] == "derived" and "F-weeks" in origins and not origins & {"W-participation", "C-participation"}
           and ctx["entry_support"].get("M-confirm-weeks") == ["F-weeks"],
           "OV30: an unrelated private weight of equal value is no dependency: %s %s" % (pairs(cd), sorted(origins)))
    rec, overrides = case("OV31")
    ctx = coi.analyze(rec, ROOT, overrides=overrides)
    expect(not ctx["findings"] and ctx["entry_support"].get("M-confirm-weeks") == ["F-weeks", "F-weeks-again"] and
           not any(ctx["index"][e][0] == "fact" for e in ctx["entry_support"]),
           "OV31: coalesced facts support the confirmation and carry no support edge: %s" % ctx["entry_support"])
    for d in ("course_draft", "instructor_guide_program"):
        expect(derive(rec, d, overrides=overrides)["status"] == "derived", "OV31 %s derives" % d)
    weeks = derive(rec, "instructor_guide_program", overrides=overrides)["provenance"]["term_calendar.weeks_declared"]
    expect(weeks["support"] == ["F-weeks", "F-weeks-again"], "both coalesced facts support the week count: %s" % weeks)
    for cid, code in (("ON45", "DANGLING_REFERENCE"), ("ON47", "DEPENDENCY_CYCLE")):
        rec, overrides = case(cid)
        got = sorted({f["code"] for f in coi.validate_record(rec, ROOT, overrides=overrides)})
        expect(got == [code], "%s keeps its refusal: %s" % (cid, got))
    rec, overrides = case("OV18")      # V01-002's direct case keeps its outcome under the derivation-time choice
    expect(not coi.validate_record(rec, ROOT, overrides=overrides) and "term_calendar.weeks_declared" in _private_hits(
        derive(rec, "instructor_guide_program", overrides=overrides, choices=GUIDE_CHOICES)),
        "OV18 stays a valid reading refused at the guide")
    # VALUE, not TEXT: a public decision whose value is private only through its support (credits confirmed over a
    # private fact) does not turn its own attached words into private text, so a public guide fact quoting the same
    # words keeps its row; the private value itself is refused wherever it would be carried (here, the Course Draft).
    probe = coi.apply_mutations(record("stat-20100-igp.r1.yml"), [
        {"op": "set", "target": "F-credits", "key": "classification", "value": "private_lms"},
        {"op": "append", "section": "decisions", "entry": {
            "decision_id": "M-credits", "field": "offering.credit_hours", "value": 3,
            "quotes": ["All course materials are provided on the public course site at no cost."],
            "statement": "Confirm the credit hours.", "words": "The course carries 3 credits.",
            "decided_by": "Casey Human Owner", "decided_on": "2099-08-01", "status": "passed_by_human",
            "classification": "public_eligible"}}])
    ctx = coi.analyze(probe, ROOT)
    guide = derive(probe, "instructor_guide_program", choices=GUIDE_CHOICES)
    expect(not ctx["findings"] and ctx["effective"]["M-credits"] == "private_lms" and
           ctx["admission_classes"]["M-credits"] == "public_eligible" and guide["status"] == "derived" and
           "materials-open" in [f["fact_id"] for f in guide["fragment"]["sources"]["official_syllabus"]["facts"]] and
           ("PRIVATE_DEPENDENCY", "course.credits") in pairs(derive(probe, "course_draft")),
           "a privately supported value leaves its decision's attached words public text: %s %s"
           % (pairs(guide), ctx["findings"][:2]))


def oi50():
    contexts, entries, derived = {}, 0, 0
    for name, d, rec, overrides, result in all_derivations():
        if name not in contexts:
            contexts[name] = coi.analyze(rec, ROOT, overrides=overrides)
        ctx = contexts[name]
        support = ctx["entry_support"]
        for eid, facts in support.items():
            expect(ctx["index"][eid][0] != "fact" and all(ctx["index"][f][0] == "fact" for f in facts),
                   "%s: a support edge %s -> %s; the relation runs from a non-fact to facts only" % (name, eid, facts))
        if result["status"] != "derived":
            continue
        derived += 1
        for path, p in result["provenance"].items():
            seeds = list(p["governing"]) + list(p["support"]) + [e["entry"] for e in p.get("evidence") or []]
            want = coi.closure(ctx["index"], seeds, support)
            expect(p["origins"] == want, "%s %s %s: origins %s, but the support-aware closure is %s"
                   % (name, d, path, p["origins"], want))
            declared = [ctx["index"][o][1].get("classification") for o in p["origins"]]
            strongest = max(declared, key=coi.CLASSIFICATIONS.index) if declared else coi.CLASSIFICATIONS[0]
            expect(p["classification"] == strongest, "%s %s %s: classification %s, closure %s"
                   % (name, d, path, p["classification"], strongest))
            entries += 1
    NOTES["c1_provenance_audit"] = {"derived_results": derived, "provenance_entries": entries}


def oi51():
    rec, overrides = case("OV14")
    guide = derive(rec, "instructor_guide_program", overrides=overrides)
    prov = guide["provenance"]
    for n, (gov, fact) in ((1, ("M-confirm-start", "F-term-start")), (2, ("M-confirm-end", "F-term-end"))):
        p = prov["term_calendar.facts[%d]" % n]
        expect(p["governing"] == [gov] and p["class"] == "decision" and p["support"] == [fact] and
               p["origins"] == sorted([gov, fact]) and p["classification"] == "public_eligible" and
               p["evidence"] == [{"kind": "fact_quote", "entry": fact}] and
               p["shown_evidence"] == {"kind": "fact_quote", "entry": fact},
               "OV14 row %d keeps its governor and support apart from the passage it shows: %s" % (n, p))
    w = prov["term_calendar.facts[0]"]
    expect(w["governing"] == ["F-weeks"] and w["class"] == "fact" and w["support"] == ["F-weeks"],
           "an unconfirmed week count keeps its fact as governor: %s" % w)
    _base, _root, request = _guide_world("ov14")
    problems = igp_plan.validate_record(_overlay_guide(request, guide["fragment"]), resolved=False)
    expect(not problems, "the Program plan checker refuses the confirmed guide: %s" % problems[:3])
    rec, overrides = case("OV12")
    w = derive(rec, "instructor_guide_program", overrides=overrides,
               choices=GUIDE_CHOICES)["provenance"]["term_calendar.facts[0]"]
    expect(w["governing"] == ["M-confirm-weeks"] and w["class"] == "decision" and w["support"] == ["term-week-count"]
           and w["shown_evidence"] == {"kind": "fact_quote", "entry": "term-week-count"},
           "OV12's week-count row keeps its confirming decision as governor: %s" % w)
    for cid, source in (("OV32", "M-confirm-start"), ("OV33", "F-term-start-private")):
        rec, overrides = case(cid)
        expect(not coi.validate_record(rec, ROOT, overrides=overrides), "%s is valid" % cid)
        guide = derive(rec, "instructor_guide_program", overrides=overrides)
        hits = _private_hits(guide)
        expect(guide["status"] == "blocked" and list(hits) == ["term_calendar.facts[1]"] and
               source in hits["term_calendar.facts[1]"],
               "%s: the guide refuses the term-start row by name, naming %s: %s" % (cid, source, guide["blockers"]))
        expect(("PRIVATE_DEPENDENCY", "syllabus_facts.calendar.start_date") in
               pairs(derive(rec, "course_draft", overrides=overrides)), "%s: the Course Draft refuses the start" % cid)
        expect(derive(rec, "assessment_program", overrides=overrides)["status"] == "derived",
               "%s: the Assessment Program (ceiling private_lms) derives" % cid)
    # CHANGED ROW RULE: a boundary whose only eligible evidence is private is refused by name, never silently omitted
    rec, overrides = case("OV34")
    guide = derive(rec, "instructor_guide_program", overrides=overrides)
    expect(set(_private_hits(guide)) == {"term_calendar.facts[1]", "term_calendar.facts[2]"} and
           not guide["omitted_with_reason"],
           "OV34: private boundaries are refused by name: %s %s" % (pairs(guide), guide["omitted_with_reason"]))
    # retained: a changed boundary with no eligible evidence, and boundaries the record does not state
    rec, overrides = case("OV15")
    guide = derive(rec, "instructor_guide_program", overrides=overrides)
    expect(guide["status"] == "derived" and [f["fact_id"] for f in guide["fragment"]["term_calendar"]["facts"]] ==
           ["F-weeks", "F-term-start"] and [o["field"] for o in guide["omitted_with_reason"]] == ["calendar.term_end"],
           "OV15: the changed term end is still omitted with its reason: %s" % guide["omitted_with_reason"])
    guide = derive(record("stat-20100-igp.r1.yml"), "instructor_guide_program", choices=GUIDE_CHOICES)
    expect([f["kind"] for f in guide["fragment"]["term_calendar"]["facts"]] == ["week_count"] and
           not guide["omitted_with_reason"], "a record with no term boundaries carries no boundary row")


IDENTITY_BATTERY = (
    # (label, section, class governing the label, other recorded catalog labels, schedule course_label,
    #  status, settled_by, why)
    ("HIST 3190", "01", "fact", (), None, "section_free", "section_absent", "the section occurs nowhere in the label"),
    ("STAT 20100", "01", "fact", (), None, "section_free", "catalog_shape",
     "01 inside 20100 is no component, and the SUBJECT NUMBER shape settles it"),
    ("MATH 101", "101", "fact", (), None, "catalog_number_coincidence", "catalog_shape", "the number equals the section"),
    ("MATH-101", "101", "fact", (), None, "catalog_number_coincidence", "catalog_shape", "the hyphenated shape"),
    ("MATH 101 (101)", "101", "decision", ("MATH 101",), None, "combined", "recorded_components", "parentheses"),
    ("HIST 3190 - 01", "01", "decision", ("HIST 3190",), None, "combined", "recorded_components", "a spaced hyphen"),
    ("HIST 3190/01", "01", "decision", ("HIST 3190",), None, "combined", "recorded_components", "a slash"),
    ("HIST 3190 [01]", "01", "fact", (), "HIST 3190", "combined", "recorded_components",
     "brackets, against the schedule's own course_label"),
    ("01-HIST 3190", "01", "decision", ("HIST 3190",), None, "combined", "recorded_components",
     "the section before the catalog label"),
    ("MATH-101 (101)", "101", "decision", ("MATH 101",), None, "combined", "recorded_components",
     "the recorded label in its declared separator spelling"),
    ("HIST 3190 (01) Honors", "01", "decision", ("HIST 3190",), None, "combined", "recorded_components",
     "a further component beside the section"),
    ("HIST 3190 (Section 01)", "01", "decision", (), None, "combined", "section_keyword",
     "a section keyword inside parentheses"),
    ("HIST 3190 (01)", "01", "fact", (), None, "ambiguous", "unresolved", "nothing recorded settles the ending"),
    ("HIST 3190 (01)", "01", "decision", (), None, "confirmed_by_decision", "human_decision",
     "a named decision settles a genuine ambiguity"),
    ("STAT 20100 Lab", "01", "fact", (), None, "ambiguous", "unresolved",
     "an unfamiliar shape in which the section's digits occur is never declared section-free"),
    ("HIST 3190 H01", "01", "fact", ("HIST 3190",), None, "ambiguous", "unresolved",
     "a section glued to a letter is no separate component, so no combination is proved and none is excluded"),
    ("MATH 10101", "01", "decision", ("MATH 101",), None, "section_free", "catalog_shape",
     "THE STATED LIMIT: an undelimited concatenation is not recognized; the declared SUBJECT NUMBER shape settles it"),
    ("AB 101", "ab", "fact", (), None, "ambiguous", "unresolved",
     "a section equal to the subject (in any case) is not settled by the shape"),
)


def _identity_probe(label, section, cls, recorded, schedule_label):
    """label_offering over a minimal synthetic reading: the label and section entries and the other recorded labels."""
    index = {"L": (cls, {"field": "course.label", "value": label}),
             "S": ("fact", {"field": "offering.section", "value": section})}
    for n, other in enumerate(recorded):
        index["R%d" % n] = ("fact", {"field": "course.label", "value": other})
    resolution = {("course.label", None): {"status": "resolved", "value": label, "class": cls, "governing": ["L"]},
                  ("offering.section", None): {"status": "resolved", "value": section, "class": "fact",
                                               "governing": ["S"]}}
    findings = []
    out = coi.label_offering(index, list(index), set(index), resolution,
                             {"schedule": {"course_label": schedule_label}} if schedule_label else {}, findings)
    return out, findings


def oi52():
    for label, section, cls, recorded, schedule, status, settled, why in IDENTITY_BATTERY:
        out, findings = _identity_probe(label, section, cls, recorded, schedule)
        expect(out["status"] == status and out["settled_by"] == settled and
               bool(findings) == (status == "combined") and out["detail"],
               "%s: %r / section %r -> %s by %s (%s)" % (why, label, section, out["status"], out["settled_by"], findings))
    wants = {"ON94": "is the recorded catalog label 'MATH 101' (F-label) joined to the offering's section '101'",
             "ON95": "is the recorded catalog label 'HIST 3190' (F-label) joined to the offering's section '01'",
             "ON96": "is the recorded catalog label 'HIST 3190' (F-label) joined to the offering's section '01'",
             "ON97": "is the recorded catalog label 'MATH 101' (the bound schedule record's course_label) joined",
             "ON98": "names the offering's section '01' after a section keyword"}
    for cid, phrase in wants.items():
        rec, overrides = case(cid)
        found = coi.validate_record(rec, ROOT, overrides=overrides)
        expect([f["code"] for f in found] == ["LABEL_CARRIES_OFFERING"] and phrase in found[0]["detail"],
               "%s must refuse by its named components: %s" % (cid, found))
        for d in ("course_draft", "assessment_program"):
            try:
                coi.derive(rec, d, input_root=ROOT, overrides=overrides)
            except coi.InterpretationError as exc:
                expect("LABEL_CARRIES_OFFERING" in str(exc), "%s %s refused for another reason: %s" % (cid, d, exc))
            else:
                raise AssertionError("%s: a %s fragment was derived from a combined label" % (cid, d))
    rec, overrides = case("OV35")
    expect(not coi.validate_record(rec, ROOT, overrides=overrides), "OV35: an unresolved relation is a valid reading")
    for d in coi.DESTINATIONS:
        result = derive(rec, d, overrides=overrides)
        disclosed = result["catalog_identity"]
        expect(result["status"] == "blocked" and ("LABEL_OFFERING_AMBIGUOUS", "course.label") in pairs(result) and
               disclosed["status"] == "ambiguous" and disclosed["settled_by"] == "unresolved",
               "OV35 %s must block on the unresolved relation and disclose it: %s %s" % (d, pairs(result), disclosed))
    rec, overrides = case("OV36")
    for d in ("course_draft", "assessment_program"):
        result = derive(rec, d, overrides=overrides)
        disclosed = result["catalog_identity"]
        expect(result["status"] == "derived" and disclosed["status"] == "confirmed_by_decision" and
               disclosed["settled_by"] == "human_decision" and disclosed["entries"] == ["M-label-confirm"] and
               "human-confirmed, not mechanically proved" in disclosed["detail"],
               "OV36 %s: a named human settlement, disclosed as such with its provenance: %s" % (d, disclosed))
    rec, overrides = case("OV24")
    expect(coi.analyze(rec, ROOT, overrides=overrides)["label_offering"]["settled_by"] == "human_decision",
           "OV24 is a human settlement")
    for name, settled in (("math-101.r1.yml", "catalog_shape"), ("hist-3190.r3.yml", "section_absent"),
                          ("stat-20100-igp.r1.yml", "section_absent"), ("syn-201-ap.r1.yml", "nothing_to_compare")):
        got = coi.analyze(record(name), ROOT)["label_offering"]
        expect(got["settled_by"] == settled, "%s identity rests on %s, not %s" % (name, settled, got))
    for name, d, _rec, _ov, result in all_derivations():
        disclosed = result["catalog_identity"]
        expect(disclosed["status"] in coi.LABEL_OFFERING_STATUSES and disclosed["settled_by"] in coi.LABEL_SETTLED_BY
               and isinstance(disclosed["entries"], list) and disclosed["detail"],
               "%s %s discloses its identity relation incompletely: %s" % (name, d, disclosed))
        if disclosed["status"] == "section_free":
            expect(disclosed["settled_by"] in ("section_absent", "catalog_shape"),
                   "%s %s: section_free rests only on affirmative evidence: %s" % (name, d, disclosed))


def _ap_receiving(tag, fragment, syllabus_bytes=None):
    """The Assessment Program's receiving checks over one derived fragment, through its validator's own full-term
    session. The session's plan is expanded (by the session's own plan()) from its full-term declarations carrying the
    DERIVED calendar, so the inventory accounts for every week the derived calendar declares; the derived course block,
    syllabus binding, calendar, and blockers laid over it pass the plan checker; and the kernel's verify_syllabus
    re-measures the bound syllabus (the case's patched bytes, written into a fresh world, where the case patches it)
    and finds every cited passage."""
    session = ap_session(tag)
    declarations = session.full_term_declarations()
    declarations["calendar"] = copy.deepcopy(fragment["syllabus_declarations"]["calendar"])
    plan = session.plan(declarations=declarations)
    overlaid = _ap_overlay(plan, fragment)
    problems = ap_plan.pre_resolution_problems(overlaid)
    expect(not problems, "%s: the Assessment Program plan checker refuses the overlaid plan: %s" % (tag, problems[:3]))
    root = str(session.inputs)
    if syllabus_bytes is not None:
        root = work("ap-%s-syllabus" % tag)
        with open(os.path.join(root, "syllabus.md"), "wb") as fh:
            fh.write(syllabus_bytes)
    prog.verify_syllabus(overlaid, root)


def oi53():
    base = derive(record("syn-201-ap.r1.yml"), "assessment_program", choices=AP_CHOICES)
    base_cal = base["fragment"]["syllabus_declarations"]["calendar"]
    rec, overrides = case("OV37")
    result = derive(rec, "assessment_program", overrides=overrides, choices=AP_CHOICES)
    cal = (result["fragment"] or {}).get("syllabus_declarations", {}).get("calendar") or {}
    # a real extension: the program calendar ends 2099-12-11 (16 weeks), a week after the term end 2099-12-04 (15);
    # the full-term session's rhythms over 16 weeks give 58 planned assessments, inside the receiving grammar's 1..60
    expect(result["status"] == "derived" and cal["term_end"] == "2099-12-11" and len(cal["weeks"]) == 16 and
           base_cal["term_end"] == "2099-12-04" and len(base_cal["weeks"]) == 15 and
           cal["term_evidence"] == ["Classes begin 2099-08-24.", "The assessment calendar closes 2099-12-11."],
           "OV37 extends the program calendar past the term end on its eligible attached quote: %s %s"
           % (pairs(result), cal.get("term_evidence")))
    p = result["provenance"]["syllabus_declarations.calendar.term_end"]
    res = coi.analyze(rec, ROOT, overrides=overrides)["resolution"][("assessment_program.calendar_end", None)]
    expect(p["governing"] == ["M-ap-calendar-end"] and p["class"] == "decision" and p["support"] == [] and
           p["evidence"] == [{"kind": "decision_attached_quote", "entry": "M-ap-calendar-end"}] and
           res["class"] == "decision" and res["support"] == [],
           "the decision governs, is no sourced fact, and its evidence is named by kind: %s" % p)
    _ap_receiving("ov37", result["fragment"], overrides["syllabus"])
    rec, overrides = case("OV38")
    result = derive(rec, "assessment_program", overrides=overrides, choices=AP_CHOICES)
    expect(result["status"] == "derived" and result["fragment"] == base["fragment"],
           "OV38: decision-only no-class dates give the fact-based calendar: %s" % pairs(result))
    for n, did in ((1, "M-no-class-2"), (2, "M-no-class-3")):
        p = result["provenance"]["syllabus_declarations.calendar.no_class_dates[%d]" % n]
        expect(p["governing"] == [did] and p["class"] == "decision" and p["support"] == [] and
               p["evidence"] == [{"kind": "decision_attached_quote", "entry": did}], "OV38 no-class %d: %s" % (n, p))
    _ap_receiving("ov38", result["fragment"])
    rec, overrides = case("OV21")    # the approved changed outcome, from the guide's side
    guide = derive(rec, "instructor_guide_program", overrides=overrides, choices=GUIDE_CHOICES)
    ident = guide["provenance"]["sources.official_syllabus.identity"]
    expect(guide["status"] == "derived" and ident["class"] == "decision" and ident["support"] == ["F-label", "F-title"]
           and {"kind": "decision_attached_quote", "entry": "M-term-quoted"} in ident["evidence"],
           "OV21: the identity names the attached quote by kind and keeps its facts as support: %s" % ident)
    _base, _root, request = _guide_world("ov21")
    expect(not igp_plan.validate_record(_overlay_guide(request, guide["fragment"]), resolved=False),
           "the Program plan checker refuses OV21's guide")
    rec, overrides = case("OV39")
    guide = derive(rec, "instructor_guide_program", overrides=overrides)
    rows = [(f["fact_id"], f["kind"]) for f in (guide["fragment"] or {}).get("term_calendar", {}).get("facts", [])]
    expect(guide["status"] == "derived" and rows == [("F-weeks", "week_count"), ("F-term-start", "term_boundary"),
                                                    ("M-term-end", "term_boundary")],
           "OV39: the decision's eligible attached quote backs the term-end row: %s %s" % (pairs(guide), rows))
    p = guide["provenance"]["term_calendar.facts[2]"]
    expect(p["governing"] == ["M-term-end"] and p["class"] == "decision" and p["support"] == [] and
           p["shown_evidence"] == {"kind": "decision_attached_quote", "entry": "M-term-end"} and
           guide["fragment"]["term_calendar"]["facts"][2]["evidence"] == HIST_TERM,
           "the row shows the attached quote and names its kind: %s" % p)
    _base, _root, request = _guide_world("ov39")
    expect(not igp_plan.validate_record(_overlay_guide(request, guide["fragment"]), resolved=False),
           "the Program plan checker refuses OV39's guide")
    ap = derive(rec, "assessment_program", overrides=overrides)
    expect(ap["status"] == "derived" and ap["fragment"] == derive(record(R3_BASE.split("/")[-1]),
                                                                  "assessment_program")["fragment"] and
           ap["provenance"]["syllabus_declarations.calendar.term_end"]["evidence"] ==
           [{"kind": "decision_attached_quote", "entry": "M-term-end"}],
           "OV39: the program cites the same passage, now as the decision's attached quote: %s" % pairs(ap))
    rec, overrides = case("OV40")
    fresh = "Two make-up meetings extend the term, so classes end 2099-12-11."
    result = derive(rec, "assessment_program", overrides=overrides, choices=AP_CHOICES)
    cal = (result["fragment"] or {}).get("syllabus_declarations", {}).get("calendar") or {}
    expect(result["status"] == "derived" and cal["term_end"] == "2099-12-11" and len(cal["weeks"]) == 16 and
           cal["term_evidence"] == ["Classes begin 2099-08-24.", fresh],
           "OV40: the changed term end cites its fresh passage, never the departed date's: %s %s"
           % (pairs(result), cal.get("term_evidence")))
    p = result["provenance"]["syllabus_declarations.calendar.term_end"]
    expect(p["governing"] == ["M-end-changed"] and p["support"] == [] and "F-term-end" in p["origins"] and
           p["evidence"] == [{"kind": "decision_attached_quote", "entry": "M-end-changed"}],
           "the departed fact stays a privacy dependency and is no evidence: %s" % p)
    _ap_receiving("ov40", result["fragment"], overrides["syllabus"])
    rec, overrides = case("OV41")
    result = derive(rec, "assessment_program", overrides=overrides, choices=AP_CHOICES)
    prov = result["provenance"]
    expect(result["status"] == "derived" and result["fragment"] == base["fragment"] and
           prov["syllabus_declarations.calendar.term_start"]["evidence"] ==
           [{"kind": "fact_quote", "entry": "F-term-start"},
            {"kind": "decision_attached_quote", "entry": "M-confirm-start"}] and
           prov["syllabus_declarations.calendar.term_start"]["support"] == ["F-term-start"] and
           prov["syllabus_declarations.calendar.term_evidence"]["evidence"] ==
           [{"kind": "fact_quote", "entry": "F-term-start"}, {"kind": "fact_quote", "entry": "F-term-end"}],
           "OV41: confirmations with eligible quotes still cite their matching facts first: %s"
           % {k: v for k, v in prov.items() if "term_" in k})


def oi54():
    reasons = {"OV42": "names no complete date equal to 2099-12-11",
               "OV43": "marks it as start, not the term end",
               "OV44": "M-ap-calendar-end attaches no quote",
               "OV45": "names no complete date equal to 2099-12-11",
               "OV46": "calls 2099-12-11 a Thursday"}
    for cid, phrase in reasons.items():
        rec, overrides = case(cid)
        expect(not coi.validate_record(rec, ROOT, overrides=overrides), "%s: the human decision stays valid" % cid)
        ap = derive(rec, "assessment_program", overrides=overrides)
        expect(pairs(ap) == [("AP_CALENDAR_EVIDENCE_MISSING", "term_end")] and phrase in ap["blockers"][0]["detail"],
               "%s: the program blocks and says why the attached quote is not evidence: %s" % (cid, ap["blockers"]))
    for label, rec, overrides, where, phrase in (
            # D6 (2026-12-12) changed expectation: the day range now names its endpoint May 7, under the cue "run",
            # a start cue, so r2 stays blocked for that stated reason
            ("hist-3190.r2, a day range", record("hist-3190.r2.yml"), None, "term_end",
             "the nearest cue before 2027-05-07 marks it as start, not the term end"),
            ("OV17, a dated sitting", case("OV17")[0], case("OV17")[1], "M-no-class-sitting",
             "carries no no-class cue"),
            ("OV15, the departed date's stale passage", case("OV15")[0], case("OV15")[1], "term_end",
             "names no complete date equal to 2027-05-07")):
        ap = derive(rec, "assessment_program", overrides=overrides)
        expect(pairs(ap) == [("AP_CALENDAR_EVIDENCE_MISSING", where)] and phrase in ap["blockers"][0]["detail"],
               "%s stays blocked and names its reason: %s" % (label, ap["blockers"]))
    rec, overrides = case("OV47")
    hits = _private_hits(derive(rec, "instructor_guide_program", overrides=overrides, choices=GUIDE_CHOICES))
    expect({"course.term", "sources.official_syllabus.identity"} <= set(hits) and
           all("M-term-quoted" in d for d in hits.values()),
           "OV47: a private decision's eligible quote cannot put its term on the guide: %s" % hits)
    rec, overrides = case("OV48")
    expect(not coi.validate_record(rec, ROOT, overrides=overrides), "OV48 is valid (separate passages)")
    hits = _private_hits(derive(rec, "instructor_guide_program", overrides=overrides, choices=GUIDE_CHOICES))
    expect({"course.term", "sources.official_syllabus.identity"} <= set(hits) and
           all("F-term" in d for d in hits.values()),
           "OV48: a usable public quote does not discard the private matching fact F-term: %s" % hits)
    rec, overrides = case("OV49")
    guide = derive(rec, "instructor_guide_program", overrides=overrides, choices=GUIDE_CHOICES)
    ident = guide["provenance"]["sources.official_syllabus.identity"] if guide["status"] == "derived" else {}
    expect(guide["status"] == "derived" and ident["support"] == ["F-label", "F-term", "F-title"] and
           ident["evidence"] == [{"kind": "fact_quote", "entry": "F-label"}, {"kind": "fact_quote", "entry": "F-title"},
                                 {"kind": "fact_quote", "entry": "F-term"},
                                 {"kind": "decision_attached_quote", "entry": "M-term-quoted"}] and
           ident["shown_evidence"] == {"kind": "fact_quote", "entry": "F-label"},
           "OV49: both pieces of term evidence are named by kind, facts first: %s" % (ident or pairs(guide)))
    probe = coi.apply_mutations(record("stat-20100-igp.r1.yml"), [
        {"op": "append", "section": "decisions", "entry": {
            "decision_id": "M-contact-quoted", "field": "offering.contact_pattern",
            "value": "three meeting hours per week", "quotes": ["Credits: 3 (three meeting hours per week)"],
            "statement": "Set the contact pattern.", "words": "Plan three meeting hours per week.",
            "decided_by": "Casey Human Owner", "decided_on": "2099-08-01", "status": "passed_by_human",
            "classification": "public_eligible"}}])
    ctx = coi.analyze(probe, ROOT)
    refused = ctx["attached_quote_refusals"].get("M-contact-quoted") or []
    expect(not ctx["findings"] and ctx["corroborating"]["M-contact-quoted"] == [] and len(refused) == 1 and
           "evidences only a typed value" in refused[0][1],
           "an attached quote of an untyped decision stays context, never evidence: %s" % refused)
    indexes = {}
    for name, d, rec, overrides, result in all_derivations():
        if result["status"] != "derived":
            continue
        if name not in indexes:
            indexes[name] = coi.analyze(rec, ROOT, overrides=overrides)["index"]
        ctx_index = indexes[name]
        for path, p in result["provenance"].items():
            expect(all(ctx_index[s][0] == "fact" for s in p["support"]),
                   "%s %s %s: support names a non-fact %s" % (name, d, path, p["support"]))
            for item in p.get("evidence") or []:
                cls = ctx_index[item["entry"]][0]
                expect(item["kind"] in coi.EVIDENCE_KINDS and
                       item["kind"] == ("fact_quote" if cls == "fact" else "decision_attached_quote") and
                       (cls == "fact" or item["entry"] in p["governing"]),
                       "%s %s %s: evidence %s misnames its kind or cites a decision that does not govern"
                       % (name, d, path, item))


def oi55():
    """C4 recorded honestly: every derived result whose values rest on an attached quote says so by kind, and a
    decision-attached quote never appears as a supporting fact anywhere in the committed set."""
    kinds = {}
    for name, d, rec, overrides, result in all_derivations():
        for p in (result.get("provenance") or {}).values():
            for item in p.get("evidence") or []:
                kinds.setdefault(item["kind"], set()).add(name)
    expect(set(kinds) == set(coi.EVIDENCE_KINDS), "both evidence kinds occur in the committed set: %s" % sorted(kinds))
    expect({"OV21", "OV37", "OV38", "OV39", "OV40", "OV41", "OV49"} <= kinds["decision_attached_quote"],
           "the C4 positives rest on decision-attached quotes: %s" % sorted(kinds["decision_attached_quote"]))
    NOTES["c4_attached_quote_evidence"] = sorted(kinds["decision_attached_quote"])


def oi56():
    """Grammar 0.2.0: the contract states the module's second-edition tables (CURR-SYLLABUS-TO-PLAN-V01-001). Since the
    route's owner activation (CURR-SYLLABUS-TO-PLAN-INTEGRATION-ACTIVATION-V01-001, 2026-09-27) the contract and check
    are active at 0.2.0, and the owner activation their route gate names stands in the committed repository, validates
    against the committed proposal, records Matt Hester's decision, and is what the gate's own read returns; no
    synthetic evaluation authority stands there. The two records read for that are registered to this proof."""
    with open(CONTRACT, encoding="utf-8") as fh:
        contract = yaml.safe_load(fh)
    with open(CHECK_RECORD, encoding="utf-8") as fh:
        check = yaml.safe_load(fh)
    # 0.3.0 since CURR-STUDIO-SYLLABUS-START-V01-001: the contract and check record move to the third edition's version,
    # and the module holds three editions; the second edition's constant still names 0.2.0 (the route's records).
    # 0.4.0 since CURR-STUDIO-THREE-STEPS-V01-001 (T1): the conversion block's one optional entry, the PDF stand-ins
    # (OI59); the editions are unchanged.
    expect(str(contract.get("version")) == "0.4.0" and str(check.get("version")) == "0.4.0",
           "the contract and check record are not at 0.4.0")
    states = [(r.get("lifecycle"), r.get("status")) for r in (contract, check)]
    expect(states == [("active", "active")] * 2, "the contract and check record are not active: %r" % states)
    expect(contract["grammar"]["grammar_version"] == coi.THIRD_EDITION and coi.GRAMMAR_VERSIONS == (
        coi.FIRST_EDITION, coi.GRAMMAR_VERSION, coi.THIRD_EDITION) and coi.GRAMMAR_VERSION == "0.2.0",
        "the grammar editions differ between contract and module")
    expect(list(contract["second_edition_fields"]) == list(coi.SECOND_EDITION_FIELDS),
           "the second-edition fields differ between contract and module")
    gate = contract["route_gate"]
    expect(gate["proposal"] == coi.ROUTE_PROPOSAL_PATH and gate["schema"] == coi.ROUTE_AUTHORITY_SCHEMA
           and gate["owner_activation"] == coi.ROUTE_AUTHORITY_PATHS["ordinary_activation"]
           and gate["synthetic_evaluation"] == coi.ROUTE_AUTHORITY_PATHS["synthetic_evaluation"]
           and gate["synthetic_source"] == coi.ROUTE_SYNTHETIC_SOURCE, "the route gate's paths differ")
    request = contract["plan_request"]
    expect(request["schema"] == coi.PLAN_REQUEST_SCHEMA
           and list(request["blocker_codes"]) == list(coi.PLAN_REQUEST_BLOCKER_CODES)
           and set(request["shares_blocker_codes"]) <= set(coi.BLOCKER_CODES), "the plan request's codes differ")
    for name, record in coi_check.positive_records():
        expect(record.get("grammar_version") == coi.FIRST_EDITION, "%s left the first edition" % name)
    # the actual owner activation the gate names (read here since 2026-09-27)
    owner_rel = gate["owner_activation"]
    owner_path = os.path.join(ROOT, *owner_rel.split("/"))
    expect(os.path.isfile(owner_path), "no owner activation of the route stands at %s" % owner_rel)
    with open(owner_path, "rb") as fh:
        raw = fh.read()
    expect(b"\r" not in raw, "the owner activation carries a carriage return, and plans bind its raw digest")
    owner = yaml.safe_load(raw.decode("utf-8"))
    problems = coi.validate_route_authority(owner, root=ROOT, expected_kind="ordinary_activation")
    expect(not problems, "the committed owner activation does not validate: %s" % problems[:3])
    decided = {k: str(owner.get(k)) for k in ("authority_kind", "status", "decision_maker", "decision_source",
                                               "activated_on")}
    expect(decided == {"authority_kind": "ordinary_activation", "status": "ratified", "decision_maker": "Matt Hester",
                       "decision_source": "explicit_decision_in_session", "activated_on": "2026-09-27"},
           "the owner activation does not record Matt Hester's in-session decision of 2026-09-27: %r" % decided)
    read = coi.route_authority({"scope": coi.ORDINARY_SCOPE}, ROOT)
    expect(read == {"kind": "ordinary_activation", "record": owner_rel, "sha256": coi.file_digest(owner_path)},
           "the gate's own read returns %r, not the committed owner activation" % read)
    expect(not os.path.exists(os.path.join(ROOT, *gate["synthetic_evaluation"].split("/"))),
           "a synthetic evaluation authority stands in the committed repository")
    import validate_v3_suite as suite
    for rel in (owner_rel, gate["proposal"]):
        keys = {k for surface, ks, _w in suite.GOVERNANCE_OBLIGATIONS
                if rel == surface.rstrip("/") or rel.startswith(surface.rstrip("/") + "/") for k in ks}
        expect(PROOF_KEY in keys, "%s is read by OI56 and does not oblige this proof in the suite" % rel)
    NOTES["route_owner_activation"] = {"record": owner_rel, "sha256": read["sha256"][:12],
                                       "activated_on": decided["activated_on"]}


THIRD_ROOT = "examples/course_offering_interpretation_fixtures/third_edition"


def oi57():
    """Grammar 0.3.0 (CURR-STUDIO-SYLLABUS-START-V01-001): the contract states the third edition's tables as the module
    holds them; its committed records validate, declare 0.3.0 in the ordinary scope and bind a converted text by a
    conversion block whose original and output stand; and the earlier editions' records keep their own."""
    with open(CONTRACT, encoding="utf-8") as fh:
        contract = yaml.safe_load(fh)
    third = contract["third_edition"]
    pairs = ((third["top_level_required"], coi.TOP_REQUIRED_THIRD), (third["top_level_optional"], coi.TOP_OPTIONAL_THIRD),
             (third["conversion"]["keys"], coi.CONVERSION_KEYS), (third["conversion"]["formats"], coi.CONVERSION_FORMATS),
             (third["dispositions"]["keys"], coi.DECISION_KEYS_THIRD),
             (third["dispositions"]["values"], coi.PROPOSAL_DISPOSITIONS), (third["reading"]["keys"], coi.READING_KEYS),
             (third["third_edition_finding_codes"], coi.FINDING_CODES[-13:]))
    for stated, held in pairs:
        expect(list(stated) == list(held), "the third edition's table %s differs from the module's %s" % (stated, held))
    expect("PROPOSAL_UNDISPOSED" in coi.PLAN_REQUEST_BLOCKER_CODES, "the plan request has no PROPOSAL_UNDISPOSED")
    records = coi_check.third_edition_records()
    expect(len(records) == 3, "expected three committed third-edition records, found %d" % len(records))
    for name, rec in records:
        expect(not coi.validate_record(rec, ROOT), "%s does not validate: %s" % (name, coi.validate_record(rec, ROOT)[:3]))
        conversion = rec["sources"]["syllabus"]["conversion"]
        expect(rec["grammar_version"] == coi.THIRD_EDITION and rec["scope"] == coi.ORDINARY_SCOPE,
               "%s is not an ordinary 0.3.0 record" % name)
        original = os.path.join(ROOT, *conversion["original"]["path"].split("/"))
        bound = os.path.join(ROOT, *rec["sources"]["syllabus"]["path"].split("/"))
        expect(coi.file_digest(original) == conversion["original"]["sha256"]
               and coi.file_digest(bound) == conversion["output"]["sha256"] == rec["sources"]["syllabus"]["sha256"],
               "%s: the original's copy or the converted text is not at its recorded digest" % name)
    formats = sorted(rec["sources"]["syllabus"]["conversion"]["original"]["format"] for _n, rec in records)
    expect(formats == ["docx", "docx", "pdf"], "the third-edition records do not cover a Word and a PDF original")
    for name, rec in coi_check.positive_records():
        expect(rec.get("grammar_version") == coi.FIRST_EDITION, "%s left the first edition" % name)
    for name, rec in coi_check.route_records():
        expect(rec.get("grammar_version") == coi.GRAMMAR_VERSION, "%s left the second edition" % name)
    NOTES["third_edition_records"] = [name for name, _rec in records]


def oi58():
    """Grammar 0.3.0: a proposal is not a value, so revision 1 resolves nothing from its two proposals and the complete
    derivation blocks on each (PROPOSAL_UNDISPOSED) and on the fields they would settle; revision 2's dispositions let
    the same reading derive one complete plan request, with the chosen configuration a proposal named; and the partial
    Course Draft fragment of revision 1 reads no proposal either."""
    choices = coi.load_record(os.path.join(ROOT, *(THIRD_ROOT + "/run_choices/syn-4301.yml").split("/")))
    choices["target_root"] = os.path.join(work("oi58"), "out", "draft").replace("\\", "/")
    first = coi.derive_course_draft_plan(THIRD_ROOT + "/records/syn-4301.r1.yml", input_root=ROOT, run_choices=choices)
    blocked = sorted((b["code"], b["where"]) for b in first["blockers"])
    expect(first["status"] == "blocked" and ("PROPOSAL_UNDISPOSED", "P-001") in blocked
           and ("PROPOSAL_UNDISPOSED", "P-002") in blocked
           and ("MISSING_REQUIRED_FIELD", "offering.credit_hours") in blocked,
           "revision 1's proposals did not block the complete derivation as undisposed: %s" % blocked)
    second = coi.derive_course_draft_plan(THIRD_ROOT + "/records/syn-4301.r2.yml", input_root=ROOT, run_choices=choices)
    expect(second["status"] == "derived" and second["request"]["course"]["credits"] == 3
           and second["configuration"]["path"] == coi.load_record(os.path.join(
               ROOT, *(THIRD_ROOT + "/records/syn-4301.r2.yml").split("/")))["decisions"][1]["value"]["configuration"]
           and second["grammar_version"] == coi.THIRD_EDITION,
           "revision 2's dispositions did not derive: %s" % [(b["code"], b["where"]) for b in second["blockers"]][:4])
    fragment = derive(coi.load_record(os.path.join(ROOT, *(THIRD_ROOT + "/records/syn-4301.r1.yml").split("/"))),
                      "course_draft")
    expect(("MISSING_REQUIRED_FIELD", "offering.credit_hours") in pairs(fragment),
           "a proposal resolved a value in the partial derivation: %s" % pairs(fragment))
    NOTES["third_edition_derivation"] = {"r1_blockers": len(first["blockers"]), "r2": second["status"]}


STAND_INS_COUNTS = {"u0088_read_as_u2022": 5, "u200b_removed": 2}


def oi59():
    """Contract 0.4.0 (CURR-STUDIO-THREE-STEPS-V01-001, T1): the contract states the third edition's conversion block's
    one optional entry, pdf_stand_ins, as the module holds it; the committed record of the PDF stand-ins validates,
    declares 0.3.0 in the ordinary scope, and binds its PDF original and its converted text at their recorded digests,
    with both counts, the text holding U+2022 and neither U+0088 nor U+200B; and no earlier record of any edition
    carries an entry, each still validating in its own edition. The OS cases prove the entry valid, absent and
    malformed, on a Word original, and an earlier edition unchanged."""
    with open(CONTRACT, encoding="utf-8") as fh:
        contract = yaml.safe_load(fh)
    conversion = contract["third_edition"]["conversion"]
    expect(list(conversion["keys"]) == list(coi.CONVERSION_KEYS), "the conversion block's four keys moved")
    expect(list(conversion.get("optional_keys") or []) == list(coi.CONVERSION_OPTIONAL_KEYS) == ["pdf_stand_ins"],
           "the contract's optional conversion keys %r are not the module's %r"
           % (conversion.get("optional_keys"), coi.CONVERSION_OPTIONAL_KEYS))
    expect(list((conversion.get("pdf_stand_ins") or {}).get("keys") or []) == list(coi.PDF_STAND_INS_KEYS),
           "the stand-ins entry's keys differ between the contract and the module")
    records = coi_check.stand_ins_records()
    expect(len(records) == 1, "expected one committed record of the PDF stand-ins, found %d" % len(records))
    for name, rec in records:
        expect(not coi.validate_record(rec, ROOT), "%s does not validate: %s" % (name, coi.validate_record(rec, ROOT)[:3]))
        conv = rec["sources"]["syllabus"]["conversion"]
        expect(rec["grammar_version"] == coi.THIRD_EDITION and rec["scope"] == coi.ORDINARY_SCOPE,
               "%s is not an ordinary 0.3.0 record" % name)
        expect(conv["original"]["format"] == "pdf" and conv.get("pdf_stand_ins") == STAND_INS_COUNTS,
               "%s is not a PDF conversion carrying five bullets and two zero width spaces: %r" % (name, conv))
        original = os.path.join(ROOT, *conv["original"]["path"].split("/"))
        bound = os.path.join(ROOT, *rec["sources"]["syllabus"]["path"].split("/"))
        expect(coi.file_digest(original) == conv["original"]["sha256"]
               and coi.file_digest(bound) == conv["output"]["sha256"] == rec["sources"]["syllabus"]["sha256"],
               "%s: the original's copy or the converted text is not at its recorded digest" % name)
        with open(bound, "rb") as fh:
            text = fh.read().decode("utf-8")
        expect(text.count(chr(0x2022)) == STAND_INS_COUNTS["u0088_read_as_u2022"]
               and chr(0x0088) not in text and chr(0x200B) not in text,
               "%s: the bound text is not the text after the stand-ins" % name)
    earlier = (list(coi_check.positive_records()) + list(coi_check.route_records())
               + list(coi_check.third_edition_records()))
    for name, rec in earlier:
        conv = ((rec.get("sources") or {}).get("syllabus") or {}).get("conversion") or {}
        expect("pdf_stand_ins" not in conv, "%s carries a stand-ins entry" % name)
        expect(not coi.validate_record(rec, ROOT), "%s no longer validates in its own edition" % name)
    NOTES["pdf_stand_ins_records"] = [name for name, _rec in records]


def _d6_scenario(base, patches, mutations):
    """A scenario in the committed cases' own form (source patches, then mutations, the patched syllabus rebound by
    digest), materialized by the case checker's own materialize_case; it is not a committed case."""
    rec, overrides, problems = coi_check.materialize_case({
        "schema_type": coi.CASE_SCHEMA, "case_id": "OI60", "title": "D6 scenario", "base": base, "expect_codes": [],
        "source_patches": {"syllabus": patches}, "mutations": mutations})
    expect(not problems, "the D6 scenario does not materialize: %s" % problems)
    return rec, overrides


def oi60():
    """D6 (CURR-HARNESS-V1-AUDIT-FIX-001, 2026-12-12) in whole records: abbreviated months are admitted by the record
    and never cited by the Assessment Program, whose own date rule names a month only in full (it blocks by name
    instead); a day range's endpoints reach the program calendar and its receiving checks admit them; decimal weights,
    a headed three-column table and a parenthetical give a resolved grading scheme."""
    def evidence(target, quotes):
        return {"op": "set", "target": target, "key": "evidence", "value": list(quotes)}

    # (1) HIST 3190 r3 with both term boundaries abbreviated: valid; the Course Draft takes the dates; the program blocks
    term = "Classes begin Monday, January 11, 2027, and end Friday, April 30, 2027."
    for abbreviated, blocked in (("Classes begin Monday, Jan. 11, 2027, and end Friday, Apr 30, 2027.",
                                  ["term_start", "term_end"]),
                                 ("Classes begin Monday, Jan. 11, 2027, and end Friday, April 30, 2027.",
                                  ["term_start"])):
        rec, overrides = _d6_scenario("records/hist-3190.r3.yml", [{"find": term, "replace": abbreviated}],
                                      [evidence("F-term-start", [abbreviated]), evidence("F-term-end", [abbreviated])])
        findings = coi.validate_record(rec, ROOT, overrides=overrides)
        expect(not findings, "%r: the record admits abbreviated months: %s" % (abbreviated, findings[:3]))
        ap = derive(rec, "assessment_program", overrides=overrides)
        expect(pairs(ap) == [("AP_CALENDAR_EVIDENCE_MISSING", w) for w in blocked] and
               all("writes its month abbreviated" in b["detail"] for b in ap["blockers"]),
               "%r: the program cites no abbreviated passage and says why: %s" % (abbreviated, ap["blockers"]))
        course = derive(rec, "course_draft", overrides=overrides)
        expect(course["status"] == "derived" and course["fragment"]["syllabus_facts"]["calendar"] ==
               {"start_date": "2027-01-11", "end_date": "2027-04-30"},
               "%r: the Course Draft takes the abbreviated dates: %s" % (abbreviated, pairs(course)))

    # (2) SYN 201 with an abbreviated no-class date: valid; the program blocks on that date alone, by name
    rec, overrides = _d6_scenario("records/syn-201-ap.r1.yml",
                                  [{"find": "There is no class on 2099-09-07.",
                                    "replace": "There is no class on Sept. 7, 2099."}],
                                  [evidence("F-no-class-1", ["There is no class on Sept. 7, 2099."])])
    expect(not coi.validate_record(rec, ROOT, overrides=overrides), "an abbreviated no-class date is admitted")
    ap = derive(rec, "assessment_program", overrides=overrides, choices=AP_CHOICES)
    expect(pairs(ap) == [("AP_CALENDAR_EVIDENCE_MISSING", "F-no-class-1")] and
           "writes its month abbreviated" in ap["blockers"][0]["detail"],
           "the program cites no abbreviated no-class passage and says why: %s" % ap["blockers"])

    # (3) SYN 201 with a full month name and a day range: the endpoints reach the program calendar; receivers admit them
    base = derive(record("syn-201-ap.r1.yml"), "assessment_program", choices=AP_CHOICES)
    span = "There is no class November 26–27, 2099."
    rec, overrides = _d6_scenario("records/syn-201-ap.r1.yml",
                                  [{"find": "There is no class on 2099-09-07.",
                                    "replace": "There is no class on September 7, 2099."},
                                   {"find": "There is no class on 2099-11-26.", "replace": span}],
                                  [evidence("F-no-class-1", ["There is no class on September 7, 2099."]),
                                   evidence("F-no-class-2", [span]), evidence("F-no-class-3", [span])])
    expect(not coi.validate_record(rec, ROOT, overrides=overrides), "a day range's two endpoints are admitted")
    result = derive(rec, "assessment_program", overrides=overrides, choices=AP_CHOICES)
    expect(result["status"] == "derived", "the range endpoints derive the program calendar: %s" % result["blockers"])
    got = [(n["date"], n["evidence"]) for n in result["fragment"]["syllabus_declarations"]["calendar"]["no_class_dates"]]
    want = [(n["date"], e) for n, e in zip(base["fragment"]["syllabus_declarations"]["calendar"]["no_class_dates"],
                                           ("There is no class on September 7, 2099.", span, span))]
    expect(got == want, "the program cites the full-name passage and the range for both endpoints: %s" % got)
    _ap_receiving("oi60-range", result["fragment"], overrides["syllabus"])
    interior = coi.apply_mutations(rec, [{"op": "set", "target": "F-no-class-3", "key": "value", "value": "2099-11-28"}])
    expect("TYPED_VALUE_NOT_CORROBORATED" in {f["code"] for f in coi.validate_record(interior, ROOT,
                                                                                     overrides=overrides)},
           "a date the range does not end on is not corroborated")

    # (4) MATH 101: decimal weights in the prose and in a HEADED three-column table, with a parenthetical
    prose = "Quizzes (lowest two dropped) count for 12.5%. Homework counts for 87.5%."
    table = "| Component | Count | Weight | |---|---|---| | Quizzes | 10 | 12.5% | | Homework | 12 | 87.5% |"
    patches = [{"find": "Quizzes count for 20%. Homework counts for 80%.", "replace": prose},
               {"find": "| Component | Weight |\n|---|---|", "replace": "| Component | Count | Weight |\n|---|---|---|"},
               {"find": "| Quizzes | 20% |", "replace": "| Quizzes | 10 | 12.5% |"},
               {"find": "| Homework | 80% |", "replace": "| Homework | 12 | 87.5% |"}]
    mutations = [evidence("C-quizzes", [prose]), evidence("C-homework", [prose]),
                 {"op": "set", "target": "W-quizzes", "key": "value", "value": 12.5}, evidence("W-quizzes", [prose, table]),
                 {"op": "set", "target": "W-homework", "key": "value", "value": 87.5},
                 evidence("W-homework", [prose, table])]
    rec, overrides = _d6_scenario("records/math-101.r1.yml", patches, mutations)
    findings = coi.validate_record(rec, ROOT, overrides=overrides)
    expect(not findings, "decimal weights in a headed table and a parenthetical are admitted: %s" % findings[:3])
    s = scheme(rec, overrides)
    expect(s["status"] == "resolved" and s["total"] == 100 and
           [(r["component"], r["weight"]) for r in s["components"]] == [("C-quizzes", 12.5), ("C-homework", 87.5)],
           "the decimal weights sum exactly to 100: %s" % s)
    swapped = coi.apply_mutations(rec, [{"op": "set", "target": "W-quizzes", "key": "value", "value": 87.5},
                                        {"op": "set", "target": "W-homework", "key": "value", "value": 12.5}])
    expect({"TYPED_VALUE_NOT_CORROBORATED"} <= {f["code"] for f in coi.validate_record(swapped, ROOT,
                                                                                     overrides=overrides)},
           "the swapped decimal weights are refused in both passages")
    three = coi.apply_mutations(rec, [{"op": "set", "target": "W-quizzes", "key": "value", "value": 12.555}])
    expect("VALUE_TYPE" in {f["code"] for f in coi.validate_record(three, ROOT, overrides=overrides)},
           "a weight with three decimal places is not a weight value")


def oi33():
    with open(CONTRACT, encoding="utf-8") as fh:
        contract = yaml.safe_load(fh)
    expect(contract.get("lifecycle") == "active" and contract.get("status") == "active", "contract lifecycle")
    fields = contract["named_fields"]
    expect(sorted(fields) == sorted(coi.FIELDS), "the contract's named fields differ from the module's")
    for name, spec in coi.FIELDS.items():
        c = fields[name]
        expect(c["type"] == spec["type"] and list(c["classes"]) == list(spec["classes"])
               and bool(c.get("multi", False)) == spec["multi"] and (c.get("about") or None) ==
               (list(spec["about"]) if spec["about"] else None) and c.get("inherent") == spec["inherent"],
               "field %s differs between contract and module" % name)
    expect(sorted(contract["pseudo_fields"]) == sorted(coi.PSEUDO_FIELDS), "pseudo fields differ")
    for d, spec in coi.REQUIREMENTS.items():
        c = contract["destinations"][d]
        expect(list(c["required"]) == list(spec["required"]) and list(c["optional"]) == list(spec["optional"])
               and c["ceiling"] == spec["ceiling"] and list(c["output_fields"]) == list(coi.OUTPUT_FIELDS[d]),
               "destination %s differs between contract and module" % d)
    expect(list(contract["finding_codes"]) == list(coi.FINDING_CODES), "finding codes differ")
    expect(list(contract["blocker_codes"]) == list(coi.BLOCKER_CODES), "blocker codes differ")
    expect(list(contract["classifications"]) == list(coi.CLASSIFICATIONS), "classifications differ")
    expect(list(contract["permitted_conversions"]) == list(coi.CONVERSIONS), "conversions differ")
    expect(list(contract["defaultable_fields"]) == list(coi.DEFAULTABLE_FIELDS), "defaultable fields differ")
    expect(list(contract["identity"]["statuses"]) == list(coi.LABEL_OFFERING_STATUSES), "identity statuses differ")
    expect(list(contract["identity"]["settled_by"]) == list(coi.LABEL_SETTLED_BY), "identity settled_by values differ")
    expect(list(contract["evidence_kinds"]) == list(coi.EVIDENCE_KINDS), "evidence kinds differ")
    expect(contract.get("checked_by") == "check:course_offering_interpretation", "checked_by")


def oi34():
    with open(os.path.join(ROOT, "registries", "available_foundation.v3.yml"), encoding="utf-8") as fh:
        registry = yaml.safe_load(fh)
    contracts = {e["id"]: e for e in registry["contracts"]}
    checks = {e["id"]: e for e in registry["checks"]}
    expect(contracts.get("contract:course_offering_interpretation", {}).get("canonical_path") ==
           "contracts/shared/course_offering_interpretation.yml", "the registry does not index the contract")
    entry = checks.get("check:course_offering_interpretation", {})
    expect(entry.get("canonical_path") == "checks/shared/course_offering_interpretation.yml" and
           entry.get("executable") == "scripts/check_course_offering_interpretation.py", "check registry entry %s" % entry)
    with open(CHECK_RECORD, encoding="utf-8") as fh:
        check = yaml.safe_load(fh)
    expect(check.get("id") == "check:course_offering_interpretation" and
           check.get("executable") == "scripts/check_course_offering_interpretation.py" and
           check.get("contract") == "contract:course_offering_interpretation" and check.get("lifecycle") == "active",
           "the check record does not bind its executable and contract")
    import validate_v3_suite as suite
    validators = {k: s for k, s, _w in suite.VALIDATORS}
    self_tests = {k: s for k, s, _w in suite.CHECK_SELF_TESTS}
    expect(validators.get("course_offering_interpretation") == "validate_v3_course_offering_interpretation.py",
           "the suite does not run this validator")
    expect(self_tests.get("course_offering_interpretation_check") == "check_course_offering_interpretation.py",
           "the suite does not run the checker self-test")
    roster = set(validators) | set(self_tests) | {k for k, _s, _w in suite.INTEGRITY}
    surfaces = {s: keys for s, keys, _w in suite.GOVERNANCE_OBLIGATIONS}
    for surface in ("scripts/_course_offering_interpretation.py", "scripts/check_course_offering_interpretation.py",
                    "scripts/validate_v3_course_offering_interpretation.py",
                    "examples/course_offering_interpretation_fixtures/"):
        expect(surface in surfaces and "course_offering_interpretation" in surfaces[surface],
               "%s obliges this validator" % surface)
        expect(all(k in roster for k in surfaces[surface]), "%s obliges an unrostered key" % surface)
    for rel in PINNED_INPUTS:
        path = "examples/course_offering_interpretation_fixtures/" + rel
        out = subprocess.run(["git", "check-attr", "text", "eol", "--", path], cwd=ROOT, capture_output=True,
                             text=True).stdout
        expect("text: set" in out and "eol: lf" in out, "%s is not pinned text eol=lf: %s" % (path, out.strip()))
        with open(os.path.join(FIXTURES, *rel.split("/")), "rb") as fh:
            expect(b"\r" not in fh.read(), "%s carries a carriage return" % path)
    for rel, digest in PREDECESSOR_INPUT_DIGESTS.items():
        expect(coi.file_digest(os.path.join(FIXTURES, *rel.split("/"))) == digest,
               "%s is not byte-identical to the predecessor's input" % rel)


def oi35():
    missing = sorted(set(coi.BLOCKER_CODES) - SEEN_BLOCKERS)
    expect(not missing, "blocker codes no case exercised: %s" % missing)


def _git_status():
    return subprocess.run(["git", "status", "--porcelain"], cwd=ROOT, capture_output=True, text=True).stdout


def main():
    before_tree = rt.tree_digest(ROOT)
    before_status = _git_status()
    print("=== validate_v3_course_offering_interpretation (synthetic; evidence, not certification) ===")
    _cases.positive("OI01", "committed positive records validate; identities unique; every entry kind", oi01)
    for _source, c in coi_check.load_cases():
        _cases.positive(c["case_id"], str(c.get("title")), battery_case(c))
    _cases.positive("OI02", "every declared finding code is exercised by a committed case or a named case", oi02)
    _cases.positive("OI03", "validator-level refusals: not a record, undecodable syllabus bytes", oi03)
    _cases.positive("OI04", "quote occurrence matches both kernels' rule: whitespace collapsed, case kept", oi04)
    _cases.positive("OI05", "no normalizer or digest of its own; the reused primitives are the originals", oi05)
    _cases.positive("OI06", "typed values: positive, wrong value, and wrong association per field type", oi06)
    _cases.positive("OI07", "bounded precedence: decision over fact by name, defaults displaced visibly", oi07)
    _cases.positive("OI08", "Course Draft: plan.clean.yml fields reproduced; resolver digest agreement", oi08)
    _cases.positive("OI09", "Assessment Program: full-term calendar reproduced; plan checker and quotes pass", oi09)
    _cases.positive("OI10", "Instructor Guide Program: request reproduced; resolved digest agreement", oi10)
    _cases.positive("OI11", "a partial fragment is never a plan and never claims authority", oi11)
    _cases.positive("OI12", "HIST 3190: one section-free label in three outputs; offering only in the guide", oi12)
    _cases.positive("OI13", "a legitimate hyphenated label, coherent in three outputs, admitted by receivers", oi13)
    _cases.positive("OI14", "a spelling decision governs the Course Draft id but is not the syllabus's words", oi14)
    _cases.positive("OI15", "the Week 6 shape refuses before derivation; the existing rule is keys only", oi15)
    _cases.positive("OI16", "direct: a private fact never reaches a Course Draft or guide fragment", oi16)
    _cases.positive("OI17", "indirect: a paraphrase of private weights is refused at the guide", oi17)
    _cases.positive("OI18", "transformed: an approved decision on private material stays private", oi18)
    _cases.positive("OI19", "public values sharing a number or words with private facts derive; no scan decides", oi19)
    _cases.positive("OI20", "Assessment Program mappings stay in the approved metadata scope", oi20)
    _cases.positive("OI21", "an emitted passage overlapping private text refuses (defense in depth)", oi21)
    _cases.positive("OI22", "every emitted field is allowlisted and carries private provenance", oi22)
    _cases.positive("OI23", "the sparse outline: each question blocks only the workflows needing it", oi23)
    _cases.positive("OI24", "missing credit hours block the Course Draft alone", oi24)
    _cases.positive("OI25", "an omitted optional instructor stays omitted; a supplied one is carried", oi25)
    _cases.positive("OI26", "an unknown schedule blocks the guide alone", oi26)
    _cases.positive("OI27", "outcomes proposed from topics are proposals, never syllabus facts", oi27)
    _cases.positive("OI28", "the Course Draft completes while other workflows' questions stay open", oi28)
    _cases.positive("OI29", "open gaps and questions are carried as each workflow's own blockers", oi29)
    _cases.positive("OI30", "the remaining named blockers", oi30)
    _cases.positive("OI31", "repeated derivation is byte-identical and pins the record identity", oi31)
    _cases.positive("OI32", "revision identities are immutable; a wrong predecessor digest refuses", oi32)
    _cases.positive("OI37", "R1: one resolved weight per component; swaps, repeats, and a missing weight", oi37)
    _cases.positive("OI38", "R1/R3: the MATH 101 fragments pass the three receiving checks", oi38)
    _cases.positive("OI39", "R2: confirmed label, title, term, week count keep the guide derivable", oi39)
    _cases.positive("OI40", "R2: confirmed term boundaries keep the program calendar; receivers pass", oi40)
    _cases.positive("OI41", "R2: confirmed term boundaries keep the guide's term-boundary rows", oi41)
    _cases.positive("OI42", "R2: changed values inherit no evidence; stale attached quotes refused", oi42)
    _cases.positive("OI43", "R2: private support stays private; mismatched support supports nothing", oi43)
    _cases.positive("OI44", "R3: MATH 101 with section 101 in three outputs, disclosed as a coincidence", oi44)
    _cases.positive("OI45", "R3: MATH-101, a hyphenated identifier with a coincident suffix", oi45)
    _cases.positive("OI46", "R3: combination refuses by named components; ambiguity blocks; a decision settles", oi46)
    _cases.positive("OI47", "R3: the existing fixture identities are unchanged", oi47)
    _cases.positive("OI48", "R4: every direct import and binding of this proof is registered", oi48)
    _cases.positive("OI49", "C1: source-support privacy survives intermediate confirmations and readings", oi49)
    _cases.positive("OI50", "C1: every emitted field's origins are its support-aware closure (all call sites)", oi50)
    _cases.positive("OI51", "C2: calendar rows keep governors and full support; private ones refuse by name", oi51)
    _cases.positive("OI52", "C3: combinations from recorded components; section_free only affirmatively", oi52)
    _cases.positive("OI53", "C4: eligible attached quotes evidence decided values; receivers admit them", oi53)
    _cases.positive("OI54", "C4: ineligible, private, or stale attached quotes evidence nothing, by name", oi54)
    _cases.positive("OI55", "C4: evidence kinds recorded; an attached quote is never a supporting fact", oi55)
    _cases.positive("OI56", "0.4.0: the editions and the second edition's tables as the module holds them; the records "
                            "active at 0.4.0 and the route's actual owner activation corroborated", oi56)
    _cases.positive("OI57", "0.3.0: the third edition's tables as the module holds them; its records validate with their "
                            "conversions; earlier records keep their editions", oi57)
    _cases.positive("OI58", "0.3.0: an undisposed proposal blocks the complete derivation; dispositions let it derive; "
                            "no proposal is a value", oi58)
    _cases.positive("OI59", "0.4.0: the conversion block's one optional entry, the PDF stand-ins, as the module holds it; "
                            "its record validates with both counts; no earlier record carries one", oi59)
    _cases.positive("OI60", "D6: abbreviated months admitted, never cited by the program; range endpoints reach "
                            "its calendar and receivers; decimal, headed-table and parenthetical weights", oi60)
    _cases.positive("OI33", "the contract and the module state the same tables", oi33)
    _cases.positive("OI34", "registration, suite obligations, line-ending pins, predecessor inputs", oi34)
    _cases.positive("OI35", "every blocker code was exercised", oi35)
    if "module" in _AP:
        _AP["module"].WORLD.discard()
    if "root" in _WORK:
        rt.force_writable(_WORK["root"])
        scratch.discard(_WORK["root"])
    after_tree = rt.tree_digest(ROOT)
    after_status = _git_status()
    if before_tree == after_tree and before_status == after_status:
        _cases.ok("OI36", "zero writes: the repository tree digest and git status are unchanged")
    else:
        changed = sorted(set(before_tree.items()) ^ set(after_tree.items()))[:6]
        _cases.fail("OI36", "zero writes", "the repository changed: %s; status %r -> %r"
                    % (changed, before_status[:200], after_status[:200]))
    for key, note in sorted(NOTES.items()):
        print("  note %s: %s" % (key, note))
    print("cases: %d" % COUNT[0])
    for e in ERRORS:
        print("  ERROR: %s" % e[:400])
    print("RESULT: %d ERROR" % len(ERRORS))
    print("VERDICT: %s" % ("OK (evidence, not certification)" if not ERRORS else "FAIL"))
    return 1 if ERRORS else 0


if __name__ == "__main__":
    sys.exit(main())
