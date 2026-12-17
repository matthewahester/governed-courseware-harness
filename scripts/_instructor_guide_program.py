#!/usr/bin/env python3
"""curriculum-agent-v3 — the Instructor Guide Program kernel v0.2 CANDIDATE (parent runtime).

CANDIDATE module of missions CURR-INSTRUCTOR-GUIDE-PROGRAM-KERNEL-V01-001 (origination,
2026-08-28) and CURR-INSTRUCTOR-GUIDE-PROGRAM-KERNEL-V01-002 (targeted engineering repair,
2026-08-29), both on Matt Hester's recorded authorization. Nothing here is selected, activated,
or reachable through any operator CLI or resolver; all lifecycle evidence is synthetic-fixture
evidence, and no real-course use is authorized.

WHAT THIS MODULE IS: the THIN PARENT over the integrated Weekly Instructor Guide kernel. It owns
exactly what the child cannot: one course offering's COMPLETE week inventory, deterministic
child-plan derivation and digest binding, ONE program summary/question/approval, truthful
child-approval projection, ordered serial child orchestration with idempotent re-entry, the
parent manifest/receipt/report/marker/ledger, produced/no_instruction/held/deferred/failed
accounting, and cross-week target and delivery topology. It calls the weekly kernel's PUBLIC
seams (prepare_plan, record_approval, produce) and reads the child's canonical receipt from
disk; it NEVER reproduces or reaches into the child's composition, rendering, staging,
promotion, marker, transaction, cleanup, recognition, revision, rerender, recovery, or
settlement machinery — every one of those remains the weekly kernel's alone.

THE V01-002 REPAIRS, of record:
  A — UNMARKED ADOPTION IS GONE. A new run begins only in an absent or exactly empty,
      ancestry-clean ordinary target; the marker is written and verified BEFORE weeks/ exists
      or any child act happens; ANY nonempty unmarked target — valid-looking children
      included — refuses without writing, deleting, moving, or appending anything. Under a
      standing exact marker, a child's own transactional siblings remain the WEEKLY kernel's
      settlement responsibility: the parent recognizes their names only to avoid preempting
      the child and never reads, hashes, deletes, or adopts them itself.
  B — ONE CANONICAL ANCESTRY/KIND MECHANISM. Every relevant stat, list, open, hash, unlink,
      rename, and mkdir goes through the weekly kernel's own primitives
      (_assert_root_not_link_backed, _chain_classify, _classify_direct_entry), translated into
      this kernel's refusal type. Absence is lexists-plus-canonical-classification; a dangling
      link is never absent; a link/special/wrong-kind root or component refuses before
      anything beneath it is read.
  C — EXACT MARKER TRANSACTION. The marker is composed and serialized once, its digest
      computed from the INTENDED bytes, written atomically, verified standing, and durably
      bound into the attempt's start event (marker_sha256) BEFORE the first child act; the
      complete chain, kind, and exact bytes are rechecked before every child act, before
      parent staging/promotion, and immediately before the shed's unlink. A marker written but
      never bound is an explicit HUMAN-INSPECTION CEILING: it authorizes no child work.
  D — NONDESTRUCTIVE, EXACT PARENT STAGING. Promotion deletes nothing, ever. The five parent
      records are composed deterministically BEFORE writing (the receipt's produced_on derives
      from the marker's own started authority, not a retry's wall clock); a standing staging
      resumes only as an exact byte-subset of the intended map; anything unexpected refuses
      with every standing byte preserved; the records destination is proven absent through the
      canonical classification; promotion remains one rename.
  E — CONTEXTUAL COMPLETED-PROGRAM VERIFIER. One verifier serves recognition,
      missing-terminal settlement, marker-standing settlement, and the report: internal
      package validity PLUS exact current context (frozen plan and approval equal the current
      ones, the deterministic approval id, manifest/receipt bindings, and BOTH terminal-bound
      digests). A complete, internally valid program belonging to a DIFFERENT current
      plan/approval refuses with no event appended and no byte changed, and a missing terminal
      settles only onto the exact dangling attempt whose start event binds the current plan,
      target, and consumed marker identity — never onto a minted recognition run.
  F — FULL WEEKLY RECEIPT AUTHORITY. Every child receipt this kernel reads passes the weekly
      family's OWN canonical receipt validator with the exact expected child target, plus the
      program's identity binds, before its bytes are hashed and retained.

STATE. The program ledger and lock live under the SAME synthetic-validation seam the weekly
kernel documents: every path is computed from wig.EXECUTION_ROOT at call time, so the dedicated
validator's one re-point isolates both kernels together and the harness repository is never
written by a validation run.

ASSESSMENT TIME ALLOCATIONS (CURR-ASSESSMENT-GUIDE-PROGRAM-TIMING-V01-001, 2026-09-22). A produce
week may carry the weekly plan's own `assessment_time_allocations` list. The parent copies it
EXACTLY — request, resolved inventory, re-resolution, derived child request — and derives nothing
from it: the weekly kernel alone turns it, the bound planning export, and the schedule into the
child's meeting time plans and workload block, and refuses every disagreement there. A week
without the list gains no key, so every historical plan keeps its identity. The one program
summary discloses the allocation EFFECT per week and meeting in plain words, read from each
child's own derived blocks, and names no assessment. The keyword-only `synthetic_export_evaluation`
(default False, no CLI route, never serialized) is handed unchanged to the weekly kernel's own
in-process seam at every child call, so a synthetic evaluation export can reach a Program child
only in process, and an ordinary call still refuses every export at the child.
"""
import os
import re
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import authoring_draft_grant as _adg  # noqa: E402  (THE one chain primitive + human gate)
import _assessment_draft_content as adc  # noqa: E402  (the ONE machine-vocabulary screen)
import _weekly_instructor_guide as wig  # noqa: E402  (the sole child-document kernel)
import check_instructor_guide_program_approval_structure as pappr  # noqa: E402
import check_instructor_guide_program_documents as pdocs  # noqa: E402
import check_instructor_guide_program_package as ppkg  # noqa: E402
import check_instructor_guide_program_plan_structure as pplan  # noqa: E402
import check_instructor_guide_program_runtime_records as prr  # noqa: E402
import check_weekly_instructor_guide_approval_structure as wappr  # noqa: E402
import check_weekly_instructor_guide_default_authority as wda  # noqa: E402
import check_weekly_instructor_guide_plan_structure as wplan  # noqa: E402
import check_weekly_instructor_guide_runtime_records as wrr  # noqa: E402

PROGRAM_KERNEL_VERSION = prr.PROGRAM_KERNEL_VERSION
# the weekly plan's own allocation key, carried per produce week and never restated
TIMING_KEY = pplan.TIMING_KEY
APPROVAL_QUESTION = pappr.APPROVAL_QUESTION
# The interface that writes a Program approval, named as the operator meets it (CURR-HARNESS-V1-AUDIT-FIX-001;
# it used to say "(synthetic validation seam)"), and, separately, the honest name of the one writer of a
# PROJECTED child approval: this kernel itself, during weekly-guide-program-produce, never the CLI's approve
# command. A child approval recorded under an earlier label still verifies: `_verify_projected_child_approval`
# binds the source, the program authority, and the approver, never the recorder's wording.
DEFAULT_RECORDER = "instructor guide program recording interface (authoring_cli weekly-guide-program-approve)"
PROJECTION_RECORDER = ("instructor guide program kernel, projecting the recorded program approval "
                       "(authoring_cli weekly-guide-program-produce)")

STATE_DIR = os.path.join("_state", "instructor_guide_program")
LEDGER_DIRNAME = os.path.join(STATE_DIR, "approval_exercises")
LOCK_SUFFIX = ".lock"
RECORDS_REL = os.path.join(STATE_DIR, "records")
STAGING_REL = os.path.join(STATE_DIR, "records.staging")
MARKER_REL = os.path.join(STATE_DIR, "incomplete.yml")
CHILD_RECEIPT_REL = os.path.join("_state", "weekly_instructor_guide", "production_receipt.yml")

# CONTROLLED TEST SEAMS, inert in every ordinary run: the dedicated validator names an injection
# point and the run dies there exactly as a hard kill would — no handler records anything. The
# V01-002 points close the two windows the repair mission names: between the marker's write and
# its durable attempt binding, and between a complete exact staging and its one promotion.
_FAIL_POINTS = ("after_marker_write_before_binding", "after_marker_before_children",
                "between_children", "after_children_before_promote",
                "after_staging_write_before_promote", "after_promote_before_marker_removal",
                "after_marker_removal_before_terminal")
# The V01-002 shed hook (weekly _BEFORE_MARKER_SHED idiom): fires between the shed's identity
# recheck and its final reclassify-and-unlink. A hook, not a fail point; the validator resets it.
_BEFORE_MARKER_SHED = [None]


class InstructorGuideProgramError(RuntimeError):
    """A controlled refusal of the program kernel. Never a crash, never advisory."""


class _InjectedFailure(RuntimeError):
    """The validator's simulated hard kill. Deliberately NOT an
    InstructorGuideProgramError, so no refusal path mistakes it for its own."""


def _refuse(msg):
    raise InstructorGuideProgramError(msg)


def _bound(input_root, rel, sha, what):
    """The weekly kernel's byte binding, surfaced as THIS kernel's refusal type."""
    try:
        return wig._bound_bytes(input_root, rel, sha, what)
    except wig.WeeklyInstructorGuideError as e:
        _refuse(str(e))


def _safe_input(input_root, rel, what):
    try:
        return wig._safe_input_path(input_root, rel, what)
    except wig.WeeklyInstructorGuideError as e:
        _refuse(str(e))


def _maybe_fail(fail_point, here):
    if fail_point == here:
        raise _InjectedFailure("injected failure at %s" % here)


# ---------------------------------------------------------------------------------------------------
# REPAIR B — the one canonical ancestry/kind mechanism, translated into this kernel's refusals
# ---------------------------------------------------------------------------------------------------

def _assert_ancestry(root, what):
    """The weekly kernel's own upward root gate: every component of `root`'s path classified by
    THE canonical link/junction/reparse detector before anything at or below it is touched."""
    try:
        wig._assert_root_not_link_backed(root, what)
    except wig.WeeklyInstructorGuideError as e:
        _refuse(str(e))


def _chain_kind(base, rel, what):
    """THE canonical ancestry-closed chain classification, as this kernel's refusal: the first
    link/reparse-backed or wrong-kind component refuses before anything beneath it is read; the
    return is the FINAL entry's canonical kind (absent | file | dir | special). A dangling link
    is 'link' — never absent — because the detector classifies before lexists is consulted."""
    problem, kind = wig._chain_classify(base, rel)
    if problem:
        _refuse("STOP AND FLAG: %s — %s; it is never followed, opened, hashed, or walked, and "
                "nothing at or beneath it was read" % (what, problem))
    return kind


def _require_kind(base, rel, want, what):
    kind = _chain_kind(base, rel, what)
    if kind != want:
        _refuse("STOP AND FLAG: %s stands as %s, not %s — a wrong-kind, special, or link-backed "
                "entry refuses before it is read, and nothing was written, deleted, or adopted"
                % (what, kind, want))
    return kind


def _guarded_read(base, rel, what):
    """Chain-classify, require an ordinary regular file, then read raw bytes."""
    _require_kind(base, rel, "file", what)
    with open(os.path.join(base, rel), "rb") as fh:
        return fh.read()


# ---------------------------------------------------------------------------------------------------
# the program ledger — append-only, hash-chained, lock-serialized; ITS OWN seed, never the weekly's
# ---------------------------------------------------------------------------------------------------

def ledger_path(approval_id):
    if not prr.APPROVAL_ID_RX.match(str(approval_id or "")):
        _refuse("program approval id %r is outside the vocabulary; its history is never opened "
                "by that name" % approval_id)
    return os.path.join(wig.EXECUTION_ROOT, LEDGER_DIRNAME, "%s.yml" % approval_id)


def _guard_ledger_chain(approval_id):
    """REPAIR B at the ledger surface: the execution root's upward ancestry and the complete
    component chain down to the ledger file classify clean before any open or write."""
    _assert_ancestry(wig.EXECUTION_ROOT, "the harness execution root")
    rel = os.path.join(LEDGER_DIRNAME, "%s.yml" % approval_id)
    kind = _chain_kind(wig.EXECUTION_ROOT, rel, "the program attempt history")
    if kind not in ("absent", "file"):
        _refuse("STOP AND FLAG: the program attempt history at %s stands as %s — corrupted "
                "evidence is reported and left byte-identical" % (rel, kind))
    return kind


