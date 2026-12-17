#!/usr/bin/env python3
"""curriculum-agent-v3 — Instructor Guide PRIVATE REVIEW renderer (Markdown + PDF).

SCOPE, STATED SO IT CANNOT CREEP. This renders ONE assembled contract:instructor_meeting_guide record into (a)
Markdown and (b) a PDF, INTO THE OPERATION'S OWN RUN DIRECTORY under _state/, for HUMAN REVIEW of the
document's shape. It is NOT a production renderer, NOT a delivery runtime, NOT an export path, and NOT a
publication step. Rendering into private state is not export, staging, deployment, or LMS publication, and this
module has no code path to any of them. The rendered artifact is PRIVATE, exactly like the guide it renders.

It is a shared helper (like scripts/_pdf_render.py), not a check: no canonical record of its own.

ONE COMPILE PATH, NO DRIFT. The pdflatex invocation and the page-evidence extraction are REUSED from
scripts/_pdf_render.py (isolated `-output-directory`, `-no-shell-escape`, `-halt-on-error`; form-feed page
split). Only the PREAMBLE and BODY are this family's own, because the assessment preamble is response-area
shaped and a guide has no response areas. A second `pdflatex` invocation or a second escaper would fork the
render path this repository keeps single on purpose.

RENDERING MEASURES; IT DOES NOT GATE. The measured page count is EVIDENCE reported against the profile's
PREFERRED rendered target. The target is a preference with `target_is_a_preference_not_a_validity_ceiling`
true: no guide is rejected and NO FINDING is raised for exceeding it. Measuring a preference does not convert
it into a ceiling.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import _pdf_render as r  # noqa: E402  the ONE compile + page-evidence path


class GuideRenderError(Exception):
    """Any fail-closed render violation (missing toolchain, unusable PDF, unreadable page evidence)."""


# THE TOOLCHAIN IS ASKED ABOUT WHEN A RENDER NEEDS IT, NEVER AT IMPORT (CURR-HARNESS-V1-AUDIT-FIX-001).
# `TOOLCHAIN_OK = r.TOOLCHAIN_OK` here used to copy _pdf_render's import-time probe, so importing this module
# (polish_cli.py does, even for `--help`) raised PdfProgramError when CURRICULUM_AGENT_V3_PDFTOTEXT named no
# program that runs. `igr.TOOLCHAIN_OK` is now answered by _pdf_render.toolchain_ok() when it is read (PEP 562
# `__getattr__` below), and a value a caller pins on this module (validate_v3_instructor_guide sets
# `igr.TOOLCHAIN_OK = False` to prove a missing toolchain fails the render) still wins, as it did before.
def _toolchain_ok():
    pinned = globals().get("TOOLCHAIN_OK")
    return r.toolchain_ok() if pinned is None else pinned


def __getattr__(name):
    if name == "TOOLCHAIN_OK":
        return r.toolchain_ok()
    raise AttributeError("module %r has no attribute %r" % (__name__, name))


DRAFT_MARK = "PRIVATE REVIEW DRAFT"
UNVERIFIED_MARK = "unverified"


# ============================ shared shaping ====================================================
def _compact(guide, register_id):
    """The register's COMPACT label — what the BODY carries. The profile's selected presentation control is
    `register_legend: shown ONCE, body_marks: compact_label`, so a mark costs a word rather than a phrase."""
    for reg in (guide.get("register_legend") or []):
        if reg.get("register_id") == register_id:
            return reg.get("compact_label") or register_id
    return register_id


def _mark(guide, claim):
    """The inline attribution mark for ONE atomic claim, plus the unverified mark where it is owed.

    The per-claim `unverified` mark is one of the three compensating obligations that make the
    `guide_suggestion` register tolerable at all: it is a mark ON THE CLAIM, not a legend entry, and it renders
    wherever a drafted claim asserts anything mathematical.
    """
    mark = _compact(guide, claim.get("register"))
    if claim.get("unverified"):
        mark += " · " + UNVERIFIED_MARK
    return mark


def scope_order(guide):
    """The scope axis a scoped record is ordered along: the guide itself first, then each meeting in the
    order the record's own `meeting_scopes` records — never alphabetically, and never the calendar's."""
    order = {"guide": 0}
    for i, s in enumerate(guide.get("meeting_scopes") or []):
        order[s.get("scope_id")] = i + 1
    return order


def _ordered_roles(guide, scope=None):
    order = scope_order(guide)
    roles = [r for r in (guide.get("roles") or []) if scope is None or r.get("scope", "guide") == scope]
    return sorted(roles, key=lambda x: (order.get(x.get("scope", "guide"), 99),
                                        x.get("order_index", 0), x.get("role_id", "")))


def _body_claims(role):
    """The claims a role PRINTS. A `record_only` claim is kept and checked in the record and never rendered:
    the product correction moved governance detail off the page, it did not delete it."""
    return [c for c in (role.get("claims") or []) if c.get("presentation") != "record_only"]


def _skip(status):
    return status in ("not_applicable", "omitted_advisory")


# ============================ Markdown ==========================================================
def render_markdown(guide):
    """Render the checked guide record to Markdown, DISPATCHED ON GRANULARITY.

    The document is a PROJECTION of a checked structure — every atomic claim was attributed before anything
    was rendered, never after. Which projection is taken depends on the record's own granularity, so a week
    packet and a meeting guide can never be rendered by the wrong half.
    """
    if guide.get("granularity") == "one_week":
        return render_markdown_week(guide)
    return render_markdown_meeting(guide)


def week_title(guide):
    """The packet's two title lines: what week it is, and which course version it belongs to."""
    m = guide.get("meeting") or {}
    theme = " ".join(str(m.get("week_theme") or "").split())
    title = "Week %s Instructor Guide" % m.get("week")
    if theme:
        title += " — %s" % theme
    return title, "%s course version" % (m.get("term") or "")


