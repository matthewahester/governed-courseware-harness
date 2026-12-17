"""The package's records: the file names and schema constants, the governed members, the receipt and
evidence records, the run report (current and earlier composition), the delivery bindings, the rerender
transaction record and the stranded write temporaries.

Moved verbatim from scripts/_weekly_instructor_guide.py (CURR-HARNESS-V1-CODE-CLEANUP-001), which imports every
name defined here back, so callers keep reaching it there.
"""

import os

import _weekly_teaching_guide_format as tfmt
import check_weekly_instructor_guide_document as doc_check
import check_weekly_instructor_guide_runtime_records as rr_check

from _gch.guide.common import _refuse


KERNEL_VERSION = rr_check.KERNEL_VERSION

# The runtime record shapes are the runtime-records checker's; the kernel imports them rather than
# keeping private copies (corrective mission V01-002).
RECEIPT_SCHEMA = rr_check.RECEIPT_SCHEMA

EVIDENCE_SCHEMA = rr_check.EVIDENCE_SCHEMA

RENDER_TX_SCHEMA = rr_check.RENDER_TX_SCHEMA

MD_NAME = "weekly_instructor_guide.md"
HTML_NAME = "weekly_instructor_guide.html"
PDF_NAME = "weekly_instructor_guide.pdf"
STATE_DIR = os.path.join("_state", "weekly_instructor_guide")
FROZEN_PLAN_REL = os.path.join(STATE_DIR, "approved_plan.yml")
FROZEN_APPROVAL_REL = os.path.join(STATE_DIR, "approval_record.yml")
GUIDE_RECORD_REL = os.path.join(STATE_DIR, "guide_record.yml")
PROJECTION_REL = os.path.join(STATE_DIR, "assessment_projection.yml")

STAGING_MARKER_REL = os.path.join(STATE_DIR, "staging_marker.yml")
RENDER_TX_REL = os.path.join(STATE_DIR, "render_transaction.yml")
DELIVERY_TX_REL = os.path.join(STATE_DIR, "delivery_transaction.yml")
# THE PREDECESSOR-CLEANUP AUTHORITY (V01-011): durable, digest-bound, written atomically OUTSIDE
# the predecessor before its first byte is deleted, immutable once written, bound by the revision
# terminal, and removed only after the predecessor root is verified absent.
CLEANUP_TX_REL = os.path.join(STATE_DIR, "cleanup_transaction.yml")
PREVIOUS_PREVIEW_REL = os.path.join(STATE_DIR, "previous-preview.pdf")
STAGED_PREVIEW_REL = os.path.join(STATE_DIR, "preview-stage.pdf")
STAGED_EVIDENCE_REL = os.path.join(STATE_DIR, "evidence-stage.yml")
# ATTEMPT-OWNED PRIVATE RENDER SCRATCH (V01-009). The composed HTML, both printed PDFs, and the
# browser's own user-data directory are private instructor-facing bytes. They used to be written
# into an unowned, unrecorded `wig-render-*` directory in the system temp directory, so a hard kill
# stranded them where no governed record named them and no re-entry could attribute them. Scratch
# now lives inside a tree this attempt already owns: the staging tree for initial/revision/recovery
# (its staging marker is the ownership record) and, for a rerender — whose target is a standing
# package rather than disposable staging — this reserved path, recorded in the render transaction
# BEFORE the first byte is printed.
RENDER_SCRATCH_REL = os.path.join(STATE_DIR, "render-scratch")

# The kernel's own temporary-file prefixes, NAMED so settlement can recognize its own residue
# rather than reporting it as an unaccounted file forever (V01-005). A hard stop inside an atomic
# write or an atomic delivery strands one of these; nothing else may create them.
WRITE_TMP_PREFIX = ".wig-write-"

RENDER_TX_VERSION = rr_check.RENDER_TX_VERSION

