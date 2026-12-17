"""The constrained mathematics translator and the transcription describer, which read the SAME closed notation:
tokens, the notation editions in force, the parser, translate_math, the describer, describe_math and
document_math_alternatives.

Moved verbatim from scripts/_assessment_draft_content.py (CURR-HARNESS-V1-CODE-CLEANUP-001), which imports every
name defined here back, so callers keep reaching it there.
"""
from __future__ import annotations

import contextvars
import functools
import re

import _key_free_draft_safety as kfree

from _gch.assessment_content.common import _refuse
from _gch.assessment_content.text_terms import (
    MATH_VOCABULARIES, COURSE_NOTATION_EDITIONS, _PRE_AUDIT_FIX, machine_term_match, student_text)


# =====================================================================================================
# THE CONSTRAINED MATHEMATICS TRANSLATOR — a closed token vocabulary, not a TeX passthrough
# =====================================================================================================


GREEK = ("alpha", "beta", "gamma", "delta", "epsilon", "theta", "lambda", "mu", "nu", "pi",
         "rho", "sigma", "tau", "phi", "chi", "psi", "omega")
UPPER_GREEK = ("Gamma", "Delta", "Theta", "Lambda", "Sigma", "Phi", "Psi", "Omega")
MATH_WORDS = {"inf": r"\infty", "pm": r"\pm", "times": r"\times", "cdot": r"\cdot",
              "sim": r"\sim", "approx": r"\approx", "propto": r"\propto", "to": r"\to",
              "dots": r"\dots", "cup": r"\cup", "cap": r"\cap", "geq": r"\geq", "leq": r"\leq",
              "neq": r"\neq", "subset": r"\subset", "in": r"\in"}
MATH_BARE_OPERATORS = ("P", "E")
MATH_ROMAN_OPERATORS = ("Var", "SD", "SE", "Cov", "Corr", "Bias", "MSE", "IQR", "CV")
MATH_LOG_LIKE = ("log", "ln", "exp", "min", "max", "sin", "cos", "tan")
MATH_BIG_OPERATORS = {"sum": r"\sum", "prod": r"\prod"}
MATH_FUNC_ONE = ("sqrt", "abs")
MATH_FUNC_TWO = ("frac", "binom")
MATH_DECORATIONS = {"bar": r"\bar", "hat": r"\hat", "tilde": r"\tilde"}
MATH_SIMPLE_OPS = {"+": "+", "-": "-", "=": "=", "<": "<", ">": ">", "/": "/", ",": ",",
                   "<=": r"\leq", ">=": r"\geq", "!=": r"\neq", "~=": r"\approx",
                   "->": r"\to", "*": r"\times", "|": r"\mid", ".": ".", "!": "!",
                   ";": ";", ":": ":"}

MATH_TOKEN_RX = re.compile(
    r"\s*(<=|>=|!=|~=|->|[0-9]+(?:\.[0-9]+)?|[A-Za-z]+|\^|_|\(|\)|\[|\]|[+\-=<>/,.*|!;:])")

# THE COURSE-NOTATION EDITION (v0.5, CURR-ASSESSMENT-FORMULAS-WORDING-V01-001). Selected ONLY by an
# anatomy whose `math_vocabulary` is course_notation. It ADDS two things and changes nothing in the
# closed core: nine upright abbreviations the course notes use, read aloud exactly as written (as SE
# is), and text(...), which sets a few words or a number inside a formula (MATH_TEXT_RULE: since
# addendum 01 a hyphen may join two letters or digits, as in p-value, and a comma may separate
# thousands, as in 100,000). Under the closed core neither exists, and each still refuses as an
# unknown token with the historical message. The course_notation_ranges_with_to edition (v0.6) has
# exactly the same additions and one rule more inside text(...): a hyphen between two digits
# refuses, so a range of numbers is written with "to" (MATH_TEXT_RULE_RANGES_WITH_TO).
MATH_COURSE_ABBREVIATIONS = ("RR", "OR", "NNT", "NNH", "RD", "PPV", "NPV", "CI", "df")
MATH_TEXT_ARGUMENT_LIMIT = 40
# What text(...) admits, stated once so every message that says so names the same rule.
MATH_TEXT_RULE = ("1 to %d characters: letters, digits and single spaces, a hyphen between two "
                  "letters or digits (p-value), and a comma only as a thousands separator "
                  "(100,000)" % MATH_TEXT_ARGUMENT_LIMIT)
# The same statement for the course_notation_ranges_with_to edition (v0.6), which differs in one
# rule: a hyphen never stands between two digits there, because a range is written with "to".
MATH_TEXT_RULE_RANGES_WITH_TO = (
    "1 to %d characters: letters, digits and single spaces, a hyphen between two letters or "
    "between a letter and a digit (p-value, COVID-19) but never between two digits (a range is "
    "written with \"to\", as in ages 18 to 24), and a comma only as a thousands separator "
    "(100,000)" % MATH_TEXT_ARGUMENT_LIMIT)
# What text(...) admits under each edition that has it, so every message states the rule in force.
MATH_TEXT_RULES = {"course_notation": MATH_TEXT_RULE,
                   "course_notation_ranges_with_to": MATH_TEXT_RULE_RANGES_WITH_TO}
