"""The plain-language approval summary, the one approval question, the approval id and template, and the
problems a recorded approval can have.

Moved verbatim from scripts/_weekly_instructor_guide.py (CURR-HARNESS-V1-CODE-CLEANUP-001), which imports every
name defined here back, so callers keep reaching it there.
"""

import os
import re

import _assessment_draft_content as adc
import _weekly_teaching_guide_format as tfmt
import check_weekly_instructor_guide_approval_structure as appr_check
import check_weekly_instructor_guide_plan_structure as plan_check

from _gch.guide.common import _refuse, plan_digest
from _gch.stamps import _sha256_bytes


APPROVAL_SCHEMA = appr_check.SCHEMA


# ---------------------------------------------------------------------------------------------------
# the plain-language summary and the one approval
# ---------------------------------------------------------------------------------------------------

APPROVAL_QUESTION = appr_check.APPROVAL_QUESTION


def approval_summary_text(resolved, profile_record=None, print_profile_record=None, repeat_weekday=False):
    """The ONE plain-language summary the human reads. It discloses the product and audience, the
    offering/term/week/meetings, every source by name and short fingerprint, both governing
    shapes, the carried and still-open teaching decisions, the extra-practice reserve target, the
    visual posture, the graded-work planning status and whether it is essential, the internal
    package location, the clean PDF location, and — explicitly — what one yes does and does not
    grant. It self-refuses on machine vocabulary and asks exactly one question.

    Under the second edition a meeting whose label is only its weekday gives the weekday once;
    `repeat_weekday` gives the form used before 2026-12-15 ("Meeting 1 - Monday: Monday, ..."), by which
    prepare_plan recognizes a summary written then."""
    course = resolved.get("course") or {}
    week = resolved.get("week") or {}
    offering = "%s-%s" % (course.get("label"), course.get("offering"))
    lines = []
    lines.append("# Weekly instructor guide plan - %s, Week %s" % (course.get("title"),
                                                                   week.get("number")))
    lines.append("")
    theme = (" on %s" % week.get("theme")) if week.get("theme") else ""
    lines.append("This proposes ONE private weekly teaching guide for %s (%s), Week %s%s, written "
                 "for whoever teaches this course offering. It is a private preparation document: "
                 "it is not student-facing, and nothing in it has been reviewed."
                 % (offering, course.get("term"), week.get("number"), theme))
    if str(course.get("instructor") or "").strip():
        lines.append("")
        lines.append("The plan carries %s as the instructor of record; no other person is named "
                     "anywhere in the guide." % course.get("instructor"))
    lines.append("")
    lines.append("## The week and its class meetings")
    lines.append("")
    lines.append("- Week %s runs %s to %s." % (week.get("number"), week.get("start_date"),
                                               week.get("end_date")))
    for m in resolved.get("meeting_instances") or []:
        when = "%s, %s" % (m["weekday"].capitalize(), m["date"])
        if m.get("time"):
            when += ", %s" % m["time"]
        if m.get("slot"):
            when += " (%s)" % m["slot"]
        label = " - %s" % m["label"]
        if tfmt.wording_of(profile_record) is not None and not repeat_weekday \
                and str(m["label"]).strip().lower() == str(m["weekday"]).lower():
            label = ""
        lines.append("- Meeting %d%s: %s." % (m["order_index"], label, when))
    for m in resolved.get("dropped_meetings") or []:
        lines.append("- No class on %s (%s): %s." % (m["weekday"].capitalize(), m["date"],
                                                     m["reason"]))
    lines.append("")
    lines.append("## Where each part comes from, and which source wins")
    lines.append("")
    lines.append("- The official syllabus decides the course's obligations and the graded-work "
                 "inventory. The course calendar decides the dates, the meetings, and the times. "
                 "The public course pages decide what is taught and what material exists. Your "
                 "own recorded decisions decide the teaching. A lower source may add to a higher "
                 "one; it can never quietly overrule it.")
    # Each source is named in ORDINARY WORDS and identified by a short fingerprint of the exact
    # bytes bound. A file path is machine vocabulary and never appears in the summary a human reads.
    sources = resolved.get("sources") or {}
    syl = sources.get("official_syllabus") or {}
    facts = syl.get("facts") or []
    lines.append("- The official syllabus (fingerprint %s), carrying %d relied-on statement(s), "
                 "each tied to the syllabus's own words."
                 % (str(syl.get("sha256") or "")[:8], len(facts)))
    sched = sources.get("schedule_calendar") or {}
    lines.append("- The course calendar (fingerprint %s); the meeting list above is read from it, "
                 "never assumed." % str(sched.get("sha256") or "")[:8])
    role_words = {"week_page": "the week's own course page", "index": "the course index page",
                  "support": "a supporting course page"}
    for m in ((sources.get("public_course") or {}).get("members") or []):
        lines.append("- %s (fingerprint %s)."
                     % (role_words.get(str(m.get("role")), "a course page").capitalize(),
                        str(m.get("sha256") or "")[:8]))
    instr = sources.get("instructor_input") or {}
    lines.append("- Your recorded teaching decisions (fingerprint %s)."
                 % str(instr.get("sha256") or "")[:8])
    proj = sources.get("assessment_projection") or {}
    if proj.get("status") == "available" and resolved.get(plan_check.TIMING_DERIVED_KEY):
        lines.append("- The graded-work planning summary for this week (fingerprint %s), taken "
                     "from the approved assessment plan: only each planned assessment's name, "
                     "kind, meeting, and planned length are read; nothing inside any graded item "
                     "is opened or carried, and no finished assessment is implied to exist."
                     % str(proj.get("sha256") or "")[:8])
    elif proj.get("status") == "available":
        lines.append("- The graded-work planning summary for this week (fingerprint %s). Only "
                     "public labels, placement, and preparation notes are read; nothing inside any "
                     "graded item is opened or carried."
                     % str(proj.get("sha256") or "")[:8])
    elif proj.get("status") == "not_applicable":
        lines.append("- Graded-work planning details: none apply this week (%s)." % proj.get("reason"))
    else:
        essential = " This plan treats them as essential, so the guide will not be made without them." \
            if proj.get("essential") else " This plan treats them as optional, so the guide will " \
            "say they are missing rather than guess."
        lines.append("- Graded-work planning details are not provided: %s.%s"
                     % (proj.get("reason"), essential))
    lines.append("")
    lines.append("## The shape of the document")
    lines.append("")
    # THE SECOND FORMAT (CURR-WEEKLY-GUIDE-TEACHING-FORMAT-V01-001) describes its own shape; a plan
    # resolved under the first format reads exactly the sentences it always did.
    teaching = tfmt.teaching_format_of(profile_record) if isinstance(profile_record, dict) else None
    if teaching is not None:
        lines.append("- One guide for the whole week, organized by the week's learning objectives: a "
                     "week overview with the objectives numbered as the course page states them and "
                     "a one-page week map of what each objective holds and where a class can stop, "
                     "then one section for each objective - what students should leave with, the "
                     "warm-up, the lecture written out in full sentences, worked examples step by "
                     "step, the likely confusions with what to say, and a quick check that is not "
                     "graded - then the extra problems. There is no feedback page: anything you "
                     "notice after teaching belongs in your own notes, not in this document.")
        lines.append("- The guide names no day of the week, no meeting, no section, no clock time, "
                     "and no class minutes, and it places no graded work, so the same guide serves "
                     "every section of the course whatever its meeting pattern. The meetings listed "
                     "above are this plan's calendar, not part of the guide.")
        lines.append("- It uses none of the earlier format's teaching choices - re-narrating the page, "
                     "spare work, the quiet-room fallback, what the course site is for, or a choice "
                     "about one meeting - so none of them is carried here or left open for you; a "
                     "recorded choice of that kind would have stopped this plan rather than vanish.")
    else:
        lines.append("- A week overview page, then one teaching page for each meeting above, then a "
                     "separate instructor-only extra-practice section at the end. There is no "
                     "feedback page: anything you notice after teaching belongs in your own notes, "
                     "not in this document.")
    reserve = resolved.get("extra_problem_reserve") or {}
    floor = reserve.get("min_per_meeting")
    n_meetings = len(resolved.get("meeting_instances") or [])
    if teaching is not None:
        cfg = tfmt.variety_config(profile_record)
        lines.append("- Extra problems: at least %s for each learning objective and at least %s in "
                     "all. Every problem is written for this guide, is unassigned and ungraded, names "
                     "the objective it practices, and carries a setting of its own, a kind of task "
                     "and a level, a full solution with every number shown, and the common wrong "
                     "turn. The set must use new settings and several kinds of task and may not "
                     "reuse the numbers of this week's examples; those rules check the structure, "
                     "not whether the problems are good."
                     % (cfg["min_per_objective"], cfg["min_total"]))
    else:
        lines.append("- Extra practice: at least %s problem(s) for each of the %d meetings (%s in "
                     "all, at minimum), plus any that fit anywhere. Every problem is written for this "
                     "guide, is unassigned and ungraded, and carries its own worked reasoning, the "
                     "common wrong turn, and how to choose it."
                     % (floor, n_meetings, (floor or 0) * n_meetings))
    if isinstance(print_profile_record, dict):
        names = ", ".join(p.get("primitive_id", "").replace("_", " ")
                          for p in (print_profile_record.get("visual_primitives") or []))
        lines.append("- Illustrations are drawn as text-and-rule figures built for paper - %s - so "
                     "every label stays readable and every distinction still reads in black and "
                     "white. No picture files, fonts, or anything from the internet are used." % names)
    if teaching is not None:
        # DOMAIN-GENERAL FROM THE SECOND EDITION ON (CURR-HARNESS-V1-AUDIT-FIX-001): a 0.2.0 guide may teach any
        # subject, so its summary says "the subject matter"; the first edition (0.1.0, no `wording` declaration)
        # keeps "the statistics" byte for byte, as its golden summary requires.
        subject = "the subject matter" if tfmt.wording_of(profile_record) is not None else "the statistics"
        lines.append("- The content shape and the paper appearance are both fixed by the standing "
                     "house records your current default names; this plan uses them and does not "
                     "change them. Choosing those shapes was a decision about length and audience, "
                     "not a check of anything below: %s, the pacing, the examples, the "
                     "extra problems, and whether any of it suits a real class are still yours to "
                     "judge." % subject)
    else:
        lines.append("- The content shape and the paper appearance are both fixed by standing house "
                     "records you chose on 28 August 2026; this plan uses them and does not change "
                     "them. Choosing those shapes was a decision about length and audience, not a "
                     "check of anything below: the statistics, the pacing, the examples, the extra "
                     "problems, and whether any of it suits a real class are still yours to judge.")
    time_plans = resolved.get(plan_check.TIMING_DERIVED_KEY) or []
    if time_plans:
        lines.append("")
        lines.append("## Class time set aside for graded work")
        lines.append("")
        labels = {str(m.get("scope_id")): str(m.get("label")) for m in
                  (resolved.get("meeting_instances") or [])}
        for tp in time_plans:
            for a in tp.get("allocations") or []:
                extra = (" plus %d for handing out and collecting" % a["transition_minutes"]
                         if a.get("transition_minutes") else "")
                lines.append("- %s: %s (%s) is planned for %d minutes in the assessment plan; this "
                             "guide sets aside %d minutes%s, leaving %d of the meeting's %d minutes "
                             "for teaching."
                             % (labels.get(str(tp.get("scope_id")), tp.get("scope_id")),
                                a["public_label"], str(a["family"]).replace("_", " "),
                                a["planned_duration_minutes"], a["sitting_minutes"], extra,
                                tp["remaining_minutes"], tp["meeting_minutes"]))
        lines.append("- Every minute above is a planned length from the assessment plan, not a "
                     "measured time, and the guide's teaching flow around it stays flexible. "
                     "If the set-aside time and the planned length ever disagreed, this plan "
                     "would have been refused rather than quietly adjusted.")
    workload = resolved.get(plan_check.WORKLOAD_DERIVED_KEY) or []
    if workload:
        lines.append("")
        lines.append("## Graded work not scheduled into class time")
        lines.append("")
        for line in plan_check.workload_display_lines(workload):
            lines.append("- %s" % line)
    lines.append("")
    lines.append("## Your teaching decisions, carried and still open")
    lines.append("")
    decisions = resolved.get("instructor_decisions") or []
    if decisions:
        for dec in decisions:
            lines.append("- Carried exactly as you wrote it: %s" % dec.get("statement"))
    elif teaching is not None:
        lines.append("- None are carried.")
    else:
        lines.append("- None are carried; drafted help will stand beside the open choices instead.")
    covered = {str(dec.get("control_ref")) for dec in decisions if dec.get("control_ref")}
    if isinstance(profile_record, dict):
        open_controls = [c.get("control_id") for c in (profile_record.get("teaching_controls") or [])
                         if c.get("control_id") not in covered]
        if teaching is not None:
            # (corrective 002) a control the teaching format does not read is never offered as a
            # choice: its gloss would name something the guide never prints
            read = set(tfmt.read_controls(profile_record))
            open_controls = [cid for cid in open_controls if cid in read]
        for cid in open_controls:
            gloss = next((c.get("gloss") for c in (profile_record.get("teaching_controls") or [])
                          if c.get("control_id") == cid), "")
            lines.append("- Still yours to choose: %s" % (gloss or cid))
    lines.append("")
    lines.append("## Anything unresolved or conflicting")
    lines.append("")
    conflicts = resolved.get("conflicts") or []
    omissions = resolved.get("omissions") or []
    blockers = resolved.get("unresolved_blockers") or []
    if not conflicts and not omissions and not blockers:
        lines.append("- Nothing. The bound materials agree with one another.")
    for c in conflicts:
        lines.append("- Disagreement between %s and %s: %s (left visible; resolved by nobody)."
                     % (c.get("between", ["?", "?"])[0].replace("_", " "),
                        c.get("between", ["?", "?"])[1].replace("_", " "), c.get("statement")))
    for o in omissions:
        lines.append("- Not included: %s (%s)." % (o.get("what"), o.get("reason")))
    for b in blockers:
        lines.append("- Blocking: %s" % b)
    lines.append("")
    lines.append("## What one decision creates")
    lines.append("")
    folder = os.path.basename(str(resolved.get("target_root") or "").rstrip("/\\"))
    clean = str((resolved.get("delivery") or {}).get("clean_pdf_path") or "")
    lines.append("- The full private working set - the writing, the page markup, the finished PDF, "
                 "and the records behind them - in the private folder \"%s\"." % folder)
    lines.append("- One clean PDF for you, and only that PDF, saved separately as \"%s\". Nothing "
                 "else from the working set is copied there."
                 % os.path.basename(clean.rstrip("/\\")))
    lines.append("- The same single decision covers later same-plan touch-ups of the drafted help, "
                 "a fresh PDF, exact reconstruction if the folder is lost, and tidy-up after an "
                 "interruption. Changing the sources, the week, the meetings, the teaching "
                 "decisions, the shapes, the practice coverage, or either location is a new plan "
                 "and a new question.")
    lines.append("")
    lines.append("## What this does not create or allow")
    lines.append("")
    lines.append("- Nothing public, nothing posted, nothing sent to anyone, and nothing graded: no "
                 "quiz or exam content, no scoring material, and no access to any of it.")
    lines.append("- Making your PDF is not sending, sharing, printing for anyone, or publishing "
                 "it. Every one of those stays your own separate decision.")
    lines.append("- The guide carries no student information of any kind, and names no one except "
                 "an instructor this plan explicitly carries.")
    lines.append("- Saying yes does not accept the teaching content itself: the pedagogy, the "
                 "examples, the practice problems, and the arithmetic are unreviewed proposals for "
                 "you to check.")
    lines.append("")
    lines.append(APPROVAL_QUESTION)
    text = "\n".join(lines) + "\n"

    masked = text.replace(str(resolved.get("target_root") or ""), "(the private working folder)")
    masked = masked.replace(clean, "(the private PDF location)")
    hit = adc.machine_term_match(masked, exempt=("approval",))
    if hit:
        _refuse("the composed approval summary carries machine vocabulary (%r) and is refused "
                "rather than shown; plain language is a hard requirement of the intake" % hit)
    questions = [ln for ln in text.split("\n")
                 if ln.strip().endswith("?") and not ln.strip().startswith(("-", "*"))]
    if questions != [APPROVAL_QUESTION]:
        _refuse("the composed approval summary must ask exactly one question, the approval question")
    return text


