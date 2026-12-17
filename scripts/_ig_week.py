#!/usr/bin/env python3
"""curriculum-agent-v3 — bounded WEEK-SCOPE extractors for the Instructor Guide PREPARE operation.

WHAT THIS IS. A set of small, declarative, PURE extractors over text a run has already been authorized to
read: the week's own PUBLIC course page and the term calendar. Each function names ONE thing it looks for and
returns ABSENCE rather than a guess when it does not find it. Nothing here opens a file, writes a file, decides
anything, or reaches a private assessment artifact — assessment metadata arrives only through
scripts/_ap_projection.py and never through this module.

WHY IT IS A SEPARATE MODULE. Extraction is testable in isolation; ATTRIBUTION is not, because a register is a
statement about who is behind a claim and only the assembler knows that. So the split is deliberate: this file
answers "what does the page say", and polish_instructor_guide.py answers "who is behind each sentence the
guide prints". Keeping them apart is also what stops an extractor from quietly becoming a drafter.

THE ONE JUDGMENT CALL IN HERE IS DECLARED AS A DRAFT, NOT AS A DERIVATION. `split_sections_across_meetings`
proposes which of the week's page sections belong to which meeting. A week page is week-granular and states no
per-meeting split, so that mapping is not observable and the harness may not present it as one. The function
returns it labelled as a PROPOSAL, and the assembler attributes every claim built from it to
`guide_suggestion`. The page's own CONTENT, quoted under that proposal, stays `derived` and names the page.
"""
import re

# --- markdown / Quarto shapes, kept small and explicit -------------------------------------------------
_FRONT_MATTER = re.compile(r"\A---\n.*?\n---\n", re.DOTALL)
_H_RE = re.compile(r"^(#{2,3})\s+(.+?)\s*$")
_FIGURE_RE = re.compile(r"^!\[.*?\]\(.*?\)(\{.*?\})?\s*$")
_TABLE_ROW = re.compile(r"^\s*\|.*\|\s*$")
_TABLE_RULE = re.compile(r"^\s*\|[\s:|-]+\|\s*$")
_BULLET = re.compile(r"^(\s*)[-*]\s+(.*)$")
_NUMBERED = re.compile(r"^\s*\d+\.\s+")
_NUMBERED_ITEM = re.compile(r"^(\s*)\d+\.\s+(.*)$")
_INLINE_LINK = re.compile(r"\[([^\]]*)\]\([^)]*\)")
_EMPHASIS = re.compile(r"[*_]{1,3}")
_MATH = re.compile(r"\$([^$]*)\$")
_SENTENCE_SPLIT = re.compile(r"(?<=[.!?])\s+")

# A week page carries TEACHING sections and META sections, and only the first kind is a candidate for a
# meeting's material. The meta set is matched on a normalized heading substring so a page that renames a
# section slightly still classifies, and a page that adds a genuinely new section is treated as teaching
# material rather than silently dropped.
META_HEADING_MARKERS = ("common mistake", "should be able to", "assignment", "read more", "source",
                        "further reading", "what you should")


def strip_front_matter(text):
    return _FRONT_MATTER.sub("", text or "", count=1)


def _clean_inline(line):
    """One line of Quarto prose as an instructor would read it: links flattened to their text, emphasis and
    inline math markers dropped. Never rewrites a word."""
    out = _INLINE_LINK.sub(r"\1", line)
    out = _MATH.sub(r"\1", out)
    out = _EMPHASIS.sub("", out)
    out = out.replace("\\", "")
    return " ".join(out.split())


def page_sections(text):
    """Split a Quarto page into its H2 sections IN DOCUMENT ORDER.

    Each entry carries the H2 label, every H3 label beneath it, and the whole body up to the next H2 — so a
    table living under an H3 is found by looking at its H2 section, which is how a reader experiences the page.
    """
    body = strip_front_matter(text)
    lines = body.splitlines()
    marks = []
    for i, line in enumerate(lines):
        m = _H_RE.match(line)
        if m:
            marks.append((i, len(m.group(1)), _clean_inline(m.group(2))))
    sections = []
    h2_positions = [(i, lvl, lbl) for i, lvl, lbl in marks if lvl == 2]
    for n, (i, _lvl, label) in enumerate(h2_positions):
        end = h2_positions[n + 1][0] if n + 1 < len(h2_positions) else len(lines)
        chunk = lines[i + 1:end]
        subs = [lbl for j, lvl, lbl in marks if lvl == 3 and i < j < end]
        sections.append({"label": label, "subheadings": subs, "lines": chunk,
                         "is_meta": any(k in label.lower() for k in META_HEADING_MARKERS)})
    return sections