# THE PORTABLE COMPLETION HISTORY (CURR-GUIDE-V02-ASSESSMENT-HARDEN-001). When a program's
# `program_produced` terminal is appended, an exact byte copy of its attempt history as it then
# stands is written beside the parent records, so the read-only report can re-measure the program
# from another clone, which has no harness state of its own. It is optional: a program produced
# before this change carries none, and the package check admits it only when its own chain verifies
# and its last terminal binds the standing manifest and receipt.
COMPLETION_HISTORY_NAME = "program_completion_history.yml"


def _write_completion_history(target, approval_id):
    """Copy the attempt history, exactly as it stands with its terminal, beside the parent records."""
    _guard_ledger_chain(approval_id)
    with open(ledger_path(approval_id), "rb") as fh:
        raw = fh.read()
    errs = prr.verify_ledger(yaml.safe_load(raw.decode("utf-8")), approval_id)
    if errs:
        _refuse(errs[0])
    rel = os.path.join(RECORDS_REL, COMPLETION_HISTORY_NAME)
    kind = _chain_kind(target, rel, "the portable completion history")
    if kind not in ("absent", "file"):
        _refuse("STOP AND FLAG: the portable completion history stands as %s — it is never "
                "replaced" % kind)
    wig._write_atomic_bytes(os.path.join(target, rel), raw)


def _append_terminal(approval_id, target, event):
    """Append the `program_produced` terminal, then write the portable completion history."""
    out = _append_event(approval_id, event)
    _write_completion_history(target, approval_id)
    return out


def _report_history(approval_id, target, history_path=None):
    """The attempt history the read-only report verifies against, and where it came from: the
    history NAMED by the caller (read only), else this clone's own harness state, else the
    program's portable completion history; with none of them, the report refuses by name."""
    if history_path is not None:
        path = os.path.abspath(str(history_path))
        if not os.path.isfile(path) or os.path.islink(path):
            _refuse("the named attempt history %s is not an ordinary file" % path)
        with open(path, "rb") as fh:
            ledger = yaml.safe_load(fh.read().decode("utf-8"))
        errs = prr.verify_ledger(ledger, approval_id)
        if errs:
            _refuse("the named attempt history does not verify for approval %s: %s"
                    % (approval_id, errs[0]))
        return ledger, "named"
    local = load_ledger(approval_id)
    if local.get("events"):
        return local, "local"
    rel = os.path.join(RECORDS_REL, COMPLETION_HISTORY_NAME)
    if _chain_kind(target, rel, "the portable completion history") == "file":
        ledger = yaml.safe_load(_guarded_read(target, rel, "the portable completion history")
                                .decode("utf-8"))
        errs = prr.verify_ledger(ledger, approval_id)
        if errs:
            _refuse("STOP AND FLAG: the program's portable completion history does not verify: %s"
                    % errs[0])
        return ledger, "portable"
    _refuse("no attempt history for program approval %s stands in this clone's harness state, and "
            "the program carries no portable completion history (a program produced before it was "
            "introduced has none) — name the producing clone's history file to report read-only"
            % approval_id)


def load_ledger(approval_id):
    kind = _guard_ledger_chain(approval_id)
    if kind == "absent":
        return {"schema_type": prr.LEDGER_SCHEMA, "ledger_version": prr.LEDGER_VERSION,
                "approval_id": approval_id, "events": []}
    ledger = wig._load_yaml(ledger_path(approval_id), "the program attempt history")
    errs = prr.verify_ledger(ledger, approval_id)
    if errs:
        _refuse(errs[0])
    return ledger


def _run_id(approval_id, ledger, kind="attempt"):
    n = len({str(e.get("run_id")) for e in (ledger.get("events") or [])}) + 1
    return "igp-%s-%s-%03d" % (approval_id, kind, n)


def _append_event(approval_id, event):
    ledger = load_ledger(approval_id)
    events = ledger.get("events") or []
    link = ledger.get("chain_head") if events else prr.CHAIN_SEED
    event = dict(event)
    event["seq"] = len(events) + 1
    event["chain_sha256"] = _adg._chain_link(link or prr.CHAIN_SEED,
                                             {k: v for k, v in event.items()
                                              if k != "chain_sha256"})
    ledger["events"] = events + [event]
    ledger["chain_head"] = event["chain_sha256"]
    ledger["meaning"] = ("the append-only, hash-chained program attempt history of approval %s; "
                         "corrupted evidence is reported and left byte-identical" % approval_id)
    errs = prr.verify_ledger(ledger, approval_id)
    if errs:
        _refuse(errs[0])
    _guard_ledger_chain(approval_id)
    wig._write_atomic(ledger_path(approval_id), wig._dump_yaml(ledger))
    return event


class _ProgramLock:
    """One exclusive lock per program approval. A dead run's lock is NEVER auto-released.

    V01-002 REVIEW REPAIR (lock identity): the lock carries CREATION-TIME IDENTITY — the exact
    bytes this invocation wrote — retained in memory and reverified, under the canonical chain
    classification, immediately before removal. A replaced, link-backed, nonregular, or
    otherwise ambiguous lock is never read for contention and never removed: it is left
    standing for a human, exactly as a dead run's lock is. The contention read itself happens
    only after the standing entry classifies as an ordinary regular file."""

    def __init__(self, approval_id):
        self.approval_id = approval_id
        self.rel = os.path.join(LEDGER_DIRNAME, "%s.yml%s" % (approval_id, LOCK_SUFFIX))
        self.path = ledger_path(approval_id) + LOCK_SUFFIX
        self.fd = None
        self.identity = None

    def _classify(self):
        return _chain_kind(wig.EXECUTION_ROOT, self.rel, "the program lock")

    def __enter__(self):
        _guard_ledger_chain(self.approval_id)
        kind = self._classify()
        if kind == "file":
            # contention: classified ordinary BEFORE the holder read
            holder = ""
            try:
                with open(self.path, encoding="utf-8") as fh:
                    holder = fh.read().strip()
            except OSError:
                pass
            _refuse("program approval %s is locked by another invocation (%s). A contending or "
                    "stale lock fails closed and is never auto-released; if the holding run is "
                    "dead, a human inspects and removes the lock file."
                    % (self.approval_id, holder or self.path))
        if kind != "absent":
            _refuse("STOP AND FLAG: the program lock path stands as %s — a link-backed, "
                    "nonregular, or ambiguous lock is never read and never removed; a human "
                    "inspects %s" % (kind, self.path))
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        try:
            self.fd = os.open(self.path, os.O_CREAT | os.O_EXCL | os.O_WRONLY
                              | getattr(os, "O_BINARY", 0))
        except FileExistsError:
            _refuse("program approval %s is locked by another invocation that appeared between "
                    "classification and creation — fails closed, never auto-released"
                    % self.approval_id)
        self.identity = ("pid=%d\nstarted=%s\n"
                         % (os.getpid(), wig._now())).encode("utf-8")
        os.write(self.fd, self.identity)
        return self

    def __exit__(self, exc_type, exc, tb):
        if self.fd is not None:
            os.close(self.fd)
            self.fd = None
            # REVERIFY IMMEDIATELY BEFORE REMOVAL: chain-classified ordinary file whose bytes
            # are exactly this invocation's creation-time identity — anything else is left
            # standing, never read further, never removed.
            try:
                problem, kind = wig._chain_classify(wig.EXECUTION_ROOT, self.rel)
            except wig.WeeklyInstructorGuideError:
                problem, kind = "unclassifiable", None
            standing = None
            if problem is None and kind == "file":
                try:
                    with open(self.path, "rb") as fh:
                        standing = fh.read()
                except OSError:
                    standing = None
            if problem is None and kind == "file" and standing == self.identity:
                try:
                    os.unlink(self.path)
                except OSError:
                    pass
            elif exc_type is None:
                detail = problem if problem else \
                    (kind if kind != "file" else "bytes differ")
                _refuse("STOP AND FLAG: the program lock at %s no longer stands as this "
                        "invocation's own creation-time identity (%s) — a replaced, "
                        "link-backed, nonregular, or ambiguous lock is never removed; it is "
                        "left standing for a human"
                        % (self.path, detail))
            # with an exception already in flight, the foreign/ambiguous lock is simply LEFT
            # STANDING — fails closed, and the in-flight error keeps its own voice
        return False


# ---------------------------------------------------------------------------------------------------
# plan resolution — idempotent, byte-bound, schedule-derived, children resolved through the child
# ---------------------------------------------------------------------------------------------------

def _classified_load(path, what):
    """REPAIR B at every governed record load: the containing directory's upward ancestry and
    the final entry both classify through THE canonical mechanism before the bytes are read.
    An absent record keeps its plain missing-record voice; a link-backed, wrong-kind, or
    special entry refuses with the canonical STOP AND FLAG before anything is opened."""
    base, name = os.path.split(os.path.abspath(path))
    _assert_ancestry(base, "%s's directory" % what)
    kind = _chain_kind(base, name, what)
    if kind == "absent":
        _refuse("%s does not stand at %s" % (what, path))
    if kind != "file":
        _refuse("STOP AND FLAG: %s stands as %s, not an ordinary file — it is never followed, "
                "opened, or hashed" % (what, kind))
    return wig._load_yaml(path, what)


def load_plan(path):
    d = _classified_load(path, "the program plan")
    if not isinstance(d, dict) or d.get("schema_type") != pplan.SCHEMA:
        _refuse("the record does not declare schema_type %s" % pplan.SCHEMA)
    d["_source_path"] = os.path.abspath(path).replace("\\", "/")
    return d


def plan_digest(plan):
    return wig.plan_digest(plan)


def _program_stem(plan_path):
    stem = os.path.basename(plan_path)
    stem = stem[:-4] if stem.endswith(".yml") else stem
    return re.sub(r"\.resolved\.[0-9a-f]{12}$", "", stem)


def _child_slug(program_id):
    return re.sub(r"^igpp-", "", str(program_id))


def derive_child_plan(program, entry):
    """THE pure function from resolved program facts to one child REQUEST plan. It reads only
    its arguments, invents nothing, and omits both profile pins so the child inherits the
    standing pair through the weekly kernel's own default resolution. Since the 2026-10-02 owner
    epoch that pair is the weekly TEACHING FORMAT's, which leaves graded work out of the guide: a
    week declaring allocations or binding a planning export is refused by name when its child
    resolves."""
    course = dict(program.get("course") or {})
    sources = program.get("sources") or {}
    week = int(entry["week"])
    members = []
    by_path = {m.get("path"): m for m in
               ((sources.get("public_course") or {}).get("members") or [])}
    for rel in entry.get("public_course_members") or []:
        m = by_path.get(rel)
        if m is None:
            _refuse("week %d names public course member %r, which the program plan's own "
                    "member manifest does not carry" % (week, rel))
        members.append({"path": m["path"], "sha256": m["sha256"], "role": m["role"]})
    week_block = {"number": week, "start_date": str(entry["start_date"]),
                  "end_date": str(entry["end_date"])}
    if entry.get("theme"):
        week_block["theme"] = str(entry["theme"])
    syl = sources.get("official_syllabus") or {}
    delivery = program.get("delivery") or {}
    pdf_rel = "%s/%s" % (pplan.expand_template(delivery.get("week_directory_template"), week),
                         pplan.expand_template(delivery.get("pdf_filename_template"), week))
    child = {
        "schema_type": "weekly_instructor_guide_plan",
        "plan_id": "wigp-%s-week-%02d" % (_child_slug(program.get("program_id")), week),
        "kernel_version": wig.KERNEL_VERSION,
        "course": course,
        "week": week_block,
        "sources": {
            "official_syllabus": {"path": syl.get("path"), "sha256": syl.get("sha256"),
                                  "identity": dict(syl.get("identity") or {}),
                                  "facts": [dict(f) for f in (syl.get("facts") or [])]},
            "schedule_calendar": dict(sources.get("schedule_calendar") or {}),
            "public_course": {"members": members},
            "assessment_projection": dict(entry.get("assessment_projection") or {}),
            "instructor_input": dict(entry.get("instructor_input") or {}),
        },
        "extra_problem_reserve": dict(program.get("extra_problem_reserve") or {}),
        "target_root": "%s/%s" % (str(program.get("target_root")).rstrip("/\\"),
                                  pplan.derived_target_rel(week)),
        "delivery": {"clean_pdf_path": "%s/%s"
                     % (str(delivery.get("clean_pdf_root")).rstrip("/\\"), pdf_rel)},
        "ceiling": {"private_only": True, "draft_only": True, "no_publication": True,
                    "no_lms": True, "no_release": True},
        "unresolved_blockers": [],
        "declared_known_conflicts": [],
    }
    # the week's allocations, EXACTLY as the program binds them — present only when declared, so
    # a week without them derives the very child request it always did. What they mean for each
    # meeting is the weekly kernel's derivation, never this function's.
    if entry.get(TIMING_KEY) is not None:
        child[TIMING_KEY] = [dict(a) for a in entry[TIMING_KEY]]
    return child


