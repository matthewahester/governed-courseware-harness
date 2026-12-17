"""The Assessment Production-owned GUIDE PLANNING EXPORT (mission
CURR-ASSESSMENT-GUIDE-METADATA-V01-001, 2026-09-12; corrected at
CURR-ASSESSMENT-GUIDE-METADATA-V01-002, 2026-09-12, for the four review findings).

WHAT THIS IS. The one producer of a grammar 0.3.0 Weekly Instructor Guide assessment projection
(contract:weekly_instructor_guide_assessment_projection, record_version "0.3.0"): a small closed
record carrying, for ONE teaching week of ONE course offering, the opaque identity, public label,
family, meeting placement, SOURCE-DECLARED SETTING, and PLANNED duration of every assessment an
APPROVED Assessment Program plan will produce that week, plus the provenance a verifier needs.
Assessment Production owns it because the facts come from the program plan and the approval that
binds it; the guide kernel consumes the artifact and never opens the program.

TWO ENTRY POINTS, DISJOINT BY CONSTRUCTION (V01-002, finding 1).

  * The NORMAL entry (`export_guide_planning`, `verify_export`; the CLI's
    program-guide-planning-export and --verify) is GATED. Its FIRST act — before the program
    root, the plan, the approval, the summary, the schedule, the standing export, or any output
    path is touched — corroborates the seam activation the projection checker states once for
    both sides: the producer contract must declare `lifecycle: active` AND name a recorded owner
    activation (schema integration_seam_activation) that pins the contract's and the check's
    current bytes. Matt Hester recorded that decision on 2026-09-23
    (decisions/assessment_production/assessment_program_guide_planning_export_activation
    .2026-09-23.yml), so the normal entry runs under the governed root; wherever the
    corroboration fails it refuses INACTIVE SEAM having read and written nothing. The in-process
    `activation_authority_root` parameter (unreachable from any CLI, exactly like the program
    kernel's synthetic authorities) exists only so the validators can prove the gate against
    owned authority copies, inactive and synthetic-active. A record the normal entry writes
    carries `execution_scope: ordinary`.

  * The SYNTHETIC EVALUATION path (`evaluate_export_synthetic`, `verify_export_synthetic`) is
    in-process only; no CLI reaches it. It classifies its input STRUCTURALLY, never from a course
    label, a date, a filename, or the caller's choice of entry point: after allowlisted read 1
    (the resolved plan) and before read 2, 3, or 4 and before any write, the plan's bound
    syllabus status must be `syllabus_like` — the status the ordinary program-plan command
    REFUSES to resolve (_syllabus_status_problems), so a resolved and approved plan carrying it
    can only have been built through the program kernel's in-process synthetic-fixture scope. A
    program that binds an official syllabus refuses here even when everything about it looks
    invented. A record this path writes carries `execution_scope: synthetic_evaluation`, and the
    weekly kernel's ordinary path refuses it by that marker; the kernel's synthetic seam admits
    only it.

THE ONLY SUPPORTED SOURCE is a resolved Assessment Program plan — the digest-scoped
`*.resolved.<d12>.yml` that `program-plan` emitted — together with the program approval recorded
against exactly that digest and the summary that approval binds. A request plan, a child plan, a
produced package, a manifest, a receipt, and a single-document Assessment Draft plan are not
sources. A PRODUCED program is not required: this is planning metadata, and nothing here states or
implies that any assessment PDF exists or that any timing was measured.

THE READ ALLOWLIST, complete. Four files and nothing else:
  1. <program-root>/<resolved plan>            named explicitly by the operator;
  2. <program-root>/program_approval.<d12>.yml derived from the plan's own digest;
  3. <program-root>/program_summary.<d12>.md   read only by the kernel's own approval seam,
                                               which re-hashes the summary the human read;
  4. <schedule>                                the guide's canonical schedule calendar, named
                                               explicitly by the operator.
This module enumerates no directory and opens nothing under children/, the target root,
assessments/, course_sources/, receipts, ledgers, or _state/. The dedicated validator proves the
allowlist — and the refusal-before-any-read order of the normal entry — by intercepting every
file-open and directory-enumeration primitive.

SOURCE VERIFICATION reuses the kernel's existing mechanisms only: the plan validates under the
program plan checker; its canonical digest must equal the scope in its own filename; the approval
must validate and bind THIS plan through `_program_approval_problems` — the same seam
program-produce runs; and the schedule must validate under the canonical schedule checker with the
program's course label and term supplied as required identity.

THE SETTING (V01-002, finding 2). A date on a meeting day does not make a sitting. Each entry's
`setting` is the value the program plan's family DECLARED with its own syllabus quote
(`in_class` or `out_of_class`), else `undeclared` — explicit, never silently in-class and never
"not applicable". The setting shapes placement: an in-class sitting must fall on a meeting day
(a no-class day or a non-meeting day is a CALENDAR CONFLICT); out-of-class work on a declared
no-class day is simply `unscheduled`; an undeclared entry on a no-class day still refuses (fail
closed). Nothing here infers a setting from the family word, the title, or the calendar.

CALENDAR MAPPING (unchanged). `occurrence.week` is never used. Placement is resolved from the
occurrence DATE against the schedule: the week whose boundaries contain the date is the teaching
week; a date on one of that week's meetings takes the meeting's weekday; a date inside the week
on no meeting is `unscheduled`; a date inside no declared schedule week is reported as a calendar
gap. No filename is read for placement and no date is moved.

BYTE-EXACT VERIFICATION (V01-002, finding 4). `serialize_export_bytes` is the ONE function that
yields the exact UTF-8 LF bytes the exporter writes. A standing export is read as RAW BYTES,
hashed as read, decoded strictly as UTF-8, parsed, and compared bytes-to-bytes with the record its
sources yield today; an LF-to-CRLF conversion, an edit, a stray byte, or a non-UTF-8 byte refuses
EXPORT DRIFT, and the reported digest is always the digest of the bytes that were read.
Re-running the export over an existing file is byte-exact scoped recognition: identical bytes are
a no-op, any other bytes at the scoped name refuse.
"""
from __future__ import annotations

