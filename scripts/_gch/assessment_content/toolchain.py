"""Toolchain helpers: font problems and warnings read from the log, formula-row clearances, position marks and
layout checks, the rendered-text scan, PDF identifier normalization, the render environment, and the semantic
passes. The probe, compile and scratch seams stay in the kernel.

Moved verbatim from scripts/_assessment_draft_content.py (CURR-HARNESS-V1-CODE-CLEANUP-001), which imports every
name defined here back, so callers keep reaching it there.
"""
from __future__ import annotations

import os
import re

import _key_free_draft_safety as kfree
import _pdf_programs as pdf_programs

from _gch.assessment_content.errors import AssessmentDraftError
from _gch.assessment_content.common import _refuse
from _gch.assessment_content.text_terms import TYPOGRAPHY_MAP, machine_term_match
from _gch.assessment_content.semantic_renderer import text_width_pt
from _gch.assessment_content.figures import _parse_svg
from _gch.assessment_content.tex_document import BOTTOM_GRACE_PT, SP_PER_PT, PT_PER_IN


# =====================================================================================================
# TOOLCHAIN — XeLaTeX probed under the no-install posture; absence is a controlled refusal
# =====================================================================================================


_FONT_NAMED_RX = re.compile(
    r'The font "([^"]+)" cannot be found|font ["\']?([^"\'\r\n]+?)["\']? cannot be found',
    re.IGNORECASE)
_FONT_GENERIC_RX = re.compile(r"fontspec error", re.IGNORECASE)


def font_problem_from_log(log_text):
    """The controlled-refusal message a compile log earns when the requested typeface is absent, or
    None. The NAMED pattern is consulted first so the refusal names the missing font whenever the
    log does; the generic fontspec branch is the fallback."""
    text = log_text or ""
    m = _FONT_NAMED_RX.search(text)
    if not m and not _FONT_GENERIC_RX.search(text):
        return None
    name = (m and (m.group(1) or m.group(2))) or "the requested typeface"
    return ("the requested typeface (%s) is not available to the engine on this machine; under the "
            "no-install posture no font is installed and no substitute is silently used" % name.strip())


def parse_log_warnings(log_text):
    """Overfull-box findings from the compile log. vbox overflows fail closed (content ran past the
    page); hbox overflows are recorded for human review."""
    warnings = []
    for line in (log_text or "").splitlines():
        if line.startswith("Overfull \\vbox"):
            warnings.append({"kind": "overfull_vbox", "detail": line.strip()[:200]})
        elif line.startswith("Overfull \\hbox"):
            warnings.append({"kind": "overfull_hbox", "detail": line.strip()[:200]})
    return warnings


# THE FORMULA-ROW CLEARANCE (v0.7, CURR-GUIDE-V02-ASSESSMENT-HARDEN-001). In the v0.6 formula table
# the rows were opened only by \arraystretch, which enlarges the row strut; a display-style
# fraction or radical taller than the strut set the row by its own box, so a denominator could sit
# within 0.5 to 0.7pt of the radical bar in the row below (the Spring 2027 v02 run). Under v0.7 each
# formula is set in a box, the box is padded above and below by `formula_row_padding_pt`, and the
# engine writes one log line per pair of adjacent rows giving the vertical clearance between the two
# formulas' boxes: the space the lower edge of one formula's box keeps above the row boundary, plus
# the space the upper edge of the next formula's box keeps below it. A row is as tall as its strut or
# its tallest cell, so this is a lower bound (a taller name cell only adds space). Boxes enclose the
# glyphs, and a radical's box includes the space above its bar, so the printed clearance is at least
# this. The render refuses a clearance under FORMULA_ROW_MIN_CLEARANCE_PT.
FORMULA_ROW_MIN_CLEARANCE_PT = 1.5
FORMULA_GAP_TAG = "APFORMULAGAP"
_FORMULA_GAP_RX = re.compile(r"^%s\|([A-Za-z0-9-]+)\|(\d+)\|(-?\d+(?:\.\d+)?)pt$" % FORMULA_GAP_TAG)