def _child_request_name(stem, week):
    return "%s.week-%02d.yml" % (stem, week)


def _classify_weeks(plan, schedule):
    """The complete inventory classification: every schedule week in exactly one disposition,
    derived from the schedule's own rows, the plan's per-week inputs, and the named human's
    explicit directives — and nothing else."""
    directives = {w["week"]: w for w in (plan.get("week_directives") or [])}
    inputs = {w["week"]: w for w in (plan.get("week_inputs") or [])}
    rows = {r.get("week"): r for r in (schedule.get("weeks") or [])}
    for wk in directives:
        if wk not in rows:
            _refuse("a directive names week %s, which the schedule does not carry" % wk)
    for wk in inputs:
        if wk not in rows:
            _refuse("week inputs name week %s, which the schedule does not carry" % wk)
    inventory = []
    for wk in sorted(rows):
        row = rows[wk]
        entry = {"week": wk, "start_date": str(row.get("start_date")),
                 "end_date": str(row.get("end_date"))}
        if "meetings" not in row:
            _refuse("the schedule's row for week %s carries no meetings key — 'this week does "
                    "not meet' and 'the schedule does not say' are different facts, and only "
                    "an explicit empty meeting list beside a no-class reason is the first"
                    % wk)
        meetings = row.get("meetings") or []
        no_class = row.get("no_class") or []
        if not meetings:
            if wk in directives:
                _refuse("week %s has no meetings and carries a directive — a no-meeting week "
                        "is no_instruction, never held or deferred" % wk)
            if wk in inputs:
                _refuse("week %s has no meetings and carries week inputs — no meeting means "
                        "no guide, and no inputs are collected for one" % wk)
            if not no_class:
                _refuse("the schedule's row for week %s declares neither a meeting nor a "
                        "no-class day — an empty week states its reasons or binds nothing"
                        % wk)
            entry["disposition"] = "no_instruction"
            entry["meeting_count"] = 0
            entry["reason"] = ("the schedule declares no meetings: "
                               + "; ".join(str(m.get("reason")) for m in no_class))
            inventory.append(entry)
            continue
        entry["meeting_count"] = len(meetings)
        if wk in directives:
            if (inputs.get(wk) or {}).get(TIMING_KEY) is not None:
                _refuse("week %s is %s by the named human's directive and its inputs declare "
                        "assessment time allocations — allocations bind only a week this program "
                        "produces, and they are refused rather than silently dropped; remove them "
                        "or produce the week under a new plan"
                        % (wk, "held" if directives[wk]["directive"] == "hold" else "deferred"))
            entry["disposition"] = directives[wk]["directive"]
            entry["reason"] = str(directives[wk]["reason"])
            inventory.append(entry)
            continue
        if wk not in inputs:
            _refuse("the plan does not say how week %s is covered — a meetings-bearing week "
                    "carries its own inputs or an explicit hold/defer directive with a reason"
                    % wk)
        w_in = inputs[wk]
        proj = w_in.get("assessment_projection") or {}
        if proj.get("status") == "absent" and proj.get("essential") is True:
            entry["disposition"] = "hold"
            entry["reason"] = ("the plan declares the assessment metadata essential for week "
                               "%s and the projection is absent: %s"
                               % (wk, proj.get("reason")))
            inventory.append(entry)
            continue
        entry["disposition"] = "produce"
        if w_in.get("theme"):
            entry["theme"] = str(w_in.get("theme"))
        entry["instructor_input"] = dict(w_in.get("instructor_input") or {})
        entry["assessment_projection"] = dict(proj)
        entry["public_course_members"] = list(w_in.get("public_course_members") or [])
        # CARRIED EXACTLY, and only when declared: an absent list stays absent, so a historical
        # week's entry — and the plan identity — is the one it always was
        if w_in.get(TIMING_KEY) is not None:
            entry[TIMING_KEY] = [dict(a) for a in w_in[TIMING_KEY]]
        inventory.append(entry)
    return inventory


def _require_program_activation(authority):
    """Require the exact owner-recorded Program selection bound by the child-plan epoch.

    The weekly child plans already bind one immutable epoch by path and digest. The Program uses
    that same recorded authority instead of inventing a second selector: the epoch must carry the
    closed Program block, its runbook and policy pins must validate, and its selected kernel version
    must be the version executing now. Selection still grants no plan approval or real-course run.
    """
    if not isinstance(authority, dict):
        _refuse("PROGRAM NOT SELECTED: the derived children bind no common owner epoch")
    ep = authority.get("epoch") or {}
    rel = str(ep.get("record") or "")
    sha = str(ep.get("sha256") or "")
    if not rel or not sha:
        _refuse("PROGRAM NOT SELECTED: the derived child authority names no epoch path and digest")
    epoch = wig._load_epoch(rel, sha, "the Program plan's recorded owner epoch")
    program_authority = epoch.get("program_authority")
    problems = wda.validate_program_authority(program_authority, root=wig.ROOT)
    if problems:
        _refuse("PROGRAM NOT SELECTED: the bound owner epoch carries no sound active Program "
                "authority: %s" % problems[0])
    selected = str(program_authority.get("kernel_version") or "")
    if selected != PROGRAM_KERNEL_VERSION:
        _refuse("STALE PROGRAM KERNEL: the owner epoch selects Program kernel %s and this runtime "
                "is %s" % (selected, PROGRAM_KERNEL_VERSION))
    return program_authority


def resolve_plan(plan, input_root, *, synthetic_export_evaluation=False):
    """Validate a request or resolved program plan against the world; return the resolved form.
    Idempotent: resolving a resolved plan reproduces it byte-for-byte, so digest equality is
    the material-drift measurement. Resolution WRITES NO COURSE OUTPUT — its only writes are
    the digest-scoped child working artifacts inside the session input root, through the weekly
    kernel's own immutable-artifact seam.

    `synthetic_export_evaluation` (CURR-ASSESSMENT-GUIDE-PROGRAM-TIMING-V01-001) is handed, unchanged,
    to the weekly kernel's own in-process seam for every child: it decides nothing here, and a
    week that binds no planning export resolves identically under either value."""
    already = plan.get("resolution") is not None
    base_errs = pplan.validate_record(plan, resolved=already)
    if base_errs:
        _refuse("the program plan does not validate: %s" % base_errs[0])
    # the closing check's own screen of the plan, asked here first (2026-12-16): a folder path in a
    # note, a reason or a theme used to be refused only after every week was made
    screen_errs = ppkg.plan_screen_problems({k: v for k, v in plan.items()
                                             if not str(k).startswith("_")}, "the program plan")
    if screen_errs:
        _refuse("the program plan could not be closed as written, so it stops here; reword each "
                "field named below and plan again:\n  - %s" % "\n  - ".join(screen_errs))

    course = plan.get("course") or {}
    sources = plan.get("sources") or {}
    syl = sources.get("official_syllabus") or {}
    syl_bytes = _bound(input_root, syl.get("path"), syl.get("sha256"),
                       "the official syllabus")
    try:
        syl_text = syl_bytes.decode("utf-8")
    except UnicodeDecodeError:
        _refuse("the official syllabus is not strict UTF-8")
    normalized = wig._normalize_ws(syl_text)
    ident = syl.get("identity") or {}
    ev = wig._normalize_ws(ident.get("evidence") or "")
    if ev and ev not in normalized:
        _refuse("SYLLABUS IDENTITY MISMATCH: the plan's syllabus identity quotes %r, which does "
                "not appear in the bound syllabus text" % ident.get("evidence"))
    for fact in syl.get("facts") or []:
        evidence = wig._normalize_ws(fact.get("evidence") or "")
        if evidence and evidence not in normalized:
            _refuse("SYLLABUS EVIDENCE MISMATCH: fact %r quotes %r, which does not appear in "
                    "the bound syllabus text" % (fact.get("fact_id"), fact.get("evidence")))
    cal = plan.get("term_calendar") or {}
    weeks_declared = cal.get("weeks_declared")
    supported = False
    for fact in cal.get("facts") or []:
        evidence = wig._normalize_ws(fact.get("evidence") or "")
        if evidence and evidence not in normalized:
            _refuse("TERM CALENDAR EVIDENCE MISMATCH: fact %r quotes %r, which does not appear "
                    "in the bound syllabus text — completeness is quote-evidenced, never "
                    "inferred" % (fact.get("fact_id"), fact.get("evidence")))
        if fact.get("kind") == "week_count" and \
                pplan.week_count_supported(weeks_declared, fact.get("evidence")):
            supported = True
    if not supported:
        _refuse("no week_count evidence states the declared count of %s weeks in a week "
                "context — the evidence must expressly support the expected contiguous 1..N "
                "inventory, and an unrelated numeral is not a week count" % weeks_declared)

    sched = sources.get("schedule_calendar") or {}
    sched_bytes = _bound(input_root, sched.get("path"), sched.get("sha256"),
                         "the schedule calendar")
    try:
        schedule = wig.load_schedule(sched_bytes, course_label=course.get("label"),
                                     term=course.get("term"),
                                     course_version=course.get("version"),
                                     offering=course.get("offering"))
    except wig.WeeklyInstructorGuideError as e:
        _refuse(str(e))
    declared_weeks = sorted(r.get("week") for r in (schedule.get("weeks") or []))
    if declared_weeks != list(range(1, int(weeks_declared) + 1)):
        _refuse("the schedule's week set %s does not equal the complete contiguous 1..%s "
                "inventory the syllabus evidences — a gap, extra, or renumbered week refuses "
                "before any child is derived" % (declared_weeks, weeks_declared))

    for m in (sources.get("public_course") or {}).get("members") or []:
        _bound(input_root, m.get("path"), m.get("sha256"),
               "public course member %r" % m.get("path"))

    if already:
        request_view = {k: v for k, v in plan.items()
                        if k not in ("week_inventory", "program_profile_epoch", "conflicts",
                                     "omissions", "resolution")}
        request_view["week_directives"] = [
            {"week": e["week"], "directive": e["disposition"], "reason": e["reason"]}
            for e in plan.get("week_inventory") or []
            if e.get("disposition") in ("hold", "defer")
            and "assessment metadata essential" not in str(e.get("reason"))]
        request_view["week_inputs"] = [
            {k: v for k, v in (
                ("week", e["week"]), ("theme", e.get("theme")),
                ("instructor_input", e.get("instructor_input")),
                ("assessment_projection", e.get("assessment_projection")),
                ("public_course_members", e.get("public_course_members")),
                (TIMING_KEY, e.get(TIMING_KEY)))
             if v is not None}
            for e in plan.get("week_inventory") or []
            if e.get("disposition") == "produce"]
        for e in plan.get("week_inventory") or []:
            reason = str(e.get("reason") or "")
            if e.get("disposition") == "hold" and "assessment metadata essential" in reason:
                proj_reason = reason.split("the projection is absent: ", 1)[-1]
                request_view["week_inputs"].append(
                    {"week": e["week"],
                     "instructor_input": {"path": "unused/held.yml", "sha256": "0" * 64},
                     "assessment_projection": {"status": "absent", "essential": True,
                                               "reason": proj_reason},
                     "public_course_members": ["unused/held.md"]})
        working = request_view
    else:
        working = plan
    inventory = _classify_weeks(working, schedule)
    produce_entries = [e for e in inventory if e["disposition"] == "produce"]
    if not produce_entries:
        _refuse("the inventory carries no produce week — a program that produces nothing is "
                "not a program")

    for e in produce_entries:
        _bound(input_root, e["instructor_input"].get("path"),
               e["instructor_input"].get("sha256"),
               "week %d instructor input" % e["week"])
        proj = e.get("assessment_projection") or {}
        if proj.get("status") == "available":
            _bound(input_root, proj.get("path"), proj.get("sha256"),
                   "week %d assessment projection" % e["week"])

    target_root = str(plan.get("target_root"))
    delivery = plan.get("delivery") or {}
    delivery_root = str(delivery.get("clean_pdf_root"))
    try:
        tproblems = wig._target_problems(target_root, input_root)
    except wig.WeeklyInstructorGuideError as e:
        _refuse(str(e))
    if tproblems:
        _refuse(tproblems[0])
    try:
        dproblems = wig._target_problems(delivery_root, input_root)
    except wig.WeeklyInstructorGuideError as e:
        _refuse(str(e))
    if dproblems:
        _refuse("delivery root: %s" % dproblems[0])
    if wig._paths_overlap(target_root, delivery_root):
        _refuse("the program target root and the delivery root overlap — the governed tree and "
                "the teacher-facing surface are distinct places")

    stem = _program_stem(plan.get("_source_path") or "program")
    authority_seen = None
    child_timing = {}
    for e in produce_entries:
        child_request = derive_child_plan(plan if not already else working, e)
        req_name = _child_request_name(stem, e["week"])
        req_path = os.path.join(input_root, req_name)
        try:
            wig._write_scoped(req_path, wig._dump_yaml(child_request))
            out = wig.prepare_plan(req_path, input_root,
                                   synthetic_export_evaluation=synthetic_export_evaluation)
        except wig.WeeklyInstructorGuideError as err:
            _refuse("week %d's child plan does not resolve through the weekly kernel: %s"
                    % (e["week"], err))
        child_resolved = wig._load_yaml(out["resolved"], "the resolved child plan")
        timing = _child_timing_view(child_resolved)
        if timing is not None:
            child_timing[e["week"]] = timing
        da = child_resolved.get("default_authority") or {}
        epoch_view = {"selector": da.get("selector"), "epoch": da.get("epoch")}
        if authority_seen is None:
            authority_seen = epoch_view
        elif authority_seen != epoch_view:
            _refuse("week %d resolved under a different weekly default authority than its "
                    "siblings — one program, one epoch, or the plan refuses" % e["week"])
        e["child"] = {
            "plan_id": child_resolved.get("plan_id"),
            "plan_ref": os.path.basename(out["resolved"]),
            "plan_digest": out["digest"],
            "target_rel": pplan.derived_target_rel(e["week"]),
            "delivery_dir_rel": pplan.expand_template(
                delivery.get("week_directory_template"), e["week"]),
            "delivery_pdf_rel": "%s/%s" % (
                pplan.expand_template(delivery.get("week_directory_template"), e["week"]),
                pplan.expand_template(delivery.get("pdf_filename_template"), e["week"])),
        }

    _require_program_activation(authority_seen)

    resolved = {k: v for k, v in plan.items() if not str(k).startswith("_")}
    for k in ("week_directives", "week_inputs", "declared_known_conflicts"):
        resolved.pop(k, None)
    resolved["week_inventory"] = inventory
    resolved["program_profile_epoch"] = authority_seen
    declared = list((plan.get("declared_known_conflicts")
                     if not already else plan.get("conflicts")) or [])
    resolved["conflicts"] = declared
    omissions = []
    for e in inventory:
        proj = e.get("assessment_projection") or {}
        if e["disposition"] == "produce" and proj.get("status") in ("not_applicable", "absent"):
            omissions.append({"what": "assessment planning metadata for week %d" % e["week"],
                              "reason": str(proj.get("reason") or "not provided")})
    resolved["omissions"] = omissions
    resolved["resolution"] = dict(pplan.RESOLUTION)

    errs = pplan.validate_record(resolved, resolved=True)
    if errs:
        _refuse("the resolved program plan does not validate: %s" % errs[0])
    round_trip = yaml.safe_load(wig._dump_yaml(resolved))
    if plan_digest(round_trip) != plan_digest(resolved):
        _refuse("the resolved program plan does not survive its own serialization round-trip")
    if already:
        original = {k: v for k, v in plan.items() if not str(k).startswith("_")}
        if plan_digest(original) != plan_digest(resolved):
            _refuse("MATERIAL DRIFT: re-resolving this resolved program plan produces a "
                    "different identity — a changed source, calendar, inventory, child, epoch, "
                    "target, or delivery takes a revised plan and a fresh approval")
    # IN MEMORY ONLY (an underscore key never joins the plan's identity or its emitted bytes):
    # each child's own derived timing, read back for the one summary's per-week disclosure
    resolved["_child_timing"] = child_timing
    return resolved


