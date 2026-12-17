"""student_text and machine_term_match with their vocabularies: the mathematics vocabularies and course-notation
editions, the typography map, and the machine word and phrase terms.

Moved verbatim from scripts/_assessment_draft_content.py (CURR-HARNESS-V1-CODE-CLEANUP-001), which imports every
name defined here back, so callers keep reaching it there.
"""
from __future__ import annotations

import contextvars
import re

import _key_free_draft_safety as kfree

from _gch.assessment_content.common import _refuse


# The closed domains of the v0.5 anatomy parameters (CURR-ASSESSMENT-FORMULAS-WORDING-V01-001). The
# FIRST value of each is its default and is the historical behavior. The third edition,
# course_notation_ranges_with_to (v0.6, CURR-ASSESSMENT-WORDING-TUNE-DEFAULT-V01-001), is the course
# notation with one rule more: inside text(...) a hyphen between two digits refuses, so a range of
# numbers is written with "to" (text(ages 18 to 24)) rather than read aloud as two numbers. The
# course_notation edition itself is unchanged.
MATH_VOCABULARIES = ("closed_core", "course_notation", "course_notation_ranges_with_to")
# The editions that carry the course notation's additions (the abbreviations and text(...)).
COURSE_NOTATION_EDITIONS = ("course_notation", "course_notation_ranges_with_to")

# THE PRE-CHANGE COMPOSITION, kept for READING only (CURR-HARNESS-V1-AUDIT-FIX-001). That mission
# changed what some sources compose to: a wrapped column whose natural width has a third decimal
# (keeps_natural_width), a starred script such as z^(*) (_script_star), and, in an SVG figure, a
# vertical scale(), a number written with an exponent, and three features the subset now refuses
# (paint set on a <g> group, a viewBox that does not start at 0,0, a path command outside
# M L H V C Z). A draft produced before that change froze the earlier bytes, and it must stay
# verifiable. Inside `with pre_audit_fix_composition():` each of those places behaves exactly as it
# did before the change, and nothing else differs. Only a READER enters the scope (a rerender, the
# package check, a recovery), only after the current composition has failed to reproduce the
# frozen bytes, and it accepts the result only when that reproduces them exactly; a new production,
# revision, or plan never enters it. Like the mathematics edition it travels as a context variable,
# so it never outlives the block that set it and is never shared between threads.
_PRE_AUDIT_FIX = contextvars.ContextVar("assessment_draft_pre_audit_fix_composition",
                                        default=False)

# Typographic conveniences mapped BEFORE the printable-ASCII gate: the author may write ordinary
# prose punctuation; TeX receives its ASCII ligature form.
TYPOGRAPHY_MAP = {
    "—": "---", "–": "--", "‘": "`", "’": "'",
    "“": "``", "”": "''", "…": "...", " ": " ",
}

# Machine/governance vocabulary that must never reach a student-visible surface (source or rendered
# text). Word terms match whole words case-insensitively; patterns catch identifier shapes. This is
# deliberately fail-closed: a legitimate sentence that trips it is reworded, never waved through.
#
# The WORD list holds only words that are machinery in every sense a course would use them
# (CURR-HARNESS-V1-AUDIT-FIX-001). Words that are also ordinary English - an approval rating, a
# customer profile, the Literary Digest poll, popcorn kernels, cancer staging, a production line,
# grocery receipts, a Pell grant, a travel agent - are machinery only in machinery company, so they
# are screened as the multi-word PHRASES this tool's own records use, never alone.
MACHINE_WORD_TERMS = (
    "harness", "runtime", "runbook", "resolver", "manifest", "sha256", "yaml", "schema",
    "checker", "validator", "toolchain", "template",
)
# (everyday word, the machinery phrases it heads or ends). The everyday word is what `exempt`
# names: a surface that may say "approval" in its ordinary sense may say these phrases too.
_MACHINE_PHRASES = (
    ("agent", ("agent run", "agent session", "agent mission", "agent handoff", "agent prompt",
               "coding agent", "worker agent", "implementer agent")),
    ("profile", ("template profile", "control profile", "appearance profile", "anatomy profile",
                 "profile id", "profile pin", "profile record")),
    ("digest", ("plan digest", "record digest", "summary digest", "file digest",
                "content digest", "digest scope", "digest bound")),
    ("hash", ("hash bound", "hash chain", "hash chained", "file hash", "content hash",
              "record hash", "hash pin")),
    ("ledger", ("ledger event", "ledger chain", "ledger file", "attempt ledger")),
    ("grant", ("grant record", "grant file", "access grant", "grant digest")),
    ("gate", ("policy gate", "approval gate", "gate record", "release gate")),
    ("kernel", ("kernel run", "kernel version", "kernel refusal", "draft kernel",
                "program kernel")),
    ("pipeline", ("production pipeline", "render pipeline", "pipeline run", "build pipeline")),
    ("workflow", ("workflow run", "workflow script", "workflow record", "governed workflow")),
    ("provenance", ("provenance record", "provenance block", "provenance field")),
    ("lifecycle", ("lifecycle status", "lifecycle record", "lifecycle field")),
    ("staging", ("staging folder", "staging directory", "staging root", "staging tree")),
    ("receipt", ("receipt record", "receipt file", "production receipt", "render receipt")),
    ("approval", ("approval record", "approval id", "approval file", "approval lock",
                  "approval template", "approval summary")),
    ("production", ("production run", "production record", "production attempt",
                    "production step", "draft production")),
)
# each phrase matches as whole words, its words separated by any run of spaces, hyphens, or
# underscores, so a line break or a hyphenated spelling cannot split it past the screen
MACHINE_PHRASE_PATTERNS = tuple(
    (word, re.compile(r"\b%s\b" % "|".join(
        r"[\s_-]+".join(re.escape(part) for part in phrase.split()) for phrase in phrases)
        .join(("(?:", ")")), re.IGNORECASE))
    for word, phrases in _MACHINE_PHRASES)