# THE CLOSED SET OF PACKAGE-INTERNAL TEMPORARY PATHS. A record is EVIDENCE, not authority: a value
# a record carries may name one of exactly these and nothing else, so no absolute, drive-qualified,
# UNC, alternate-data-stream, empty, dot, dot-dot, or backslash-escaped value can ever cause a read
# or a removal outside the package (V01-009).
CANONICAL_TEMPORARY_RELS = (STAGING_MARKER_REL, RENDER_TX_REL, DELIVERY_TX_REL,
                            CLEANUP_TX_REL, PREVIOUS_PREVIEW_REL, STAGED_PREVIEW_REL,
                            STAGED_EVIDENCE_REL, RENDER_SCRATCH_REL)

DECLARED_CHECKS = rr_check.DECLARED_CHECKS


# ---------------------------------------------------------------------------------------------------
# governed digest, receipts, staging assembly
# ---------------------------------------------------------------------------------------------------

GOVERNED_RELS = (FROZEN_PLAN_REL, FROZEN_APPROVAL_REL, GUIDE_RECORD_REL, PROJECTION_REL, MD_NAME,
                 HTML_NAME)


def _receipt_record(approval, digest, mode, revision_seq, revision_of, governed, render, when,
                    composer_revision=1):
    r = {
        "schema_type": RECEIPT_SCHEMA,
        "kernel_version": KERNEL_VERSION,
        "approval_id": approval.get("approval_id"),
        "plan_ref": approval.get("plan_ref"),
        "plan_digest": digest,
        "target_root": approval.get("target_root"),
        "produced_on": when,
        "mode": mode,
        "revision_seq": revision_seq,
        "governed_digest": governed,
        "markdown_sha256": render["markdown_sha256"],
        "html_sha256": render["html_sha256"],
        "pdf_sha256": render["pdf_sha256"],
        "pdf_reproducible": bool(render["pdf_reproducible"]),
        "delivery_pdf_target": approval.get("delivery_pdf_target"),
        "toolchain": render["toolchain"],
        "authority_source": {
            "input_root": render["input_root"],
            "plan_ref": approval.get("plan_ref"),
            "approval_ref": (os.path.basename(str(approval.get("_source_path") or ""))
                             or "approval.%s.yml" % str(digest)[:12]),
            "summary_ref": approval.get("summary_ref"),
        },
        "checks": list(DECLARED_CHECKS),
    }
    if revision_of:
        r["revision_of"] = revision_of
    # (CURR-HARNESS-V1-AUDIT-FIX-001) the composer revision the package check must recompose with; revision 1 is
    # recorded by absence, exactly as every receipt before revision 2 was written
    if composer_revision != 1:
        r[rr_check.COMPOSER_REVISION_KEY] = composer_revision
    return r


def _evidence_record(render):
    return {
        "schema_type": EVIDENCE_SCHEMA,
        "pdf_sha256": render["pdf_sha256"],
        "n_pages": render["n_pages"],
        "pdf_reproducible": bool(render["pdf_reproducible"]),
        "toolchain": render["toolchain"],
        "posture": "evidence_only",
        "extent_note": ("measured page extent is reported as evidence against the pinned profile's "
                        "preferred rendered target; the target is a preference and never a gate, so "
                        "no guide is rejected and no finding is raised for extent"),
    }


# THE ONE HISTORICAL NOT-CHECKED LINE (CURR-ASSESSMENT-GUIDE-PROGRAM-TIMING-V01-002). From
# CURR-ASSESSMENT-GUIDE-METADATA-V01-003 (7eb8cc0) until CURR-ASSESSMENT-GUIDE-PROGRAM-TIMING-V01-001
# revised it, every timing report stated a meeting with no class time set aside in exactly this
# sentence; the composer is byte-identical across that range and at canonical main eaede8f. It is
# kept for READING only: `compose_legacy_run_report` recomposes that earlier report so the package
# check can recognize a package produced before the revision. Nothing that writes a report uses it.
LEGACY_NOT_CHECKED_PACING_LINE = ("- Displayed pacing, %s: NOT checked — no class time is set aside "
                                  "for graded work at this meeting, so there is no authoritative "
                                  "allocation to check its timed prose against.")


