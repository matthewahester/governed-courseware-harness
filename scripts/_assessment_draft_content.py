#!/usr/bin/env python3
"""_assessment_draft_content — the closed content layer of the Assessment Draft kernel.

WHAT THIS MODULE IS. The bounded content machinery behind scripts/_assessment_draft.py: the closed
student-document block grammar, the constrained mathematics translator, the student-visible text
screens, the hash-bound local figure model, the closed SVG-subset translator, the XeLaTeX/Times
document composer, and the rendered-evidence layer (position marks, extracted-text re-screening,
page reconciliation). It renders ONE private, key-free assessment draft PDF from request-authored
structured content and profile-owned presentation — nothing else.

CLOSED, NOT FILTERED. Every surface here is allow-listed: block kinds, block fields, mathematics
tokens, figure formats, SVG elements and attributes, TeX packages, and the emitted environments are
all closed vocabularies. Caller-authored raw TeX, TeX directives, HTML, remote embeds, arbitrary
file inclusions, and unknown fields are REFUSED, never escaped, stripped, or repaired. Figures are
hash-bound local files owned by the session input root, staged under generated names (a caller never
chooses a destination), and every figure carries a required student-facing description that passes
the same screens as any other student-visible text.

THE PAGE IS A CLEAN HANDOUT. The rendered student page shows course/assessment title, an optional
Name and Date line, concise directions, numbered questions with lettered parts, the assessment's
own content, a restrained draft-review footer, and a page number. Machine vocabulary, identifiers,
hashes, paths, filenames, governance terms, answers, solutions, keys, rubrics, scores, point values,
due dates, submission logistics, and instructor-only material are screened out of the SOURCE and
re-screened out of the TEXT EXTRACTED FROM THE RENDERED PDF (line-break-collapsed, so acceptance
never depends on where TeX happens to break a line).

RENDERING POSTURE. XeLaTeX with a profile-owned Times New Roman mapping; shell escape disabled; the
MiKTeX installer disabled per invocation; no TeX package is ever installed and no global TeX or font
configuration is changed; a missing engine, font, or package is a CONTROLLED REFUSAL naming what is
absent. Every compile runs in its OWN freshly allocated, exclusively owned scratch directory, and
the subprocess environment is built per invocation and passed explicitly — os.environ is never
mutated, so concurrent renders cannot see or corrupt each other. PDF byte reproducibility is
MEASURED by compiling twice in two INDEPENDENTLY ALLOCATED directories and comparing the results
after one trailer-identifier normalization — length-preserving over the engine's hexadecimal
serialization, and a guarded, parser-safe canonicalization of the engine's alternative
literal-string serialization of the same path-derived identifier. That measurement is a claim
about those two compiles on this machine at this moment — not about other machines, engine
builds, or times — and when they differ it is recorded as false rather than rewritten into
agreement.

Evidence, not certification. A clean screen, a reconciled mark set, and a compiled PDF are evidence
for a human review — never a claim of correctness, pedagogical quality, accessibility conformance,
or readiness of any kind.
"""
from __future__ import annotations

import contextvars
import functools
import hashlib
import os
import re
import shutil
import struct
import subprocess
import sys
import xml.etree.ElementTree as _ET
import zlib
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import _authoring_runtime as art  # noqa: E402  (the project's link-like primitive: symlinks AND Windows junctions/reparse points, one detector, not a weaker local copy)
import _key_free_draft_safety as kfree  # noqa: E402  (the shared key-free lexicon; one vocabulary, not two)
import _scratch as scratch  # noqa: E402
import _pdf_programs as pdf_programs  # noqa: E402  (the one stated way to find pdftotext and pdfinfo)


# Moved verbatim to scripts/_gch/assessment_content/errors.py (re-exported below CLOSED VOCABULARIES).
# Moved verbatim to scripts/_gch/assessment_content/common.py (re-exported below CLOSED VOCABULARIES).


# =====================================================================================================
# CLOSED VOCABULARIES
# =====================================================================================================

# The assessment families this kernel produces. Family selection changes STRUCTURE AND SPACING
# through the pinned anatomy profile; the visual identity (fonts, margins, chrome) stays the shared
# course-handout standard. The exit_ticket family was added by the Assessment Program kernel v0.1
# (2026-08-16 epoch); the three earlier epochs pair the original four families and stay recognized
# through the closed historical list in the plan-structure checker.
DOCUMENT_FAMILIES = ("problem_set", "quiz_exam", "guided_worksheet", "analytic_project_brief",
                     "exit_ticket")

BLOCK_KINDS = ("text", "math", "table", "code", "figure", "response_space", "callout", "list")
CALLOUT_KINDS = ("note", "data", "scenario")
CODE_LANGUAGES = ("r", "python", "text")
# The figure formats a CALLER may supply. PDF is deliberately absent: admitting an arbitrary PDF
# and screening it with a token blacklist is not a static-picture boundary — this kernel contains
# no PDF parser, so it cannot establish what an arbitrary PDF does, and a screen it cannot back is
# worse than a format it does not accept. Raster figures are header-parsed and bounded; vector
# figures arrive as SVG inside the closed subset and are translated to PDF by THIS kernel, so the
# only PDF that ever reaches TeX is one this code generated byte-for-byte from validated input.
FIGURE_FORMATS = ("png", "jpeg", "svg")
RESPONSE_AREA_STYLES = ("blank_space", "ruled_lines", "open_box")
PART_LABEL_STYLES = ("alpha_paren", "roman_paren", "arabic_paren")
ITEM_SPACING_LEVELS = ("compact", "standard", "generous")

_ITEM_ID_RX = re.compile(r"^item-[0-9]+$")
_PART_ID_RX = re.compile(r"^part-[0-9]+$")

# The closed anatomy grammar: the exact parameter set an assessment_document_anatomy profile carries.
# The set must match EXACTLY — an unknown parameter is refused, and a missing one is refused, so a
# profile can neither smuggle behavior nor silently under-specify it.
ANATOMY_PARAM_KEYS = (
    "document_family", "name_date_line", "directions_placement", "section_headings",
    "part_labels", "item_spacing", "item_break_policy", "response_space_policy",
    "default_response_height_cm", "default_response_style", "callouts_permitted",
    "figures_permitted", "code_permitted",
)

# ADDITIVE v0.2 anatomy parameters. They are OPTIONAL by construction: a v0.1.0 record that predates
# them stays byte-identical and still validates, resolving each absent key to the default below —
# which reproduces v0.1 behavior exactly. The set is still closed: a key outside required+optional
# refuses, so a profile can neither smuggle behavior nor silently under-specify it.
#
# The two ADDITIVE v0.3 directions limits (concise-directions successor, mission
# CURR-ASSESSMENT-DRAFT-DRIVE-REVISION-AND-DIRECTIONS-007) are optional on exactly the same terms.
# Their defaults reproduce the historical behavior EXACTLY: every profile that predates them keeps
# up to four directions paragraphs of up to 600 characters each, and the 2,400-character normalized
# ceiling can never refuse content those per-paragraph limits admit, because the student-visible
# character set is closed printable ASCII and the shared normalized projection only removes or
# substitutes one-for-one — it never expands. A successor profile tightens both explicitly.
#
# The five ADDITIVE v0.5 parameters (mission CURR-ASSESSMENT-FORMULAS-WORDING-V01-001) are optional
# on exactly the same terms, and each default is today's behavior, byte for byte: `math_vocabulary`
# selects the mathematics edition (closed_core, the historical closed vocabulary, or
# course_notation, which adds the course's upright abbreviations and text(...) words and numbers,
# as MATH_TEXT_RULE states);
# `formulas_permitted` admits the `formulas` block; `question_paragraph_indent` decides whether a
# stem's later text paragraphs keep the first paragraph's left edge; `callout_math` admits formula
# runs in a callout body; and `wording` carries the wording budgets, caps and watch lists (absent:
# nothing is measured, warned or refused). Every record that predates them resolves each to its
# default, so it validates, composes and recomposes exactly as it did.
#
# The v0.6 record (CURR-ASSESSMENT-WORDING-TUNE-DEFAULT-V01-001) adds no anatomy key. It selects a
# third mathematics edition, course_notation_ranges_with_to, and carries optional `wording` keys
# (WORDING_OPTIONAL_* below); a record without them measures exactly as v0.5 does.
#
# The v0.7 record (CURR-GUIDE-V02-ASSESSMENT-HARDEN-001, 2026-12-08) adds one optional key,
# `formula_row_padding_pt`: the space set above and below each formula in a formula table, and the
# switch for the clearance measurement that goes with it (FORMULA_ROW_MIN_CLEARANCE_PT). Absent
# (None), the formula table composes exactly as v0.5 and v0.6 compose it, and nothing is measured.
ANATOMY_OPTIONAL_PARAM_KEYS = ("response_location", "separate_paper_instruction_text",
                               "directions_paragraph_limit", "directions_visible_char_limit",
                               "math_vocabulary", "formulas_permitted",
                               "question_paragraph_indent", "callout_math", "wording",
                               "formula_row_padding_pt")
ANATOMY_PARAM_DEFAULTS = {
    "response_location": "on_handout",
    "separate_paper_instruction_text":
        "Complete this review neatly on separate paper. Number each response and show "
        "supporting work.",
    "directions_paragraph_limit": 4,
    "directions_visible_char_limit": 2400,
    "math_vocabulary": "closed_core",
    "formulas_permitted": False,
    "question_paragraph_indent": "first_only",
    "callout_math": False,
    "wording": None,
    "formula_row_padding_pt": None,
}
# The closed range of `formula_row_padding_pt`, in points.
FORMULA_ROW_PADDING_RANGE_PT = (0.5, 4.0)

# The closed course-handout style grammar carried by an assessment_pdf_style profile's
# handout_params block. Geometry and typography of the shared visual identity; never item content.
HANDOUT_PARAM_KEYS = (
    "typeface_request", "fontsize_pt", "margin_in", "line_spacing", "title_treatment",
    "name_date_rule", "directions_heading_text", "monochrome", "question_numbering",
    "footer_page_number", "draft_note_text", "response_rule_spacing_pt", "table_rules",
    "code_presentation", "callout_presentation", "list_marker", "overflow_guard",
)

# ADDITIVE v0.2 course-handout style parameters, optional on exactly the same terms as the anatomy
# ones above: absent means the v0.1 default, so historical records keep their single-line title.
# `table_overflow` (2026-09-12, CURR-INTRO-STATS-MATERIALS-POLISH-V01-002) is additive on the same
# terms: absent means `none`, the historical table (every column at its natural width, whatever
# that width is), so every record that predates it recomposes byte-for-byte.
HANDOUT_OPTIONAL_PARAM_KEYS = ("title_layout", "table_overflow")
HANDOUT_PARAM_DEFAULTS = {"title_layout": "single_line", "table_overflow": "none"}

# Moved verbatim to scripts/_gch/assessment_content/ (CURR-HARNESS-V1-CODE-CLEANUP-001). Every name is imported
# back here, so callers, validators and patches that reach it through this module find the same object as before.
from _gch.assessment_content.errors import AssessmentDraftError, NewlyRefusedSvgFeature  # noqa: E402
from _gch.assessment_content.common import _refuse, _SHA256_RX  # noqa: E402
from _gch.assessment_content.text_terms import (  # noqa: E402
    MATH_VOCABULARIES, COURSE_NOTATION_EDITIONS, _PRE_AUDIT_FIX, TYPOGRAPHY_MAP, MACHINE_WORD_TERMS, _MACHINE_PHRASES,
    MACHINE_PHRASE_PATTERNS, MACHINE_TERM_PATTERNS, _WORD_RX_CACHE, machine_term_match, _NON_CURRENCY_DOLLAR_RX,
    student_text)
from _gch.assessment_content.semantic_renderer import (  # noqa: E402
    SEMANTIC_RENDERER_KEYS, SEMANTIC_RENDERER_OPTIONAL_KEYS, SEMANTIC_ENGINES, SEMANTIC_MATH_SETUPS,
    SEMANTIC_CONTRACT_VERSIONS, SEMANTIC_MATH_ALT_CONTRACTS, SEMANTIC_MATH_ALTS, SEMANTIC_DOCUMENT_LANGUAGES,
    SEMANTIC_TOOLCHAIN_KEYS, SEMANTIC_EXECUTABLE_ROLES, _TOOLCHAIN_EXECUTABLE_KEYS, _TOOLCHAIN_PACKAGE_KEYS,
    _TOOLCHAIN_INVENTORY_KEYS, SEMANTIC_SEED_MODULUS, semantic_renderer, semantic_renderer_errors, semantic_math_alt,
    SEMANTIC_IMMUTABLE_KEYS, semantic_immutable_payload, semantic_immutable_digest, semantic_seed, TYPEFACE_MAP,
    TITLE_TREATMENTS, NAME_DATE_RULES, QUESTION_NUMBERINGS, FOOTER_PAGE_NUMBERS, TABLE_RULE_STYLES,
    CODE_PRESENTATIONS, CALLOUT_PRESENTATIONS, LIST_MARKERS, DIRECTIONS_PLACEMENTS, ITEM_BREAK_POLICIES,
    RESPONSE_SPACE_POLICIES, RESPONSE_LOCATIONS, TITLE_LAYOUTS, TABLE_OVERFLOWS, QUESTION_PARAGRAPH_INDENTS,
    WORDING_KEYS, WORDING_BUDGET_KEYS, WORDING_CAP_KEYS, WORDING_OPTIONAL_KEYS, WORDING_BUDGET_CORE_KEYS,
    WORDING_TASK_BUDGET_KEYS, WORDING_OPTIONAL_BUDGET_KEYS, WORDING_OPTIONAL_CAP_KEYS, WORDING_GLOSS_KEYS,
    ARITHMETIC_PATTERN_SCOPES, _TIMES_ASCII_WIDTHS, _TABCOLSEP_PT, _PAPER_WIDTH_PT, estimate_text_width_pt,
    text_width_pt, wrapped_column_widths_pt, pre_audit_fix_composition, pre_audit_fix_composition_active,
    _PRE_QUOTE_PAIRING, pre_quote_pairing_composition, pre_quote_pairing_composition_active, EARLIER_COMPOSITIONS,
    earlier_composition, _PRE_AUDIT_FIX_SVG_SUBSET, pre_audit_fix_svg_subset, _earlier_svg_subset, keeps_natural_width,
    ITEM_SPACING_CM, REQUIRED_TEX_PACKAGES, RAW_DIRECTIVE_RX, _TEX_ESCAPES, _BACKSLASH_SENTINEL, _QUOTE_OPENERS,
    pair_straight_quotes, tex_text, tex_alt_text)
from _gch.assessment_content.math_notation import (  # noqa: E402
    GREEK, UPPER_GREEK, MATH_WORDS, MATH_BARE_OPERATORS, MATH_ROMAN_OPERATORS, MATH_LOG_LIKE, MATH_BIG_OPERATORS,
    MATH_FUNC_ONE, MATH_FUNC_TWO, MATH_DECORATIONS, MATH_SIMPLE_OPS, MATH_TOKEN_RX, MATH_COURSE_ABBREVIATIONS,
    MATH_TEXT_ARGUMENT_LIMIT, MATH_TEXT_RULE, MATH_TEXT_RULE_RANGES_WITH_TO, MATH_TEXT_RULES,
    _MATH_TEXT_DIGIT_HYPHEN_RX, _MATH_TEXT_OPEN_RX, _MATH_TEXT_NESTED_RX, _MATH_TEXT_DIGIT_COMMA_RUN_RX,
    _MATH_TEXT_THOUSANDS_RX, _MATH_EDITION, math_edition_of, math_edition_scope, current_math_edition,
    _course_notation_in_force, current_math_text_rule, _within_math_edition, _TextToken, _text_token, _math_tokens,
    _spelling_guard, _script_star, _refuse_second_script, _MathParser, _course_name_refusals, _printed_reading,
    _screen_formula_in_context, translate_math, _DESCRIBE_GREEK_UPPER, _DESCRIBE_WORDS, _DESCRIBE_SIMPLE_OPS,
    _DESCRIBE_BIG_OPERATORS, _DESCRIBE_LOG_LIKE, _DESCRIBE_DECORATIONS, _DESCRIBE_ALPHABET_RX, _MathDescriber,
    describe_math, document_math_alternatives)
from _gch.assessment_content.grammars import (  # noqa: E402
    _BLOCK_FIELDS, _SEMANTIC_FIGURE_FIELDS, _SEMANTIC_BLOCK_FIELDS, _SEMANTIC_BLOCK_KINDS, FORMULA_TABLE_KIND,
    _FORMULA_TABLE_FIELDS, FORMULA_TABLE_COLUMNS, FORMULA_TABLE_MAX_ROWS, _HTTPS_URL_RX, _validate_link,
    _validate_runs)
from _gch.assessment_content.wording_measures import (  # noqa: E402
    _WORDING_FORMULA_WORD, _WORDING_LIMIT_RANGE, _WORDING_LIST_LIMIT, _WORDING_ENTRY_LIMIT, _WORDING_TERMS_LIMIT,
    _WORDING_GAP, _SENTENCE_END_RX, _WORDING_WORD_RX, _WORDING_PHRASE_RX, _WORDING_TERM_RX, _WORDING_QUOTATION_RX,
    _WORDING_QUESTION_RX, _WORDING_RELATIONS, _WORDING_TEXT_CALL_RX, _wording_pattern_ok, _wording_limits_shape_ok,
    _wording_gloss_errors, wording_param_errors, _wording_text, _wording_sentences, _wording_sentence_spans,
    _wording_quotations, _wording_without_quotations, _wording_tasks, _wording_phrase_rx, _wording_pattern_rx,
    _notation_has_relation, _wording_prints_formula, _wording_rule_lines, _wording_part_summary)