import datetime
import os
import re
import sys
from pathlib import Path

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import _assessment_draft as ad  # noqa: E402
import _assessment_program as prog  # noqa: E402
import _authoring_runtime as art  # noqa: E402
import check_assessment_program_plan_structure as prog_plan  # noqa: E402
import check_weekly_instructor_guide_assessment_projection as proj_check  # noqa: E402
import check_weekly_instructor_guide_schedule as sched_check  # noqa: E402
from _gch.stamps import _sha256_bytes  # noqa: E402  (one definition the kernels share; D4)

EXPORTER_VERSION = "0.2.0"
# The export is scoped by BOTH digests it depends on — the program plan's and the calendar's —
# because the same approved program placed against a different calendar is a different export.
EXPORT_NAME_TEMPLATE = "assessment_planning_export.week-%02d.%s-%s.yml"
# the bound syllabus status ONLY the in-process synthetic-fixture scope can resolve; the ordinary
# program-plan command refuses it, so its presence on a resolved, approved plan is structural
# evidence that the program is a synthetic regression world and nothing else
SYNTHETIC_SYLLABUS_STATUS = "syllabus_like"
OFFICIAL_SYLLABUS_STATUS = "syllabus"

# The program's document families map onto the projection's public family words. quiz_exam is
# the one family the program does not split, so the declared depth role decides: an `exam` role
# is an exam, anything else a quiz. No other word is ever emitted.
_FAMILY_BY_DOCUMENT_FAMILY = {
    "exit_ticket": "exit_ticket",
    "problem_set": "homework",
    "guided_worksheet": "worksheet",
    "analytic_project_brief": "project",
}
_SLUG_RX = re.compile(r"[^a-z0-9]+")


def _refuse(message):
    prog._refuse(message)


def _slug(text, limit=24):
    return _SLUG_RX.sub("", str(text or "").lower())[:limit] or "course"


