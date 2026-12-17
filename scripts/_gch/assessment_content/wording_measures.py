"""The wording measures (v0.5 and v0.6): the wording parameter's grammar and gloss checks, and the sentence,
quotation, task and formula readings that the budgets and caps count.

Moved verbatim from scripts/_assessment_draft_content.py (CURR-HARNESS-V1-CODE-CLEANUP-001), which imports every
name defined here back, so callers keep reaching it there.
"""
from __future__ import annotations

import re

from _gch.assessment_content.text_terms import TYPOGRAPHY_MAP
from _gch.assessment_content.semantic_renderer import (
    WORDING_KEYS, WORDING_CAP_KEYS, WORDING_OPTIONAL_KEYS, WORDING_BUDGET_CORE_KEYS, WORDING_TASK_BUDGET_KEYS,
    WORDING_OPTIONAL_BUDGET_KEYS, WORDING_OPTIONAL_CAP_KEYS, WORDING_GLOSS_KEYS, ARITHMETIC_PATTERN_SCOPES)
from _gch.assessment_content.math_notation import MATH_TOKEN_RX


# =====================================================================================================
# THE WORDING MEASURES — budgets that warn, caps that refuse, watch lists that warn (v0.5 and v0.6)
# =====================================================================================================
# Selected ONLY by an anatomy that carries the `wording` parameter (CURR-ASSESSMENT-FORMULAS-WORDING-
# V01-001); an anatomy without it measures, warns and refuses nothing. A warning never refuses and
# never changes the page. The definitions, exactly:
#   * MEASURED PROSE is a question's own text blocks. Each text block of the setup (the item's
#     intro) is one setup paragraph; a part's prose is all of that part's text blocks together. A
#     text block's words come from its `text`, or from its runs joined as written with every formula
#     run counted as ONE word. Nothing else is measured: tables, formula tables, captions, code,
#     figures, lists, callouts, displayed formulas, alternative text, and the directions (which
#     keep their own limits).
#   * A WORD is a maximal run of non-space characters.
#   * A SENTENCE ends at '.', '?' or '!', optionally followed by closing quotation marks or a closing
#     parenthesis, when whitespace and then a capital letter, an opening parenthesis or an opening
#     quotation mark follow; and the end of every text block ends one. So a decimal point, "e.g."
#     before a lowercase word, and a formula's own punctuation never end a sentence.
#   * A TASK VERB is a word on the record's task_verbs list, in any case, that opens a clause: the
#     first word of a sentence, or a word right after ';', ':' or ',' and whitespace, or right after
#     the word "and" or "then". Task verbs are counted per part.
#   * A WATCH PHRASE matches its words in order, in any case, as whole words separated by
#     whitespace, anywhere in measured prose.
#   * An ARITHMETIC PATTERN matches the same way within ONE sentence of measured prose, where each
#     "..." stands for one to eight words.
# The v0.6 additions (CURR-ASSESSMENT-WORDING-TUNE-DEFAULT-V01-001) are OPTIONAL keys of `wording`.
# Each one that is absent leaves its rule exactly as above, so a record without them (v0.5)
# measures, warns, refuses and reports byte for byte as before:
#   * budgets.quote_words. A QUOTATION is the text between `` and '' inside one text block (the
#     marks the typography mapping gives curly quotation marks too). Its words are left out of the
#     part budget, which then counts the part's words outside its quotations, and every quotation,
#     wherever it stands, has this budget of its own. The part cap still counts every word.
#   * budgets.part_tasks, carried IN PLACE of part_task_verbs. A TASK is a task verb that opens a
#     clause (the rule above) or a QUESTION, a sentence that ends with '?' (a closing parenthesis or
#     quotation mark may follow); nothing inside a quotation is a task, because a quotation is a
#     claim the student reads, not an instruction. caps.part_tasks, which needs the budget, refuses a
#     part with more tasks than the cap.
#   * watch_glosses. Plain glosses the course notes themselves use beside a standard term, each with
#     its standard terms. A gloss warns only when none of its standard terms appears in the same
#     setup (all its paragraphs) or the same part; a gloss inside a watch phrase that already
#     warned there is not warned twice. Watch phrases and glosses may join two words with a hyphen
#     (precision-weighted); standard terms may also carry capitals (Type I error) and match in any
#     case.
#   * arithmetic_patterns_warn: unless_formula_printed. The arithmetic patterns stay quiet in a
#     setup or part that PRINTS A FORMULA (a displayed math block, a formula table, or a formula run
#     in a text block or a callout body that carries a relation: = < > <= >= != ~= approx sim
#     propto leq geq neq) and in every setup and part of a question that carries a formula table.
#     "always" is the rule above.
_WORDING_FORMULA_WORD = "X"
_WORDING_LIMIT_RANGE = (1, 400)
_WORDING_LIST_LIMIT = 200
_WORDING_ENTRY_LIMIT = 60
_WORDING_TERMS_LIMIT = 20
_WORDING_GAP = "..."
_SENTENCE_END_RX = re.compile(r"(?<=[.?!])(?:''|[\"')])*\s+(?=[A-Z(`\"])")
_WORDING_WORD_RX = re.compile(r"[a-z]+")
# a watch phrase or gloss: lowercase words separated by single spaces; since v0.6 a hyphen may join
# two lowercase words inside one (precision-weighted)
_WORDING_PHRASE_RX = re.compile(r"[a-z]+(?:-[a-z]+)*(?: [a-z]+(?:-[a-z]+)*)*")
# a standard term: the same, with capitals admitted (Type I error), matched in any case
_WORDING_TERM_RX = re.compile(r"[A-Za-z]+(?:-[A-Za-z]+)*(?: [A-Za-z]+(?:-[A-Za-z]+)*)*")
_WORDING_QUOTATION_RX = re.compile(r"``(.*?)''", re.S)
_WORDING_QUESTION_RX = re.compile(r"\?[)\"']*$")
_WORDING_RELATIONS = frozenset(("=", "<", ">", "<=", ">=", "!=", "~=", "approx", "sim", "propto",
                                "leq", "geq", "neq"))