def formula_row_preamble(pad_pt):
    """The v0.7 preamble lines. \\APfcell sets a formula in a box, pads the box above and below,
    and records it; \\APftext records a row in words, which is not boxed (so it still wraps in a
    paragraph column) and is taken at the extent of an ordinary text line, \\strutbox. Both put the
    row strut in their own cell, so every measured row is at least as tall and as deep as the
    strut the clearance is computed from. \\APfrecord writes the clearance between the previous
    row's entry and this one to the log: each entry's room below or above it inside its own row,
    never less than the padding a formula box carries."""
    pad = "%.2fpt" % float(pad_pt)
    return [
        r"\newsavebox{\APfbox}\newdimen\APfbelow\newcount\APfrow",
        r"\newcommand{\APfstart}[1]{\global\APfrow=0\relax\xdef\APftab{#1}}",
        r"\newcommand{\APfstrut}{\vrule height\dimexpr\arraystretch\ht\strutbox\relax"
        r" depth\dimexpr\arraystretch\dp\strutbox\relax width0pt\relax}",
        r"\newcommand{\APfrecord}[3]{\begingroup",
        r"\dimen0=\dimexpr\arraystretch\ht\strutbox-#1\relax",
        r"\ifdefined\extrarowheight\advance\dimen0 by\extrarowheight\fi",
        r"\ifdim\dimen0<#3\dimen0=#3\fi",
        r"\global\advance\APfrow by 1\relax",
        r"\ifnum\APfrow>1 \typeout{%s|\APftab|\the\APfrow|\the\dimexpr\APfbelow+\dimen0\relax}\fi"
        % FORMULA_GAP_TAG,
        r"\dimen2=\dimexpr\arraystretch\dp\strutbox-#2\relax",
        r"\ifdim\dimen2<#3\dimen2=#3\fi",
        r"\global\APfbelow=\dimen2\relax\endgroup}",
        r"\newcommand{\APfcell}[1]{\sbox{\APfbox}{#1}\APfrecord{\ht\APfbox}{\dp\APfbox}{%s}%%"
        % pad,
        r"\ht\APfbox=\dimexpr\ht\APfbox+%s\relax" % pad,
        r"\dp\APfbox=\dimexpr\dp\APfbox+%s\relax" % pad,
        r"\APfstrut\usebox{\APfbox}}",
        r"\newcommand{\APftext}{\APfrecord{\ht\strutbox}{\dp\strutbox}{0pt}\APfstrut}",
    ]


def parse_formula_clearances(log_text):
    """[(table mark, row number, clearance in pt)] from the compile log's v0.7 clearance lines, in
    log order. A malformed clearance line is refused, never skipped."""
    found = []
    for line in (log_text or "").splitlines():
        if not line.startswith(FORMULA_GAP_TAG):
            continue
        match = _FORMULA_GAP_RX.match(line.strip())
        if not match:
            _refuse("malformed formula-row clearance line %r in the compile log" % line[:120])
        found.append((match.group(1), int(match.group(2)), float(match.group(3))))
    return found


def formula_clearance_problems(tex, clearances, minimum_pt=FORMULA_ROW_MIN_CLEARANCE_PT):
    """The v0.7 formula-row gate. The rows it expects are read from the composed TeX (each
    \\APfstart{table} and the \\APfcell rows up to its \\end{tabular}); the clearances are the
    engine's. A missing, duplicated or unexpected measurement is a problem, and so is any clearance
    under the minimum. A document with no padded formula table expects no measurement at all."""
    expected = {}
    for match in re.finditer(r"\\APfstart\{([A-Za-z0-9-]+)\}(.*?)\\end\{tabular\}", tex or "",
                             re.S):
        rows = match.group(2).count(r"\APfcell{") + match.group(2).count(r"\APftext ")
        for row in range(2, rows + 1):
            expected[(match.group(1), row)] = None
    problems = []
    seen = {}
    for table, row, gap in clearances:
        key = (table, row)
        if key not in expected:
            problems.append("formula-row clearance reported for %s row %d, which the composed "
                            "document does not contain" % key)
            continue
        if key in seen and seen[key] != gap:
            problems.append("formula-row clearance for %s row %d was reported twice with "
                            "different values" % key)
        seen[key] = gap
    for key in expected:
        if key not in seen:
            problems.append("no formula-row clearance was measured for %s row %d; the "
                            "measurement is required evidence" % key)
        elif seen[key] < minimum_pt:
            problems.append("formula table %s: rows %d and %d stand %.2fpt apart, under the "
                            "%.1fpt clearance a formula needs from the next one"
                            % (key[0], key[1] - 1, key[1], seen[key], minimum_pt))
    return problems