def compose_run_report(doc, plan, receipt, profile, *, _legacy_not_checked=False):
    """THE run report, recomposed deterministically from the frozen records (V01-009). The pinned
    content profile (CURR-ASSESSMENT-GUIDE-METADATA-V01-003) is a frozen record too — the plan
    binds it by digest — and the displayed-pacing verdicts need it to enumerate the printed
    surface exactly as the document checker does.

    It was required to be PRESENT and never checked for what it said, while carrying exactly the
    five things OPERATING_RULES §10 obliges a run report to separate without blurring: changed
    files, unresolved issues, warnings, gates, and human-reserved decisions. An edited heading, a
    dropped section, a changed warning, a falsified "None recorded", or a rewritten human-reserved
    statement was invisible to every pass in the kernel.

    THE ARCHITECTURAL CHOICE, stated rather than defaulted: RECOMPOSITION, not digest binding. The
    report is a pure projection of records the package already carries and already validates — the
    frozen plan's conflicts and omissions, the guide record's open questions and record_only
    claims, and the receipt's mode, produced-on stamp, and measured reproducibility — so it can be
    rebuilt and compared byte-for-byte exactly as the markdown and the composed HTML already are.
    That costs no grammar change and no version move, and it keeps ONE canonical record projected
    into every output rather than adding a second thing to keep in step. It is deliberately NOT
    added to GOVERNED_RELS: doing so would change every existing governed digest and would bind a
    derived projection as though it were a source, when the sources it derives from are already
    bound. Its rerender stability comes from reading reproducibility off the RECEIPT, which a
    rerender never rewrites, rather than off the render evidence, which a rerender replaces.

    `_legacy_not_checked` is the READ-SIDE seam of CURR-ASSESSMENT-GUIDE-PROGRAM-TIMING-V01-002 and
    is reached only through `compose_legacy_run_report`: it swaps the one line that composition
    changed and nothing else. Every writer calls this function without it."""
    mode = receipt.get("mode")
    when = receipt.get("produced_on")
    lines = []
    lines.append("# Weekly Instructor Guide run report")
    lines.append("")
    lines.append("## Changed files")
    lines.append("- %s, %s, and the governed records under %s (mode: %s, %s)."
                 % (MD_NAME, PDF_NAME, STATE_DIR.replace("\\", "/"), mode, when))
    lines.append("")
    lines.append("## Unresolved issues")
    questions = doc.get("open_questions") or []
    if not questions and not (plan.get("conflicts") or []):
        lines.append("- None recorded.")
    for q in questions:
        lines.append("- OPEN QUESTION (%s%s): %s" % (q.get("control_ref"),
                                                     ", " + str(q.get("meeting_scope"))
                                                     if q.get("meeting_scope") else "", q.get("question")))
    for c in plan.get("conflicts") or []:
        lines.append("- CONFLICT (disclosed, unresolved): %s" % c.get("statement"))
    lines.append("")
    lines.append("## Warnings")
    omitted = plan.get("omissions") or []
    if not omitted:
        lines.append("- None.")
    for o in omitted:
        lines.append("- Omitted from the guide and RELOCATED here: %s (%s)." % (o.get("what"), o.get("reason")))
    record_only = sum(1 for role in (doc.get("roles") or [])
                      for c in (role.get("claims") or []) if c.get("presentation") == "record_only")
    lines.append("- %d record_only claim(s) are kept in the guide record and never printed; a "
                 "suppressed detail is relocated, never deleted." % record_only)
    if not receipt.get("pdf_reproducible"):
        lines.append("- The two independent compiles differed: this production is recorded as NOT "
                     "byte-reproducible, and exact recovery will not require the PDF hash.")
    lines.append("")
    lines.append("## Gates")
    lines.append("- The declared checks were discharged before promotion; their verdicts are "
                 "recorded on the receipt. Evidence, not certification: nothing here is a pedagogy, "
                 "correctness, accessibility, completeness, or release claim.")
    # THE DISPLAYED PACING (V01-002, finding 3; the read surface and the truthful verdict at
    # V01-003): a pure function of the guide record and the pinned profile, printed only when the
    # record carries a timing block, so every historical report is byte-identical. A meeting with
    # no class time set aside is reported as NOT checked, never as checked; a checked meeting's
    # line names what was read; the guide-level line names what it read and carries every timed
    # sentence that named no allocated assessment as NOT checked against any meeting.
    verdicts = doc_check.flow_timing_verdicts(doc, profile)
    for verdict in verdicts:
        read = verdict.get("read") or {}
        if verdict.get("status") == "checked":
            lines.append("- Displayed pacing, %s: checked against the time plan — %d minute(s) "
                         "set aside for graded work plus %d timed minute(s) of teaching or "
                         "activity in its printed texts, inside a %d-minute meeting. Read: every "
                         "printed text the guide record binds to this meeting (%d claims, %d "
                         "point-of-use cues, %d open questions, %d visual strings, the meeting "
                         "label; %d timed sentences); the untimed prose stays flexible."
                         % (verdict.get("label"), verdict.get("allocated_minutes"),
                            verdict.get("prose_minutes"), verdict.get("meeting_minutes"),
                            read.get("claims", 0), read.get("cues", 0),
                            read.get("open_questions", 0), read.get("visual_strings", 0),
                            verdict.get("timed_sentences", 0)))
        elif verdict.get("status") == "not_checked" and _legacy_not_checked:
            lines.append(LEGACY_NOT_CHECKED_PACING_LINE % verdict.get("label"))
        elif verdict.get("status") == "not_checked":
            # REVISED at CURR-ASSESSMENT-GUIDE-PROGRAM-TIMING-V01-001: a timed sentence on such a
            # page that NAMES an allocated assessment is now held to that assessment's allocation,
            # so the line states three separate facts — the meeting's own time was NOT checked;
            # how many named claims agreed with their allocations (a length, not a placement); and
            # which timed sentences named none and were NOT checked. It keeps its opening words, and
            # a meeting is never reported checked because one named claim was.
            unattributed = verdict.get("unattributed") or []
            lines.append("- Displayed pacing, %s: NOT checked as a meeting — no class time is set "
                         "aside for graded work here, so there is no meeting time plan to hold its "
                         "timed teaching to and its minutes are not added up against the meeting's "
                         "length. Read: every printed text the guide record binds to this meeting "
                         "(%d claims, %d point-of-use cues, %d open questions, %d visual strings, "
                         "the meeting label; %d timed sentences); %d timed sentence(s) named an "
                         "allocated assessment and agreed with that assessment's own allocation "
                         "(its planned length, not whether it belongs at this meeting); %d timed "
                         "sentence(s) named no allocated assessment and were NOT checked%s"
                         % (verdict.get("label"), read.get("claims", 0), read.get("cues", 0),
                            read.get("open_questions", 0), read.get("visual_strings", 0),
                            verdict.get("timed_sentences", 0),
                            verdict.get("checked_sentences", 0), len(unattributed),
                            (" — " + "; ".join("%s: %r" % (u.get("where"), u.get("sentence"))
                                               for u in unattributed) + ".")
                            if unattributed else "."))
        else:
            unattributed = verdict.get("unattributed") or []
            lines.append("- Displayed pacing, guide-level texts (the overview page and every "
                         "printed text not bound to one meeting): read %d claims, %d "
                         "point-of-use cues, %d open questions, %d visual strings, the week "
                         "theme, the provenance footer, and the unresolved-question lead; %d "
                         "timed sentence(s) named an allocated assessment and agreed with its "
                         "allocation; %d timed sentence(s) named no allocated assessment and "
                         "were NOT checked against any meeting%s"
                         % (read.get("claims", 0), read.get("cues", 0),
                            read.get("open_questions", 0), read.get("visual_strings", 0),
                            verdict.get("checked_sentences", 0), len(unattributed),
                            (" — " + "; ".join("%s: %r" % (u.get("where"), u.get("sentence"))
                                               for u in unattributed) + ".")
                            if unattributed else "."))
    if verdicts:
        lines.append("- Displayed pacing, not read: the practice appendix (its problem texts and "
                     "chooser table) and the profile's own banner, headings, labels, and cue "
                     "fallback lie outside the printed-text surface this check reads, so a time "
                     "claim there is checked against nothing; the time-plan and workload lines "
                     "are projections of the blocks held equal to the plan and agree by "
                     "construction.")
    # THE SECOND FORMAT (CURR-WEEKLY-GUIDE-TEACHING-FORMAT-V01-001) states its gates in its own lines;
    # it derives no time plan, so the pacing lines above never print for it, and a first-format
    # record reads exactly as before.
    if tfmt.teaching_format_of(profile) is not None:
        lines.extend(_teaching_gate_lines(doc, plan, profile))
    lines.append("")
    lines.append("## Human-reserved decisions")
    lines.append("- Reviewing the guide; adopting anything in it; handing it to anyone; activating "
                 "this candidate kernel; every release decision. Approval of the plan was not "
                 "pedagogical acceptance.")
    lines.append("")
    return "\n".join(lines) + "\n"