def section_bullets(section, limit=12):
    """Top-level list items of one section, each rejoined across its wrapped continuation lines.

    NUMBERED ITEMS COUNT. A page's sharpest content is often an ordered list — "three explanations are always
    on the table: 1. the design, 2. practical importance, 3. chance" — and an extractor that read only dashes
    would report that section as carrying no items while quoting the colon that introduces them.
    """
    out, current = [], None
    for raw in section["lines"]:
        m = _BULLET.match(raw) or _NUMBERED_ITEM.match(raw)
        if m and len(m.group(1)) < 2:
            if current:
                out.append(current)
            current = _clean_inline(m.group(2))
        elif current is not None:
            if not raw.strip():
                out.append(current)
                current = None
            elif _BULLET.match(raw):
                continue                       # a nested bullet belongs to its parent item
            else:
                current = (current + " " + _clean_inline(raw)).strip()
    if current:
        out.append(current)
    return [b for b in out if b][:limit]


def section_tables(section, max_rows=8):
    """Every markdown table in one section, as a list of row-cell lists. Alignment rules are dropped."""
    tables, rows = [], []
    for raw in section["lines"]:
        if _TABLE_ROW.match(raw):
            if _TABLE_RULE.match(raw):
                continue
            cells = [_clean_inline(c) for c in raw.strip().strip("|").split("|")]
            rows.append([c for c in cells])
        elif rows:
            tables.append(rows[:max_rows])
            rows = []
    if rows:
        tables.append(rows[:max_rows])
    return tables


def section_prose(section, max_sentences=3):
    """A short prose excerpt of one section, VERBATIM in wording and only reflowed.

    Quoting the course's own sentences rather than paraphrasing them is deliberate: a paraphrase of a
    statistical explanation is a new statistical claim, and this module is not permitted to make one.

    THE EXCERPT STOPS AT THE FIRST LIST OR TABLE, and that is the whole point rather than a simplification.
    Skipping list lines and continuing past them JOINS the prose on either side into a sentence the page does
    not contain — "…but now you compare: Overlaid histograms are a good companion display" — assembled
    entirely out of parts that do. A quotation stitched from two sides of a list is a fabricated quotation, so
    the excerpt is the section's CONTIGUOUS OPENING PROSE and nothing else. The list itself is carried
    separately by `section_bullets`, where it reads as what it is.
    """
    keep = []
    for raw in section["lines"]:
        stripped = raw.strip()
        if _BULLET.match(raw) or _NUMBERED.match(raw) or _TABLE_ROW.match(raw):
            break
        if not stripped:
            continue
        if _FIGURE_RE.match(stripped) or raw.startswith("#"):
            continue
        if stripped.startswith(("!", ":::", "---")):
            continue
        keep.append(raw)
    blob = " ".join(_clean_inline(x) for x in keep if x.strip())
    if not blob:
        return ""
    sentences = _SENTENCE_SPLIT.split(blob)
    return " ".join(s.strip() for s in sentences[:max_sentences] if s.strip())


def find_section(sections, *markers):
    """The first section whose label contains any marker (case-insensitive), or None. Absence is data."""
    for s in sections:
        low = s["label"].lower()
        if any(m in low for m in markers):
            return s
    return None


def figure_captions(text, limit=4):
    """The alt/caption text of each figure the page already carries — what an instructor can project."""
    out = []
    for raw in strip_front_matter(text).splitlines():
        line = raw.strip()
        if line.startswith("!["):
            cap = line[2:].split("](", 1)[0]
            cap = _clean_inline(cap)
            if cap:
                out.append(cap)
    return out[:limit]


# ============================ the term calendar ================================================
_RHYTHM_HEADING = re.compile(r"^##\s+.*rhythm", re.IGNORECASE)
_META_ROW = re.compile(r"^\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|\s*$")


