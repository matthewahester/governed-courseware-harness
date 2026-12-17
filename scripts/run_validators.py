#!/usr/bin/env python3
"""run_validators — the timed, manifest-writing runner for the canonical v3 validation suite.

WHAT IT ADDS, AND WHAT IT DOES NOT. `scripts/validate_v3_suite.py` is the canonical suite: it owns the
roster (`VALIDATORS`, `CHECK_SELF_TESTS`, `INTEGRITY`, `PATH_DRIVEN_CHECKS`), the governance obligation map,
the registered-check reconciliation, the expected-skip reconciliation, and the three-way verdict. This
runner does NOT fork any of that. It imports the suite and replaces exactly its two subprocess seams
(`_run` and `_run_root`) with a recording implementation, then calls the suite's own `main()`, so the
VERDICT printed at the end is the suite's verdict computed by the suite's code over the same tools. What the
seam adds is measurement: per-tool wall time, the complete captured output of every tool, and a per-case
verdict manifest — the evidence the consolidation series diffs against (CURR-SUITE-BASELINE-V01-001).

THE ENVIRONMENT THE VALIDATORS EXPECT, MADE EXPLICIT.
  * every tool runs UNBUFFERED (`python -u`), so a line is timestamped when it is printed, not when a
    buffer happens to flush;
  * `PYTHONUTF8` is never set and is STRIPPED from the child environment if the caller's shell has it
    (it changes subprocess text decoding inside the validators — pdftotext output stops parsing);
  * ONE TEMP WORLD PER TOOL: `TEMP`, `TMP`, and `TMPDIR` point at a fresh directory for each tool under
    the run's temp root, removed after the tool exits unless `--keep-temp`, so one tool's scratch can
    never be another tool's prerequisite and a run leaves nothing behind it did not report. Since 0.4.0
    the world also holds, explicitly, the two things that used to leak out of it: the validators' scratch
    allocator is pointed INTO the world (`CURRICULUM_AGENT_V3_SCRATCH=<world>/curriculum-agent-v3-scratch`,
    the allocator's documented order-1 override, so neither a machine `.scratch-root` file nor an inherited
    shell override can pull a tool's scratch elsewhere - and it is what the isolated tools' validation
    worlds are allocated under), and the child interpreters' bytecode caches
    (`PYTHONPYCACHEPREFIX=<world>/pyc`, so a tool run no longer writes `scripts/__pycache__/` in the
    repository). Both are recorded in summary.json. The world is
    a SHORT path (`<system temp>/v3r/<nn>`, numbered in roster order — which is execution order at
    `--jobs 1`; summary.json maps each tool to its world): a descriptive name pushed Quarto's sass cache
    past the Windows path limit and made the rich-course render fail in the runner while passing bare —
    the runner must not change what a tool can do, only measure it;
  * GIT INSPECTION IS READ-ONLY (0.6.0): `GIT_OPTIONAL_LOCKS=0` is set for every git command the runner
    itself runs and in every child tool's environment (so every descendant inherits it), which is Git's
    own command-scoped way of saying "do not refresh the index as a side effect of `status`/`diff`". A
    stale index would otherwise be rewritten inside the real git-dir — for a linked worktree,
    `<canonical>/.git/worktrees/<name>/index` — by a run that is supposed to read. Required writes
    (`init`, `add`, `commit` in a tool's disposable fixture repository) are unaffected; the runner's own
    process environment is left as it was; nothing is persisted in any git configuration; a caller's own
    GIT_OPTIONAL_LOCKS value is not inherited by the children. summary.json records the control and the
    RESOLVED git-dir and common-dir, so a census beside a run knows which directories are the
    repository's git metadata;
  * ONE PAIR OF PDF PROGRAMS PER RUN (CURR-PDF-TOOLS-AND-SCRATCH-V01-001): `pdftotext` and `pdfinfo` are
    found ONCE, at the runner's start, by the one stated rule of scripts/_pdf_programs.py (its
    environment name, CURRICULUM_AGENT_V3_PDFTOTEXT or CURRICULUM_AGENT_V3_PDFINFO, if set; otherwise the
    first on PATH; a name set to no program that runs is refused before any tool starts). Both names are
    then set in every tool's environment, so every tool and everything it spawns uses the run's programs
    whatever its own PATH would give, and summary.json (`pdf_programs`) records each program's path,
    where it was found and its version line. A program the runner did not find is left unset;
  * ONE RUNNER PER MACHINE, N TOOLS INSIDE IT. A lock file refuses a second concurrent runner on this
    machine. Inside the runner, `--jobs N` is how many tools may run at once; omitted, it is 3 for a full
    suite run and 1 for an `--only` subset (0.5.0; `resolve_jobs`, recorded as `jobs_requested`/`jobs`/
    `jobs_default_rule` in summary.json). At `--jobs 1`
    every tool runs strictly one at a time, in the suite's own order, exactly as runner 0.2.0 did. At
    `--jobs N>1` the tools that do NOT touch shared state run concurrently, N at a time, AHEAD of the
    suite's sequential loop, and each result is handed to the suite when its turn comes, so the suite
    still sees the same tools in the same order and computes the same verdict. A tool that DOES touch
    shared state — `EXCLUSIVE_SCRIPTS`, determined from each tool's own code — runs ALONE: it starts
    only after every other tool has finished and nothing else starts until it has finished, dispatched
    after the concurrent phase. Fourteen tools were in that set until 2026-09-19 (CURR-SUITE-STATE-
    ISOLATION-V01-001): they wrote run and probe directories under the repository's gitignored `_state/`,
    ledgers and job records there, staging directories at the root, and in four places the TRACKED tree
    itself, so every tree-hashing or `_state`-inventorying validator had to run with nothing beside it.
    Each of them now writes only inside its own validation world (`ISOLATED_SCRIPTS` says where and how),
    and the set is EMPTY; the mechanism is kept for a tool that is found to write shared state again.
    `summary.json` records `jobs`, each tool's start and end on the run clock, `isolated_scripts`, and
    whether any exclusive tool overlapped another (`exclusive_overlaps`, expected empty).

WHAT IT WRITES, AND WHERE. Nothing inside the repository. Every tree-hashing validator would otherwise see
the runner's own log appear mid-run (the assessment-draft validator inventories `_state/` byte for byte),
so the output directory defaults to the system temp area and must lie outside the repository root. Files:
  <out>/suite_timed.log   the suite's own stdout, every line stamped `[HH:MM:SS +elapsed s]`
  <out>/tools/<key>.log   the complete captured output of each tool (stdout, then stderr, as the suite
                          concatenates them)
  <out>/summary.json      per-tool: status, exit code, wall seconds, case counts, log path; run metadata
  <out>/manifest.json     per-case: {tool, case_id, verdict, seconds} for every case of every tool

THE PER-CASE MANIFEST, STATED HONESTLY. A case is a result line a tool prints — the same line shape the
suite itself reads (`ok|OK|PASS|FAIL|fail ... <ID>`), widened here to admit one-digit ids such as the
calibration validator's `A1..F1`, which the suite's own count leaves out. `verdict` is `pass`, `fail`, or
`skipped` (a governed `SKIPPED[<id>]:` line). `seconds` is the wall-clock interval between the arrival of
this result line and the previous result line of the same tool (or the tool's start): for a tool that
prints as it goes it approximates the case's own duration; for a tool that prints its whole table at exit
it is near zero and the tool's total in summary.json is the only timing that means anything. The manifest
IDENTITY is (tool, case_id, verdict); `seconds` is measurement and differs run to run, which is why
`--compare` ignores it. Under `--jobs N>1` a tool's own wall time is still measured per tool, from its
own start to its own exit, but tools sharing the machine slow one another down, so per-tool seconds are
comparable only between runs at the same `--jobs`.

A SUBSET (`--only KEY ...`) runs named roster entries through the same seam and writes the same files, but
computes NO suite verdict: obligations, reconciliation, and skips are suite-level facts about a whole run.

THE WIDENED MANIFEST ROWS (0.8.0; CURR-HARNESS-V1-VERIFY-SPEED-001). The result-line shape above leaves whole
tools without a single manifest row: a tool that prints `CD01 <name>: OK` (the id first, the verdict last), one
that prints no case ids (`operator_cli`'s `[neg 1] ... -> fail-closed OK`), and suffixed ids such as `WG05a`. For
those tools `--compare` checked nothing. Since 0.8.0 the manifest ALSO carries `widened_cases`, parsed from the
tool's complete captured output (the text of its log) by `parse_widened`: every row of `cases`, plus id-first
rows, `NOT RUN <id>` rows, result lines without a short id (keyed by their own id-like token or their
normalised text), bracket-tagged lines (keyed by tag and occurrence), and four outcome rows per tool (`@exit`,
`@result`, `@verdict`, or `@final` when the tool prints neither a RESULT nor a VERDICT line). It is
measurement only: the suite's own result pattern, its count and its verdict are untouched, and `cases` is
parsed exactly as before, so a baseline written by an earlier runner still compares like for like. `--compare`
compares `widened_cases` too whenever the baseline has them.

FASTER SCHEDULING, SAME VERDICT (0.8.0). At `--jobs N>1` the dispatcher starts the non-exclusive tools LONGEST
FIRST, by `TIMING_HINTS` (measured wall seconds per tool; `--timing-hints SUMMARY.json` uses an earlier run's
instead), rather than in roster order, so the longest tool no longer starts last and runs alone at the end.
Worlds are still numbered in plan order and results are still handed to the suite in roster order, so the suite
computes the same verdict over the same tools. At `--jobs 1` nothing changes.

RELEASE MODE (0.8.0, opt-in). `--tagged-root PATH` sets `V3_TAGGED_TOOLCHAIN_ROOT` in the environment of the
three tools that read it (`TAGGED_ROOT_READERS`), so the tagged produce and render cases run inside the one suite
run instead of in separate runs. Without it the runner behaves exactly as before. `--fail-on-diff` makes any
`--compare` difference a non-zero exit (the difference count used to be printed and then ignored).

SUBSETS THAT NEVER CLAIM A SUITE VERDICT (0.8.0). `--tier fast` runs every suite call whose timing hint is under
`FAST_TIER_MAX_SECONDS` (a call with no hint is not fast). `--changed [BASE_REF]` runs the fast tier plus every
tool a change since BASE_REF obliges (the suite's GOVERNANCE_OBLIGATIONS, a changed tool script, and any tool
script that imports a changed module or, since 0.9.0, launches a changed script by path), and names every changed
path none of those rules covers, for which the full suite is the only check. Both are labelled subsets: they compute NO suite verdict, print that they are
subsets, and record `mode` as `fast` or `changed`.

Evidence, not certification. A clean run means what the suite says it means and nothing more
(OPERATING_RULES.md §9).
"""
import argparse
import collections
import ctypes
import datetime as _dt
import hashlib
import json
import locale
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import validate_v3_suite as suite  # noqa: E402  (the canonical roster, obligations, and verdict)
import check_skip_inventory as skipinv  # noqa: E402
import _pdf_programs as pdf_programs  # noqa: E402  (the one stated way to find pdftotext and pdfinfo)