def parse_position_marks(pos_path):
    """id -> {page, x_sp, y_sp} from the \\write side file. Malformed evidence is refused, never
    narrowed."""
    if not os.path.isfile(pos_path):
        _refuse("the render produced no position-mark file; layout evidence is required")
    marks = {}
    with open(pos_path, encoding="utf-8") as fh:
        for raw in fh:
            line = raw.strip()
            if not line:
                continue
            pieces = line.split("|")
            if len(pieces) != 4:
                _refuse("malformed position-mark line %r" % line)
            mark_id, page, x_sp, y_sp = pieces
            if mark_id in marks:
                _refuse("duplicate position mark %r" % mark_id)
            try:
                marks[mark_id] = {"page": int(page), "x_sp": int(x_sp), "y_sp": int(y_sp)}
            except ValueError:
                _refuse("non-numeric position mark line %r" % line)
    if not marks:
        _refuse("the position-mark file is empty; layout evidence is required")
    return marks


def name_match(name, text):
    """Whether one approver or recorder NAME appears in text as a name: case-insensitively, and
    only where it is not the inside of a longer word or number (CURR-HARNESS-V1-AUDIT-FIX-001).
    A plain substring test made a recorder called "cli" refuse every page saying "clinical", and
    an approver called "Al" refuse "total". The name is matched exactly as written (its own spaces
    and punctuation included), so this never matches anywhere the substring test did not; it only
    stops matching inside other words."""
    wanted = str(name or "").strip()
    if not wanted:
        return False
    return re.search(r"(?<![A-Za-z0-9])%s(?![A-Za-z0-9])" % re.escape(wanted), str(text or ""),
                     re.IGNORECASE) is not None


def scan_rendered_text(pages, forbidden_names=()):
    """Re-screen the text extracted from the RENDERED PDF, line-break-collapsed. Authored text can
    contain no newline, so every newline here is TeX's own line breaking — collapsing first means
    acceptance never depends on where a style happens to break a line."""
    for page_n, page in enumerate(pages, 1):
        flat = re.sub(r"\s*\n\s*", " ", page)
        hit = kfree.forbidden_match(flat)
        if hit:
            note = pdf_programs.reader_note()
            _refuse("rendered page %d carries key/answer/logistics vocabulary (%r)%s"
                    % (page_n, hit.group(0), "; " + note if note else ""))
        hit = machine_term_match(flat)
        if hit:
            _refuse("rendered page %d carries machine vocabulary (%r)" % (page_n, hit.group(0)))
        for name in forbidden_names:
            if name_match(name, flat):
                _refuse("rendered page %d carries the name %r; approver and recorder names never "
                        "reach a student-visible surface" % (page_n, name))