_MATH_TEXT_DIGIT_HYPHEN_RX = re.compile(r"[0-9]-[0-9]")
_MATH_TEXT_OPEN_RX = re.compile(r"\s*text\(")
_MATH_TEXT_NESTED_RX = re.compile(r"(?<![A-Za-z])text\(")
# A maximal run of digits and commas; one that holds a comma must be a thousands-separated number.
_MATH_TEXT_DIGIT_COMMA_RUN_RX = re.compile(r"[0-9,]+")
_MATH_TEXT_THOUSANDS_RX = re.compile(r"[0-9]{1,3}(?:,[0-9]{3})+")

# HOW THE EDITION TRAVELS. The translator and the describer are reached through functions whose
# signatures existing tests replace — document_math_alternatives(document) and
# _Composer.math_alt_prefix(self, notation, what) — so the edition is NOT an argument. It is a
# context variable. The entry points that hold the anatomy (validate_document, build_document_tex,
# and the few callers that read formula alternatives after composition) set it for exactly the
# duration of their work and restore the earlier value on the way out, so it never outlives one
# call and is never shared between threads. Its default is the closed core: every caller that sets
# nothing, which is every caller that predates the edition, gets the historical behavior exactly.
_MATH_EDITION = contextvars.ContextVar("assessment_draft_math_edition", default="closed_core")


def math_edition_of(anatomy):
    """The mathematics edition one anatomy mapping selects: closed_core when it names none."""
    if not isinstance(anatomy, dict) or "math_vocabulary" not in anatomy:
        return "closed_core"
    edition = anatomy["math_vocabulary"]
    if edition not in MATH_VOCABULARIES:
        _refuse("math_vocabulary %r is not one of %s" % (edition, list(MATH_VOCABULARIES)))
    return edition


class math_edition_scope:
    """`with math_edition_scope(anatomy):` translates and describes under that anatomy's edition
    for the duration of the block, then restores whatever edition was in force before it."""

    def __init__(self, anatomy):
        self.edition = math_edition_of(anatomy)
        self._token = None

    def __enter__(self):
        self._token = _MATH_EDITION.set(self.edition)
        return self.edition

    def __exit__(self, *exc_info):
        _MATH_EDITION.reset(self._token)
        return False


def current_math_edition():
    """The edition in force for the current translation: closed_core unless a scope set one."""
    return _MATH_EDITION.get()


def _course_notation_in_force():
    """True when the edition in force carries the course notation's additions."""
    return _MATH_EDITION.get() in COURSE_NOTATION_EDITIONS


def current_math_text_rule():
    """The statement of what text(...) admits under the edition in force (MATH_TEXT_RULE under
    course_notation, MATH_TEXT_RULE_RANGES_WITH_TO under course_notation_ranges_with_to)."""
    return MATH_TEXT_RULES.get(_MATH_EDITION.get(), MATH_TEXT_RULE)


def _within_math_edition(anatomy_index):
    """Decorate an entry point whose argument at `anatomy_index` (or keyword `anatomy`) is the
    anatomy mapping, so everything it translates or describes uses that anatomy's edition."""
    def decorate(function):
        @functools.wraps(function)
        def scoped(*args, **kwargs):
            if "anatomy" in kwargs:
                anatomy = kwargs["anatomy"]
            else:
                anatomy = args[anatomy_index] if len(args) > anatomy_index else None
            with math_edition_scope(anatomy):
                return function(*args, **kwargs)
        return scoped
    return decorate


class _TextToken(str):
    """One text(...) span of the course-notation edition, carried as ONE token. The string is the
    span as written. `words` is its validated argument exactly as written, which the page sets
    inside \\text{...}. `spoken` is the same words as the alternative reads them: each hyphen read
    as a space and each thousands separator dropped (p-value is read "p value", 100,000 is read
    "100000"), so the reading stays inside the transcription alphabet. `joined` is the words with
    their hyphens removed (ru-bric is "rubric"), the reading the screens add so that a hyphen
    cannot carry a word past them. A span is never a single letter, so the spelling guard does not
    count its letters."""

    def __new__(cls, span, words):
        token = str.__new__(cls, span)
        token.words = words
        token.spoken = words.replace("-", " ").replace(",", "")
        token.joined = words.replace("-", "")
        return token