def _date(value):
    try:
        return datetime.date.fromisoformat(str(value or ""))
    except ValueError:
        return None


# =====================================================================================================
# the execution boundary
# =====================================================================================================
def _require_active_seam(activation_authority_root):
    """The normal entry's FIRST act: nothing is opened and nothing is written until the seam is
    truthfully active under the governed root (or, in-process only, the synthetic authority root
    the validators point at to prove this very gate)."""
    problems = proj_check.seam_activation_problems(activation_authority_root)
    if problems:
        _refuse("INACTIVE SEAM: the Assessment Program guide planning export is not switched on "
                "— %s. Real-input execution of this export, and consumption of any export by an "
                "ordinary weekly guide plan, are unavailable until the owner records that "
                "activation; nothing was read and nothing was written" % problems[0])


def _require_program_scope(resolved, plan_name, scope):
    """The STRUCTURAL classification, judged on allowlisted read 1 alone, before read 2, 3, or 4
    and before any write. The two entry points admit disjoint programs."""
    status = (resolved.get("syllabus") or {}).get("status")
    if scope == proj_check.SYNTHETIC_EVALUATION_SCOPE:
        if status != SYNTHETIC_SYLLABUS_STATUS:
            _refuse("SYNTHETIC EVALUATION REFUSED: the program plan %s binds a syllabus with status "
                    "%r. The synthetic evaluation path admits only a program whose bound syllabus "
                    "status is %r — the status the ordinary program-plan command refuses to "
                    "resolve, so a resolved and approved plan carrying it can only be a synthetic "
                    "regression world. A course label, a date, a file name, or the caller's "
                    "choice of entry point classifies nothing; a program that could be real is "
                    "never evaluated here. Its approval, summary, and calendar were not opened "
                    "and nothing was written" % (plan_name, status, SYNTHETIC_SYLLABUS_STATUS))
    elif status != OFFICIAL_SYLLABUS_STATUS:
        _refuse("the program plan %s binds a syllabus with status %r; the ordinary export reads a "
                "program planned on an official syllabus only, and a synthetic regression world "
                "never leaves the synthetic evaluation path. Nothing further was opened and "
                "nothing was written" % (plan_name, status))


# =====================================================================================================
# the four allowlisted reads
# =====================================================================================================
def _read_resolved_plan(program_root, plan_rel):
    """Allowlisted read 1 (+ its identity checks)."""
    plan_path = ad._resolve_under(program_root, plan_rel, "the resolved program plan",
                                  must_exist=True)
    if art._is_link_like(plan_path):
        _refuse("the resolved program plan %s is link-backed; the export reads ordinary files "
                "only" % plan_path.name)
    if not plan_path.is_file():
        _refuse("the resolved program plan %s is not a regular file" % plan_path.name)
    resolved = ad._load_yaml(plan_path, "the resolved program plan")
    resolution = resolved.get("resolution")
    if not (isinstance(resolution, dict) and "children_resolved" in resolution) or \
            not all(isinstance(a.get("occurrence"), dict)
                    for a in (resolved.get("artifacts") or []) if isinstance(a, dict)):
        _refuse("the program plan %s is a request, not the resolved form program-plan emitted "
                "(no resolution block or unstamped artifacts); only a digest-scoped resolved plan "
                "under a recorded approval is exported" % plan_path.name)
    problems = prog_plan.validate_plan(resolved)
    if problems:
        _refuse("the resolved program plan does not validate and is not exported: %s"
                % "; ".join(problems[:3]))
    digest = ad.plan_digest(resolved)
    match = prog._RESOLVED_NAME_RX.search(plan_path.name)
    if not match or match.group(1) != digest[:12]:
        _refuse("the program plan file %s does not carry its own canonical digest scope in its "
                "name (expected %s); the export reads the exact artifact the plan step emitted, "
                "never a copy or an edit" % (plan_path.name, digest[:12]))
    return plan_path, resolved, digest