def _claim_blocks(role):
    """One role's printable claims, plus whether the role renders as a list.

    DECLARED BY THE PROFILE (`render_as`), not inferred from claim length. A length heuristic renders the same
    role as a list on one meeting's page and as paragraphs on another's, because one calendar sentence happened
    to be longer — and a packet whose sections change shape page to page is one a reader has to re-read to
    navigate. A role carrying a table or a headed block is always prose regardless, since neither survives a
    bullet.
    """
    claims = _body_claims(role)
    listy = (role.get("render_as") == "list"
             and not any(c.get("display_table") or c.get("heading") for c in claims))
    return claims, listy


def render_markdown_week(guide):
    """The WEEKLY PACKET: one week-overview page, one teaching page per scheduled meeting, one footer.

    NO REGISTER MARK AND NO LEGEND. At `body_marks: none` attribution lives in the record and is enforced
    there; what reaches the page is teaching support. A drafted claim asserting anything mathematical still
    carries its POINT-OF-USE cue, because the compensating obligation was always that a reader meets the
    warning where they read the claim.
    """
    title, subtitle = week_title(guide)
    out = ["# %s\n" % title, "*%s*\n" % subtitle]

    def emit_role(role):
        if _skip(role.get("status")):
            return
        label = role.get("preferred_label") or role.get("role_id")
        claims, listy = _claim_blocks(role)
        notes = role.get("notes_space")
        if not claims and not notes:
            return
        out.append("### %s\n" % label)
        for c in claims:
            text = " ".join(str(c.get("text") or "").split())
            if c.get("heading"):
                text = "**%s.** %s" % (c["heading"], text)
            out.append(("- %s" % text) if listy else text)
            if c.get("display_table"):
                out.append("")
                out.extend(_md_table(c["display_table"]))
            if c.get("point_of_use_cue"):
                out.append("*%s*" % c["point_of_use_cue"])
            out.append("")
        if notes:
            out.extend(["_" * 60 for _ in range(int(notes))])
            out.append("")

    for role in _ordered_roles(guide, scope="guide"):
        if role.get("role_id") == "provenance_and_limits":
            continue
        emit_role(role)

    for s in (guide.get("meeting_scopes") or []):
        out.append("---\n")
        out.append("## %s\n" % (s.get("preferred_label") or s.get("scope_id")))
        for role in _ordered_roles(guide, scope=s.get("scope_id")):
            emit_role(role)

    out.append("---\n")
    for line in (guide.get("provenance_and_limits") or []):
        out.append("*%s*" % " ".join(str(line).split()))
        out.append("")
    return "\n".join(out).rstrip() + "\n"