def validate_layout_marks(marks, expected, n_pages, margin_in, log_warnings):
    """Reconcile rendered position marks against the expected inventory. Returns problem list."""
    problems = []
    missing = sorted(set(expected) - set(marks))
    unexpected = sorted(set(marks) - set(expected))
    if missing:
        problems.append("missing expected layout mark(s): %s" % ", ".join(missing))
    if unexpected:
        problems.append("unexpected layout mark(s): %s" % ", ".join(unexpected))
    if problems:
        return problems
    kind_words = {"r": "response area", "c": "code block", "t": "table", "f": "figure",
                  "k": "callout"}
    for mark_id, info in marks.items():
        m = re.fullmatch(r"(i\d+(?:[rctfk])\d+)-a", mark_id)
        if m:
            partner = m.group(1) + "-b"
            if marks[partner]["page"] != info["page"]:
                code = re.fullmatch(r"i\d+([rctfk])\d+", m.group(1)).group(1)
                problems.append("%s %s splits across pages %d and %d"
                                % (kind_words[code], m.group(1), info["page"],
                                   marks[partner]["page"]))
    # an orphaned section heading: the heading and the mark that FOLLOWS it in document order (the
    # section's first item start) land on different pages. Document order comes from the expected
    # inventory, which is recomputed from source — never inferred from the mark file.
    for position, mark_id in enumerate(expected):
        if re.fullmatch(r"s\d+-h", mark_id) and position + 1 < len(expected):
            follower = expected[position + 1]
            if marks[mark_id]["page"] != marks[follower]["page"]:
                problems.append("section heading %s is orphaned at the bottom of page %d"
                                % (mark_id, marks[mark_id]["page"]))
    floor_sp = (float(margin_in) * PT_PER_IN - BOTTOM_GRACE_PT) * SP_PER_PT
    for mark_id, info in sorted(marks.items()):
        if info["y_sp"] < floor_sp:
            problems.append("mark %s lands %.1fpt above the page bottom, inside the bottom margin "
                            "(crowding)" % (mark_id, info["y_sp"] / SP_PER_PT))
    top = max(info["page"] for info in marks.values())
    if top > n_pages:
        problems.append("marks reference page %d but the PDF extracts %d page(s)" % (top, n_pages))
    for warning in log_warnings:
        if warning["kind"] == "overfull_vbox":
            problems.append("the compile log reports an overfull vertical box: %s"
                            % warning["detail"])
    return problems


def overwide_figure_notes(document, figure_payloads, style):
    """Plain notes naming each SVG figure that is wider at its natural size than the box its
    width_fraction leaves even on the full text width (CURR-HARNESS-V1-AUDIT-FIX-001, W2-6).

    The tagged renderer draws an SVG figure as a TikZ picture at its natural size (one SVG unit
    to one point) and never scales it (D5), so such a figure overflows its box wherever it sits:
    the box is width_fraction of the line width, and the line is never wider than the text width.
    These notes only EXPLAIN a horizontal-overflow refusal the render already made; they never
    refuse anything on their own. A payload that is not SVG source (a staged figure read back on
    a rerender) is skipped rather than guessed at."""
    notes = []
    line = text_width_pt(style)
    for section in (document or {}).get("sections") or []:
        for item in section.get("items") or []:
            blocks = list(item.get("intro") or [])
            for part in item.get("parts") or []:
                blocks.extend(part.get("blocks") or [])
            for block in blocks:
                if not isinstance(block, dict) or block.get("kind") != "figure" \
                        or block.get("format") != "svg":
                    continue
                data = (figure_payloads or {}).get(block.get("sha256"))
                if not data:
                    continue
                try:
                    width, _height, _root = _parse_svg(data, "figure %s" % block.get("source"))
                except AssessmentDraftError:
                    continue
                fraction = float(block.get("width_fraction", 0.7))
                allowed = fraction * line
                if width > allowed + 0.05:
                    notes.append("figure %s is %.1fpt wide at its natural size, wider than the "
                                 "at most %.1fpt that its width_fraction %.2f leaves on the full "
                                 "text width; the tagged renderer draws a figure at its natural "
                                 "size and never scales it, so draw the figure narrower or give "
                                 "it a larger width_fraction"
                                 % (block.get("source"), width, allowed, fraction))
    return notes


def unanchored_page_problems(pages, style):
    """Every page that a student would read as an accidental blank page.

    Measured from the RENDERED text, not from the source: a page is anchored when something other
    than the running footer prints on it. A working area that reached a page alone contributes no
    text at all (blank space and ruled lines both extract as nothing), so such a page shows only
    the draft note and the page number — which is exactly the defect this rule closes. A working
    area that legitimately continues onto a page carries its compiler-generated label, and that
    label is text, so the page is anchored and passes."""
    problems = []
    note = str(style.get("draft_note_text") or "").strip()
    for number, page in enumerate(pages, 1):
        residue = page
        if note:
            residue = residue.replace(note, " ")
            # the extracted footer may carry the typography-mapped form of the same note
            for src, dst in TYPOGRAPHY_MAP.items():
                residue = residue.replace(note.replace(src, dst), " ")
        residue = re.sub(r"^\s*\d+\s*$", " ", residue, flags=re.MULTILINE)   # the page number
        if not residue.strip():
            problems.append("page %d prints nothing but the footer, so it reads as an accidental "
                            "blank page; a working area that lands alone on a page must carry its "
                            "generated label or stay with its prompt" % number)
    return problems