def _child_timing_view(child_resolved):
    """The structural view of ONE child's derived timing the program summary may disclose: each
    meeting's label and date, and per meeting with class time set aside, the number of planned
    sittings, their minutes, the handling minutes, and what remains of the meeting's stated
    length; plus how many graded items take no class time or carry no declared setting. It is
    read from the blocks the WEEKLY kernel derived — never re-derived — and it carries no
    assessment reference, label, or family, so nothing per-week is hoisted into the summary.
    None when the child derived neither block (every historical week)."""
    plans = child_resolved.get(wplan.TIMING_DERIVED_KEY)
    workload = child_resolved.get(wplan.WORKLOAD_DERIVED_KEY)
    if plans is None and workload is None:
        return None
    by_scope = {str(tp.get("scope_id")): tp for tp in (plans or []) if isinstance(tp, dict)}
    meetings = []
    for m in child_resolved.get("meeting_instances") or []:
        tp = by_scope.get(str(m.get("scope_id")))
        row = {"label": str(m.get("label")), "date": str(m.get("date"))}
        if tp is not None:
            rows = [a for a in (tp.get("allocations") or []) if isinstance(a, dict)]
            row.update({"sittings": len(rows),
                        "sitting_minutes": sum(int(a.get("sitting_minutes") or 0) for a in rows),
                        "handling_minutes": sum(int(a.get("transition_minutes") or 0)
                                                for a in rows),
                        "remaining_minutes": tp.get("remaining_minutes"),
                        "meeting_minutes": tp.get("meeting_minutes")})
        meetings.append(row)
    settings = [str(r.get("setting")) for r in (workload or []) if isinstance(r, dict)]
    return {"meetings": meetings,
            "out_of_class": settings.count("out_of_class"),
            "undeclared": settings.count("undeclared")}


# ---------------------------------------------------------------------------------------------------
# the plain-language summary and the one program approval
# ---------------------------------------------------------------------------------------------------

def _timing_disclosure_lines(timing):
    """The plain-language allocation EFFECT for one produce week, from its child's derived blocks
    (see _child_timing_view): per meeting, when class time is set aside and for how long, and
    what remains for teaching; then how much graded work takes no class time. Minutes, meeting
    names, and dates only — no assessment name, family, or identifier reaches the summary."""
    lines = []
    for m in timing.get("meetings") or []:
        when = "%s, %s" % (m["label"], m["date"])
        if "sittings" not in m:
            lines.append("  - %s: no class time is set aside for graded work." % when)
            continue
        what = ("one planned graded sitting" if m["sittings"] == 1
                else "%d planned graded sittings" % m["sittings"])
        handling = (", plus %d for handing out and collecting" % m["handling_minutes"]
                    if m["handling_minutes"] else "")
        lines.append("  - %s: %d minutes of class time set aside for %s%s; %d of the meeting's "
                     "%d minutes remain for teaching."
                     % (when, m["sitting_minutes"], what, handling, m["remaining_minutes"],
                        m["meeting_minutes"]))
    if timing.get("out_of_class"):
        lines.append("  - Outside class time: %d planned graded item(s) done outside class, "
                     "taking no class time." % timing["out_of_class"])
    if timing.get("undeclared"):
        lines.append("  - Setting not stated: %d planned graded item(s) whose setting the "
                     "assessment plan does not state, so no class time is set aside for them and "
                     "the teaching flow does not assume them." % timing["undeclared"])
    return lines


def approval_summary_text(resolved, child_timing=None):
    """The ONE plain-language program summary. `child_timing` (CURR-ASSESSMENT-GUIDE-PROGRAM-
    TIMING-V01-001) maps a produce week to its child's derived timing view; a week without one —
    every historical week — gains no line, so a summary without timing is byte-identical to the
    one this function always composed."""
    child_timing = child_timing or {}
    course = resolved.get("course") or {}
    inv = resolved.get("week_inventory") or []
    produce = [e for e in inv if e["disposition"] == "produce"]
    lines = []
    lines.append("# Instructor guide program plan - %s (%s)"
                 % (course.get("title"), course.get("term")))
    lines.append("")
    lines.append("This proposes the complete set of private weekly teaching guides for %s-%s "
                 "(%s): one guide and one clean teacher PDF for each teaching week below, "
                 "written for whoever teaches this course offering. Everything it creates is "
                 "private preparation material; nothing in it has been reviewed."
                 % (course.get("label"), course.get("offering"), course.get("term")))
    lines.append("")
    lines.append("## Every week, accounted for")
    lines.append("")
    for e in inv:
        wk = e["week"]
        if e["disposition"] == "produce":
            lines.append("- Week %d (%s to %s): a guide IS made - %d class meeting(s), one "
                         "teacher PDF saved into its own week-%02d folder."
                         % (wk, e["start_date"], e["end_date"], e["meeting_count"], wk))
            if wk in child_timing:
                lines.extend(_timing_disclosure_lines(child_timing[wk]))
        elif e["disposition"] == "no_instruction":
            lines.append("- Week %d (%s to %s): no guide - %s."
                         % (wk, e["start_date"], e["end_date"], e["reason"]))
        elif e["disposition"] == "hold":
            lines.append("- Week %d (%s to %s): held, no guide yet - %s."
                         % (wk, e["start_date"], e["end_date"], e["reason"]))
        else:
            lines.append("- Week %d (%s to %s): deliberately set aside - %s."
                         % (wk, e["start_date"], e["end_date"], e["reason"]))
    lines.append("")
    lines.append("- In all: %d guide(s) made now, %d week(s) with no class, %d held, %d set "
                 "aside. Making a held or set-aside week's guide later is a new plan and a "
                 "new question, never a quiet continuation."
                 % (len(produce),
                    sum(1 for e in inv if e["disposition"] == "no_instruction"),
                    sum(1 for e in inv if e["disposition"] == "hold"),
                    sum(1 for e in inv if e["disposition"] == "defer")))
    lines.append("")
    lines.append("## Where each part comes from")
    lines.append("")
    syl = (resolved.get("sources") or {}).get("official_syllabus") or {}
    sched = (resolved.get("sources") or {}).get("schedule_calendar") or {}
    # THE WEEK-COUNT EVIDENCE, SHOWN LITERALLY (V01-002 repair G). The earlier summary said the
    # syllabus's words "are quoted for both" while reproducing neither; a summary must be
    # literally true. The bound week-count passage now appears verbatim.
    count_evidence = ""
    for fact in ((resolved.get("term_calendar") or {}).get("facts") or []):
        if fact.get("kind") == "week_count":
            count_evidence = str(fact.get("evidence") or "").strip()
            break
    lines.append("- The official syllabus (fingerprint %s) decides the course's obligations "
                 "and how many weeks the term runs. Its own week-count wording, bound "
                 "word-for-word into this plan, is: \"%s\"."
                 % (str(syl.get("sha256") or "")[:8], count_evidence))
    lines.append("- The course calendar (fingerprint %s) decides every date and meeting; the "
                 "week list above is read from it, never assumed."
                 % str(sched.get("sha256") or "")[:8])
    lines.append("- Your own recorded teaching decisions, one separate record for each "
                 "teaching week, each carrying your own privacy statement.")
    lines.append("- Public course pages supply what is taught; graded-work planning details "
                 "are used only where a week's own summary provides them, and their absence "
                 "is said plainly, never guessed around.")
    if child_timing:
        lines.append("- Where a week sets class time aside for graded work, the minutes are the "
                     "planned lengths the approved assessment plan gives for that week, placed "
                     "on the course calendar: planned lengths, not measured times. A set-aside "
                     "time that disagreed with a planned length would have stopped this plan "
                     "rather than being adjusted. Which graded work each set-aside time belongs "
                     "to is named inside that week's own guide, never gathered into one "
                     "course-wide list here.")
    lines.append("")
    lines.append("## What one decision creates")
    lines.append("")
    folder = os.path.basename(str(resolved.get("target_root") or "").rstrip("/\\"))
    droot = os.path.basename(str(((resolved.get("delivery") or {})
                                  .get("clean_pdf_root")) or "").rstrip("/\\"))
    lines.append("- One private working folder, \"%s\", holding each week's full working set "
                 "and the program's own records." % folder)
    lines.append("- One clean teacher PDF per teaching week, each in its own week folder "
                 "under \"%s\", and nothing else there." % droot)
    lines.append("- The same single decision covers later same-week touch-ups, fresh PDFs, "
                 "exact reconstruction of a lost week, and tidy-up after an interruption. "
                 "Changing the course materials, the calendar, any week's coverage, or "
                 "either location is a new plan and a new question.")
    lines.append("")
    lines.append("## What this does not create or allow")
    lines.append("")
    lines.append("- Nothing public, nothing posted, nothing sent to anyone, and nothing "
                 "graded: no quiz or exam content, no scoring material, and no access to any "
                 "of it.")
    lines.append("- No bound course booklet: each week stands alone, on purpose.")
    lines.append("- Saying yes does not accept the teaching content itself, and it does not "
                 "put this course, or any course, into real use: every one of those stays "
                 "your own separate decision.")
    lines.append("")
    if str(resolved.get("notes_for_reviewer") or "").strip():
        lines.append(str(resolved.get("notes_for_reviewer")).strip())
        lines.append("")
    lines.append(APPROVAL_QUESTION)
    text = "\n".join(lines) + "\n"

    masked = text.replace(str(resolved.get("target_root") or ""),
                          "(the private working folder)")
    masked = masked.replace(str(((resolved.get("delivery") or {})
                                 .get("clean_pdf_root")) or ""), "(the private PDF folder)")
    hit = adc.machine_term_match(masked, exempt=("approval",))
    if hit:
        _refuse("the composed program summary carries machine vocabulary (%r) and is refused "
                "rather than shown" % hit)
    questions = [ln for ln in text.split("\n")
                 if ln.strip().endswith("?") and not ln.strip().startswith(("-", "*"))]
    if questions != [APPROVAL_QUESTION]:
        _refuse("the composed program summary must ask exactly one question, the program "
                "approval question")
    return text