from _gch.assessment_content.figures import (  # noqa: E402
    FIGURE_MAX_BYTES, _png_dimensions, _jpeg_dimensions, _SVG_NS, _SVG_ELEMENTS, _SVG_COMMON_ATTRS, _SVG_ATTRS,
    _SVG_COLORS, _SVG_RAW_FORBIDDEN, _TIMES_WIDTHS, _svg_color, _svg_number, _SVG_PATH_TOKEN_RX, _SVG_PATH_COMMANDS,
    _PRE_AUDIT_FIX_PATH_TOKEN_RX, _svg_path_tokens, _parse_svg, _text_width, _SvgPdfEmitter, _SvgTikzEmitter,
    svg_to_tikz_bytes, svg_to_pdf_bytes)
from _gch.assessment_content.tex_document import (  # noqa: E402
    BOTTOM_GRACE_PT, RIGHT_GRACE_PT, SP_PER_PT, PT_PER_IN, PT_PER_CM, _PART_LABEL_TEXT, _mark, expected_marks,
    _STACKED_TITLE_SIZES)
from _gch.assessment_content.toolchain import (  # noqa: E402
    _FONT_NAMED_RX, _FONT_GENERIC_RX, font_problem_from_log, parse_log_warnings, FORMULA_ROW_MIN_CLEARANCE_PT,
    FORMULA_GAP_TAG, _FORMULA_GAP_RX, formula_row_preamble, parse_formula_clearances, formula_clearance_problems,
    parse_position_marks, name_match, scan_rendered_text, validate_layout_marks, overwide_figure_notes,
    unanchored_page_problems, _PDF_ID_RX, _FIXED_PDF_ID, _PDF_ID_LITERAL_RX, _PDF_LITERAL_ESCAPES, _pdf_literal_bytes,
    _PDF_OBJ_HEADER_RX, _PDF_XREF_TYPE_RX, _PDF_STARTXREF_TAIL_RX, _pdf_dictionary_span, _final_xref_id_match,
    _normalize_pdf_id, _KPATHSEA_OVERRIDES, _render_environment, _semantic_command, SEMANTIC_PASSES)

# =====================================================================================================
# THE SEMANTIC-RENDERER SUCCESSOR BLOCK — dormant, additive, and selected only by profile DATA
# =====================================================================================================
# Moved verbatim to scripts/_gch/assessment_content/semantic_renderer.py (re-exported below CLOSED VOCABULARIES).


def anatomy_value(anatomy, key):
    """One anatomy parameter, resolving an absent ADDITIVE key to its v0.1-preserving default."""
    if key in anatomy:
        return anatomy[key]
    if key in ANATOMY_PARAM_DEFAULTS:
        return ANATOMY_PARAM_DEFAULTS[key]
    raise KeyError(key)


def handout_value(style, key):
    """One course-handout style parameter, resolving an absent ADDITIVE key to its default."""
    if key in style:
        return style[key]
    if key in HANDOUT_PARAM_DEFAULTS:
        return HANDOUT_PARAM_DEFAULTS[key]
    raise KeyError(key)


def effective_anatomy(anatomy, response):
    """The anatomy the renderer ACTUALLY obeys: the profile's structure with the RESOLVED plan's
    response decisions substituted in.

    This exists because the profile parameter and the approved plan can legitimately disagree — a
    plan may resolve `declared_only` over a profile that says `per_item` — and every downstream
    consumer (normalization, expected marks, recomposition, package validation) must obey the same
    resolved answer. Passing the untouched profile mapping to any of them is the defect this
    function closes. `response` is a RESOLVED plan response block; absent keys fall back to the
    profile, so callers holding only a profile still get coherent v0.1 behavior."""
    effective = dict(anatomy)
    response = response or {}
    location = response.get("location") or anatomy_value(anatomy, "response_location")
    if location not in RESPONSE_LOCATIONS:
        _refuse("response location %r is not one of %s" % (location, list(RESPONSE_LOCATIONS)))
    effective["response_location"] = location
    policy = response.get("response_space_policy") or anatomy["response_space_policy"]
    if policy not in RESPONSE_SPACE_POLICIES:
        _refuse("response_space_policy %r is not one of %s" % (policy, list(RESPONSE_SPACE_POLICIES)))
    if location == "separate_paper" and policy != "declared_only":
        # not silently rewritten: a plan asking for working space on a handout whose work happens
        # elsewhere is a contradiction the human must see and resolve before approving
        _refuse("response location 'separate_paper' cannot carry response_space_policy %r; work "
                "done on separate paper has no working space to lay out on the page, so the plan "
                "must resolve 'declared_only'" % policy)
    effective["response_space_policy"] = policy
    effective.setdefault("separate_paper_instruction_text",
                         ANATOMY_PARAM_DEFAULTS["separate_paper_instruction_text"])
    return effective

# Moved verbatim to scripts/_gch/assessment_content/semantic_renderer.py (re-exported below CLOSED VOCABULARIES).
# Moved verbatim to scripts/_gch/assessment_content/text_terms.py (re-exported below CLOSED VOCABULARIES).


# =====================================================================================================
# THE CONSTRAINED MATHEMATICS TRANSLATOR — a closed token vocabulary, not a TeX passthrough
# =====================================================================================================
# The author writes plain notation ("xbar = frac(1, n) sum_(i=1)^(n) x_(i)"); the translator emits
# TeX from a CLOSED vocabulary. Unknown tokens refuse by name. Juxtaposed bare letters are bounded
# (a run of more than three single-letter tokens refuses) because contiguous glyphs could spell a
# word straight past the word-boundary lexicons.

# Moved verbatim to scripts/_gch/assessment_content/math_notation.py (re-exported below CLOSED VOCABULARIES).


# =====================================================================================================
# THE TRANSCRIPTION DESCRIBER — the SAME closed notation, read aloud instead of set in type
# =====================================================================================================
# Moved verbatim to scripts/_gch/assessment_content/math_notation.py (re-exported below CLOSED VOCABULARIES).


# =====================================================================================================
# PROFILE PARAMETER GRAMMARS — exact sets, closed domains, no fallbacks in code
# =====================================================================================================
def anatomy_param_errors(params):
    """Everything wrong with one anatomy parameter mapping. Empty list = usable."""
    errs = []
    if not isinstance(params, dict):
        return ["anatomy_params is not a mapping"]
    have, want = set(params), set(ANATOMY_PARAM_KEYS)
    missing = sorted(want - have)
    extra = sorted(have - want - set(ANATOMY_OPTIONAL_PARAM_KEYS))
    if missing or extra:
        errs.append("anatomy_params key set mismatch (missing %s, unknown %s); the grammar is closed"
                    % (missing, extra))
        return errs
    if "response_location" in params and params["response_location"] not in RESPONSE_LOCATIONS:
        errs.append("response_location %r is not one of %s"
                    % (params["response_location"], list(RESPONSE_LOCATIONS)))
    if "separate_paper_instruction_text" in params:
        try:
            student_text(params["separate_paper_instruction_text"],
                         "separate_paper_instruction_text", limit=200)
        except AssessmentDraftError as exc:
            errs.append(str(exc))
    if "directions_paragraph_limit" in params:
        limit = params["directions_paragraph_limit"]
        if isinstance(limit, bool) or not isinstance(limit, int) or not (1 <= limit <= 4):
            errs.append("directions_paragraph_limit %r is outside the closed 1..4 range"
                        % (limit,))
    if "directions_visible_char_limit" in params:
        limit = params["directions_visible_char_limit"]
        if isinstance(limit, bool) or not isinstance(limit, int) or not (1 <= limit <= 2400):
            errs.append("directions_visible_char_limit %r is outside the closed 1..2400 range"
                        % (limit,))
    if "math_vocabulary" in params and params["math_vocabulary"] not in MATH_VOCABULARIES:
        errs.append("math_vocabulary %r is not one of %s"
                    % (params["math_vocabulary"], list(MATH_VOCABULARIES)))
    if "question_paragraph_indent" in params \
            and params["question_paragraph_indent"] not in QUESTION_PARAGRAPH_INDENTS:
        errs.append("question_paragraph_indent %r is not one of %s"
                    % (params["question_paragraph_indent"], list(QUESTION_PARAGRAPH_INDENTS)))
    for key in ("formulas_permitted", "callout_math"):
        if key in params and not isinstance(params[key], bool):
            errs.append("%s must be true or false, not %r" % (key, params[key]))
    if "wording" in params:
        errs += wording_param_errors(params["wording"])
    if params.get("formula_row_padding_pt") is not None:
        pad = params["formula_row_padding_pt"]
        low, high = FORMULA_ROW_PADDING_RANGE_PT
        if isinstance(pad, bool) or not isinstance(pad, (int, float))                 or not (low <= float(pad) <= high):
            errs.append("formula_row_padding_pt %r is outside the closed %.1f..%.1f range (points)"
                        % (pad, low, high))
        elif not params.get("formulas_permitted"):
            errs.append("formula_row_padding_pt pads the formula table, so it needs "
                        "formulas_permitted: true")
    if params["document_family"] not in DOCUMENT_FAMILIES:
        errs.append("document_family %r is not one of %s" % (params["document_family"],
                                                             list(DOCUMENT_FAMILIES)))
    for key in ("name_date_line", "section_headings", "figures_permitted", "code_permitted"):
        if not isinstance(params[key], bool):
            errs.append("%s must be true or false, not %r" % (key, params[key]))
    for key, domain in (("directions_placement", DIRECTIONS_PLACEMENTS),
                        ("part_labels", PART_LABEL_STYLES),
                        ("item_spacing", ITEM_SPACING_LEVELS),
                        ("item_break_policy", ITEM_BREAK_POLICIES),
                        ("response_space_policy", RESPONSE_SPACE_POLICIES),
                        ("default_response_style", RESPONSE_AREA_STYLES)):
        if params[key] not in domain:
            errs.append("%s %r is not one of %s" % (key, params[key], list(domain)))
    height = params["default_response_height_cm"]
    if isinstance(height, bool) or not isinstance(height, (int, float)):
        errs.append("default_response_height_cm %r is not a number" % (height,))
    elif not (1.0 <= float(height) <= 12.0):
        errs.append("default_response_height_cm %r is outside 1.0..12.0" % (height,))
    callouts = params["callouts_permitted"]
    if (not isinstance(callouts, list) or len(set(map(str, callouts))) != len(callouts)
            or any(c not in CALLOUT_KINDS for c in callouts)):
        errs.append("callouts_permitted %r is not a distinct subset of %s"
                    % (callouts, list(CALLOUT_KINDS)))
    return errs


def handout_param_errors(params):
    """Everything wrong with one course-handout style parameter mapping. Empty list = usable."""
    errs = []
    if not isinstance(params, dict):
        return ["handout_params is not a mapping"]
    have, want = set(params), set(HANDOUT_PARAM_KEYS)
    missing = sorted(want - have)
    extra = sorted(have - want - set(HANDOUT_OPTIONAL_PARAM_KEYS))
    if missing or extra:
        errs.append("handout_params key set mismatch (missing %s, unknown %s); the grammar is closed"
                    % (missing, extra))
        return errs
    if "title_layout" in params and params["title_layout"] not in TITLE_LAYOUTS:
        errs.append("title_layout %r is not one of %s"
                    % (params["title_layout"], list(TITLE_LAYOUTS)))
    if "table_overflow" in params and params["table_overflow"] not in TABLE_OVERFLOWS:
        errs.append("table_overflow %r is not one of %s"
                    % (params["table_overflow"], list(TABLE_OVERFLOWS)))
    if params["typeface_request"] not in TYPEFACE_MAP:
        errs.append("typeface_request %r is not a supported closed key %s"
                    % (params["typeface_request"], sorted(TYPEFACE_MAP)))
    size = params["fontsize_pt"]
    if isinstance(size, bool) or not isinstance(size, int) or not (10 <= size <= 12):
        errs.append("fontsize_pt %r is outside the closed 10..12 range" % (size,))
    margin = params["margin_in"]
    if isinstance(margin, bool) or not isinstance(margin, (int, float)) or not (0.75 <= float(margin) <= 1.25):
        errs.append("margin_in %r is outside 0.75..1.25" % (margin,))
    spacing = params["line_spacing"]
    if isinstance(spacing, bool) or not isinstance(spacing, (int, float)) or not (0.9 <= float(spacing) <= 1.5):
        errs.append("line_spacing %r is outside 0.9..1.5" % (spacing,))
    for key, domain in (("title_treatment", TITLE_TREATMENTS), ("name_date_rule", NAME_DATE_RULES),
                        ("question_numbering", QUESTION_NUMBERINGS),
                        ("footer_page_number", FOOTER_PAGE_NUMBERS), ("table_rules", TABLE_RULE_STYLES),
                        ("code_presentation", CODE_PRESENTATIONS),
                        ("callout_presentation", CALLOUT_PRESENTATIONS), ("list_marker", LIST_MARKERS)):
        if params[key] not in domain:
            errs.append("%s %r is not one of %s" % (key, params[key], list(domain)))
    for key in ("monochrome", "overflow_guard"):
        if not isinstance(params[key], bool):
            errs.append("%s must be true or false, not %r" % (key, params[key]))
    if params.get("monochrome") is not True:
        errs.append("monochrome must be true; the course-handout standard is restrained "
                    "black-and-white by recorded decision")
    rule_pt = params["response_rule_spacing_pt"]
    if isinstance(rule_pt, bool) or not isinstance(rule_pt, (int, float)) or not (14.0 <= float(rule_pt) <= 36.0):
        errs.append("response_rule_spacing_pt %r is outside 14.0..36.0" % (rule_pt,))
    for key, limit in (("directions_heading_text", 40), ("draft_note_text", 80)):
        try:
            student_text(params[key], key, limit=limit)
        except AssessmentDraftError as exc:
            errs.append(str(exc))
    return errs


# =====================================================================================================
# THE CLOSED BLOCK GRAMMAR — validate one document against the pinned anatomy
# =====================================================================================================
# Moved verbatim to scripts/_gch/assessment_content/grammars.py (re-exported below CLOSED VOCABULARIES).
# Moved verbatim to scripts/_gch/assessment_content/common.py (re-exported below CLOSED VOCABULARIES).


