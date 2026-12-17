"""The teaching format's composition (CURR-WEEKLY-GUIDE-TEACHING-FORMAT-V01-001): the shared skeleton both
teaching composers walk, the identity line, the objective headings, the Markdown composer and the
flowing layout's stylesheet.

Moved verbatim from scripts/_weekly_instructor_guide.py (CURR-HARNESS-V1-CODE-CLEANUP-001), which imports every
name defined here back, so callers keep reaching it there.
"""

import _weekly_teaching_guide_format as tfmt
import check_weekly_instructor_guide_profile as profile_check

from _gch.guide.common import _refuse
from _gch.guide.visuals import _visuals_at, _visual_markdown
from _gch.guide.document_html import _esc, _visual_html


# ---------------------------------------------------------------------------------------------------
# THE TEACHING FORMAT'S COMPOSITION (CURR-WEEKLY-GUIDE-TEACHING-FORMAT-V01-001, corrective 001)
#
# Reached only when the pinned content profile declares the teaching format; the first format's two
# composers above are byte-for-byte what they were. The same canonical record is projected into
# Markdown and self-contained HTML: ONE GUIDE FOR THE WHOLE WEEK — the week overview (with the
# numbered learning objectives and the week's open questions gathered in one list), then one section
# per learning objective in the objectives' order, then the extra problems. Nothing composed here
# reads the plan's meetings, a meeting's date or time, or the offering: the only plan facts printed
# are the course's identity, the term, and the week's date range, so the same record composes to
# the same bytes for every section of the course. One review line at the top carries the
# check-the-numbers caution; no cue follows a drafted claim. Labels, order, render form, lead-ins,
# and every size and colour come from the two pinned profiles.
# ---------------------------------------------------------------------------------------------------

def _ws(text):
    return " ".join(str(text if text is not None else "").split())


def _paragraphs(text):
    """An authored text's paragraphs: each non-empty line (a folded YAML scalar separates them with a
    blank line, a literal one with a line break), whitespace-normalized."""
    return [_ws(line) for line in str(text if text is not None else "").split("\n") if line.strip()]


def _md_quote(text):
    out = []
    for i, para in enumerate(_paragraphs(text)):
        if i:
            out.append(">")
        out.append("> %s" % para)
    return out


def _md_table(header, rows):
    out = ["| " + " | ".join(_ws(h) for h in header) + " |",
           "|" + "|".join(["---"] * len(header)) + "|"]
    for row in rows:
        out.append("| " + " | ".join(_ws(c) for c in row) + " |")
    return out


def _with_stop(title):
    title = _ws(title)
    return title if title[-1:] in ".?!:" else title + "."


def _teaching_parts(doc, profile):
    """The shared skeleton both teaching composers walk, so the Markdown and the HTML can never
    disagree about what is printed or in which order. It reads the record and the profile only."""
    proles = profile_check.roles_by_id(profile)
    roles = [r for r in (doc.get("roles") or []) if isinstance(r, dict)]

    def _sorted(scope):
        return sorted([r for r in roles if r.get("scope") == scope],
                      key=lambda r: (proles.get(r.get("role_id")) or {}).get("order_index") or 0)

    examples, checks = {}, {}
    for e in (doc.get("worked_examples") or []):
        if isinstance(e, dict):
            examples.setdefault(str(e.get("objective_scope")), []).append(e)
    for q in (doc.get("quick_checks") or []):
        if isinstance(q, dict):
            checks.setdefault(str(q.get("objective_scope")), []).append(q)
    objectives = [s for s in (doc.get("objective_scopes") or []) if isinstance(s, dict)]
    return {"proles": proles, "guide": _sorted("guide"), "by_scope": _sorted,
            "objectives": objectives, "numbers": tfmt.objective_numbers(doc),
            "label": tfmt.section_label(profile), "examples": examples, "checks": checks,
            "questions": [q for q in (doc.get("open_questions") or []) if isinstance(q, dict)],
            "problems": [p for p in (doc.get("extra_problems") or []) if isinstance(p, dict)],
            # corrective 002: the week map and the places to stop
            "week_map": tfmt.week_map(doc, profile), "week_map_decl": tfmt.week_map_decl(profile),
            "stops": {str(s.get("scope_id")): tfmt.stop_positions(s) for s in objectives},
            "stop_label": tfmt.stop_labels(profile)[0]}


def _body_claims(role):
    return [c for c in (role.get("claims") or [])
            if isinstance(c, dict) and c.get("presentation") != "record_only"]


def _goals_restate_objectives(doc, role):
    """True when `role` is the overview's learning objectives and carries nothing but the objectives'
    own statements: its printed claims are exactly the claims the objective sections bind, and no
    visual stands at it. The calm layout's week map prints those statements already (2026-12-09)."""
    if role.get("role_id") != tfmt.OBJECTIVES_ROLE or role.get("scope") != "guide":
        return False
    claims = {str(c.get("claim_id")) for c in _body_claims(role)}
    bound = {str(s.get("objective_claim")) for s in ((doc or {}).get("objective_scopes") or [])
             if isinstance(s, dict)}
    return bool(claims) and claims == bound and not _visuals_at(doc, "guide", role.get("role_id"))


def _objective_heading(doc, parts, scope_id, profile=None):
    """'<label> <n>: <objective>'. Given the content profile, the objective prints as that edition
    prints it (`tfmt.printed_objective`: the second edition drops a list item's trailing semicolon)."""
    statement = tfmt.printed_objective(doc, profile, scope_id) if profile is not None else \
        tfmt.objective_statement(doc, scope_id)
    return "%s %s: %s" % (parts["label"], parts["numbers"].get(str(scope_id), "?"), statement)