def _approval_template_record(resolved, digest):
    course = resolved.get("course") or {}
    return {
        "schema_type": pappr.SCHEMA,
        "template_note": "UNFILLED TEMPLATE - the human-authority fields below are deliberately "
                         "blank; the recording interface refuses this record as an approval",
        "approval_id": _approval_id_for(resolved.get("program_id"), digest),
        "course_title": course.get("title"),
        "term_label": course.get("term"),
        "plan_digest": digest,
        "summary_ref": "program_approval_summary.%s.md" % digest[:12],
        "target_root": resolved.get("target_root"),
        "delivery_root": (resolved.get("delivery") or {}).get("clean_pdf_root"),
        "approved_by": "",
        "approved_on": "",
        "response": "",
        "approval_question": APPROVAL_QUESTION,
        "scope": pappr.SCOPE,
    }


def _approval_id_for(program_id, digest):
    stem = re.sub(r"^igpp-", "", str(program_id))[:60]
    aid = "igpa-%s-%s" % (stem, digest[:8])
    if not prr.APPROVAL_ID_RX.match(aid):
        _refuse("the derived program approval id %r is outside the vocabulary" % aid)
    return aid


def prepare_plan(plan_path, input_root, *, synthetic_export_evaluation=False):
    plan = load_plan(plan_path)
    resolved = resolve_plan(plan, input_root,
                            synthetic_export_evaluation=synthetic_export_evaluation)
    emit = {k: v for k, v in resolved.items() if not str(k).startswith("_")}
    digest = plan_digest(emit)
    stem = _program_stem(plan_path)
    d12 = digest[:12]
    resolved_name = "%s.resolved.%s.yml" % (stem, d12)
    resolved_path = os.path.join(input_root, resolved_name)
    try:
        wig._write_scoped(resolved_path, wig._dump_yaml(emit))
    except wig.WeeklyInstructorGuideError as e:
        _refuse(str(e))
    reread = load_plan(resolved_path)
    if plan_digest({k: v for k, v in reread.items()
                    if not str(k).startswith("_")}) != digest:
        _refuse("the emitted resolved program plan re-reads with a different identity")
    summary = approval_summary_text(emit, child_timing=resolved.get("_child_timing"))
    summary_path = os.path.join(input_root, "program_approval_summary.%s.md" % d12)
    try:
        wig._write_scoped(summary_path, summary)
        template = _approval_template_record(emit, digest)
        template["plan_ref"] = resolved_name
        template_path = os.path.join(input_root, "program_approval_template.%s.yml" % d12)
        wig._write_scoped(template_path, wig._dump_yaml(template))
    except wig.WeeklyInstructorGuideError as e:
        _refuse(str(e))
    return {"resolved": resolved_path, "summary": summary_path, "template": template_path,
            "digest": digest}


def record_approval(resolved_plan_path, input_root, approved_by, response,
                    approved_on=None, recorded_by=DEFAULT_RECORDER,
                    decision_source="direct_human_approval", response_verbatim=None,
                    basis=None, *, synthetic_export_evaluation=False):
    """RECORD an affirmative decision a named human already made. This interface never decides,
    infers, defaults, or auto-confirms one; any response other than the exact affirmative
    refuses and writes nothing."""
    plan = load_plan(resolved_plan_path)
    resolved = resolve_plan(plan, input_root,
                            synthetic_export_evaluation=synthetic_export_evaluation)
    emit = {k: v for k, v in resolved.items() if not str(k).startswith("_")}
    digest = plan_digest(emit)
    name = os.path.basename(resolved_plan_path)
    if not name.endswith(".resolved.%s.yml" % digest[:12]):
        _refuse("the approval seam takes the RESOLVED digest-scoped program plan; %r does not "
                "carry the digest scope %s" % (name, digest[:12]))
    if resolved.get("unresolved_blockers"):
        _refuse("the program plan carries unresolved blockers and cannot be approved: %s"
                % resolved["unresolved_blockers"][0])
    if str(response) != pappr.RESPONSE:
        _refuse("the response %r is not the exact affirmative %r; declining or requesting "
                "changes creates no approval, no projection, and no production state — "
                "NOTHING was recorded" % (response, pappr.RESPONSE))
    summary_name = "program_approval_summary.%s.md" % digest[:12]
    summary_path = os.path.join(input_root, summary_name)
    _assert_ancestry(input_root, "the program input root")
    if _chain_kind(input_root, summary_name,
                   "the digest-scoped program summary") == "absent":
        _refuse("the digest-scoped program summary the human read is not beside the plan")
    summary_sha = wig._sha256_bytes(_guarded_read(input_root, summary_name,
                                                  "the digest-scoped program summary"))
    course = emit.get("course") or {}
    record = {
        "schema_type": pappr.SCHEMA,
        "approval_id": _approval_id_for(emit.get("program_id"), digest),
        "course_title": course.get("title"),
        "term_label": course.get("term"),
        "plan_ref": name,
        "plan_digest": digest,
        "summary_ref": os.path.basename(summary_path),
        "summary_sha256": summary_sha,
        "target_root": emit.get("target_root"),
        "delivery_root": (emit.get("delivery") or {}).get("clean_pdf_root"),
        "approved_by": str(approved_by),
        "recorded_by": str(recorded_by),
        "approved_on": str(approved_on or wig._today()),
        "decision_source": str(decision_source),
        "approval_question": APPROVAL_QUESTION,
        "response": pappr.RESPONSE,
        "scope": pappr.SCOPE,
        "covers": list(pappr.COVERS),
        "grants_no_authority": {k: False for k in pappr.NO_AUTHORITY_KEYS},
    }
    if response_verbatim:
        record["response_verbatim"] = str(response_verbatim)
    if basis:
        record["basis"] = str(basis)
    errs = pappr.validate_approval(record) or ppkg.approval_screen_problems(record, "the approval")
    if errs:
        _refuse("the program approval record does not validate and was not written: %s"
                % errs[0])
    approval_name = "program_approval.%s.yml" % digest[:12]
    path = os.path.join(input_root, approval_name)
    if _chain_kind(input_root, approval_name, "the program approval path") != "absent":
        _refuse("a program approval already stands at %s — an approval is never rewritten"
                % path)
    wig._write_atomic(path, wig._dump_yaml(record))
    return path


def load_approval(path):
    d = _classified_load(path, "the program approval")
    errs = pappr.validate_approval(d)
    if errs:
        _refuse("the program approval does not validate: %s" % errs[0])
    d["_source_path"] = os.path.abspath(path).replace("\\", "/")
    return d


def _approval_problems(approval, emit, input_root):
    problems = []
    digest = plan_digest(emit)
    if approval.get("revoked"):
        problems.append("the program approval is revoked — a revoked decision authorizes "
                        "nothing; already-recorded child approvals keep their own standing "
                        "and are revoked individually")
    if approval.get("plan_digest") != digest:
        problems.append("MATERIAL DRIFT: the program approval binds plan digest %s.. and the "
                        "resolved plan digests to %s.. — a material program change takes a "
                        "revised plan, a fresh approval, and a new target"
                        % (str(approval.get("plan_digest"))[:12], digest[:12]))
    if str(approval.get("target_root")) != str(emit.get("target_root")):
        problems.append("the program approval binds target %r and the plan names %r"
                        % (approval.get("target_root"), emit.get("target_root")))
    if str(approval.get("delivery_root")) != \
            str((emit.get("delivery") or {}).get("clean_pdf_root")):
        problems.append("the program approval binds delivery root %r and the plan names %r"
                        % (approval.get("delivery_root"),
                           (emit.get("delivery") or {}).get("clean_pdf_root")))
    summary_rel = str(approval.get("summary_ref") or "")
    try:
        kind = _chain_kind(input_root, summary_rel, "the bound program summary")
    except InstructorGuideProgramError as e:
        kind = None
        problems.append(str(e))
    if kind is not None and kind != "file":
        problems.append("the bound program summary %r is not beside the plan"
                        % approval.get("summary_ref"))
    elif kind == "file":
        raw = _guarded_read(input_root, summary_rel, "the bound program summary")
        if wig._sha256_bytes(raw) != approval.get("summary_sha256"):
            problems.append("the program summary the human read no longer hashes to the "
                            "approval's binding — a changed summary is a changed decision")
    return problems


def _verify_world(plan_path, approval_path, input_root, *, synthetic_export_evaluation=False):
    plan = load_plan(plan_path)
    resolved = resolve_plan(plan, input_root,
                            synthetic_export_evaluation=synthetic_export_evaluation)
    emit = {k: v for k, v in resolved.items() if not str(k).startswith("_")}
    digest = plan_digest(emit)
    approval = load_approval(approval_path)
    if str(approval.get("plan_ref")) != os.path.basename(plan_path):
        _refuse("the program approval binds plan_ref %r and this seam was given %r"
                % (approval.get("plan_ref"), os.path.basename(plan_path)))
    problems = _approval_problems(approval, emit, input_root)
    if problems:
        _refuse(problems[0])
    return emit, approval, digest


# ---------------------------------------------------------------------------------------------------
# REPAIR C — the exact marker transaction: intended bytes, durable attempt binding, seam rechecks
# ---------------------------------------------------------------------------------------------------

def _marker_path(target):
    return os.path.join(target, MARKER_REL)


def _compose_marker(target, approval, digest, started):
    return {"schema_type": prr.MARKER_SCHEMA,
            "approval_id": approval.get("approval_id"),
            "plan_digest": digest,
            "target_root": target.replace("\\", "/"),
            "records_staging": STAGING_REL.replace("\\", "/"),
            "pid": os.getpid(),
            "started": started,
            "meaning": prr.MARKER_MEANING}


def _write_marker(target, approval, digest, when=None):
    """Compose once, serialize once, digest the INTENDED bytes, write exactly those bytes
    atomically, then reclassify and verify the standing bytes — the weekly kernel's own
    compose-serialize-precompute-write-verify seam, reused rather than reimplemented. Returns
    the intended-byte digest, which the attempt's start event durably binds."""
    marker = _compose_marker(target, approval, digest, wig._now(when))
    path = _marker_path(target)
    _assert_ancestry(target, "the program target")
    kind = _chain_kind(target, MARKER_REL, "the incompleteness marker path")
    if kind != "absent":
        _refuse("STOP AND FLAG: the incompleteness marker path already stands as %s — a new "
                "marker is written into an absent path or not at all" % kind)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    try:
        return wig._write_exact_record(path, marker, "the incompleteness marker")
    except wig.WeeklyInstructorGuideError as e:
        _refuse(str(e))


def _read_marker(target, approval, digest):
    """Read the standing marker under the canonical chain guard. Returns (marker, raw_sha) or
    (None, None) when the path is classified absent. Foreign, malformed, or drifted markers
    refuse without touching the target."""
    kind = _chain_kind(target, MARKER_REL, "the incompleteness marker")
    if kind == "absent":
        return None, None
    if kind != "file":
        _refuse("STOP AND FLAG: the incompleteness marker stands as %s — a link-backed, "
                "special, or wrong-kind marker refuses without deletion and without a "
                "fabricated terminal" % kind)
    raw = _guarded_read(target, MARKER_REL, "the incompleteness marker")
    try:
        marker = yaml.safe_load(raw.decode("utf-8"))
    except (yaml.YAMLError, UnicodeDecodeError):
        _refuse("STOP AND FLAG: the incompleteness marker at %s does not parse — a malformed "
                "marker refuses without touching the target" % _marker_path(target))
    errs = prr.validate_marker(marker, approval_id=approval.get("approval_id"),
                               plan_digest=digest)
    if errs:
        _refuse("STOP AND FLAG: the incompleteness marker at %s does not corroborate this "
                "approval (%s) — a foreign, malformed, or drifted marker refuses without "
                "touching the target" % (_marker_path(target), errs[0]))
    if not _same_path(marker.get("target_root"), target):
        _refuse("STOP AND FLAG: the incompleteness marker names target %r, not %r"
                % (marker.get("target_root"), target))
    return marker, wig._sha256_bytes(raw)