def _validate_block(block, what, anatomy, semantic=False):
    if not isinstance(block, dict):
        _refuse("%s is not a mapping" % what)
    kind = block.get("kind")
    admitted = BLOCK_KINDS + (_SEMANTIC_BLOCK_KINDS if semantic else ())
    if kind == FORMULA_TABLE_KIND and anatomy_value(anatomy, "formulas_permitted") is True:
        # read only for this one kind, so no other block consults a parameter it never had
        admitted = admitted + (FORMULA_TABLE_KIND,)
    if kind not in admitted:
        # A successor-only kind under a legacy profile is REFUSED BY NAME, never silently
        # dropped: the author must see that the block cannot render where they put it.
        if kind in _SEMANTIC_BLOCK_KINDS:
            _refuse("%s uses the %r block, which exists only under a semantic-renderer PDF "
                    "appearance; the selected appearance has no renderer block, so this content "
                    "cannot be rendered and is refused rather than dropped" % (what, kind))
        _refuse("%s kind %r is not one of %s; the block grammar is closed" % (what, kind, list(admitted)))
    if kind == FORMULA_TABLE_KIND:
        allowed = set(_FORMULA_TABLE_FIELDS)
    else:
        allowed = set(_BLOCK_FIELDS.get(kind) or _SEMANTIC_BLOCK_FIELDS[kind])
    if kind == "figure" and semantic:
        allowed |= _SEMANTIC_FIGURE_FIELDS
    extra = sorted(set(block) - allowed)
    if extra:
        if not semantic and kind == "figure" and set(extra) & _SEMANTIC_FIGURE_FIELDS:
            _refuse("%s carries %s, which exist only under a semantic-renderer PDF appearance; "
                    "the selected appearance has no renderer block, so the accessibility fields "
                    "would be silently ignored and are refused instead"
                    % (what, sorted(set(extra) & _SEMANTIC_FIGURE_FIELDS)))
        _refuse("%s carries unknown field(s) %s; the %s block grammar is closed" % (what, extra, kind))
    if kind == "link":
        _validate_link(block, what)
        return
    if kind == "text":
        has_text, has_runs = "text" in block, "runs" in block
        if has_text == has_runs:
            _refuse("%s must carry exactly one of text or runs" % what)
        if has_text:
            student_text(block["text"], "%s text" % what, limit=1200)
        else:
            _validate_runs(block["runs"], what)
    elif kind == "math":
        translate_math(block.get("notation"), "%s display math" % what)
    elif kind == "table":
        columns = block.get("columns")
        if not isinstance(columns, list) or not (1 <= len(columns) <= 8):
            _refuse("%s needs 1..8 columns" % what)
        for c, col in enumerate(columns, 1):
            student_text(col, "%s column %d" % (what, c), limit=80)
        rows = block.get("rows")
        if not isinstance(rows, list) or not (1 <= len(rows) <= 30):
            _refuse("%s needs 1..30 rows" % what)
        for r, row in enumerate(rows, 1):
            if not isinstance(row, list) or len(row) != len(columns):
                _refuse("%s row %d does not have exactly %d cells" % (what, r, len(columns)))
            for c, cell in enumerate(row, 1):
                label = "%s cell %d,%d" % (what, r, c)
                if isinstance(cell, dict):
                    if set(cell) != {"math"}:
                        _refuse("%s must be text or exactly {math: ...}" % label)
                    translate_math(cell["math"], label)
                else:
                    student_text("" if cell is None else str(cell), label, limit=200, allow_empty=True)
        if block.get("caption") is not None:
            student_text(block["caption"], "%s caption" % what, limit=200)
    elif kind == "code":
        if not anatomy["code_permitted"]:
            _refuse("%s: the selected document structure does not admit code blocks" % what)
        if block.get("language") not in CODE_LANGUAGES:
            _refuse("%s language %r is not one of %s" % (what, block.get("language"), list(CODE_LANGUAGES)))
        lines = block.get("lines")
        if not isinstance(lines, list) or not (1 <= len(lines) <= 60):
            _refuse("%s needs 1..60 code lines" % what)
        for n, line in enumerate(lines, 1):
            label = "%s line %d" % (what, n)
            if not isinstance(line, str):
                _refuse("%s is not text" % label)
            if len(line) > 120:
                _refuse("%s exceeds 120 characters" % label)
            for ch in line:
                if not (32 <= ord(ch) <= 126):
                    _refuse("%s carries a non-printable character" % label)
            if "\\end{verbatim}" in line.replace(" ", ""):
                _refuse("%s attempts to close the verbatim environment" % label)
            for screen in (kfree.forbidden_match, machine_term_match):
                hit = screen(line)
                if hit:
                    _refuse("%s carries forbidden vocabulary (%r)" % (label, hit.group(0)))
    elif kind == "figure":
        if not anatomy["figures_permitted"]:
            _refuse("%s: the selected document structure does not admit figures" % what)
        fmt = block.get("format")
        if fmt not in FIGURE_FORMATS:
            _refuse("%s format %r is not one of %s" % (what, fmt, list(FIGURE_FORMATS)))
        source = block.get("source")
        if not isinstance(source, str) or not source.strip():
            _refuse("%s needs a source path relative to the session input root" % what)
        sha = block.get("sha256")
        if not isinstance(sha, str) or not _SHA256_RX.fullmatch(sha):
            _refuse("%s needs the figure file's 64-hex sha256; figures are hash-bound" % what)
        student_text(block.get("description"), "%s description" % what, limit=300)
        if semantic:
            # Decorative state is EXPLICIT and never inferred from the absence of alt text.
            decorative = block.get("decorative", False)
            if not isinstance(decorative, bool):
                _refuse("%s decorative %r must be true or false; a decorative figure is declared, "
                        "never guessed" % (what, decorative))
            alt = block.get("alt_text")
            if decorative:
                if alt is not None:
                    _refuse("%s is declared decorative but also carries alt_text; a decorative "
                            "figure conveys nothing, so it takes no alternative text" % what)
            else:
                if alt is None:
                    _refuse("%s is informative but carries no alt_text; under a semantic-renderer "
                            "appearance every informative figure states its alternative text, and "
                            "nothing here invents one from the caption" % what)
                # alt text is accessibility-visible and passes the SAME screens as printed text
                alt_value = student_text(alt, "%s alt_text" % what, limit=300)
                # BOTH sides pass through the same normalization: student_text applies the
                # typography map, so comparing its output against the RAW caption let a
                # verbatim duplicate through whenever the caption held a smart quote or dash.
                caption = student_text(block.get("description"), "%s description" % what,
                                       limit=300)
                if alt_value.strip().casefold() == caption.strip().casefold():
                    _refuse("%s alt_text repeats the visible caption verbatim; the caption is "
                            "already read, so identical alternative text adds nothing" % what)
        stimulus_id = block.get("stimulus_id")
        if stimulus_id is not None and (not isinstance(stimulus_id, str) or
                                        not re.fullmatch(r"vs-[0-9]{1,2}", stimulus_id)):
            _refuse("%s stimulus_id %r is not an opaque vs-<number> identifier"
                    % (what, stimulus_id))
        if semantic and block.get("decorative") and stimulus_id is not None:
            _refuse("%s is declared decorative but also carries stimulus_id %r; a decorative "
                    "figure carries no information, so it can never discharge a visual-stimulus "
                    "obligation" % (what, stimulus_id))
        width = block.get("width_fraction", 0.7)
        if isinstance(width, bool) or not isinstance(width, (int, float)) or not (0.3 <= float(width) <= 1.0):
            _refuse("%s width_fraction %r is outside 0.3..1.0" % (what, width))
    elif kind == "response_space":
        if anatomy_value(anatomy, "response_location") == "separate_paper":
            _refuse("%s declares a response space, but this assessment's work is done on separate "
                    "paper; a working area on the page would contradict the printed instruction, "
                    "so the block is refused rather than quietly dropped" % what)
        height = block.get("height_cm")
        if height is not None:
            if isinstance(height, bool) or not isinstance(height, (int, float)) or not (1.0 <= float(height) <= 15.0):
                _refuse("%s height_cm %r is outside 1.0..15.0" % (what, height))
        style = block.get("style", "inherit")
        if style not in ("inherit",) + RESPONSE_AREA_STYLES:
            _refuse("%s style %r is not inherit or one of %s" % (what, style, list(RESPONSE_AREA_STYLES)))
    elif kind == "callout":
        ckind = block.get("callout_kind")
        if ckind not in CALLOUT_KINDS:
            _refuse("%s callout_kind %r is not one of %s" % (what, ckind, list(CALLOUT_KINDS)))
        if ckind not in anatomy["callouts_permitted"]:
            _refuse("%s: the selected document structure does not admit %r callouts" % (what, ckind))
        if block.get("title") is not None:
            student_text(block["title"], "%s title" % what, limit=80)
        body = block.get("body")
        if not isinstance(body, list) or not (1 <= len(body) <= 6):
            _refuse("%s body needs 1..6 text blocks" % what)
        for n, inner in enumerate(body, 1):
            if not isinstance(inner, dict) or inner.get("kind") != "text":
                _refuse("%s body block %d must be a text block; callout nesting is closed" % (what, n))
            if "runs" in inner and anatomy_value(anatomy, "callout_math") is not True:
                # The composer sets a callout body from its plain text only, so before v0.5 a body
                # carrying runs passed here and then failed when the page was set. It is refused
                # here instead, by name. Only a structure whose callout_math is true admits it.
                _refuse("%s is a callout whose body block %d carries runs; formulas are not "
                        "admitted in a callout body under the selected document structure, so the "
                        "callout is refused here rather than failing when the page is set"
                        % (what, n))
            _validate_block(inner, "%s body block %d" % (what, n), anatomy, semantic)
    elif kind == "list":
        entries = block.get("entries")
        if not isinstance(entries, list) or not (1 <= len(entries) <= 12):
            _refuse("%s needs 1..12 entries" % what)
        for n, entry in enumerate(entries, 1):
            student_text(entry, "%s entry %d" % (what, n), limit=300)
    elif kind == FORMULA_TABLE_KIND:
        rows = block.get("rows")
        if not isinstance(rows, list) or not (1 <= len(rows) <= FORMULA_TABLE_MAX_ROWS):
            _refuse("%s needs 1..%d formula rows" % (what, FORMULA_TABLE_MAX_ROWS))
        for r, row in enumerate(rows, 1):
            label = "%s row %d" % (what, r)
            if not isinstance(row, dict) or set(row) not in ({"name", "notation"},
                                                             {"name", "text"}):
                _refuse("%s must be exactly {name, notation} or {name, text}; a formula row "
                        "names one quantity and gives its formula" % label)
            student_text(row["name"], "%s name" % label, limit=60)
            if "notation" in row:
                translate_math(row["notation"], "%s formula" % label)
            else:
                student_text(row["text"], "%s text" % label, limit=80)
        if block.get("caption") is not None:
            student_text(block["caption"], "%s caption" % what, limit=200)


@_within_math_edition(1)
def validate_document(document, anatomy, semantic=False):
    """Validate one nested assessment document against the pinned anatomy. Returns the item count.

    Every formula is translated under the mathematics edition the anatomy selects (the closed core
    unless it names course_notation), and a v0.5 anatomy's wording caps refuse here."""
    if not isinstance(document, dict):
        _refuse("document is not a mapping")
    allowed = {"directions", "sections"} | ({"document_language"} if semantic else set())
    extra = sorted(set(document) - allowed)
    if extra:
        if not semantic and "document_language" in extra:
            _refuse("document carries document_language, which exists only under a "
                    "semantic-renderer PDF appearance; the selected appearance has no renderer "
                    "block, so the declaration would be silently ignored and is refused instead")
        _refuse("document carries unknown field(s) %s; the document grammar is closed" % extra)
    if semantic:
        language = document.get("document_language")
        if language is None:
            _refuse("the document declares no document_language; a semantic-renderer appearance "
                    "writes the language into the PDF catalog, so it is stated, never assumed")
        if language not in SEMANTIC_DOCUMENT_LANGUAGES:
            _refuse("document_language %r is not one of %s"
                    % (language, list(SEMANTIC_DOCUMENT_LANGUAGES)))
    directions = document.get("directions")
    if anatomy["directions_placement"] == "after_title":
        if not isinstance(directions, list) or not directions:
            _refuse("the selected document structure places directions after the title, so "
                    "directions are required")
        # both limits resolve through the pinned anatomy: absent keys fall back to the historical
        # defaults (4 paragraphs, 2,400 normalized visible characters — exactly the prior
        # behavior), and a concise successor profile tightens them explicitly
        paragraph_limit = int(anatomy_value(anatomy, "directions_paragraph_limit"))
        if len(directions) > paragraph_limit:
            _refuse("directions carry %d paragraphs but the selected document structure allows "
                    "at most %d; directions are concise" % (len(directions), paragraph_limit))
        visible_total = 0
        for n, para in enumerate(directions, 1):
            student_text(para, "directions paragraph %d" % n, limit=600)
            visible_total += len(kfree.normalize_visible_text(str(para)).strip())
        visible_limit = int(anatomy_value(anatomy, "directions_visible_char_limit"))
        if visible_total > visible_limit:
            _refuse("directions carry %d normalized visible characters across their paragraphs "
                    "but the selected document structure allows at most %d; directions are "
                    "concise" % (visible_total, visible_limit))
    elif directions:
        _refuse("the selected document structure renders no directions, but directions were supplied")
    sections = document.get("sections")
    if not isinstance(sections, list) or not sections:
        _refuse("document needs a non-empty sections list")
    if len(sections) > 12:
        _refuse("document carries more than 12 sections")
    item_ids, item_count = set(), 0
    for s, section in enumerate(sections, 1):
        slabel = "section %d" % s
        if not isinstance(section, dict):
            _refuse("%s is not a mapping" % slabel)
        extra = sorted(set(section) - {"heading", "items"})
        if extra:
            _refuse("%s carries unknown field(s) %s" % (slabel, extra))
        heading = section.get("heading")
        if heading is not None:
            if not anatomy["section_headings"]:
                _refuse("%s carries a heading, but the selected document structure has none" % slabel)
            student_text(heading, "%s heading" % slabel, limit=120)
        items = section.get("items")
        if not isinstance(items, list) or not items:
            _refuse("%s needs a non-empty items list" % slabel)
        for i, item in enumerate(items, 1):
            ilabel = "%s item %d" % (slabel, i)
            if not isinstance(item, dict):
                _refuse("%s is not a mapping" % ilabel)
            extra = sorted(set(item) - {"id", "intro", "parts"})
            if extra:
                _refuse("%s carries unknown field(s) %s" % (ilabel, extra))
            item_id = item.get("id")
            if not isinstance(item_id, str) or not _ITEM_ID_RX.fullmatch(item_id):
                _refuse("%s id %r is not an opaque item-<number> identifier" % (ilabel, item_id))
            if item_id in item_ids:
                _refuse("%s repeats item id %s" % (ilabel, item_id))
            item_ids.add(item_id)
            intro = item.get("intro")
            if intro is not None:
                if not isinstance(intro, list) or not intro:
                    _refuse("%s intro must be a non-empty block list when present" % ilabel)
                if len(intro) > 12:
                    _refuse("%s intro carries more than 12 blocks" % ilabel)
                for b, block in enumerate(intro, 1):
                    _validate_block(block, "%s intro block %d" % (ilabel, b), anatomy, semantic)
            parts = item.get("parts")
            if parts is not None:
                if not isinstance(parts, list) or not parts:
                    _refuse("%s parts must be a non-empty list when present" % ilabel)
                if len(parts) > 10:
                    _refuse("%s carries more than 10 parts" % ilabel)
                part_ids = set()
                for p, part in enumerate(parts, 1):
                    plabel = "%s part %d" % (ilabel, p)
                    if not isinstance(part, dict):
                        _refuse("%s is not a mapping" % plabel)
                    extra = sorted(set(part) - {"id", "blocks"})
                    if extra:
                        _refuse("%s carries unknown field(s) %s" % (plabel, extra))
                    part_id = part.get("id")
                    if not isinstance(part_id, str) or not _PART_ID_RX.fullmatch(part_id):
                        _refuse("%s id %r is not an opaque part-<number> identifier" % (plabel, part_id))
                    if part_id in part_ids:
                        _refuse("%s repeats part id %s" % (plabel, part_id))
                    part_ids.add(part_id)
                    blocks = part.get("blocks")
                    if not isinstance(blocks, list) or not blocks:
                        _refuse("%s needs a non-empty block list" % plabel)
                    if len(blocks) > 12:
                        _refuse("%s carries more than 12 blocks" % plabel)
                    for b, block in enumerate(blocks, 1):
                        _validate_block(block, "%s block %d" % (plabel, b), anatomy, semantic)
            if intro is None and parts is None:
                _refuse("%s carries neither intro blocks nor parts" % ilabel)
            item_count += 1
    if item_count > 60:
        _refuse("document carries more than 60 items")
    # the v0.5 wording CAPS refuse; its budgets and watch lists only warn (wording_measures).
    # An anatomy without the `wording` parameter measures nothing, so this is empty for it.
    over = wording_cap_problems(document, anatomy)
    if over:
        _refuse("the wording caps refuse this content: %s. The caps are the selected document "
                "structure's; shorten the prose, or split the question" % "; ".join(over))
    return item_count


def normalize_for_render(document, anatomy):
    """Materialize the anatomy's response-space policy: inject a default response block into any item
    (per_item) or part (per_part) that declares none. Injected blocks carry no height so the
    render-time fallback is the only consumer of the anatomy default. Returns a deep-adjusted copy."""
    import copy
    doc = copy.deepcopy(document)
    if anatomy_value(anatomy, "response_location") == "separate_paper":
        # nothing is injected: the work happens elsewhere, so the page carries prompts only. The
        # compiler-owned instruction printed with the directions is the whole response mechanism.
        return doc
    policy = anatomy["response_space_policy"]

    def has_response(blocks):
        return any(isinstance(b, dict) and b.get("kind") == "response_space" for b in blocks or [])

    for section in doc.get("sections") or []:
        for item in section.get("items") or []:
            parts = item.get("parts")
            if policy == "per_part" and parts:
                for part in parts:
                    if not has_response(part.get("blocks")):
                        part["blocks"] = list(part.get("blocks") or []) + [{"kind": "response_space"}]
            elif policy in ("per_item", "per_part"):
                item_blocks = list(item.get("intro") or [])
                part_blocks = [b for part in (parts or []) for b in (part.get("blocks") or [])]
                if not has_response(item_blocks) and not has_response(part_blocks):
                    if parts:
                        # the working area belongs AFTER every prompt it serves. Appending it to
                        # the item's intro would print the space above the lettered parts it is
                        # meant for, which reads as a work area for questions not yet asked.
                        last = parts[-1]
                        last["blocks"] = list(last.get("blocks") or []) + \
                            [{"kind": "response_space"}]
                    else:
                        item["intro"] = item_blocks + [{"kind": "response_space"}]
    return doc


# =====================================================================================================
# THE WORDING MEASURES — budgets that warn, caps that refuse, watch lists that warn (v0.5 and v0.6)
# =====================================================================================================
# Moved verbatim to scripts/_gch/assessment_content/wording_measures.py (re-exported below CLOSED VOCABULARIES).