RUNNER_VERSION = "0.9.0"  # 0.9.0 (2026-12-13): --changed also follows a script a tool LAUNCHES BY PATH (a string
#                             constant naming a top-level scripts/*.py passed to os.path.join, Path or a subprocess
#                             call) (CURR-HARNESS-V1-FINAL-POLISH-001, P3-5)
#                             0.8.0 (2026-12-12): widened manifest rows; longest-first dispatch; --tagged-root;
#                             --fail-on-diff; --tier fast and --changed subsets (CURR-HARNESS-V1-VERIFY-SPEED-001)
#                             0.7.0 (2026-11-14): pdftotext and pdfinfo found once by scripts/_pdf_programs.py's rule,
#                             set by name in every tool's environment and recorded in summary.json (pdf_programs)
#                             0.6.0 (2026-09-20): GIT_OPTIONAL_LOCKS=0 for the runner's git inspection and every
#                             child; resolved git-dir/common-dir and per-world removal recorded
#                             0.5.0 (2026-09-19): --jobs omitted resolves to 3 for a FULL run, 1 for a subset
#                             0.4.0 (2026-09-19): the 14 exclusive tools isolated (ISOLATED_SCRIPTS); scratch and
#                             bytecode caches pinned into each tool's world
#                             0.3.0 (2026-09-18): --jobs N runs independent tools concurrently; exclusive tools alone
#                             0.2.0 (2026-09-17): records the checkout kind; --compare warns across kinds

# The suite's own result-line shape, with the id widened to one to three digits so a one-digit case id
# (calibration A1..F1, page-observation G1) is a manifest row. The suite's count uses `\d{2,3}`; the
# summary records both patterns so the two counts can be reconciled.
CASE_RESULT = re.compile(r"^\s*(?P<word>ok|OK|PASS|FAIL|fail)\b[^\n]*?\b(?P<case_id>[A-Z]{1,3}\d{1,3})\b")
RESULT_PREFIX = re.compile(r"^\s*(?:ok|OK|PASS|FAIL|fail)\b")
CASE_TIMING_BASIS = ("wall-clock seconds between the arrival of this result line and the previous result "
                     "line of the same tool (or the tool's start); near zero for tools that print their "
                     "whole table at exit — see the per-tool seconds in summary.json for those")

# =====================================================================================================
# the widened manifest rows (0.8.0): measurement only; the suite's own pattern and verdict are untouched
# =====================================================================================================
# Parsed from a tool's complete captured output (exactly the text its log holds after the two header lines),
# so a run's rows and rows re-derived from a recorded log are computed from the same text by the same function.
WIDE_ID = r"[A-Z]{1,4}\d{1,3}[a-z]?"
WIDE_RESULT = re.compile(r"^\s*(?P<word>ok|OK|PASS|FAIL|fail)\b\s*(?P<rest>.*)$")
WIDE_RESULT_TOKEN = re.compile(r"^(?P<tok>[A-Z][A-Za-z0-9]*(?:[-_.][A-Za-z0-9]+)*)(?=\s|:|$)")
WIDE_ID_FIRST = re.compile(r"^\s*(?P<case_id>" + WIDE_ID + r"|TREE)\s.*?:\s(?P<word>OK|FAIL)\b")
WIDE_NOT_RUN = re.compile(r"^\s*NOT RUN\s+(?P<case_id>[A-Z]{1,4}\d{1,3}[A-Za-z]?)\b")
WIDE_TAG = re.compile(r"^\s*\[(?P<tag>[a-z][a-z0-9 _.-]{0,39})\]\s")
WIDE_TRAILING = re.compile(r"^\s*(?P<text>\S.*?)\s{2,}(?P<word>PASS|FAIL)\s*$")
WIDE_TAG_FAIL = re.compile(r"DID NOT FAIL CLOSED|\bFAIL(?:ED|URE)?\b")
WIDE_HEX = re.compile(r"\b[0-9a-f]{12,64}\b")
WIDE_WINPATH = re.compile(r"[A-Za-z]:\\[^\s'\"]*")
WIDE_RESULT_LINE = re.compile(r"^\s*RESULT:")
WIDE_VERDICT_LINE = re.compile(r"^\s*VERDICT:")
WIDE_RULES = ("case: the `cases` pattern (same rows); skip: SKIPPED[<id>]; result: a result word then an id-like "
              "token or normalised text; id_first: `<ID> ...: OK|FAIL`; not_run: `NOT RUN <ID>`; tag: `[tag] ...` "
              "keyed by tag and occurrence, verdict fail/pass/noted; trailing: `<text>  PASS|FAIL`; outcome: "
              "@exit, @result, @verdict, or @final when the tool prints neither a RESULT nor a VERDICT line")


def _wide_norm(text, limit=160):
    """Text as a row key or value: whitespace collapsed, hex digests and Windows paths replaced by a marker."""
    text = WIDE_WINPATH.sub("<path>", text)
    text = WIDE_HEX.sub("<hex>", text)
    return " ".join(text.split())[:limit]


def parse_widened(key, text, rc):
    """The widened manifest rows of one tool: [{tool, case_id, verdict}] from its complete captured output
    `text` and its exit code `rc`. Pure: the same text and exit code always give the same rows."""
    rows, tags = [], {}
    last_result = last_verdict = last_line = None

    def add(cid, verdict):
        rows.append({"tool": key, "case_id": cid, "verdict": verdict})

    for ln in text.splitlines():
        if ln.strip():
            last_line = ln
        if WIDE_RESULT_LINE.match(ln):
            last_result = ln
        elif WIDE_VERDICT_LINE.match(ln):
            last_verdict = ln
        m = CASE_RESULT.match(ln)
        if m:
            add(m.group("case_id"), "fail" if m.group("word").lower() == "fail" else "pass")
            continue
        sm = skipinv.SKIP_LINE.match(ln)
        if sm:
            add(sm.group("case_id"), "skipped")
            continue
        m = WIDE_RESULT.match(ln)
        if m:
            verdict = "fail" if m.group("word").lower() == "fail" else "pass"
            rest = m.group("rest")
            tok = WIDE_RESULT_TOKEN.match(rest)
            if tok and re.search(r"[\d-]", tok.group("tok")):
                add(tok.group("tok"), verdict)
            else:
                add("~" + _wide_norm(rest, 120), verdict)
            continue
        m = WIDE_ID_FIRST.match(ln)
        if m:
            add(m.group("case_id"), "pass" if m.group("word") == "OK" else "fail")
            continue
        m = WIDE_NOT_RUN.match(ln)
        if m:
            add(m.group("case_id"), "not_run")
            continue
        m = WIDE_TAG.match(ln)
        if m:
            tag = m.group("tag")
            tags[tag] = tags.get(tag, 0) + 1
            verdict = "fail" if WIDE_TAG_FAIL.search(ln) else ("pass" if re.search(r"\bOK\b", ln) else "noted")
            add("[%s]#%d" % (tag, tags[tag]), verdict)
            continue
        m = WIDE_TRAILING.match(ln)
        if m:
            add("~" + _wide_norm(m.group("text"), 120), "pass" if m.group("word") == "PASS" else "fail")
    add("@exit", "exit %s" % rc)
    if last_result is not None:
        add("@result", _wide_norm(last_result))
    if last_verdict is not None:
        add("@verdict", _wide_norm(last_verdict))
    if last_result is None and last_verdict is None:
        add("@final", _wide_norm(last_line or ""))
    return rows


def count_not_run(text):
    """How many `NOT RUN` lines a tool printed: a case it declared and did not execute in this environment."""
    return sum(1 for ln in text.splitlines() if re.match(r"^\s*NOT RUN\b", ln))


# =====================================================================================================
# scheduling hints (0.8.0): longest first at --jobs N>1, and what the fast tier is
# =====================================================================================================
# Wall seconds per tool key, measured in the 7d3ddcb full run at --jobs 4 (suite-7d3ddcb-a1, 2026-12-12). They
# order the dispatch only; no verdict depends on them. A key with no hint is dispatched as DEFAULT_HINT_SECONDS
# and is never in the fast tier.
TIMING_HINTS_SOURCE = "suite-7d3ddcb-a1 (CURR-HARNESS-V1-AUDIT-FIX-001 closing run, --jobs 4), wall seconds per tool"
TIMING_HINTS = {
    'authoring_preview': 4084, 'validate_studio_authoring_bridge+self-test': 2580, 'weekly_instructor_guide': 2305,
    'run_plan': 1977, 'course_draft_offering_route': 1859, 'course_draft': 1709, 'assessment_program': 1010,
    'operator_cli': 978, 'course_draft_labs': 949, 'assessment_draft': 848, 'instructor_guide_program': 716,
    'course_draft_presentation': 704, 'live_apply': 507, 'authorization': 482, 'assessment_guide_metadata': 331,
    'course_offering_interpretation': 308, 'technical_review': 296, 'course_production': 280, 'reinspection': 253,
    'proof3': 179, 'accessibility_readiness': 148, 'assessment_runtime': 146, 'weekly_teaching_guide': 116,
    'authoring_runtime': 116, 'closure': 104, 'courseware_gateway': 83, 'technical_review_records_check': 82,
    'course_offering_interpretation_check': 81, 'page_observation': 80, 'format_consistency': 73,
    'assessment_review_render': 65, 'instructor_guide': 60, 'profile_calibration': 58,
    'authoring_rich_course_fixture': 47, 'proof2': 45, 'fixture_line_endings': 44, 'proofs': 20,
    'authoring_runtime_check': 18, 'pdf_programs_and_scratch': 14, 'course_draft_plan_structure': 14,
    'course_draft_starting_configuration': 11, 'wig_document': 9, 'page_observed_anatomy': 9, 'wig_package': 7,
    'foundation': 6, 'semantic_coverage': 5, 'polish_resolver+self-test': 4,
    'validate_courseware_product_view+self-test': 4, 'page_observed_visual_evidence': 4, 'curriculum_sweep': 4,
    'check_instructor_guide_program_package+self-test': 2, 'check_pdf_pagination+self-test': 2,
    'instructor_guide_profile': 2, 'wig_extra_problems': 2, 'course_family_profile': 2, 'wig_default_authority': 2,
    'wig_profile': 2, 'instructor_guide_selection': 2, 'course_draft_instructional_lab': 1,
    'check_artifact_accessibility_profile+self-test': 1, 'check_template_profile_structure+self-test': 1,
    'wig_instructor_input': 1, 'wig_plan_structure': 1, 'assessment_program_guide_planning_export': 1,
    'assessment_draft_package': 1, 'check_ap_access_grant+self-test': 1, 'assessment_program_plan_structure': 1,
    'assessment_program_package': 1, 'assessment_draft_plan_structure': 1, 'wig_projection': 1.0,
    'assessment_draft_approval_structure': 0.9, 'check_instructor_guide_program_plan_structure+self-test': 0.9,
    'wig_approval_structure': 0.9, 'wig_print_profile': 0.9, 'instructor_guide_output': 0.9,
    'wig_runtime_records': 0.8, 'check_visual_argument_plan+self-test': 0.8, 'course_draft_bundle_check': 0.8,
    'course_draft_approval_structure': 0.8, 'check_course_production_grant_structure+self-test': 0.8,
    'assessment_program_approval_structure': 0.8,
    'check_instructor_guide_program_approval_structure+self-test': 0.8, 'operational_migration_status': 0.8,
    'check_instructor_guide_program_runtime_records+self-test': 0.8, 'check_handbook_freshness+quiet': 0.7,
    'course_draft_runtime_records': 0.7, 'ap_private_draft_runtime_check': 0.7,
    'check_polish_reinspection_link+self-test': 0.7, 'check_curriculum_sweep_summary+self-test': 0.7,
    'authoring_profile_ratification': 0.7, 'check_accessibility_source_register+self-test': 0.6,
    'assessment_private_review_render_check': 0.6, 'repair_closure': 0.6,
    'check_executable_claims_evidence+self-test': 0.6, 'check_verification_record_integrity+self-test': 0.6,
    'control_model': 0.6, 'check_accessibility_report_structure+self-test': 0.6,
    'check_public_page_structure+self-test': 0.6, 'check_ap_assessment_validity+self-test': 0.6,
    'instructor_guide_projection': 0.6, 'check_course_shell_structure+self-test': 0.6,
    'check_release_review_evidence_bundle+self-test': 0.6, 'check_release_checklist_structure+self-test': 0.6,
    'wig_schedule': 0.6, 'check_release_gate_status_consistency+self-test': 0.6,
    'check_week_visual_links+self-test': 0.6, 'check_qa_report_structure+self-test': 0.6,
    'check_ap_operation_grant+self-test': 0.6, 'check_public_boundary_scan+self-test': 0.6,
    'check_rubric_key_separation+self-test': 0.5, 'check_delivery_preparation+self-test': 0.5,
    'check_instructor_companion_separation+self-test': 0.5, 'check_ap_assessment_ecology+self-test': 0.5,
    'check_ap_coverage_binding+self-test': 0.5, 'check_ap_private_boundary+self-test': 0.5,
    'check_ap_content_leakage+self-test': 0.5, 'check_ap_deep_practice_intensity+self-test': 0.5,
    'check_visual_decision_summary+self-test': 0.5, 'frozen_v2_inventory': 0.5,
    'check_derived_model_charter_consistency+self-test': 0.5, 'check_visual_plan_structure+self-test': 0.5,
    'check_public_assessment_outline_structure+self-test': 0.5, 'check_ap_slice_policy+self-test': 0.5,
    'instructor_guide_profile_binding': 0.5, 'check_week_plan_structure+self-test': 0.5,
    'check_secure_variant_boundary+self-test': 0.5, 'check_ap_package_structure+self-test': 0.5,
    'template_profile_application': 0.5, 'check_accessibility_static_lint+self-test': 0.5,
    'check_source_authority_map_structure+self-test': 0.5, 'skip_inventory': 0.5,
    'check_student_final_boundary+self-test': 0.5, 'check_instruction_integrity_scan+self-test': 0.5,
    'check_handbook_freshness+self-test': 0.4, 'check_instructor_guide_program_documents+self-test': 0.4,
    'check_course_brief_structure+self-test': 0.4, 'synthetic_rich_course_manifest': 0.4,
    'course_draft_public_separation': 0.4, 'boundary_model': 0.3,
}
# Under --tagged-root the three readers run their tagged cases too: their hints are the tagged runs' own times
# (tagged-7d3ddcb-a1 and bridge-7d3ddcb-a1), or the suite's where that was longer.
TAGGED_ROOT_HINTS = {"assessment_draft": 1434, "assessment_program": 1010,
                     "validate_studio_authoring_bridge+self-test": 2748}