def _same_path(a, b):
    return (os.path.normcase(os.path.abspath(str(a or ""))) ==
            os.path.normcase(os.path.abspath(str(b or ""))))


def _recheck_marker(target, approval, digest, marker_sha, what):
    """The V01-002 seam recheck: complete chain, exact kind, exact BYTES against the digest the
    attempt durably bound — immediately before every child act, before parent staging and
    promotion, and immediately before the shed's unlink."""
    marker, raw_sha = _read_marker(target, approval, digest)
    if marker is None:
        _refuse("STOP AND FLAG: the incompleteness marker vanished %s — the world is not "
                "uniquely explainable and a human inspects it" % what)
    if raw_sha != marker_sha:
        _refuse("STOP AND FLAG: the incompleteness marker does not stand as the exact bytes "
                "this attempt bound (%s.. vs bound %s..) %s — a rewritten marker carries no "
                "authority, nothing is deleted, and no terminal is fabricated"
                % (raw_sha[:12], str(marker_sha)[:12], what))
    return marker


def _marker_binding_for(ledger, marker_sha):
    """The durable attempt binding: the most recent program_attempt_started whose marker_sha256
    equals the standing marker's exact bytes. None when no attempt ever bound this marker."""
    for e in reversed(ledger.get("events") or []):
        if e.get("event") == "program_attempt_started" and \
                e.get("marker_sha256") == marker_sha:
            return e
    return None


def _shed_marker(target, approval, digest, marker_sha):
    """Shed ONLY against the retained expected digest: recheck, fire the inert hook, then
    reclassify and re-read immediately before the unlink."""
    _recheck_marker(target, approval, digest, marker_sha, "at the shed's identity check")
    if _BEFORE_MARKER_SHED[0] is not None:
        _BEFORE_MARKER_SHED[0](_marker_path(target))
    _recheck_marker(target, approval, digest, marker_sha,
                    "immediately before the shed's unlink")
    os.unlink(_marker_path(target))


def _dangling_run(ledger):
    runs = {}
    order = []
    for e in ledger.get("events") or []:
        rid = str(e.get("run_id") or "")
        if rid not in runs:
            order.append(rid)
        runs.setdefault(rid, []).append(e)
    if not order:
        return None
    last = runs[order[-1]]
    started = any(e.get("event") == "program_attempt_started" for e in last)
    terminated = any(e.get("event") in prr.TERMINAL_EVENTS for e in last)
    return order[-1] if (started and not terminated) else None


def _started_event(ledger, run_id):
    for e in ledger.get("events") or []:
        if e.get("run_id") == run_id and e.get("event") == "program_attempt_started":
            return e
    return None


def _settle_dangling_run(aid, ledger, when):
    rid = _dangling_run(ledger)
    if rid is None:
        return None
    _append_event(aid, {"event": "program_attempt_failed", "run_id": rid,
                        "at": wig._now(when),
                        "detail": "the attempt was interrupted before its terminal; settled "
                                  "at re-entry from the standing evidence, and the next "
                                  "attempt resumes rather than regenerates"})
    return rid


# ---------------------------------------------------------------------------------------------------
# production — marker first, children serial in week order, records last, marker removed last
# ---------------------------------------------------------------------------------------------------

def _program_authority_block(approval, week):
    return {
        "program_approval_ref": os.path.basename(str(approval.get("_source_path") or "")),
        "program_approval_id": approval.get("approval_id"),
        "program_plan_digest": approval.get("plan_digest"),
        "program_summary_ref": approval.get("summary_ref"),
        "program_summary_sha256": approval.get("summary_sha256"),
        "week": int(week),
    }


def _reread_program_authority(approval_path, emit, input_root):
    """THE PROJECTION INVARIANT'S TEETH: the program approval and its bound summary are re-read
    FRESH FROM DISK before every child act; a drifted, foreign, or revoked authority refuses
    before that act happens."""
    approval = load_approval(approval_path)
    problems = _approval_problems(approval, emit, input_root)
    if problems:
        _refuse(problems[0])
    return approval


def _verify_projected_child_approval(child_approval_path, approval, week):
    try:
        child = wig.load_approval(child_approval_path)
    except wig.WeeklyInstructorGuideError as e:
        _refuse(str(e))
    if child.get("decision_source") != wappr.PROGRAM_PROJECTION_SOURCE:
        _refuse("STOP AND FLAG: the standing child approval for week %d is not a program "
                "projection — a foreign approval is never adopted into a program" % week)
    pa = child.get("program_authority") or {}
    want = _program_authority_block(approval, week)
    if pa != want:
        _refuse("STOP AND FLAG: the standing child approval for week %d binds a different "
                "program authority than this recorded program approval — a foreign or edited "
                "projection refuses" % week)
    if str(child.get("approved_by")) != str(approval.get("approved_by")):
        _refuse("STOP AND FLAG: the standing child approval for week %d names a different "
                "approver than the program approval it claims to project" % week)
    return child


def _records_complete(target):
    """REPAIR B: classified, never merely isfile'd. True only when every parent record stands
    as an ordinary regular file under an ancestry-clean chain."""
    for name in ppkg.RECORD_NAMES:
        rel = os.path.join(RECORDS_REL, name)
        if _chain_kind(target, rel, "the parent record %s" % name) != "file":
            return False
    return True


def _load_documents(documents_path, input_root, emit):
    manifest = _classified_load(documents_path, "the documents manifest")
    errs = pdocs.validate_record(manifest)
    if errs:
        _refuse("the documents manifest does not validate: %s" % errs[0])
    digest = plan_digest(emit)
    if manifest.get("program_plan_digest") != digest:
        _refuse("the documents manifest binds program plan digest %s.. and the resolved plan "
                "digests to %s.." % (str(manifest.get("program_plan_digest"))[:12],
                                     digest[:12]))
    produce = {e["week"]: e for e in emit.get("week_inventory") or []
               if e.get("disposition") == "produce"}
    entries = {e["week"]: e for e in manifest.get("entries") or []}
    if sorted(entries) != sorted(produce):
        _refuse("the documents manifest covers weeks %s and the approved plan produces %s — "
                "one document per produce week, exactly" % (sorted(entries), sorted(produce)))
    for wk, e in sorted(entries.items()):
        if e.get("child_plan_digest") != produce[wk]["child"]["plan_digest"]:
            _refuse("the documents manifest binds week %d to child digest %s.. and the "
                    "approved plan binds %s.." % (wk, str(e.get("child_plan_digest"))[:12],
                                                  produce[wk]["child"]["plan_digest"][:12]))
        _bound(input_root, e.get("path"), e.get("sha256"),
               "week %d document record" % wk)
    return entries


def _compose_manifest(emit, approval, observations):
    inv = emit.get("week_inventory") or []
    weeks = []
    counts = {"produce": 0, "no_instruction": 0, "hold": 0, "defer": 0}
    for e in inv:
        disp = e["disposition"]
        counts[disp] += 1
        row = {"week": e["week"], "disposition": disp, "outcome": ppkg.OUTCOME_FOR[disp],
               "meeting_count": e["meeting_count"]}
        if disp == "produce":
            obs = observations[e["week"]]
            row["child"] = {"plan_id": e["child"]["plan_id"],
                            "plan_ref": e["child"]["plan_ref"],
                            "plan_digest": e["child"]["plan_digest"],
                            "approval_id": obs["approval_id"],
                            "target_rel": e["child"]["target_rel"],
                            "delivery_dir_rel": e["child"]["delivery_dir_rel"],
                            "delivery_pdf_rel": e["child"]["delivery_pdf_rel"],
                            "observed_at_completion": {
                                "receipt_sha256": obs["receipt_sha256"],
                                "governed_digest": obs["governed_digest"],
                                "pdf_sha256": obs["pdf_sha256"],
                                "delivered_pdf_sha256": obs["delivered_pdf_sha256"],
                                "revision_seq": obs["revision_seq"]}}
        else:
            row["reason"] = e["reason"]
        weeks.append(row)
    return {"schema_type": ppkg.MANIFEST_SCHEMA,
            "program_kernel_version": PROGRAM_KERNEL_VERSION,
            "approval_id": approval.get("approval_id"),
            "plan_digest": approval.get("plan_digest"),
            "counts": counts, "weeks": weeks}


def _observe_child(emit, target, delivery_root, entry, child_approval_id):
    """REPAIR F: the child is bound through its CANONICAL receipt — ancestry-clean, ordinary,
    validated by the weekly family's OWN receipt validator with the exact expected child
    target, then bound to the expected plan digest, projected approval id, and derived
    delivery destination — and only then hashed and retained.

    THE EXPECTED TARGET IS THE PLAN'S OWN SPELLING (V01-002 authorized correction): the child
    receipt records the target exactly as the child plan declared it — the forward-slash
    spelling derive_child_plan composed from the program plan's own target_root — and the
    weekly receipt authority compares raw strings by design. The one canonical derivation is
    the package checker's own helper; an os.path re-spelling here measured a different string
    than the real binding."""
    child_rel = entry["child"]["target_rel"].replace("/", os.sep)
    receipt_rel = os.path.join(child_rel, CHILD_RECEIPT_REL)
    raw = _guarded_read(target, receipt_rel, "week %d's canonical receipt" % entry["week"])
    try:
        receipt = yaml.safe_load(raw.decode("utf-8"))
    except (yaml.YAMLError, UnicodeDecodeError):
        _refuse("STOP AND FLAG: week %d's canonical receipt does not parse" % entry["week"])
    errs = wrr.validate_receipt(
        receipt,
        expected_target=ppkg._expected_child_target(emit, entry["child"]["target_rel"]))
    if errs:
        _refuse("STOP AND FLAG: week %d's canonical receipt does not validate under the weekly "
                "family's own receipt authority: %s" % (entry["week"], errs[0]))
    if receipt.get("approval_id") != child_approval_id or \
            receipt.get("plan_digest") != entry["child"]["plan_digest"]:
        _refuse("STOP AND FLAG: week %d's standing receipt binds a different approval or plan "
                "than this program approved" % entry["week"])
    expected_delivery = os.path.join(delivery_root,
                                     *entry["child"]["delivery_pdf_rel"].split("/"))
    if not _same_path(receipt.get("delivery_pdf_target"), expected_delivery):
        _refuse("STOP AND FLAG: week %d's receipt binds delivery target %r, not the derived "
                "%r" % (entry["week"], receipt.get("delivery_pdf_target"), expected_delivery))
    delivered_rel = entry["child"]["delivery_pdf_rel"].replace("/", os.sep)
    delivered_raw = _guarded_read(delivery_root, delivered_rel,
                                  "week %d's delivered clean PDF" % entry["week"])
    return {"approval_id": child_approval_id,
            "receipt_sha256": wig._sha256_bytes(raw),
            "governed_digest": receipt.get("governed_digest"),
            "pdf_sha256": receipt.get("pdf_sha256"),
            "delivered_pdf_sha256": wig._sha256_bytes(delivered_raw),
            "revision_seq": receipt.get("revision_seq")}


# ---------------------------------------------------------------------------------------------------
# REPAIR D — nondestructive, exact parent staging: intended bytes first, subset resume, one rename
# ---------------------------------------------------------------------------------------------------