def wording_measures(document, anatomy):
    """The wording measures of one document under one anatomy, or None when the anatomy carries no
    `wording` parameter. Returns a mapping: `questions` (per question: its setup paragraphs' word
    counts and, per part, its words, sentence lengths and task verbs), `totals`, `budgets`,
    `caps`, `warnings` (strings, document order) and `refusals` (the cap breaches, strings). Under
    the v0.6 keys a part also carries its quoted words and its tasks, and `totals` its quotations;
    without them the mapping is exactly v0.5's."""
    wording = anatomy_value(anatomy, "wording") if isinstance(anatomy, dict) else None
    if wording is None:
        return None
    problems = wording_param_errors(wording)
    if problems:
        _refuse("the selected document structure carries an unusable wording parameter: %s"
                % "; ".join(problems))
    budgets, caps = wording["budgets"], wording["caps"]
    count_tasks = "part_tasks" in budgets
    quote_budget = budgets.get("quote_words")
    task_cap = caps.get("part_tasks")
    verbs = sorted(set(wording["task_verbs"]), key=lambda v: (-len(v), v))
    verb_rx = re.compile(r"(?:^|[;:,]\s+|\band\s+|\bthen\s+)(%s)\b"
                         % "|".join(re.escape(v) for v in verbs), re.I)
    watch = [(phrase, _wording_phrase_rx(phrase)) for phrase in wording["watch_phrases"]]
    glosses = [(entry["gloss"], _wording_phrase_rx(entry["gloss"]),
                list(entry["standard_terms"]),
                [_wording_phrase_rx(term) for term in entry["standard_terms"]])
               for entry in wording.get("watch_glosses") or []]
    arithmetic = [(p, _wording_pattern_rx(p)) for p in wording["arithmetic_patterns"]]
    quiet_where_printed = wording.get("arithmetic_patterns_warn",
                                      ARITHMETIC_PATTERN_SCOPES[0]) == "unless_formula_printed"
    label_of = _PART_LABEL_TEXT.get(anatomy.get("part_labels"), _PART_LABEL_TEXT["alpha_paren"])
    questions, warnings, refusals = [], [], []
    totals = {"questions": 0, "parts": 0, "words": 0, "formulas": 0, "sentences": 0,
              "longest_sentence": 0}
    if quote_budget is not None:
        totals["quotations"] = 0

    def scan(text, place, scope="", arithmetic_quiet=False):
        """Sentence lengths, watch phrases, glosses, arithmetic patterns and quotations of one
        measured text. `scope` is the whole setup or part a gloss's standard terms are sought in."""
        sentences = _wording_sentences(text)
        lengths = [len(s.split()) for s in sentences]
        for length in lengths:
            if length > budgets["sentence_words"]:
                warnings.append("%s has a sentence of %d words; the sentence budget is %d"
                                % (place, length, budgets["sentence_words"]))
        flagged = []
        for phrase, rx in watch:
            found = list(rx.finditer(text))
            if found:
                warnings.append('%s uses the watch phrase "%s"' % (place, phrase))
                flagged += [m.span() for m in found]
        for gloss, rx, written, terms in glosses:
            alone = [m for m in rx.finditer(text)
                     if not any(a <= m.start() and m.end() <= b for a, b in flagged)]
            if alone and not any(term.search(scope) for term in terms):
                warnings.append('%s uses the gloss "%s" without a standard term beside it (%s)'
                                % (place, gloss, ", ".join(written)))
        if not arithmetic_quiet:
            for pattern, rx in arithmetic:
                if any(rx.search(sentence) for sentence in sentences):
                    warnings.append('%s tells the student how to do arithmetic ("%s")'
                                    % (place, pattern))
        if quote_budget is not None:
            for quotation in _wording_quotations(text):
                totals["quotations"] += 1
                words = len(quotation.split())
                if words > quote_budget:
                    warnings.append("%s has a quotation of %d words; the quotation budget is %d"
                                    % (place, words, quote_budget))
        totals["sentences"] += len(lengths)
        totals["longest_sentence"] = max([totals["longest_sentence"]] + lengths)
        return sentences, lengths

    def text_blocks(blocks):
        return [b for b in blocks or [] if isinstance(b, dict) and b.get("kind") == "text"]

    number = 0
    for section in (document or {}).get("sections") or []:
        for item in section.get("items") or []:
            number += 1
            question = {"number": number, "setup_paragraphs": [], "parts": []}
            formula_table = quiet_where_printed and any(
                isinstance(b, dict) and b.get("kind") == "formulas"
                for b in list(item.get("intro") or [])
                + [b for part in item.get("parts") or [] for b in part.get("blocks") or []])
            setup_scope = " ".join(_wording_text(b)[0] for b in text_blocks(item.get("intro")))
            setup_quiet = quiet_where_printed and (
                formula_table or _wording_prints_formula(item.get("intro")))
            setup_total = 0
            paragraph = 0
            for block in text_blocks(item.get("intro")):
                paragraph += 1
                text, formulas = _wording_text(block)
                words = len(text.split())
                place = "Question %d setup paragraph %d" % (number, paragraph)
                question["setup_paragraphs"].append(words)
                setup_total += words
                totals["words"] += words
                totals["formulas"] += formulas
                if words > budgets["setup_paragraph_words"]:
                    warnings.append("%s has %d words; the setup paragraph budget is %d"
                                    % (place, words, budgets["setup_paragraph_words"]))
                scan(text, place, setup_scope, setup_quiet)
            question["setup_words"] = setup_total
            if setup_total > caps["setup_words"]:
                refusals.append("Question %d setup has %d words of prose; the cap is %d"
                                % (number, setup_total, caps["setup_words"]))
            for part_n, part in enumerate(item.get("parts") or [], 1):
                label = label_of(part_n)
                place = "Question %d part (%s)" % (number, label)
                blocks = text_blocks(part.get("blocks"))
                part_scope = " ".join(_wording_text(b)[0] for b in blocks)
                part_quiet = quiet_where_printed and (
                    formula_table or _wording_prints_formula(part.get("blocks")))
                part_words, part_verbs, part_lengths = 0, [], []
                part_tasks, quoted = [], 0
                for block in blocks:
                    text, formulas = _wording_text(block)
                    part_words += len(text.split())
                    totals["formulas"] += formulas
                    sentences, lengths = scan(text, place, part_scope, part_quiet)
                    part_lengths += lengths
                    if quote_budget is not None:
                        quoted += sum(len(q.split()) for q in _wording_quotations(text))
                    if count_tasks:
                        part_tasks += _wording_tasks(text, verb_rx)
                    else:
                        for sentence in sentences:
                            part_verbs += [v.lower() for v in verb_rx.findall(sentence)]
                totals["words"] += part_words
                totals["parts"] += 1
                measured = {"label": label, "words": part_words, "sentences": part_lengths}
                if count_tasks:
                    measured["tasks"] = part_tasks
                else:
                    measured["task_verbs"] = part_verbs
                if quote_budget is not None:
                    measured["quoted_words"] = quoted
                question["parts"].append(measured)
                budgeted = part_words - quoted
                if budgeted > budgets["part_words"]:
                    if quoted:
                        warnings.append("%s has %d words outside its quotations; the part budget "
                                        "is %d" % (place, budgeted, budgets["part_words"]))
                    else:
                        warnings.append("%s has %d words; the part budget is %d"
                                        % (place, part_words, budgets["part_words"]))
                if count_tasks:
                    if len(part_tasks) > budgets["part_tasks"]:
                        warnings.append("%s has %d tasks (%s); the task budget is %d per part"
                                        % (place, len(part_tasks), ", ".join(part_tasks),
                                           budgets["part_tasks"]))
                elif len(part_verbs) > budgets["part_task_verbs"]:
                    warnings.append("%s has %d task verbs (%s); the budget is %d per part"
                                    % (place, len(part_verbs), ", ".join(part_verbs),
                                       budgets["part_task_verbs"]))
                if part_words > caps["part_words"]:
                    refusals.append("%s has %d words of prose; the cap is %d"
                                    % (place, part_words, caps["part_words"]))
                if task_cap is not None and len(part_tasks) > task_cap:
                    refusals.append("%s has %d tasks (%s); the task cap is %d"
                                    % (place, len(part_tasks), ", ".join(part_tasks), task_cap))
            questions.append(question)
            totals["questions"] += 1
    return {"questions": questions, "totals": totals, "budgets": dict(budgets),
            "caps": dict(caps), "warnings": warnings, "refusals": refusals}


def wording_cap_problems(document, anatomy):
    """The wording caps one document breaches under one anatomy: [] when it breaches none, and
    always [] for an anatomy without the `wording` parameter."""
    measures = wording_measures(document, anatomy)
    return [] if measures is None else list(measures["refusals"])


# Moved verbatim to scripts/_gch/assessment_content/wording_measures.py (re-exported below CLOSED VOCABULARIES).


def wording_report_lines(document, anatomy):
    """The plain report lines of the wording measures — the run report's Wording section and what
    source-check prints — or None when the anatomy sets no wording budgets. Deterministic, so the
    package check can recompute them from the frozen source and compare. A v0.5 parameter gives
    exactly v0.5's lines; the v0.6 keys add the plain statements of their rules."""
    measures = wording_measures(document, anatomy)
    if measures is None:
        return None
    wording = anatomy_value(anatomy, "wording")
    b, c, t = measures["budgets"], measures["caps"], measures["totals"]
    if "part_tasks" not in b and "quote_words" not in b and "part_tasks" not in c:
        lines = [
            "- budgets, which warn: setup paragraphs %d words, parts %d words, sentences %d words, "
            "%d task verbs per part" % (b["setup_paragraph_words"], b["part_words"],
                                        b["sentence_words"], b["part_task_verbs"]),
            "- caps, which refuse: a setup over %d words, a part over %d words"
            % (c["setup_words"], c["part_words"]),
        ]
    else:
        quoted = "quote_words" in b
        lines = [
            "- budgets, which warn: setup paragraphs %d words, parts %d words%s, %ssentences %d "
            "words, %s"
            % (b["setup_paragraph_words"], b["part_words"],
               " not counting quotations" if quoted else "",
               "each quotation %d words, " % b["quote_words"] if quoted else "",
               b["sentence_words"],
               "%d tasks per part" % b["part_tasks"] if "part_tasks" in b
               else "%d task verbs per part" % b["part_task_verbs"]),
            "- caps, which refuse: a setup over %d words, a part over %d words%s%s"
            % (c["setup_words"], c["part_words"], " counting its quotations" if quoted else "",
               ", a part with more than %d tasks" % c["part_tasks"] if "part_tasks" in c else ""),
        ]
    lines += _wording_rule_lines(wording)
    measured = ("- measured: %d question(s), %d part(s), %d word(s) of prose with each formula "
                "counted as one word (%d formula(s)), %d sentence(s), the longest %d word(s)"
                % (t["questions"], t["parts"], t["words"], t["formulas"], t["sentences"],
                   t["longest_sentence"]))
    if "quotations" in t:
        measured += ", %d quotation(s)" % t["quotations"]
    lines.append(measured)
    for question in measures["questions"]:
        line = "- Question %d: setup %d word(s) in %d paragraph(s)" % (
            question["number"], question["setup_words"], len(question["setup_paragraphs"]))
        if question["parts"]:
            if "tasks" in question["parts"][0] or "quoted_words" in question["parts"][0]:
                line += "; parts %s" % "; ".join(_wording_part_summary(p) for p in question["parts"])
            else:
                line += "; parts %s" % ", ".join("(%s) %d" % (p["label"], p["words"])
                                                 for p in question["parts"])
        lines.append(line)
    if measures["warnings"]:
        lines.append("- warnings: %d, for review; a warning never blocks the draft or changes "
                     "the page" % len(measures["warnings"]))
        lines.extend("- warning: %s" % w for w in measures["warnings"])
    else:
        lines.append("- warnings: none")
    for refusal in measures["refusals"]:
        lines.append("- over a cap: %s" % refusal)
    return lines


# Moved verbatim to scripts/_gch/assessment_content/wording_measures.py (re-exported below CLOSED VOCABULARIES).


# =====================================================================================================
# HASH-BOUND LOCAL FIGURE ASSETS — png / jpeg / svg, owned by the session input root
# =====================================================================================================
# Moved verbatim to scripts/_gch/assessment_content/figures.py (re-exported below CLOSED VOCABULARIES).


def validate_figure_asset(path, fmt, expected_sha, what):
    """Validate one hash-bound local figure file. Returns its bytes (svg: decoded is separate)."""
    if fmt not in FIGURE_FORMATS:
        _refuse("%s declares format %r, which is not an admitted figure format %s. A "
                "caller-supplied PDF is deliberately NOT admitted: this kernel has no PDF parser, "
                "so it cannot establish that an arbitrary PDF is a static picture. Supply the "
                "figure as PNG, JPEG, or SVG." % (what, fmt, list(FIGURE_FORMATS)))
    data = Path(path).read_bytes()
    if len(data) > FIGURE_MAX_BYTES[fmt]:
        _refuse("%s exceeds the %d-byte bound for %s figures" % (what, FIGURE_MAX_BYTES[fmt], fmt))
    actual = hashlib.sha256(data).hexdigest()
    if actual != expected_sha:
        _refuse("%s bytes do not match the declared sha256; figures are hash-bound and a drifted "
                "asset is refused, never re-hashed into agreement" % what)
    if fmt == "png":
        width, height = _png_dimensions(data, what)
        if not (40 <= width <= 6000 and 40 <= height <= 6000):
            _refuse("%s dimensions %dx%d are outside 40..6000 pixels" % (what, width, height))
    elif fmt == "jpeg":
        width, height = _jpeg_dimensions(data, what)
        if not (40 <= width <= 6000 and 40 <= height <= 6000):
            _refuse("%s dimensions %dx%d are outside 40..6000 pixels" % (what, width, height))
    elif fmt == "svg":
        _parse_svg(data, what)  # validation only; conversion happens at staging
    return data


# Moved verbatim to scripts/_gch/assessment_content/figures.py (re-exported below CLOSED VOCABULARIES).
# Moved verbatim to scripts/_gch/assessment_content/errors.py (re-exported below CLOSED VOCABULARIES).


# =====================================================================================================
# THE COMPOSED DOCUMENT — XeLaTeX/Times course-handout standard, position-marked, closed environments
# =====================================================================================================
# Moved verbatim to scripts/_gch/assessment_content/tex_document.py (re-exported below CLOSED VOCABULARIES).


def _run_neighbours(runs, index):
    """What stands beside text run `index` of a run list on the page, for pairing its straight double quotes
    (tex_text): the neighbouring text run's edge character, "x" (a mark that is not whitespace) for a formula, ""
    for the edge of the list (CURR-HARNESS-V1-FINAL-POLISH-001)."""
    def edge(i, last):
        if not 0 <= i < len(runs):
            return ""
        ((key, value),) = runs[i].items()
        if key != "text":
            return "x"
        value = str(value or "")
        return value[-1:] if last else value[:1]
    return {"preceded_by": edge(index - 1, True), "followed_by": edge(index + 1, False)}