def _md_table(rows):
    if not rows:
        return []
    width = max(len(r) for r in rows)
    padded = [list(r) + [""] * (width - len(r)) for r in rows]
    out = ["| " + " | ".join(padded[0]) + " |", "|" + "---|" * width]
    for row in padded[1:]:
        out.append("| " + " | ".join(row) + " |")
    out.append("")
    return out


def render_markdown_meeting(guide):
    """The ONE-MEETING guide, with per-claim register marks and the legend printed exactly once."""
    m = guide.get("meeting") or {}
    out = []
    title = "%s: %s" % (m.get("weekday_label") or "Meeting", m.get("week_theme") or "")
    out.append("# %s\n" % title.strip().rstrip(":"))
    out.append("*Private instructor guide for one meeting. Prepared, not certified. "
               "A proposal between colleagues, never an instruction.*\n")

    emitted_tail = False
    for role in _ordered_roles(guide):
        label = role.get("preferred_label") or role.get("role_id")
        status = role.get("status")

        if status == "not_applicable":
            continue                                   # a conditional role whose condition is not met
        if status == "omitted_advisory":
            continue                                   # an advisory role dropped without a finding

        # The two closing roles ARE the legend and the limits blocks. Rendering them at their profile
        # position — rather than appending separate trailing blocks — is what stops the guide printing two
        # sections under the same heading, which would make the legend look like it had been repeated.
        if role.get("role_id") in ("register_legend", "provenance_and_limits"):
            if not emitted_tail:
                emitted_tail = True
                out.extend(_tail_blocks(guide))
            if role.get("role_id") == "register_legend":
                out.append("**%s**  " % label)
                for reg in (guide.get("register_legend") or []):
                    out.append("`[%s]` **%s** — %s  " % (reg.get("compact_label"), reg.get("display_label"),
                                                         " ".join(str(reg.get("gloss", "")).split())))
                out.append("")
            else:
                out.append("**%s**  " % label)
                for line in (guide.get("provenance_and_limits") or []):
                    out.append("%s  " % line)
                out.append("")
            continue

        if status == "unsatisfied_unselected":
            # The slot is SHOWN, empty, with its open question. Hiding it would let a reader believe the guide
            # covered the meeting; filling it would be the harness inventing a teaching decision.
            out.append("**%s** `[not selected]`  " % label)
            out.append("%s  " % role.get("status_reason", ""))
            for q in (guide.get("open_questions") or []):
                if q.get("control_ref") == role.get("control_ref"):
                    out.append("*Open question:* %s  " % q.get("question"))
            out.append("")
            continue

        if role.get("slots"):
            out.append("**%s** `[%s]`  " % (label, _compact(guide, role.get("register"))))
            out.append(" · ".join("%s: ______" % s.get("label", s.get("slot_id")) for s in role["slots"]) + "  ")
            out.append("*Nothing above is filled in from another section, on purpose. A value copied across "
                       "from a colleague's section would be specific, plausible, and wrong.*  ")
            out.append("")
            continue

        header_mark = ("mixed: " + " + ".join(role.get("contributing_registers") or [])
                       if role.get("register") == "mixed" else _compact(guide, role.get("register")))
        out.append("**%s** `[%s]`  " % (label, header_mark))
        listy = role.get("render_as") == "list"
        for claim in (role.get("claims") or []):
            line = "%s `[%s]`  " % (claim.get("text", "").strip(), _mark(guide, claim))
            out.append("- " + line if listy else line)
            if claim.get("stands_beside_question"):
                out.append("*Stands beside an open question; it answers nothing and selects nothing.*  ")
        out.append("")

    if not emitted_tail:
        out.extend(_tail_blocks(guide))
    return "\n".join(out).rstrip() + "\n"