def _compose_parent_records(emit, approval, manifest, marker):
    """The five intended parent records, composed DETERMINISTICALLY before anything is written.
    The receipt's produced_on derives from the marker's own started authority — fixed by the
    exact marker the attempt bound — so a retry after a crash composes the identical bytes
    rather than a wall-clock variant."""
    frozen_approval = {k: v for k, v in approval.items() if not str(k).startswith("_")}
    manifest_text = wig._dump_yaml(manifest)
    receipt = {"schema_type": prr.RECEIPT_SCHEMA,
               "program_kernel_version": PROGRAM_KERNEL_VERSION,
               "approval_id": approval.get("approval_id"),
               "plan_ref": approval.get("plan_ref"),
               "plan_digest": approval.get("plan_digest"),
               "produced_on": str(marker.get("started"))[:10],
               "manifest_sha256": wig._sha256_bytes(manifest_text.encode("utf-8")),
               "checks": ["check:instructor_guide_program_plan_structure",
                          "check:instructor_guide_program_approval_structure",
                          "check:instructor_guide_program_documents",
                          "check:instructor_guide_program_runtime_records",
                          "check:instructor_guide_program_package"]}
    errs = prr.validate_receipt(receipt, approval_id=approval.get("approval_id"),
                                plan_digest=approval.get("plan_digest"))
    if errs:
        _refuse("the program receipt does not validate and was not staged: %s" % errs[0])
    receipt_text = wig._dump_yaml(receipt)
    intended = {
        "approved_program_plan.yml": wig._dump_yaml(emit).encode("utf-8"),
        "program_approval_record.yml": wig._dump_yaml(frozen_approval).encode("utf-8"),
        "program_manifest.yml": manifest_text.encode("utf-8"),
        "program_receipt.yml": receipt_text.encode("utf-8"),
        "program_run_report.md":
            ppkg.compose_program_report(emit, manifest).encode("utf-8"),
    }
    return intended


def _stage_and_promote(target, intended, fail_point=None):
    """NONDESTRUCTIVE AND EXACT: no rmtree, no recursive deletion, no overwrite, ever. A
    standing staging is resumed only when it is an ancestry-clean ordinary directory whose
    members are an exact byte-subset of the intended map; anything unexpected refuses with
    every standing byte preserved. The records destination is proven ABSENT through the
    canonical classification before the one atomic rename."""
    staging = os.path.join(target, STAGING_REL)
    kind = _chain_kind(target, STAGING_REL, "the records staging")
    if kind == "absent":
        os.makedirs(staging)
    elif kind == "dir":
        _assert_ancestry(staging, "the records staging")
        for name in sorted(os.listdir(staging)):
            if name not in intended:
                _refuse("STOP AND FLAG: the records staging carries the unexpected member %r — "
                        "a foreign staging refuses with every standing byte preserved; nothing "
                        "was deleted" % name)
            mkind = _chain_kind(staging, name, "the staged record %s" % name)
            if mkind != "file":
                _refuse("STOP AND FLAG: the staged record %s stands as %s — a link-backed, "
                        "special, directory-valued, or wrong-kind member refuses with every "
                        "standing byte preserved" % (name, mkind))
            with open(os.path.join(staging, name), "rb") as fh:
                standing = fh.read()
            if standing != intended[name]:
                _refuse("STOP AND FLAG: the staged record %s does not stand as its exact "
                        "intended bytes — a changed member refuses with every standing byte "
                        "preserved; nothing was deleted or overwritten" % name)
    else:
        _refuse("STOP AND FLAG: the records staging stands as %s — it refuses with every "
                "standing byte preserved" % kind)
    for name, data in intended.items():
        path = os.path.join(staging, name)
        if _chain_kind(staging, name, "the staged record %s" % name) == "absent":
            wig._write_atomic(path, data.decode("utf-8"))
        with open(path, "rb") as fh:
            if fh.read() != data:
                _refuse("STOP AND FLAG: the staged record %s does not verify as its intended "
                        "bytes after writing" % name)
    for name in intended:
        if _chain_kind(staging, name, "the staged record %s" % name) != "file":
            _refuse("STOP AND FLAG: the complete staged set does not stand — %s is missing"
                    % name)
    _maybe_fail(fail_point, "after_staging_write_before_promote")
    dest_kind = _chain_kind(target, RECORDS_REL, "the records destination")
    if dest_kind != "absent":
        _refuse("STOP AND FLAG: the records destination already stands as %s at promotion "
                "time — a standing records path is never overwritten or replaced; settlement "
                "recognizes a complete program, it never re-promotes one" % dest_kind)
    os.rename(staging, os.path.join(target, RECORDS_REL))
    manifest_sha = wig._sha256_bytes(intended["program_manifest.yml"])
    receipt_sha = wig._sha256_bytes(intended["program_receipt.yml"])
    return manifest_sha, receipt_sha


# ---------------------------------------------------------------------------------------------------
# REPAIR E — the one contextual completed-program verifier
# ---------------------------------------------------------------------------------------------------

def _verify_completed_program(target, emit, approval, ledger, allow_marker=False,
                              require_terminal=False):
    """THE canonical completed-program verifier: internal package validity PLUS exact current
    context PLUS the TERMINAL context (V01-002 review repair). Used by recognition,
    missing-terminal settlement, marker-standing settlement, and the report. A complete,
    internally valid program belonging to a DIFFERENT current plan or approval refuses here —
    with no event appended and no byte changed.

    Terminal context, owned HERE and nowhere else: the verifier locates the ledger's standing
    `program_produced` terminal. When one stands, BOTH its bound digests must equal the
    standing records' — a mismatch refuses in every mode. With `require_terminal` (recognition
    and the report), a terminal-less tree also refuses: those seams never explain a completed
    tree themselves. The two settlement seams pass `require_terminal=False` and keep their own
    explicitly distinct recovery rules — missing-terminal settlement settles ONLY onto the
    exact dangling marker-bound attempt, and marker-standing settlement settles ONLY through
    the marker's own durable binding. Returns (manifest_sha, receipt_sha, terminal)."""
    digest = plan_digest(emit)
    problems = ppkg.validate_path(target, allow_incomplete_marker=allow_marker)
    if problems:
        _refuse("STOP AND FLAG: the standing program does not validate (%s) — it is never "
                "adopted and never repaired" % problems[0])
    records_rel = RECORDS_REL
    frozen_plan_raw = _guarded_read(target, os.path.join(records_rel,
                                                         "approved_program_plan.yml"),
                                    "the frozen program plan")
    frozen_plan = yaml.safe_load(frozen_plan_raw.decode("utf-8"))
    if plan_digest(frozen_plan) != digest:
        _refuse("STOP AND FLAG: the standing program was produced under a DIFFERENT plan "
                "(frozen %s.., current %s..) — an internally valid program belonging to "
                "another decision is never recognized, settled, or reported as this one; no "
                "event was appended and no byte was changed"
                % (plan_digest(frozen_plan)[:12], digest[:12]))
    frozen_approval_raw = _guarded_read(target, os.path.join(records_rel,
                                                             "program_approval_record.yml"),
                                        "the frozen program approval")
    frozen_approval = yaml.safe_load(frozen_approval_raw.decode("utf-8"))
    current_view = {k: v for k, v in approval.items() if not str(k).startswith("_")}
    if frozen_approval != current_view:
        _refuse("STOP AND FLAG: the standing program's frozen approval does not equal the "
                "current approval record exactly — a different decision's program is never "
                "recognized as this one; no event was appended and no byte was changed")
    expected_aid = _approval_id_for(emit.get("program_id"), digest)
    if approval.get("approval_id") != expected_aid:
        _refuse("STOP AND FLAG: the current approval id %r does not equal the deterministic "
                "id %r derived from the current program and plan"
                % (approval.get("approval_id"), expected_aid))
    manifest_raw = _guarded_read(target, os.path.join(records_rel, "program_manifest.yml"),
                                 "the program manifest")
    manifest = yaml.safe_load(manifest_raw.decode("utf-8"))
    if manifest.get("approval_id") != expected_aid or \
            manifest.get("plan_digest") != digest:
        _refuse("STOP AND FLAG: the standing manifest does not bind this approval and plan")
    receipt_raw = _guarded_read(target, os.path.join(records_rel, "program_receipt.yml"),
                                "the program receipt")
    receipt = yaml.safe_load(receipt_raw.decode("utf-8"))
    errs = prr.validate_receipt(receipt, approval_id=expected_aid, plan_digest=digest)
    if errs:
        _refuse("STOP AND FLAG: the standing program receipt does not validate: %s" % errs[0])
    if receipt.get("plan_ref") != approval.get("plan_ref"):
        _refuse("STOP AND FLAG: the standing receipt binds plan_ref %r, not the approval's %r"
                % (receipt.get("plan_ref"), approval.get("plan_ref")))
    manifest_sha = wig._sha256_bytes(manifest_raw)
    receipt_sha = wig._sha256_bytes(receipt_raw)
    if receipt.get("manifest_sha256") != manifest_sha:
        _refuse("STOP AND FLAG: the standing receipt binds manifest digest %s.. and the "
                "standing manifest hashes to %s.."
                % (str(receipt.get("manifest_sha256"))[:12], manifest_sha[:12]))
    # --- the TERMINAL context, verified here for every caller --------------------------------
    terminal = None
    for e in reversed(ledger.get("events") or []):
        if e.get("event") == "program_produced":
            terminal = e
            break
    if terminal is not None:
        if terminal.get("manifest_sha256") != manifest_sha or \
                terminal.get("receipt_sha256") != receipt_sha:
            _refuse("STOP AND FLAG: the standing records do not hash to the "
                    "terminal's bindings (manifest %s.. vs bound %s..; receipt "
                    "%s.. vs bound %s..) — the world is not uniquely explainable"
                    % (manifest_sha[:12],
                       str(terminal.get("manifest_sha256"))[:12],
                       receipt_sha[:12],
                       str(terminal.get("receipt_sha256"))[:12]))
    elif require_terminal:
        _refuse("STOP AND FLAG: a completed program stands with no program_produced terminal "
                "in its attempt history — this seam requires the terminal and never explains "
                "a completed tree itself; settlement is the produce seam's own distinct "
                "recovery, and a human inspects anything it refuses")
    return manifest_sha, receipt_sha, terminal