def _read_approval(program_root, plan_path, resolved, digest):
    """Allowlisted reads 2 and 3 (the summary is read inside the kernel's own approval seam)."""
    approval_path = program_root / ("program_approval.%s.yml" % digest[:12])
    if art._is_link_like(approval_path):
        _refuse("the program approval %s is link-backed" % approval_path.name)
    if not approval_path.is_file():
        _refuse("no program approval is recorded for this plan (expected %s beside it); an "
                "unapproved program plan exports nothing — planning metadata reaches a guide only "
                "from a program a named human has approved" % approval_path.name)
    approval = ad._load_yaml(approval_path, "the program approval")
    problems = prog._program_approval_problems(approval, plan_path, resolved, digest)
    if problems:
        _refuse("the program approval does not bind this plan and nothing is exported: %s"
                % problems[0])
    return approval


def _read_schedule(schedule_path, resolved):
    """Allowlisted read 4: the guide's canonical schedule, identity-bound to the program's course."""
    path = Path(schedule_path)
    if not str(schedule_path or "").strip():
        _refuse("no schedule calendar was named; the teaching week is resolved from the guide's "
                "canonical calendar and nothing else")
    if art._is_link_like(path):
        _refuse("the schedule calendar %s is link-backed" % path)
    if not path.is_file():
        _refuse("the schedule calendar %s is not an existing regular file" % path)
    try:
        data = path.read_bytes()
    except OSError as exc:
        _refuse("the schedule calendar could not be read: %s" % exc)
    try:
        record = yaml.safe_load(data.decode("utf-8"))
    except (UnicodeDecodeError, yaml.YAMLError) as exc:
        _refuse("the schedule calendar is not strict UTF-8 YAML (%s)" % str(exc).splitlines()[0])
    course = resolved.get("course") or {}
    problems = sched_check.validate_record(record, course_label=course.get("label"),
                                           term=course.get("term"))
    if problems:
        _refuse("the schedule calendar does not validate for this program's course: %s"
                % problems[0])
    return record, _sha256_bytes(data)


# =====================================================================================================
# the mapping
# =====================================================================================================
def _declared_family(resolved, family_key):
    families = (resolved.get("syllabus_declarations") or {}).get("families") or []
    declared = next((f for f in families if str(f.get("family_key")) == str(family_key)), None)
    if declared is None:
        _refuse("artifact family %r is not a declared syllabus family; the resolved plan is "
                "internally inconsistent and is not exported" % family_key)
    return declared


def _family_word(resolved, family_key):
    declared = _declared_family(resolved, family_key)
    document_family = str(declared.get("document_family") or "")
    if document_family == "quiz_exam":
        role = ((resolved.get("doctrine") or {}).get("depth_roles") or {}).get(str(family_key)) or {}
        return "exam" if str(role.get("assessment_role") or "") == "exam" else "quiz"
    word = _FAMILY_BY_DOCUMENT_FAMILY.get(document_family)
    if word is None:
        _refuse("artifact family %r declares document family %r, which this export cannot name "
                "publicly; no family word is invented" % (family_key, document_family))
    return word


def _family_setting(resolved, family_key):
    """The DECLARED setting of the family (with its verified syllabus quote), else undeclared.
    Never inferred from anything else."""
    declared = _declared_family(resolved, family_key)
    setting = declared.get("setting")
    if not isinstance(setting, dict):
        return proj_check.SETTING_UNDECLARED
    value = str(setting.get("value") or "")
    if value not in (proj_check.SETTING_IN_CLASS, proj_check.SETTING_OUT_OF_CLASS):
        _refuse("artifact family %r declares setting %r, which the program grammar does not "
                "admit; the resolved plan is internally inconsistent and is not exported"
                % (family_key, value))
    return value