def calendar_rhythm(calendar_text):
    """The calendar's own declared weekly rhythm, as {day_token: sentence}.

    DERIVED AND VERBATIM. The calendar states what a Monday, a Wednesday, and a Friday are for in this course
    version; a guide that restated that in its own words would be making a teaching claim the calendar did not.
    """
    lines = (calendar_text or "").splitlines()
    start = None
    for i, line in enumerate(lines):
        if _RHYTHM_HEADING.match(line.strip()):
            start = i + 1
            break
    if start is None:
        return {}
    out, current, label = {}, None, None
    for raw in lines[start:]:
        if raw.strip().startswith("## "):
            break
        m = _BULLET.match(raw)
        if m and len(m.group(1)) < 2:
            if label:
                out[label] = " ".join((current or "").split())
            item = _clean_inline(m.group(2))
            head = item.split(".", 1)[0].split("—")[0].strip().lower()
            label = head.split()[0] if head else None
            current = item
        elif current is not None and raw.strip():
            current += " " + _clean_inline(raw)
        elif current is not None:
            if label:
                out[label] = " ".join(current.split())
            current, label = None, None
    if label:
        out[label] = " ".join((current or "").split())
    return {k: v for k, v in out.items() if k}


def calendar_meta(calendar_text, *field_markers):
    """Values from the calendar's `Section meta` two-column table whose FIELD matches a marker."""
    out = {}
    for raw in (calendar_text or "").splitlines():
        m = _META_ROW.match(raw)
        if not m:
            continue
        field, value = _clean_inline(m.group(1)), _clean_inline(m.group(2))
        low = field.lower()
        if any(k in low for k in field_markers):
            out[field] = value
    return out


# --- which meetings a given week actually has ----------------------------------------------------------
# TWO DECLARED PROBES, BOTH NEGATIVE. A scope is present unless the week's OWN row excludes it, and a probe
# that does not fire excludes nothing. Adding a meeting the row does not carry would invent a class meeting;
# dropping one silently would be indistinguishable from a generator that failed, so every drop names its
# probe and its reason.
_ONLY_RE = re.compile(r"\b((?:[MWF]\s*\+\s*)*[MWF])\s+only\b", re.IGNORECASE)
_SENTENCE_PIECES = re.compile(r"[.;]")
_NO_MEETING = re.compile(r"\bno\s+(?:class|classes|meeting|meetings)\b", re.IGNORECASE)


def meeting_presence(row_blob, scopes):
    """Return (present, dropped) for one week's candidate meeting scopes.

    `scopes` is the profile's declared candidate axis: [{scope_id, preferred_label, order_index, ...}].
    Each scope must carry a `day_letter` and `day_word` in the caller's own scope table.
    """
    blob = " ".join(str(row_blob or "").split())
    present, dropped = [], []

    only = _ONLY_RE.search(blob)
    only_letters = None
    if only:
        only_letters = {c.upper() for c in only.group(1) if c.upper() in ("M", "W", "F")}

    pieces = [p for p in _SENTENCE_PIECES.split(blob) if p.strip()]
    for sc in scopes:
        letter = str(sc.get("day_letter") or "").upper()
        word = str(sc.get("day_word") or "").lower()
        reason = None
        if only_letters is not None and letter and letter not in only_letters:
            reason = ("the week's own calendar row records %r, which does not include this meeting"
                      % only.group(0).strip())
        else:
            for piece in pieces:
                low = piece.lower()
                if word and word in low and _NO_MEETING.search(piece):
                    reason = ("the week's own calendar row states %r for this day"
                              % " ".join(piece.split())[:90])
                    break
        if reason:
            dropped.append({"scope_id": sc["scope_id"], "reason": reason})
        else:
            present.append(sc)
    return present, dropped


# --- which page sections a meeting works through -------------------------------------------------------
def split_sections_across_meetings(sections, n_meetings):
    """PROPOSE a contiguous split of the week's TEACHING sections across its meetings.

    A DRAFT, AND LABELLED AS ONE. A week page is week-granular and states no per-meeting split anywhere, so
    this mapping is not an observation and may never be attributed `derived`. The rule is declared rather than
    tuned: meta sections (common mistakes, end-of-week goals, assignments, further reading, sources) are
    excluded because they belong to the week rather than to a meeting; the remaining sections are split into
    CONTIGUOUS groups in document order, earlier groups taking the remainder, so the page is worked through
    front to back exactly as a reader would.
    """
    teaching = [s for s in sections if not s["is_meta"]]
    if n_meetings <= 0:
        return []
    if not teaching:
        return [[] for _ in range(n_meetings)]
    base, extra = divmod(len(teaching), n_meetings)
    groups, at = [], 0
    for i in range(n_meetings):
        size = base + (1 if i < extra else 0)
        groups.append(teaching[at:at + size])
        at += size
    return groups