class _Composer:
    """Emit the TeX body for one validated, normalized document under one anatomy + handout style."""

    # The compiler-generated label a detached working area carries. Deliberately generic: this
    # kernel serves every assessment family and hard-codes no subject wording.
    WORK_SPACE_LABEL = "Work space for Question %s"

    def __init__(self, anatomy, style, semantic=False, math_alt=None):
        self.anatomy = anatomy
        self.style = style
        # ONE emission path serves both renderers. In legacy mode every tagging helper below
        # returns the empty string, so the composed bytes are identical to the v0.1/v0.2 output
        # by construction rather than by a parallel implementation that has to be kept in step.
        self.semantic = bool(semantic)
        # The ordered (notation, transcription) queue for a contract that owes per-formula
        # alternatives, or None for every renderer that does not. None makes every call to
        # `math_alt_prefix` return the empty string, so the legacy and 0.1.0 bytes are unchanged.
        self.math_alt = None if math_alt is None else list(math_alt)
        self.math_alternatives = []
        self.lines = []
        self.item_n = 0
        self.part_label = None
        self.counters = {}
        self.figures = []  # (generated_name, source_path, fmt, data_bytes)

    # --- tagging helpers: no-ops on the legacy path -------------------------------------------
    def tag_begin(self, tag, **attributes):
        """Open one explicit structure element. Semantics come from the STRUCTURED SOURCE —
        which block this is — never from where the block landed on the page."""
        if not self.semantic:
            return ""
        pairs = ["tag=%s" % tag]
        for key, value in sorted(attributes.items()):
            if value is None:
                continue
            pairs.append("%s={%s}" % (key, value))
        return r"\tagstructbegin{%s}" % ",".join(pairs)

    def tag_end(self):
        return r"\tagstructend" if self.semantic else ""

    def math_alt_prefix(self, notation, what):
        """The per-formula alternative-text assignment that precedes ONE math emission.

        Emitted IMMEDIATELY before its own `$...$` or `\\[...\\]` and nowhere else. The engine's
        math machinery reads the template at the moment it opens the Formula element, so the
        alternative lands on the real Formula the toolchain itself creates — this adds no second
        wrapper, alters no printed mathematics, and leaves MathML untouched.

        The description is POPPED from the source traversal's queue rather than recomputed here,
        and the notation is checked as it is popped. The two walks therefore cannot drift: a
        composer that reached a different expression, or reached one the traversal never listed,
        refuses instead of silently attaching the previous formula's words — which is exactly the
        bleed the toolchain exhibits when a template is left unset."""
        if self.math_alt is None:
            return ""
        if not self.math_alt:
            _refuse("the composer reached a %s that the source traversal did not list; the "
                    "formula alternatives and the emitted mathematics must be the same sequence"
                    % what)
        notation_seen, described = self.math_alt.pop(0)
        if notation_seen != notation:
            _refuse("the composer reached %s %r where the source traversal expected %r; the "
                    "formula alternatives and the emitted mathematics must be the same sequence"
                    % (what, notation, notation_seen))
        self.math_alternatives.append(described)
        return r"\APmathalt{%s}" % described

    def artifact_begin(self):
        """Open an artifact span: layout-only ink that must not reach the reading order."""
        return r"\tagmcbegin{artifact}" if self.semantic else ""

    def artifact_end(self):
        return r"\tagmcend" if self.semantic else ""

    def work_space_label(self):
        """Name the question (and part, when inside one) this working area belongs to."""
        where = str(self.item_n)
        if self.part_label:
            where = "%s (%s)" % (where, self.part_label)
        return self.WORK_SPACE_LABEL % where

    UNIT_BOX_OPEN = r"\par\noindent\begin{minipage}[t]{\linewidth}\setlength{\parskip}{0.45em}"
    # `formulas` (v0.5) is a table and is a display like one; no older document can carry it
    DISPLAY_KINDS = ("table", "figure", "list", "callout", "code", "formulas")
    # Under question_paragraph_indent `all` (v0.5), every LATER text paragraph of a text-first stem
    # opens at the first paragraph's left edge: the 2.6em the question number occupies.
    LATER_PARAGRAPH_INDENT = r"\noindent\hangindent2.6em\hangafter0 "

    @classmethod
    def glue_first_part(cls, intro, parts):
        """Whether keep_parts_together glues an item's first part to its stem: only when the stem
        is bare prose. A stem with a display keeps its display and lets the parts break away."""
        return bool(parts) and not any(b.get("kind") in cls.DISPLAY_KINDS for b in intro or [])

    @classmethod
    def unit_opens(cls, blocks):
        """The block indices at which keep_parts_together opens a unit box in one block list:
        the first block, and every later text block that follows a text block, except one that
        a working area follows (the closing prompt of a partless item stays with its stem and
        its working area). A paragraph that follows a display (table, figure, list, callout,
        code, or displayed formula) never opens a unit, so a display keeps both the paragraph
        that introduces it and the paragraph that asks about it: pages break only between two
        consecutive paragraphs. (Corrective V01-002: the earlier rule let a paragraph after a
        table open a unit, so a table could end a page with its questions overleaf.) ONE
        definition, shared by the composer and break_units, so the boxes on the page and the
        units the check expects can never disagree."""
        opens = set()
        for index, block in enumerate(blocks):
            if index == 0:
                opens.add(index)
            elif (block.get("kind") == "text" and blocks[index - 1].get("kind") == "text"
                  and not (index + 1 < len(blocks)
                           and blocks[index + 1].get("kind") == "response_space")):
                opens.add(index)
        return opens
    UNIT_BOX_CLOSE = r"\end{minipage}\par"

    def emit_blocks(self, blocks, inline_prefix="", unit_boxes=False, box_opens=None,
                    later_text_prefix=""):
        """Emit one block list, binding each working area to its prompt.

        A response area that DIRECTLY follows a text prompt is emitted unlabelled and bound to it,
        which reproduces the reference's bare working space. Any other response area — one the
        anatomy policy injected at the end of an item, or one separated from its prompt by a table,
        figure, list, or callout — is emitted with the compiler-generated label, so it can never
        arrive on a page as unexplained emptiness.

        With unit_boxes (the keep_parts_together policy) the list is set as a run of unbreakable
        boxes: a box opens at the first block and again at every later paragraph except a closing
        prompt that a working area follows (unit_opens), so a display stays with the paragraph
        that introduces it, a closing question stays with its stem and its working area, and a
        page may break only between boxes. The box order is the same as break_units() derives
        from the document. box_opens,
        when given, is the (first, later) pair of opening lines to use instead of the full-width
        default; the caller uses it to set a display-first stem in the hanging indent beside its
        question number. later_text_prefix, when given (v0.5's question_paragraph_indent `all`),
        opens every text block after the first; empty, the default, emits exactly what it always
        did."""
        first_open, later_open = box_opens or (self.UNIT_BOX_OPEN, self.UNIT_BOX_OPEN)
        opens = self.unit_opens(blocks) if unit_boxes else set()
        open_box = False
        for index, block in enumerate(blocks):
            prefix = inline_prefix if index == 0 else ""
            if index and later_text_prefix and block.get("kind") == "text":
                prefix = later_text_prefix
            if index in opens:
                if open_box:
                    self.lines.append(self.UNIT_BOX_CLOSE)
                self.lines.append(first_open if index == 0 else later_open)
                open_box = True
            if block.get("kind") == "response_space":
                previous = blocks[index - 1] if index else None
                bound = bool(previous) and previous.get("kind") == "text"
                self.block_tex(block, prefix, labelled=not bound)
            else:
                self.block_tex(block, prefix)
        if open_box:
            self.lines.append(self.UNIT_BOX_CLOSE)

    def block_tex(self, block, inline_prefix="", labelled=False):
        kind = block["kind"]
        if kind == "text":
            if "text" in block:
                body = tex_text(student_text(block["text"], "text block", limit=1200))
            else:
                pieces = []
                for index, run in enumerate(block["runs"]):
                    ((key, value),) = run.items()
                    if key == "text":
                        pieces.append(tex_text(student_text(value, "run", limit=400,
                                                            allow_empty=True, keep_edges=True),
                                               **_run_neighbours(block["runs"], index)))
                    else:
                        pieces.append(self.math_alt_prefix(value, "run")
                                      + "$%s$" % translate_math(value, "run"))
                body = "".join(pieces)
            self.lines.append(inline_prefix + body + r"\par")
        elif kind == "math":
            self.lines.append(self.math_alt_prefix(block["notation"], "display math")
                              + r"\[ %s \]" % translate_math(block["notation"], "display math"))
        elif kind == "table":
            self._table(block)
        elif kind == "code":
            self._code(block)
        elif kind == "figure":
            self._figure(block)
        elif kind == "response_space":
            self._response(block, labelled=labelled)
        elif kind == "callout":
            self._callout(block)
        elif kind == "link":
            self._link(block)
        elif kind == FORMULA_TABLE_KIND:
            self._formulas(block)
        elif kind == "list":
            marker = r"\textbullet" if self.style["list_marker"] == "bullet" else "--"
            self.lines.append(r"\begin{itemize}[label=%s,leftmargin=2.2em,itemsep=0.2em,topsep=0.3em]"
                              % marker)
            for entry in block["entries"]:
                self.lines.append(r"\item %s" % tex_text(student_text(entry, "list entry", limit=300)))
            self.lines.append(r"\end{itemize}")

    def _pair(self, code):
        n = self.counters.get(code, 0) + 1
        self.counters[code] = n
        return "i%d%s%d-a" % (self.item_n, code, n), "i%d%s%d-b" % (self.item_n, code, n)

    def _table_column_widths(self, block):
        """Under table_overflow wrap_columns, the paragraph-column widths (TeX points) a table
        that would overrun the text width is set to, one per column, with None for a column that
        keeps its natural width; or None for the whole table when it fits (or when the policy is
        the historical `none`), in which case the table composes exactly as it always has.
        Math cells are estimated from the characters of their own notation."""
        if handout_value(self.style, "table_overflow") != "wrap_columns":
            return None
        size = self.style["fontsize_pt"]
        natural = []
        for index, column in enumerate(block["columns"]):
            texts = [student_text(column, "column", limit=80)]
            for row in block["rows"]:
                cell = row[index]
                if isinstance(cell, dict):
                    texts.append(re.sub(r"[\\{}^_]", "", str(cell["math"])))
                else:
                    texts.append(student_text("" if cell is None else str(cell), "cell",
                                              limit=200, allow_empty=True))
            natural.append(max(estimate_text_width_pt(t, size) for t in texts))
        available = text_width_pt(self.style) - 2.0 * _TABCOLSEP_PT * len(natural)
        widths = wrapped_column_widths_pt(natural, available)
        if widths is None:
            return None
        return [None if keeps_natural_width(w, n) else w for w, n in zip(widths, natural)]

    def _table(self, block):
        mark_a, mark_b = self._pair("t")
        columns = block["columns"]
        wrap = self._table_column_widths(block)
        if wrap is None:
            spec = "l" * len(columns)
            row_end = r" \\"
            cell_lead = [""] * len(columns)
        else:
            # a wrapped column is a paragraph column set ragged right; the row terminator is the
            # one name that still means "end of row" after \raggedright rebinds \\ inside a cell
            spec = "".join("l" if w is None else "p{%.2fpt}" % w for w in wrap)
            row_end = r" \tabularnewline"
            cell_lead = ["" if w is None else r"\raggedright " for w in wrap]
        self.lines.append(r"\par\begin{center}%s\begin{tabular}{%s}" % (_mark(mark_a), spec))
        self.lines.append(r"\toprule")
        self.lines.append(" & ".join(lead + tex_text(student_text(c, "column", limit=80))
                                     for lead, c in zip(cell_lead, columns)) + row_end)
        self.lines.append(r"\midrule")
        for row in block["rows"]:
            cells = []
            for lead, cell in zip(cell_lead, row):
                if isinstance(cell, dict):
                    cells.append(lead + self.math_alt_prefix(cell["math"], "table cell")
                                 + "$%s$" % translate_math(cell["math"], "table cell"))
                else:
                    cells.append(lead + tex_text(student_text("" if cell is None else str(cell),
                                                              "cell", limit=200, allow_empty=True)))
            self.lines.append(" & ".join(cells) + row_end)
        self.lines.append(r"\bottomrule")
        self.lines.append(r"\end{tabular}%s" % _mark(mark_b))
        if block.get("caption"):
            self.lines.append(r"\par\vspace{2pt}{\small\itshape %s}"
                              % tex_text(student_text(block["caption"], "caption", limit=200)))
        self.lines.append(r"\end{center}")

    def _formulas_column_widths(self, block):
        """The formula table's two column widths under wrap_columns, as for any table (see
        _table_column_widths): None when it fits or when the policy is `none`. A formula is
        estimated from the characters of its own notation, which overstates a stacked fraction,
        so the estimate errs toward wrapping; the rendered right edge is checked either way."""
        if handout_value(self.style, "table_overflow") != "wrap_columns":
            return None
        size = self.style["fontsize_pt"]
        names = [FORMULA_TABLE_COLUMNS[0]] + [row["name"] for row in block["rows"]]
        formulas = [FORMULA_TABLE_COLUMNS[1]] + [
            re.sub(r"[\\{}^_]", "", str(row["notation"])) if "notation" in row else row["text"]
            for row in block["rows"]]
        natural = [max(estimate_text_width_pt(t, size) for t in names),
                   max(estimate_text_width_pt(t, size) for t in formulas)]
        available = text_width_pt(self.style) - 2.0 * _TABCOLSEP_PT * len(natural)
        widths = wrapped_column_widths_pt(natural, available)
        if widths is None:
            return None
        return [None if keeps_natural_width(w, n) else w for w, n in zip(widths, natural)]

    def _formulas(self, block):
        """One formula table (v0.5): the compiler's two headings, then one row per quantity, its
        name beside its formula. A formula is set in display style, so a fraction prints at full
        size, with the rows opened up so stacked fractions do not touch. Its marks, page rule and
        width rule are a table's; its formulas carry their spoken alternatives in reading order."""
        mark_a, mark_b = self._pair("t")
        wrap = self._formulas_column_widths(block)
        if wrap is None:
            spec, row_end, cell_lead = "ll", r" \\", ["", ""]
        else:
            spec = "".join("l" if w is None else "p{%.2fpt}" % w for w in wrap)
            row_end = r" \tabularnewline"
            cell_lead = ["" if w is None else r"\raggedright " for w in wrap]
        # v0.7: each formula is boxed, padded and measured (formula_row_preamble); absent, the
        # table composes byte for byte as before
        padded = anatomy_value(self.anatomy, "formula_row_padding_pt") is not None
        self.lines.append(r"\par\begin{center}\renewcommand{\arraystretch}{1.6}%s%s"
                          r"\begin{tabular}{%s}"
                          % (r"\APfstart{%s}" % mark_a if padded else "", _mark(mark_a), spec))
        self.lines.append(r"\toprule")
        self.lines.append(" & ".join(lead + tex_text(heading) for lead, heading
                                     in zip(cell_lead, FORMULA_TABLE_COLUMNS)) + row_end)
        self.lines.append(r"\midrule")
        for row in block["rows"]:
            name = tex_text(student_text(row["name"], "formula table name", limit=60))
            if "notation" in row:
                formula = (self.math_alt_prefix(row["notation"], "formula table row")
                           + r"$\displaystyle %s$" % translate_math(row["notation"],
                                                                    "formula table row"))
            else:
                formula = tex_text(student_text(row["text"], "formula table text", limit=80))
            if padded:
                formula = (r"\APfcell{%s}" % formula if "notation" in row
                           else r"\APftext " + formula)
            self.lines.append(cell_lead[0] + name + " & " + cell_lead[1] + formula + row_end)
        self.lines.append(r"\bottomrule")
        self.lines.append(r"\end{tabular}%s" % _mark(mark_b))
        if block.get("caption"):
            self.lines.append(r"\par\vspace{2pt}{\small\itshape %s}"
                              % tex_text(student_text(block["caption"], "caption", limit=200)))
        self.lines.append(r"\end{center}")

    def _runs_tex(self, runs, what):
        """One run list as TeX, each formula preceded by its alternative where one is owed."""
        pieces = []
        for index, run in enumerate(runs):
            ((key, value),) = run.items()
            if key == "text":
                pieces.append(tex_text(student_text(value, what, limit=400, allow_empty=True,
                                                    keep_edges=True), **_run_neighbours(runs, index)))
            else:
                pieces.append(self.math_alt_prefix(value, what)
                              + "$%s$" % translate_math(value, what))
        return "".join(pieces)

    def _code(self, block):
        mark_a, mark_b = self._pair("c")
        self.lines.append(r"\par\noindent\hspace*{2.6em}%s\begin{minipage}[t]{0.85\linewidth}"
                          % _mark(mark_a))
        self.lines.append(r"\begin{verbatim}")
        self.lines.extend(block["lines"])
        self.lines.append(r"\end{verbatim}")
        self.lines.append(r"\end{minipage}%s\par" % _mark(mark_b))

    def _figure(self, block):
        mark_a, mark_b = self._pair("f")
        n = len(self.figures) + 1
        fmt = block["format"]
        decorative = bool(self.semantic and block.get("decorative"))
        # svg stages as the PDF THIS kernel generated from it; no caller PDF is ever staged.
        # Under the semantic renderer a vector figure stages instead as the kernel-generated
        # TikZ fragment, so its text is set by the same engine and its font is embedded.
        if fmt == "svg" and self.semantic:
            extension = "tex"
        else:
            extension = {"png": "png", "jpeg": "jpg", "svg": "pdf"}[fmt]
        name = "figures/fig-%03d.%s" % (n, extension)
        self.figures.append({"name": name, "source": block["source"], "format": fmt,
                             "sha256": block["sha256"]})
        width = float(block.get("width_fraction", 0.7))
        # image and its student-facing description ride in ONE unbreakable box, so a page break
        # can never separate them — the mark pair proves it from the rendered bytes
        self.lines.append(r"\par\begin{center}\begin{minipage}{%.2f\linewidth}\centering %s"
                          % (width, _mark(mark_a)))
        if extension == "tex":
            # the drawing is ONE figure: its ink is artifact, and the meaning is carried by the
            # source-provided alternative text (or by nothing at all, when it is decorative)
            if decorative:
                self.lines.append(self.artifact_begin() + r"\input{%s}" % name
                                  + self.artifact_end())
            else:
                self.lines.append(self.tag_begin("Figure",
                                                 alt=self._alt_text(block, structure_key=True)))
                self.lines.append(self.artifact_begin() + r"\input{%s}" % name
                                  + self.artifact_end())
                self.lines.append(self.tag_end())
        elif decorative:
            # `artifact` is latex-lab's own graphic key: the image is drawn and contributes no
            # structure element at all, which is exactly what a decorative rule should do
            self.lines.append(r"\includegraphics[width=\linewidth,artifact]{%s}" % name)
        elif self.semantic:
            self.lines.append(r"\includegraphics[width=\linewidth,alt={%s}]{%s}"
                              % (self._alt_text(block), name))
        else:
            self.lines.append(r"\includegraphics[width=\linewidth]{%s}" % name)
        caption = tex_text(student_text(block["description"], "description", limit=300))
        self.lines.append(r"\par\vspace{2pt}{\small\itshape %s%s%s}~%s"
                          % (self.tag_begin("Caption"), caption, self.tag_end(), _mark(mark_b)))
        self.lines.append(r"\end{minipage}\end{center}")

    def _alt_text(self, block, structure_key=False):
        """The figure's alternative text, from the SOURCE and nowhere else. Never derived from
        the caption, the file name, or anything on the page.

        The two figure paths hand the text to different machinery. \\includegraphics's alt key
        PURIFIES it (\\pdf_purify), which reads '\\$' as a dollar sign and would treat a raw '$'
        as a switch into mathematics, so it keeps tex_text. A drawn figure's \\tagstructbegin alt
        key only DETOKENIZES it, so there a currency '$' is passed raw (tex_alt_text); with no '$'
        in the text both paths compose exactly as before (CURR-HARNESS-V1-AUDIT-FIX-001). Neither
        value is typeset, so neither pairs a straight double quote (CURR-HARNESS-V1-FINAL-POLISH-001)."""
        text = student_text(block.get("alt_text"), "figure alt_text", limit=300)
        return tex_alt_text(text) if structure_key else tex_text(text, pair_quotes=False)

    def _link(self, block):
        text, url = _validate_link(block, "link block")
        # \href writes both the visible text and the URI annotation; hyperref is loaded with a
        # borderless, uncoloured setup under the successor so the monochrome handout is unchanged
        self.lines.append(r"\href{%s}{%s}" % (url.replace("%", r"\%").replace("#", r"\#"),
                                              tex_text(text)))

    def _response(self, block, labelled=False):
        mark_a, mark_b = self._pair("r")
        style = block.get("style", "inherit")
        if style == "inherit":
            style = self.anatomy["default_response_style"]
        height = block.get("height_cm")
        if height is None:
            height = self.anatomy["default_response_height_cm"]
        height = float(height)
        # A working area is bound to the prompt it belongs to in one of two ways, and never in
        # neither. When it directly follows its prompt sentence it rides in the same unbreakable
        # unit and needs no label — that is exactly the reference's bare-space look. When anything
        # else sits between (a table, a figure, a list, or the policy injected it at the end of an
        # item), the compiler emits a short student-visible label naming the question the space
        # belongs to, so a working area can never reach a page as unexplained emptiness.
        if labelled:
            self.lines.append(r"\par\noindent%s\begin{minipage}[t][%.2fcm][b]{\linewidth}"
                              % (_mark(mark_a), height + 0.55))
            self.lines.append(r"{\footnotesize\itshape %s}\par\nobreak\vspace{2pt}"
                              % tex_text(self.work_space_label()))
        else:
            self.lines.append(r"\par\nopagebreak\noindent%s"
                              r"\begin{minipage}[t][%.2fcm][b]{\linewidth}"
                              % (_mark(mark_a), height))
        if style == "ruled_lines":
            spacing_pt = float(self.style["response_rule_spacing_pt"])
            count = max(2, int(height * PT_PER_CM / spacing_pt))
            # writing rules are layout-only ink: a reader must never meet them as content.
            # The markers are only APPENDED when they are non-empty, so the legacy line list is
            # unchanged rather than gaining blank entries that would alter the composed bytes.
            if self.semantic:
                self.lines.append(self.artifact_begin())
            for _ in range(count):
                self.lines.append(r"\vfill\noindent\rule{\linewidth}{0.3pt}")
            if self.semantic:
                self.lines.append(self.artifact_end())
            self.lines.append(r"\vspace{1pt}~%s" % _mark(mark_b))
        elif style == "open_box":
            self.lines.append(self.artifact_begin()
                              + r"\vfill\noindent\framebox[\linewidth][c]{\rule{0pt}{%.2fcm}}"
                              % max(height - 0.4, 0.6) + self.artifact_end()
                              + r"~%s" % _mark(mark_b))
        else:  # blank_space
            self.lines.append(r"\vfill~%s" % _mark(mark_b))
        self.lines.append(r"\end{minipage}\par")

    def _callout(self, block):
        mark_a, mark_b = self._pair("k")
        inner = []
        if block.get("title"):
            inner.append(r"{\bfseries %s}\par\vspace{2pt}"
                         % tex_text(student_text(block["title"], "callout title", limit=80)))
        callout_math = anatomy_value(self.anatomy, "callout_math") is True
        for body_block in block["body"]:
            if callout_math and "runs" in body_block:
                # v0.5: formula runs in a callout body render, with their alternatives, in order
                inner.append(self._runs_tex(body_block["runs"], "callout run") + r"\par")
                continue
            inner.append(tex_text(student_text(body_block["text"], "callout body", limit=1200))
                         + r"\par")
        self.lines.append(r"\par\noindent%s\framebox[\linewidth][l]{\begin{minipage}{0.94\linewidth}"
                          % _mark(mark_a))
        self.lines.append(r"\vspace{4pt}")
        self.lines.extend(inner)
        self.lines.append(r"\vspace{2pt}~%s\end{minipage}}\par" % _mark(mark_b))