def _text_token(notation, opened, what):
    """Validate the text(...) span that `opened` matched and return (token, end position).

    The argument is MATH_TEXT_RULE: 1 to 40 characters counted as written, of ASCII letters,
    digits and single spaces with no leading or trailing space, plus a hyphen with a letter or
    digit on each side and a comma that separates thousands. Every maximal run of digits and
    commas that holds a comma must be 1 to 3 digits followed by groups of a comma and exactly 3
    digits (1,000, 100,000, 2,500,000). Each other form refuses by name: an empty argument, a
    nested call, any other character, a hyphen at either end, beside a space or beside another
    hyphen (two hyphens print as a dash, so the page would not show what was written), and a comma
    anywhere else. A hyphen beside a comma always leaves that comma outside a thousands group, so
    the comma's refusal names it. The argument then passes the student-text gates as written (the
    key-free and machine-vocabulary screens included), and those two screens again as it is read
    aloud and with its hyphens removed, so a hyphen cannot carry a word past them.

    Under the course_notation_ranges_with_to edition (v0.6) the rule is
    MATH_TEXT_RULE_RANGES_WITH_TO: the same, except that a hyphen with a digit on both sides
    refuses by name (text(ages 18-24), text(1,000-2,000)), with a message saying to write the range
    with "to". A hyphen beside a letter stays admitted (COVID-19, 100,000-person). That check runs
    after the other hyphen checks and before the comma check, so a range written with thousands
    separators is named as a range. Every message states the rule of the edition in force."""
    rule = current_math_text_rule()
    ranges_with_to = _MATH_EDITION.get() == "course_notation_ranges_with_to"
    joins = ("joins two letters, or a letter and a digit, as in p-value or COVID-19"
             if ranges_with_to else "joins two letters or digits, as in p-value")
    start = opened.end()
    close = notation.find(")", start)
    if close < 0:
        _refuse("%s opens text( without closing it; text(...) takes %s inside its parentheses"
                % (what, rule))
    argument = notation[start:close]
    if not argument:
        _refuse("%s uses text() with an empty argument; text(...) takes %s"
                % (what, rule))
    if _MATH_TEXT_NESTED_RX.search(argument):
        _refuse("%s nests text(...) inside text(...); text(...) takes %s, and no call inside it"
                % (what, rule))
    for ch in argument:
        if not (ch in " -," or (ch.isascii() and ch.isalnum())):
            _refuse("%s text(...) argument carries %r, which text(...) does not admit; its "
                    "argument is %s" % (what, ch, rule))
    if argument != argument.strip():
        _refuse("%s text(...) argument %r starts or ends with a space; text(...) takes words "
                "with no leading or trailing space" % (what, argument))
    if "  " in argument:
        _refuse("%s text(...) argument %r carries a double space; words in text(...) are "
                "separated by single spaces" % (what, argument))
    if argument.startswith("-") or argument.endswith("-"):
        _refuse("%s text(...) argument %r starts or ends with a hyphen; a hyphen in text(...) %s"
                % (what, argument, joins))
    if " -" in argument or "- " in argument:
        _refuse("%s text(...) argument %r sets a hyphen beside a space; a hyphen in text(...) "
                "%s, and a minus sign is written outside text(...)" % (what, argument, joins))
    if "--" in argument:
        _refuse("%s text(...) argument %r sets two hyphens side by side, which print as a dash; "
                "a hyphen in text(...) %s" % (what, argument, joins))
    if ranges_with_to:
        between = _MATH_TEXT_DIGIT_HYPHEN_RX.search(argument)
        if between:
            _refuse("%s text(...) argument %r sets a hyphen between two digits (%r), which would be "
                    "read aloud as two separate numbers; write a range of numbers with \"to\", as "
                    "in text(ages 18 to 24), and keep the hyphen for words such as p-value or "
                    "COVID-19" % (what, argument, between.group(0)))
    for run in _MATH_TEXT_DIGIT_COMMA_RUN_RX.finditer(argument):
        if "," in run.group(0) and not _MATH_TEXT_THOUSANDS_RX.fullmatch(run.group(0)):
            _refuse("%s text(...) argument %r carries a comma that is not a thousands separator "
                    "(%r); a comma in text(...) only separates groups of three digits, as in "
                    "100,000" % (what, argument, run.group(0)))
    if len(argument) > MATH_TEXT_ARGUMENT_LIMIT:
        _refuse("%s text(...) argument exceeds %d characters"
                % (what, MATH_TEXT_ARGUMENT_LIMIT))
    student_text(argument, "%s text(...) argument" % what, limit=MATH_TEXT_ARGUMENT_LIMIT)
    token = _TextToken(notation[opened.start():close + 1].strip(), argument)
    for label, reading in (("read aloud", token.spoken),
                           ("with its hyphens removed", token.joined)):
        hit = kfree.forbidden_match(reading)
        if hit:
            _refuse("%s text(...) argument %r reads %r %s, which carries key/answer/logistics "
                    "vocabulary (%r); its words are screened as written, as read aloud and with "
                    "their hyphens removed" % (what, argument, reading, label, hit.group(0)))
        hit = machine_term_match(reading)
        if hit:
            _refuse("%s text(...) argument %r reads %r %s, which carries machine vocabulary (%r); "
                    "its words are screened as written, as read aloud and with their hyphens "
                    "removed" % (what, argument, reading, label, hit.group(0)))
    return token, close + 1


def _math_tokens(notation, what):
    course = _course_notation_in_force()
    pos, out = 0, []
    while pos < len(notation):
        if course:
            opened = _MATH_TEXT_OPEN_RX.match(notation, pos)
            if opened:
                token, pos = _text_token(notation, opened, what)
                out.append(token)
                continue
        m = MATH_TOKEN_RX.match(notation, pos)
        if not m or m.end() == pos:
            tail = notation[pos:].strip()
            if not tail:
                break
            _refuse("%s carries unsupported mathematics character %r; the vocabulary is closed"
                    % (what, tail[0]))
        out.append(m.group(1))
        pos = m.end()
    return out


def _spelling_guard(tokens, what):
    run = 0
    for tok in tokens:
        if len(tok) == 1 and tok.isalpha():
            run += 1
            if run > 3:
                _refuse("%s juxtaposes more than three bare single letters; contiguous glyphs "
                        "could spell a word past the lexicons, so the run is refused" % what)
        else:
            run = 0