def _teaching_identity(doc, plan):
    """The ONE identity line: the course, its title, the term, and the week's date range. It names no
    section, meeting, weekday, or time, so every section's guide carries the same line."""
    course = doc.get("course") or {}
    parts = [str(course.get("label") or ""), str(course.get("title") or ""),
             str(course.get("term") or "")]
    if plan is not None:
        parts.append(tfmt.week_span(plan))
    return " · ".join(p for p in parts if p)


def _compose_markdown_teaching(doc, profile, plan=None):
    week = doc.get("week") or {}
    pres = profile.get("presentation") or {}
    appendix = profile.get("appendix") or {}
    tf = tfmt.teaching_format_of(profile) or {}
    parts = _teaching_parts(doc, profile)
    proles = parts["proles"]
    out = []
    theme = (" - %s" % week.get("theme")) if week.get("theme") else ""
    out.append("# Week %s Instructor Guide%s" % (week.get("number"), theme))
    out.append("")
    out.append("*%s*" % _teaching_identity(doc, plan))
    banner = _ws(pres.get("status_banner"))
    if banner:
        out.append("")
        out.append("**%s**" % banner)
    out.append("")

    def _role(role, scope):
        prole = proles.get(role.get("role_id")) or {}
        claims = _body_claims(role)
        visuals = _visuals_at(doc, scope, role.get("role_id"))
        if not claims and not visuals:
            return
        out.append("## %s" % prole.get("label"))
        out.append("")
        if prole.get("lead_in"):
            out.append(_ws(prole.get("lead_in")))
            out.append("")
        form = prole.get("render_as")
        if form == "list":
            for c in claims:
                if c.get("student_says"):
                    out.append('- **"%s"** %s' % (_ws(c.get("student_says")), _ws(c.get("text"))))
                else:
                    out.append("- %s" % _ws(c.get("text")))
            out.append("")
        elif form == "numbered":
            for i, c in enumerate(claims, 1):
                out.append("%d. %s" % (i, _ws(c.get("text"))))
            out.append("")
        else:
            for c in claims:
                if c.get("subheading"):
                    out.append("### %s" % _ws(c.get("subheading")))
                    out.append("")
                for para in _paragraphs(c.get("text")):
                    out.append(para)
                    out.append("")
                if c.get("board"):
                    out.extend(_md_quote(c.get("board")))
                    out.append("")
        for v in visuals:
            out.extend(_visual_markdown(v))

    def _stop(scope, position):
        # corrective 002: a marked place to stop prints in place as one line
        out.append("**%s:** %s" % (parts["stop_label"],
                                   tfmt.stop_words(position, parts["examples"].get(str(scope)) or [])))
        out.append("")

    def _ask(questions):
        # corrective 002: questions to pose while working the example, under one label
        out.append("**Ask the class**")
        out.append("")
        for q in questions:
            out.append("- %s **Expected answer.** %s" % (_ws(q.get("question")),
                                                         _ws(q.get("expected_answer"))))
        out.append("")

    def _examples(role, scope):
        prole = proles.get(role.get("role_id")) or {}
        out.append("## %s" % prole.get("label"))
        out.append("")
        for c in _body_claims(role):
            for para in _paragraphs(c.get("text")):
                out.append(para)
                out.append("")
        stops = parts["stops"].get(str(scope)) or []
        for k, e in enumerate(parts["examples"].get(str(scope)) or [], 1):
            out.append("### Example %d: %s" % (k, _ws(e.get("title"))))
            out.append("")
            if tfmt.has_feature(profile, "example_setting_printed"):
                # (0.2.0) the setting prints in the example's header
                out.append("*Setting: %s*" % _ws(e.get("setting")))
                out.append("")
            out.append("Write the problem on the board:")
            out.append("")
            out.extend(_md_quote(e.get("statement")))
            out.append("")
            table = e.get("table")
            # corrective 002: a data table prints with the problem, a result table after the steps
            if isinstance(table, dict) and tfmt.table_kind(e) != "result":
                out.extend(_md_table(table.get("header") or [], table.get("rows") or []))
                out.append("")
            for j, step in enumerate(e.get("steps") or [], 1):
                if not isinstance(step, dict):
                    continue
                head = "Step %d." % j
                if step.get("title"):
                    head += " " + _with_stop(step.get("title"))
                paras = _paragraphs(step.get("text"))
                out.append("**%s** %s" % (head, paras[0] if paras else ""))
                out.append("")
                for para in paras[1:]:
                    out.append(para)
                    out.append("")
                if isinstance(step.get("table"), dict):
                    # (0.2.0) a step's own table; a first-edition record carries none
                    out.extend(_md_table(step["table"].get("header") or [],
                                         step["table"].get("rows") or []))
                    out.append("")
                if tfmt.ask_at(e, j):
                    _ask(tfmt.ask_at(e, j))
            if isinstance(table, dict) and tfmt.table_kind(e) == "result":
                out.extend(_md_table(table.get("header") or [], table.get("rows") or []))
                out.append("")
            if tfmt.ask_at(e, None):
                _ask(tfmt.ask_at(e, None))
            for label, key in (("Answer.", "answer"), ("Point to emphasize.", "emphasize"),
                               ("Common error.", "common_error")):
                paras = _paragraphs(e.get(key))
                out.append("**%s** %s" % (label, paras[0] if paras else ""))
                out.append("")
                for para in paras[1:]:
                    out.append(para)
                    out.append("")
            if str(e.get("example_id")) in stops:
                _stop(scope, str(e.get("example_id")))

    def _week_map():
        # corrective 002: composed from the record, never authored
        decl = parts["week_map_decl"]
        if not parts["week_map"]:
            return
        out.append("## %s" % _ws(decl.get("label")))
        out.append("")
        lead = _ws(decl.get("lead_in"))
        if lead:
            out.append(lead)
            out.append("")
        for entry in parts["week_map"]:
            out.append("**%s**" % _ws(entry["heading"]))
            out.append("")
            for lab, text in entry["lines"]:
                out.append("- %s: %s" % (_ws(lab), _ws(text)))
            out.append("")

    def _quick_check(role, scope):
        prole = proles.get(role.get("role_id")) or {}
        out.append("## %s" % prole.get("label"))
        out.append("")
        if prole.get("lead_in"):
            out.append(_ws(prole.get("lead_in")))
            out.append("")
        for c in _body_claims(role):
            for para in _paragraphs(c.get("text")):
                out.append(para)
                out.append("")
        for q in parts["checks"].get(str(scope)) or []:
            out.extend(_md_quote(q.get("question")))
            out.append("")
            paras = _paragraphs(q.get("expected_answer"))
            out.append("**Expected answer.** %s" % (paras[0] if paras else ""))
            out.append("")
            for para in paras[1:]:
                out.append(para)
                out.append("")

    # --- the week overview: the week map first, at the top of the first page, where a one-page map
    # always fits (corrective 002), then the overview's sections ---
    _week_map()
    for role in parts["guide"]:
        if role.get("role_id") == "provenance_and_limits":
            continue
        _role(role, "guide")
    if parts["questions"]:
        out.append("## %s" % tf.get("gathered_questions_label"))
        out.append("")
        lead = _ws(pres.get("unresolved_question_lead"))
        if lead:
            out.append(lead)
            out.append("")
        for q in parts["questions"]:
            out.append("- %s" % _ws(q.get("question")))
        out.append("")

    # --- one section per learning objective, in the objectives' order ---
    if parts["objectives"]:
        out.append("---")
        out.append("")
    for s in parts["objectives"]:
        scope = s.get("scope_id")
        out.append("# %s" % _objective_heading(doc, parts, scope, profile))
        out.append("")
        for role in parts["by_scope"](scope):
            rid = role.get("role_id")
            prole = proles.get(rid) or {}
            if rid == tfmt.NOTES_ROLE:
                lines_n = int(pres.get("notes_lines") or 0)
                if lines_n <= 0:
                    continue
                out.append("## %s" % prole.get("label"))
                out.append("")
                for _ in range(lines_n):
                    out.append("_" * 60)
                    out.append("")
                continue
            if rid == tfmt.WORKED_EXAMPLES_ROLE and role.get("status") == "satisfied":
                _examples(role, scope)
            elif rid == tfmt.QUICK_CHECK_ROLE and role.get("status") == "satisfied":
                _quick_check(role, scope)
            else:
                _role(role, scope)
                if rid == tfmt.LECTURE_ROLE and tfmt.STOP_AFTER_LECTURE in (
                        parts["stops"].get(str(scope)) or []):
                    _stop(scope, tfmt.STOP_AFTER_LECTURE)

    # --- the extra problems, after the objectives' sections ---
    problems = parts["problems"]
    if problems:
        out.append("---")
        out.append("")
        out.append("# %s" % appendix.get("heading"))
        out.append("")
        intro = _ws(appendix.get("intro_text"))
        if intro:
            out.append(intro)
            out.append("")
        out.append("| # | Setting | Task | Level | %s |" % parts["label"])
        out.append("|---|---|---|---|---|")
        for row in tfmt.teaching_chooser_rows(problems, parts["numbers"]):
            out.append("| %s | %s | %s | %s | %s |" % (row["display_id"], row["setting"],
                                                     row["task"], row["level"], row["objective"]))
        out.append("")
        for p in problems:
            out.append("### %s. %s" % (str(p.get("problem_id") or "").upper(), _ws(p.get("title"))))
            out.append("")
            out.append("*%s · %s · %s*" % (
                tfmt.objective_phrase(p.get("objectives"), parts["numbers"], parts["label"]),
                str(p.get("task_type") or "").capitalize(), str(p.get("level") or "").capitalize()))
            out.append("")
            out.extend(_md_quote(p.get("prompt")))
            out.append("")
            subparts = tfmt.parts_of(p)
            for x in subparts:
                # (0.2.0) lettered parts; a first-edition record carries none
                out.append("- **(%s)** %s" % (x.get("label"), _ws(x.get("prompt"))))
            if subparts:
                out.append("")
            table = p.get("table")
            if isinstance(table, dict):
                out.extend(_md_table(table.get("header") or [], table.get("rows") or []))
                out.append("")
            if tfmt.data_source_line(p):
                # corrective 002: a real-data problem names its source under the problem
                out.append("**Data:** %s" % tfmt.data_source_line(p))
                out.append("")
            if subparts:
                out.append("**Solution.**")
                out.append("")
                for x in subparts:
                    out.append("- **(%s)** %s" % (x.get("label"), _ws(x.get("walkthrough"))))
                out.append("")
                for para in _paragraphs(p.get("walkthrough")):
                    out.append(para)
                    out.append("")
            for label, key in ((() if subparts else (("Solution.", "walkthrough"),)) +
                               (("Common wrong turn.", "wrong_turn"), ("Follow-up.", "follow_up"))):
                paras = _paragraphs(p.get(key))
                if not paras:
                    continue
                out.append("**%s** %s" % (label, paras[0]))
                out.append("")
                for para in paras[1:]:
                    out.append(para)
                    out.append("")

    out.append("---")
    out.append("")
    out.append("*%s*" % _ws(pres.get("footer_text")))
    return "\n".join(out) + "\n"


