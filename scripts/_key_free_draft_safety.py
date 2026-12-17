#!/usr/bin/env python3
"""Small shared guards for bounded, key-free AP student drafts.

This is deliberately narrower than general instructional prose.  It catches
answer/key/solution *content labels* and the AP-core fields that would turn a
student draft into a key, while allowing an instruction such as "Answer each
prompt".  Reason-coded holds are constrained to opaque codes so a hold cannot
be used as a side channel for an answer.
"""
from __future__ import annotations

import html
import re
import unicodedata


FORBIDDEN_DRAFT_TEXT_RX = re.compile(
    r"(?:answers?[\s_-]*(?:keys?|sheets?)|correct[\s_-]*answers?|model[\s_-]*answers?|worked[\s_-]*solutions?|"
    r"grading[\s_-]*(?:keys?|rubrics?)|\brubrics?\b|\bscoring\b|"
    r"\b(?:correct[\s_-]*(?:option|choice|response)|expected[\s_-]*(?:result|response|answer)|"
    r"mark(?:ing)?[\s_-]*scheme)\s*(?:is\b|:|=|<-|[-\u2010-\u2015]+)"
    r"|"
    r"\b(?:score\s+(?:for|of)|grading)\b|\b(?:\d+\s+(?:points?|pts)|(?:points?|pts)\s+(?:per|value))\b|"
    r"\b(?:score|points?|pts)\s*(?::|=)\s*\d+|\bdue\s*(?::|=)\s*\S|"
    r"due[\s_-]*date|secure[\s_-]*(?:exam|variant)|\b(?:lms|blackboard|canvas|moodle|gradebook|"
    r"student[- ]final|delivery)\b|\b(?:answers?|solutions?|keys?)\b(?:\s*(?:is\b|:|=|<-)|\s+[-\u2010-\u2015]+\s*|\s*\n))",
    re.I,
)

# A reason-coded hold is an opaque classification, not prose that could carry
# a solution.  The bounded core deliberately supports a small closed set;
# later verticals may define their own separately governed vocabulary.
HOLD_REASON_CODES = frozenset({
    "unverified_response_value",
    "pending_human_verification",
    "missing_authorized_private_scope",
    "no_authorized_private_content_scope",
    "insufficient_authorized_input",
    "deferred_to_later_vertical",
})
# Student drafts expose their card/prompt identifiers in front matter and held
# references.  General "safe filename" syntax is not enough there: an id such
# as ``answer_is_42`` is itself an answer side channel.  This first vertical
# therefore uses intentionally opaque, ordinal-only identifiers.  A later
# vertical may introduce a separately reviewed identifier mapping if it needs
# human-meaningful labels.
OPAQUE_CARD_ID_RX = re.compile(r"^card-[0-9]+$")
OPAQUE_PROMPT_ID_RX = re.compile(r"^prompt-[0-9]+$")
# The AP core has no need for active/raw HTML in student-visible Markdown.
# Detect the opening/closing tag prefix before normalizing it; this remains
# reliable even when an attribute itself contains a literal ``>``.
RAW_HTML_TAG_RX = re.compile(r"</?[A-Za-z][A-Za-z0-9:-]*(?:\s|/?>)")
HTML_TAG_WITH_QUOTES_RX = re.compile(
    r"</?[A-Za-z][A-Za-z0-9:-]*(?:(?:\"[^\"]*\")|(?:'[^']*')|[^'\">])*>",
)
UNSAFE_TEX_PRESENTATION_RX = re.compile(r"\\(?:textcolor|color|href|class|htmlclass|style)\b", re.I)
UNSAFE_TEX_LAYOUT_RX = re.compile(r"\\(?:hspace|vspace|kern|mkern|allowbreak|nobreak|hskip|vskip)\b", re.I)


def _collapse_inline_markdown_links(text):
    """Replace balanced inline Markdown links with their visible labels.

    A regular expression cannot safely consume nested parentheses in a URL.
    This small deterministic scanner is intentionally limited to the inline
    form, which is enough for the lexical guard while normal prose links remain
    permitted in Authoring source.
    """
    out, index, size = [], 0, len(text)
    while index < size:
        if text[index] != "[":
            out.append(text[index])
            index += 1
            continue
        label_end = text.find("]", index + 1)
        if label_end < 0 or label_end + 1 >= size or text[label_end + 1] != "(":
            out.append(text[index])
            index += 1
            continue
        depth, cursor = 0, label_end + 1
        while cursor < size:
            char = text[cursor]
            if char == "(":
                depth += 1
            elif char == ")":
                depth -= 1
                if depth == 0:
                    break
            cursor += 1
        if depth == 0 and cursor < size:
            if out and out[-1] == "!":
                out.pop()
            out.append(text[index + 1:label_end])
            index = cursor + 1
        else:
            out.append(text[index])
            index += 1
    return "".join(out)


