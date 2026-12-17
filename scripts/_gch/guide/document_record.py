"""The document record and its deterministic Markdown composition: the people kept off the page, the
document check, the meeting lines, the time plan and the workload lines.

Moved verbatim from scripts/_weekly_instructor_guide.py (CURR-HARNESS-V1-CODE-CLEANUP-001), which imports every
name defined here back, so callers keep reaching it there.
"""

import _weekly_teaching_guide_format as tfmt
import check_weekly_instructor_guide_document as doc_check
import check_weekly_instructor_guide_extra_problems as epc
import check_weekly_instructor_guide_plan_structure as plan_check
import check_weekly_instructor_guide_profile as profile_check

from _gch.guide.common import _refuse, plan_digest
from _gch.guide.visuals import _visuals_at, _visual_markdown
from _gch.guide.teaching_format import _compose_markdown_teaching


# ---------------------------------------------------------------------------------------------------
# atomic single-file writes and immutable digest-scoped artifacts
# ---------------------------------------------------------------------------------------------------


def _normalize_ws(text):
    return " ".join(str(text).split())


# ---------------------------------------------------------------------------------------------------
# the document record and its deterministic composition
# ---------------------------------------------------------------------------------------------------

def person_tokens_for(resolved_emit, approval=None):
    """The people whose identity may not reach the composed page: every carried decision's
    human plus the approver. Declared data, derived from the run's own records."""
    tokens = set()
    for dec in resolved_emit.get("instructor_decisions") or []:
        name = str(dec.get("decided_by") or "")
        if name.strip():
            tokens.add(name.strip())
            for word in name.split():
                if len(word) >= 3:
                    tokens.add(word)
    if approval is not None:
        name = str(approval.get("approved_by") or "")
        if name.strip():
            tokens.add(name.strip())
            for word in name.split():
                if len(word) >= 3:
                    tokens.add(word)
    return tuple(sorted(tokens))


def document_problems(doc, resolved_emit, profile, print_profile=None, projection=None,
                      approval=None, public_texts=None):
    """EVERY problem the document check finds, in order (CURR-HARNESS-V1-AUDIT-FIX-001): the record check's
    findings, then a course or week identity that differs from the plan's. `validate_document` refuses with
    all of them; the CLI's dry run (weekly-guide-document-check) prints them. Reads and writes nothing.
    `public_texts` (the bound public-course members' texts, which this seam holds wherever it has resolved
    the sources) is read only under the teaching format, by its number-reuse rule."""
    plan_view = dict(resolved_emit)
    plan_view["_expected_digest"] = plan_digest(resolved_emit)
    errs = list(doc_check.validate_record(doc, profile, print_profile=print_profile, plan=plan_view,
                                          projection=projection,
                                          person_tokens=person_tokens_for(resolved_emit, approval),
                                          public_texts=public_texts))
    course = resolved_emit.get("course") or {}
    if (doc.get("course") or {}).get("label") != course.get("label") or \
            (doc.get("course") or {}).get("term") != course.get("term"):
        errs.append("the document's course identity does not equal the plan's")
    if (doc.get("week") or {}).get("number") != (resolved_emit.get("week") or {}).get("number"):
        errs.append("the document's week does not equal the plan's")
    # (plan_ref equality against the plan's filename is enforced at the produce seam, which holds the path)
    return errs


def validate_document(doc, resolved_emit, profile, print_profile=None, projection=None,
                      approval=None, public_texts=None):
    """Refuse a document with EVERY problem it has, numbered (CURR-HARNESS-V1-AUDIT-FIX-001). It used to name only
    the first, so an author fixed one problem per run. A document with exactly one problem refuses with the same
    words as before."""
    errs = document_problems(doc, resolved_emit, profile, print_profile=print_profile,
                             projection=projection, approval=approval, public_texts=public_texts)
    identity = ("the document's course identity does not equal the plan's",
                "the document's week does not equal the plan's")
    if len(errs) == 1:
        _refuse(errs[0] if errs[0] in identity else "the guide document does not validate: %s" % errs[0])
    if errs:
        _refuse("the guide document does not validate (%d problems):\n%s"
                % (len(errs), "\n".join("  %d. %s" % (i, e) for i, e in enumerate(errs, 1))))
    return doc


def _meeting_by_scope(plan):
    return {str(m.get("scope_id")): m for m in ((plan or {}).get("meeting_instances") or [])}