def compose_title_lines(course, assessment_title, style):
    """The centered title block, as ordered lines, decided by the style record's title_layout.

    `single_line` is the v0.1 form and is what an absent title_layout resolves to, so a historical
    draft recomposes byte-for-byte. `stacked_with_term` is the v0.2 form: course label, assessment
    title, then the term the plan already carried but the page never showed. Built generically from
    the plan's own fields — no course, label, or term is ever special-cased."""
    course = course or {}
    label = str(course.get("label") or "").strip()
    term = str(course.get("term") or "").strip()
    title = str(assessment_title or "").strip()
    layout = handout_value(style, "title_layout")
    if layout == "stacked_with_term":
        return [line for line in (label, title, term) if line]
    if layout == "compact_inline":
        # the assessment title leads; the course label and term follow as ONE line that the
        # header sets at the title's right when the two share a line, and below it otherwise
        course_line = ", ".join(line for line in (label, term) if line)
        return [line for line in (title, course_line) if line]
    return [("%s %s" % (label, title)).strip()]


@_within_math_edition(2)
def build_document_tex(title_lines, document, anatomy, style, semantic=None, *,
                       document_title=None, plan_digest=None):
    """Compose the complete source. Returns (tex_string, figure_inventory).

    `title_lines` is the ordered centered title block from compose_title_lines; a bare string is
    accepted as a one-line block so older callers keep working.

    `semantic` is the VALIDATED semantic_renderer block, or None. None composes the historical
    XeLaTeX document byte-for-byte — every caller that predates the successor keeps passing four
    arguments and keeps getting exactly the bytes it always got. A block present composes the
    LuaLaTeX tagged document instead, and then `document_title` and `plan_digest` are required:
    the title reaches the PDF metadata and the digest seeds the engine's random stream so the
    structure-tree namespace is a deterministic function of the approved plan."""
    # The renderer block is validated FIRST, before any style or anatomy value is read. An
    # unusable successor block must refuse as an unusable successor block, not surface later as
    # an unrelated lookup failure on some other field.
    if semantic is not None:
        problems = semantic_renderer_errors(semantic)
        if problems:
            _refuse("the selected PDF appearance carries an unusable semantic renderer: %s"
                    % "; ".join(problems))
    # The math-alternative obligation comes from the VALIDATED renderer block and from nowhere
    # else. It is read after validation, so an unusable block has already refused above and can
    # never reach this question with a half-checked answer.
    math_alt = document_math_alternatives(document) \
        if semantic is not None and semantic_math_alt(semantic) else None
    composer = _Composer(anatomy, style, semantic=semantic is not None, math_alt=math_alt)
    out = composer.lines
    typeface = TYPEFACE_MAP[style["typeface_request"]]
    spacing_cm = ITEM_SPACING_CM[anatomy["item_spacing"]]
    part_label = {"alpha_paren": r"(\alph*)", "roman_paren": r"(\roman*)",
                  "arabic_paren": r"(\arabic*)"}[anatomy["part_labels"]]
    if semantic is not None:
        title = student_text(document_title, "document title", limit=200)
        # The seed goes FIRST, before \DocumentMetadata: tagpdf fixes the structure-tree
        # namespace from the engine's random stream the moment it is loaded, and
        # \DocumentMetadata is what loads it.
        out.append(r"\ExplSyntaxOn")
        out.append(r"\sys_gset_rand_seed:n {%d}" % semantic_seed(plan_digest))
        out.append(r"\ExplSyntaxOff")
        # No pdfstandard key: this kernel asserts no PDF/A or PDF/UA conformance anywhere.
        out.append(r"\DocumentMetadata{lang=%s,tagging=on,tagging-setup={math/setup=%s}}"
                   % (semantic["document_language"],
                      {"mathml_se": "mathml-SE"}[semantic["math_setup"]]))
    out.append(r"\documentclass[%dpt]{article}" % style["fontsize_pt"])
    out.append(r"\usepackage{fontspec}")
    out.append(r"\setmainfont{%s}" % typeface)
    out.append(r"\usepackage[letterpaper,margin=%.2fin]{geometry}" % float(style["margin_in"]))
    for package in ("amsmath", "amssymb", "enumitem", "booktabs", "graphicx", "fancyhdr", "setspace"):
        out.append(r"\usepackage{%s}" % package)
    if semantic is not None:
        out.append(r"\usepackage{tikz}")
        out.append(r"\usepackage{hyperref}")
        # borderless and uncoloured: the monochrome course-handout appearance is unchanged
        out.append(r"\hypersetup{pdftitle={%s},pdfdisplaydoctitle=true,colorlinks=false,"
                   r"pdfborder={0 0 0},hidelinks}" % tex_text(title, pair_quotes=False))
        # the table's own header row is declared, never inferred from rules or position
        out.append(r"\tagpdfsetup{table/header-rows={1}}")
        if math_alt is not None:
            # latex-lab's math machinery clears the Formula /Alt unless this switch is on, and
            # fills it from its own template — literal LaTeX source — unless the template is
            # replaced. Both facts were established by compiling against the pinned toolchain.
            out.append(r"\tagpdfsetup{math/alt/use=true}")
            out.append(r"\ExplSyntaxOn")
            # FAIL CLOSED on a moved seam. The template is latex-lab-math's own variable and the
            # package documents no per-formula interface yet, so the new profile binds that file
            # by digest and this guard stops the compile outright if a future toolchain drops it.
            # Without the guard `\tl_set:Nn` would happily define a fresh variable nothing reads,
            # and every alternative would vanish silently.
            out.append(r"\tl_if_exist:NF \l__math_content_template_tl")
            out.append(r"  {")
            out.append(r"    \msg_new:nnn {assessment-draft} {math-alt-seam-absent}")
            out.append(r"      {This~toolchain~does~not~expose~the~math~alternative~template.}")
            out.append(r"    \msg_error:nn {assessment-draft} {math-alt-seam-absent}")
            out.append(r"  }")
            out.append(r"\NewDocumentCommand\APmathalt{m}"
                       r"{\tl_set:Nn\l__math_content_template_tl{#1}}")
            out.append(r"\ExplSyntaxOff")
    out.append(r"\setstretch{%.2f}" % float(style["line_spacing"]))
    out.append(r"\setlength{\parindent}{0pt}")
    out.append(r"\setlength{\parskip}{0.45em}")
    out.append(r"\pagestyle{fancy}\fancyhf{}")
    out.append(r"\renewcommand{\headrulewidth}{0pt}")
    out.append(r"\cfoot{\thepage}")
    out.append(r"\lfoot{\footnotesize\itshape %s}"
               % tex_text(student_text(str(style["draft_note_text"]), "draft note", limit=80)))
    out.append(r"\newwrite\APpos")
    out.append(r"\immediate\openout\APpos=\jobname.pos")
    if semantic is not None:
        # LuaTeX names the same three primitives \savepos/\lastxpos/\lastypos; the RECORD
        # FORMAT written to the .pos side file is byte-for-byte the historical one, so the
        # existing parser and the existing layout-evidence contract are unchanged.
        out.append(r"\newcommand{\APmk}[1]{\savepos\write\APpos{#1|\the\count0|"
                   r"\the\lastxpos|\the\lastypos}}")
    else:
        out.append(r"\newcommand{\APmk}[1]{\pdfsavepos\write\APpos{#1|\the\count0|"
                   r"\the\pdflastxpos|\the\pdflastypos}}")
    if style["overflow_guard"]:
        out.append(r"\emergencystretch 2em")
        out.append(r"\clubpenalty=10000 \widowpenalty=10000")
    out.append(r"\raggedbottom")
    pad = anatomy_value(anatomy, "formula_row_padding_pt")
    if pad is not None:
        out.extend(formula_row_preamble(pad))
    out.append(r"\begin{document}")
    lines_in = [title_lines] if isinstance(title_lines, str) else list(title_lines)
    lines_in = [str(line).strip() for line in lines_in if str(line).strip()]
    if not lines_in:
        _refuse("the document carries no title line")
    compact = handout_value(style, "title_layout") == "compact_inline"
    if compact:
        # The compact header: one bold title line with the course line at its right, or on the
        # line below when the engine measures that the two will not share a line (the boxes are
        # measured and discarded, never shipped, so the measurement leaves nothing on the page).
        # A flush-left list environment with its own spacing zeroed holds the block so that the
        # tagged path nests the title's paragraph structure under the H1 exactly as the centered
        # title does, and the closing mark still ends the block for the layout evidence.
        head = tex_text(student_text(lines_in[0], "title", limit=200))
        course_line = " ".join(tex_text(student_text(line, "title", limit=200))
                               for line in lines_in[1:])
        out.append(r"\setbox0=\hbox{\large\bfseries %s}\setbox2=\hbox{%s}" % (head, course_line))
        out.append(r"{\setlength{\topsep}{0pt}\setlength{\partopsep}{0pt}\begin{flushleft}"
                   + composer.tag_begin("H1"))
        if course_line:
            out.append(r"\ifdim\dimexpr\wd0+\wd2+2em\relax>\linewidth")
            out.append(r"{\large\bfseries %s}\par %s%s" % (head, course_line, _mark("t-e")))
            out.append(r"\else")
            out.append(r"{\large\bfseries %s}\hfill %s%s" % (head, course_line, _mark("t-e")))
            out.append(r"\fi")
        else:
            out.append(r"{\large\bfseries %s%s}" % (head, _mark("t-e")))
        out.append(composer.tag_end() + r"\end{flushleft}}")
    elif semantic is not None:
        # The visible title block becomes the document's ONE H1. The appearance is untouched:
        # the structure element wraps the same centered lines the legacy path emits.
        rendered = []
        for n, line in enumerate(lines_in):
            size = _STACKED_TITLE_SIZES[min(n, len(_STACKED_TITLE_SIZES) - 1)] \
                if len(lines_in) > 1 else r"\Large"
            tail = _mark("t-e") if n == len(lines_in) - 1 else ""
            rendered.append(r"{%s %s%s}" % (size,
                                            tex_text(student_text(line, "title", limit=200)),
                                            tail))
        joiner = r"\par\vspace{0.18em}" if len(lines_in) > 1 else ""
        out.append(r"\begin{center}" + composer.tag_begin("H1")
                   + joiner.join(rendered) + composer.tag_end() + r"\end{center}")
    elif len(lines_in) == 1:
        out.append(r"\begin{center}{\Large %s%s}\end{center}"
                   % (tex_text(student_text(lines_in[0], "title", limit=200)), _mark("t-e")))
    else:
        # ONE t-e mark still closes the whole block, so the layout evidence contract is unchanged
        rendered = []
        for n, line in enumerate(lines_in):
            size = _STACKED_TITLE_SIZES[min(n, len(_STACKED_TITLE_SIZES) - 1)]
            tail = _mark("t-e") if n == len(lines_in) - 1 else ""
            rendered.append(r"{%s %s%s}" % (size, tex_text(student_text(line, "title", limit=200)),
                                            tail))
        out.append(r"\begin{center}" + (r"\par\vspace{0.18em}".join(rendered)) + r"\end{center}")
    if anatomy["name_date_line"]:
        out.append(r"\vspace{0.3em}" if compact else r"\vspace{0.6em}")
        out.append(r"\noindent\textbf{Name:}~\rule[-2pt]{2.6in}{0.4pt}\hfill"
                   r"\textbf{Date:}~\rule[-2pt]{1.9in}{0.4pt}%s\par" % _mark("nd-e"))
        out.append(r"\vspace{2pt}\noindent\rule{\textwidth}{0.4pt}\par")
    if anatomy["directions_placement"] == "after_title":
        heading = tex_text(student_text(str(style["directions_heading_text"]),
                                        "directions heading", limit=40))
        paragraphs = document.get("directions") or []
        if compact:
            # the heading runs in, bold, at the head of the first directions paragraph (or
            # stands alone when there is none); same words, one line fewer
            out.append(r"\vspace{0.5em}")
            run_in = r"{\bfseries %s.} " % heading
            if not paragraphs:
                out.append(run_in.rstrip() + r"\par")
        else:
            out.append(r"\vspace{0.9em}")
            out.append(r"{\large\bfseries %s}\par\vspace{0.2em}" % heading)
            run_in = ""
        for n, paragraph in enumerate(paragraphs, 1):
            text = tex_text(student_text(paragraph, "directions", limit=600))
            suffix = _mark("d-e") if n == len(paragraphs) else ""
            out.append((run_in if n == 1 else "") + text + suffix + r"\par")
    if anatomy_value(anatomy, "response_location") == "separate_paper":
        # COMPILER-OWNED, not author-supplied: where the work goes is a resolved plan decision, so
        # the page states it even when the author's directions forgot to. Deliberately unmarked —
        # it is a fixed consequence of the resolved policy, not a content structure to reconcile.
        out.append(r"\vspace{0.35em}")
        out.append(r"\noindent\textbf{%s}\par"
                   % tex_text(student_text(str(anatomy_value(anatomy,
                                                             "separate_paper_instruction_text")),
                                           "separate paper instruction", limit=200)))
    out.append(r"\vspace{0.45em}" if compact else r"\vspace{0.6em}")
    # v0.5 question_paragraph_indent `all`: a text-first stem's later paragraphs keep the first
    # paragraph's left edge. Absent (first_only, every older record), nothing changes.
    later_lead = _Composer.LATER_PARAGRAPH_INDENT \
        if anatomy_value(anatomy, "question_paragraph_indent") == "all" else ""
    item_n = 0
    section_n = 0
    for section in document.get("sections") or []:
        section_n += 1
        if section.get("heading") is not None:
            # a section heading is an H2 under the H1 title: a real two-level hierarchy, taken
            # from the source's own section structure and not from type size on the page
            out.append(r"\vspace{0.5em}{\large\bfseries %s%s%s%s}\par\vspace{0.3em}"
                       % (composer.tag_begin("H2"),
                          tex_text(student_text(section["heading"], "heading", limit=120)),
                          composer.tag_end(), _mark("s%d-h" % section_n)))
        for item in section.get("items") or []:
            item_n += 1
            composer.item_n = item_n
            composer.counters = {}
            parts = item.get("parts") or []
            policy = anatomy["item_break_policy"]
            keep = policy == "keep_together"
            # keep_parts_together: the stem is a run of unit boxes (see emit_blocks) and every
            # part is one box; nothing wraps the whole item, so a page may break between units
            units = policy == "keep_parts_together"
            if keep:
                out.append(r"\par\noindent\begin{minipage}[t]{\textwidth}")
                out.append(r"\setlength{\parskip}{0.45em}")
            intro = list(item.get("intro") or [])
            composer.part_label = None
            number_box = r"\makebox[2.1em][r]{%d.}\hspace{0.5em}" % item_n
            lead = r"\par\noindent\hangindent2.6em\hangafter1 " + number_box + _mark("i%d-s" % item_n)
            if intro and intro[0].get("kind") == "text":
                composer.emit_blocks(intro, inline_prefix=lead, unit_boxes=units,
                                     later_text_prefix=later_lead)
            elif intro and units:
                # display-first under the unit policy: the leading displays sit in a hanging box
                # beside the number (the first unit) and each later paragraph, with the blocks
                # that follow it, in its own box at the same hanging indent
                hang = r"\begin{minipage}[t]{\dimexpr\linewidth-2.6em\relax}\setlength{\parskip}{0.45em}"
                composer.emit_blocks(
                    intro, unit_boxes=True,
                    box_opens=(r"\par\noindent" + number_box + _mark("i%d-s" % item_n) + hang,
                               r"\par\noindent\hspace*{2.6em}" + hang))
            elif intro:
                # the first block is a callout, figure, table, list, or display — the number must
                # still sit ON the same line as it, never stranded alone above a full-width box, so
                # the whole item body is set in a hanging indented box beside the number
                out.append(r"\par\noindent%s\begin{minipage}[t]{\dimexpr\linewidth-2.6em\relax}"
                           % (number_box + _mark("i%d-s" % item_n)))
                out.append(r"\setlength{\parskip}{0.45em}")
                composer.emit_blocks(intro)
                out.append(r"\end{minipage}\par")
            else:
                out.append(lead + r"\par")
            glue = units and _Composer.glue_first_part(intro, parts)
            if glue:
                # a bare-prose stem keeps its first part: no break at the glue after the stem's
                # last box (\nopagebreak) and none before the list's first item (beginpenalty);
                # breaks between later items keep enumitem's ordinary penalty
                out.append(r"\nopagebreak")
            if parts:
                out.append(r"\begin{enumerate}[label=%s,leftmargin=5.2em,itemsep=0.45em,"
                           r"topsep=0.35em%s]" % (part_label, ",beginpenalty=10000" if glue else ""))
                part_n = 0
                for part in parts:
                    part_n += 1
                    composer.part_label = _PART_LABEL_TEXT[anatomy["part_labels"]](part_n)
                    blocks = list(part.get("blocks") or [])
                    part_mark = _mark("i%dp%d-s" % (item_n, part_n))
                    if units:
                        # each part is one unbreakable box: its prompt, displays, and working
                        # area share a page or move to the next one together. The start mark
                        # rides in the \item line in HORIZONTAL mode beside the box: written
                        # before it in vertical mode it is a separate node a page break can
                        # leave behind, and written inside the box as its first node it gives
                        # the \vtop zero height and lifts the part label above its own text.
                        part_lead = (r"\item \leavevmode" + part_mark
                                     + r"\begin{minipage}[t]{\linewidth}"
                                       r"\setlength{\parskip}{0.45em}")
                    else:
                        part_lead = r"\item %s" % part_mark
                    if blocks and blocks[0].get("kind") == "text":
                        composer.emit_blocks(blocks, inline_prefix=part_lead)
                    elif blocks:
                        out.append(part_lead)
                        composer.emit_blocks(blocks)
                    else:
                        out.append(part_lead)
                    if units:
                        out.append(r"\end{minipage}")
                out.append(r"\end{enumerate}")
                composer.part_label = None
            if keep:
                out.append(r"\end{minipage}")
            out.append(r"\par\vspace{%.2fcm}" % spacing_cm)
    out.append(r"\end{document}")
    if composer.math_alt:
        # The traversal listed mathematics the composer never emitted. Refusing here is what
        # stops a source shape this kernel does not actually typeset from being certified by a
        # checker that trusts the same traversal.
        _refuse("%d formula alternative(s) were derived from the source but never emitted; the "
                "source traversal and the composer must reach the same expressions"
                % len(composer.math_alt))
    return "\n".join(out) + "\n", composer.figures