def _teaching_gate_lines(doc, plan, profile):
    """The teaching format's gate lines (CURR-WEEKLY-GUIDE-TEACHING-FORMAT-V01-001, corrective 001):
    the objective spine, the worked examples, the quick checks, the likely confusions, the extra
    problems' floors and variety rules, and the one-guide-for-every-section rules. A pure function of
    the frozen records, so the package check's byte-exact recomposition covers it. Every line about a
    mechanical rule says it is structural. The format derives no time plan, so no displayed-pacing
    line is written for it."""
    lines = []
    numbers = tfmt.objective_numbers(doc)
    label = tfmt.section_label(profile)
    scopes = [s for s in (doc.get("objective_scopes") or []) if isinstance(s, dict)]
    lines.append("- Learning objectives: %d, each with its own section in the order the overview "
                 "lists them, and no section without an objective stated above." % len(scopes))
    examples = [e for e in (doc.get("worked_examples") or []) if isinstance(e, dict)]
    counts = []
    for s in scopes:
        n = sum(1 for e in examples if str(e.get("objective_scope")) == str(s.get("scope_id")))
        counts.append("%s %s: %d" % (label, numbers.get(str(s.get("scope_id"))), n))
    lines.append("- Worked examples: %d across the week (%s), each with its statement, steps, answer, "
                 "point to emphasize, and common error present, its arithmetic evidence recomputed "
                 "wherever it carries numbers, and every declared result stated in its text."
                 % (len(examples), "; ".join(counts)))
    checks = [q for q in (doc.get("quick_checks") or []) if isinstance(q, dict)]
    lines.append("- Quick checks: %d, one for each learning objective, each a question with its "
                 "expected answer, none worded as graded work, and its arithmetic evidence "
                 "recomputed wherever it carries numbers." % len(checks))
    confusions = sum(len([c for c in (r.get("claims") or []) if isinstance(c, dict)])
                     for r in (doc.get("roles") or [])
                     if isinstance(r, dict) and r.get("role_id") == tfmt.CONFUSIONS_ROLE)
    lines.append("- Likely confusions: %d, each printed as a thing a student says and the reply."
                 % confusions)
    problems = [p for p in (doc.get("extra_problems") or []) if isinstance(p, dict)]
    cfg = tfmt.variety_config(profile)
    types = sorted({str(p.get("task_type")) for p in problems})
    settings = {tfmt.setting_key(p.get("setting")) for p in problems}
    per = []
    for s in scopes:
        sid = str(s.get("scope_id"))
        n = sum(1 for p in problems if isinstance(p.get("objectives"), list)
                and sid in p.get("objectives"))
        per.append("%s %s: %d" % (label, numbers.get(sid), n))
    anyday = sum(1 for p in problems if p.get("objectives") == tfmt.ANY_OBJECTIVE)
    lines.append("- Extra problems: %d, at least %d for each learning objective (%s; %d marked any) "
                 "and at least %d in all, in %d distinct settings, using %d task types (%s). "
                 "Checked: no setting repeats another problem's or a worked example's; at least %d "
                 "task types, with none over %s of the problems; and no problem shares %d or more "
                 "distinctive numbers with a worked example or the shared example. The same "
                 "comparison with the bound course page runs where the bound sources are read "
                 "(production and revision) and is not repeated when a standing package is "
                 "re-checked." % (len(problems), cfg["min_per_objective"], "; ".join(per), anyday,
                                  cfg["min_total"], len(settings), len(types), ", ".join(types),
                                  cfg["min_task_types"],
                                  tfmt._share_words(cfg["max_task_type_share"]),
                                  cfg["threshold"]))
    lines.append("- One guide for every section: the composed guide prints no meeting, weekday, clock "
                 "time, meeting length, or section label; no text in the record names a day of the "
                 "week, a meeting pattern, or a clock time, and no minute or hour figure appears "
                 "outside a problem's own data; and the plan binds no assessment projection and no "
                 "time allocation, so the guide places no graded work.")
    lines.extend(_teaching_planning_lines(doc, profile, scopes, numbers, label, examples, problems))
    # (0.2.0) the second edition's wording limits; a first-edition profile declares none, and its report
    # is unchanged
    lines.extend(_teaching_wording_lines(doc, profile))
    lines.append("- The objective-spine, worked-example, quick-check, confusion, neutral-wording, "
                 "variety, takeaway, week-map, place-to-stop, board-problem, honest-claims, and "
                 "shared-example checks above are %s." % tfmt.MECHANICAL_NOTE)
    return lines