def _place(schedule, week_number, date_obj, artifact_id, setting):
    """Teaching-week placement from the authoritative calendar, the occurrence DATE, and the
    declared setting."""
    row = None
    for r in schedule.get("weeks") or []:
        start, end = _date(r.get("start_date")), _date(r.get("end_date"))
        if start and end and start <= date_obj <= end:
            row = r
            break
    if row is None:
        # The guide's schedule carries no term boundary and need not cover the whole term, so a
        # date inside no declared week is reported as a gap, never silently dropped and never
        # moved into a neighbouring week to make it fit.
        return "gap"
    if row.get("week") != week_number:
        return None  # another teaching week; not this export's business
    iso = date_obj.isoformat()
    for m in row.get("no_class") or []:
        if str(m.get("date")) == iso:
            if setting == proj_check.SETTING_OUT_OF_CLASS:
                # work outside class on a day the course does not meet contradicts nothing
                return "unscheduled"
            _refuse("CALENDAR CONFLICT: artifact %r (%s) falls on %s, which the schedule calendar "
                    "declares as no class (%s); %s and the date is not changed to make it fit"
                    % (artifact_id, setting.replace("_", " "), iso, m.get("reason"),
                       "the program plans an in-class sitting on a day the authoritative "
                       "calendar says the course does not meet"
                       if setting == proj_check.SETTING_IN_CLASS else
                       "the program does not declare whether this is an in-class sitting, so "
                       "the placement cannot be judged and fails closed"))
    for m in row.get("meetings") or []:
        if str(m.get("date")) == iso:
            return str(m.get("weekday"))
    if setting == proj_check.SETTING_IN_CLASS:
        _refuse("CALENDAR CONFLICT: artifact %r is declared an in-class sitting and falls on %s, "
                "a day inside teaching week %s on which the schedule calendar declares no class "
                "meeting; an in-class sitting takes a meeting, and the date is not changed to "
                "make it fit" % (artifact_id, iso, week_number))
    return "unscheduled"


def _export_entries(resolved, schedule, week_number):
    """Every produce-disposition artifact whose occurrence date lands in the teaching week, in
    chronological order, plus the artifacts NOT exported with the reason."""
    placed, excluded = [], []
    for artifact in resolved.get("artifacts") or []:
        aid = str(artifact.get("artifact_id") or "")
        disposition = artifact.get("disposition")
        occurrence = artifact.get("occurrence") or {}
        if disposition != "produce":
            excluded.append({"artifact_id": aid, "reason": "disposition %s" % disposition})
            continue
        date_obj = _date(occurrence.get("date"))
        if occurrence.get("unresolved") or date_obj is None:
            excluded.append({"artifact_id": aid, "reason": "no resolved occurrence date"})
            continue
        setting = _family_setting(resolved, artifact.get("family_key"))
        hint = _place(schedule, week_number, date_obj, aid, setting)
        if hint is None:
            excluded.append({"artifact_id": aid, "reason": "another teaching week"})
            continue
        if hint == "gap":
            excluded.append({"artifact_id": aid,
                             "reason": "calendar gap: the schedule declares no week containing %s"
                                       % date_obj.isoformat()})
            continue
        minutes = (artifact.get("expectations") or {}).get("student_time_minutes")
        if not isinstance(minutes, int) or isinstance(minutes, bool):
            _refuse("artifact %r declares no planned student time; a planning export states a "
                    "planned duration for every exported assessment or exports nothing" % aid)
        label = str(artifact.get("title") or "").strip()
        problems = proj_check._text_problems(label, "artifact %r title" % aid) if label else [
            "artifact %r carries no title" % aid]
        if len(label) > proj_check.MAX_SHORT:
            problems.append("artifact %r title is longer than %d characters"
                            % (aid, proj_check.MAX_SHORT))
        if problems:
            _refuse("artifact %r cannot be exported under its current title: %s — retitle the "
                    "assessment in a revised program plan; nothing is rewritten here"
                    % (aid, problems[0]))
        placed.append((date_obj, len(placed), {
            "assessment_ref": aid,
            "public_label": label,
            "family": _family_word(resolved, artifact.get("family_key")),
            "week": week_number,
            "meeting_hint": hint,
            "planned_duration_minutes": minutes,
            proj_check.SETTING_KEY: setting,
        }))
    placed.sort(key=lambda item: (item[0], item[1]))
    entries = []
    for n, (_date_obj, _order, entry) in enumerate(placed, 1):
        entry["sequence"] = n
        entries.append(entry)
    return entries, excluded