def _script_star(parser, tok):
    """Whether the script argument just taken is the critical-value STAR: a bare `*` (z^*) or a
    group holding nothing but `*` (z^(*)). In a superscript or subscript the star is the
    asterisk of a critical value, printed \\ast and read "star", never the multiplication sign
    `*` is everywhere else (a * b stays a times b). Consumes the group's `*` and `)` when it is
    one. Shared by the translator and the describer so both accept exactly the same notation.

    Inside pre_audit_fix_composition there is no script star: `*` is the multiplication sign in a
    script too, as it was before CURR-HARNESS-V1-AUDIT-FIX-001, so z^(*) composes to z^{\\times}
    and reads "times" again, and z^* refuses as it did."""
    if _PRE_AUDIT_FIX.get():
        return False
    if tok == "*":
        return True
    if tok == "(" and parser.peek() == "*" and parser.pos + 1 < len(parser.tokens) \
            and parser.tokens[parser.pos + 1] == ")":
        parser.pos += 2
        return True
    return False


def _refuse_second_script(scripted, index, tok, what):
    """One symbol takes at most one subscript and one superscript. A second of the same kind
    (x_1_2, x^2^3) is refused in plain words here, before TeX would stop on a double script."""
    seen = scripted.setdefault(index, set())
    if tok in seen:
        if tok == "_":
            _refuse("%s gives one symbol a second subscript; a symbol takes one subscript, so "
                    "write the whole index as one group, as in x_(12), or put the first in "
                    "parentheses, as in (x_1)_2" % what)
        _refuse("%s gives one symbol a second superscript; a symbol takes one superscript, so "
                "write a power of a power as one group, as in x^(2^3), or put the first in "
                "parentheses, as in (x^2)^3" % what)
    seen.add(tok)


class _MathParser:
    """Recursive-descent translator over the closed token stream."""

    def __init__(self, tokens, what):
        self.tokens = tokens
        self.pos = 0
        self.what = what

    def peek(self):
        return self.tokens[self.pos] if self.pos < len(self.tokens) else None

    def take(self):
        tok = self.peek()
        if tok is None:
            _refuse("%s ends mid-expression; the notation is incomplete" % self.what)
        self.pos += 1
        return tok

    def name(self, tok):
        """One alphabetic token -> TeX, or a refusal. The vocabulary is closed."""
        for base, deco in (("bar", None), ("hat", None), ("tilde", None)):
            if tok.endswith(base) and len(tok) > len(base):
                stem = tok[: -len(base)]
                if len(stem) == 1 and stem.isalpha():
                    return "%s{%s}" % (MATH_DECORATIONS[base], stem)
                if stem in GREEK:
                    return "%s{\\%s}" % (MATH_DECORATIONS[base], stem)
        if tok in GREEK or tok in UPPER_GREEK:
            return "\\" + tok
        if tok in MATH_WORDS:
            return MATH_WORDS[tok]
        if tok in MATH_BARE_OPERATORS:
            return tok
        if tok in MATH_ROMAN_OPERATORS:
            return r"\mathrm{%s}" % tok
        if tok in MATH_LOG_LIKE:
            return "\\" + tok
        if tok in MATH_BIG_OPERATORS:
            return MATH_BIG_OPERATORS[tok]
        if len(tok) == 1 and tok.isalpha():
            return tok
        if _course_notation_in_force():
            _course_name_refusals(tok, self.what)
            if tok in MATH_COURSE_ABBREVIATIONS:
                return r"\mathrm{%s}" % tok
        _refuse("%s uses unknown mathematics token %r; the vocabulary is closed" % (self.what, tok))

    def group(self):
        """One bracketed or atomic unit, for _/^ arguments and function calls."""
        tok = self.take()
        if _script_star(self, tok):
            return r"\ast"
        if tok == "(":
            inner = self.sequence(stop=(")",))
            if self.peek() != ")":
                _refuse("%s has an unclosed parenthesis" % self.what)
            self.take()
            return inner
        if re.fullmatch(r"[0-9]+(?:\.[0-9]+)?", tok):
            return tok
        if tok.isalpha():
            if tok in MATH_FUNC_ONE or tok in MATH_FUNC_TWO:
                return self.call(tok)
            return self.name(tok)
        if isinstance(tok, _TextToken):
            return r"\text{%s}" % tok.words
        _refuse("%s expected a value after '_'/'^' but found %r" % (self.what, tok))

    def call(self, fname):
        if self.peek() != "(":
            _refuse("%s function %s needs parenthesized arguments" % (self.what, fname))
        self.take()
        args, current = [], []
        depth = 0
        while True:
            tok = self.peek()
            if tok is None:
                _refuse("%s has an unclosed %s(...)" % (self.what, fname))
            if tok == "(":
                depth += 1
            if tok == ")":
                if depth == 0:
                    self.take()
                    args.append(self.render_subsequence(current))
                    break
                depth -= 1
            if tok == "," and depth == 0:
                self.take()
                args.append(self.render_subsequence(current))
                current = []
                continue
            current.append(self.take())
        args = [a for a in args]
        if any(not a.strip() for a in args):
            _refuse("%s function %s has an empty argument" % (self.what, fname))
        if fname in MATH_FUNC_ONE:
            if len(args) != 1:
                _refuse("%s function %s takes exactly one argument" % (self.what, fname))
            return r"\sqrt{%s}" % args[0] if fname == "sqrt" else r"\left|%s\right|" % args[0]
        if len(args) != 2:
            _refuse("%s function %s takes exactly two arguments" % (self.what, fname))
        return "\\%s{%s}{%s}" % (fname, args[0], args[1])

    def render_subsequence(self, tokens):
        sub = _MathParser(tokens, self.what)
        out = sub.sequence()
        if sub.peek() is not None:
            _refuse("%s has an unbalanced argument list" % self.what)
        return out

    def sequence(self, stop=()):
        parts = []
        scripted = {}   # part index -> the script kinds that part already carries
        while True:
            tok = self.peek()
            if tok is None or tok in stop:
                break
            self.take()
            if tok == "(":
                inner = self.sequence(stop=(")",))
                if self.peek() != ")":
                    _refuse("%s has an unclosed parenthesis" % self.what)
                self.take()
                parts.append(r"\left(%s\right)" % inner)
            elif tok == ")":
                _refuse("%s has an unmatched closing parenthesis" % self.what)
            elif tok in ("[", "]"):
                _refuse("%s uses square brackets; parentheses are the closed grouping form" % self.what)
            elif tok in ("_", "^"):
                if not parts:
                    _refuse("%s starts with %r; a base is required" % (self.what, tok))
                _refuse_second_script(scripted, len(parts) - 1, tok, self.what)
                arg = self.group()
                parts[-1] = "%s%s{%s}" % (parts[-1], tok, arg)
            elif re.fullmatch(r"[0-9]+(?:\.[0-9]+)?", tok):
                parts.append(tok)
            elif tok in MATH_SIMPLE_OPS:
                parts.append(MATH_SIMPLE_OPS[tok])
            elif tok.isalpha():
                if tok in MATH_FUNC_ONE or tok in MATH_FUNC_TWO:
                    parts.append(self.call(tok))
                else:
                    parts.append(self.name(tok))
            elif isinstance(tok, _TextToken):
                parts.append(r"\text{%s}" % tok.words)
            else:
                _refuse("%s uses unsupported mathematics token %r" % (self.what, tok))
        return " ".join(parts)