def _approval_id_for(plan_id, digest):
    stem = re.sub(r"^wigp-", "", str(plan_id))[:60]
    aid = "wiga-%s-%s" % (stem, digest[:8])
    if not appr_check.APPROVAL_ID_RX.match(aid):
        _refuse("the derived approval id %r is outside the vocabulary — it is refused, never "
                "sanitized" % aid)
    return aid


def _approval_template_record(resolved, digest):
    course = resolved.get("course") or {}
    week = resolved.get("week") or {}
    return {
        "schema_type": APPROVAL_SCHEMA,
        "approval_id": _approval_id_for(resolved.get("plan_id"), digest),
        "course_title": course.get("title"),
        "week_label": "Week %s" % week.get("number"),
        "plan_ref": "",
        "plan_digest": digest,
        "summary_ref": "approval_summary.%s.md" % digest[:12],
        "summary_sha256": "",
        "target_root": resolved.get("target_root"),
        "delivery_pdf_target": (resolved.get("delivery") or {}).get("clean_pdf_path"),
        "approved_by": "",
        "recorded_by": "",
        "approved_on": "",
        "decision_source": "",
        "approval_question": APPROVAL_QUESTION,
        "response": "",
        "scope": appr_check.SCOPE,
        "covers": list(appr_check.COVERS),
        "grants_no_authority": {k: False for k in appr_check.NO_AUTHORITY_KEYS},
        "template_note": ("human-authority fields are deliberately unfilled; until a named human "
                          "decision fills approved_by / recorded_by / approved_on / response, this "
                          "file is refused as an approval"),
    }