def compose_export(resolved, digest, approval, schedule, schedule_sha, week_number,
                   produced_by, produced_on, execution_scope):
    """The export record, a pure function of its verified inputs. Returns (record, excluded)."""
    if not isinstance(week_number, int) or isinstance(week_number, bool) or week_number < 1:
        _refuse("the teaching week must be a positive week number (found %r)" % (week_number,))
    if not any(r.get("week") == week_number for r in schedule.get("weeks") or []):
        _refuse("the schedule calendar declares no week %s; a planning export covers a teaching "
                "week the calendar carries" % week_number)
    if not str(produced_by or "").strip():
        _refuse("the export names no producer; an export says who stands behind it")
    if execution_scope not in proj_check.EXECUTION_SCOPES:
        _refuse("the export's execution scope %r is not one of %s"
                % (execution_scope, list(proj_check.EXECUTION_SCOPES)))
    course = resolved.get("course") or {}
    entries, excluded = _export_entries(resolved, schedule, week_number)
    record = {
        "schema_type": proj_check.SCHEMA,
        proj_check.RECORD_VERSION_KEY: proj_check.GRAMMAR_EXPORT,
        "projection_id": "wigproj-%s-%s-week%02d-%s" % (_slug(course.get("label")),
                                                        _slug(course.get("term")),
                                                        week_number, digest[:12]),
        "course_label": str(course.get("label")),
        "term": str(course.get("term")),
        "week": week_number,
        "status": "available" if entries else "not_applicable",
        "authority": proj_check.EXPORT_AUTHORITY,
        proj_check.EXECUTION_SCOPE_KEY: execution_scope,
        "produced_on": str(produced_on),
        "provenance": {
            "produced_by": str(produced_by).strip(),
            "method": proj_check.EXPORT_METHOD,
            "source_scope": ("planned assessments read from the approved program plan and placed "
                             "on the course calendar; no produced draft, item, answer material, "
                             "or private record was opened"),
            "program_plan_digest": digest,
            "program_approval_id": str(approval.get("approval_id")),
            "schedule_sha256": schedule_sha,
            "exporter_version": EXPORTER_VERSION,
        },
        "entries": entries,
    }
    problems = proj_check.validate_record(record)
    if problems:
        _refuse("the composed export does not validate under the projection grammar and is not "
                "written: %s" % problems[0])
    return record, excluded


def serialize_export_bytes(record):
    """THE bytes of an export: canonical YAML, UTF-8, LF. Every write and every verification
    goes through this one function, so 'what the exporter would write' has exactly one meaning."""
    return ad._dump_yaml(record).encode("utf-8")


def _write_export_bytes(out_path, data):
    """Byte-exact scoped recognition: identical bytes already standing are a no-op; any other
    bytes at the scoped name refuse; otherwise the bytes are written atomically and re-read."""
    if art._is_link_like(out_path):
        _refuse("refusing to write through the symlinked path %s" % out_path)
    if out_path.exists():
        if not out_path.is_file():
            _refuse("%s exists and is not a regular file" % out_path.name)
        standing = out_path.read_bytes()
        if standing == data:
            return False
        _refuse("%s already exists with different bytes (standing %s.., this export %s..); the "
                "planning export is digest-scoped and immutable, and a line-ending conversion, "
                "an edit, or a differently stamped re-export at the same scoped name refuses "
                "rather than being overwritten or trusted"
                % (out_path.name, _sha256_bytes(standing)[:12], _sha256_bytes(data)[:12]))
    ad._write_atomic(out_path, data, binary=True)
    reread = out_path.read_bytes()
    if reread != data:
        _refuse("STOP AND FLAG: the export %s re-reads with bytes other than the ones written "
                "(%s.. against %s..); the file stands for inspection and is not reported as "
                "verified" % (out_path.name, _sha256_bytes(reread)[:12], _sha256_bytes(data)[:12]))
    return True