def _course_name_refusals(tok, what):
    """Under the course notation, the two near-misses of its additions refuse BY NAME: a bare
    `text` without its parenthesized words, and an abbreviation written in the wrong case (so a
    lowercase `or` is never read as the odds ratio, and stays refused)."""
    if tok == "text":
        _refuse("%s uses text without its parenthesized words; under the course notation "
                "text(...) takes %s, written with no space before the parenthesis"
                % (what, current_math_text_rule()))
    folded = [a for a in MATH_COURSE_ABBREVIATIONS if a.lower() == tok.lower() and a != tok]
    if folded:
        _refuse("%s uses %r, which the course notation does not admit; its abbreviation is written "
                "%r exactly" % (what, tok, folded[0]))


def _printed_reading(tokens, keep_scripts=True, join_hyphens=False):
    """The formula as a reader SEES it, as one string: tokens set side by side as math mode sets
    them (no spaces between tokens), with each text(...) replaced by its words as written,
    hyphens and thousands separators included. With keep_scripts False, every subscript and
    superscript and its argument are dropped, so a word whose label sits in an index
    (text(answer)_(1) = 42) is still read with what follows it. With join_hyphens True, the
    hyphens inside each text(...) are removed (a minus sign between tokens stays), so a word split
    by a hyphen (text(an-swer) = 42) is read whole; the key-free screen alone reads a hyphen as a
    space and would see two words."""
    pieces, index = [], 0
    while index < len(tokens):
        tok = tokens[index]
        if not keep_scripts and tok in ("_", "^"):
            index += 1
            if index < len(tokens) and tokens[index] == "(":
                depth = 0
                while index < len(tokens):
                    if tokens[index] == "(":
                        depth += 1
                    elif tokens[index] == ")":
                        depth -= 1
                        if depth == 0:
                            index += 1
                            break
                    index += 1
            else:
                index += 1
            continue
        if isinstance(tok, _TextToken):
            pieces.append(tok.joined if join_hyphens else tok.words)
        else:
            pieces.append(str(tok))
        index += 1
    return "".join(pieces)


def _screen_formula_in_context(tokens, what):
    """THE CONTEXT CHECK of the course notation. Each word of a text(...) is screened alone when it
    is tokenized; here the WHOLE formula is screened, so words that are harmless alone but not
    together refuse: text(answer) = 42 reads "answer=42" on the page and "answer equals 42" aloud.
    Five readings pass the key-free and machine-vocabulary screens: the spoken alternative (each
    hyphen read as a space, each thousands separator dropped), the formula as printed, the formula
    as printed without its subscripts and superscripts, and each printed reading again with the
    hyphens inside its text(...) words removed, so text(an-swer) = 42 and text(an-sw) text(er) = 42
    read "answer=42" as well."""
    readings = (("read aloud", _MathDescriber(tokens, what).sequence()),
                ("as printed", _printed_reading(tokens, keep_scripts=True)),
                ("as printed without its indices", _printed_reading(tokens, keep_scripts=False)),
                ("as printed with the hyphens in its words removed",
                 _printed_reading(tokens, keep_scripts=True, join_hyphens=True)),
                ("as printed without its indices and with the hyphens in its words removed",
                 _printed_reading(tokens, keep_scripts=False, join_hyphens=True)))
    for label, reading in readings:
        hit = kfree.forbidden_match(reading)
        if hit:
            _refuse("%s reads %r %s, which carries key/answer/logistics vocabulary (%r); a formula "
                    "is screened as a whole, not only word by word" % (what, reading, label,
                                                                       hit.group(0)))
        hit = machine_term_match(reading)
        if hit:
            _refuse("%s reads %r %s, which carries machine vocabulary (%r); a formula is screened "
                    "as a whole, not only word by word" % (what, reading, label, hit.group(0)))


