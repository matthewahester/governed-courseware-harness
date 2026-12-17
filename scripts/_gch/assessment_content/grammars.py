"""The closed block grammar's field sets (blocks, semantic figures and blocks, the formula table) and its link
and inline-run validators.

Moved verbatim from scripts/_assessment_draft_content.py (CURR-HARNESS-V1-CODE-CLEANUP-001), which imports every
name defined here back, so callers keep reaching it there.
"""
from __future__ import annotations

import re

import _key_free_draft_safety as kfree

from _gch.assessment_content.common import _refuse
from _gch.assessment_content.text_terms import machine_term_match, student_text
from _gch.assessment_content.math_notation import translate_math


# =====================================================================================================
# THE CLOSED BLOCK GRAMMAR — validate one document against the pinned anatomy
# =====================================================================================================
_BLOCK_FIELDS = {
    "text": {"kind", "text", "runs"},
    "math": {"kind", "notation"},
    "table": {"kind", "caption", "columns", "rows"},
    "code": {"kind", "language", "lines"},
    "figure": {"kind", "source", "format", "sha256", "description", "width_fraction",
               "stimulus_id"},
    "response_space": {"kind", "height_cm", "style"},
    "callout": {"kind", "callout_kind", "title", "body"},
    "list": {"kind", "entries"},
}

# ADDITIVE v0.3 source grammar, reachable ONLY under a semantic-renderer profile.
#
# Two separate ideas that the v0.2 grammar could not tell apart:
#   * `description` is the VISIBLE caption a sighted reader sees printed under the figure;
#   * `alt_text` is the alternative text that reaches the PDF as /Alt and is never printed.
# They are deliberately distinct fields, because a caption that repeats the alt text helps
# nobody and a caption is not a description of the display.
#
# `decorative` is an EXPLICIT state, never inferred. A decorative figure carries no alt text, and
# its GRAPHIC is emitted as artifact ink: no Figure structure element and no alternative text.
# Its `description` is REQUIRED and is still printed, and still reaches the structure tree as
# Caption content, so the source block as a whole is not absent from the structure. A decorative
# figure cannot satisfy a visual-stimulus obligation.
_SEMANTIC_FIGURE_FIELDS = {"alt_text", "decorative"}
# The link block exists only under the successor. Its grammar is closed in both directions:
# visible text a human can read out of context, and one absolute https URI. The URI is bound
# into the document and NEVER fetched, resolved, or previewed by this kernel.
_SEMANTIC_BLOCK_FIELDS = {"link": {"kind", "text", "url"}}
_SEMANTIC_BLOCK_KINDS = tuple(sorted(_SEMANTIC_BLOCK_FIELDS))

# ADDITIVE v0.5 source grammar (CURR-ASSESSMENT-FORMULAS-WORDING-V01-001): the formula table, admitted
# ONLY where the anatomy's `formulas_permitted` is true. Everywhere else `formulas` is an unknown kind
# and refuses with the historical closed-grammar message, byte for byte. Each row names one quantity
# and gives its formula, either as notation (translated under the anatomy's mathematics edition and
# set at display size) or, where the notes give the formula in words, as short student text. It is
# set as a table: two columns headed by the compiler, with a table's marks, page rules and width
# rule, so wrap_columns wraps it and the right-edge gate measures it.
FORMULA_TABLE_KIND = "formulas"
_FORMULA_TABLE_FIELDS = {"kind", "rows", "caption"}
FORMULA_TABLE_COLUMNS = ("Quantity", "Formula")
FORMULA_TABLE_MAX_ROWS = 10
_HTTPS_URL_RX = re.compile(r"^https://[A-Za-z0-9.-]+\.[A-Za-z]{2,}(?::\d{1,5})?(?:/[^\s<>\"'\\]*)?$")


def _validate_link(block, what):
    """One successor link block: descriptive visible text plus one absolute https URI."""
    text = student_text(block.get("text"), "%s link text" % what, limit=120)
    if len(text.split()) < 2:
        _refuse("%s link text %r is not descriptive; link text is read out of context, so a "
                "bare word or URL is refused" % (what, text))
    if text.lower().startswith(("http", "www.")) or "://" in text:
        _refuse("%s link text is a URL; the visible text must describe the destination" % what)
    url = block.get("url")
    if not isinstance(url, str) or not url.strip():
        _refuse("%s link needs a url" % what)
    url = url.strip()
    if len(url) > 300:
        _refuse("%s link url exceeds 300 characters" % what)
    lowered = url.lower()
    for scheme in ("file:", "data:", "javascript:", "vbscript:", "mailto:", "ftp:", "http:",
                   "tel:", "blob:", "about:"):
        if lowered.startswith(scheme):
            _refuse("%s link url uses the %r scheme; only an absolute https URL is admitted, and "
                    "the URL is never fetched" % (what, scheme.rstrip(":")))
    if "@" in url.split("//", 1)[-1].split("/", 1)[0]:
        _refuse("%s link url carries credentials in its authority; that form is refused" % what)
    for ch in url:
        if not (32 < ord(ch) < 127):
            _refuse("%s link url carries a non-printable or non-ASCII character" % what)
        # The URL is the one composer input that reaches TeX without passing student_text or
        # tex_text, so any character TeX reads as syntax is refused HERE by the closed
        # grammar rather than surfacing as a compile failure in the middle of a production.
        if ch in r"{}\$&#^~%":
            _refuse("%s link url carries the character %r, which the typesetter reads as "
                    "syntax; the admitted URL character set is closed" % (what, ch))
    if not _HTTPS_URL_RX.fullmatch(url):
        _refuse("%s link url %r is not a well-formed absolute https URL" % (what, url))
    hit = kfree.forbidden_match(url) or machine_term_match(url)
    if hit:
        _refuse("%s link url carries forbidden vocabulary (%r)" % (what, hit.group(0)))
    return text, url


def _validate_runs(runs, what):
    if not isinstance(runs, list) or not runs:
        _refuse("%s runs must be a non-empty list" % what)
    if len(runs) > 30:
        _refuse("%s has more than 30 runs" % what)
    for n, run in enumerate(runs, 1):
        label = "%s run %d" % (what, n)
        if not isinstance(run, dict) or len(run) != 1:
            _refuse("%s must be exactly one {text: ...} or {math: ...} mapping" % label)
        ((key, value),) = run.items()
        if key == "text":
            student_text(value, label, limit=400, allow_empty=True)
        elif key == "math":
            translate_math(value, label)
        else:
            _refuse("%s uses unknown run kind %r; runs are text or math only" % (label, key))