DEFAULT_HINT_SECONDS = 60
FAST_TIER_MAX_SECONDS = 10

# The tools that read V3_TAGGED_TOOLCHAIN_ROOT (a reading of every tracked script, 2026-12-12); --tagged-root sets
# it in their environment only. A tool added that reads it must be added here.
TAGGED_ROOT_ENV = "V3_TAGGED_TOOLCHAIN_ROOT"
TAGGED_ROOT_READERS = frozenset({"validate_v3_assessment_draft.py", "validate_v3_assessment_program.py",
                                 "validate_studio_authoring_bridge.py"})

# THE JOB DEFAULT (0.5.0; approved by Matt on 2026-09-19, CURR-SUITE-STATE-ISOLATION-V01-001 DISPOSITION item
# 2). `--jobs` omitted means THREE for a full suite run and ONE for an `--only` subset; an explicit `--jobs`
# is used as given, so `--jobs 1` remains the serial path. Three is the value measured on this desktop
# (12 logical CPUs: at three jobs the render-heavy tools slow each other about x1.2, at four about x1.4 and
# the wall time did not fall), not a claim about another machine; a machine with a different shape passes
# `--jobs` explicitly. Subsets keep one job when omitted so the approval stays confined to full runs.
FULL_SUITE_DEFAULT_JOBS = 3
SUBSET_DEFAULT_JOBS = 1
JOBS_DEFAULT_RULE = ("--jobs omitted: %d for a full suite run, %d for an --only subset; an explicit --jobs is "
                     "used as given" % (FULL_SUITE_DEFAULT_JOBS, SUBSET_DEFAULT_JOBS))


def resolve_jobs(requested, mode):
    """The job count a run uses: `requested` (the parsed `--jobs`, None when omitted) resolved by the rule
    above for `mode` ("suite" or "subset"). Kept as a function so the rule can be probed without a run."""
    if requested is not None:
        return int(requested)
    return FULL_SUITE_DEFAULT_JOBS if mode == "suite" else SUBSET_DEFAULT_JOBS


# READ-ONLY GIT (0.6.0; CURR-SUITE-STATE-ISOLATION-V01-002, finding F2). Git's inspection commands may, as an
# optimisation, rewrite the index with refreshed stat information; `GIT_OPTIONAL_LOCKS=0` is Git's own
# command-scoped control that skips exactly that optional write and nothing else. It goes into the environment
# of every git command the runner runs and of every child tool (descendants inherit it); it is never written
# into the runner's own os.environ or any git configuration.
GIT_OPTIONAL_LOCKS = "0"


def _git_env(base):
    """`base` copied with the read-only Git control set, whatever the caller's shell had for it."""
    env = dict(base)
    env["GIT_OPTIONAL_LOCKS"] = GIT_OPTIONAL_LOCKS
    return env

# =====================================================================================================
# the tools that touch SHARED state, and therefore run alone under --jobs N>1
# =====================================================================================================
# Keyed by script basename, because the registered-check reconciliation reaches tools the roster does not
# name. An entry states WHERE the tool's own code writes outside its temp world. Two kinds of shared state
# were involved when the set was drawn up (CURR-SUITE-PARALLEL-RUNNER-V01-001, 2026-09-18): gitignored
# `_state/` under the repository root, which the assessment-draft validator inventories byte for byte
# before and after its run and several validators screen with `git status --porcelain`; and the tracked
# tree itself (proof 1 rewriting its committed `produced/` snapshots byte-identically, a check self-test
# round-tripping a record through a short-lived file under the committed fixtures, a dirt file planted in
# a committed synthetic course, `checkout-index` staging at the root) — a tree-hashing validator reading
# such a file mid-write would report drift. A tool that writes only under its own temp world (`TEMP`/
# `TMP`/`TMPDIR`, which the `_scratch` allocator follows, and which the runner now also pins the
# allocator to) is not here and may run concurrently. Membership is a reading of the tool's code, not a
# guess; a tool added to the suite that writes shared state must be added here, and a filesystem census
# beside a run (the mission returns hold one) is how that reading is re-checked.
EXCLUSIVE_SCRIPTS = {
    # (empty since CURR-SUITE-STATE-ISOLATION-V01-001, 2026-09-19: every tool that was here has moved its
    # validation-owned writes into its own world; see ISOLATED_SCRIPTS. The mechanism stays: a tool that is
    # found to write shared state again is added here and runs alone.)
}

# The fourteen tools that ran alone until 2026-09-19, each with WHERE its writes go now and the mechanism.
# `world` is the tool's own `_scratch` allocation (`rt.ValidationWorld`, inside the runner's per-tool temp
# world); `mirror` is `<world>/repo`, an independent byte copy of the checkout's working files that a kernel,
# transport, or operation with no root argument is run FROM, so ITS root is the mirror. Recorded in
# summary.json so a run says which tools' isolation it relied on. Evidence: the mission's per-tool censuses.
ISOLATED_SCRIPTS = {
    "validate_v3_assessment_draft.py":
        "ledgers + locks: the kernel's LEDGER_DIRNAME bound to <mirror>/_state/assessment_draft/approval_exercises "
        "(in-process) and the production CLI run from the mirror (children); AD54 checkout-index staging under "
        "<world>/scratch; the repository's _state is only inventoried (AD17)",
    "validate_v3_assessment_program.py":
        "both kernels' LEDGER_DIRNAME bound to <world>/_state/<kernel>/approval_exercises (in-process only)",
    "validate_v3_closure.py":
        "C29/C42/C45 probes under <mirror>/_state/polish, the operations opened on the mirror; the real ITX "
        "evidence still read from ROOT/_state (canonical only)",
    "validate_v3_format_consistency.py":
        "run dirs, mutated specs/selections, answer and planted-decision files under "
        "<mirror>/_state/polish/_validation; operations on mutated inputs opened on the mirror",
    "validate_v3_accessibility_readiness.py":
        "_VALROOT = <world>/_state/polish/_validation/accessibility_readiness",
    "validate_v3_instructor_guide.py":
        "_VALROOT = <world>/_state/polish/_validation/instructor_guide; the compressed-week case imports the "
        "kernel from the mirror and opens its mutated spec there",
    "validate_v3_polish_authorization.py":
        "polish_cli.py run FROM the mirror; every run <mirror>/_state/polish/<run>",
    "validate_v3_live_apply.py":
        "polish_cli.py run FROM the mirror; every run <mirror>/_state/polish/<run>",
    "validate_v3_cli.py":
        "polish_cli.py run FROM the mirror; every run <mirror>/_state/polish/<run>; the dirt-handling case "
        "plants its file in a git-initialized copy of the synthetic course under <world>/scratch",
    "validate_v3_proofs.py":
        "proof1_run under <world>/_state/polish; produced/ records regenerated into <world>/scratch/produced and "
        "compared byte for byte with the committed snapshots (a difference fails); no refresh mode",
    "validate_v3_proof2.py":
        "runs under <world>/_state/polish; records regenerated into <world>/scratch/produced, checked on disk by "
        "the record consumers (a defect fails), and compared with the frozen committed snapshots (every difference "
        "reported, the known ones explained); the legacy --emit is not used by the suite",
    "validate_v3_proof3.py":
        "runs under <world>/_state/polish (absolute --state to each phase process); records regenerated, checked "
        "and compared as proof 2",
    "validate_studio_authoring_bridge.py":
        "the transport, the kernel CLI, and in-process bridge.handle run FROM the mirror; job records and kernel "
        "history read back from <mirror>/_state",
    "check_instructor_guide_projection.py":
        "the --self-test round-trip file in a tempfile.mkdtemp() directory (the tool's temp world), never FIXDIR",
}


def _now():
    return _dt.datetime.now().astimezone().isoformat(timespec="seconds")


def _safe_name(key):
    """A tool key as a file/directory name: letters, digits, `_ . + # -` only."""
    return re.sub(r"[^A-Za-z0-9_.+#-]", "_", key)


# =====================================================================================================
# the timed tee: every line the suite prints is stamped and mirrored to the log
# =====================================================================================================
class _Tee:
    def __init__(self, real, log, t0):
        self.real, self.log, self.t0, self.buf = real, log, t0, ""

    def write(self, s):
        self.buf += s
        while "\n" in self.buf:
            line, self.buf = self.buf.split("\n", 1)
            self._emit(line)

    def _emit(self, line):
        stamp = "[%s +%8.1fs] " % (time.strftime("%H:%M:%S"), time.perf_counter() - self.t0)
        try:
            self.real.write(stamp + line + "\n")
        except UnicodeEncodeError:
            self.real.write((stamp + line + "\n").encode("ascii", "replace").decode("ascii"))
        self.real.flush()
        self.log.write(stamp + line + "\n")
        self.log.flush()

    def flush(self):
        if self.buf:
            self._emit(self.buf)
            self.buf = ""
        self.real.flush()
        self.log.flush()

    def isatty(self):
        return False