def translate_math(notation, what):
    """Plain constrained notation -> TeX math, or a controlled refusal. The vocabulary is closed."""
    if not isinstance(notation, str) or not notation.strip():
        _refuse("%s mathematics notation is empty or not text" % what)
    text = notation.strip()
    if len(text) > 300:
        _refuse("%s mathematics notation exceeds 300 characters" % what)
    hit = machine_term_match(text)
    if hit:
        _refuse("%s mathematics notation carries machine vocabulary (%r)" % (what, hit.group(0)))
    hit = kfree.forbidden_match(text)
    if hit:
        _refuse("%s mathematics notation carries key/answer vocabulary (%r)" % (what, hit.group(0)))
    tokens = _math_tokens(text, what)
    if not tokens:
        _refuse("%s mathematics notation is empty after tokenization" % what)
    _spelling_guard(tokens, what)
    parser = _MathParser(tokens, what)
    out = parser.sequence()
    if parser.peek() is not None:
        _refuse("%s has an unmatched closing parenthesis" % what)
    if _course_notation_in_force():
        _screen_formula_in_context(tokens, what)
    return out


# =====================================================================================================
# THE TRANSCRIPTION DESCRIBER — the SAME closed notation, read aloud instead of set in type
# =====================================================================================================
# Why a second walk rather than one shared tree. The translator above decides the PRINTED
# equation, and its output is bound by every existing plan, receipt and byte-identity fixture. A
# describer that shares its recursion would put the printed mathematics one refactor away from
# changing, so this walks the same VALIDATED token stream separately and the printed bytes are
# untouched by construction. `describe_math` translates first and discards the TeX, so a notation
# this accepts is exactly a notation `translate_math` accepts — the closed vocabulary keeps ONE
# rejection behavior, and nothing here can widen or narrow it.
#
# The words are the accessibility field's own: MathSpeak's start/end delimiters for fractions,
# roots and absolute values, its "superscript ... baseline" and "subscript ... baseline" form, and
# its "upper X" for a capital identifier. No term is invented here.
#
# WHAT A TRANSCRIPTION IS NOT. It is a mechanical reading of the notation the author already
# wrote. It resolves no meaning the notation does not carry: `|` is transcribed as the symbol it
# is, not as "given", because the same glyph is a conditional bar, a set-builder bar, and a
# delimiter, and choosing one would be this file inventing mathematics.
_DESCRIBE_GREEK_UPPER = {name: "upper %s" % name for name in UPPER_GREEK}
_DESCRIBE_WORDS = {
    "inf": "infinity", "pm": "plus or minus", "times": "times", "cdot": "times",
    "sim": "tilde", "approx": "is approximately equal to", "propto": "is proportional to",
    "to": "goes to", "dots": "and so on", "cup": "union", "cap": "intersection",
    "geq": "is greater than or equal to", "leq": "is less than or equal to",
    "neq": "is not equal to", "subset": "is a subset of", "in": "is in",
}
_DESCRIBE_SIMPLE_OPS = {
    "+": "plus", "-": "minus", "=": "equals", "<": "is less than", ">": "is greater than",
    "/": "divided by", ",": "comma", "<=": "is less than or equal to",
    ">=": "is greater than or equal to", "!=": "is not equal to",
    "~=": "is approximately equal to", "->": "goes to", "*": "times",
    # the glyph, not a reading of it: this notation does not encode which bar it is
    "|": "vertical bar", ".": "period", "!": "factorial", ";": "semicolon", ":": "colon",
}
_DESCRIBE_BIG_OPERATORS = {"sum": "summation", "prod": "product"}
_DESCRIBE_LOG_LIKE = {"log": "log", "ln": "natural log", "exp": "exp", "min": "minimum",
                      "max": "maximum", "sin": "sine", "cos": "cosine", "tan": "tangent"}
_DESCRIBE_DECORATIONS = {"bar": "bar", "hat": "hat", "tilde": "tilde"}
# Every transcription reaches a PDF string and is read aloud. Restricting the OUTPUT alphabet to
# letters, digits, spaces and the decimal point is what makes that safe end to end: nothing in a
# transcription can carry TeX syntax, a brace, a backslash, or a PDF string delimiter, so no
# escaping question exists anywhere downstream. The check below is an assertion about this
# module's own vocabulary tables, not a sanitizer that quietly drops characters.
_DESCRIBE_ALPHABET_RX = re.compile(r"[A-Za-z0-9][A-Za-z0-9 .]*")


