#!/usr/bin/env python3
"""The shared matcher behind every authorship name screen (CURR-AUTHORSHIP-NAME-SCREEN-V01-001, rule B).

v3 refuses a non-human in the fields that record a person's authority: an approver, a grantor, a decider, a
maker, a confirmer, a reviser, a revoker, an answerer. Each of those screens keeps ITS OWN vocabulary of
machine markers and ITS OWN old test (a substring test for most of them, a word-set test for the release
gates). It refuses a name only when that old test AND this matcher both match, so every screen is strictly
narrower than it was: a name a screen refuses now, it refused before. This module is the one place the word
rule lives, so a colleague is never admitted by one gate and refused by another for a matching reason.

WHY. A substring test refused real people whose names contain a marker: "Jane Abbott" and "Sam Talbot"
("bot"), "Pat Selfridge" ("self"), "Ann Recordon" ("record"), "Kim Stateler" ("state"), "Jo Agentson"
("agent"), "Ed Modelski" ("model"), "Claudette Dubois" ("claude"). The rule below keeps "the harness",
"Claude Code", "a bot", "a robot", "agentic workflow" and "claudebot" refused and lets those names pass.

THE WORDS. A value is split into words
  * at every character that is not a letter or a digit (spaces, hyphens, underscores, dots, colons, slashes,
    apostrophes and the like);
  * between a run of letters and a run of digits ("gpt5" gives "gpt", "5");
  * at a lower-to-upper case change ("ClaudeCode" gives "Claude", "Code"; "AutoBot" gives "Auto", "Bot").
Each word is then case-folded. Letters are every Unicode letter, so a Vietnamese name with its tone marks, a
Spanish one with its accents and a Chinese one written in characters are each words; a combining mark belongs
to the letter it follows, so a name typed in decomposed form splits where its composed form does.

THE MATCH (rule B). A screen's one-word marker m matches a word w when any of these holds:
  1. w is m itself;
  2. w is a DERIVED FORM of m: a base followed by one or more SUFFIXES run together, where the base is m; or,
     when m ends in "e", m without that "e", provided the first suffix starts with "e" (ed, er, ers, es:
     "profiler", "stater"); or, for "model" only, "modell" followed first by ed, er, ers, ing or ings
     ("modelled"). So "engineering" is a form of "engine" ("engine" + er + ing; no "e" is dropped), while
     "statistics", "statistical", "station", "static" and "stating" are not forms of "state", nor "profiling"
     of "profile";
  3. w is a RUN-TOGETHER of two or more MACHINE PARTS, each one of SHARED_PARTS (the one-word markers of EVERY
     name screen's vocabulary) or of MACHINE_PARTS, optionally followed by suffixes ("claudebot", "llmagent",
     "gptmodel", "chatbots");
  4. w is a SEVERAL-WORD MARKER RUN TOGETHER: one of SHARED_JOINED (the several-word markers of EVERY name
     screen's vocabulary, each with its words joined: "selfgrant", "aiassistant", "stateclaim"), or a derived
     form of one (as in 2);
  5. w is one of MACHINE_WORDS that contains one of the screen's own markers (so "robot" is used only by a
     screen whose vocabulary holds "bot", and "automatic" only by one that holds "auto").
Clauses 1, 2 and 5 use the screen's own vocabulary; clauses 3 and 4 take their parts and joined forms from every
name screen's, so a run-together of two machine words is caught at a screen that holds only one of them. That
does not widen a screen: it still refuses only where its own old test refuses, so "claudebot" is refused at a
screen whose old test finds "bot" or "claude" in it and admitted at one whose old test finds neither.
A marker of several words ("prior output", "prior_output", "ai assistant", "ai-generated", "self-grant",
"state_claim") is split by the same rule and also matches the same words in a row.

SHARED_PARTS AND SHARED_JOINED are literal lists, computed from the name screens' vocabularies. The name-screen
battery recomputes both from the screens' own vocabulary constants (case NSM04) and fails if either differs, so
a vocabulary cannot change without the lists changing with it.

AI PRODUCT NAMES are in three vocabularies: the Polish authorizer gate's (which the approval of every draft, guide
and program reuses), the Polish answers' and the profile ratification's. Since 2026-12-15 each holds the same six
("claude", "gpt", "gemini", "copilot", "codex", "cursor"), so a product refused at one is refused at all three;
case NSM05 fails if one of them drops a name or a fourth begins to name one. A word added to a vocabulary is refused
there from then on: that is the one way a screen comes to refuse a name it admitted before. A product whose name is
not among the six is not recognized.

THE MARKER NAMED (matched_marker), so a refusal can name it: the screen's own markers first, in the screen's
order, by the whole-word rule of the first version of this module (a word equal to the marker or to it plus "s",
or several words in a row), then by clauses 2 and 4; then the listed machine words the screen uses; then a
joined form of another screen's several-word marker; then, for a run-together, its first part (in the word's
order) that is one of the screen's own markers, else its first part.

WHAT IT DOES NOT DECIDE. The whole-value rules stay in their screens exactly as they were: the Polish gate's
NON_HUMAN_AUTHORIZERS (a value equal to "self", "operation", "the operation" and so on), a value equal to the
operation's id, and a blank value, which is refused. Fields that are not names (a grant's `origin`, an
acceptance status, a scope sentence) keep their substring tests; this module is never applied to them.

KNOWN LIMITS, kept deliberately (the screens exist to stop a machine from recording a human's approval):
  * a marker run together with an ordinary word still passes ("botuser", "autoapprove", "copilotx",
    "authoringharness"): in spelling these are the same shape as "Selfridge" and "Botha";
  * a person whose name is itself a marker word is still refused ("Claude" as a first name; "Ai", "Self",
    "Harness" or "Model" as a surname), and so is a camel-cased surname whose capitalized part is one ("LeBot");
  * so is a rare surname that is a marker plus listed suffixes ("Botes", "Stater", "Recorder", "Modeler").
These refusals and admissions are Matt Hester's to revisit.

Tested by the name-screen battery in scripts/validate_v3_instructor_guide_program.py (NS cases), which drives
every screen through its own entry point. Read-only; imports only the standard library.
"""
import unicodedata