def _tail_blocks(guide):
    """The disclosure and open-question blocks, placed AHEAD of the legend and the limits.

    Both are read before the legend on purpose: a colleague needs to know what is unresolved and what is
    unanswered while they are still reading the guide, not after the closing matter.
    """
    out = []
    if guide.get("disclosures"):
        out.append("**Two positions on record — unresolved** `[disclosure]`  ")
        for d in guide["disclosures"]:
            out.append("- %s  " % d.get("direction", ""))
            out.append("- %s  " % d.get("source_position", ""))
            out.append("*%s*  " % d.get("resolution_note", ""))
        out.append("")
    if guide.get("open_questions"):
        out.append("**Still open — yours to answer, or to ignore**  ")
        for q in guide["open_questions"]:
            out.append("- %s  " % q.get("question"))
        out.append("")
    return out


# ============================ LaTeX + PDF =======================================================
_PREAMBLE = r"""\documentclass[10pt]{article}
\usepackage[margin=0.7in]{geometry}
\usepackage{fancyhdr}
\usepackage{setspace}
\usepackage{enumitem}
\usepackage{parskip}
\setstretch{1.02}
\pagestyle{fancy}
\fancyhf{}
\renewcommand{\headrulewidth}{0.4pt}
\lhead{\small %(header)s}
\rhead{\small %(draft)s}
\cfoot{\thepage}
\setlength{\emergencystretch}{3em}
\newcommand{\rolehead}[2]{\par\medskip\noindent\textbf{#1}\quad{\small\texttt{[#2]}}\par\nopagebreak}
\newcommand{\claimmark}[1]{\quad{\small\texttt{[#1]}}}
"""


def _esc(value):
    """The ONE escaper (reused from the shared render module) — never a second one."""
    return r._esc(value)


_CODE_SPAN = re.compile(r"`([^`]+)`")


def _tex(value):
    """Escape one claim for LaTeX AND honour the ONE piece of markdown a guide's claims carry.

    A claim's text is written once and rendered twice, so it uses backticks around the literal things a guide
    NAMES: a page path, an assessment id, a manifest path. In LaTeX a bare backtick is a LEFT QUOTE, so the
    first real render turned `notes/week04-comparing-groups.qmd` into ‘notes/week04-comparing-groups.qmd‘ —
    the same string wearing the wrong punctuation, in a document whose whole point is that those strings are
    literal. They become \\texttt here instead.

    Long literals additionally get a BREAK OPPORTUNITY after every slash and underscore. Without one a
    manifest path is a single unbreakable box that runs past the measure — and the run that found this had
    pushed `.yml` off the right margin, so the packet named a recipe by a path that stopped short. A path a
    reader cannot retype is not a reference.
    """
    out, parts = [], _CODE_SPAN.split(str(value))
    for i, part in enumerate(parts):
        if i % 2 == 0:
            out.append(_esc(part))
        else:
            inner = _esc(part).replace("/", r"/\allowbreak{}").replace(r"\_", r"\_\allowbreak{}")
            out.append(r"\texttt{%s}" % inner)
    return "".join(out)


_WEEK_PREAMBLE = r"""\documentclass[10pt]{article}
\usepackage[margin=0.65in,top=0.72in,bottom=0.68in]{geometry}
\usepackage{fancyhdr}
\usepackage{setspace}
\usepackage{enumitem}
\usepackage{parskip}
\usepackage{array}
\setstretch{1.0}
\setlength{\parskip}{2.5pt}
\pagestyle{fancy}
\fancyhf{}
\renewcommand{\headrulewidth}{0.4pt}
\lhead{\small %(header)s}
\rhead{\small %(draft)s}
\cfoot{\thepage}
\setlength{\emergencystretch}{3em}
\newcommand{\packetblock}[1]{\par\medskip\noindent\textbf{#1}\par\nopagebreak\vspace{0.5mm}}
\newcommand{\packetpage}[1]{\par\noindent{\Large\bfseries #1}\par\vspace{1mm}\hrule\par\vspace{2mm}}
\newcommand{\noteline}{\par\vspace{6.5mm}\noindent\rule{\linewidth}{0.3pt}}
\newcommand{\cue}[1]{\par{\small\itshape #1}}
"""