def _teaching_wording_lines(doc, profile):
    """(0.2.0) The run report's lines for the wording limits: the caps held (a cap refuses at
    production, so a produced guide is within every cap), and every text over its budget, listed."""
    w = tfmt.wording_of(profile)
    if w is None:
        return []
    budgets = w.get("budgets") or {}
    warnings = tfmt.wording_budget_warnings(doc, profile)
    total = tfmt.whole_guide_words(doc)
    lines = ["- Wording limits (counted in words over the drafted texts; table cells are not counted): "
             "every drafted text is within its cap and every counted limit holds, since a cap refuses "
             "at production. The whole guide runs %d words against a budget of %d. %s"
             % (total, budgets.get(tfmt.WHOLE_GUIDE_BUDGET[0]),
                ("Over budget and within the cap: %d, listed below; a budget is a target to write "
                 "toward, not a refusal." % len(warnings)) if warnings
                else "No drafted text is over its budget.")]
    lines.extend("  - %s." % warning for warning in warnings)
    return lines


def _teaching_planning_lines(doc, profile, scopes, numbers, label, examples, problems):
    """The run report's lines for corrective 002's rules, each a pure function of the frozen records."""
    lines = []
    sids = [str(s.get("scope_id")) for s in scopes]
    takes = []
    for sid in sids:
        n = sum(len([c for c in (r.get("claims") or []) if isinstance(c, dict)])
                for r in (doc.get("roles") or []) if isinstance(r, dict)
                and r.get("role_id") == tfmt.TAKEAWAYS_ROLE and str(r.get("scope")) == sid)
        takes.append("%s %s: %d" % (label, numbers.get(sid), n))
    lines.append("- What students should leave with: two or three takeaways open each learning "
                 "objective (%s), each a drafted full sentence." % "; ".join(takes))
    lines.append("- Week map: composed from the record for %d learning objective(s) - each one's "
                 "warm-up topic, worked examples, quick check, and places to stop - and printed once "
                 "in the overview, which carries the one statement that a quick check is not an exit "
                 "ticket." % len(scopes))
    by_objective = tfmt.examples_by_objective(doc)
    marked = []
    for s in scopes:
        sid = str(s.get("scope_id"))
        words = [tfmt.stop_words(p, by_objective.get(sid, [])) for p in tfmt.stop_positions(s)]
        if words:
            marked.append("%s %s: %s" % (label, numbers.get(sid), ", ".join(words)))
    lines.append("- Places to stop: %d marked (%s), and the end of every objective; each prints in "
                 "place as one line naming no day, class count, or minutes."
                 % (sum(len(tfmt.stop_positions(s)) for s in scopes), "; ".join(marked) or "none"))
    # (corrective 003) each screen's line names what it checks — a listed phrase — and not the
    # property the list approximates
    lines.append("- Board problems: no worked example's statement, quick check's question, or extra "
                 "problem's prompt uses a listed pointer phrase (%d listed); a word screen, and a "
                 "reviewer still reads every problem." % len(tfmt.POINTER_PHRASES))
    inference = tfmt.objectives_name_inference(doc)
    if inference:
        lines.append("- Claims about the week's data: the descriptive-wording screen does not apply, "
                     "because a learning objective names a listed inference term (%s)."
                     % ", ".join(repr(word) for _cid, word in inference))
    else:
        lines.append("- Claims about the week's data: no learning objective names a listed inference "
                     "term, and no text the guide's author writes uses a listed overclaiming phrase "
                     "(%d listed); a source's or the instructor's own words are not screened, and a "
                     "reviewer still reads every claim." % len(tfmt.HONEST_CLAIM_PHRASES))
    cfg = tfmt.variety_config(profile)
    users = tfmt.examples_using_shared(examples, doc_check._shared_example_texts(doc), cfg["threshold"],
                                       cfg["ignores"])
    reach = [sid for sid in sids if any(str(e.get("objective_scope")) == sid for e, _v in users)]
    lines.append("- The shared example: its numbers open worked examples in %d of the %d learning "
                 "objectives (%s); the limit is %d."
                 % (len(reach), len(scopes), ", ".join("%s %s" % (label, numbers.get(sid))
                                                       for sid in reach) or "none",
                    tfmt.shared_example_reach(profile)))
    sourced = [str(p.get("problem_id")).upper() for p in problems if tfmt.data_source_line(p)]
    lines.append("- Real data: %d extra problem(s) name a data source (%s); a reviewer checks the "
                 "figures against the source." % (len(sourced), ", ".join(sourced) or "none"))
    return lines