# =====================================================================================================
# the recording seam
# =====================================================================================================
class _Planned:
    """One tool the runner expects the suite to ask for: its slot in the plan, its world, and — once a
    worker has run it — its result, handed to the suite when the suite asks."""

    def __init__(self, index, script_path, args, group_hint, key, exclusive):
        self.index, self.script_path, self.args = index, script_path, list(args)
        self.group_hint, self.key, self.exclusive = group_hint, key, exclusive
        self.world = index + 1
        self.done = threading.Event()
        self.result, self.error, self.served = None, None, False


class Recorder:
    """Replaces the suite's `_run` / `_run_root`: same contract, plus timing, capture, and case parsing.

    With `jobs == 1` every call executes inline, in the calling (suite) thread, one tool at a time: runner
    0.2.0 behaviour. With `jobs > 1`, `prefetch(plan)` starts a dispatcher that runs the planned tools ahead
    of the suite — non-exclusive ones through a pool of `jobs` permits, exclusive ones holding ALL permits
    so nothing runs beside them — and `run()` serves each planned result in the order the suite asks. A
    call the plan did not foresee executes through the same permits (alone if exclusive), so the
    exclusivity guarantee does not depend on the plan being complete.
    """

    def __init__(self, out_dir, temp_root, keep_temp, jobs=1, t0=None, pdf_tools=None, tagged_root=None,
                 hints=None):
        self.out_dir, self.temp_root, self.keep_temp = out_dir, temp_root, keep_temp
        # the run's PDF programs, found once at the runner's start: {program: identity or None}
        self.pdf_tools = dict(pdf_tools or {})
        # release mode (0.8.0): the tagged toolchain root set for TAGGED_ROOT_READERS only; None leaves every
        # environment exactly as before
        self.tagged_root = tagged_root
        # longest-first dispatch (0.8.0): {tool key: seconds}
        self.hints = dict(TIMING_HINTS if hints is None else hints)
        self.wide_cases = []     # widened manifest rows (0.8.0), in the order the suite received the tools
        self.jobs = max(1, int(jobs))
        self.t0 = time.perf_counter() if t0 is None else t0   # the run clock every start/end is on
        self.tools = []          # per-tool summary rows, in the order the suite received them
        self.cases = []          # manifest rows, in that same order
        self.key_of = {}         # script basename -> roster key
        self.group_of = {}
        for group, items in (("validator", suite.VALIDATORS), ("check self-test", suite.CHECK_SELF_TESTS),
                             ("integrity", suite.INTEGRITY)):
            for key, script, _why in items:
                self.key_of[script] = key
                self.group_of[script] = group
        self._seen = {}
        self.enc = locale.getpreferredencoding(False)  # what `text=True` would have used
        os.makedirs(os.path.join(out_dir, "tools"), exist_ok=True)
        # scheduling state (unused at jobs == 1)
        self.plan = []                                   # every _Planned, in plan order
        self._pending = collections.defaultdict(collections.deque)  # (base, args) -> planned, in order
        self._permits = threading.Condition()
        self._used = 0
        self._worlds_issued = 0                          # worlds beyond the plan, for unplanned calls
        self.unplanned = []                              # keys of calls the plan did not foresee (jobs > 1)
        self.peak_concurrency = 0
        self._running = 0

    # --- environment ------------------------------------------------------------------------------
    def _child_env(self, world, base=None):
        env = dict(os.environ)
        env.pop("PYTHONUTF8", None)  # never set; never inherited
        tmp = os.path.join(self.temp_root, "%02d" % world)
        shutil.rmtree(tmp, ignore_errors=True)
        os.makedirs(tmp, exist_ok=True)
        for var in ("TEMP", "TMP", "TMPDIR"):
            env[var] = tmp
        # the validators' scratch allocator and the interpreters' bytecode caches, pinned INTO the world
        # (0.4.0): an inherited CURRICULUM_AGENT_V3_SCRATCH or a `.scratch-root` file would otherwise send
        # a tool's scratch - and the isolated tools' whole validation worlds - outside it, and a child that
        # imports scripts/*.py would write scripts/__pycache__/ in the repository
        env["CURRICULUM_AGENT_V3_SCRATCH"] = os.path.join(tmp, "curriculum-agent-v3-scratch")
        env["PYTHONPYCACHEPREFIX"] = os.path.join(tmp, "pyc")
        # read-only git for the tool and everything it spawns (0.6.0): its `git status` screens must not
        # refresh the repository's index as a side effect
        env["GIT_OPTIONAL_LOCKS"] = GIT_OPTIONAL_LOCKS
        # the run's PDF programs by scripts/_pdf_programs.py's names (CURR-PDF-TOOLS-AND-SCRATCH-V01-001): every
        # tool finds the program the runner found; a program the runner did not find is left unset
        for program, name in pdf_programs.ENV_NAMES.items():
            found = self.pdf_tools.get(program)
            if found:
                env[name] = found["path"]
            else:
                env.pop(name, None)
        # release mode (0.8.0): the tagged toolchain root, for the tools that read it and everything they spawn
        if self.tagged_root and base in TAGGED_ROOT_READERS:
            env[TAGGED_ROOT_ENV] = self.tagged_root
        return env, tmp

    def _key_for(self, script, args):
        base = os.path.basename(script)
        key = self.key_of.get(base) or os.path.splitext(base)[0]
        if base not in self.key_of and args:
            key = "%s+%s" % (key, "+".join(a.lstrip("-") for a in args))
        n = self._seen.get(key, 0) + 1
        self._seen[key] = n
        return key if n == 1 else "%s#%d" % (key, n)

    @staticmethod
    def is_exclusive(script_path):
        return os.path.basename(script_path) in EXCLUSIVE_SCRIPTS

    # --- executing one tool (any thread) --------------------------------------------------------
    def _execute(self, script_path, args, key, world, group_hint, mode):
        """Run one tool unbuffered in its own temp world and return everything the record needs. Touches
        no shared runner state, so a worker thread may call it."""
        base = os.path.basename(script_path)
        env, tmp = self._child_env(world, base)
        cmd = [sys.executable, "-u", script_path] + list(args)
        started, t0 = _now(), time.perf_counter()
        stdout_lines, stderr_chunks = [], []

        def _read_stdout(pipe):
            for raw in iter(pipe.readline, b""):
                stdout_lines.append((time.perf_counter() - t0, raw.decode(self.enc, "replace").rstrip("\r\n")))
            pipe.close()

        def _read_stderr(pipe):
            stderr_chunks.append(pipe.read().decode(self.enc, "replace"))
            pipe.close()

        proc = subprocess.Popen(cmd, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env)
        th = [threading.Thread(target=_read_stdout, args=(proc.stdout,)),
              threading.Thread(target=_read_stderr, args=(proc.stderr,))]
        for t in th:
            t.daemon = True
            t.start()
        rc = proc.wait()
        for t in th:
            t.join()
        t1 = time.perf_counter()
        seconds = t1 - t0
        out = "\n".join(ln for _t, ln in stdout_lines)
        if stdout_lines:
            out += "\n"
        out += "".join(stderr_chunks)
        m = re.findall(r"RESULT:\s*(\d+)\s*(?:ERROR|FAILURE|issue)", out)
        counted = sum(int(x) for x in m) if m else None

        # --- record -------------------------------------------------------------------------------
        log_rel = "tools/%s.log" % _safe_name(key)
        with open(os.path.join(self.out_dir, log_rel), "w", encoding="utf-8", newline="\n") as fh:
            fh.write("# %s %s\n# started %s; %.1f s; exit %d\n" % (base, " ".join(args), started, seconds, rc))
            fh.write(out)
        rows, no_id, dups = self._parse_cases(key, stdout_lines)
        wide = parse_widened(key, out, rc)
        not_run = count_not_run(out)
        na = suite._non_applicable(self.key_of.get(base, key), base, rc, out)
        status = "N/A" if na else ("OK" if rc == 0 else "FAIL")
        leftover = 0
        removed = None            # None under --keep-temp; otherwise whether the world is gone after cleanup
        if not self.keep_temp:
            shutil.rmtree(tmp, ignore_errors=True)
            removed = not os.path.isdir(tmp)
            if os.path.isdir(tmp):
                for dp, _d, fs in os.walk(tmp):
                    for f in fs:
                        try:
                            leftover += os.path.getsize(os.path.join(dp, f))
                        except OSError:
                            pass
        row = {
            "key": key, "group": group_hint or self.group_of.get(base, "registered check self-test"),
            "script": base, "args": list(args), "status": status, "exit_code": rc,
            "seconds": round(seconds, 3), "started": started, "ended": _now(),
            "t_start": round(t0 - self.t0, 3), "t_end": round(t1 - self.t0, 3),
            "exclusive": base in EXCLUSIVE_SCRIPTS, "scheduled": mode, "world": world,
            "findings_counted": counted,
            "cases": {"pass": sum(1 for r in rows if r["verdict"] == "pass"),
                      "fail": sum(1 for r in rows if r["verdict"] == "fail"),
                      "skipped": sum(1 for r in rows if r["verdict"] == "skipped"),
                      "total": len(rows)},
            "result_lines_without_case_id": no_id, "duplicate_case_ids": dups,
            "widened_cases": len(wide), "not_run_lines": not_run,
            "tagged_root": (self.tagged_root if self.tagged_root and base in TAGGED_ROOT_READERS else None),
            "temp_world": tmp, "temp_left_bytes": leftover if not self.keep_temp else None,
            "temp_world_removed": removed,
            "log": log_rel,
        }
        return {"row": row, "cases": rows, "wide": wide, "rc": rc, "counted": counted, "out": out}

    def _finish(self, result):
        """Hand a tool's result to the suite: record its row and cases in the suite's order, return what
        the suite's `_run` returns. Suite thread only."""
        self.tools.append(result["row"])
        self.cases.extend(result["cases"])
        self.wide_cases.extend(result["wide"])
        return result["rc"], result["counted"], result["out"]

    # --- the pool ---------------------------------------------------------------------------------
    def _acquire(self, n):
        with self._permits:
            while self._used + n > self.jobs:
                self._permits.wait()
            self._used += n
            self._running += 1
            self.peak_concurrency = max(self.peak_concurrency, self._running)

    def _release(self, n):
        with self._permits:
            self._used -= n
            self._running -= 1
            self._permits.notify_all()

    def _permits_for(self, exclusive):
        # an exclusive tool holds EVERY permit: nothing can be running when it starts, nothing can start
        # until it ends
        return self.jobs if exclusive else 1

    def prefetch(self, plan):
        """`plan`: [(script_path, args, group_hint)] in the order the suite will ask. Starts the dispatcher
        (jobs > 1 only): non-exclusive tools first, longest first by their hints (0.8.0; plan order until
        then), through the pool; then each exclusive tool alone. Keys and worlds are assigned here, in plan order, so they match a serial run. At
        jobs == 1 nothing is planned: every call executes inline when the suite makes it, as runner 0.2.0
        did, and no scheduling code runs at all."""
        if self.jobs <= 1:
            return
        for i, (script_path, args, group_hint) in enumerate(plan):
            key = self._key_for(os.path.basename(script_path), list(args))
            e = _Planned(i, script_path, args, group_hint, key, self.is_exclusive(script_path))
            self.plan.append(e)
            self._pending[(os.path.basename(script_path), tuple(args))].append(e)
        self._worlds_issued = len(self.plan)
        threading.Thread(target=self._dispatch, name="dispatcher", daemon=True).start()

    def hint(self, key):
        """The dispatch weight of a tool key: its timing hint, or DEFAULT_HINT_SECONDS when it has none."""
        return self.hints.get(key, DEFAULT_HINT_SECONDS)

    def dispatch_order(self):
        """The order the dispatcher starts planned tools (0.8.0): the non-exclusive ones LONGEST FIRST by their
        hints (plan order among equal hints), then each exclusive tool alone, in plan order. Worlds and keys
        were fixed in plan order by `prefetch`, and `run()` still serves results in the suite's order."""
        pool = sorted((e for e in self.plan if not e.exclusive), key=lambda e: (-self.hint(e.key), e.index))
        return pool + [e for e in self.plan if e.exclusive]

    def _dispatch(self):
        for e in self.dispatch_order():
            n = self._permits_for(e.exclusive)
            self._acquire(n)
            threading.Thread(target=self._work, args=(e, n), name="tool-%s" % e.key, daemon=True).start()

    def _work(self, e, n):
        try:
            e.result = self._execute(e.script_path, e.args, e.key, e.world, e.group_hint,
                                     "alone" if e.exclusive else "pool")
        except BaseException as exc:  # noqa: BLE001  — surfaced in the suite thread when served
            e.error = exc
        finally:
            self._release(n)
            e.done.set()

    def unserved(self):
        """Planned tools the suite never asked for (a plan/suite mismatch; reported, never hidden)."""
        return [e for e in self.plan if not e.served]

    # --- the seam ---------------------------------------------------------------------------------
    def run(self, script_path, args, group_hint=None):
        """Serve one tool to the suite: the planned result if this call was planned (waiting for it if it is
        still running), otherwise run it now. Returns (rc, counted, out) exactly as the suite's `_run`."""
        base = os.path.basename(script_path)
        queue = self._pending.get((base, tuple(args)))
        if queue:
            e = queue.popleft()
            e.served = True
            e.done.wait()
            if e.error:
                raise e.error
            return self._finish(e.result)
        # not planned (jobs == 1, where nothing is planned, or a call the plan did not foresee): run it
        # now, in this thread, honouring exclusivity through the same permits the pool uses
        key = self._key_for(base, list(args))
        self._worlds_issued += 1
        world = self._worlds_issued
        if self.plan:
            self.unplanned.append(key)
        exclusive = base in EXCLUSIVE_SCRIPTS
        if self.jobs > 1:
            n = self._permits_for(exclusive)
            self._acquire(n)
            try:
                result = self._execute(script_path, args, key, world, group_hint,
                                       "alone" if exclusive else "pool")
            finally:
                self._release(n)
        else:
            result = self._execute(script_path, args, key, world, group_hint, "inline")
        return self._finish(result)

    def _parse_cases(self, key, stdout_lines):
        rows, no_id, seen = [], 0, {}
        prev = 0.0
        for t, ln in stdout_lines:
            m = CASE_RESULT.match(ln)
            if m:
                verdict = "fail" if m.group("word").lower() == "fail" else "pass"
                cid = m.group("case_id")
            else:
                sm = skipinv.SKIP_LINE.match(ln)
                if sm:
                    verdict, cid = "skipped", sm.group("case_id")
                elif RESULT_PREFIX.match(ln):
                    no_id += 1
                    continue
                else:
                    continue
            rows.append({"tool": key, "case_id": cid, "verdict": verdict, "seconds": round(t - prev, 3)})
            seen[cid] = seen.get(cid, 0) + 1
            prev = t
        dups = sorted(c for c, n in seen.items() if n > 1)
        return rows, no_id, dups

    # the two suite seams, with the suite's signatures
    def _run(self, script, args=()):
        return self.run(os.path.join(HERE, script), list(args))

    def _run_root(self, relpath, args=()):
        rc, _counted, out = self.run(os.path.join(ROOT, *relpath.split("/")), list(args),
                                     group_hint="handbook freshness")
        return rc, out