def _teaching_stylesheet(print_profile):
    """The flowing layout's print stylesheet, built ENTIRELY from the pinned print profile's tokens
    and its `layout` declaration: one column; the overview first, its week map kept on one page; the
    learning objectives' sections following it directly and flowing one after another; the extra
    problems on a new page, each solution kept with its common wrong turn; table cells that wrap.
    Sizes, colours, margins, and the line height all come from the profile; no external font, image,
    script, stylesheet, or network reference is emitted. Page breaks are declared BEFORE a block and
    never after one, so no blank sheet can be claimed between two."""
    layout = tfmt.flowing_layout_of(print_profile)
    if layout is None:
        _refuse("the teaching format composes only under a print profile that declares the flowing "
                "layout — the two halves of the second format are a pair")
    page = print_profile.get("page") or {}
    pal = print_profile.get("palette") or {}
    neutrals = pal.get("neutrals") or {}
    accent = (pal.get("accent") or {}).get("value") or ""
    ty = print_profile.get("typography") or {}
    missing = [k for k in ("paper", "stone_50", "stone_100", "stone_200", "stone_300", "stone_700",
                           "stone_900", "muted", "rule_strong", "wash") if not neutrals.get(k)]
    if missing or not accent:
        _refuse("the pinned print profile does not carry the closed palette this composer emits "
                "(missing %s)" % (missing + ([] if accent else ["accent"])))
    need = ("body_pt", "visual_label_pt", "visual_value_pt", "visual_title_pt", "visual_lead_pt",
            "chrome_pt", "footer_pt", "caption_pt", "heading_h1_pt", "heading_h2_pt",
            "heading_h3_pt")
    absent = [k for k in need if not isinstance(ty.get(k), (int, float))]
    if absent:
        _refuse("the pinned print profile does not carry the typography tokens this composer emits "
                "(missing %s)" % absent)
    return """
:root{
  --paper:%(paper)s; --s50:%(s50)s; --s100:%(s100)s; --s200:%(s200)s; --s300:%(s300)s;
  --s700:%(s700)s; --s900:%(s900)s; --muted:%(muted)s; --accent:%(accent)s;
  --rule-strong:%(rule_strong)s; --wash:%(wash)s;
}
*{box-sizing:border-box}
@page{size:%(size)s; margin:%(mv).2fin %(mh).2fin;}
html,body{background:var(--paper)}
body{margin:0;padding:0;color:var(--s700);
  font-family:system-ui,-apple-system,"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif;
  font-size:%(body).2fpt;line-height:%(lh).2f}
h1,h2,h3,h4{color:var(--s900);font-weight:600;line-height:1.25;break-after:avoid;page-break-after:avoid}
h1{font-size:%(h1).2fpt;margin:0 0 .06in}
h2{font-size:%(h2).2fpt;margin:.2in 0 .07in;padding-bottom:.02in;border-bottom:1px solid var(--s200)}
h3{font-size:%(h3).2fpt;margin:.14in 0 .05in}
p{margin:0 0 .08in}
ul{list-style:none;margin:0 0 .09in;padding-left:.2in}
ol{margin:0 0 .09in;padding-left:.28in}
ul > li{position:relative}
ul > li::before{content:"-";position:absolute;left:-.15in;color:var(--muted)}
li{margin-bottom:.04in}
strong,b{color:var(--s900);font-weight:600}
/* ONE COLUMN, FLOWING. The overview runs first and the objectives' sections follow it directly
   (corrective 002), one after another; the extra problems begin a new page. Breaks are declared
   BEFORE a block, never after one. */
.xp{break-before:page;page-break-before:always}
.obj{margin-top:.34in;padding-top:.12in;border-top:2px solid var(--s300)}
/* each objective's heading leads its section at the title size, so the spine scans */
.obj > h1{font-size:%(h1).2fpt;margin:0 0 .1in}
/* the week map stays on one page; what students should leave with opens each objective in a box */
.wmap{break-inside:avoid;page-break-inside:avoid}
.wm-obj{margin:.07in 0 .06in}
.wm-h{margin:0 0 .02in;font-weight:600;color:var(--s900)}
.wmap ul{margin:0 0 .02in}
.wmap li{margin-bottom:.015in}
.take{padding:.04in .12in .02in;border:1px solid var(--s300);background:var(--s50);
  break-inside:avoid;page-break-inside:avoid}
.take h2{border-bottom:none;margin-top:.04in}
/* a place to stop: one line, kept with what it follows */
.stop{margin:.1in 0 .12in;padding:.04in .1in;border-top:1px dashed var(--s300);
  border-bottom:1px dashed var(--s300);color:var(--s900);break-before:avoid;page-break-before:avoid}
.stop b{color:var(--accent)}
/* ask the class: one or two questions to pose while working, each with its expected answer */
.ask{margin:.04in 0 .1in;padding:.05in .1in;border-left:3px solid var(--accent);background:var(--paper);
  break-inside:avoid;page-break-inside:avoid}
.ask-l{margin:0 0 .03in;font-weight:700;color:var(--s900)}
.ask-q{margin:0 0 .02in;color:var(--s900)}
.ask-a{margin:0 0 .05in}
.ask-a:last-child{margin-bottom:0}
/* a real-data problem's source, under the problem */
.data{margin:0 0 .08in;color:var(--muted)}
/* an extra problem's solution stays with its common wrong turn; the footer stays with the last one */
.sol{break-inside:avoid;page-break-inside:avoid}
/* a notes box, and a problem's or an example's small table, never split; a table stays with the
   statement or prompt it belongs to */
.notes,.ex table,.prob table{break-inside:avoid;page-break-inside:avoid}
.ex-head + table,.prob-head + table{break-before:avoid;page-break-before:avoid}
.pgid{display:flex;justify-content:space-between;gap:1rem;align-items:baseline;
  font-size:%(chrome).2fpt;letter-spacing:.08em;text-transform:uppercase;color:var(--muted);
  border-bottom:1px solid var(--s200);padding-bottom:.03in;margin-bottom:.1in}
.pgid .r{color:var(--accent);font-weight:700}
.sub{margin:0 0 .08in;font-size:%(body).2fpt;color:var(--muted)}
.review{margin:.04in 0 .14in;padding:.06in .1in;background:var(--paper);
  border:1px solid var(--s300);border-left:3px solid var(--accent);font-weight:600;color:var(--s900)}
.blk{margin:0 0 .1in}
.lead{color:var(--muted);margin:0 0 .06in}
.board{margin:.04in 0 .12in;padding:.07in .12in;border:1px solid var(--s300);background:var(--s50);
  break-inside:avoid;page-break-inside:avoid}
.board p{margin:0 0 .04in;color:var(--s900)}
.board p:last-child{margin-bottom:0}
.notes{margin:.1in 0 0;padding:.05in .08in .06in;border:1px solid var(--s300)}
.notes .lbl{display:block;font-size:%(chrome).2fpt;letter-spacing:.09em;text-transform:uppercase;
  color:var(--s900);font-weight:700;margin-bottom:.04in}
.rule{height:.22in;border-bottom:1px solid var(--s300)}
/* TABLE CELLS WRAP: no cell is held to one line, so nothing is cut to fit a column. */
table{width:100%%;border-collapse:collapse;font-size:%(body).2fpt;margin:.04in 0 .1in}
th,td{text-align:left;vertical-align:top;padding:.035in .07in;border-bottom:1px solid var(--s300);
  white-space:normal;overflow-wrap:break-word}
thead th{color:var(--s900);font-weight:600;border-bottom:1pt solid var(--rule-strong)}
tr{break-inside:avoid;page-break-inside:avoid}
.ex{margin:.1in 0 .16in;padding-left:.14in;border-left:2px solid var(--s200)}
.ex-head,.prob-head,.keep,.part,.qc{break-inside:avoid;page-break-inside:avoid}
.intro{break-after:avoid;page-break-after:avoid}
.step{margin:0 0 .08in;break-inside:avoid;page-break-inside:avoid}
.prob{margin:0 0 .2in}
.prob h3{break-after:avoid;page-break-after:avoid}
.meta{margin:0 0 .05in;color:var(--muted)}
.prompt{margin:.04in 0 .1in;padding:.06in .12in;border-left:3px solid var(--s300);background:var(--s50)}
.prompt p{margin:0 0 .05in}
.prompt p:last-child{margin-bottom:0}
/* --- print-native primitives: every label is real text at a governed size; table cells wrap --- */
figure{margin:.08in 0;padding:0;break-inside:avoid;page-break-inside:avoid}
figcaption{margin-top:.04in;padding-left:.06in;border-left:2px solid var(--s200);
  font-size:%(caption).2fpt;color:var(--muted)}
.arc{display:grid;align-items:stretch;gap:.06in}
.arc-card{border:1px solid var(--s300);padding:.05in .07in;background:var(--paper)}
.arc-day{display:block;font-size:%(vlabel).2fpt;font-weight:700;letter-spacing:.09em;
  text-transform:uppercase;color:var(--accent)}
.arc-role{display:block;font-size:%(vlabel).2fpt;font-weight:700;color:var(--s900);margin-top:.01in}
.arc-q{margin:.03in 0;font-size:%(vlead).2fpt;color:var(--s900)}
.arc-sub{margin:0;font-size:%(vlabel).2fpt;color:var(--muted)}
.arc-sep{align-self:center;font-size:%(vtitle).2fpt;color:var(--accent);font-weight:700;line-height:1}
.arc-strip{margin-top:.06in;border:1px solid var(--s300);padding:.04in .07in;
  font-size:%(vvalue).2fpt;color:var(--s900);text-align:center}
table.anat{width:100%%;font-size:%(vvalue).2fpt}
table.anat th,table.anat td{border:1px solid var(--s300);padding:.02in .05in;white-space:normal}
table.anat thead th{background:var(--wash);font-weight:600;font-size:%(vlabel).2fpt}
table.anat tr.casemark td,table.anat tr.casemark th{border-top:1.5pt solid var(--accent);
  border-bottom:1.5pt solid var(--accent)}
table.anat td.valmark{box-shadow:inset 0 0 0 1.5pt var(--accent);font-weight:700}
.tagcol{font-size:%(vlabel).2fpt;letter-spacing:.07em;text-transform:uppercase;color:var(--accent);
  font-weight:700}
/* the shared table primitive always emits a tag column; where no row carries a tag every cell of it
   is empty, and the flowing layout does not print an empty column */
table.anat:not(:has(tr.casemark)) thead th:last-child,
table.anat:not(:has(tr.casemark)) td.tagcol{display:none}
.anat-key{margin:.04in 0 0;padding:0;list-style:none;font-size:%(vlabel).2fpt;color:var(--s900)}
.anat-key li{margin:0 0 .015in}
.anat-key li::before{content:none}
.anat-key b{color:var(--accent);font-weight:700;letter-spacing:.06em;text-transform:uppercase;
  margin-right:.3em}
.vgrid{display:grid;grid-template-columns:1fr 1fr;gap:.06in}
.vcard{border:1px solid var(--s300);padding:.05in .065in;background:var(--paper)}
.vfam{display:block;font-size:%(vlabel).2fpt;letter-spacing:.08em;text-transform:uppercase;
  color:var(--muted);font-weight:700}
.vtype{display:block;font-size:%(vtitle).2fpt;font-weight:700;color:var(--s900);margin:.005in 0 .015in}
.vcue{margin:0 0 .015in;font-size:%(vvalue).2fpt;color:var(--s900)}
.vex{margin:0;font-size:%(vvalue).2fpt;color:var(--muted)}
.spread{border:1px solid var(--s300);padding:.05in .07in .04in;background:var(--paper)}
.sp-head{display:flex;justify-content:space-between;gap:.5rem;font-size:%(vvalue).2fpt;
  margin-bottom:.015in}
.sp-name{font-weight:700;color:var(--s900)}
.sp-stat{color:var(--muted)}
.sp-track{position:relative;height:.38in;border-bottom:1px solid var(--s300)}
.sp-dot{position:absolute;width:.08in;height:.08in;margin-left:-.04in;border-radius:50%%;
  background:var(--s900)}
.sp-mean{position:absolute;top:0;bottom:0;width:0;border-left:1.5pt dashed var(--accent)}
.sp-meanlbl{position:absolute;top:0;font-size:%(vlabel).2fpt;font-weight:700;color:var(--accent);
  white-space:nowrap;transform:translateX(.05in)}
.sp-axis{position:relative;height:.2in;font-size:%(vlabel).2fpt;color:var(--muted)}
.sp-tick{position:absolute;transform:translateX(-50%%)}
.sp-tick.t-first{transform:none}
.sp-tick.t-last{transform:translateX(-100%%)}
.sp-vals{margin:.03in 0 0;font-size:%(vvalue).2fpt;color:var(--s900)}
.ladder{display:grid;gap:.04in}
.rung{border:1px solid var(--s300);border-left:2.5pt solid var(--accent);padding:.04in .065in;
  background:var(--paper)}
.rung-n{display:block;font-size:%(vlabel).2fpt;letter-spacing:.08em;text-transform:uppercase;
  color:var(--accent);font-weight:700}
.rung-t{margin:.006in 0 .015in;font-size:%(vlead).2fpt;color:var(--s900)}
.rung-note{margin:0;font-size:%(vlabel).2fpt;color:var(--muted)}
.rung-arrow{text-align:center;font-size:%(vtitle).2fpt;color:var(--accent);line-height:.6;
  margin:-.01in 0}
.app-note{margin:0 0 .12in;padding:.06in .1in;border:1px solid var(--s300);font-size:%(body).2fpt}
.foot{margin-top:.18in;padding-top:.08in;border-top:1px solid var(--s200);
  font-size:%(footer).2fpt;color:var(--muted);break-inside:avoid;page-break-inside:avoid;
  break-before:avoid;page-break-before:avoid}
""" % {
        "paper": neutrals.get("paper"),
        "s50": neutrals.get("stone_50"),
        "s100": neutrals.get("stone_100"),
        "s200": neutrals.get("stone_200"),
        "s300": neutrals.get("stone_300"),
        "s700": neutrals.get("stone_700"),
        "s900": neutrals.get("stone_900"),
        "muted": neutrals.get("muted"),
        "rule_strong": neutrals.get("rule_strong"),
        "wash": neutrals.get("wash"),
        "accent": accent,
        "size": page.get("size", "letter"),
        "mv": float(page.get("margin_vertical_in", 0.6)),
        "mh": float(page.get("margin_horizontal_in", 0.75)),
        "body": float(ty.get("body_pt")),
        "lh": float(layout.get("body_line_height")),
        "chrome": float(ty.get("chrome_pt")),
        "footer": float(ty.get("footer_pt")),
        "caption": float(ty.get("caption_pt")),
        "vlabel": float(ty.get("visual_label_pt")),
        "vvalue": float(ty.get("visual_value_pt")),
        "vtitle": float(ty.get("visual_title_pt")),
        "vlead": float(ty.get("visual_lead_pt")),
        "h1": float(ty.get("heading_h1_pt")),
        "h2": float(ty.get("heading_h2_pt")),
        "h3": float(ty.get("heading_h3_pt")),
    }