# =====================================================================================================
# the two entry points
# =====================================================================================================
def _export(plan_rel, program_root, schedule_path, week_number, out_dir, *, produced_by,
            produced_on, execution_scope):
    program_root = Path(program_root)
    if art._is_link_like(program_root):
        _refuse("the program root is a symlink or junction; refusing to operate through links")
    if not program_root.is_dir():
        _refuse("the program root %s is not an existing directory" % program_root)
    out_root = Path(out_dir)
    if art._is_link_like(out_root):
        _refuse("the output folder is a symlink or junction; refusing to write through links")
    if not out_root.is_dir():
        _refuse("the output folder %s is not an existing directory; the export is written beside "
                "the guide's other inputs, never into the program root" % out_root)
    plan_path, resolved, digest = _read_resolved_plan(program_root, plan_rel)
    # the structural classification, on read 1 alone, before reads 2..4 and before any write
    _require_program_scope(resolved, plan_path.name, execution_scope)
    approval = _read_approval(program_root, plan_path, resolved, digest)
    schedule, schedule_sha = _read_schedule(schedule_path, resolved)
    record, excluded = compose_export(resolved, digest, approval, schedule, schedule_sha,
                                      week_number, produced_by, produced_on or ad._today(),
                                      execution_scope)
    data = serialize_export_bytes(record)
    out_path = out_root / (EXPORT_NAME_TEMPLATE % (week_number, digest[:12], schedule_sha[:12]))
    written = _write_export_bytes(out_path, data)
    on_disk = out_path.read_bytes()
    return {
        "export": str(out_path),
        "export_sha256": _sha256_bytes(on_disk),
        "written": bool(written),
        "execution_scope": execution_scope,
        "week": week_number,
        "status": record["status"],
        "entries": [dict(e) for e in record["entries"]],
        "not_exported": excluded,
        "program_plan_digest": digest,
        "program_approval_id": record["provenance"]["program_approval_id"],
        "schedule_sha256": schedule_sha,
        "meaning": ("planning metadata for one teaching week: which approved assessments are "
                    "planned, at which meeting, in which declared setting, and for how many "
                    "planned minutes; no assessment content was read, no draft is implied to "
                    "exist, and no timing was measured"),
    }