# Rule B's suffixes (clause 2), in the order the rule lists them.
SUFFIXES = ("s", "es", "ed", "d", "er", "ers", "or", "ors", "ing", "ings", "ic", "ics", "ical", "ically", "al",
            "ally", "ly", "ion", "ions", "ation", "ations", "ive", "ful", "ism", "ist", "ists", "ity", "ize", "ized",
            "izing", "ise", "ised", "ish", "ment", "ness", "less")
# The one marker that doubles its last letter, and the suffixes that may follow the doubled base first.
DOUBLING = {"model": ("ed", "er", "ers", "ing", "ings")}
# Machine parts every screen may run together with the shared parts (clause 3).
MACHINE_PARTS = ("chat", "ai", "llm", "gpt", "auto", "robo")
# Listed machine words (clause 5), each used only by a screen whose own vocabulary holds a marker it contains.
MACHINE_WORDS = ("robot", "robots", "robotic", "robotics", "automatic", "automatically", "automaton", "automatons",
                 "automata", "automate", "automates", "automating", "chatbot", "chatgpt")
# Clause 3's parts: the one-word markers of every name screen's vocabulary, as case-folded words, sorted. A literal
# list; the NS battery (NSM04) recomputes it from the screens' own vocabulary constants and fails if it differs.
SHARED_PARTS = ("agent", "ai", "assistant", "auto", "automated", "automation", "bot", "chatbot", "check", "checker",
                "claude", "codex", "computed", "copilot", "cursor", "delivery", "derived", "engine", "gemini",
                "generated", "gpt", "harness", "inferred", "kernel", "llm", "model", "operation", "pipeline",
                "process", "profile", "profiles", "record", "records", "report", "resolver", "run", "runbook",
                "runtime", "script", "self", "state", "system")
# Clause 4's joined forms: every name screen's several-word markers with their words joined, sorted. A literal
# list, under the same drift check.
SHARED_JOINED = ("aiassistant", "aigenerated", "passedautomated", "prioroutput", "prioroutputs", "selfgrant",
                 "stateclaim")


def _kind(ch):
    if ch.isalpha():
        return "letter"
    category = unicodedata.category(ch)
    if category == "Nd":
        return "digit"
    if category.startswith("M"):
        return "mark"
    return None