_WORDING_TEXT_CALL_RX = re.compile(r"text\([^)]*\)")


def _wording_pattern_ok(pattern):
    """An arithmetic pattern: lowercase words and '...' gaps separated by single spaces, beginning
    and ending with a word, with no two gaps side by side."""
    tokens = pattern.split(" ")
    if any(not (t == _WORDING_GAP or _WORDING_WORD_RX.fullmatch(t)) for t in tokens):
        return False
    if tokens[0] == _WORDING_GAP or tokens[-1] == _WORDING_GAP:
        return False
    return all(not (a == _WORDING_GAP and b == _WORDING_GAP) for a, b in zip(tokens, tokens[1:]))


def _wording_limits_shape_ok(limits, core, choose_one, optional):
    """A group of limits carries every core key, exactly one of `choose_one` (when it names any),
    any of `optional`, and nothing else."""
    if not isinstance(limits, dict):
        return False
    have = set(limits)
    if not set(core) <= have or have - set(core) - set(choose_one) - set(optional):
        return False
    return not choose_one or len(have & set(choose_one)) == 1


def _wording_gloss_errors(glosses, phrases):
    """Everything wrong with the v0.6 `watch_glosses` list."""
    if not isinstance(glosses, list) or not (1 <= len(glosses) <= _WORDING_LIST_LIMIT):
        return ["wording watch_glosses must be a list of 1..%d entries" % _WORDING_LIST_LIMIT]
    errs, seen = [], []
    for entry in glosses:
        if not isinstance(entry, dict) or set(entry) != set(WORDING_GLOSS_KEYS):
            errs.append("wording watch_glosses entry %r must carry exactly %s"
                        % (entry, list(WORDING_GLOSS_KEYS)))
            continue
        gloss, terms = entry["gloss"], entry["standard_terms"]
        if not isinstance(gloss, str) or not (1 <= len(gloss) <= _WORDING_ENTRY_LIMIT) \
                or not _WORDING_PHRASE_RX.fullmatch(gloss):
            errs.append("wording watch_glosses gloss %r is not lowercase words separated by single "
                        "spaces (a hyphen may join two) of at most %d characters"
                        % (gloss, _WORDING_ENTRY_LIMIT))
        elif gloss in seen:
            errs.append("wording watch_glosses repeats the gloss %r" % gloss)
        elif isinstance(phrases, list) and gloss in phrases:
            errs.append("wording gloss %r is also a watch phrase; a phrase warns always and a "
                        "gloss only without its standard terms, so it cannot be both" % gloss)
        seen.append(gloss)
        if not isinstance(terms, list) or not (1 <= len(terms) <= _WORDING_TERMS_LIMIT):
            errs.append("wording watch_glosses entry %r must give 1..%d standard terms"
                        % (gloss, _WORDING_TERMS_LIMIT))
            continue
        if len(set(map(str, terms))) != len(terms):
            errs.append("wording watch_glosses entry %r repeats a standard term" % gloss)
        for term in terms:
            if not isinstance(term, str) or not (1 <= len(term) <= _WORDING_ENTRY_LIMIT) \
                    or not _WORDING_TERM_RX.fullmatch(term):
                errs.append("wording standard term %r is not words of letters separated by single "
                            "spaces (a hyphen may join two) of at most %d characters"
                            % (term, _WORDING_ENTRY_LIMIT))
    return errs