def _suite_plan():
    """The calls the suite's `main()` will make through the seams, in order, derived from the suite's own
    roster, registry reconciliation, and handbook step by the same rules its code applies (a script that
    is not present is not run; a registered check named by the roster is not run twice; the handbook tool
    runs twice when present). A call this plan does not foresee is still served — the Recorder runs it on
    demand and reports it as unplanned."""
    plan = []
    for group, items in (("validator", suite.VALIDATORS), ("check self-test", suite.CHECK_SELF_TESTS),
                         ("integrity", suite.INTEGRITY)):
        for key, script, _why in items:
            if os.path.exists(os.path.join(HERE, script)):
                plan.append((os.path.join(HERE, script), ["--self-test"] if group == "check self-test" else [],
                             None))
    named = ({s for _k, s, _w in suite.CHECK_SELF_TESTS} | {s for _k, s, _w in suite.PATH_DRIVEN_CHECKS}
             | {s for _k, s, _w in suite.VALIDATORS} | {s for _k, s, _w in suite.INTEGRITY})
    try:
        reg_checks = suite.registered_checks()
    except Exception:  # noqa: BLE001  — the suite reports this itself; the plan simply has no such calls
        reg_checks = {}
    for _cid, script in sorted(reg_checks.items()):
        if os.path.exists(os.path.join(HERE, script)) and script not in named:
            plan.append((os.path.join(HERE, script), ["--self-test"], None))
    handbook = os.path.join(ROOT, *suite.HANDBOOK_FRESHNESS.split("/"))
    if os.path.exists(handbook):
        plan.append((handbook, ["--self-test"], "handbook freshness"))
        plan.append((handbook, ["--quiet"], "handbook freshness"))
    return plan


def plan_keys(plan):
    """The tool key each call of `plan` gets, by the Recorder's own rule (`_key_for`), without a Recorder."""
    key_of = {}
    for _group, items in (("validator", suite.VALIDATORS), ("check self-test", suite.CHECK_SELF_TESTS),
                          ("integrity", suite.INTEGRITY)):
        for key, script, _why in items:
            key_of[script] = key
    seen, out = {}, []
    for script_path, args, _group_hint in plan:
        base = os.path.basename(script_path)
        key = key_of.get(base) or os.path.splitext(base)[0]
        if base not in key_of and args:
            key = "%s+%s" % (key, "+".join(a.lstrip("-") for a in args))
        n = seen.get(key, 0) + 1
        seen[key] = n
        out.append(key if n == 1 else "%s#%d" % (key, n))
    return out


def fast_tier_plan(hints):
    """`--tier fast` (0.8.0): every suite call whose hint is under FAST_TIER_MAX_SECONDS, in suite order. A call
    with no hint is left out: an unmeasured tool is not known to be fast."""
    plan = _suite_plan()
    return [call for call, key in zip(plan, plan_keys(plan))
            if key in hints and hints[key] < FAST_TIER_MAX_SECONDS]


GCH_PACKAGE = "_gch"   # scripts/_gch/, the shared package (CURR-HARNESS-V1-CODE-CLEANUP-001): its modules are scripts too


def _script_imports():
    """{module name: set of scripts/ module names it imports or launches}, by a static reading of every script. The
    modules of the shared package scripts/_gch/ are read too, each under its dotted name (`_gch.guide.common`, a
    package by its folder's name); an import of one reaches it and every package on the way to it.

    LAUNCHED BY PATH (0.9.0). A validator that starts a script as a subprocess never imports it, so a change to that
    script reached no validator (`studio_authoring_bridge.py`, launched by the bridge validator, was UNCOVERED). A
    string constant passed as a positional argument to a call named `join` (os.path.join), `Path`, `run`, `Popen`,
    `check_output`, `check_call` or `call`, whose last path component is `<name>.py` for an existing top-level
    script other than the reader itself, is an edge to that script, read like an import: the launched script's own
    imports then reach the launcher too. A wider rule (any string constant naming a script) over-selects. An import
    or a launch made by a computed name (importlib or a path built from a variable) is invisible here, which is one
    reason a `--changed` run is a subset and never a suite verdict."""
    import ast
    files = {os.path.splitext(f)[0]: os.path.join(HERE, f) for f in os.listdir(HERE) if f.endswith(".py")}
    for folder, dirs, fns in os.walk(os.path.join(HERE, GCH_PACKAGE)):
        dirs[:] = sorted(d for d in dirs if d != "__pycache__")
        package = os.path.relpath(folder, HERE).replace(os.sep, ".")
        for fn in fns:
            if fn.endswith(".py"):
                files[package if fn == "__init__.py" else package + "." + fn[:-3]] = os.path.join(folder, fn)
    names = set(files)
    top_level = {n for n in names if "." not in n and n != GCH_PACKAGE}
    launchers = ("join", "Path", "run", "Popen", "check_output", "check_call", "call")

    def reached(dotted):
        parts = dotted.split(".")
        if parts[0] != GCH_PACKAGE:
            return {parts[0]}
        return {".".join(parts[:i]) for i in range(1, len(parts) + 1)}

    graph = {}
    for name, path in files.items():
        try:
            with open(path, encoding="utf-8") as fh:
                tree = ast.parse(fh.read())
        except (OSError, SyntaxError, ValueError):
            graph[name] = set()
            continue
        deps = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for a in node.names:
                    deps.update(reached(a.name))
            elif isinstance(node, ast.ImportFrom) and node.module and not node.level:
                deps.update(reached(node.module))
                if node.module.split(".")[0] == GCH_PACKAGE:    # `from _gch.guide import common` loads a module
                    for a in node.names:
                        deps.update(reached(node.module + "." + a.name))
            elif isinstance(node, ast.Call) and getattr(node.func, "attr", None) == "import_module" \
                    and node.args and isinstance(node.args[0], ast.Constant) and isinstance(node.args[0].value, str):
                deps.update(reached(node.args[0].value))
            if isinstance(node, ast.Call) and (getattr(node.func, "attr", None) or getattr(node.func, "id", None)) \
                    in launchers:
                for arg in node.args:                           # launched by path (0.9.0)
                    if isinstance(arg, ast.Constant) and isinstance(arg.value, str):
                        last = arg.value.replace("\\", "/").rsplit("/", 1)[-1]
                        if last.endswith(".py") and last[:-3] in top_level:
                            deps.add(last[:-3])
        graph[name] = (deps & names) - {name}
    return graph


def _git_changed_paths(base_ref):
    """Paths changed in the working tree against `base_ref` (committed, staged and unstaged), plus untracked
    files git does not ignore. None and a reason when git cannot say."""
    diff = _git("diff", "--name-only", base_ref)
    if diff is None:
        return None, "git diff --name-only %s failed (is it a commit?)" % base_ref
    untracked = _git("ls-files", "--others", "--exclude-standard") or ""
    paths = {ln.strip().replace("\\", "/") for ln in (diff + "\n" + untracked).splitlines() if ln.strip()}
    return sorted(paths), None