# =====================================================================================================
# TOOLCHAIN — XeLaTeX probed under the no-install posture; absence is a controlled refusal
# =====================================================================================================
_NO_INSTALL_CACHE = {}


def xelatex_no_install_args(executable="xelatex"):
    """['-disable-installer'] on MiKTeX, [] elsewhere (TeX Live rejects the flag). Probed once per
    process per executable; the global MiKTeX configuration is never touched."""
    cached = _NO_INSTALL_CACHE.get(executable)
    if cached is not None:
        return cached
    try:
        # the banner is only searched for "miktex", so an undecodable byte is replaced, never fatal
        probe = subprocess.run([executable, "--version"], capture_output=True, text=True,
                               encoding="utf-8", errors="replace", timeout=60)
        banner = (probe.stdout or "") + (probe.stderr or "")
    except (OSError, subprocess.SubprocessError):
        banner = ""
    args = ["-disable-installer"] if "miktex" in banner.lower() else []
    _NO_INSTALL_CACHE[executable] = args
    return args


def resolve_semantic_toolchain(semantic, toolchain_root):
    """Resolve and VERIFY the portable toolchain one semantic render will use.

    The profile binds the toolchain's IDENTITY — relative paths and digests. The absolute root
    is supplied at run time and is deliberately not part of plan identity, because where a tree
    happens to sit on a disk is not a property of the approved assessment.

    Every admitted digest is checked BEFORE any compile is attempted, the root and every member
    are refused if link-backed, and there is NO PATH fallback: a missing or drifted toolchain is
    a controlled refusal, never a quiet downgrade to whatever engine the shell happens to find."""
    if not toolchain_root:
        # The refusal stays (there is no fallback, and no environment variable is consulted:
        # the root is an explicit per-run choice). What it adds is the two ways forward, in plain
        # words for the person at the command line: name the folder, or plan the untagged
        # appearance. The exact plan lines live in the profiles document, not in this message.
        _refuse("the selected PDF appearance is typeset with the portable %r TeX toolchain, but "
                "no toolchain root was supplied, and this renderer never falls back to whatever "
                "TeX the computer happens to have, so the run stops here. To go on, name the "
                "folder that holds that toolchain with --tex-toolchain-root <folder>. To make "
                "this draft without that toolchain instead, plan it in the untagged course "
                "handout appearance, written into the plan as a visible override. That is a "
                "different plan, so it needs its own approval; the approval of this plan does not "
                "carry over to it. docs/production-profiles.md, section 4 (Assessment Draft and "
                "Assessment Program), under Available explicit alternatives, names the "
                "appearance and version to write"
                % semantic["toolchain"]["identity"])
    root = Path(os.path.abspath(str(toolchain_root)))
    if art._is_link_like(root):
        _refuse("the toolchain root %s is a symlink or junction; nothing is executed through "
                "links" % root)
    if not root.is_dir():
        _refuse("no toolchain tree stands at %s" % root)
    record = {"identity": semantic["toolchain"]["identity"], "observed_root": str(root),
              "engine": semantic["engine"], "verified_members": []}

    def verify(rel, expected_sha, group, extra=None):
        """Contain, then verify. A member is admitted only when it sits inside the supplied root,
        is not link-backed, exists, and hashes to the digest the profile bound."""
        path = root.joinpath(*rel.split("/"))
        try:
            resolved = path.resolve()
        except OSError as exc:
            _refuse("toolchain member %s could not be resolved: %s" % (rel, exc))
        if root != resolved and root not in resolved.parents:
            _refuse("toolchain member %s resolves outside the supplied root; the successor "
                    "renders only from within the approved tree" % rel)
        if art._is_link_like(path):
            _refuse("toolchain member %s is link-backed; nothing is read or executed through "
                    "links" % rel)
        if not path.is_file():
            _refuse("the toolchain at %s is missing %s, which the selected PDF appearance "
                    "binds by digest; nothing was rendered" % (root, rel))
        actual = hashlib.sha256(path.read_bytes()).hexdigest()
        if actual != expected_sha:
            _refuse("TOOLCHAIN DRIFT: %s under %s hashes to %s but the selected PDF "
                    "appearance binds %s. A changed toolchain is a material change and takes "
                    "a revised profile, never a silent re-render"
                    % (rel, root, actual[:16], expected_sha[:16]))
        entry = {"relative_path": rel, "sha256": actual, "group": group}
        if extra:
            entry.update(extra)
        record["verified_members"].append(entry)
        return path

    # --- the two executables, located by ROLE and never by list position ------------------------
    roles = {}
    for member in semantic["toolchain"]["executables"]:
        roles[member["role"]] = verify(member["relative_path"], member["sha256"], "executable",
                                       {"role": member["role"]})
    for role in SEMANTIC_EXECUTABLE_ROLES:
        if role not in roles:
            _refuse("the selected PDF appearance binds no %r executable; the successor never "
                    "guesses which programme fills a role" % role)
    record["engine_path"] = str(roles["engine"])
    record["resolver_path"] = str(roles["resolver"])

    # --- the installed-tree inventory, verified BEFORE anything is compiled ---------------------
    inventory = semantic["toolchain"]["inventory"]
    record["inventory_path"] = str(verify(inventory["relative_path"], inventory["sha256"],
                                          "inventory"))

    # --- every bound package: contained, digest-verified, and EFFECTIVELY RESOLVED --------------
    # Verifying that a file with the bound digest exists under the root proves the file is there.
    # It does not prove the engine will read THAT file: kpathsea decides, and a stray tree or a
    # leaked search variable can point it elsewhere. So the bound resolver is asked, under the
    # same sanitized environment the compile will use, where each name actually resolves — and the
    # answer must be the contained file whose digest was just verified.
    resolutions = []
    for member in semantic["toolchain"]["packages"]:
        path = verify(member["relative_path"], member["sha256"], "package",
                      {"kpse_name": member["kpse_name"]})
        found = _kpse_resolve(record["resolver_path"], member["kpse_name"], root)
        if found is None:
            _refuse("the bound resolver reports that %r resolves to nothing inside %s; the "
                    "successor renders only from the approved tree"
                    % (member["kpse_name"], root))
        if found != path.resolve():
            _refuse("EFFECTIVE RESOLUTION MISMATCH: the bound resolver reports that %r resolves "
                    "to %s, but the selected PDF appearance binds %s. The engine would load a "
                    "file this profile never measured, so the run refuses rather than rendering "
                    "through unbound code" % (member["kpse_name"], found, path))
        resolutions.append({"kpse_name": member["kpse_name"],
                            "relative_path": member["relative_path"],
                            "resolved_inside_root": True})
    record["effective_resolution"] = resolutions
    return record


def _kpse_resolve(resolver_path, name, root):
    """Where the BOUND resolver says `name` resolves, or None.

    Run through the same sanitized child environment the compile uses, so the answer describes the
    search the engine will actually perform rather than one the host environment could redirect."""
    try:
        # kpsewhich answers with a file path in UTF-8; the path decides what is admitted, so it
        # is decoded strictly and an answer that is not UTF-8 refuses rather than being guessed at
        # in the platform's code page
        probe = subprocess.run([str(resolver_path), name], capture_output=True, text=True,
                               encoding="utf-8", timeout=120, cwd=str(root),
                               env=_render_environment(semantic=True))
    except UnicodeDecodeError as exc:
        _refuse("the bound resolver at %s answered for %s with a path that is not UTF-8 text: %s"
                % (resolver_path, name, exc))
    except (OSError, subprocess.SubprocessError) as exc:
        _refuse("the bound resolver at %s could not be run: %s" % (resolver_path, exc))
    answer = (probe.stdout or "").strip().splitlines()
    if probe.returncode != 0 or not answer or not answer[0].strip():
        return None
    try:
        return Path(answer[0].strip()).resolve()
    except OSError:
        return None


def semantic_engine_version(engine_path):
    """The engine's own banner, recorded as observed. Never parsed for a decision."""
    try:
        # recorded as observed, never parsed for a decision: an undecodable byte is replaced
        probe = subprocess.run([str(engine_path), "--version"], capture_output=True, text=True,
                               encoding="utf-8", errors="replace", timeout=120)
    except (OSError, subprocess.SubprocessError) as exc:
        _refuse("the bound engine at %s could not be run: %s" % (engine_path, exc))
    banner = ((probe.stdout or "") + (probe.stderr or "")).strip().splitlines()
    return banner[0].strip() if banner else "unknown"


def semantic_toolchain_record(style, semantic, bound):
    """The typed toolchain record a semantic render's receipt carries.

    Records what was OBSERVED — the root this run was pointed at, the engine banner, every
    verified digest, the extractor used for text evidence, and the host-font dependency — beside
    the identity the profile bound. The observed absolute root is evidence, never plan identity."""
    extractor = pdf_programs.find("pdftotext")
    if not extractor:
        _refuse("the rendered-text evidence needs pdftotext, which was not found; the successor "
                "records extraction evidence or refuses, it never reports it unmeasured")
    record = {
        "renderer": "lualatex_tagged_portable_plus_pdftotext",
        "engine": semantic["engine"],
        "source_date_epoch": "1",
        "force_source_date": "1",
        "passes": SEMANTIC_PASSES,
        "shell_escape": "disabled",
        "path_fallback": "refused",
        "toolchain_identity": semantic["toolchain"]["identity"],
        "observed_root": bound["observed_root"],
        "engine_path": bound["engine_path"],
        "resolver_path": bound["resolver_path"],
        "inventory_path": bound["inventory_path"],
        "engine_version": semantic_engine_version(bound["engine_path"]),
        "verified_members": [dict(m) for m in bound["verified_members"]],
        # not merely "these files exist under the root": the bound resolver was asked, under the
        # same sanitized environment the compile used, where each name actually resolves, and
        # every answer was the contained file whose digest is bound
        "effective_resolution": [dict(r) for r in bound["effective_resolution"]],
        "extractor_path": extractor,
        "extractor_sha256": hashlib.sha256(Path(extractor).read_bytes()).hexdigest(),
        "typeface_request": style["typeface_request"],
        "typeface_resolved": TYPEFACE_MAP[style["typeface_request"]],
        # honest: the requested face is a HOST font, resolved by the engine from the operating
        # system's font store. It is not carried inside the portable tree, so a machine without
        # it cannot reproduce this render and the compile refuses rather than substituting.
        "host_font_dependency": TYPEFACE_MAP[style["typeface_request"]],
    }
    return record


def toolchain_record(style):
    """Probe the complete rendering toolchain, refusing in a controlled way when anything is absent.
    Returns the typed record the receipt carries. Nothing is ever installed."""
    record = {"renderer": "xelatex_no_shell_escape_plus_pdftotext", "source_date_epoch": "1",
              "force_source_date": "1"}

    def _admit(path, tool):
        if not path:
            _refuse("the rendering toolchain is unavailable: %r was not found on PATH; under the "
                    "no-install posture nothing is installed, so the draft cannot be rendered on "
                    "this machine until the tool is present" % tool)
        record[tool + "_path"] = path
        record[tool + "_sha256"] = hashlib.sha256(Path(path).read_bytes()).hexdigest()

    # the engine from PATH, then pdftotext by scripts/_pdf_programs.py's rule (its environment name if set, otherwise
    # the first on PATH), in that order as before, so a missing engine still refuses first
    _admit(shutil.which("xelatex"), "xelatex")
    _admit(pdf_programs.find("pdftotext"), "pdftotext")
    kpsewhich = shutil.which("kpsewhich")
    missing = []
    if kpsewhich:
        for package in REQUIRED_TEX_PACKAGES:
            # only the exit code and whether anything was printed are read
            probe = subprocess.run([kpsewhich, package + ".sty"], capture_output=True, text=True,
                                   encoding="utf-8", errors="replace", timeout=120)
            if probe.returncode != 0 or not (probe.stdout or "").strip():
                missing.append(package)
        if missing:
            _refuse("required TeX package(s) are missing under the no-install posture: %s; nothing "
                    "was installed and nothing was rendered" % ", ".join(sorted(missing)))
        record["package_probe"] = "all_present"
    else:
        record["package_probe"] = "kpsewhich_unavailable_compile_classified"
    record["no_install_posture"] = bool(xelatex_no_install_args())
    record["typeface_request"] = style["typeface_request"]
    record["typeface_resolved"] = TYPEFACE_MAP[style["typeface_request"]]
    return record


# Moved verbatim to scripts/_gch/assessment_content/toolchain.py (re-exported below CLOSED VOCABULARIES).


def pdf_text_pages(pdf_path):
    """Extracted text per page via pdftotext. Only the residue AFTER the final form feed is dropped:
    an ink-only final page extracts as empty text but is a real page."""
    probe = subprocess.run([pdf_programs.require("pdftotext"), "-enc", "UTF-8", str(pdf_path), "-"],
                           capture_output=True, timeout=300)
    if probe.returncode != 0:
        _refuse("pdftotext could not read the rendered PDF")
    text = probe.stdout.decode("utf-8", errors="replace")
    pages = text.split("\x0c")
    if pages and pages[-1].strip() == "":
        pages.pop()
    return pages


# Moved verbatim to scripts/_gch/assessment_content/toolchain.py (re-exported below CLOSED VOCABULARIES).


def accessible_strings(document, math_alt=False):
    """Every accessibility-visible string in one document: figure alternative text and link text.

    These reach a reader through the PDF's structure tree and annotations rather than through the
    printed page, so the extractor-based screen over rendered text cannot see them.

    `math_alt` adds the GENERATED formula transcriptions, and only for a renderer whose contract
    actually emits them. It is off by default on purpose: a 0.1.0 package's Formula elements carry
    no alternatives, and screening strings that document never contained would be inventing a
    surface it does not have."""
    found = []
    if math_alt:
        for _notation, described in document_math_alternatives(document):
            found.append(("formula alternative text", described))
    for section in (document or {}).get("sections") or []:
        for item in section.get("items") or []:
            groups = [item.get("intro") or []]
            groups += [part.get("blocks") or [] for part in (item.get("parts") or [])]
            for blocks in groups:
                for block in blocks:
                    if not isinstance(block, dict):
                        continue
                    if block.get("kind") == "figure" and block.get("alt_text"):
                        found.append(("figure alternative text", str(block["alt_text"])))
                    elif block.get("kind") == "link":
                        if block.get("text"):
                            found.append(("link text", str(block["text"])))
    return found


def scan_accessible_strings(document, forbidden_names=(), math_alt=False):
    """Screen alternative text and link text for names that never reach a student-visible surface.

    A figure's alternative text is read aloud to exactly the reader who cannot see the page, so an
    approver's or recorder's name hidden there would leak on the one surface the printed-text
    screen can never inspect. Under a contract that emits formula alternatives those generated
    transcriptions are read aloud too, and are screened the same way."""
    for what, value in accessible_strings(document, math_alt=math_alt):
        for name in forbidden_names:
            if name_match(name, value):
                _refuse("%s carries the name %r; approver and recorder names never reach a "
                        "student-visible surface, and alternative text is read aloud"
                        % (what, name))


# Moved verbatim to scripts/_gch/assessment_content/toolchain.py (re-exported below CLOSED VOCABULARIES).


def right_margin_problems(marks, style, margin_in, log_warnings=None):
    """Under table_overflow wrap_columns, every table's right edge stays inside the text width.

    The table's closing mark is written immediately after its tabular box in the same line, so
    its x position is the table BOX's right edge. Text in a paragraph column can overflow that
    box without moving its edge, so the compile's warning evidence is required as well. Under
    wrap_columns every horizontal-overflow warning refuses: the log does not reliably identify
    which cell or other paragraph overflowed, so attributing it to a harmless location would be
    an unsupported exception. Both observations come from the render, not the width estimate.
    The historical `none` policy promises nothing about width and is not checked, so every package rendered
    under a record that predates the policy keeps validating exactly as it did."""
    if handout_value(style, "table_overflow") != "wrap_columns":
        return []
    if not isinstance(log_warnings, list) or any(
            not isinstance(w, dict) or not isinstance(w.get("kind"), str)
            for w in log_warnings):
        return ["the selected appearance wraps table columns, which requires the compile's "
                "warning evidence to check for text overflowing inside a column"]
    edge_sp = (_PAPER_WIDTH_PT - float(margin_in) * PT_PER_IN) * SP_PER_PT
    limit_sp = edge_sp + RIGHT_GRACE_PT * SP_PER_PT
    problems = []
    for mark_id, info in sorted(marks.items()):
        if re.fullmatch(r"i\d+t\d+-b", mark_id) and info["x_sp"] > limit_sp:
            problems.append("table %s ends %.1fpt past the right margin on page %d but the "
                            "selected appearance keeps every table inside the text width"
                            % (mark_id[:-2], (info["x_sp"] - edge_sp) / SP_PER_PT, info["page"]))
    for warning in log_warnings:
        if warning["kind"] == "overfull_hbox":
            problems.append("horizontal overflow under the selected wrap_columns appearance: %s"
                            % warning.get("detail", "overfull horizontal box"))
    return problems