def build_tex(guide):
    """Build the review LaTeX for one assembled guide record, DISPATCHED ON GRANULARITY."""
    if guide.get("granularity") == "one_week":
        return build_tex_week(guide)
    return build_tex_meeting(guide)


def build_tex_week(guide):
    """The WEEKLY PACKET as LaTeX: a week-overview page, one page per scheduled meeting, one closing footer.

    The page break is a real `\\newpage` per meeting rather than a hope about flow length, because the packet
    is meant to be printed and carried, and a teaching page split across a fold is a teaching page nobody
    reads in the room.
    """
    m = guide.get("meeting") or {}
    title, subtitle = week_title(guide)
    header = "%s  ·  Week %s" % (m.get("course_title") or "", m.get("week"))
    body = [_WEEK_PREAMBLE % {"header": _esc(" ".join(header.split())),
                              "draft": _esc("Instructor use — draft")},
            r"\begin{document}"]
    body.append(r"{\LARGE\bfseries %s}\par\smallskip" % _esc(title))
    body.append(r"{\large %s}\par\vspace{1mm}\hrule\par\vspace{2mm}" % _esc(subtitle))

    def emit_role(role):
        if _skip(role.get("status")):
            return
        claims, listy = _claim_blocks(role)
        notes = role.get("notes_space")
        if not claims and not notes:
            return
        body.append(r"\packetblock{%s}" % _esc(role.get("preferred_label") or role.get("role_id")))
        if listy:
            body.append(r"\begin{itemize}[leftmargin=1.2em,nosep,topsep=1pt]")
            for c in claims:
                body.append(r"\item %s" % _tex(" ".join(str(c.get("text") or "").split())))
                if c.get("point_of_use_cue"):
                    body.append(r"\cue{%s}" % _esc(c["point_of_use_cue"]))
            body.append(r"\end{itemize}")
        else:
            for c in claims:
                text = _tex(" ".join(str(c.get("text") or "").split()))
                if c.get("heading"):
                    text = r"\textbf{%s.} %s" % (_esc(c["heading"]), text)
                body.append(text + r"\par")
                if c.get("display_table"):
                    body.extend(_tex_table(c["display_table"]))
                if c.get("point_of_use_cue"):
                    body.append(r"\cue{%s}" % _esc(c["point_of_use_cue"]))
        if notes:
            for _ in range(int(notes)):
                body.append(r"\noteline")
            body.append(r"\par\vspace{2mm}")

    for role in _ordered_roles(guide, scope="guide"):
        if role.get("role_id") == "provenance_and_limits":
            continue
        emit_role(role)

    for s in (guide.get("meeting_scopes") or []):
        body.append(r"\newpage")
        body.append(r"\packetpage{%s}" % _esc(s.get("preferred_label") or s.get("scope_id")))
        for role in _ordered_roles(guide, scope=s.get("scope_id")):
            emit_role(role)

    body.append(r"\par\vspace{3mm}\hrule\par\vspace{1.5mm}")
    for line in (guide.get("provenance_and_limits") or []):
        body.append(r"{\footnotesize\itshape %s}\par" % _esc(" ".join(str(line).split())))
    body.append(r"\end{document}")
    return "\n".join(body) + "\n"


def _tex_table(rows):
    if not rows:
        return []
    width = max(len(r) for r in rows)
    spec = "l" + "r" * (width - 1) if width > 1 else "l"
    out = [r"\par\vspace{1mm}\noindent\begin{tabular}{%s}" % spec]
    for i, row in enumerate(rows):
        cells = list(row) + [""] * (width - len(row))
        out.append(" & ".join(_esc(c) for c in cells) + r" \\")
        if i == 0:
            out.append(r"\hline")
    out.append(r"\end{tabular}\par\vspace{1.5mm}")
    return out