def _meeting_when(instance):
    """The offering's own meeting line: weekday, date, and — only where the schedule declares
    them — slot and time. Nothing here is invented."""
    if not instance:
        return ""
    parts = ["%s, %s" % (str(instance.get("weekday", "")).capitalize(), instance.get("date"))]
    if instance.get("time"):
        parts.append(str(instance.get("time")))
    if instance.get("slot"):
        parts.append(str(instance.get("slot")))
    return " * ".join(parts)


# The DISPLAYED pacing of graded work (CURR-ASSESSMENT-GUIDE-METADATA-V01-001). The lines below are
# a deterministic projection of the document's `meeting_time_plans` block — which the document
# checker requires to EQUAL the resolved plan's derived block — so what the page shows and what the
# plan allocates cannot disagree, and the package check's byte-exact recomposition covers the
# rendered bytes. Every number is a PLANNED length; the wording says so on the page.
TIME_PLAN_LABEL = plan_check.TIME_PLAN_LABEL
_time_plan_lines = plan_check.time_plan_display_lines
# The graded work OUTSIDE class time (V01-002): the same discipline, printed once on the week
# overview page from the document's `assessment_workload` block, which the document checker
# requires to EQUAL the resolved plan's derived block.
WORKLOAD_LABEL = plan_check.WORKLOAD_LABEL
_workload_lines = plan_check.workload_display_lines


def _time_plan_at(doc, scope):
    for tp in (doc.get(plan_check.TIMING_DERIVED_KEY) or []):
        if isinstance(tp, dict) and str(tp.get("scope_id")) == str(scope):
            return tp
    return None