_PDF_ID_RX = re.compile(rb"/ID\s*\[\s*<([0-9A-Fa-f]{32})>\s*<([0-9A-Fa-f]{32})>\s*\]")
_FIXED_PDF_ID = b"4144524146543031" * 2  # a fixed 32-hex constant; length-preserving
# the engine's OTHER serialization of the same identifier: a PDF literal string. xdvipdfmx picks
# literal over hex when the identifier's bytes make the escaped literal shorter, so which form a
# compile emits varies with the path-derived identifier VALUE — same metadata, second spelling.
_PDF_ID_LITERAL_RX = re.compile(
    rb"/ID\s*\[\s*(\((?:[^\\()\r\n]|\\[0-7]{1,3}|\\[nrtbf()\\])*\))"
    rb"\s*(\((?:[^\\()\r\n]|\\[0-7]{1,3}|\\[nrtbf()\\])*\))\s*\]")
_PDF_LITERAL_ESCAPES = {b"n": b"\n", b"r": b"\r", b"t": b"\t", b"b": b"\b", b"f": b"\f",
                        b"(": b"(", b")": b")", b"\\": b"\\"}


def _pdf_literal_bytes(token):
    """Decode ONE flat PDF literal-string token `(...)` to its raw bytes, or None when it is not
    the simple escaped form the engine writes (nesting, line breaks, or unknown escapes refuse)."""
    body = token[1:-1]
    out = bytearray()
    i = 0
    while i < len(body):
        char = body[i:i + 1]
        if char == b"\\":
            nxt = body[i + 1:i + 2]
            if nxt in b"01234567":
                digits = b""
                j = i + 1
                while j < len(body) and len(digits) < 3 and body[j:j + 1] in b"01234567":
                    digits += body[j:j + 1]
                    j += 1
                out.append(int(digits, 8))
                i = j
            elif nxt in _PDF_LITERAL_ESCAPES:
                out += _PDF_LITERAL_ESCAPES[nxt]
                i += 2
            else:
                return None
        elif char in (b"(", b")"):
            return None
        else:
            out += char
            i += 1
    return bytes(out)


_PDF_OBJ_HEADER_RX = re.compile(rb"\d{1,10}\s+\d{1,5}\s+obj\b")
_PDF_XREF_TYPE_RX = re.compile(rb"/Type\s*/XRef\b")
_PDF_STARTXREF_TAIL_RX = re.compile(rb"[ \t\r\n]+(\d{1,10})")


def _pdf_dictionary_span(pdf_bytes, dict_start):
    """The end offset (exclusive) of the balanced `<< ... >>` dictionary opening at `dict_start`,
    or None. String-aware and nothing more: literal strings `(...)` (escape- and nesting-aware)
    and hex strings `<...>` are skipped so their bytes can never masquerade as dictionary
    delimiters. Anything unbalanced, unterminated, or not starting with `<<` is None — the
    caller then leaves the file unchanged rather than guessing."""
    if pdf_bytes[dict_start:dict_start + 2] != b"<<":
        return None
    depth = 0
    i = dict_start
    end = len(pdf_bytes)
    while i < end:
        two = pdf_bytes[i:i + 2]
        if two == b"<<":
            depth += 1
            i += 2
        elif two == b">>":
            depth -= 1
            i += 2
            if depth == 0:
                return i
        elif pdf_bytes[i:i + 1] == b"(":
            paren = 1
            i += 1
            while i < end and paren:
                char = pdf_bytes[i:i + 1]
                if char == b"\\":
                    i += 2
                    continue
                if char == b"(":
                    paren += 1
                elif char == b")":
                    paren -= 1
                i += 1
            if paren:
                return None
        elif pdf_bytes[i:i + 1] == b"<":
            close = pdf_bytes.find(b">", i + 1)
            if close < 0:
                return None
            i = close + 1
        else:
            i += 1
    return None


