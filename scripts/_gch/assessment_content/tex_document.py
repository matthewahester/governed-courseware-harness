"""The composed document's units and grace margins, part labels, position marks and the expected mark set, and
the stacked title sizes.

Moved verbatim from scripts/_assessment_draft_content.py (CURR-HARNESS-V1-CODE-CLEANUP-001), which imports every
name defined here back, so callers keep reaching it there.
"""
from __future__ import annotations

from _gch.assessment_content.grammars import FORMULA_TABLE_KIND


# =====================================================================================================
# THE COMPOSED DOCUMENT — XeLaTeX/Times course-handout standard, position-marked, closed environments
# =====================================================================================================
# Every mark is written to a \write side file at shipout: id|page|x_sp|y_sp. Nothing visible is added
# to the page. Non-text blocks are wrapped in unbreakable boxes, so a block can never split across a
# page break by construction — the mark pairs prove it from the RENDERED bytes rather than trusting
# the source, and the bottom-margin floor catches a box or line that lands in the margin.
BOTTOM_GRACE_PT = 14.0
# How far past the right margin line a table's closing mark may sit before the wrap_columns
# check refuses: the mark rides one thin space after the tabular box, so a table that exactly
# fills the text width lands its mark a fraction of a point past the line.
RIGHT_GRACE_PT = 1.0
SP_PER_PT = 65536.0
PT_PER_IN = 72.27
PT_PER_CM = 28.4528


# How a part is NAMED in a compiler-generated working-space label, matching what the page shows.
_PART_LABEL_TEXT = {
    "alpha_paren": lambda n: chr(ord("a") + n - 1) if 1 <= n <= 26 else str(n),
    "roman_paren": lambda n: ("i", "ii", "iii", "iv", "v", "vi", "vii", "viii", "ix",
                              "x")[n - 1] if 1 <= n <= 10 else str(n),
    "arabic_paren": lambda n: str(n),
}


def _mark(mark_id):
    return r"\APmk{%s}" % mark_id


def expected_marks(document, anatomy):
    """The deterministic mark inventory this document must produce when rendered. Recomputed from
    validated source + anatomy by builder, checker, and validator alike — never trusted from disk."""
    marks = ["t-e"]
    if anatomy["name_date_line"]:
        marks.append("nd-e")
    if anatomy["directions_placement"] == "after_title":
        marks.append("d-e")
    item_n = 0
    section_n = 0
    for section in document.get("sections") or []:
        section_n += 1
        if section.get("heading") is not None:
            marks.append("s%d-h" % section_n)
        for item in section.get("items") or []:
            item_n += 1
            marks.append("i%d-s" % item_n)
            counters = {"r": 0, "c": 0, "t": 0, "f": 0, "k": 0}

            def block_marks(block):
                kind = block.get("kind")
                # a v0.5 formula table carries a table's marks, so a table's page and width
                # rules (and the right-edge gate under wrap_columns) measure it
                code = {"response_space": "r", "code": "c", "table": "t",
                        "figure": "f", "callout": "k", FORMULA_TABLE_KIND: "t"}.get(kind)
                if code:
                    counters[code] += 1
                    marks.append("i%d%s%d-a" % (item_n, code, counters[code]))
                    marks.append("i%d%s%d-b" % (item_n, code, counters[code]))

            for block in item.get("intro") or []:
                block_marks(block)
            part_n = 0
            for part in item.get("parts") or []:
                part_n += 1
                marks.append("i%dp%d-s" % (item_n, part_n))
                for block in part.get("blocks") or []:
                    block_marks(block)
    return marks


# Type sizes for the stacked title block, largest on the assessment title: the label is a kicker
# above it and the term a quiet subtitle below, so the hierarchy reads in one glance.
_STACKED_TITLE_SIZES = (r"\large", r"\Large", r"\normalsize")