def compose_legacy_run_report(doc, plan, receipt, profile):
    """THE EARLIER COMPOSITION, for reading only (CURR-ASSESSMENT-GUIDE-PROGRAM-TIMING-V01-002).

    CURR-ASSESSMENT-GUIDE-PROGRAM-TIMING-V01-001 revised the run report's NOT-checked line, and the
    package check recomposes byte for byte, so an otherwise unchanged timing package produced before
    that revision stopped validating on that one line. This returns the report the kernel composed
    from CURR-ASSESSMENT-GUIDE-METADATA-V01-003 through canonical main eaede8f for the same frozen
    records: the current composition with every NOT-checked meeting stated in
    LEGACY_NOT_CHECKED_PACING_LINE, and every other byte — warnings, gates, the checked meetings,
    the guide-level line, the reserved decisions — identical. A record without a timing block has
    no NOT-checked line, so its two compositions are one.

    It is a composition, not a provenance: a report equal to it proves which of the two supported
    wordings it carries, never which producer wrote it or that the newer named-claim check ran when
    it was written. The package check still runs every current check on the record itself, so a
    named timing contradiction refuses whichever wording the report carries. Nothing writes it."""
    return compose_run_report(doc, plan, receipt, profile, _legacy_not_checked=True)


INTERNAL_NAMES = (MD_NAME, HTML_NAME, "approved_plan.yml", "approval_record.yml",
                  "guide_record.yml", "assessment_projection.yml", "render_evidence.yml",
                  "production_receipt.yml", "run_report.md", "staging_marker.yml",
                  "render_transaction.yml", "delivery_transaction.yml")