def build_tex_meeting(guide):
    """Build the review LaTeX for one assembled ONE-MEETING guide record."""
    m = guide.get("meeting") or {}
    header = "%s %s %s" % (m.get("course_title") or "", m.get("term") or "", m.get("weekday_label") or "")
    body = [_PREAMBLE % {"header": _esc(" ".join(header.split())), "draft": _esc(DRAFT_MARK)},
            r"\begin{document}"]
    title = "%s: %s" % (m.get("weekday_label") or "Meeting", m.get("week_theme") or "")
    body.append(r"{\Large\textbf{%s}}\par\smallskip" % _esc(title.strip().rstrip(":")))
    body.append(r"{\small\itshape Private instructor guide for one meeting. Prepared, not certified. "
                r"A proposal between colleagues, never an instruction.}\par")

    emitted_tail = False
    for role in _ordered_roles(guide):
        label = role.get("preferred_label") or role.get("role_id")
        status = role.get("status")
        if status in ("not_applicable", "omitted_advisory"):
            continue
        if role.get("role_id") in ("register_legend", "provenance_and_limits"):
            if not emitted_tail:
                emitted_tail = True
                body.extend(_tail_tex(guide))
            body.append(r"\rolehead{%s}{%s}"
                        % (_esc(label), _esc("legend" if role["role_id"] == "register_legend" else "limits")))
            if role["role_id"] == "register_legend":
                body.append(r"\begin{itemize}[leftmargin=1.2em,nosep]")
                for reg in (guide.get("register_legend") or []):
                    body.append(r"\item \texttt{[%s]} \textbf{%s} --- %s"
                                % (_esc(reg.get("compact_label")), _esc(reg.get("display_label")),
                                   _esc(" ".join(str(reg.get("gloss", "")).split()))))
                body.append(r"\end{itemize}")
            else:
                for line in (guide.get("provenance_and_limits") or []):
                    body.append(_esc(line) + r"\par")
            continue
        if status == "unsatisfied_unselected":
            body.append(r"\rolehead{%s}{%s}" % (_esc(label), _esc("not selected")))
            body.append(_esc(role.get("status_reason", "")) + r"\par")
            for q in (guide.get("open_questions") or []):
                if q.get("control_ref") == role.get("control_ref"):
                    body.append(r"{\itshape Open question: %s}\par" % _esc(q.get("question", "")))
            continue
        if role.get("slots"):
            body.append(r"\rolehead{%s}{%s}" % (_esc(label), _esc(_compact(guide, role.get("register")))))
            body.append(r" $\cdot$ ".join(_esc("%s: ______" % s.get("label", s.get("slot_id")))
                                          for s in role["slots"]) + r"\par")
            body.append(r"{\small\itshape Nothing above is filled in from another section, on purpose.}\par")
            continue
        header_mark = ("mixed: " + " + ".join(role.get("contributing_registers") or [])
                       if role.get("register") == "mixed" else _compact(guide, role.get("register")))
        body.append(r"\rolehead{%s}{%s}" % (_esc(label), _esc(header_mark)))
        claims = role.get("claims") or []
        if role.get("render_as") == "list":
            body.append(r"\begin{itemize}[leftmargin=1.2em,nosep]")
            for claim in claims:
                body.append(r"\item " + _esc(claim.get("text", "").strip())
                            + r"\claimmark{%s}" % _esc(_mark(guide, claim)))
                if claim.get("stands_beside_question"):
                    body.append(r"{\small\itshape Stands beside an open question; it answers nothing and "
                                r"selects nothing.}\par")
            body.append(r"\end{itemize}")
        else:
            for claim in claims:
                body.append(_esc(claim.get("text", "").strip()) + r"\claimmark{%s}" % _esc(_mark(guide, claim)) + r"\par")
                if claim.get("stands_beside_question"):
                    body.append(r"{\small\itshape Stands beside an open question; it answers nothing and "
                                r"selects nothing.}\par")

    if not emitted_tail:
        body.extend(_tail_tex(guide))
    body.append(r"\end{document}")
    return "\n".join(body) + "\n"