def _final_xref_id_match(pdf_bytes):
    """The ONE admitted /ID array inside the final cross-reference object, or None.

    Locating, not parsing: the file's FINAL `startxref` declaration names the byte offset of the
    final cross-reference object; this walks exactly that path — a parseable in-bounds offset,
    an indirect-object header AT that offset, its balanced dictionary carrying the `/Type /XRef`
    role and opening a stream — and admits an /ID array only inside that one dictionary, and
    only when the dictionary holds exactly one. Every absent, ambiguous, malformed, or
    unsupported structure returns None, and the caller then measures reproducibility over the
    unchanged bytes rather than rewriting a pattern it cannot prove is the trailer identifier.

    Returns (kind, match, dict_start) where kind is "hex" or "literal" and the match's offsets
    are relative to `pdf_bytes` itself."""
    anchor = pdf_bytes.rfind(b"startxref")
    if anchor < 0:
        return None
    tail = _PDF_STARTXREF_TAIL_RX.match(pdf_bytes, anchor + len(b"startxref"))
    if tail is None:
        return None
    offset = int(tail.group(1))
    if offset >= len(pdf_bytes):
        return None
    header = _PDF_OBJ_HEADER_RX.match(pdf_bytes, offset)
    if header is None:
        return None
    dict_start = header.end()
    while pdf_bytes[dict_start:dict_start + 1] in (b" ", b"\t", b"\r", b"\n"):
        dict_start += 1
    dict_end = _pdf_dictionary_span(pdf_bytes, dict_start)
    if dict_end is None:
        return None
    dictionary = pdf_bytes[dict_start:dict_end]
    if not _PDF_XREF_TYPE_RX.search(dictionary):
        return None
    if not re.match(rb"\s*stream", pdf_bytes[dict_end:]):
        return None            # the engine's cross-reference object is a stream object
    hex_matches = [(("hex"), m) for m in _PDF_ID_RX.finditer(pdf_bytes, dict_start, dict_end)]
    literal_matches = [(("literal"), m)
                       for m in _PDF_ID_LITERAL_RX.finditer(pdf_bytes, dict_start, dict_end)]
    admitted = hex_matches + literal_matches
    if len(admitted) != 1:
        return None            # absent or ambiguous: measured, never assumed
    kind, match = admitted[0]
    return kind, match, dict_start


def _normalize_pdf_id(pdf_bytes):
    """Rewrite the FINAL cross-reference object's /ID pair to a fixed constant. The engine
    derives the identifier from the compile directory path, which is the ONLY path-dependent
    byte in an otherwise reproducible render; normalizing it makes byte identity a property of
    the governed inputs.

    LOCATION-BOUND, not pattern-bound. The admitted span is found by following the file's final
    `startxref` declaration to the final cross-reference stream object (`/Type /XRef`) and
    admitting exactly one /ID array inside that object's own dictionary — never by matching a
    byte pattern wherever it happens to occur. An /ID-shaped span in a catalog, a content
    stream, or any other dictionary is therefore untouchable by construction.

    TWO SERIALIZATIONS, ONE IDENTIFIER. The engine writes the 16-byte identifier either as hex
    strings `<32 hex>` (normalized in place, length-preserved) or — when the identifier's own
    bytes make that spelling shorter — as a literal string `(...)` with octal escapes
    (canonicalized to the same fixed hex form, only when both members decode cleanly to exactly
    16 bytes). Anything else passes through unchanged and reproducibility is then measured,
    not assumed.

    WHY THE LITERAL REWRITE IS PARSER-SAFE despite changing length: `startxref` points at the
    cross-reference object's START, which does not move; the offsets its stream describes are
    the starts of PRECEDING objects; the stream payload and its declared direct /Length are
    untouched. Nothing in the file addresses a byte after the rewritten span, so re-spelling
    the identifier cannot invalidate a recorded offset. This is proven with negative controls
    and a real-render round trip in the focused validator rather than assumed."""
    located = _final_xref_id_match(pdf_bytes)
    if located is None:
        return pdf_bytes
    kind, match, _dict_start = located
    if kind == "hex":
        text = match.group(0)
        text = text.replace(match.group(1), _FIXED_PDF_ID)
        text = text.replace(match.group(2), _FIXED_PDF_ID)
        if len(text) != len(match.group(0)):
            return pdf_bytes   # never with shifted offsets on the in-place path
        return pdf_bytes[:match.start()] + text + pdf_bytes[match.end():]
    decoded = (_pdf_literal_bytes(match.group(1)), _pdf_literal_bytes(match.group(2)))
    if any(value is None or len(value) != 16 for value in decoded):
        return pdf_bytes       # not the engine's identifier shape; leave the bytes alone
    canonical = b"/ID[<" + _FIXED_PDF_ID + b"><" + _FIXED_PDF_ID + b">]"
    return pdf_bytes[:match.start()] + canonical + pdf_bytes[match.end():]