def _verify(export_path, plan_rel, program_root, schedule_path, *, execution_scope):
    export_file = Path(export_path)
    if art._is_link_like(export_file):
        _refuse("the export %s is link-backed" % export_file)
    if not export_file.is_file():
        _refuse("the export %s is not an existing regular file" % export_file)
    try:
        raw = export_file.read_bytes()
    except OSError as exc:
        _refuse("the export could not be read: %s" % exc)
    # the digest of the bytes ACTUALLY READ is the only digest this result ever reports
    raw_sha = _sha256_bytes(raw)
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        _refuse("EXPORT DRIFT: the export %s is not strict UTF-8 (%s); the exporter writes UTF-8 "
                "and nothing else is decoded generously" % (export_file.name, exc))
    try:
        record = yaml.safe_load(text)
    except yaml.YAMLError as exc:
        _refuse("the export is not readable YAML: %s" % str(exc).splitlines()[0])
    problems = proj_check.validate_record(record)
    if problems:
        _refuse("the export does not validate under the projection grammar: %s" % problems[0])
    if proj_check.record_grammar(record) != proj_check.GRAMMAR_EXPORT:
        _refuse("the export is not a grammar %s planning export; a historical projection has "
                "no program to verify against" % proj_check.GRAMMAR_EXPORT)
    if proj_check.execution_scope(record) != execution_scope:
        _refuse("the export declares execution scope %r and this is the %s verification; an "
                "ordinary export is verified by the ordinary entry and a synthetic evaluation "
                "export by the synthetic path, never across"
                % (proj_check.execution_scope(record), execution_scope.replace("_", " ")))
    program_root = Path(program_root)
    if art._is_link_like(program_root) or not program_root.is_dir():
        _refuse("the program root %s is not an existing ordinary directory" % program_root)
    plan_path, resolved, digest = _read_resolved_plan(program_root, plan_rel)
    _require_program_scope(resolved, plan_path.name, execution_scope)
    if record["provenance"].get("program_plan_digest") != digest:
        _refuse("STALE OR SUBSTITUTED SOURCE: the export was derived from program plan digest "
                "%s.. and the named plan resolves to %s..; the program changed or another program "
                "was named, and the export is not the one this program yields"
                % (str(record["provenance"].get("program_plan_digest"))[:12], digest[:12]))
    approval = _read_approval(program_root, plan_path, resolved, digest)
    schedule, schedule_sha = _read_schedule(schedule_path, resolved)
    if record["provenance"].get("schedule_sha256") != schedule_sha:
        _refuse("STALE OR SUBSTITUTED SOURCE: the export was placed against calendar bytes %s.. "
                "and the named schedule hashes to %s..; placement is re-derived from the exact "
                "calendar, never carried across a calendar change"
                % (str(record["provenance"].get("schedule_sha256"))[:12], schedule_sha[:12]))
    expected, excluded = compose_export(resolved, digest, approval, schedule, schedule_sha,
                                        record.get("week"),
                                        record["provenance"].get("produced_by"),
                                        record.get("produced_on"), execution_scope)
    data = serialize_export_bytes(expected)
    if data != raw:
        _refuse("EXPORT DRIFT: the standing export's bytes (%s..) are not the bytes this program, "
                "approval, and calendar yield today (%s..); an edited export, a line-ending "
                "conversion, or a source that changed underneath it is refused rather than "
                "trusted" % (raw_sha[:12], _sha256_bytes(data)[:12]))
    return {
        "export": str(export_file),
        "export_sha256": raw_sha,
        "verified": True,
        "execution_scope": execution_scope,
        "week": record.get("week"),
        "status": record.get("status"),
        "entries": len(record.get("entries") or []),
        "not_exported": excluded,
        "program_plan_digest": digest,
        "program_approval_id": record["provenance"].get("program_approval_id"),
        "schedule_sha256": schedule_sha,
    }


def export_guide_planning(plan_rel, program_root, schedule_path, week_number, out_dir, *,
                          produced_by, produced_on=None, activation_authority_root=None):
    """program-guide-planning-export — the NORMAL entry, gated by the seam's recorded owner
    activation (active under the governed root since 2026-09-23). The activation gate is its
    first act; nothing below it runs before the gate."""
    _require_active_seam(activation_authority_root)
    return _export(plan_rel, program_root, schedule_path, week_number, out_dir,
                   produced_by=produced_by, produced_on=produced_on,
                   execution_scope=proj_check.ORDINARY_SCOPE)


def verify_export(export_path, plan_rel, program_root, schedule_path, *,
                  activation_authority_root=None):
    """--verify on the NORMAL entry, gated by the same recorded owner activation."""
    _require_active_seam(activation_authority_root)
    return _verify(export_path, plan_rel, program_root, schedule_path,
                   execution_scope=proj_check.ORDINARY_SCOPE)


def evaluate_export_synthetic(plan_rel, program_root, schedule_path, week_number, out_dir, *,
                              produced_by, produced_on=None):
    """The SYNTHETIC EVALUATION path: in-process only, no CLI, structurally classified on read 1.
    Writes a `synthetic_evaluation` record that no ordinary guide plan can consume."""
    return _export(plan_rel, program_root, schedule_path, week_number, out_dir,
                   produced_by=produced_by, produced_on=produced_on,
                   execution_scope=proj_check.SYNTHETIC_EVALUATION_SCOPE)


def verify_export_synthetic(export_path, plan_rel, program_root, schedule_path):
    """Byte-exact re-derivation of a synthetic evaluation export against its synthetic sources."""
    return _verify(export_path, plan_rel, program_root, schedule_path,
                   execution_scope=proj_check.SYNTHETIC_EVALUATION_SCOPE)