def _tail_tex(guide):
    """The LaTeX twin of `_tail_blocks` — the same blocks in the same place, so the two renders of one
    checked record never drift into two differently shaped documents."""
    body = []
    if guide.get("disclosures"):
        body.append(r"\rolehead{Two positions on record --- unresolved}{disclosure}")
        for d in guide["disclosures"]:
            body.append(r"\begin{itemize}[leftmargin=1.2em,nosep]")
            body.append(r"\item %s" % _esc(d.get("direction", "")))
            body.append(r"\item %s" % _esc(d.get("source_position", "")))
            body.append(r"\end{itemize}")
            body.append(r"{\itshape %s}\par" % _esc(d.get("resolution_note", "")))
    if guide.get("open_questions"):
        body.append(r"\rolehead{Still open --- yours to answer, or to ignore}{open}")
        body.append(r"\begin{itemize}[leftmargin=1.2em,nosep]")
        for q in guide["open_questions"]:
            body.append(r"\item %s" % _esc(q.get("question", "")))
        body.append(r"\end{itemize}")
    return body


def render_review_pdf(guide, workdir, name="instructor_guide_review"):
    """Compile the review PDF into `workdir` (which is the operation's OWN run directory — never a temp dir
    that is then destroyed, and never a course tree) and return (pdf_path, page_evidence).

    A MISSING TOOLCHAIN FAILS; IT DOES NOT SKIP-PASS. An operation that reported a rendered guide without
    rendering one would be claiming evidence it does not have.
    """
    if not _toolchain_ok():
        raise GuideRenderError("the PDF toolchain (pdflatex + pdftotext) is unavailable — the review render "
                               "FAILS rather than being silently skipped; a rendered-extent claim without a "
                               "render is a claim without evidence")
    os.makedirs(workdir, exist_ok=True)
    try:
        pdf = r.render(build_tex(guide), workdir, name=name)
    except r.RenderError as e:
        raise GuideRenderError("review render failed: %s" % e)
    evidence = r.extract_page_evidence(pdf)
    if not evidence:
        raise GuideRenderError("the review PDF rendered but produced no readable page evidence")
    return pdf, evidence


_WORD_NUMBERS = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8}
_PAGE_TARGET_RE = re.compile(r"\b(\d+|one|two|three|four|five|six|seven|eight)[-\s]page\b", re.IGNORECASE)


def _target_pages(target_text):
    """The PAGE NUMBER a profile's preferred rendered target names, or None if it names none.

    READ FROM THE PROFILE'S OWN TEXT rather than hard-coded, so a second profile with a different target is
    measured against ITS target and not against the first one's. None is returned rather than a default,
    because reporting a guide "within target" against a number nobody declared would be a made-up verdict —
    and `within_preferred_target` is descriptive in any case: nothing reads it as a pass, and no finding is
    raised from it.
    """
    hit = _PAGE_TARGET_RE.search(str(target_text or ""))
    if not hit:
        return None
    token = hit.group(1).lower()
    return int(token) if token.isdigit() else _WORD_NUMBERS.get(token)


def extent_evidence(guide, evidence, profile):
    """Report the measured rendered extent AS EVIDENCE against the profile's PREFERRED target.

    NOT A GATE. `within_preferred_target` is descriptive; nothing reads it as a pass/fail, no finding is raised
    from it, and the profile itself declares the target a preference rather than a validity ceiling.
    """
    oe = (profile or {}).get("output_extent") or {}
    target = " ".join(str(oe.get("preferred_rendered_target") or "").split())
    n_target = _target_pages(target)
    return {
        "rendered": True,
        "measured_pages": evidence.get("n_pages"),
        "preferred_rendered_target": oe.get("preferred_rendered_target"),
        "preferred_page_count_read_from_the_target": n_target,
        "counting_basis": " ".join(str(oe.get("counting_basis", "")).split()),
        "target_is_a_preference_not_a_validity_ceiling": bool(
            oe.get("target_is_a_preference_not_a_validity_ceiling")),
        "within_preferred_target": (None if n_target is None
                                    else (evidence.get("n_pages") or 0) <= n_target),
        "posture": "evidence_only",
        "non_claim": ("The page count is MEASURED and REPORTED; it gates nothing. The target is a preference, "
                      "no guide is rejected for exceeding it, and no finding is raised for extent or for a "
                      "source line count. Measuring a preference does not convert it into a ceiling."),
        "not_reproducible_byte_for_byte": ("The PDF is review evidence, not a committed fixture: the compile "
                                           "embeds a timestamp and its bytes differ run to run. The measured "
                                           "page count is the evidence; the file is not hashed as a fixture."),
    }