def changed_plan(base_ref, hints):
    """`--changed BASE_REF` (0.8.0): the fast tier plus every suite call a change since BASE_REF reaches, by
    three stated rules — the suite's GOVERNANCE_OBLIGATIONS (a surface that changed obliges its keys), a changed
    tool script (that tool), and the static import graph of scripts/ (a tool whose script imports a changed
    module, directly or through other scripts; since 0.9.0 a script launched by path counts as imported). Returns (plan, selection report). A changed path no rule
    reaches is reported as UNCOVERED: only the full suite checks it."""
    paths, why = _git_changed_paths(base_ref)
    if paths is None:
        raise SystemExit("REFUSED: --changed %s: %s" % (base_ref, why))
    plan = _suite_plan()
    keys = plan_keys(plan)
    script_of = {key: os.path.basename(call[0]) for call, key in zip(plan, keys)}
    by_script = collections.defaultdict(set)
    for key, script in script_of.items():
        by_script[script].add(key)
    graph = _script_imports()
    importers = collections.defaultdict(set)           # module -> every module importing it, transitively
    for mod in graph:
        stack, seen = [mod], set()
        while stack:
            for dep in graph.get(stack.pop(), ()):
                if dep not in seen:
                    seen.add(dep)
                    stack.append(dep)
        for dep in seen:
            importers[dep].add(mod)
    reasons = collections.defaultdict(list)            # key -> why it runs
    uncovered = []
    handbook_prefix = suite.HANDBOOK_FRESHNESS.split("/")[0] + "/"
    for path in paths:
        covered = False
        for surface, obliged, _why in suite.GOVERNANCE_OBLIGATIONS:
            s = surface.rstrip("/")
            if path == s or path.startswith(s + "/"):
                covered = True
                for k in obliged:
                    reasons[k].append("obligation %s" % surface)
        if path.startswith("scripts/") and path.count("/") == 1 and path.endswith(".py"):
            base = os.path.basename(path)
            mod = os.path.splitext(base)[0]
            for k in by_script.get(base, ()):
                covered = True
                reasons[k].append("its script %s changed" % path)
            for importer in sorted(importers.get(mod, ())):
                for k in by_script.get(importer + ".py", ()):
                    covered = True
                    reasons[k].append("imports %s" % mod)
        elif path.startswith("scripts/%s/" % GCH_PACKAGE) and path.endswith(".py"):
            mod = path[len("scripts/"):-len(".py")].replace("/", ".")
            if mod.endswith(".__init__"):
                mod = mod[:-len(".__init__")]
            for importer in sorted(importers.get(mod, ())):
                for k in by_script.get(importer + ".py", ()):
                    covered = True
                    reasons[k].append("imports %s" % mod)
        if path.startswith(handbook_prefix):
            for k in keys:
                if script_of[k] == os.path.basename(suite.HANDBOOK_FRESHNESS):
                    covered = True
                    reasons[k].append("handbook path %s changed" % path)
        if not covered:
            uncovered.append(path)
    fast = {key for key in keys if key in hints and hints[key] < FAST_TIER_MAX_SECONDS}
    chosen = [call for call, key in zip(plan, keys) if key in fast or key in reasons]
    unknown = sorted(k for k in reasons if k not in keys)   # an obliged key the suite would not run here
    report = {"base_ref": base_ref, "base_commit": _git("rev-parse", base_ref), "changed_paths": paths,
              "obliged": {k: sorted(set(v)) for k, v in sorted(reasons.items())},
              "obliged_not_in_plan": unknown, "fast_tier_keys": len(fast),
              "uncovered_paths": uncovered,
              "rules": ("GOVERNANCE_OBLIGATIONS surface prefix; a changed tool script; a tool whose script imports a "
                        "changed scripts/ module, scripts/_gch/ included, or launches a changed top-level script by "
                        "path (a string constant passed to join, Path or a subprocess call) (static graph, "
                        "transitive); the handbook freshness calls for handbook paths; plus the fast tier")}
    return chosen, report


def load_hints(path):
    """{tool key: seconds} from an earlier run's summary.json (`--timing-hints`)."""
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    return {t["key"]: float(t["seconds"]) for t in data.get("tools", []) if "key" in t and "seconds" in t}


def _exclusive_overlaps(tools):
    """Every (exclusive tool, other tool) pair whose recorded run-clock intervals intersect. Expected
    empty; recorded so the claim 'exclusive tools ran alone' is checkable from summary.json alone."""
    out = []
    for a in tools:
        if not a.get("exclusive"):
            continue
        for b in tools:
            if b is a:
                continue
            if a["t_start"] < b["t_end"] and b["t_start"] < a["t_end"]:
                out.append({"exclusive": a["key"], "other": b["key"],
                            "overlap_seconds": round(min(a["t_end"], b["t_end"]) - max(a["t_start"], b["t_start"]), 3)})
    return out


# =====================================================================================================
# the concurrency lock
# =====================================================================================================
def _pid_alive(pid):
    if os.name == "nt":
        PROCESS_QUERY_LIMITED_INFORMATION, STILL_ACTIVE = 0x1000, 259
        k32 = ctypes.windll.kernel32
        h = k32.OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, False, int(pid))
        if not h:
            return False
        code = ctypes.c_ulong()
        ok = k32.GetExitCodeProcess(h, ctypes.byref(code))
        k32.CloseHandle(h)
        return bool(ok) and code.value == STILL_ACTIVE
    try:
        os.kill(int(pid), 0)
        return True
    except OSError:
        return False


def _acquire_lock(path):
    if os.path.exists(path):
        try:
            with open(path, encoding="utf-8") as fh:
                held = json.load(fh)
        except (OSError, ValueError):
            held = {}
        if held.get("pid") and _pid_alive(held["pid"]):
            raise SystemExit("REFUSED: another validator run (pid %s, started %s) holds %s. The operator-CLI "
                             "validator must never run beside another process exercising `_state/`; wait "
                             "for that run to finish." % (held.get("pid"), held.get("started"), path))
        # stale lock from a dead process: take it over, but say so
        print("NOTE  a stale lock from pid %s (not running) was replaced" % held.get("pid"))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump({"pid": os.getpid(), "started": _now(), "root": ROOT}, fh)


def _release_lock(path):
    try:
        os.remove(path)
    except OSError:
        pass


# =====================================================================================================
# git facts, reported not asserted
# =====================================================================================================
def _git(*args):
    """One read-only git query at ROOT (GIT_OPTIONAL_LOCKS=0: no index refresh as a side effect). git writes UTF-8
    (paths, branch names), so it is decoded as UTF-8; the validators this runner starts are decoded differently, in
    the console's own encoding (self.enc), because they write in the user's unchanged environment."""
    try:
        p = subprocess.run(["git"] + list(args), cwd=ROOT, capture_output=True, text=True, encoding="utf-8",
                           errors="replace", env=_git_env(os.environ))
        return p.stdout.strip() if p.returncode == 0 else None
    except OSError:
        return None


def _git_facts():
    status = _git("status", "--porcelain")
    return {"head": _git("rev-parse", "HEAD"), "tree": _git("rev-parse", "HEAD^{tree}"),
            "branch": _git("rev-parse", "--abbrev-ref", "HEAD"),
            "dirty": bool(status) if status is not None else None,
            "status_lines": status.splitlines() if status else []}


def _checkout_facts():
    """Which KIND of checkout ran, and what durable Polish state it holds. Reported, not asserted.

    The canonical checkout and a linked worktree exercise DIFFERENT case sets from the same commit, because
    gitignored `_state/` travels with neither branch nor commit: a case guarded on real durable evidence
    (closure C43, reinspection R20-R23, instructor_guide G31) executes where `_state/polish/` holds it and
    skips everywhere else. A worktree run compared against a canonical baseline, or the reverse, is not
    like against like, and until 2026-09-17 nothing on the record said which kind a manifest came from
    (CURR-VALIDATOR-RUNTIME-INTEGRATION-V02-001 closing run). `kind` is `canonical` when `git rev-parse
    --git-dir` and `--git-common-dir` name the same directory, `worktree` when they differ, `unknown` when
    git cannot say. The `_state/polish/` entry names and their digest let two manifests be checked for the
    same durable inputs without either machine's state leaving it.
    """
    git_dir, common = _git("rev-parse", "--git-dir"), _git("rev-parse", "--git-common-dir")
    kind = "unknown"
    # the RESOLVED administrative directories (0.6.0): git answers relative to ROOT for a canonical checkout
    # and absolutely for a linked worktree, and the working tree's `.git` may be a pointer FILE — a census
    # that wants to watch the repository's git metadata needs the real directories, not the pointer
    git_dir_resolved = os.path.realpath(os.path.join(ROOT, git_dir)) if git_dir else None
    common_resolved = os.path.realpath(os.path.join(ROOT, common)) if common else None
    if git_dir and common:
        kind = "canonical" if git_dir_resolved == common_resolved else "worktree"
    polish = os.path.join(ROOT, "_state", "polish")
    names = sorted(os.listdir(polish)) if os.path.isdir(polish) else []
    digest = hashlib.sha256("\n".join(names).encode("utf-8")).hexdigest()
    return {"kind": kind, "root": ROOT, "root_resolved": os.path.realpath(ROOT),
            "git_dir": git_dir, "common_dir": common,
            "git_dir_resolved": git_dir_resolved, "common_dir_resolved": common_resolved,
            "git_optional_locks": GIT_OPTIONAL_LOCKS,
            "state_polish_entries": names, "state_polish_digest": digest}


def _checkout_line(c):
    return "checkout: %s (git-dir %s; common-dir %s; _state/polish: %d entr%s, digest %s)" % (
        c["kind"], c.get("git_dir_resolved") or c.get("git_dir"), c.get("common_dir_resolved") or c.get("common_dir"),
        len(c["state_polish_entries"]), "y" if len(c["state_polish_entries"]) == 1 else "ies",
        c["state_polish_digest"][:12])


# =====================================================================================================
# main
# =====================================================================================================
def _roster():
    out = []
    for group, items in (("validator", suite.VALIDATORS), ("check self-test", suite.CHECK_SELF_TESTS),
                         ("integrity", suite.INTEGRITY)):
        for key, script, why in items:
            out.append((key, group, script, why))
    return out


def _row_diff(base_rows, manifest_rows, tools_run):
    """(changed, missing, added, {key: verdicts} baseline, {key: verdicts} now) over (tool, case_id) keys,
    each key's verdicts kept in the order printed, so a repeated id compares as a sequence."""
    key = lambda r: (r["tool"], r["case_id"])  # noqa: E731
    b = {}
    for r in base_rows:
        b.setdefault(key(r), []).append(r["verdict"])
    n = {}
    for r in manifest_rows:
        n.setdefault(key(r), []).append(r["verdict"])
    missing = sorted(k for k in b if k not in n and k[0] in tools_run)
    added = sorted(k for k in n if k not in b)
    changed = sorted(k for k in n if k in b and n[k] != b[k])
    return changed, missing, added, b, n