def normalize_visible_text(value):
    """Canonicalize shallow markup/separators before a lexical boundary scan.

    This is intentionally a narrow anti-obfuscation aid, not a claim that a
    lexical checker can establish semantic safety. It decodes HTML entities,
    normalizes compatibility characters, removes invisible/default-ignorable
    controls, and treats underscore/hyphen separators as spaces. Human review
    remains necessary for homographs and semantic leakage.
    """
    text = unicodedata.normalize("NFKC", html.unescape(str(value or "")))
    # Treat the ordinary Unicode dash family as the same visible separator as
    # an ASCII hyphen.  Otherwise compound private labels such as
    # ``Mark—scheme`` and ``Correct–option`` bypass the field/label guards.
    text = re.sub(r"[\u2010-\u2015]", "-", text)
    text = re.sub(r"<!--[\s\S]*?-->", "", text)
    # Scan what ordinary Markdown renders as visible label text rather than
    # letting emphasis/code/link punctuation split a prohibited word.
    text = _collapse_inline_markdown_links(text)
    text = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"!?\[([^\]]*)\]\[[^\]]*\]", r"\1", text)
    # A shortcut reference link (``ans[wer]`` with a later ``[wer]: ...``)
    # renders as the concatenated label. The ordinary link substitutions above
    # deliberately do not consume that form, so collapse it separately.
    text = re.sub(r"(?<![!\[])\[([^\]\n]+)\](?![(:\[])", r"\1", text)
    # Raw HTML and Pandoc superscript punctuation can split a forbidden label
    # without changing the visible text. This is a lexical safety guard, not a
    # claim that shallow normalization proves semantic safety.
    text = HTML_TAG_WITH_QUOTES_RX.sub("", text)
    text = re.sub(r"</?[^>]+>", "", text)
    # Keep the visible payload of simple TeX/Pandoc inline commands while
    # removing their formatting shell. AP drafts may contain mathematical
    # notation, so rejecting all TeX would be needlessly narrow; this catches
    # the common ways a formatting command could split an answer label.
    for _ in range(4):
        updated = re.sub(r"\\[A-Za-z]+\*?\s*\{([^{}]*)\}", r"\1", text)
        if updated == text:
            break
        text = updated
    text = re.sub(r"\{(?:[.#][^{}]*|[A-Za-z][A-Za-z0-9_-]*\s*=\s*[^{}]*)\}", "", text)
    text = re.sub(r"\\(?:[,;:!]|\s)", " ", text)
    text = text.replace("$", "").replace("{", "").replace("}", "")
    text = text.replace("*", "").replace("`", "").replace("~", "").replace("^", "")
    # These characters normally render invisibly inline, so replacing them
    # with whitespace would itself create a lexical bypass (``ans\u00adwer``).
    text = text.replace("\u00ad", "").replace("\u034f", "")
    text = re.sub(r"[\u115f\u1160\u180b-\u180f\u3164\uffa0\ufe00-\ufe0f\U000e0100-\U000e01ef]", "", text)
    text = "".join(ch for ch in text if unicodedata.category(ch) != "Cf")
    text = re.sub(r"[_-]+", " ", text)
    # A stripped zero-width separator between a key label and "is" becomes
    # answeris/solutionis/keyis. Restore that label boundary for the scan.
    return re.sub(r"\b(answer|solution|key)(?=is\b)", r"\1 ", text, flags=re.I)


def forbidden_match(value):
    """Return the first prohibited key-like phrase in ``value``, if any."""
    text = str(value or "")
    match = FORBIDDEN_DRAFT_TEXT_RX.search(text)
    if match:
        return match
    return FORBIDDEN_DRAFT_TEXT_RX.search(normalize_visible_text(text))


def raw_html_tag_match(value):
    """Return a raw HTML tag marker in student-visible text, if present.

    The bounded AP draft vertical rejects raw HTML rather than attempting to
    distinguish harmless formatting from executable/renderer-specific markup.
    """
    return RAW_HTML_TAG_RX.search(str(value or ""))


def unsafe_visible_markup_match(value):
    """Return raw HTML or presentation/link/layout TeX not admitted by the AP core."""
    text = str(value or "")
    return RAW_HTML_TAG_RX.search(text) or UNSAFE_TEX_PRESENTATION_RX.search(text) or UNSAFE_TEX_LAYOUT_RX.search(text)


def canonical_field_name(value):
    """Normalize a mapping key before comparing it to a forbidden field name."""
    return re.sub(r"[\s_-]+", "_", normalize_visible_text(value).casefold()).strip("_")


def is_reason_code(value):
    return str(value or "").strip() in HOLD_REASON_CODES


def is_opaque_card_id(value):
    """True only for a non-semantic student-visible card identifier."""
    return bool(OPAQUE_CARD_ID_RX.fullmatch(str(value or "").strip()))


def is_opaque_prompt_id(value):
    """True only for a non-semantic student-visible prompt identifier."""
    return bool(OPAQUE_PROMPT_ID_RX.fullmatch(str(value or "").strip()))


def is_held_ref(value, card_id):
    """True only for ``<opaque-card-id>:<opaque-prompt-id>``.

    Binding the ref to the card stops a free-form opaque-looking label from
    smuggling an answer into student-draft front matter.
    """
    text, card = str(value or "").strip(), str(card_id or "").strip()
    if not is_opaque_card_id(card):
        return False
    prefix = card + ":"
    return bool(card and text.startswith(prefix) and is_opaque_prompt_id(text[len(prefix):]))