def words(value):
    """The case-folded words of `value` under the word rule above (a list, in order)."""
    text = str(value or "")
    found, current, current_kind, last_lower = [], [], None, False
    for ch in text:
        kind = _kind(ch)
        if kind is None:
            if current:
                found.append("".join(current))
            current, current_kind, last_lower = [], None, False
            continue
        if kind == "mark":
            if current:
                current.append(ch)
                continue
            kind = "letter"
        if current and (kind != current_kind or (kind == "letter" and ch.isupper() and last_lower)):
            found.append("".join(current))
            current = []
        current.append(ch)
        current_kind = kind
        last_lower = kind == "letter" and ch.islower()
    if current:
        found.append("".join(current))
    return [w.casefold() for w in found]


def _own(markers):
    """A screen's own markers, in order (a set's in sorted order, so the marker named is always the same)."""
    return tuple(sorted(markers)) if isinstance(markers, (set, frozenset)) else tuple(markers)


def _listed_words(own):
    """The MACHINE_WORDS this screen uses: each that contains one of its own markers and is not one itself."""
    return tuple(c for c in MACHINE_WORDS if c not in own and any(m and m in c for m in own))


def effective_markers(markers):
    """A screen's own markers, in order, then the listed machine words it uses (never a duplicate)."""
    own = _own(markers)
    return own + _listed_words(own)


def _chain(rest):
    """True when `rest` is empty or one or more SUFFIXES run together (read by position, so it never backtracks
    more than once per position)."""
    n = len(rest)
    reachable = [False] * (n + 1)
    reachable[n] = True
    for i in range(n - 1, -1, -1):
        reachable[i] = any(rest.startswith(s, i) and reachable[i + len(s)] for s in SUFFIXES)
    return reachable[0]


def _derived(word, base_word):
    """Clause 2: `word` is `base_word` itself, or a derived form of it."""
    if word == base_word:
        return True
    bases = [(base_word, SUFFIXES)]
    if base_word.endswith("e"):
        # the final "e" drops only before a suffix that starts with "e" (ed, er, ers, es): "stater", "profiler"
        bases.append((base_word[:-1], tuple(s for s in SUFFIXES if s.startswith("e"))))
    if base_word in DOUBLING:
        bases.append((base_word + base_word[-1], DOUBLING[base_word]))
    for base, first in bases:
        if len(word) > len(base) and word.startswith(base):
            rest = word[len(base):]
            if any(rest.startswith(s) and _chain(rest[len(s):]) for s in first):
                return True
    return False


def _run_together(word, parts):
    """Clause 3: the parts of `word` when it is two or more `parts` run together, then optional suffixes, or
    None. The first decomposition found, trying the parts in order."""
    def split(rest, taken):
        if not rest:
            return taken if len(taken) >= 2 else None
        for part in parts:
            if rest.startswith(part):
                found = split(rest[len(part):], taken + [part])
                if found:
                    return found
        if len(taken) >= 2 and _chain(rest):
            return taken
        return None
    return split(word, [])


def _whole_word(value_words, marker_words):
    """The first version's rule: one word equal to the marker or to it plus "s", or several words in a row."""
    if len(marker_words) == 1:
        one = marker_words[0]
        return any(w == one or w == one + "s" for w in value_words)
    n = len(marker_words)
    return any(value_words[i:i + n] == marker_words for i in range(len(value_words) - n + 1))


def matched_marker(value, markers):
    """The marker of this screen that `value` matches under rule B, or None, named in the order the module
    docstring states (THE MARKER NAMED)."""
    value_words = words(value)
    if not value_words:
        return None
    own = _own(markers)
    split_own = [(marker, words(marker)) for marker in own]
    split_own = [(marker, marker_words) for marker, marker_words in split_own if marker_words]
    for marker, marker_words in split_own:
        if _whole_word(value_words, marker_words):
            return marker
    for marker, marker_words in split_own:
        joined = "".join(marker_words)
        if any(_derived(w, joined) for w in value_words):
            return marker
    for listed in _listed_words(own):
        if listed in value_words:
            return listed
    for joined in SHARED_JOINED:
        if any(_derived(w, joined) for w in value_words):
            return joined
    own_parts = [marker_words[0] for _marker, marker_words in split_own if len(marker_words) == 1]
    parts = tuple(dict.fromkeys(own_parts + list(SHARED_PARTS) + list(MACHINE_PARTS)))
    for w in value_words:
        found = _run_together(w, parts)
        if found:
            for part in found:
                for marker, marker_words in split_own:
                    if marker_words == [part]:
                        return marker
            return found[0]
    return None


def matches(value, markers):
    """True when `value` carries one of the screen's markers under rule B."""
    return matched_marker(value, markers) is not None