# Moved verbatim to scripts/_gch/assessment_content/toolchain.py (re-exported below CLOSED VOCABULARIES).


def break_units(document, anatomy):
    """The unbreakable units keep_parts_together promises, as lists of layout-mark ids.

    Walks the normalized document in the SAME order as expected_marks, so every mark the render
    is expected to write belongs to exactly one unit. In a stem, a unit opens at the first block
    and at every later paragraph except a closing prompt that a working area follows
    (_Composer.unit_opens, the same rule the composer boxes by); when the stem opens with
    displays, those leading displays are the first unit. Each part is one unit; when the stem is
    bare prose the first part belongs to the stem's last unit (the composer glues it there). The
    item's start mark belongs to the stem's first unit."""
    units = []
    item_n = 0
    for section in document.get("sections") or []:
        for item in section.get("items") or []:
            item_n += 1
            counters = {"r": 0, "c": 0, "t": 0, "f": 0, "k": 0}

            def block_marks(block, unit):
                code = {"response_space": "r", "code": "c", "table": "t",
                        "figure": "f", "callout": "k", FORMULA_TABLE_KIND: "t"}.get(block.get("kind"))
                if code:
                    counters[code] += 1
                    unit.append("i%d%s%d-a" % (item_n, code, counters[code]))
                    unit.append("i%d%s%d-b" % (item_n, code, counters[code]))

            intro = list(item.get("intro") or [])
            unit = ["i%d-s" % item_n]
            opens = _Composer.unit_opens(intro)
            for index, block in enumerate(intro):
                if index and index in opens:
                    units.append(unit)
                    unit = []
                block_marks(block, unit)
            parts = item.get("parts") or []
            if parts and not _Composer.glue_first_part(intro, parts):
                units.append(unit)
                unit = []
            part_n = 0
            for part in parts:
                part_n += 1
                if part_n > 1:
                    units.append(unit)
                    unit = []
                unit.append("i%dp%d-s" % (item_n, part_n))
                for block in part.get("blocks") or []:
                    block_marks(block, unit)
            units.append(unit)
    return units


def keep_together_problems(marks, anatomy, document=None):
    """The page-sharing promise the anatomy's break policy makes, checked against the marks.

    keep_together: every mark of one item shares one page. keep_parts_together: every mark of one
    unit (see break_units) shares one page; the units come from the normalized document, so this
    policy cannot be checked without it and refuses rather than passing silently. flow: nothing."""
    policy = anatomy["item_break_policy"]
    if policy == "keep_parts_together":
        if not isinstance(document, dict):
            return ["the selected structure keeps each question part together, which cannot be "
                    "checked without the normalized document"]
        problems = []
        for unit in break_units(document, anatomy):
            page_set = sorted({marks[m]["page"] for m in unit if m in marks})
            if len(page_set) > 1:
                problems.append("unit %s spreads across pages %s but the selected structure "
                                "keeps a prompt, its displays, and its working area together"
                                % (unit[0] + ".." + unit[-1] if len(unit) > 1 else unit[0],
                                   page_set))
        return problems
    if policy != "keep_together":
        return []
    pages = {}
    for mark_id, info in marks.items():
        m = re.match(r"i(\d+)", mark_id)
        if m:
            pages.setdefault(int(m.group(1)), set()).add(info["page"])
    return ["item %d spreads across pages %s but the selected structure keeps each item together"
            % (number, sorted(page_set)) for number, page_set in sorted(pages.items())
            if len(page_set) > 1]


# Moved verbatim to scripts/_gch/assessment_content/toolchain.py (re-exported below CLOSED VOCABULARIES).


def _owned_scratch_dir(prefix):
    """Allocate ONE exclusively owned compile directory through the shared scratch seam.

    The seam uses mkdtemp, so the path is unique per invocation and can never collide with another
    render — concurrent or not. It also writes the seam's own ownership marker, which is what
    _discard_owned_scratch checks before removing anything.

    NO LOCAL SERIALIZATION. This module used to hold a private lock around every entry into the
    shared seam, because the seam proved writability with a probe named for the PROCESS and two
    threads could unlink each other's probe. That workaround protected only this module — another
    module calling `scratch_root()` concurrently raced anyway — so the repair was made in the shared
    seam instead (unique per-invocation probes, a lock-protected registry), and the local lock is
    gone. Concurrency correctness here now comes from the seam being correct, not from this module
    being the only one allowed in at a time.

    ALLOCATION CLAIMS ARE HONEST, AND THE STRONG CLAIM REQUIRES PROOF. There are THREE outcomes,
    not two, and they are distinguished by what the shared exception actually establishes:

      * it names a retained path — that exact path is carried into the refusal and is NOT
        registered for any later automatic delete; an ambiguous directory is a human's to inspect;
      * it is a `ScratchError` with no retained path — the seam's own contract establishes that
        nothing remains on disk, and only then is that said;
      * it is anything else — the seam failed in a way that proves NOTHING about residue, so this
        refuses without claiming either way and tells a human to look. Saying "no directory
        remains" there would be a guess dressed as a fact."""
    try:
        made = Path(scratch.new_scratch_dir(prefix))
    except AssessmentDraftError:
        raise
    except Exception as exc:
        retained = getattr(exc, "retained_path", None)
        if retained is not None:
            _refuse("STOP AND FLAG: no compile working directory could be allocated (%s: %s), and the "
                    "partially created directory could not be safely removed, so it needs a human. "
                    "Retained directory: %s. Nothing was rendered and nothing was written."
                    % (type(exc).__name__, exc, retained))
        if isinstance(exc, scratch.ScratchError):
            _refuse("no compile working directory could be allocated (%s: %s); no directory remains on "
                    "disk, nothing was rendered and nothing was written" % (type(exc).__name__, exc))
        _refuse("STOP AND FLAG: the scratch seam failed while allocating a compile working directory "
                "(%s: %s) in a way that does NOT establish whether a directory remains on disk. Nothing "
                "was rendered and nothing was written, but the scratch root needs a human's eyes."
                % (type(exc).__name__, exc))
    if not (made / scratch.MARKER).is_file():
        # The seam REGISTERED this path before handing it back, so refusing here without settling it
        # would leave it both on disk and in the seam's registry — exactly the "wait for the process-exit
        # sweep" dependency this kernel's lifecycle refuses to have. It cannot be deleted either: an
        # unmarked directory is precisely what is never removed on a guess. So it is de-registered and
        # NAMED, and the refusal carries the path.
        reason = _retain_owned_scratch(
            made, "the scratch seam allocated %s without its ownership marker, so this run cannot prove "
                  "it owns it; the directory is retained for inspection and de-registered, because an "
                  "unmarked directory is never removed on a guess" % made)
        _refuse("STOP AND FLAG: %s. Nothing was rendered and nothing was written." % reason)
    return made


def _tree_link_like_entry(root):
    """The first symlink or junction anywhere inside `root`, or None.

    A containment seam that only checks the root is a seam a nested junction walks straight
    through, so the whole tree is swept before anything is removed."""
    for base, dirs, files in os.walk(str(root)):
        for name in dirs + files:
            candidate = Path(base) / name
            if art._is_link_like(candidate):
                return candidate
    return None


def _retain_owned_scratch(workdir, reason):
    """Keep one compile directory for human inspection and stop the process-exit sweep from taking
    it. Returns the residue note.

    De-registering matters: `_scratch`'s atexit handler discards every path still in its allocated
    list, and `shutil.rmtree` is not a safe operation on a junction-backed tree. A directory this
    seam has DECLINED to remove — because it is link-backed, unmarked, or outside the scratch root
    — must therefore not be handed to that sweep.

    It goes through the shared seam's PUBLIC retention operation, which deregisters and deletes
    nothing. Reaching into the seam's private registry list directly, as this used to, both mutated
    another module's internal state and did so outside that module's lock.

    The seam's `retain` reports False when a process-exit sweep had already claimed the path, in
    which case that sweep owns its removal and this call changed nothing. That can only happen
    during interpreter shutdown, which is not a state this kernel renders in; the value is not
    acted on here, and the retention is best-effort by design."""
    try:
        scratch.retain(Path(workdir))
    except Exception:                                           # noqa: BLE001 - retention is best effort
        pass
    return reason


def _discard_owned_scratch(workdir):
    """Remove one compile directory, but only after proving THIS run owns it. Returns a residue
    note when the directory was NOT removed, or None when it is gone.

    Nothing outside the resolved scratch root, nothing link-backed at its root or anywhere inside
    it, and nothing missing the scratch seam's ownership marker is ever followed, removed, or
    overwritten. A directory that fails any of those proofs is retained and named, never deleted
    on a guess."""
    workdir = Path(workdir)
    # the root link check comes FIRST: a broken or link-backed root must be reported, not silently
    # treated as "nothing to clean" by an exists() test that a dangling link fails
    if art._is_link_like(workdir):
        return _retain_owned_scratch(
            workdir, "refused to remove %s: the compile root is a symlink or junction, and a "
                     "link-backed tree is never followed, removed, or overwritten" % workdir)
    if not workdir.exists():
        return None
    try:
        root = Path(scratch.scratch_root()).resolve()
    except Exception as exc:                                    # scratch root unavailable
        return _retain_owned_scratch(
            workdir, "could not resolve the scratch root to prove ownership of %s: %s"
                     % (workdir, exc))
    try:
        resolved = workdir.resolve()
    except OSError as exc:
        return _retain_owned_scratch(
            workdir, "could not resolve %s to prove ownership: %s" % (workdir, exc))
    if root != resolved and root not in resolved.parents:
        return _retain_owned_scratch(
            workdir, "refused to remove %s: it does not sit under the scratch root %s, so this run "
                     "cannot prove it owns it" % (workdir, root))
    if not (workdir / scratch.MARKER).is_file():
        return _retain_owned_scratch(
            workdir, "refused to remove %s: it carries no scratch ownership marker, so this run "
                     "cannot prove it allocated it" % workdir)
    nested = _tree_link_like_entry(workdir)
    if nested is not None:
        return _retain_owned_scratch(
            workdir, "refused to remove %s: it contains the link-backed entry %s; nothing "
                     "symlinked or junction-backed is followed, removed, or overwritten"
                     % (workdir, nested))
    removed = scratch.discard(str(workdir))
    if not removed:
        return _retain_owned_scratch(
            workdir, "owned compile directory %s could not be removed and remains on disk"
                     % workdir)
    return None


# Moved verbatim to scripts/_gch/assessment_content/toolchain.py (re-exported below CLOSED VOCABULARIES).


def _compile_body(workdir, tex, figure_payloads, collect_evidence, semantic_engine=None):
    """Everything one compile does INSIDE its already-allocated directory.

    Split out so that `_compile_once` can wrap the whole of it — staging, launch, timeout, exit
    status, reads, normalization — in a single cleanup owner. Returns immutable evidence only; the
    directory itself is gone by the time a caller sees the result."""
    (workdir / "figures").mkdir(parents=True, exist_ok=True)
    for name, payload in figure_payloads.items():
        target = workdir / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(payload)
    (workdir / "document.tex").write_text(tex, encoding="utf-8", newline="\n")
    if semantic_engine is not None:
        command = _semantic_command(workdir, semantic_engine, SEMANTIC_PASSES)
        for _ in range(SEMANTIC_PASSES):
            # the console output is only a fallback log; TeX may print bytes that are not UTF-8,
            # so they are replaced rather than failing the run in the output reader
            probe = subprocess.run(command, capture_output=True, text=True, encoding="utf-8",
                                   errors="replace", cwd=str(workdir),
                                   timeout=600, env=_render_environment(semantic=True))
            if probe.returncode != 0:
                break
    else:
        command = (["xelatex", "-interaction=nonstopmode", "-halt-on-error", "-no-shell-escape"]
                   + xelatex_no_install_args() + ["-output-directory", str(workdir), "document.tex"])
        probe = subprocess.run(command, capture_output=True, text=True, encoding="utf-8",
                               errors="replace", cwd=str(workdir),
                               timeout=600, env=_render_environment())
    log_path = workdir / "document.log"
    log_text = log_path.read_text(encoding="utf-8", errors="replace") \
        if log_path.is_file() else (probe.stdout or "")
    pdf_path = workdir / "document.pdf"
    if probe.returncode != 0 or not pdf_path.is_file():
        font_problem = font_problem_from_log(log_text)
        if font_problem:
            _refuse(font_problem)
        tail = "\n".join((log_text or "").splitlines()[-12:])
        _refuse("the %s compile failed; no draft was produced. Engine evidence (last log "
                "lines): %s" % ("LuaLaTeX" if semantic_engine is not None else "XeLaTeX", tail))
    evidence = {"workdir_used": str(workdir),
                "pdf_bytes": _normalize_pdf_id(pdf_path.read_bytes()),
                "log_text": log_text}
    if collect_evidence:
        # read while the directory still exists; the caller never touches the filesystem for these
        evidence["marks"] = parse_position_marks(workdir / "document.pos")
        evidence["pages"] = pdf_text_pages(pdf_path)
    return evidence


def _compile_once(tex, figure_payloads, prefix, *, collect_evidence=False, semantic_engine=None):
    """Run ONE compile in ONE freshly allocated, exclusively owned directory, and OWN ITS CLEANUP
    from the moment the directory exists.

    THE LIFECYCLE THIS CLOSES. The directory is created on the first line; every path after that —
    creating the figures directory, writing figure bytes, writing document.tex, building or
    launching the subprocess, a subprocess timeout, a nonzero engine exit, a missing PDF, reading
    the PDF or log, normalizing the PDF, and the position/page evidence reads — is inside the
    try/finally that removes it. A caller therefore cannot be handed a path it must remember to
    clean, and a failure cannot strand a directory that only interpreter exit would notice. The
    scratch seam's process-exit sweep remains defense in depth for THIS process's own registered
    work; it is NOT the lifecycle and no result here depends on it. Nothing sweeps the shared root on
    any process's behalf — there is no destructive purge — so a directory this kernel cannot remove is
    named for a human, never left to a later collector that does not exist.

    Returns immutable evidence only (bytes, text, parsed marks, extracted pages, and the spent
    path as a string for assertions). Raises a controlled refusal on any failure, and STOPS AND
    FLAGS when the directory could not be safely removed — naming it exactly, and never losing the
    original failure behind the cleanup one."""
    workdir = _owned_scratch_dir(prefix)
    failure = None
    evidence = None
    try:
        evidence = _compile_body(workdir, tex, figure_payloads, collect_evidence,
                                 semantic_engine=semantic_engine)
    except AssessmentDraftError as exc:
        failure = exc
    except Exception as exc:
        # the original class and message stay visible; a staging, launch, timeout, or read failure
        # is never flattened into an anonymous "compile failed"
        failure = AssessmentDraftError(
            "the compile working in %s failed with %s: %s" % (workdir.name, type(exc).__name__,
                                                              exc))
        failure.__cause__ = exc
    finally:
        residue = _discard_owned_scratch(workdir)

    if residue is not None:
        if failure is not None:
            raise AssessmentDraftError(
                "STOP AND FLAG: the compile failed AND its working directory could not be safely "
                "removed, so both need a human. Compile failure (%s): %s. Retained directory: %s"
                % (type(failure).__name__, failure, residue)) from failure
        raise AssessmentDraftError(
            "STOP AND FLAG: the compile succeeded but its working directory could not be safely "
            "removed, so no draft is produced from a run whose working files are unaccounted for. "
            "Retained directory: %s" % residue)
    if failure is not None:
        raise failure
    return evidence


def render_document(tex, figure_payloads, semantic_engine=None):
    """Compile the composed document TWICE, in two INDEPENDENTLY OWNED directories, and report
    reproducibility honestly.

    Two independent directories is the whole point: the engine folds the compile path into the PDF
    trailer identifier, so compiling twice in one directory measures nothing about whether the
    output is path-independent. Comparing two separately allocated paths — after the guarded
    trailer-identifier normalization and nothing else — is what `pdf_reproducible` actually
    claims. It is a claim about THESE TWO COMPILES ON THIS MACHINE, not about other machines,
    other engine builds, or other times. When the two differ, that is recorded as false; no
    unsafe rewriting is used to manufacture agreement.

    CLEANUP IS NOT THIS FUNCTION'S JOB. Each compile owns its own directory from allocation
    onward and has already removed it — or refused, naming what it retained — before returning
    here. So a result reaching this point is a result whose working directories are gone, and
    `scratch_residue` on a successful render is always empty by construction rather than by
    hope.

    figure_payloads: {generated_name: bytes} — staged under kernel-generated names; nothing
    caller-controlled touches the filesystem layout."""
    first = _compile_once(tex, figure_payloads, "assessment-draft-a-", collect_evidence=True,
                          semantic_engine=semantic_engine)
    second = _compile_once(tex, figure_payloads, "assessment-draft-b-",
                           semantic_engine=semantic_engine)
    if first["workdir_used"] == second["workdir_used"]:
        _refuse("the two reproducibility compiles were allocated the same directory; refusing to "
                "report a comparison that measured nothing")
    return {"pdf_bytes": first["pdf_bytes"], "tex": tex, "marks": first["marks"],
            "n_pages": len(first["pages"]), "pages": first["pages"],
            "log_warnings": parse_log_warnings(first["log_text"]),
            "formula_clearances": parse_formula_clearances(first["log_text"]),
            "pdf_sha256": hashlib.sha256(first["pdf_bytes"]).hexdigest(),
            "pdf_reproducible": first["pdf_bytes"] == second["pdf_bytes"],
            "scratch_residue": []}