class _MathDescriber:
    """Recursive-descent transcription over the closed token stream, mirroring _MathParser."""

    def __init__(self, tokens, what):
        self.tokens = tokens
        self.pos = 0
        self.what = what

    def peek(self):
        return self.tokens[self.pos] if self.pos < len(self.tokens) else None

    def take(self):
        tok = self.peek()
        if tok is None:
            _refuse("%s ends mid-expression; the notation is incomplete" % self.what)
        self.pos += 1
        return tok

    def name(self, tok):
        """One alphabetic token -> words, plus what KIND of thing it is.

        The kind is what lets bounds read as bounds and arguments read as arguments: a big
        operator takes `from`/`to`, and an operator name directly applied to a parenthesized
        group takes `of`."""
        for base in ("bar", "hat", "tilde"):
            if tok.endswith(base) and len(tok) > len(base):
                stem = tok[: -len(base)]
                if len(stem) == 1 and stem.isalpha():
                    return "%s %s" % (self.letter(stem), _DESCRIBE_DECORATIONS[base]), "plain"
                if stem in GREEK:
                    return "%s %s" % (stem, _DESCRIBE_DECORATIONS[base]), "plain"
        if tok in GREEK:
            return tok, "plain"
        if tok in UPPER_GREEK:
            return _DESCRIBE_GREEK_UPPER[tok], "plain"
        if tok in MATH_WORDS:
            return _DESCRIBE_WORDS[tok], "plain"
        if tok in MATH_BARE_OPERATORS:
            return self.letter(tok), "operator"
        if tok in MATH_ROMAN_OPERATORS:
            # read exactly as written: SE, IQR and MSE are names, and their case is the meaning
            return tok, "operator"
        if tok in MATH_LOG_LIKE:
            return _DESCRIBE_LOG_LIKE[tok], "operator"
        if tok in MATH_BIG_OPERATORS:
            return _DESCRIBE_BIG_OPERATORS[tok], "bigop"
        if len(tok) == 1 and tok.isalpha():
            return self.letter(tok), "plain"
        if _course_notation_in_force():
            _course_name_refusals(tok, self.what)
            if tok in MATH_COURSE_ABBREVIATIONS:
                # read exactly as written, as SE is; each names a quantity rather than an
                # operation, so a parenthesized group after one is read as a group, not "of"
                return tok, "plain"
        _refuse("%s uses unknown mathematics token %r; the vocabulary is closed" % (self.what, tok))

    @staticmethod
    def letter(tok):
        """One identifier letter. Case is preserved because case is meaning: N is not n."""
        return ("upper %s" % tok) if tok.isupper() else tok

    def group(self):
        """One bracketed or atomic unit, for _/^ arguments and function calls.

        A parenthesized subscript or argument reads as its CONTENTS: `x_(i)` is x subscript i,
        and announcing parentheses that exist only to delimit the index would be noise."""
        tok = self.take()
        if _script_star(self, tok):
            # the critical-value star, read as the symbol it is: "z superscript star baseline"
            return "star"
        if tok == "(":
            inner = self.sequence(stop=(")",))
            if self.peek() != ")":
                _refuse("%s has an unclosed parenthesis" % self.what)
            self.take()
            return inner
        if re.fullmatch(r"[0-9]+(?:\.[0-9]+)?", tok):
            return tok
        if tok.isalpha():
            if tok in MATH_FUNC_ONE or tok in MATH_FUNC_TWO:
                return self.call(tok)
            return self.name(tok)[0]
        if isinstance(tok, _TextToken):
            return tok.spoken
        _refuse("%s expected a value after '_'/'^' but found %r" % (self.what, tok))

    def call(self, fname):
        if self.peek() != "(":
            _refuse("%s function %s needs parenthesized arguments" % (self.what, fname))
        self.take()
        args, current = [], []
        depth = 0
        while True:
            tok = self.peek()
            if tok is None:
                _refuse("%s has an unclosed %s(...)" % (self.what, fname))
            if tok == "(":
                depth += 1
            if tok == ")":
                if depth == 0:
                    self.take()
                    args.append(self.render_subsequence(current))
                    break
                depth -= 1
            if tok == "," and depth == 0:
                self.take()
                args.append(self.render_subsequence(current))
                current = []
                continue
            current.append(self.take())
        if any(not a.strip() for a in args):
            _refuse("%s function %s has an empty argument" % (self.what, fname))
        # Start/end delimiters, not bare prepositions: "start fraction a over b end fraction"
        # cannot be misheard where "the fraction a over b plus c" leaves the denominator's extent
        # to the listener. This is the scope preservation the printed \frac{}{} carries visually.
        if fname == "sqrt":
            if len(args) != 1:
                _refuse("%s function %s takes exactly one argument" % (self.what, fname))
            return "start root %s end root" % args[0]
        if fname == "abs":
            if len(args) != 1:
                _refuse("%s function %s takes exactly one argument" % (self.what, fname))
            return "start absolute value %s end absolute value" % args[0]
        if len(args) != 2:
            _refuse("%s function %s takes exactly two arguments" % (self.what, fname))
        if fname == "frac":
            return "start fraction %s over %s end fraction" % (args[0], args[1])
        return "start binomial %s choose %s end binomial" % (args[0], args[1])

    def render_subsequence(self, tokens):
        sub = _MathDescriber(tokens, self.what)
        out = sub.sequence()
        if sub.peek() is not None:
            _refuse("%s has an unbalanced argument list" % self.what)
        return out

    def sequence(self, stop=()):
        parts, kinds = [], []
        while True:
            tok = self.peek()
            if tok is None or tok in stop:
                break
            self.take()
            if tok == "(":
                inner = self.sequence(stop=(")",))
                if self.peek() != ")":
                    _refuse("%s has an unclosed parenthesis" % self.what)
                self.take()
                grouped = "left parenthesis %s right parenthesis" % inner
                if kinds and kinds[-1] == "operator":
                    # a function applied to its argument: "upper P of left parenthesis ..."
                    parts[-1] = "%s of %s" % (parts[-1], grouped)
                    kinds[-1] = "plain"
                else:
                    parts.append(grouped)
                    kinds.append("plain")
            elif tok == ")":
                _refuse("%s has an unmatched closing parenthesis" % self.what)
            elif tok in ("[", "]"):
                _refuse("%s uses square brackets; parentheses are the closed grouping form"
                        % self.what)
            elif tok in ("_", "^"):
                if not parts:
                    _refuse("%s starts with %r; a base is required" % (self.what, tok))
                arg = self.group()
                if kinds[-1] == "bigop":
                    # Return explicitly to the baseline after EACH bound. Without that
                    # boundary, sum_(i=1)^(n) x y and sum_(i=1)^(n x) y have identical
                    # transcriptions even though their upper limits differ.
                    parts[-1] = "%s %s %s baseline" % (
                        parts[-1], "from" if tok == "_" else "to", arg)
                else:
                    word = "subscript" if tok == "_" else "superscript"
                    parts[-1] = "%s %s %s baseline" % (parts[-1], word, arg)
                    kinds[-1] = "plain"
            elif re.fullmatch(r"[0-9]+(?:\.[0-9]+)?", tok):
                parts.append(tok)
                kinds.append("plain")
            elif tok in MATH_SIMPLE_OPS:
                parts.append(_DESCRIBE_SIMPLE_OPS[tok])
                kinds.append("plain")
            elif tok.isalpha():
                if tok in MATH_FUNC_ONE or tok in MATH_FUNC_TWO:
                    parts.append(self.call(tok))
                    kinds.append("plain")
                else:
                    words, kind = self.name(tok)
                    parts.append(words)
                    kinds.append(kind)
            elif isinstance(tok, _TextToken):
                parts.append(tok.spoken)
                kinds.append("plain")
            else:
                _refuse("%s uses unsupported mathematics token %r" % (self.what, tok))
        return " ".join(parts)