def anchor_section(group):
    """The section in a meeting's group best able to carry an ANCHOR WORKED EXAMPLE.

    Preference order, declared: a section carrying a table (numbers an instructor can put on a board), then
    the section with the most prose. Returns None when the group is empty — absence, not a substitute.
    """
    if not group:
        return None
    with_tables = [s for s in group if section_tables(s)]
    pool = with_tables or group
    return max(pool, key=lambda s: len(" ".join(pool and s["lines"] or [])))


def table_to_lines(table):
    """One extracted table as plain aligned text lines, for a document that has no table engine."""
    if not table:
        return []
    widths = [0] * max(len(r) for r in table)
    for row in table:
        for i, cell in enumerate(row):
            widths[i] = max(widths[i], len(cell))
    out = []
    for row in table:
        out.append("  ".join(cell.ljust(widths[i]) for i, cell in enumerate(row)).rstrip())
    return out


# ============================ section-neutrality lexicon (shared pure logic) ===========================
# EXTRACTED VERBATIM from polish_instructor_guide.py (which re-exports it unchanged), so the legacy
# Instructor Guide PREPARE path and the additive Weekly Instructor Guide kernel scan the SAME lexicon
# rather than two copies that can drift. The lexicon is deliberately about OPERATIONAL SECTION FACTS — the
# things that differ between two sections taught from the same material — and not about words that merely
# look administrative. A CALENDAR DATE IS NOT A SECTION FACT: the term calendar's own holiday line is a
# course-version fact every section shares; what the product correction removed is DERIVED dates, and both
# consumers enforce that structurally rather than by pattern-matching prose.
SECTION_NEUTRAL_AUDIENCE = "course_version_instructor"
NEUTRALITY_PROBES = (
    (re.compile(r"\bsections?\s*(?:no\.?\s*)?\d{1,3}\b", re.I), "names a section number"),
    (re.compile(r"\boffice\s+hours?\b", re.I), "names office hours"),
    (re.compile(r"\b(?:blackboard|canvas|moodle|brightspace|d2l)\b", re.I), "names an LMS shell"),
    (re.compile(r"\bLMS\b"), "names an LMS"),
    (re.compile(r"\b(?:class)?room\s+(?:is\s+)?[A-Z]{1,4}\s*-?\s*\d{2,4}\b"), "names a room"),
    (re.compile(r"\b\d{1,2}:\d{2}\s*(?:[AaPp]\.?[Mm]\.?)?\b"), "names a clock time"),
    (re.compile(r"\b(?:19|20)\d{2}-\d{2}-\d{2}\b"),
     "names an ISO calendar date, which in this family is the shape a DERIVED meeting date has"),
    (re.compile(r"\bdue\s+(?:date|on|by)\b", re.I), "names a due date"),
)


def section_neutrality_problems(texts, forbidden_person_tokens=()):
    """Return every section-neutrality violation across the texts a guide will PRINT.

    `forbidden_person_tokens` is DECLARED DATA, not a discipline: the caller names the people whose
    identity must not reach a section-neutral document, and derives more of them from its own records,
    so an omission in one declaration cannot silently widen what may be printed.
    """
    problems = []
    for label, text in texts:
        blob = " ".join(str(text or "").split())
        if not blob:
            continue
        for rx, why in NEUTRALITY_PROBES:
            hit = rx.search(blob)
            if hit:
                problems.append("%s %s (%r)" % (label, why, hit.group(0)))
        for token in forbidden_person_tokens:
            t = str(token or "").strip()
            if not t:
                continue
            if re.search(r"\b%s\b" % re.escape(t), blob, re.I):
                problems.append("%s names a person (%r) — a section-neutral packet belongs to no instructor"
                                % (label, t))
    return problems