# THE INTERFACE THAT WRITES THE RECORD, named as the operator meets it (CURR-HARNESS-V1-AUDIT-FIX-001), in the
# Course Draft style ("course draft recording interface (authoring_cli draft-approve)"). It used to say
# "(synthetic validation seam)", which the operator CLI wrote into every real approval it recorded. A caller may
# name another interface (the Studio bridge does); an approval recorded under the old label still validates,
# because recorded_by is checked only for being filled and for differing from the approver.
DEFAULT_RECORDER = "weekly instructor guide recording interface (authoring_cli weekly-guide-approve)"


def approval_problems(approval, resolved_emit, input_root):
    problems = []
    digest = plan_digest(resolved_emit)
    if approval.get("revoked"):
        problems.append("the approval is revoked — a revoked decision authorizes nothing")
    if approval.get("plan_digest") != digest:
        problems.append("MATERIAL DRIFT: the approval binds plan digest %s.. and the resolved plan "
                        "digests to %s.. — a material change to the sources, week, meeting "
                        "inventory, instructor decisions, projection, profile, privacy posture, or "
                        "target requires a revised plan and a fresh approval"
                        % (str(approval.get("plan_digest"))[:12], digest[:12]))
    if str(approval.get("target_root")) != str(resolved_emit.get("target_root")):
        problems.append("the approval binds target %r and the plan names %r — one approval, one "
                        "target" % (approval.get("target_root"), resolved_emit.get("target_root")))
    plan_delivery = str((resolved_emit.get("delivery") or {}).get("clean_pdf_path") or "")
    if str(approval.get("delivery_pdf_target") or "") != plan_delivery:
        problems.append("the approval binds the clean PDF target %r and the plan names %r — one "
                        "approval, one delivery place"
                        % (approval.get("delivery_pdf_target"), plan_delivery))
    summary_path = os.path.join(input_root, str(approval.get("summary_ref") or ""))
    if not os.path.isfile(summary_path):
        problems.append("the bound summary %r is not beside the plan" % approval.get("summary_ref"))
    else:
        with open(summary_path, "rb") as fh:
            if _sha256_bytes(fh.read()) != approval.get("summary_sha256"):
                problems.append("the summary the human read no longer hashes to the approval's "
                                "binding — a changed summary is a changed decision")
    return problems