def _delivery_tx_path(target):
    return os.path.join(target, DELIVERY_TX_REL)


DELIVERY_PHASES = ("survey", "delivering", "delivered", "post_terminal")
_UNSET = rr_check._UNSET


def _prior_delivery_before(ledger, run_id):
    """The delivery this approval had standing BEFORE `run_id` — the latest delivery binding among
    events belonging to EARLIER runs, or None when it had delivered nothing yet.

    Post-terminal cleanup must derive the prior binding from history before the current run's
    terminal (V01-006). Comparing a stranded bracket to the history HEAD is comparing it to the
    delivery it itself performed, which mismatches in every mode and makes the cleanup finisher
    unreachable for exactly the residue it exists to finish."""
    prior = None
    for e in ledger.get("events") or []:
        if str(e.get("run_id")) == str(run_id):
            break
        if e.get("event") in rr_check.DELIVERY_BEARING_EVENTS and e.get("delivery_pdf_sha256"):
            prior = e.get("delivery_pdf_sha256")
    return prior


def _canonical_internal_path(target, value, what):
    """Resolve a package-internal path a RECORD names — and refuse anything that is not EXACTLY one
    of this kernel's own canonical temporary paths (V01-009).

    Independent review asked for this in the admission mapping; it applies identically wherever a
    stored value could steer a read or a removal. The check is membership in a closed set, not a
    sanitising rewrite: a value that is not one of these is refused, never normalised into one."""
    normalised = str(value or "").replace("\\", "/").strip()
    for rel in CANONICAL_TEMPORARY_RELS:
        if normalised == rel.replace("\\", "/"):
            return os.path.join(os.path.abspath(target), *rel.split(os.sep))
    _refuse("STOP AND FLAG: %s names %r, which is not one of this kernel's canonical package-internal "
            "paths — a record is evidence, never authority over where bytes are read or removed; "
            "nothing outside the package was opened, hashed, or deleted" % (what, value))