MACHINE_TERM_PATTERNS = (
    re.compile(r"\bitem-[0-9]+\b", re.IGNORECASE),
    re.compile(r"\bpart-[0-9]+\b", re.IGNORECASE),
    re.compile(r"\bfig-[0-9]+\b", re.IGNORECASE),
    re.compile(r"\b(?:adp|ada|ads)-[a-z0-9][a-z0-9.-]*\b", re.IGNORECASE),
    re.compile(r"\b(?:check|contract|runbook|template_profile|control_profile|policy)\s*:\s*\S+",
               re.IGNORECASE),
    # "control:" is a record field only when an IDENTIFIER follows it (an underscore, a dotted
    # name, or a further colon), so a lab write-up's "Control: 20 rats" or "Control: 2.5 mg"
    # reads as the experiment it describes, while "control: assessment_policy_v1" still refuses
    re.compile(r"\bcontrol\s*:\s*(?=\S*(?:_|[A-Za-z0-9]\.[A-Za-z]|:\S))\S+", re.IGNORECASE),
    re.compile(r"\b[\w-]+\.(?:yml|yaml|tex|py|json)\b", re.IGNORECASE),
    re.compile(r"_state", re.IGNORECASE),
    re.compile(r"\b(?=[0-9a-f]*[a-f])[0-9a-f]{12,}\b", re.IGNORECASE),  # hex identifier shapes
    re.compile(r"\bdraft-(?:plan|approve|produce|revise|render)\b", re.IGNORECASE),
)

_WORD_RX_CACHE = {}


def machine_term_match(text, exempt=()):
    """The first machine/governance vocabulary hit in student-visible text, or None. Scans the raw
    text AND the shared normalized projection, so markdown/entity splitting cannot hide a term a
    student still reads whole. `exempt` names word terms a NON-student surface may use in their
    ordinary human sense (the intake summary must say "approval"); the student page exempts
    nothing."""
    for candidate in (str(text or ""), kfree.normalize_visible_text(str(text or ""))):
        for word in MACHINE_WORD_TERMS:
            if word in exempt:
                continue
            rx = _WORD_RX_CACHE.get(word)
            if rx is None:
                rx = _WORD_RX_CACHE[word] = re.compile(r"\b%s\b" % re.escape(word), re.IGNORECASE)
            m = rx.search(candidate)
            if m:
                return m
        for word, rx in MACHINE_PHRASE_PATTERNS:
            if word in exempt:
                continue
            m = rx.search(candidate)
            if m:
                return m
        for rx in MACHINE_TERM_PATTERNS:
            m = rx.search(candidate)
            if m:
                return m
    return None


# a '$' that is NOT currency: one not followed by a digit or by a decimal point and a digit
_NON_CURRENCY_DOLLAR_RX = re.compile(r"\$(?!\d|\.\d)")


def student_text(value, what, *, limit=600, allow_empty=False, keep_edges=False):
    """Validate ONE student-visible string through every gate, returning the typography-mapped form.

    Order matters: type -> emptiness -> length -> typography map -> printable ASCII -> raw markup ->
    TeX directive -> inline-$ -> key-free lexicon -> machine vocabulary. A refusal names the field,
    the offending value, and the rule; nothing is silently repaired."""
    if not isinstance(value, str):
        _refuse("%s must be text, not %r" % (what, type(value).__name__))
    text = value if keep_edges else value.strip()
    if not text.strip() and not allow_empty:
        _refuse("%s is empty" % what)
    if len(text) > limit:
        _refuse("%s exceeds %d characters" % (what, limit))
    for src, dst in TYPOGRAPHY_MAP.items():
        text = text.replace(src, dst)
    for ch in text:
        if not (32 <= ord(ch) <= 126):
            _refuse("%s carries a non-printable or non-ASCII character %r; the student-visible "
                    "character set is closed" % (what, ch))
    if kfree.raw_html_tag_match(text):
        _refuse("%s carries a raw HTML tag; markup is refused, never rendered" % what)
    if kfree.unsafe_visible_markup_match(text):
        _refuse("%s carries unsafe visible markup; presentation directives are refused" % what)
    if "\\" in text:
        _refuse("%s carries a backslash; TeX control symbols are refused, never escaped — student "
                "text uses no backslash, and mathematics uses the constrained math channel" % what)
    # A dollar sign is admitted as CURRENCY: directly before a digit or a decimal point and digit
    # ($40, $.50, "$10 to $20"), and tex_text escapes it to a literal \$ on the page. Anywhere else
    # ($x$, a lone or trailing $) it is inline TeX and refuses: mathematics uses the constrained
    # math channel (CURR-HARNESS-V1-AUDIT-FIX-001; Matt Hester's Phase 2 note of 2026-12-12).
    if _NON_CURRENCY_DOLLAR_RX.search(text):
        _refuse("%s carries '$'; mathematics must use the constrained math channel, not inline TeX "
                "(a '$' is admitted only as currency, directly before a number such as $40 or "
                "$.50)" % what)
    hit = kfree.forbidden_match(text)
    if hit:
        _refuse("%s carries key/answer/logistics vocabulary (%r); an Assessment Draft is key-free "
                "by construction" % (what, hit.group(0)))
    hit = machine_term_match(text)
    if hit:
        _refuse("%s carries machine vocabulary (%r); student-visible surfaces carry no machinery"
                % (what, hit.group(0)))
    return text