# The environment variables kpathsea consults to decide WHICH file the engine loads. Binding a
# package by digest proves the bound file exists; it does not prove the engine read it, because a
# host TEXINPUTS or TEXMFHOME can point the search somewhere else entirely. For a semantic render
# these are removed from the child environment so the bound tree is the only tree in play.
_KPATHSEA_OVERRIDES = (
    "TEXMFCNF", "TEXINPUTS", "LUAINPUTS", "CLUAINPUTS", "TEXMFHOME", "TEXMF", "TEXMFDBS",
    "TEXMFLOCAL", "TEXMFVAR", "TEXMFCONFIG", "TEXMFSYSVAR", "TEXMFSYSCONFIG", "TEXMFDIST",
    "TEXMFMAIN", "TEXFORMATS", "TEXPOOL", "TEXFONTMAPS", "ENCFONTS", "OPENTYPEFONTS",
    "TTFONTS", "T1FONTS", "AFMFONTS", "VFFONTS", "TFMFONTS", "TEXDOCS", "TEXSOURCES",
    "TEXMFCACHE", "LUATEXDIR", "TEXMFOS", "SELFAUTOLOC", "SELFAUTODIR", "SELFAUTOPARENT",
)


def _render_environment(semantic=False):
    """The environment ONE compile subprocess receives. Built as a copy and passed explicitly —
    this module never mutates os.environ, because a process-global write is visible to every other
    thread and concurrent render in the process and cannot be made safe by restoring it afterwards.

    SOURCE_DATE_EPOCH pins the timestamps the engine embeds; FORCE_SOURCE_DATE additionally pins
    the Creator banner ("XeTeX output YYYY.MM.DD:HHMM"), which SOURCE_DATE_EPOCH alone does not
    govern here — without it two compiles a minute apart differ by exactly that banner."""
    environment = dict(os.environ)
    environment["SOURCE_DATE_EPOCH"] = "1"
    environment["FORCE_SOURCE_DATE"] = "1"
    if semantic:
        # Removed, never overwritten with a guess: the portable tree carries its own
        # texmf.cnf, and letting it use its own defaults is what makes the bound digests
        # mean something. A host variable left in place could redirect the engine to an
        # unbound copy of the very packages this run verified.
        for name in _KPATHSEA_OVERRIDES:
            environment.pop(name, None)
    return environment


def _semantic_command(workdir, engine_path, passes):
    """The exact argv for ONE semantic compile pass: an ABSOLUTE engine under the approved
    root, shell escape off, and nothing resolved from PATH."""
    return [str(engine_path), "-interaction=nonstopmode", "-halt-on-error", "-no-shell-escape",
            "-output-directory", str(workdir), "document.tex"]


# Tagging needs more than one pass to settle: the structure tree, the cross-reference data and
# the mark inventory are all written on a later pass than the one that discovers them. The
# toolchain proof used three, and three is fixed here rather than looped-until-stable so that a
# render can never quietly spend an unbounded number of passes.
SEMANTIC_PASSES = 3