def _render_tx_record(approval_id, run_id, state, staged_pdf=None, displaced_pdf=None,
                      evidence=None):
    """ONE writer of the rerender bracket, so both phases bind every key the reader requires."""
    return {
        "schema_type": RENDER_TX_SCHEMA, "record_version": RENDER_TX_VERSION,
        "approval_id": approval_id, "run_id": run_id, "state": state,
        "scratch_root": RENDER_SCRATCH_REL.replace("\\", "/"),
        "staged_pdf_sha256": staged_pdf,
        "displaced_pdf_sha256": displaced_pdf,
        "evidence_sha256": evidence,
        "meaning": ("an owned rerender transaction; its attempt-owned private scratch root is "
                    "recorded before the first byte is printed, and a hard kill at any point is "
                    "settled from disk alone"),
    }


def _render_transient_plan(target, render_tx, tx_sha256=None):
    """The exact digest each standing rerender transient must carry, from the transaction that
    explains it. A transient with no explaining transaction yields no plan entry, so it can only
    be refused — never removed."""
    if not isinstance(render_tx, dict):
        return {}
    plan = {}
    for rel, field in ((PREVIOUS_PREVIEW_REL, "displaced_pdf_sha256"),
                       (STAGED_PREVIEW_REL, "staged_pdf_sha256"),
                       (STAGED_EVIDENCE_REL, "evidence_sha256")):
        want = render_tx.get(field)
        if want:
            plan[rel] = want
    # NEVER SELF-MEASURED (V01-009). This used to hash the very file it was about to delete and
    # call that its expected digest, which proves only that a file hashes to its own hash. The
    # caller supplies the digest that was PROVEN earlier — the standing terminal's
    # `render_transaction_sha256` where a terminal exists, or the survey-time integrity snapshot
    # where one does not — so the bytes deleted are demonstrably the bytes validated.
    if tx_sha256 and os.path.isfile(os.path.join(target, RENDER_TX_REL)):
        plan[RENDER_TX_REL] = tx_sha256
    return plan


def _stranded_write_temps(target):
    """This kernel's own stranded atomic-write temporaries under the package state directory."""
    state_dir = os.path.join(target, STATE_DIR)
    if not os.path.isdir(state_dir):
        return []
    # EVERY prefix-matching entry is reported, including link-backed and non-regular ones
    # (V01-007). Filtering those out made the most suspicious residue the least visible: a
    # link-backed `.wig-write-*` simply disappeared from the classification.
    return sorted(os.path.join(state_dir, n) for n in os.listdir(state_dir)
                  if n.startswith(WRITE_TMP_PREFIX))


def _delivery_bindings(delivered):
    """The THREE fields every successful terminal carries, so `a terminal exists`, `the right PDF is
    standing there`, and `this exact bracket completed it` are ONE claim (V01-007).

    The transaction digest is what makes the pre-replacement standing prior verifiable after the
    replacement: the bytes recording it are named by the terminal, so cleanup proves the bracket is
    the one that act completed rather than one that merely parses."""
    if not delivered.get("transaction_sha256"):
        _refuse("a delivery result carries no delivered-bracket digest — a terminal may not be "
                "built from a delivery whose own bracket bytes were never measured")
    return {"delivery_pdf_target": delivered["path"],
            "delivery_pdf_sha256": delivered["pdf_sha256"],
            "delivery_transaction_sha256": delivered["transaction_sha256"]}