def _html_paras(text, cls=None):
    attr = ' class="%s"' % cls if cls else ""
    return ["<p%s>%s</p>" % (attr, _esc(p)) for p in _paragraphs(text)]


def _html_table(header, rows, cls=None):
    out = ['<table%s><thead><tr>' % (' class="%s"' % cls if cls else "")]
    out.extend("<th>%s</th>" % _esc(_ws(h)) for h in header)
    out.append("</tr></thead><tbody>")
    for row in rows:
        out.append("<tr>" + "".join("<td>%s</td>" % _esc(_ws(c)) for c in row) + "</tr>")
    out.append("</tbody></table>")
    return out


def _compose_html_teaching(doc, profile, print_profile, plan=None):
    course = doc.get("course") or {}
    week = doc.get("week") or {}
    pres = profile.get("presentation") or {}
    appendix = profile.get("appendix") or {}
    tf = tfmt.teaching_format_of(profile) or {}
    parts = _teaching_parts(doc, profile)
    proles = parts["proles"]
    theme = str(week.get("theme") or "")
    ident = "%s &#183; %s &#183; Week %s" % (_esc(course.get("label")), _esc(course.get("term")),
                                             _esc(week.get("number")))
    out = ["<!DOCTYPE html>", '<html lang="en"><head><meta charset="utf-8">',
           "<title>Week %s Instructor Guide - %s - %s</title>"
           % (_esc(week.get("number")), _esc(theme), _esc(course.get("label"))),
           "<style>%s</style></head><body>" % _teaching_stylesheet(print_profile)]

    def _pgid(word):
        return ('<div class="pgid"><span>%s</span><span class="r">%s</span></div>'
                % (ident, _esc(word)))

    def _role(role, scope, sink):
        prole = proles.get(role.get("role_id")) or {}
        claims = _body_claims(role)
        visuals = _visuals_at(doc, scope, role.get("role_id"))
        if not claims and not visuals:
            return
        # (corrective 002) what students should leave with opens each objective, set off in a box
        sink.append('<div class="blk take">' if role.get("role_id") == tfmt.TAKEAWAYS_ROLE
                    else '<div class="blk">')
        sink.append("<h2>%s</h2>" % _esc(prole.get("label")))
        if prole.get("lead_in"):
            sink.append('<p class="lead">%s</p>' % _esc(_ws(prole.get("lead_in"))))
        form = prole.get("render_as")
        if form == "list" and claims:
            sink.append("<ul>")
            for c in claims:
                if c.get("student_says"):
                    sink.append("<li><b>&quot;%s&quot;</b> %s</li>"
                                % (_esc(_ws(c.get("student_says"))), _esc(_ws(c.get("text")))))
                else:
                    sink.append("<li>%s</li>" % _esc(_ws(c.get("text"))))
            sink.append("</ul>")
        elif form == "numbered" and claims:
            sink.append("<ol>")
            for c in claims:
                sink.append("<li>%s</li>" % _esc(_ws(c.get("text"))))
            sink.append("</ol>")
        else:
            for c in claims:
                if c.get("subheading"):
                    sink.append("<h3>%s</h3>" % _esc(_ws(c.get("subheading"))))
                if c.get("board"):
                    # a claim that introduces a board text is kept on one page with it
                    sink.append('<div class="keep">')
                    sink.extend(_html_paras(c.get("text")))
                    sink.append('<div class="board">')
                    sink.extend(_html_paras(c.get("board")))
                    sink.append("</div></div>")
                else:
                    sink.extend(_html_paras(c.get("text")))
        for v in visuals:
            sink.extend(_visual_html(v))
        sink.append("</div>")

    def _examples(role, scope, sink):
        prole = proles.get(role.get("role_id")) or {}
        sink.append('<div class="blk">')
        sink.append("<h2>%s</h2>" % _esc(prole.get("label")))
        intro = [p for c in _body_claims(role) for p in _html_paras(c.get("text"))]
        if intro:
            # the section's opening lines travel to the next page with the first example
            sink.append('<div class="intro">')
            sink.extend(intro)
            sink.append("</div>")
        stops = parts["stops"].get(str(scope)) or []
        for k, e in enumerate(parts["examples"].get(str(scope)) or [], 1):
            sink.append('<div class="ex">')
            # the heading, its lead, and the statement on the board stay on one page together
            sink.append('<div class="ex-head">')
            sink.append("<h3>Example %d: %s</h3>" % (k, _esc(_ws(e.get("title")))))
            sink.append('<p class="lead">Write the problem on the board:</p>')
            sink.append('<div class="board">')
            sink.extend(_html_paras(e.get("statement")))
            sink.append("</div></div>")
            table = e.get("table")
            # (corrective 002) a data table prints with the problem, a result table after the steps
            if isinstance(table, dict) and tfmt.table_kind(e) != "result":
                sink.extend(_html_table(table.get("header") or [], table.get("rows") or []))
            for j, step in enumerate(e.get("steps") or [], 1):
                if not isinstance(step, dict):
                    continue
                head = "Step %d." % j
                if step.get("title"):
                    head += " " + _with_stop(step.get("title"))
                paras = _paragraphs(step.get("text"))
                sink.append('<div class="step"><p><b>%s</b> %s</p>%s</div>'
                            % (_esc(head), _esc(paras[0] if paras else ""),
                               "".join("<p>%s</p>" % _esc(p) for p in paras[1:])))
                if tfmt.ask_at(e, j):
                    sink.extend(_ask_html(tfmt.ask_at(e, j)))
            if isinstance(table, dict) and tfmt.table_kind(e) == "result":
                sink.extend(_html_table(table.get("header") or [], table.get("rows") or [],
                                        cls="result"))
            if tfmt.ask_at(e, None):
                sink.extend(_ask_html(tfmt.ask_at(e, None)))
            for label, key in (("Answer.", "answer"), ("Point to emphasize.", "emphasize"),
                               ("Common error.", "common_error")):
                paras = _paragraphs(e.get(key))
                sink.append('<div class="part"><p><b>%s</b> %s</p>%s</div>'
                            % (_esc(label), _esc(paras[0] if paras else ""),
                               "".join("<p>%s</p>" % _esc(p) for p in paras[1:])))
            sink.append("</div>")
            if str(e.get("example_id")) in stops:
                sink.append(_stop_html(scope, str(e.get("example_id"))))
        sink.append("</div>")

    def _stop_html(scope, position):
        # (corrective 002) a marked place to stop, in place, as one line
        return ('<p class="stop"><b>%s:</b> %s</p>'
                % (_esc(parts["stop_label"]),
                   _esc(tfmt.stop_words(position, parts["examples"].get(str(scope)) or []))))

    def _ask_html(questions):
        # (corrective 002) questions to pose while working the example, under one label
        items = ['<div class="ask"><p class="ask-l">Ask the class</p>']
        for q in questions:
            items.append('<p class="ask-q">%s</p><p class="ask-a"><b>Expected answer.</b> %s</p>'
                         % (_esc(_ws(q.get("question"))), _esc(_ws(q.get("expected_answer")))))
        items.append("</div>")
        return items

    def _week_map(sink):
        # (corrective 002) composed from the record, never authored; kept on one page
        decl = parts["week_map_decl"]
        if not parts["week_map"]:
            return
        sink.append('<div class="blk wmap">')
        sink.append("<h2>%s</h2>" % _esc(_ws(decl.get("label"))))
        if _ws(decl.get("lead_in")):
            sink.append('<p class="lead">%s</p>' % _esc(_ws(decl.get("lead_in"))))
        for entry in parts["week_map"]:
            sink.append('<div class="wm-obj"><p class="wm-h">%s</p><ul>' % _esc(_ws(entry["heading"])))
            for lab, text in entry["lines"]:
                sink.append("<li><b>%s:</b> %s</li>" % (_esc(_ws(lab)), _esc(_ws(text))))
            sink.append("</ul></div>")
        sink.append("</div>")

    def _quick_check(role, scope, sink):
        prole = proles.get(role.get("role_id")) or {}
        # the label, its lead-in, the question, and the expected answer stay on one page together
        sink.append('<div class="blk qc">')
        sink.append("<h2>%s</h2>" % _esc(prole.get("label")))
        if prole.get("lead_in"):
            sink.append('<p class="lead">%s</p>' % _esc(_ws(prole.get("lead_in"))))
        for c in _body_claims(role):
            sink.extend(_html_paras(c.get("text")))
        for q in parts["checks"].get(str(scope)) or []:
            sink.append('<div class="board">')
            sink.extend(_html_paras(q.get("question")))
            sink.append("</div>")
            paras = _paragraphs(q.get("expected_answer"))
            sink.append("<p><b>Expected answer.</b> %s</p>" % _esc(paras[0] if paras else ""))
            sink.extend("<p>%s</p>" % _esc(x) for x in paras[1:])
        sink.append("</div>")

    # --- the week overview ---
    out.append('<section class="ov">')
    out.append(_pgid("Weekly overview"))
    out.append("<h1>Week %s Instructor Guide - %s</h1>" % (_esc(week.get("number")), _esc(theme)))
    sub = [course.get("title"), course.get("term")] + ([tfmt.week_span(plan)] if plan is not None else [])
    out.append('<p class="sub">%s</p>' % " &#183; ".join(_esc(x) for x in sub if x))
    banner = _ws(pres.get("status_banner"))
    if banner:
        out.append('<div class="review">%s</div>' % _esc(banner))
    _week_map(out)
    for role in parts["guide"]:
        if role.get("role_id") == "provenance_and_limits":
            continue
        _role(role, "guide", out)
    if parts["questions"]:
        out.append('<div class="blk choices">')
        out.append("<h2>%s</h2>" % _esc(tf.get("gathered_questions_label")))
        lead = _ws(pres.get("unresolved_question_lead"))
        if lead:
            out.append('<p class="lead">%s</p>' % _esc(lead))
        out.append("<ul>")
        for q in parts["questions"]:
            out.append("<li>%s</li>" % _esc(_ws(q.get("question"))))
        out.append("</ul>")
        out.append("</div>")
    out.append("</section>")

    # --- the learning objectives' sections: straight after the overview (corrective 002), then one
    # after another; the block opens no page, so it carries no identification strip ---
    if parts["objectives"]:
        out.append('<section class="objs">')
        for s in parts["objectives"]:
            scope = s.get("scope_id")
            out.append('<section class="obj">')
            out.append("<h1>%s</h1>" % _esc(_objective_heading(doc, parts, scope)))
            for role in parts["by_scope"](scope):
                rid = role.get("role_id")
                prole = proles.get(rid) or {}
                if rid == tfmt.NOTES_ROLE:
                    lines_n = int(pres.get("notes_lines") or 0)
                    if lines_n <= 0:
                        continue
                    out.append('<div class="notes"><span class="lbl">%s</span>%s</div>'
                               % (_esc(prole.get("label")), '<div class="rule"></div>' * lines_n))
                    continue
                if rid == tfmt.WORKED_EXAMPLES_ROLE and role.get("status") == "satisfied":
                    _examples(role, scope, out)
                elif rid == tfmt.QUICK_CHECK_ROLE and role.get("status") == "satisfied":
                    _quick_check(role, scope, out)
                else:
                    _role(role, scope, out)
                    if rid == tfmt.LECTURE_ROLE and tfmt.STOP_AFTER_LECTURE in (
                            parts["stops"].get(str(scope)) or []):
                        out.append(_stop_html(scope, tfmt.STOP_AFTER_LECTURE))
            out.append("</section>")
        out.append("</section>")

    # --- the extra problems, after the objectives' sections ---
    problems = parts["problems"]
    footer = '<div class="foot">%s</div>' % _esc(_ws(pres.get("footer_text")))
    if problems:
        out.append('<section class="xp" id="extra-problems">')
        out.append(_pgid("Extra problems"))
        out.append("<h1>%s</h1>" % _esc(appendix.get("heading")))
        out.append('<div class="app-note"><p>%s</p></div>' % _esc(_ws(appendix.get("intro_text"))))
        out.append("<table><thead><tr><th>#</th><th>Setting</th><th>Task</th><th>Level</th>"
                   "<th>%s</th></tr></thead><tbody>" % _esc(parts["label"]))
        for row in tfmt.teaching_chooser_rows(problems, parts["numbers"]):
            out.append("<tr><td><b>%s</b></td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>"
                       % (_esc(row["display_id"]), _esc(row["setting"]), _esc(row["task"]),
                          _esc(row["level"]), _esc(row["objective"])))
        out.append("</tbody></table>")
        for p in problems:
            out.append('<div class="prob">')
            out.append('<div class="prob-head">')
            out.append("<h3>%s. %s</h3>" % (_esc(str(p.get("problem_id") or "").upper()),
                                            _esc(_ws(p.get("title")))))
            out.append('<p class="meta">%s &#183; %s &#183; %s</p>' % (
                _esc(tfmt.objective_phrase(p.get("objectives"), parts["numbers"], parts["label"])),
                _esc(str(p.get("task_type") or "").capitalize()),
                _esc(str(p.get("level") or "").capitalize())))
            out.append('<div class="prompt">')
            out.extend(_html_paras(p.get("prompt")))
            out.append("</div></div>")
            table = p.get("table")
            if isinstance(table, dict):
                out.extend(_html_table(table.get("header") or [], table.get("rows") or []))
            if tfmt.data_source_line(p):
                # (corrective 002) a real-data problem names its source under the problem
                out.append('<p class="data"><b>Data:</b> %s</p>' % _esc(tfmt.data_source_line(p)))
            # (corrective 002) the solution and the common wrong turn stay together on one page
            out.append('<div class="sol">')
            for label, key in (("Solution.", "walkthrough"), ("Common wrong turn.", "wrong_turn"),
                               ("Follow-up.", "follow_up")):
                paras = _paragraphs(p.get(key))
                if not paras:
                    continue
                out.append("<p><b>%s</b> %s</p>" % (_esc(label), _esc(paras[0])))
                out.extend("<p>%s</p>" % _esc(x) for x in paras[1:])
            out.append("</div></div>")
        out.append(footer)
        out.append("</section>")
    else:
        out.append(footer)
    out.append("</body></html>")
    return "\n".join(out) + "\n"