def _compare(baseline_path, manifest_rows, checkout=None, tools_run=None, wide_rows=None):
    """`tools_run` is every tool key this run executed. Until 0.3.0 it was inferred from the manifest rows,
    so a tool that crashed before printing its table had no rows, was not "run", and its baseline cases
    were not reported MISSING — a run with a dead validator compared as identical (observed 2026-09-18,
    assessment_draft killed by an xelatex timeout under --jobs 4). A tool that ran and printed nothing
    now reports every baseline case it should have printed. Since 0.8.0 the widened rows are compared too
    whenever the baseline carries them (`widened_cases`); the returned count is the sum over both."""
    with open(baseline_path, encoding="utf-8") as fh:
        base = json.load(fh)
    base_rows = base["cases"] if isinstance(base, dict) else base
    base_checkout = (base.get("checkout") or {}) if isinstance(base, dict) else {}
    tools_run = set(tools_run) if tools_run is not None else {r["tool"] for r in manifest_rows}
    changed, missing, added, b, n = _row_diff(base_rows, manifest_rows, tools_run)
    print("--- manifest comparison against %s (identity: tool, case_id, verdict; seconds ignored) ---"
          % baseline_path)
    # The kinds must match for "identical" to mean anything about the durable-state cases. A baseline
    # written before 0.2.0 records no kind, and that is reported as a difference, not assumed away.
    if checkout is not None:
        this_kind, base_kind = checkout.get("kind"), base_checkout.get("kind")
        if base_kind != this_kind:
            print("  WARNING: checkout kinds differ — this run: %s; baseline: %s. Cases guarded on gitignored "
                  "durable state (C43, R20-R23, G31) execute in a canonical checkout and skip in a worktree, "
                  "so their verdicts are not comparable across kinds."
                  % (this_kind, base_kind or "not recorded (runner before 0.2.0)"))
        elif base_checkout.get("state_polish_digest") != checkout.get("state_polish_digest"):
            print("  note: same checkout kind, different _state/polish inventories (digest %s vs %s)"
                  % (checkout.get("state_polish_digest", "")[:12],
                     base_checkout.get("state_polish_digest", "")[:12]))
    print("  tools run: %d; cases now: %d; cases in baseline for those tools: %d"
          % (len(tools_run), len(manifest_rows), sum(len(v) for k, v in b.items() if k[0] in tools_run)))
    for k in changed:
        print("  CHANGED %-28s %-8s %s -> %s" % (k[0], k[1], b[k], n[k]))
    for k in missing:
        print("  MISSING %-28s %-8s was %s" % (k[0], k[1], b[k]))
    for k in added:
        print("  ADDED   %-28s %-8s now %s" % (k[0], k[1], n[k]))
    if not (changed or missing or added):
        print("  identical: same cases, same verdicts")
    total = len(changed) + len(missing) + len(added)
    base_wide = base.get("widened_cases") if isinstance(base, dict) else None
    if base_wide is None:
        print("--- widened rows: the baseline carries none (written before runner 0.8.0); not compared ---")
    elif wide_rows is not None:
        wchanged, wmissing, wadded, wb, wn = _row_diff(base_wide, wide_rows, tools_run)
        print("--- widened rows (0.8.0) against the same baseline: rows now %d; in baseline for the tools run %d ---"
              % (len(wide_rows), sum(len(v) for k, v in wb.items() if k[0] in tools_run)))
        for k in wchanged:
            print("  W-CHANGED %-28s %-24s %s -> %s" % (k[0], k[1], wb[k], wn[k]))
        for k in wmissing:
            print("  W-MISSING %-28s %-24s was %s" % (k[0], k[1], wb[k]))
        for k in wadded:
            print("  W-ADDED   %-28s %-24s now %s" % (k[0], k[1], wn[k]))
        if not (wchanged or wmissing or wadded):
            print("  identical: same widened rows, same verdicts")
        total += len(wchanged) + len(wmissing) + len(wadded)
    return total