def compose_markdown(doc, profile, plan=None):
    """The teacher-facing document: a DETERMINISTIC projection of the checked record UNDER THE
    PINNED CONTENT PROFILE — labels, order, list-versus-prose, the bounded notes area, the
    unresolved questions rendered at their point of use, the derived appendix chooser, and the
    footer all come from the profile; the offering identity, dates, and times come from the plan's
    schedule-derived instances and nowhere else."""
    if tfmt.teaching_format_of(profile) is not None:
        # THE SECOND FORMAT (CURR-WEEKLY-GUIDE-TEACHING-FORMAT-V01-001), switched on only by the
        # pinned content profile's own declaration; everything below is the first format, unchanged.
        return _compose_markdown_teaching(doc, profile, plan=plan)
    course = doc.get("course") or {}
    week = doc.get("week") or {}
    proles = profile_check.roles_by_id(profile)
    pres = profile.get("presentation") or {}
    appendix = profile.get("appendix") or {}
    lead = str(pres.get("unresolved_question_lead") or "")
    instances = _meeting_by_scope(plan)
    out = []
    theme = (" - %s" % week.get("theme")) if week.get("theme") else ""
    out.append("# Week %s Instructor Guide%s" % (week.get("number"), theme))
    out.append("")
    offering = "%s-%s" % (course.get("label"), course.get("offering"))
    out.append("*%s * %s * %s*" % (offering, course.get("title"), course.get("term")))
    if plan is not None:
        pweek = plan.get("week") or {}
        span = "%s to %s" % (pweek.get("start_date"), pweek.get("end_date"))
        meetings = " * ".join(
            "%s %s" % (str(m.get("weekday", "")).capitalize(), m.get("time") or "")
            for m in (plan.get("meeting_instances") or []))
        out.append("")
        out.append("*%s * %s*" % (span, " ".join(meetings.split())))
    banner = _normalize_ws(str(pres.get("status_banner") or ""))
    if banner:
        out.append("")
        out.append("**%s**" % banner)
    out.append("")

    scope_order = ["guide"] + [s.get("scope_id") for s in (doc.get("meeting_scopes") or [])]

    def _questions_for(prole, scope):
        controls = prole.get("allowed_controls") or []
        q_scope = scope if prole.get("scope") == "meeting" else None
        return [q for q in (doc.get("open_questions") or [])
                if isinstance(q, dict) and q.get("control_ref") in controls
                and (q.get("meeting_scope") or None) == q_scope]

    def _emit_role(role, prole, scope):
        claims = [c for c in (role.get("claims") or []) if c.get("presentation") != "record_only"]
        questions = (_questions_for(prole, scope)
                     if prole.get("unresolved_treatment") == "render_question_at_point_of_use"
                     else [])
        visuals = _visuals_at(doc, scope, role.get("role_id"))
        if not claims and not questions and not visuals:
            return
        out.append("## %s" % prole.get("label"))
        out.append("")
        for c in claims:
            text = str(c.get("text") or "")
            if prole.get("render_as") == "list":
                out.append("- %s" % text)
            else:
                out.append(text)
                out.append("")
            cue = str(c.get("point_of_use_cue")
                      or (pres.get("drafted_point_of_use_cue") if c.get("mathematical") else "") or "")
            if c.get("register") == "guide_suggestion" and c.get("mathematical") is True and cue:
                out.append("*%s*" % cue)
                if prole.get("render_as") != "list":
                    out.append("")
        if prole.get("render_as") == "list" and claims:
            out.append("")
        for v in visuals:
            out.extend(_visual_markdown(v))
        for q in questions:
            out.append("*%s %s*" % (lead, q.get("question")))
            out.append("")

    roles = [r for r in (doc.get("roles") or []) if isinstance(r, dict)]
    for scope in scope_order:
        scoped = [r for r in roles if r.get("scope") == scope]
        scoped.sort(key=lambda r: (proles.get(r.get("role_id")) or {}).get("order_index") or 0)
        if scope == "guide" and doc.get(plan_check.WORKLOAD_DERIVED_KEY) is not None:
            out.append("## %s" % WORKLOAD_LABEL)
            out.append("")
            for line in _workload_lines(doc.get(plan_check.WORKLOAD_DERIVED_KEY)):
                out.append("- %s" % line)
            out.append("")
        if scope != "guide":
            label = next((s.get("label") for s in (doc.get("meeting_scopes") or [])
                          if s.get("scope_id") == scope), scope)
            out.append("---")
            out.append("")
            out.append("# %s" % label)
            when = _meeting_when(instances.get(str(scope)))
            if when:
                out.append("")
                out.append("*%s*" % when)
            out.append("")
            time_plan = _time_plan_at(doc, scope)
            if time_plan is not None:
                out.append("## %s" % TIME_PLAN_LABEL)
                out.append("")
                for line in _time_plan_lines(time_plan):
                    out.append("- %s" % line)
                out.append("")
        for role in scoped:
            prole = proles.get(role.get("role_id")) or {}
            if role.get("role_id") == "provenance_and_limits":
                continue
            if role.get("role_id") == "meeting_notes_space":
                lines_n = int(pres.get("notes_lines") or 0)
                if lines_n <= 0:
                    continue
                out.append("## %s" % prole.get("label"))
                out.append("")
                for _ in range(lines_n):
                    out.append("_" * 60)
                    out.append("")
                continue
            _emit_role(role, prole, scope)

    problems = [p for p in (doc.get("extra_problems") or []) if isinstance(p, dict)]
    if problems:
        labels = {str(s.get("scope_id")): str(s.get("label"))
                  for s in (doc.get("meeting_scopes") or []) if isinstance(s, dict)}
        out.append("---")
        out.append("")
        out.append("# %s" % appendix.get("heading"))
        out.append("")
        intro = _normalize_ws(str(appendix.get("intro_text") or ""))
        if intro:
            out.append(intro)
            out.append("")
        out.append("## Choosing a problem")
        out.append("")
        out.append("| | Problem | Fits | Kind | Reach for it when |")
        out.append("|---|---|---|---|---|")
        for row in epc.chooser_rows(problems, labels):
            out.append("| %s | %s | %s | %s | %s |"
                       % (row["display_id"], row["title"], row["fits"], row["kind"],
                          row["use_case"]))
        out.append("")
        for p in problems:
            display = str(p.get("problem_id") or "").upper()
            out.append("### %s - %s" % (display, p.get("title")))
            out.append("")
            out.append("**Use when.** %s" % _normalize_ws(str(p.get("use_case") or "")))
            out.append("")
            out.append("**Student-facing prompt.** %s" % _normalize_ws(str(p.get("prompt") or "")))
            out.append("")
            out.append("**Expected reasoning or answer cue.** %s"
                       % _normalize_ws(str(p.get("answer_cue") or "")))
            out.append("")
            out.append("**Common wrong turn.** %s" % _normalize_ws(str(p.get("wrong_turn") or "")))
            out.append("")
            if p.get("follow_up"):
                out.append("**Optional follow-up.** %s" % _normalize_ws(str(p.get("follow_up"))))
                out.append("")

    out.append("---")
    out.append("")
    out.append("*%s*" % _normalize_ws(str(pres.get("footer_text") or "")))
    return "\n".join(out) + "\n"