def wording_param_errors(wording):
    """Everything wrong with one `wording` parameter. Empty list = usable. Closed in both
    directions, like every other profile grammar here: the v0.5 keys are required, the v0.6 keys
    are optional, and nothing else is admitted."""
    if not isinstance(wording, dict):
        return ["wording is not a mapping"]
    have, want = set(wording), set(WORDING_KEYS)
    extra = have - want - set(WORDING_OPTIONAL_KEYS)
    if not want <= have or extra:
        return ["wording key set mismatch (missing %s, unknown %s); the grammar is closed"
                % (sorted(want - have), sorted(extra))]
    errs = []
    low, high = _WORDING_LIMIT_RANGE
    shapes = (("budgets", WORDING_BUDGET_CORE_KEYS, WORDING_TASK_BUDGET_KEYS,
               WORDING_OPTIONAL_BUDGET_KEYS),
              ("caps", WORDING_CAP_KEYS, (), WORDING_OPTIONAL_CAP_KEYS))
    for group, core, choose_one, optional in shapes:
        limits = wording[group]
        if not _wording_limits_shape_ok(limits, core, choose_one, optional):
            errs.append("wording %s must carry exactly %s%s%s" % (
                group, list(core),
                ", one of %s" % list(choose_one) if choose_one else "",
                ", and may carry %s" % list(optional) if optional else ""))
            continue
        for key in sorted(limits):
            value = limits[key]
            if isinstance(value, bool) or not isinstance(value, int) or not (low <= value <= high):
                errs.append("wording %s %s %r is outside the closed %d..%d range"
                            % (group, key, value, low, high))
    if not errs:
        if wording["caps"]["setup_words"] < wording["budgets"]["setup_paragraph_words"]:
            errs.append("wording caps setup_words is below the setup paragraph budget; a cap that "
                        "refuses what a budget admits contradicts it")
        if wording["caps"]["part_words"] < wording["budgets"]["part_words"]:
            errs.append("wording caps part_words is below the part budget; a cap that refuses what "
                        "a budget admits contradicts it")
        if "part_tasks" in wording["caps"]:
            if "part_tasks" not in wording["budgets"]:
                errs.append("wording caps part_tasks needs the budget part_tasks; a task cap counts "
                            "tasks, which a part_task_verbs budget does not")
            elif wording["caps"]["part_tasks"] < wording["budgets"]["part_tasks"]:
                errs.append("wording caps part_tasks is below the task budget; a cap that refuses "
                            "what a budget admits contradicts it")
    for key, admitted, form in (
            ("task_verbs", _WORDING_WORD_RX.fullmatch, "one lowercase word"),
            ("watch_phrases", _WORDING_PHRASE_RX.fullmatch,
             "lowercase words separated by single spaces (a hyphen may join two)"),
            ("arithmetic_patterns", _wording_pattern_ok,
             "lowercase words and '...' gaps separated by single spaces, starting and ending "
             "with a word")):
        values = wording[key]
        if not isinstance(values, list) or not (1 <= len(values) <= _WORDING_LIST_LIMIT):
            errs.append("wording %s must be a list of 1..%d entries" % (key, _WORDING_LIST_LIMIT))
            continue
        if len(set(map(str, values))) != len(values):
            errs.append("wording %s repeats an entry" % key)
        for value in values:
            if not isinstance(value, str) or not (1 <= len(value) <= _WORDING_ENTRY_LIMIT) \
                    or not admitted(value):
                errs.append("wording %s entry %r is not %s of at most %d characters"
                            % (key, value, form, _WORDING_ENTRY_LIMIT))
    if "watch_glosses" in wording:
        errs += _wording_gloss_errors(wording["watch_glosses"], wording["watch_phrases"])
    if "arithmetic_patterns_warn" in wording \
            and wording["arithmetic_patterns_warn"] not in ARITHMETIC_PATTERN_SCOPES:
        errs.append("wording arithmetic_patterns_warn %r is not one of %s"
                    % (wording["arithmetic_patterns_warn"], list(ARITHMETIC_PATTERN_SCOPES)))
    return errs


def _wording_text(block):
    """(prose, formulas) of one text block: its text, or its runs joined as written with each
    formula run as one stand-in word, after the same typography mapping student text receives."""
    if "text" in block:
        text, formulas = str(block.get("text") or ""), 0
    else:
        pieces, formulas = [], 0
        for run in block.get("runs") or []:
            if not isinstance(run, dict) or len(run) != 1:
                continue
            ((key, value),) = run.items()
            if key == "text":
                pieces.append(str(value or ""))
            else:
                pieces.append(_WORDING_FORMULA_WORD)
                formulas += 1
        text = "".join(pieces)
    for src, dst in TYPOGRAPHY_MAP.items():
        text = text.replace(src, dst)
    return text.strip(), formulas


def _wording_sentences(text):
    return [s.strip() for s in _SENTENCE_END_RX.split(text) if s.strip()]