def produce(plan_path, approval_path, documents_path, input_root, when=None, fail_point=None,
            *, synthetic_export_evaluation=False):
    """Create the approved program: serial child production in week order through the weekly
    kernel, then the parent records, with idempotent re-entry rather than an automatic runner.
    Planning wrote no course output; production begins only under the exact recorded program
    approval, and re-entry resumes or settles the SAME approved program rather than
    regenerating already complete children. `synthetic_export_evaluation` is handed unchanged to
    every weekly seam this call reaches (re-resolution, the projected child approval, the child's
    production), exactly as planning handed it."""
    if fail_point is not None and fail_point not in _FAIL_POINTS:
        _refuse("unknown fail point %r" % fail_point)
    emit, approval, digest = _verify_world(
        plan_path, approval_path, input_root,
        synthetic_export_evaluation=synthetic_export_evaluation)
    target = os.path.abspath(str(approval.get("target_root")))
    delivery_root = os.path.abspath(str(approval.get("delivery_root")))
    aid = approval.get("approval_id")
    with _ProgramLock(aid):
        emit, approval, digest = _verify_world(
            plan_path, approval_path, input_root,
            synthetic_export_evaluation=synthetic_export_evaluation)
        ledger = load_ledger(aid)

        # --- REPAIR B at the two roots, before anything is classified beneath them -----------
        _assert_ancestry(os.path.dirname(target), "the program target's parent")
        target_kind = _chain_kind(os.path.dirname(target), os.path.basename(target),
                                  "the program target")

        # --- settlement and recognition, from the disk state alone, before any new attempt ---
        if target_kind == "dir" and _records_complete(target):
            marker, marker_sha = _read_marker(target, approval, digest)
            if marker is None:
                # RECOGNITION or MISSING-TERMINAL SETTLEMENT, through the ONE verifier — which
                # now owns the terminal context: a standing terminal's BOTH digests verified
                # there, and only the explicitly distinct settlement rule below explains a
                # terminal-less completed tree.
                manifest_sha, receipt_sha, terminal = _verify_completed_program(
                    target, emit, approval, ledger, allow_marker=False,
                    require_terminal=False)
                if terminal is None:
                    # settled ONLY onto the exact dangling attempt whose start event binds the
                    # current plan, target, and consumed marker identity — never a minted run
                    rid = _dangling_run(ledger)
                    started = _started_event(ledger, rid) if rid else None
                    if started is None or \
                            started.get("plan_digest") != digest or \
                            not _same_path(started.get("target_root"), target) or \
                            not prr.SHA256_RX.match(str(started.get("marker_sha256") or "")):
                        _refuse("STOP AND FLAG: a completed program stands with no terminal "
                                "and no dangling attempt whose start binds this plan, "
                                "target, and consumed marker — an otherwise unexplained "
                                "completed tree is never adopted by minting a run; a human "
                                "inspects it")
                    _append_terminal(aid, target, {"event": "program_produced", "run_id": rid,
                                                   "at": wig._now(when),
                                                   "manifest_sha256": manifest_sha,
                                                   "receipt_sha256": receipt_sha})
                    return {"idempotent": False, "settled": True, "target": target,
                            "manifest_sha256": manifest_sha}
                # RECOGNITION: the verifier already required and rechecked BOTH
                # terminal-bound digests.
                rid = _run_id(aid, ledger, kind="recognize")
                _append_event(aid, {"event": "program_recognized_prior_success",
                                    "run_id": rid, "at": wig._now(when),
                                    "manifest_sha256": manifest_sha,
                                    "receipt_sha256": receipt_sha,
                                    "meaning": "this approval's program already exists and "
                                               "verifies; nothing was re-produced and no "
                                               "second authorization was spent"})
                return {"idempotent": True, "target": target,
                        "manifest_sha256": manifest_sha}
            # MARKER-STANDING COMPLETED SETTLEMENT: finish the declaration exactly once, on
            # the exact attempt that consumed this marker — its OWN distinct recovery rule,
            # which explains only a terminal-LESS marked tree.
            manifest_sha, receipt_sha, terminal = _verify_completed_program(
                target, emit, approval, ledger, allow_marker=True,
                require_terminal=False)
            if terminal is not None:
                _refuse("STOP AND FLAG: a program_produced terminal already stands while the "
                        "incompleteness marker still stands — the transaction sheds the "
                        "marker BEFORE its terminal, so this world is not uniquely "
                        "explainable; nothing is settled, shed, or appended, and a human "
                        "inspects it")
            binding = _marker_binding_for(ledger, marker_sha)
            if binding is None:
                _refuse("STOP AND FLAG: a promoted program stands under a marker no attempt "
                        "ever durably bound — the marker-write-to-binding window is an "
                        "explicit human-inspection ceiling, and it authorizes nothing")
            if binding.get("plan_digest") != digest or \
                    not _same_path(binding.get("target_root"), target):
                _refuse("STOP AND FLAG: the marker's bound attempt names a different plan or "
                        "target — the world is not uniquely explainable")
            if _dangling_run(ledger) != binding.get("run_id"):
                _refuse("STOP AND FLAG: the marker's bound attempt %r is not the dangling "
                        "attempt — the world is not uniquely explainable, and no terminal is "
                        "fabricated" % binding.get("run_id"))
            _shed_marker(target, approval, digest, marker_sha)
            rid = binding.get("run_id")
            _append_terminal(aid, target, {"event": "program_produced", "run_id": rid,
                                           "at": wig._now(when), "manifest_sha256": manifest_sha,
                                           "receipt_sha256": receipt_sha})
            return {"idempotent": False, "settled": True, "target": target,
                    "manifest_sha256": manifest_sha}

        # --- REPAIR A + C: marker-first beginnings; no unmarked adoption, ever ----------------
        marker = None
        marker_sha = None
        if target_kind == "dir":
            marker, marker_sha = _read_marker(target, approval, digest)
        elif target_kind != "absent":
            _refuse("STOP AND FLAG: the program target stands as %s — a link-backed, special, "
                    "or wrong-kind target refuses before anything beneath it is read"
                    % target_kind)
        if marker is None:
            if target_kind == "dir":
                _assert_ancestry(target, "the program target")
                if os.listdir(target):
                    _refuse("STOP AND FLAG: the program target %s holds content carrying "
                            "neither a corroborated marker nor a corroborated completed "
                            "program — valid-looking children included, it is NEVER adopted, "
                            "and nothing was written, deleted, moved, or appended" % target)
            else:
                os.makedirs(target)
            marker_sha = _write_marker(target, approval, digest, when=when)
            _maybe_fail(fail_point, "after_marker_write_before_binding")
            _settle_dangling_run(aid, load_ledger(aid), when)
            ledger = load_ledger(aid)
            rid = _run_id(aid, ledger)
            _append_event(aid, {"event": "program_attempt_started", "run_id": rid,
                                "at": wig._now(when), "plan_digest": digest,
                                "target_root": target.replace("\\", "/"),
                                "marker_sha256": marker_sha})
            marker = _recheck_marker(target, approval, digest, marker_sha,
                                     "after its durable attempt binding")
        else:
            # RESUME: the standing marker must have been durably bound by an attempt, or the
            # marker-write-to-binding window's human-inspection ceiling applies.
            if _marker_binding_for(ledger, marker_sha) is None:
                _refuse("STOP AND FLAG: the standing marker was never durably bound to an "
                        "attempt — the window between a marker's write and its binding is an "
                        "explicit human-inspection ceiling, and it authorizes no child work")
            _settle_dangling_run(aid, ledger, when)
            ledger = load_ledger(aid)
            rid = _run_id(aid, ledger)
            _append_event(aid, {"event": "program_attempt_started", "run_id": rid,
                                "at": wig._now(when), "plan_digest": digest,
                                "target_root": target.replace("\\", "/"),
                                "marker_sha256": marker_sha})
        # weeks/ exists only AFTER the marker stands and is bound (REPAIR A ordering). A child's
        # own transactional siblings beneath it remain the WEEKLY kernel's settlement
        # responsibility: this parent recognizes their names only by never treating them as
        # foreign, and it never reads, hashes, deletes, or adopts them itself.
        weeks_kind = _chain_kind(target, "weeks", "the program weeks directory")
        if weeks_kind not in ("absent", "dir"):
            _refuse("STOP AND FLAG: the program weeks path stands as %s — a link-backed, "
                    "special, or wrong-kind entry refuses before anything is created beneath "
                    "it" % weeks_kind)
        if weeks_kind == "absent":
            os.makedirs(os.path.join(target, "weeks"))
        _maybe_fail(fail_point, "after_marker_before_children")

        documents = _load_documents(documents_path, input_root, emit)
        produce_entries = [e for e in emit.get("week_inventory") or []
                           if e.get("disposition") == "produce"]
        observations = {}
        first = True
        for entry in produce_entries:
            wk = entry["week"]
            approval = _reread_program_authority(approval_path, emit, input_root)
            _recheck_marker(target, approval, digest, marker_sha,
                            "immediately before week %d's child act" % wk)
            child_resolved_path = os.path.join(input_root, entry["child"]["plan_ref"])
            if _chain_kind(input_root, entry["child"]["plan_ref"],
                           "week %d's resolved child plan" % wk) != "file":
                _refuse("week %d's resolved child plan %r is not beside the program plan — "
                        "re-run planning to re-emit the working artifacts; a child is never "
                        "re-derived under an approval" % (wk, entry["child"]["plan_ref"]))
            child_approval_name = "approval.%s.yml" % entry["child"]["plan_digest"][:12]
            child_approval_path = os.path.join(input_root, child_approval_name)
            ca_kind = _chain_kind(input_root, child_approval_name,
                                  "week %d's projected child approval path" % wk)
            if ca_kind == "file":
                child_approval = _verify_projected_child_approval(child_approval_path,
                                                                 approval, wk)
            elif ca_kind != "absent":
                _refuse("STOP AND FLAG: week %d's projected child approval path stands as %s "
                        "— a link-backed, special, or wrong-kind entry is never read as an "
                        "approval and never overwritten" % (wk, ca_kind))
            else:
                try:
                    child_approval_path = wig.record_approval(
                        child_resolved_path, input_root,
                        approved_by=approval.get("approved_by"),
                        response=wappr.RESPONSE,
                        approved_on=approval.get("approved_on"),
                        recorded_by=PROJECTION_RECORDER,
                        decision_source=wappr.PROGRAM_PROJECTION_SOURCE,
                        program_authority=_program_authority_block(approval, wk),
                        synthetic_export_evaluation=synthetic_export_evaluation)
                except wig.WeeklyInstructorGuideError as e:
                    _refuse(str(e))
                child_approval = _verify_projected_child_approval(child_approval_path,
                                                                 approval, wk)
            _assert_ancestry(delivery_root, "the delivery root")
            dd_rel = entry["child"]["delivery_dir_rel"]
            dd_kind = _chain_kind(delivery_root, dd_rel,
                                  "week %d's delivery directory" % wk)
            if dd_kind not in ("absent", "dir"):
                _refuse("STOP AND FLAG: week %d's delivery directory stands as %s — a "
                        "link-backed, special, or wrong-kind entry refuses before anything "
                        "is created or delivered beneath it" % (wk, dd_kind))
            if dd_kind == "absent":
                os.makedirs(os.path.join(delivery_root, dd_rel))
            doc_entry = documents[wk]
            doc_path = _safe_input(input_root, doc_entry["path"],
                                   "week %d document record" % wk)
            try:
                wig.produce(child_resolved_path, child_approval_path, doc_path, input_root,
                            when=when, synthetic_export_evaluation=synthetic_export_evaluation)
            except wig.WeeklyInstructorGuideError as e:
                _append_event(aid, {"event": "program_attempt_failed", "run_id": rid,
                                    "at": wig._now(when), "week": wk,
                                    "detail": str(e)[:400]})
                raise InstructorGuideProgramError(
                    "week %d's child production refused: %s — the failure is recorded "
                    "honestly, completed children stand, NO manifest is written, and "
                    "re-entry resumes from the exact standing evidence" % (wk, e))
            observations[wk] = _observe_child(emit, target, delivery_root, entry,
                                              child_approval.get("approval_id"))
            if first:
                _maybe_fail(fail_point, "between_children")
                first = False
        _maybe_fail(fail_point, "after_children_before_promote")

        marker = _recheck_marker(target, approval, digest, marker_sha,
                                 "before the parent records are staged")
        manifest = _compose_manifest(emit, approval, observations)
        intended = _compose_parent_records(emit, approval, manifest, marker)
        manifest_sha, receipt_sha = _stage_and_promote(target, intended,
                                                       fail_point=fail_point)
        problems = ppkg.validate_path(target, allow_incomplete_marker=True)
        if problems:
            _refuse("STOP AND FLAG: the freshly promoted program does not validate: %s"
                    % problems[0])
        _maybe_fail(fail_point, "after_promote_before_marker_removal")
        _shed_marker(target, approval, digest, marker_sha)
        _maybe_fail(fail_point, "after_marker_removal_before_terminal")
        _append_terminal(aid, target, {"event": "program_produced", "run_id": rid,
                                       "at": wig._now(when), "manifest_sha256": manifest_sha,
                                       "receipt_sha256": receipt_sha})
        return {"idempotent": False, "settled": False, "target": target,
                "manifest_sha256": manifest_sha,
                "produced_weeks": sorted(observations)}


# ---------------------------------------------------------------------------------------------------
# the read-only report — intact / child_revised_since_program_completion / child_broken
# ---------------------------------------------------------------------------------------------------

def report(plan_path, approval_path, input_root, *, synthetic_export_evaluation=False,
           history_path=None):
    """Re-measure a completed program read-only, through the SAME contextual verifier every
    settlement seam uses — INCLUDING the terminal context: the report REQUIRES the standing
    program_produced terminal and the verifier rechecks BOTH its bound digests; a terminal-less
    or terminal-mismatched tree refuses and is never narrated. No CLI command exposes this in
    the candidate. A program planned through the in-process synthetic evaluation seam is
    re-measured through it too (the keyword reaches only the weekly re-resolution).

    PORTABLE (CURR-GUIDE-V02-ASSESSMENT-HARDEN-001): the attempt history comes from this clone's
    harness state when it holds one, else from the program's portable completion history; a
    caller may instead name the producing clone's history file with `history_path` (read only),
    and the report refuses when none stands. `history` in the result says which was read."""
    emit, approval, digest = _verify_world(
        plan_path, approval_path, input_root,
        synthetic_export_evaluation=synthetic_export_evaluation)
    target = os.path.abspath(str(approval.get("target_root")))
    if not _records_complete(target):
        _refuse("no completed program stands at %s — the report seam reads a completed "
                "program and nothing else" % target)
    ledger, source = _report_history(approval.get("approval_id"), target, history_path)
    _verify_completed_program(target, emit, approval, ledger, allow_marker=False,
                              require_terminal=True)
    frozen_plan = yaml.safe_load(_guarded_read(
        target, os.path.join(RECORDS_REL, "approved_program_plan.yml"),
        "the frozen program plan").decode("utf-8"))
    manifest = yaml.safe_load(_guarded_read(
        target, os.path.join(RECORDS_REL, "program_manifest.yml"),
        "the program manifest").decode("utf-8"))
    states = ppkg.classify_children(target, frozen_plan, manifest)
    return {"target": target, "weeks": states,
            "intact": sorted(w for w, s in states.items() if s == "intact"),
            "revised": sorted(w for w, s in states.items()
                              if s == "child_revised_since_program_completion"),
            "broken": sorted(w for w, s in states.items() if s == "child_broken"),
            "history": source}