def describe_math(notation, what):
    """Plain constrained notation -> a readable transcription, or the SAME controlled refusal.

    Derived from the author's validated notation, never from the generated TeX and never from any
    prose around it. `translate_math` runs first and its output is discarded: that is what keeps
    one rejection behavior for the closed vocabulary instead of two that can drift apart."""
    translate_math(notation, what)
    tokens = _math_tokens(str(notation).strip(), what)
    described = _MathDescriber(tokens, what).sequence()
    if not described.strip():
        _refuse("%s produced an empty transcription" % what)
    # The generated string is accessibility-visible, so the ordinary content screens apply to it
    # exactly as they apply to any other student-facing text. The notation was screened before it
    # was translated; this screens what a reader will actually HEAR, which is different text.
    hit = machine_term_match(described)
    if hit:
        _refuse("%s transcription carries machine vocabulary (%r)" % (what, hit.group(0)))
    hit = kfree.forbidden_match(described)
    if hit:
        _refuse("%s transcription carries key/answer vocabulary (%r)" % (what, hit.group(0)))
    if not _DESCRIBE_ALPHABET_RX.fullmatch(described):
        _refuse("%s transcription leaves the closed transcription alphabet (%r); a description "
                "that reaches a PDF string carries letters, digits, spaces and decimal points "
                "and nothing else" % (what, described))
    return described


def document_math_alternatives(document):
    """Every (notation, transcription) pair one document emits, in EMISSION ORDER.

    The order is the composer's order and is asserted against it at composition time, so the
    package checker can recompute this list from the frozen source and line it up against the
    Formula elements read back out of the rendered PDF. Three seams carry mathematics in every
    document — a math run inside a text block, a display-math block, and a table cell — and two
    more exist only where the anatomy admits them (v0.5): a math run inside a callout body, and a
    formula-table row. All five are here, in reading order. A document of an older structure can
    carry neither of the last two (validation refuses them), so its list is unchanged. The
    edition the descriptions are read in is the one the caller's scope set (see
    math_edition_scope); this signature deliberately carries none."""
    pairs = []

    def runs_of(runs, what):
        for run in runs or []:
            if not isinstance(run, dict) or len(run) != 1:
                continue
            ((key, value),) = run.items()
            if key != "text":
                pairs.append((value, describe_math(value, what)))

    def blocks_of(container):
        for block in container or []:
            if not isinstance(block, dict):
                continue
            kind = block.get("kind")
            if kind == "text" and "text" not in block:
                runs_of(block.get("runs"), "run")
            elif kind == "math":
                pairs.append((block["notation"],
                              describe_math(block["notation"], "display math")))
            elif kind == "table":
                for row in block.get("rows") or []:
                    for cell in row or []:
                        if isinstance(cell, dict):
                            pairs.append((cell["math"],
                                          describe_math(cell["math"], "table cell")))
            elif kind == "callout":
                for inner in block.get("body") or []:
                    if isinstance(inner, dict) and inner.get("kind") == "text" \
                            and "text" not in inner:
                        runs_of(inner.get("runs"), "callout run")
            elif kind == "formulas":
                for row in block.get("rows") or []:
                    if isinstance(row, dict) and "notation" in row:
                        pairs.append((row["notation"],
                                      describe_math(row["notation"], "formula table row")))

    for section in (document or {}).get("sections") or []:
        for item in section.get("items") or []:
            blocks_of(item.get("intro"))
            for part in item.get("parts") or []:
                blocks_of(part.get("blocks"))
    return pairs