def main(argv=None):
    ap = argparse.ArgumentParser(description="Run the canonical v3 validation suite (or a named subset) "
                                             "with per-tool timing and a per-case verdict manifest.")
    ap.add_argument("--only", nargs="+", metavar="KEY",
                    help="run only these roster keys (no suite verdict is computed for a subset)")
    ap.add_argument("--jobs", type=int, default=None, metavar="N",
                    help="how many tools may run at once. Omitted: %d for a full suite run, %d for an --only "
                         "subset (the value measured on this desktop; pass it explicitly elsewhere). --jobs 1 "
                         "runs strictly one tool at a time, in suite order. A tool that touches shared state "
                         "always runs alone; see EXCLUSIVE_SCRIPTS (empty since 0.4.0) and ISOLATED_SCRIPTS"
                         % (FULL_SUITE_DEFAULT_JOBS, SUBSET_DEFAULT_JOBS))
    ap.add_argument("--out", default=None,
                    help="output directory (default: <system temp>/curriculum-agent-v3-validator-runs/"
                         "<stamp>/out); must lie outside the repository")
    ap.add_argument("--temp-root", default=None,
                    help="where the per-tool temp worlds live (default: <system temp>/v3r, kept SHORT on "
                         "purpose: long temp paths break Quarto renders on Windows)")
    ap.add_argument("--keep-temp", action="store_true", help="keep every tool's temp world after it exits")
    ap.add_argument("--stamp", default=None, help="run stamp (default: UTC timestamp)")
    ap.add_argument("--compare", metavar="MANIFEST", default=None,
                    help="after the run, compare the per-case manifest against this earlier manifest")
    ap.add_argument("--list", action="store_true", help="print the roster keys and exit")
    ap.add_argument("--quiet", action="store_true", help="pass --quiet to the suite (one line per tool)")
    ap.add_argument("--tier", choices=["fast"], default=None,
                    help="fast: run every suite call whose timing hint is under %d s (a SUBSET: no suite verdict)"
                         % FAST_TIER_MAX_SECONDS)
    ap.add_argument("--changed", nargs="?", const="HEAD", default=None, metavar="BASE_REF",
                    help="run the fast tier plus every tool a change since BASE_REF (default HEAD: uncommitted "
                         "changes) obliges or reaches by import, and name the changed paths no rule covers (a "
                         "SUBSET: no suite verdict)")
    ap.add_argument("--tagged-root", default=None, metavar="PATH",
                    help="release mode: set %s=PATH for the tools that read it (%s), so their tagged cases run "
                         "in this run" % (TAGGED_ROOT_ENV, ", ".join(sorted(TAGGED_ROOT_READERS))))
    ap.add_argument("--fail-on-diff", action="store_true",
                    help="exit non-zero when --compare finds any difference (requires --compare)")
    ap.add_argument("--timing-hints", default=None, metavar="SUMMARY",
                    help="order the dispatch (and draw the fast tier) by this earlier run's summary.json instead "
                         "of the built-in TIMING_HINTS")
    a = ap.parse_args(argv)

    if a.list:
        for key, group, script, why in _roster():
            print("  %-36s %-16s %s%s" % (key, group, script,
                                          "  [exclusive]" if script in EXCLUSIVE_SCRIPTS else ""))
        return 0
    if a.jobs is not None and a.jobs < 1:
        raise SystemExit("--jobs must be at least 1")
    if sum(1 for x in (a.only, a.tier, a.changed) if x) > 1:
        raise SystemExit("--only, --tier and --changed choose different subsets; give at most one")
    if a.fail_on_diff and not a.compare:
        raise SystemExit("--fail-on-diff needs --compare MANIFEST")
    tagged_root = None
    if a.tagged_root is not None:
        tagged_root = os.path.abspath(a.tagged_root)
        if not os.path.isdir(tagged_root):
            raise SystemExit("REFUSED: --tagged-root %s is not a folder" % a.tagged_root)
    if a.timing_hints:
        hints, hints_source = load_hints(a.timing_hints), "--timing-hints %s" % os.path.abspath(a.timing_hints)
    else:
        hints, hints_source = dict(TIMING_HINTS), TIMING_HINTS_SOURCE
        if tagged_root:
            hints.update(TAGGED_ROOT_HINTS)
            hints_source += "; TAGGED_ROOT_HINTS for the three readers"
    mode = "subset" if a.only else "fast" if a.tier == "fast" else "changed" if a.changed else "suite"
    jobs = resolve_jobs(a.jobs, "suite" if mode == "suite" else "subset")
    # THE RUN'S PDF PROGRAMS, found once by the module's rule; a name set to no program that runs refuses the run
    try:
        pdf_tools = {program: pdf_programs.identity(program) for program in pdf_programs.PROGRAMS}
    except pdf_programs.PdfProgramError as exc:
        raise SystemExit(str(exc))

    try:
        sys.stdout.reconfigure(errors="replace")
    except (AttributeError, ValueError):
        pass

    stamp = a.stamp or _dt.datetime.now(_dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    runs_root = os.path.join(tempfile.gettempdir(), "curriculum-agent-v3-validator-runs")
    out_dir = os.path.abspath(a.out or os.path.join(runs_root, stamp, "out"))
    temp_root = os.path.abspath(a.temp_root or os.path.join(tempfile.gettempdir(), "v3r"))
    real_root = os.path.realpath(ROOT)
    for label, p in (("--out", out_dir), ("--temp-root", temp_root)):
        try:
            inside = os.path.commonpath([os.path.realpath(p), real_root]) == real_root
        except ValueError:
            inside = False
        if inside:
            raise SystemExit("REFUSED: %s=%s lies inside the repository. Every tree-hashing validator would "
                             "see the runner's own files appear mid-run; write outside the root." % (label, p))
    os.makedirs(out_dir, exist_ok=True)
    os.makedirs(temp_root, exist_ok=True)

    lock = os.path.join(runs_root, "RUNNING.lock")
    _acquire_lock(lock)
    started, t0 = _now(), time.perf_counter()
    rec = Recorder(out_dir, temp_root, a.keep_temp, jobs=jobs, t0=t0, pdf_tools=pdf_tools, tagged_root=tagged_root,
                   hints=hints)
    log_path = os.path.join(out_dir, "suite_timed.log" if mode == "suite" else "subset_timed.log")
    git = _git_facts()
    checkout = _checkout_facts()
    cpu_count = os.cpu_count()
    env_report = {"PYTHONUTF8": "stripped from every child environment (was %s in the caller's shell)"
                               % ("set" if "PYTHONUTF8" in os.environ else "absent"),
                  "temp_root": temp_root, "one_temp_world_per_tool": True,
                  "child_CURRICULUM_AGENT_V3_SCRATCH": "<world>/curriculum-agent-v3-scratch (set per tool; the "
                                                       "caller's value, %s, is not inherited)"
                                                       % (repr(os.environ["CURRICULUM_AGENT_V3_SCRATCH"])
                                                          if "CURRICULUM_AGENT_V3_SCRATCH" in os.environ
                                                          else "unset"),
                  "child_PYTHONPYCACHEPREFIX": "<world>/pyc (set per tool)",
                  "child_pdf_programs": ("%s set per tool to the program the runner found (unset where it found "
                                         "none); see pdf_programs" % " and ".join(
                                             pdf_programs.ENV_NAMES[p] for p in pdf_programs.PROGRAMS)),
                  "child_GIT_OPTIONAL_LOCKS": "%s (set per tool, inherited by its descendants; the caller's value, "
                                              "%s, is not inherited)"
                                              % (GIT_OPTIONAL_LOCKS,
                                                 repr(os.environ["GIT_OPTIONAL_LOCKS"])
                                                 if "GIT_OPTIONAL_LOCKS" in os.environ else "unset"),
                  "runner_git_inspection": "GIT_OPTIONAL_LOCKS=%s on every git command the runner itself runs; "
                                           "the runner's own environment is unchanged" % GIT_OPTIONAL_LOCKS,
                  "unbuffered": True, "sequential": jobs == 1, "jobs": jobs, "jobs_requested": a.jobs,
                  "jobs_default_rule": JOBS_DEFAULT_RULE, "cpu_count": cpu_count,
                  "schedule": ("strictly one tool at a time, in suite order" if jobs == 1 else
                               "non-exclusive tools %d at a time, longest first by timing hint, ahead of the "
                               "suite's loop (results served in suite order); then each exclusive tool alone"
                               % jobs),
                  "child_tagged_root": ("%s=%s set for %s only" % (TAGGED_ROOT_ENV, tagged_root,
                                                                  ", ".join(sorted(TAGGED_ROOT_READERS)))
                                        if tagged_root else "not set by the runner (no --tagged-root)"),
                  "lock": lock,
                  "CURRICULUM_AGENT_V3_SCRATCH": os.environ.get("CURRICULUM_AGENT_V3_SCRATCH") or "unset"}

    suite_rc, suite_verdict, suite_summary = None, "not_computed (subset)", {}
    if mode in ("fast", "changed"):
        suite_verdict = "not_computed (%s: a subset, never a suite verdict)" % (
            "fast tier" if mode == "fast" else "--changed")
    selection = None
    log = open(log_path, "w", encoding="utf-8", newline="\n")
    tee = _Tee(sys.stdout, log, t0)
    real_stdout = sys.stdout
    try:
        sys.stdout = tee
        print("=== run_validators %s — %s ===" % (RUNNER_VERSION, mode))
        print("root: %s" % ROOT)
        print("head: %s (%s)%s" % (git.get("head"), git.get("branch"), "  DIRTY" if git.get("dirty") else ""))
        print("out:  %s" % out_dir)
        print("temp: %s (one numbered world per tool; see summary.json)" % temp_root)
        print("env:  PYTHONUTF8 %s" % env_report["PYTHONUTF8"])
        print("git:  GIT_OPTIONAL_LOCKS=%s for the runner's own inspection and every child tool (no index refresh "
              "as a side effect; required writes in disposable fixture repositories unaffected)" % GIT_OPTIONAL_LOCKS)
        for program in pdf_programs.PROGRAMS:
            found = pdf_tools.get(program)
            print("pdf:  %-9s %s" % (program, "NOT FOUND (%s unset; none on PATH)" % pdf_programs.ENV_NAMES[program]
                                     if not found else "%s (from %s; %s%s)" % (
                                         found["path"], found["source"], found["version_line"] or "no version line",
                                         ", %s" % found["kind"] if found["kind"] else "")))
        print("jobs: %d of %s CPU(s) (%s) — %s" % (jobs, cpu_count,
                                                   "explicit --jobs" if a.jobs is not None else
                                                   "the default for a %s run" % ("full" if mode == "suite" else "subset"),
                                                   env_report["schedule"]))
        print(_checkout_line(checkout))
        print("hints: %s" % hints_source)
        if tagged_root:
            print("tagged: %s" % env_report["child_tagged_root"])
        print("")
        if mode == "suite":
            plan = _suite_plan()
            rec.prefetch(plan)
            if jobs > 1:
                print("plan: %d tool run(s) foreseen, %d exclusive (run alone): %s"
                      % (len(plan), sum(1 for e in rec.plan if e.exclusive),
                         ", ".join(e.key for e in rec.plan if e.exclusive)))
                print("")
            saved = suite._run, suite._run_root
            suite._run, suite._run_root = rec._run, rec._run_root
            try:
                suite_rc = suite.main(["--quiet"] if a.quiet else [])
            finally:
                suite._run, suite._run_root = saved
            suite_verdict = {0: "OK", 1: "FAIL", 2: "DEGRADED"}.get(suite_rc, "exit %s" % suite_rc)
        elif mode in ("fast", "changed"):
            if mode == "fast":
                plan = fast_tier_plan(hints)
                print("--- FAST TIER: %d suite call(s) whose timing hint is under %d s. A SUBSET: it computes NO "
                      "suite verdict and is never evidence of a full suite run ---" % (len(plan), FAST_TIER_MAX_SECONDS))
            else:
                plan, selection = changed_plan(a.changed, hints)
                print("--- CHANGED SINCE %s (%s): %d changed path(s); %d suite call(s) = the fast tier (%d) plus %d "
                      "tool(s) a change reaches. A SUBSET: it computes NO suite verdict and is never evidence of a "
                      "full suite run ---" % (a.changed, (selection["base_commit"] or "?")[:12],
                                              len(selection["changed_paths"]), len(plan),
                                              selection["fast_tier_keys"], len(selection["obliged"])))
                for k, why in selection["obliged"].items():
                    print("  reached %-36s %s" % (k, "; ".join(why)[:150]))
                for k in selection["obliged_not_in_plan"]:
                    print("  NOTE    %-36s obliged, but the suite would not run it in this checkout" % k)
                if selection["uncovered_paths"]:
                    print("  UNCOVERED: %d changed path(s) no obligation, tool script or import reaches; only the "
                          "full suite checks them:" % len(selection["uncovered_paths"]))
                    for path in selection["uncovered_paths"]:
                        print("    %s" % path)
            rec.prefetch(plan)
            for (script_path, args, group_hint), key in zip(plan, plan_keys(plan)):
                rc, counted, out = rec.run(script_path, args, group_hint)
                row = rec.tools[-1]
                print("  %-44s %-5s exit=%d %.1f s%s" % (row["key"], row["status"], rc, row["seconds"],
                                                        (" (%d finding(s))" % counted) if counted else ""))
                if rc != 0 and not a.quiet:
                    for line in out.splitlines():
                        if "ERROR" in line or "FAIL" in line:
                            print("        %s" % line.strip()[:160])
            print("")
        else:
            roster = {key: (group, script, why) for key, group, script, why in _roster()}
            unknown = [k for k in a.only if k not in roster]
            if unknown:
                raise SystemExit("unknown roster key(s): %s (see --list)" % unknown)
            print("--- subset: %s (no suite verdict; obligations and skips are whole-run facts) ---"
                  % ", ".join(a.only))
            plan = []
            for key in a.only:
                group, script, why = roster[key]
                plan.append((os.path.join(HERE, script), ["--self-test"] if group == "check self-test" else [],
                             None))
            rec.prefetch(plan)
            for key in a.only:
                group, script, why = roster[key]
                args = ["--self-test"] if group == "check self-test" else []
                rc, counted, out = rec._run(script, args)
                row = rec.tools[-1]
                print("  %-22s %-5s exit=%d %s— %s" % (key, row["status"], rc,
                                                        ("(%d finding(s)) " % counted) if counted else "", why))
                if rc != 0 and not a.quiet:
                    for line in out.splitlines():
                        if "ERROR" in line or "FAIL" in line:
                            print("        %s" % line.strip()[:160])
            print("")
        total = time.perf_counter() - t0
        # --- the suite's own counts, read from what it printed, so the two case counts reconcile ---
        with open(log_path, encoding="utf-8") as fh:
            printed = fh.read()
        m = re.search(r"(\d+) case\(s\) skipped this run; (\d+) entr\(ies\) declared; (\d+) case\(s\) observed "
                      r"reporting a result", printed)
        if m:
            suite_summary = {"skipped_cases": int(m.group(1)), "declared_skip_entries": int(m.group(2)),
                             "observed_case_count": int(m.group(3)),
                             "observed_case_count_pattern": suite.CASE_RESULT.pattern}
        m2 = re.search(r"RESULT: (\d+) ERROR\s*$", printed.split("=== summary ===")[-1], re.M)
        if m2 and mode == "suite":
            suite_summary["errors"] = int(m2.group(1))
        overlaps = _exclusive_overlaps(rec.tools)
        unserved = rec.unserved()
        print("=== run_validators: %d tool run(s), %d manifest row(s), %.1f s total; suite verdict %s ==="
              % (len(rec.tools), len(rec.cases), total, suite_verdict))
        if jobs > 1:
            print("=== jobs %d: peak concurrency %d; exclusive tools %d, overlapping another tool: %d ==="
                  % (jobs, rec.peak_concurrency, sum(1 for t in rec.tools if t["exclusive"]), len(overlaps)))
            for o in overlaps:
                print("  OVERLAP %s ran beside %s for %.1f s" % (o["exclusive"], o["other"], o["overlap_seconds"]))
        if unserved:
            print("  WARNING: %d planned tool run(s) the suite never asked for (run ahead, NOT in the manifest, "
                  "not part of the verdict): %s" % (len(unserved), ", ".join(e.key for e in unserved)))
        if rec.unplanned:
            print("  WARNING: %d tool run(s) the plan did not foresee (run on demand): %s"
                  % (len(rec.unplanned), ", ".join(rec.unplanned)))
        not_run = {t["key"]: t["not_run_lines"] for t in rec.tools if t.get("not_run_lines")}
        if not_run:
            print("=== NOT RUN lines (cases a tool declared and did not execute here): %s ==="
                  % ", ".join("%s %d" % kv for kv in sorted(not_run.items())))
        diff_count = None
        if a.compare:
            diff_count = _compare(a.compare, rec.cases, checkout, tools_run=[t["key"] for t in rec.tools],
                                  wide_rows=rec.wide_cases)
            if a.fail_on_diff and diff_count:
                print("=== --fail-on-diff: %d difference(s) against %s; this run exits non-zero ==="
                      % (diff_count, a.compare))
    finally:
        tee.flush()
        sys.stdout = real_stdout
        log.close()
        _release_lock(lock)

    summary = {
        "runner": "scripts/run_validators.py", "runner_version": RUNNER_VERSION, "mode": mode,
        "subset": a.only or None, "subset_kind": ({"subset": "--only", "fast": "--tier fast",
                                                   "changed": "--changed"}.get(mode)),
        "suite_verdict_computed": mode == "suite",
        "selection": selection, "tagged_root": tagged_root, "timing_hints": hints_source,
        "fast_tier_max_seconds": FAST_TIER_MAX_SECONDS,
        "root": ROOT, "git": git, "checkout": checkout,
        "python": sys.version.split()[0], "platform": platform.platform(),
        "started": started, "ended": _now(), "seconds": round(time.perf_counter() - t0, 3),
        "environment": env_report,
        "pdf_programs": {"rule": ("scripts/_pdf_programs.py: the environment name if set (refused if it names no "
                                  "program that runs), otherwise the first on PATH; found once at the runner's start "
                                  "and set by name in every tool's environment"),
                         "names": dict(pdf_programs.ENV_NAMES),
                         "programs": {p: pdf_tools.get(p) for p in pdf_programs.PROGRAMS}},
        "jobs": jobs, "jobs_requested": a.jobs, "jobs_default_rule": JOBS_DEFAULT_RULE,
        "cpu_count": cpu_count, "peak_concurrency": rec.peak_concurrency,
        "exclusive_scripts": EXCLUSIVE_SCRIPTS,
        "isolated_scripts": ISOLATED_SCRIPTS,
        "exclusive_overlaps": overlaps,
        "planned_not_requested": [e.key for e in unserved], "unplanned": rec.unplanned,
        "case_id_pattern": CASE_RESULT.pattern, "case_timing_basis": CASE_TIMING_BASIS,
        "widened_rules": WIDE_RULES, "widened_rows": len(rec.wide_cases),
        "not_run_lines": not_run,
        "dispatch_order": [e.key for e in rec.dispatch_order()] if rec.plan else None,
        "suite": {"exit_code": suite_rc, "verdict": suite_verdict, **suite_summary},
        "manifest_rows": len(rec.cases),
        "manifest_verdicts": {v: sum(1 for r in rec.cases if r["verdict"] == v)
                              for v in ("pass", "fail", "skipped")},
        "compare": ({"baseline": a.compare, "differences": diff_count, "fail_on_diff": a.fail_on_diff}
                    if a.compare else None),
        "log": os.path.basename(log_path), "tools": rec.tools,
    }
    with open(os.path.join(out_dir, "summary.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(summary, fh, indent=1, ensure_ascii=False)
    with open(os.path.join(out_dir, "manifest.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump({"schema": "curriculum-agent-v3 validator case manifest 0.3", "generated": summary["ended"],
                   "root": ROOT, "head": git.get("head"), "mode": mode, "checkout": checkout,
                   "suite_verdict_computed": mode == "suite", "tagged_root": tagged_root,
                   "identity": ["tool", "case_id", "verdict"], "timing": "seconds", "cases": rec.cases,
                   "widened_rules": WIDE_RULES, "widened_cases": rec.wide_cases},
                  fh, indent=1, ensure_ascii=False)
    print("wrote %s, %s, %s, %s" % (os.path.join(out_dir, "summary.json"), os.path.join(out_dir, "manifest.json"),
                                    log_path, os.path.join(out_dir, "tools")))
    rc = suite_rc if mode == "suite" else (1 if any(t["status"] == "FAIL" for t in rec.tools) else 0)
    if a.fail_on_diff and diff_count:
        return rc or 1
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