def _wording_sentence_spans(text):
    """The (start, end) offsets of the pieces _wording_sentences returns, in the same order."""
    spans, start = [], 0
    for boundary in _SENTENCE_END_RX.finditer(text):
        spans.append((start, boundary.start()))
        start = boundary.end()
    spans.append((start, len(text)))
    return [(a, b) for a, b in spans if text[a:b].strip()]


def _wording_quotations(text):
    """The quotations of one measured text (v0.6): each `` ... '' span's words, in order."""
    return [match.group(1) for match in _WORDING_QUOTATION_RX.finditer(text)]


def _wording_without_quotations(text):
    """The text with every quotation, marks included, blanked to spaces, offsets kept."""
    return _WORDING_QUOTATION_RX.sub(lambda m: " " * len(m.group(0)), text)


def _wording_tasks(text, verb_rx):
    """The tasks of one measured text (v0.6), in order: each task verb that opens a clause, then
    "a question" for a sentence that ends with '?'; quotations are blanked first, so nothing inside
    one is a task."""
    blanked = _wording_without_quotations(text)
    tasks = []
    for start, end in _wording_sentence_spans(text):
        sentence = blanked[start:end].strip()
        if not sentence:
            continue
        tasks += [v.lower() for v in verb_rx.findall(sentence)]
        if _WORDING_QUESTION_RX.search(sentence):
            tasks.append("a question")
    return tasks


def _wording_phrase_rx(phrase):
    return re.compile(r"\b%s\b" % r"\s+".join(re.escape(w) for w in phrase.split(" ")), re.I)


def _wording_pattern_rx(pattern):
    tokens = pattern.split(" ")
    out = r"\b"
    for index, token in enumerate(tokens):
        if token == _WORDING_GAP:
            out += r"(?:\S+\s+){1,8}"
        else:
            out += re.escape(token) + (r"\s+" if index + 1 < len(tokens) else r"\b")
    return re.compile(out, re.I)


def _notation_has_relation(notation):
    """True when one formula notation carries a relation (=, <, approx, ...) outside text(...)."""
    notation = _WORDING_TEXT_CALL_RX.sub(" t ", str(notation or ""))
    pos = 0
    while pos < len(notation):
        match = MATH_TOKEN_RX.match(notation, pos)
        if not match or match.end() == pos:
            return False
        if match.group(1) in _WORDING_RELATIONS:
            return True
        pos = match.end()
    return False


def _wording_prints_formula(blocks):
    """True when these blocks print a formula (v0.6 arithmetic rule): a displayed math block, a
    formula table, or a formula run with a relation in a text block or a callout body."""
    def runs_relate(block):
        return any(isinstance(run, dict) and len(run) == 1 and "text" not in run
                   and _notation_has_relation(next(iter(run.values())))
                   for run in block.get("runs") or [])

    for block in blocks or []:
        if not isinstance(block, dict):
            continue
        kind = block.get("kind")
        if kind in ("math", "formulas"):
            return True
        if kind == "text" and "text" not in block and runs_relate(block):
            return True
        if kind == "callout" and any(isinstance(inner, dict) and inner.get("kind") == "text"
                                     and "text" not in inner and runs_relate(inner)
                                     for inner in block.get("body") or []):
            return True
    return False


def _wording_rule_lines(wording):
    """The plain statements of the v0.6 rules a `wording` parameter carries: none for v0.5."""
    budgets, caps = wording["budgets"], wording["caps"]
    lines = []
    if "quote_words" in budgets:
        lines.append("- a quotation is a claim set between `` and ''; its words are left out of "
                     "the part budget, the part cap still counts them, and each quotation has a "
                     "budget of %d words" % budgets["quote_words"])
    if "part_tasks" in budgets:
        lines.append("- a task is a listed verb that opens a clause, or a question (a sentence "
                     "ending with a question mark); nothing inside a quotation is a task")
    if wording.get("watch_glosses"):
        lines.append("- watch phrases always warn: %s"
                     % ", ".join('"%s"' % p for p in wording["watch_phrases"]))
        lines.append("- a plain gloss warns only when none of its standard terms is in the same "
                     "setup or part: %s"
                     % "; ".join('"%s" (%s)' % (g["gloss"], ", ".join(g["standard_terms"]))
                                 for g in wording["watch_glosses"]))
    if wording.get("arithmetic_patterns_warn") == "unless_formula_printed":
        lines.append("- instructions that spell out arithmetic warn, except in a setup or part "
                     "that prints a formula and in a question with a formula table")
    return lines


def _wording_part_summary(part):
    """One part's v0.6 summary: its words (and how many were quoted) and its tasks."""
    text = "(%s) %d word(s)" % (part["label"], part["words"])
    if part.get("quoted_words"):
        text += " of which %d quoted" % part["quoted_words"]
    if "tasks" in part:
        text += ", %d task(s)" % len(part["tasks"])
    return text
