#!/usr/bin/env python3
"""_technical_review: the rules of the technical review of a change (PROPOSED candidate, version 0.3.0).

A technical review is an independent reader's check of a change to a set of course files: whether the
content is right, whether earlier findings were corrected, and whether the change does what was asked. It
ends in findings. It accepts nothing. This module holds the model-free core of that function, as a proposed
candidate that nothing selects (docs/technical-review-model.md):

  * two pinned SETS of files, the earlier and the later, read from Course Draft bundle records
    (contract:course_draft_bundle) or from digest lists;
  * the list of EDITS between them, computed from the files and proven to be the whole difference;
  * the ITEMS of the units a brief names (worked examples, transfer examples, practice questions), paired
    earlier to later, the sections of those units, and a coding list that hides the version;
  * the BRIEF (contract:technical_review_brief), rendered into the requests file a reviewer reads;
  * the KIT (contract:technical_review_kit) the reviewer receives, pinned, with the forms of the RETURN
    (contract:technical_review_return);
  * the check of a return, and the comparison of two codings;
  * since 0.2.0 (mission CURR-TECHNICAL-REVIEW-V02-001): the reviewer's mission file filled from the function's
    template (scripts/technical_review_mission_template.md), the reference records, the pointers into a file
    that lost text, and the findings ledger of one offering's revision (contract:technical_review_ledger), with
    the one derivation of a finding's disposition, the decision list and the carry into a next brief;
  * since 0.3.0 (mission CURR-TECHNICAL-REVIEW-V03-001): a recheck recorded only for a finding the review's kit
    carried exactly as the ledger holds it, the carry by name and across sets (the set each finding was found in,
    and a brief's finding sets), a find of the change's writer or of the orchestrating session in the ledger, the
    lines that link to a file the change removed among the pointers, and the ledgers of 0.2.0 read as 0.2.0 read
    them.

The tools decide nothing about a finding's merit. Every refusal and every problem carries a rule code from
CODES. They read only the inputs they are given and write only into the output and withheld folders a build
is given: never under this repository or any `_state`, with no lock, no history, no network, no subprocess,
no model, and no clock in any output. Read-only use of two existing helpers: the Course Draft kernel's
prose word counter (`_course_draft.prose_word_count`) and the bundle check's fence scanner
(`check_course_draft_bundle.strip_fences`).

Every record is read strictly (`strict_yaml`, `strict_json`; corrective CURR-TECHNICAL-REVIEW-V01-002): a mapping
that holds one key twice at any depth, NaN or an infinity in JSON, nesting deeper than MAX_DEPTH, and a string
that holds a surrogate code point are refused under the record's own code. The commands end every input in exit 0
or in exit 1 with rule codes; an exception nobody foresaw is printed under TOOL_EXCEPTION, their last line.
"""
from __future__ import annotations

import datetime
import difflib
import hashlib
import hmac
import json
import math
import os
import posixpath
import re
import stat
import sys
import unicodedata

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import yaml  # noqa: E402

import _course_draft as draft  # noqa: E402  (read-only use: prose_word_count)
import check_course_draft_bundle as bundle_check  # noqa: E402  (read-only use: strip_fences)

TOOL_VERSION = "0.3.0"
# The grammar of the records the build writes (KIT.yml, forms.json) and of the findings ledger. A brief may be
# written in the grammar of 0.1.0, which every existing brief uses, of 0.2.0, or of 0.3.0 (BRIEF_GRAMMARS below).
# Mission CURR-TECHNICAL-REVIEW-V03-001 moved the records the build writes and a new ledger to 0.3.0; the check still
# reads a ledger begun at 0.2.0, as 0.2.0 did, and no command of 0.3.0 writes a revision of one (LEDGER_GRAMMARS).
GRAMMAR_VERSION = "0.3.0"
BRIEF_GRAMMAR_VERSIONS = ("0.1.0", "0.2.0", "0.3.0")
LEDGER_GRAMMARS = ("0.2.0", "0.3.0")
BRIEF_SCHEMA = "technical_review_brief"
KIT_SCHEMA = "technical_review_kit"
FORMS_SCHEMA = "technical_review_return_forms"
CODING_SCHEMA = "technical_review_coding_list"
REPORT_SCHEMA = "technical_review_build_report"
BUNDLE_SCHEMA = "course_draft_bundle"

PAIRING_RATIO = 0.6
QUOTE_WINDOW_DEFAULT = 3
FINDING_CLASSES = ("mechanical", "interpretive", "correctness_sensitive", "human_reserved")
LOW_MEDIUM_HIGH = ("low", "medium", "high")
PARTS_0_1 = ("edits", "corrections", "requests", "coding", "level_and_order")
PARTS = PARTS_0_1 + ("reference_fit",)
OUTSIDE_SCOPE = "outside_scope"
STANDINGS = ("own_words", "accepted_recommendation")
BREACHES = ("refused", "noted", "human_decides")
JUDGMENTS = ("resolved", "partly resolved", "not resolved")
RESULTS = ("no finding", "finding")
# The kinds of finding the two reviews done by hand used (2026-11-12, reviews 001 and 002); a brief may add more.
BASE_KINDS = ("wrong number", "wrong or misleading statement", "inconsistent with another page",
              "used before it is taught", "figure and text disagree", "finding not resolved",
              "removed text still needed", "question cannot be answered as written", "request not met",
              "teaches a study lesson idea early", "level too high", "level too low", "other",
              # mission CURR-TECHNICAL-REVIEW-V02-001 (RS8): the fewest kinds a finding with no edit needs
              "absent from the course", "taught again", "not suited to the stated students")
# Where a finding stands (RS8): one line of one file, a whole page, several pages, or nothing at all, when what is
# found is absent from the course.
PLACES = ("line", "page", "pages", "absent")
KIND_ADDED, KIND_REMOVED, KIND_BINARY = "file added", "file removed", "binary file replaced"
KIND_REPLACED, KIND_INSERTED, KIND_DELETED = "text replaced", "text inserted", "text removed"
TEXT_KINDS = (KIND_REPLACED, KIND_INSERTED, KIND_DELETED)
ITEM_KINDS = {"w": "worked example", "t": "transfer example", "p": "practice question"}
STATUSES = ("same", "changed", "new", "dropped")
WITHHELD_FILES = ("BUILD_REPORT.json", "coding_key.json", "seed.txt")
RETURN_FOLDER_ALLOWED = "work"
MIN_WORDS = {"what_was_checked": 8, "evidence_correction": 8, "reason": 4}

# --- the rule codes: every refusal and every problem names one --------------------------------------------
CODES = {
    # the two sets
    "SET_RECORD_INVALID": "the bundle record or the digest list cannot be read strictly in its form (a key twice "
                          "in one mapping, nesting too deep, a surrogate code point), or names a part version 0.1 "
                          "does not read (labs, downloads)",
    "SET_ROOT_INVALID": "the set's root is not a folder, or a folder under it cannot be listed",
    "SET_PATH_ESCAPES": "a listed path is absolute, carries a drive, a backslash, an empty or traversal segment "
                        "or a `_state` segment, holds a character or a name a Windows file system cannot write, "
                        "or leaves the set's root",
    "SET_DUPLICATE_PATH": "two entries give the same place in the kit or the same source, or two paths of one set "
                          "differ only in case or one is a folder of the other",
    "SET_FILE_MISSING": "a listed file is not in the set's folder, or cannot be read",
    "SET_DIGEST_MISMATCH": "a listed file does not match its digest",
    "SET_FILE_UNLISTED": "a file in the set's folder that the record or list does not name",
    "SET_LINK": "a symbolic link, junction or other reparse point in the set's root or below it",
    # the edit list
    "EDIT_COVERAGE": "the files that differ are not exactly the files that carry an edit",
    "EDIT_OVERLAP": "two edits of one file overlap, or stand out of order",
    "EDIT_PLACE": "an edit's stated lines do not hold its text",
    "EDIT_ROUND_TRIP": "applying a file's edits in order to its earlier bytes does not give its later bytes",
    # items, sections and the coding list
    "ITEM_NEEDS_BUNDLE": "the brief names units, and a set is not a bundle record",
    "ITEM_UNIT_UNKNOWN": "a unit the brief names has a page in neither set",
    "ITEM_ROLE_HEADING": "a role heading of the bundle record is not exactly one heading of its page",
    "ITEM_PLACE": "an item's or a section's stated line does not hold its text",
    # the brief
    "BRIEF_UNREADABLE": "the brief cannot be read as strict UTF-8 YAML (a key twice in one mapping, nesting too "
                        "deep) or is not a mapping of schema_type technical_review_brief",
    "BRIEF_UNKNOWN_FIELD": "the brief holds a field its closed grammar does not name",
    "BRIEF_FIELD_MISSING": "a required field of the brief is missing",
    "BRIEF_VALUE_INVALID": "a value of the brief has the wrong form, is outside its list, repeats an id, or holds "
                           "a surrogate code point; two finding sets name one record, or a digest list names no root",
    "BRIEF_SURFACE_NOT_PUBLIC": "the brief's surface is not public (version 0.1 handles public material only)",
    "BRIEF_PARTS_INCONSISTENT": "the brief's parts and the rest of the brief disagree",
    "BRIEF_FINDINGS_FILE": "the earlier findings file cannot be read as strict UTF-8 JSON, does not match its "
                           "digest, holds a surrogate code point, or does not hold each carried id once with a "
                           "file of the earlier set, or of the set the finding names it was found in; a carried "
                           "finding's found_in is not of its form, or its file does not begin with the prefix "
                           "found_in gives",
    "BRIEF_FINDING_QUOTE": "a carried finding's quote does not stand on its line in the earlier set, or in the set "
                           "the finding names it was found in",
    "BRIEF_FINDING_SET": "a carried finding names a set it was found in that the brief does not name among its "
                         "finding sets, a finding set the brief names is named by no carried finding, or a finding "
                         "set's record does not match the brief's digest",
    "BRIEF_PROTECTED_CHANGED": "a file a protected-content entry lists differs between the two sets, or is "
                               "missing from one",
    "BRIEF_RENDER": "the requests file does not hold a words value of the brief verbatim",
    "BRIEF_REFERENCE_FILE": "a reference record's file cannot be read, or does not match the brief's digest",
    # the kit
    "KIT_OUTPUT_EXISTS": "the output folder or the withheld folder already exists",
    "KIT_OUTPUT_IN_REPOSITORY": "the output folder or the withheld folder sits inside this repository",
    "KIT_OUTPUT_IN_SET": "the output folder or the withheld folder sits inside a set's root",
    "KIT_OUTPUT_IN_STATE": "the output folder or the withheld folder has a `_state` folder in its path",
    "KIT_OUTPUTS_NESTED": "the withheld folder and the output folder are nested, one in the other",
    "KIT_SEED": "a coding is asked for and no seed is given, a seed is given and no coding is asked for, or the "
                "seed holds a surrogate code point",
    "KIT_RECORD_INVALID": "a record of the kit that the checks read (KIT.yml, forms.json, edits.json, items.json, "
                          "coding_items.json, pointers.json, MISSION.md) is missing, cannot be read strictly or does "
                          "not follow its contract",
    "KIT_WRITE_FAILED": "the operating system refused a file or a folder while the kit was written; the output "
                        "and withheld folders are incomplete",
    # the reviewer's mission file (mission CURR-TECHNICAL-REVIEW-V02-001, RS2)
    "MISSION_TEMPLATE_INVALID": "the template of the reviewer's mission file cannot be read as UTF-8, or holds a "
                                "placeholder, a condition, a part or a mark the build does not know, or a block that "
                                "does not close",
    "MISSION_FIELD_MISSING": "the template fills a placeholder from a field of the brief that this brief does not "
                             "give",
    "MISSION_FIELD_UNPLACED": "the brief gives a content field, or names a part, that nothing the template renders "
                              "places",
    # the check of a return
    "RET_PINS_CHANGED": "the kit's pins file is missing or malformed, the build report cannot be read strictly, "
                        "or the pins file is not the one the build report recorded",
    "RET_KIT_FILE_MISSING": "a pinned kit file is missing or cannot be read",
    "RET_KIT_FILE_CHANGED": "a pinned kit file does not match its pin",
    "RET_KIT_FILE_EXTRA": "a file, a `_state` folder or a folder that cannot be listed stands in the kit and the "
                          "pins do not name it; a `_state` folder is not entered",
    "RET_KIT_LINK": "a symbolic link, junction or other reparse point stands in the kit, pinned or not; it is not "
                    "followed and nothing behind it is read",
    "RET_FILE_MISSING": "a required return file is missing",
    "RET_FILE_EXTRA": "something other than the return files and `work` stands at the top of `return`",
    "RET_MALFORMED": "a return file cannot be read, or is not strict UTF-8 JSON (no key twice in one object, no NaN "
                     "or infinity, not nested too deep) holding an array of objects, or UTF-8 text",
    "RET_MANIFEST": "manifest.json does not list the other return files as they are",
    "RET_ID_MISSING": "an id the kit gives is not covered",
    "RET_ID_EXTRA": "a row names an id the kit does not give",
    "RET_ID_REPEATED": "an id is covered more than once",
    "RET_FIELDS": "a row's fields are not exactly the fields forms.json gives",
    "RET_VALUE": "a value has the wrong form or is outside its list",
    "RET_TOO_SHORT": "a text has fewer words than forms.json asks for",
    "RET_SURROGATE": "a string holds a surrogate code point",
    "RET_LINK_RESULT": "an edit check's result is `finding` and it names no finding id, or the reverse",
    "RET_LINK_CORRECTION": "a correction that is not resolved, brings a new problem or names another place "
                           "names no finding",
    "RET_LINK_UNKNOWN_ID": "a row names a finding id or an edit id that does not exist",
    "RET_LINK_EDIT": "a finding names an edit, and that edit's check does not list the finding among its "
                     "finding ids",
    "RET_QUOTE_FILE": "a finding's or an observation's file is not a pinned text file of the kit",
    "RET_QUOTE_PLACE": "a quote does not stand within the allowed number of lines of its stated line",
    "RET_PLACE": "a finding's place (line, page, pages or absent) and its file, line and quote disagree",
    "RET_HEADING": "the report lacks a heading forms.json lists, or has them out of order",
    "RET_CODING_KEY": "the withheld folder is given and the kit has a coding, and the coding key cannot be read "
                      "strictly or does not hold exactly the kit's coding ids, once each, in its fields",
    # the comparison of two codings
    "CMP_INPUT_INVALID": "a coding or a coding list cannot be read as strict UTF-8 JSON or is malformed (a scale "
                         "of distinct non-empty texts; entries that are objects with a text id, a text and a unit "
                         "that is a text or null; no surrogate code point), or the two do not cover the same ids",
    "CMP_LEVEL_UNKNOWN": "a level, or the level to split at, is not on the scale",
    "CMP_NO_SHARED_TEXT": "the two codings share no text that each codes one way",
    # the findings ledger (mission CURR-TECHNICAL-REVIEW-V02-001: RS3, RS4, RS5)
    "LEDGER_FOLDER_INVALID": "the ledger folder is missing, is not a folder or is a link, sits inside this repository "
                             "or under a `_state` folder, already exists when a ledger starts, or holds something "
                             "other than the revisions of one ledger (a folder in it is named and not entered)",
    "LEDGER_REVISION_INVALID": "a revision cannot be read strictly (not UTF-8, a line that is not strict JSON or not in "
                               "the ledger's one canonical form, a surrogate code point), or its header or an entry "
                               "does not have exactly its fields and forms, in its grammar; or the revisions of one "
                               "ledger are not all of one grammar; or the finds of the writer's own are not numbered "
                               "OWN-001 on, in the order they were entered",
    "LEDGER_REVISION_SEQUENCE": "the revisions are not r1, r2 and so on without a gap, or a revision's header does not "
                                "name its ledger, its number, or the revision before it by its digest",
    "LEDGER_NOT_EXTENDED": "a revision does not hold every entry of the one before it, byte for byte and in order, "
                           "before at least one entry of its own",
    "LEDGER_STATE_MISMATCH": "the dispositions a revision's header records differ from those the derivation gives "
                             "from its entries",
    "LEDGER_RETURN_NOT_CLEAN": "the return to add, or to take a recheck from, does not pass check-return against its "
                               "kit",
    "LEDGER_RETURN_TWICE": "the ledger already holds the return, by the digest of its manifest",
    "LEDGER_DUPLICATE_FINDING": "a finding id of the return already stands in the ledger",
    "LEDGER_UNKNOWN_FINDING": "an entry or a command names a finding the ledger does not hold",
    "LEDGER_WORDS_NOT_IN_RECORD": "a decision's words, or the message they answered, or the what_is_wrong of a find of "
                                  "the writer's own, do not stand verbatim in the record named",
    "LEDGER_RECORD_FILE": "a record that a decision, a change or a find of the writer's own names cannot be read",
    "LEDGER_DECIDER": "the words of a decision are not those of the ledger's decider",
    "LEDGER_VALUE_INVALID": "a value given to a ledger command has the wrong form: a date, an id, an empty text, or a "
                            "disposition a human answer cannot set (`resolved` comes only from a recheck); or, for a "
                            "find of the writer's own, a role other than the change's writer or the orchestrating "
                            "session, or a find file that is not one object with exactly its fields in their forms",
    "LEDGER_NO_CORRECTIONS": "the return to take a recheck from holds no corrections.json",
    "LEDGER_OUTPUT_EXISTS": "the file a ledger command writes exists, sits inside this repository or under a "
                            "`_state` folder, or cannot be written",
    # mission CURR-TECHNICAL-REVIEW-V03-001: the recheck tied to what the kit carried (R1), the carry by name, and
    # the ledgers of 0.2.0
    "LEDGER_RECHECK_NOT_CARRIED": "a recheck of a finding that the review's kit did not carry exactly as the ledger "
                                  "holds it: the kit's earlier-findings.json does not hold, for that id, the object "
                                  "the ledger's carry writes for the finding, or the kit did not check it against "
                                  "the set the finding was found in; or a recheck entry's carried digest is not the "
                                  "digest of that object",
    "LEDGER_CARRY_NOT_WAITING": "a finding named for the carry does not wait for a recheck (its disposition is not "
                                "changed)",
    "LEDGER_GRAMMAR_OLD": "the ledger was begun at grammar 0.2.0: the check reads it as 0.2.0 did, and no command of "
                          "0.3.0 writes a revision of it",
    # mission CURR-TECHNICAL-REVIEW-V03-001 (R6): a find of the change's writer or of the orchestrating session
    "LEDGER_FIND_PLACE": "a find of the writer's own whose place does not hold: its place and its file, line and "
                         "quote disagree, its set cannot be read or does not match the digest given, its file is not "
                         "a text file of that set, or its quote does not stand on its line there",
    # the last line of every command
    "TOOL_EXCEPTION": "an exception the tools did not foresee stopped the command; its type and message are "
                      "printed",
}

SHA_RX = re.compile(r"^[0-9a-f]{64}$")
BRIEF_ID_RX = re.compile(r"^trb-[a-z0-9][a-z0-9-]{2,78}$")
REVIEW_ID_RX = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{2,79}$")
ENTRY_ID_RX = re.compile(r"^[A-Z][A-Za-z0-9.-]{0,15}$")
LETTER_RX = re.compile(r"^[A-NP-Z]$")
UNIT_RX = re.compile(r"^[a-z0-9][a-z0-9-]{0,63}$")
DATE_RX = re.compile(r"^\d{4}-\d{2}-\d{2}$")
LIST_LINE_RX = re.compile(r"^([0-9a-f]{64}) \*(.+)$")
HEADING_RX = re.compile(r"^(#{1,6}) (.*\S)\s*$")
NUMBERED_RX = re.compile(r"^(\d+)\.\s+\S")
BAD_SEGMENT_RX = re.compile(r'[<>:"|?*\x00-\x1f]')
# A name Windows keeps for a device, with or without an extension (CON, PRN, AUX, NUL, COM0-9, LPT0-9).
WINDOWS_DEVICE_RX = re.compile(r"^(con|prn|aux|nul|com[0-9]|lpt[0-9])(\..*)?$", re.IGNORECASE)
REPARSE = getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400)
# What an operating system call on a path from an input can raise: OSError, and ValueError for a path the system
# cannot take at all (one longer than Windows allows, or one that holds a NUL). Every call on such a path catches
# both, so either ends in a rule code of the record's own kind (review point R3, mission CURR-TECHNICAL-REVIEW-V02-001).
OS_FAULTS = (OSError, ValueError)
# The deepest nesting the strict readers admit. The real bundle records nest 5 deep and every kit and return
# record 4 or less; a deeper record is refused under its own code before anything walks it.
MAX_DEPTH = 32
BOM = chr(0xFEFF)


class Refusal(Exception):
    """A stop with its problems: [(code, message)]."""

    def __init__(self, problems):
        super().__init__("; ".join("%s: %s" % p for p in problems))
        self.problems = list(problems)


def problem(code, message):
    if code not in CODES:
        raise KeyError("unknown rule code %r" % code)
    return (code, str(message))


def codes_of(problems):
    return sorted({c for c, _m in problems})


# =====================================================================================================
# small helpers
# =====================================================================================================
def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def is_text(data):
    """A file is text when it is valid UTF-8 with no NUL byte; anything else is binary and is never diffed."""
    if b"\x00" in data:
        return False
    try:
        data.decode("utf-8")
    except UnicodeDecodeError:
        return False
    return True


def split_lines(text):
    """Lines that keep their own line endings, split on LF only (so CRLF stays inside a line)."""
    if not text:
        return []
    parts = text.split("\n")
    out = [p + "\n" for p in parts[:-1]]
    if parts[-1]:
        out.append(parts[-1])
    return out


def norm_ws(text):
    """Whitespace runs collapsed to one space, the ends stripped (the pairing rule's normalization)."""
    return re.sub(r"\s+", " ", text or "").strip()


def alike(a, b):
    """The pairing rule: a ratio of PAIRING_RATIO or more after whitespace is normalized."""
    return difflib.SequenceMatcher(None, norm_ws(a), norm_ws(b), autojunk=False).ratio() >= PAIRING_RATIO


def dump_json(obj):
    return (json.dumps(obj, indent=1, ensure_ascii=False) + "\n").encode("utf-8")


def dump_yaml(obj):
    return yaml.safe_dump(obj, sort_keys=False, allow_unicode=True, default_flow_style=False,
                          width=4096).encode("utf-8")


def ascii_text(text):
    """Printed output that does not depend on the console's encoding."""
    return str(text).encode("ascii", "backslashreplace").decode("ascii")


def _shown_path(path, limit=240):
    """A path as a message shows it: whole up to `limit` characters, otherwise its two ends and its length, so a
    path of 40,000 characters does not fill the output."""
    path = str(path)
    if len(path) <= limit:
        return path
    return "%s...%s (a path of %d characters)" % (path[:120], path[-60:], len(path))


def _resolved(path):
    """The path resolved and case-normalized; a path the system cannot resolve (R3) is compared as written."""
    try:
        p = os.path.realpath(os.path.abspath(path))
    except OS_FAULTS:
        p = str(path)
    if p.startswith("\\\\?\\"):
        p = p[4:]
    return os.path.normcase(p)


def _absolute(path):
    """os.path.abspath, or the path as written when the system cannot take it (R3); the call that reads it then
    fails in its own rule code."""
    try:
        return os.path.abspath(path)
    except OS_FAULTS:
        return str(path)


def is_inside(child, parent):
    """Whether child is parent or below it, comparing resolved, case-normalized paths."""
    c, p = _resolved(child), _resolved(parent)
    try:
        return os.path.commonpath([c, p]) == p
    except ValueError:
        return False


def has_state_segment(path):
    parts = re.split(r"[\\/]+", _resolved(path))
    return any(part.lower() == "_state" for part in parts)


def is_link(path):
    """A symbolic link, a junction, or any other reparse point."""
    try:
        st = os.lstat(path)
    except OS_FAULTS:
        return False
    if stat.S_ISLNK(st.st_mode):
        return True
    junction = getattr(os.path, "isjunction", None)
    try:
        if junction is not None and junction(path):
            return True
    except OS_FAULTS:
        return False
    return bool(getattr(st, "st_file_attributes", 0) & REPARSE)


def rel_path_problem(rel):
    """Why a set-relative path is not admitted, or None."""
    if not isinstance(rel, str) or not rel:
        return "an empty path"
    if "\\" in rel:
        return "a backslash"
    if rel.startswith("/") or re.match(r"^[A-Za-z]:", rel):
        return "an absolute path"
    parts = rel.split("/")
    if any(p in ("", ".", "..") for p in parts):
        return "an empty or traversal segment"
    if any(p.lower() == "_state" for p in parts):
        return "a _state segment"
    if any(BAD_SEGMENT_RX.search(p) for p in parts):
        return "a character a path may not hold"
    if any(p.endswith((" ", ".")) for p in parts):
        return "a name that ends in a space or a dot, which Windows cannot write"
    if any(WINDOWS_DEVICE_RX.match(p) for p in parts):
        return "a name Windows keeps for a device"
    return None


def path_collisions(paths):
    """[(first, second, why)] for the paths of one set that cannot both be written on every file system: two that
    differ only in case, or one that is a folder of the other (compared after Unicode case folding). A kit has to
    be writable on Windows, where case is not told apart and a path cannot be a file and a folder at once."""
    out, folded = [], {}
    for p in sorted(paths):
        key = p.casefold()
        if key in folded and folded[key] != p:
            out.append((folded[key], p, "differ only in case"))
        folded.setdefault(key, p)
    for p in sorted(paths):
        parts = p.split("/")
        for n in range(1, len(parts)):
            prefix = "/".join(parts[:n]).casefold()
            if prefix in folded:
                out.append((folded[prefix], p, "are a file and a path below it, so one would be a folder of the "
                                               "other"))
                break
    return out


def _date_text(value):
    if isinstance(value, datetime.date):
        return value.isoformat()
    return value


_CONTAINERS = (dict, list, tuple, set, frozenset)


def _members(value):
    """A container's members, keys of a mapping included, in a stable order."""
    if isinstance(value, dict):
        return list(value.keys()) + list(value.values())
    if isinstance(value, (list, tuple)):
        return list(value)
    return sorted(value, key=repr)


def nesting_exceeds(value, limit):
    """Whether a parsed record nests containers more than `limit` deep. Iterative, and each container is visited
    once, so a YAML structure that refers to itself or shares a part ends."""
    stack, seen = [(value, 1)], set()
    while stack:
        v, depth = stack.pop()
        if not isinstance(v, _CONTAINERS) or id(v) in seen:
            continue
        seen.add(id(v))
        if depth > limit:
            return True
        stack.extend((m, depth + 1) for m in _members(v))
    return False


def has_surrogate_text(text):
    """Whether one string holds a surrogate code point (which UTF-8 cannot hold)."""
    try:
        text.encode("utf-8")
    except UnicodeEncodeError:
        return True
    return False


def surrogate_places(value, where):
    """The places (`where.key[3]...`) of every string of a parsed record, keys included, that holds a surrogate
    code point. Iterative, each container visited once."""
    out, stack, seen = [], [(value, where)], set()
    while stack:
        v, w = stack.pop()
        if isinstance(v, str):
            if has_surrogate_text(v):
                out.append(w)
            continue
        if not isinstance(v, _CONTAINERS) or id(v) in seen:
            continue
        seen.add(id(v))
        if isinstance(v, dict):
            for k, x in v.items():
                kw = "%s.%s" % (w, k if isinstance(k, str) else repr(k))
                if isinstance(k, str) and has_surrogate_text(k):
                    out.append(kw + " (a key)")
                stack.append((x, kw))
        else:
            for n, x in enumerate(v if isinstance(v, (list, tuple)) else sorted(v, key=repr)):
                stack.append((x, "%s[%d]" % (w, n)))
    return sorted(out)


def has_surrogate(value):
    return bool(surrogate_places(value, ""))


# =====================================================================================================
# the strict readers: every record the function reads goes through one of these two
# =====================================================================================================
class RecordError(ValueError):
    """A record the strict readers refuse; the message says why, in words, and names a repeated key."""


def _first_line(exc):
    return (str(exc).splitlines() or [exc.__class__.__name__])[0]


class _StrictYamlLoader(yaml.SafeLoader):
    """yaml.SafeLoader that refuses a mapping holding one key twice, at any depth (a second `<<` merge key too).
    Keys are compared as the values they load as, so `1` and `1.0`, or `true` and `1`, are one key."""

    def construct_mapping(self, node, deep=False):
        if isinstance(node, yaml.MappingNode):
            seen, merges = {}, 0
            for key_node, _value_node in node.value:
                line = key_node.start_mark.line + 1
                if key_node.tag == "tag:yaml.org,2002:merge":
                    merges += 1
                    if merges > 1:
                        raise RecordError("holds the merge key '<<' twice in one mapping (line %d)" % line)
                    continue
                key = self.construct_object(key_node, deep=True)
                try:
                    hash(key)
                except TypeError:
                    continue            # an unhashable key: SafeLoader refuses it itself, below
                if key in seen:
                    raise RecordError("holds the key %r twice in one mapping (lines %d and %d)" % (
                        key, seen[key], line))
                seen[key] = line
        return super().construct_mapping(node, deep=deep)


def strict_yaml(raw):
    """One YAML record from raw bytes, read strictly: UTF-8, no mapping holding one key twice at any depth, and
    nested at most MAX_DEPTH deep. Raises RecordError."""
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise RecordError("is not UTF-8 (%s)" % _first_line(exc)) from None
    try:
        value = yaml.load(text, Loader=_StrictYamlLoader)  # noqa: S506  (a SafeLoader subclass)
    except RecordError:
        raise
    except RecursionError:
        raise RecordError("is nested too deep to read") from None
    except (yaml.YAMLError, ValueError, TypeError, OverflowError) as exc:
        raise RecordError("does not parse (%s)" % _first_line(exc)) from None
    if nesting_exceeds(value, MAX_DEPTH):
        raise RecordError("is nested more than %d deep" % MAX_DEPTH)
    return value


_JSON_SPECIAL_RX = re.compile(r'[\[\]{}"\\]')


def _json_too_deep(text, limit):
    """Whether JSON text opens more than `limit` arrays or objects at once, counted outside strings, before any
    parser sees it. Linear: it visits only brackets, quotes and backslashes."""
    depth, in_string, escaped_at = 0, False, -2
    for m in _JSON_SPECIAL_RX.finditer(text):
        i, ch = m.start(), m.group()
        if in_string:
            if i == escaped_at + 1:
                escaped_at = -2
            elif ch == "\\":
                escaped_at = i
            elif ch == '"':
                in_string = False
            continue
        if ch == '"':
            in_string = True
        elif ch in "[{":
            depth += 1
            if depth > limit:
                return True
        elif ch in "]}":
            depth -= 1
    return False


def _json_object(pairs):
    out = {}
    for k, v in pairs:
        if k in out:
            raise RecordError("holds the key %r twice in one object" % k)
        out[k] = v
    return out


def _json_constant(name):
    raise RecordError("holds %s, which strict JSON does not allow" % name)


def _json_float(text):
    value = float(text)
    if not math.isfinite(value):
        raise RecordError("holds the number %s, which is an infinity as a float" % text[:40])
    return value


def strict_json(raw):
    """One JSON record from raw bytes, read strictly: UTF-8, no object holding one key twice at any depth, no NaN
    and no infinity (written as a constant or as a number too large for a float), and nested at most MAX_DEPTH
    deep. Raises RecordError."""
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise RecordError("is not UTF-8 (%s)" % _first_line(exc)) from None
    if _json_too_deep(text, MAX_DEPTH):
        raise RecordError("is nested more than %d deep" % MAX_DEPTH)
    try:
        return json.loads(text, object_pairs_hook=_json_object, parse_constant=_json_constant,
                          parse_float=_json_float)
    except RecordError:
        raise
    except RecursionError:
        raise RecordError("is nested too deep to read") from None
    except ValueError as exc:
        raise RecordError("is not well-formed JSON (%s)" % _first_line(exc)) from None


# =====================================================================================================
# 1. the two sets
# =====================================================================================================
class FileSet:
    """One pinned set: {kit path: bytes}, with its identity. Kit paths use forward slashes."""

    def __init__(self, form, root, record_sha256, identity):
        self.form = form                    # "bundle_record" or "digest_list"
        self.root = root                    # the folder the set's files are swept in
        self.record_sha256 = record_sha256  # the bundle record's or the list's raw digest
        self.identity = identity            # the bundle id, or None
        self.files = {}                     # kit path -> bytes
        self.sources = {}                   # kit path -> path under the root
        self.units = {}                     # kit path -> unit id (bundle records only)
        self.pages = {}                     # unit id -> kit path of its page (bundle records only)
        self.roles = {}                     # unit id -> role_evidence mapping (bundle records only)


class SetSpec:
    """How the build was told to read one set."""

    def __init__(self, form, record, root=None):
        if form not in ("bundle_record", "digest_list"):
            raise ValueError("form must be bundle_record or digest_list")
        self.form, self.record = form, record
        self.root = root if root is not None else (os.path.dirname(_absolute(record))
                                                   if form == "bundle_record" else None)


def _read_record_bytes(path, label, problems):
    try:
        with open(path, "rb") as fh:
            return fh.read()
    except OS_FAULTS as exc:
        problems.append(problem("SET_RECORD_INVALID", "%s: %s cannot be read (%s)" % (label, path, exc)))
        return None


def _sweep(root, listed, label, problems):
    """Every file under root that the record or list does not name, and every link; never descends a link or
    a `_state` folder (a `_state` folder is reported, unlisted, without being listed)."""
    if is_link(root):
        problems.append(problem("SET_LINK", "%s: the set's root is a link" % label))
        return

    def unlisted_folder(exc):
        problems.append(problem("SET_ROOT_INVALID", "%s: a folder of the set cannot be listed (%s)" % (
            label, _first_line(exc))))
    try:
        _sweep_walk(root, listed, label, problems, unlisted_folder)
    except ValueError as exc:            # a folder the system cannot take at all (R3): os.walk passes it on
        unlisted_folder(exc)


def _sweep_walk(root, listed, label, problems, unlisted_folder):
    for dirpath, dirnames, filenames in os.walk(root, onerror=unlisted_folder):
        keep = []
        for d in sorted(dirnames):
            full = os.path.join(dirpath, d)
            rel = os.path.relpath(full, root).replace("\\", "/")
            if is_link(full):
                problems.append(problem("SET_LINK", "%s: %s is a link" % (label, rel)))
            elif d.lower() == "_state":
                problems.append(problem("SET_FILE_UNLISTED", "%s: %s is a _state folder the set does not name"
                                        % (label, rel)))
            else:
                keep.append(d)
        dirnames[:] = keep
        for name in sorted(filenames):
            full = os.path.join(dirpath, name)
            rel = os.path.relpath(full, root).replace("\\", "/")
            if is_link(full):
                problems.append(problem("SET_LINK", "%s: %s is a link" % (label, rel)))
            elif rel not in listed:
                problems.append(problem("SET_FILE_UNLISTED", "%s: %s is in the set's folder and not listed"
                                        % (label, rel)))


def _read_listed(fileset, entries, label, problems):
    """entries: [(kit path, path under root, sha256)]. Reads and verifies every listed file."""
    for kit_path, rel, digest in entries:
        full = os.path.join(fileset.root, *rel.split("/"))
        if not os.path.isfile(full) or is_link(full):
            if not is_link(full):
                problems.append(problem("SET_FILE_MISSING", "%s: %s is listed and not in the set's folder"
                                        % (label, _shown_path(rel))))
            continue
        try:
            with open(full, "rb") as fh:
                data = fh.read()
        except OS_FAULTS as exc:
            problems.append(problem("SET_FILE_MISSING", "%s: %s is listed and cannot be read (%s)" % (
                label, rel, _first_line(exc))))
            continue
        if sha256_bytes(data) != digest:
            problems.append(problem("SET_DIGEST_MISMATCH", "%s: %s does not match its digest" % (label, rel)))
            continue
        fileset.files[kit_path] = data
        fileset.sources[kit_path] = rel


def read_bundle_set(record_path, input_root, label):
    """A set from a Course Draft bundle record: files taken at each entry's `source`, placed at its `dest`."""
    problems = []
    raw = _read_record_bytes(record_path, label, problems)
    if raw is None:
        raise Refusal(problems)
    try:
        rec = strict_yaml(raw)
    except RecordError as exc:
        raise Refusal([problem("SET_RECORD_INVALID", "%s: the bundle record %s" % (label, exc))]) from None
    if not isinstance(rec, dict) or rec.get("schema_type") != BUNDLE_SCHEMA:
        raise Refusal([problem("SET_RECORD_INVALID", "%s: not a %s record" % (label, BUNDLE_SCHEMA))])
    places = surrogate_places(rec, "record")
    if places:
        raise Refusal([problem("SET_RECORD_INVALID", "%s: the bundle record holds a surrogate code point at %s" % (
            label, ", ".join(places[:5])))])
    for part in ("labs", "downloads"):
        if rec.get(part):
            raise Refusal([problem("SET_RECORD_INVALID", "%s: the record carries %s; version 0.1 reads a Course "
                                   "Draft's pages and figures only" % (label, part))])
    bundle_root = rec.get("bundle_root")
    pages, assets = rec.get("pages"), rec.get("assets")
    if not isinstance(bundle_root, str) or rel_path_problem(bundle_root) or not isinstance(pages, list) \
            or not isinstance(assets, list):
        raise Refusal([problem("SET_RECORD_INVALID", "%s: the record needs a relative bundle_root and the "
                               "lists pages and assets" % label)])
    root = os.path.join(_absolute(input_root), *bundle_root.split("/"))
    if not os.path.isdir(root):
        raise Refusal([problem("SET_ROOT_INVALID", "%s: the set's root %s is not a folder" % (label, bundle_root))])
    fileset = FileSet("bundle_record", root, sha256_bytes(raw),
                      rec.get("bundle_id") if isinstance(rec.get("bundle_id"), str) else None)
    entries, seen_dest, seen_src = [], set(), set()
    for kind, lst in (("page", pages), ("asset", assets)):
        for n, e in enumerate(lst):
            where = "%s: %s %d" % (label, kind, n + 1)
            if not isinstance(e, dict):
                problems.append(problem("SET_RECORD_INVALID", "%s is not a mapping" % where))
                continue
            dest, src, digest, unit = e.get("dest"), e.get("source"), e.get("sha256"), e.get("unit_id")
            if not isinstance(digest, str) or not SHA_RX.match(digest) or not isinstance(unit, str) \
                    or not UNIT_RX.match(unit):
                problems.append(problem("SET_RECORD_INVALID", "%s needs a unit_id and a 64-hex sha256" % where))
                continue
            bad = rel_path_problem(dest) or rel_path_problem(src)
            if bad or not src.startswith(bundle_root + "/"):
                problems.append(problem("SET_PATH_ESCAPES", "%s: %s (dest %r, source %r)" % (
                    where, bad or "a source outside the bundle root", dest, src)))
                continue
            if dest in seen_dest or src in seen_src:
                problems.append(problem("SET_DUPLICATE_PATH", "%s: dest %r or source %r repeats" % (where, dest, src)))
                continue
            seen_dest.add(dest)
            seen_src.add(src)
            entries.append((dest, src[len(bundle_root) + 1:], digest))
            fileset.units[dest] = unit
            if kind == "page":
                if unit in fileset.pages:
                    problems.append(problem("SET_DUPLICATE_PATH", "%s: a second page for %s" % (where, unit)))
                    continue
                fileset.pages[unit] = dest
                roles = e.get("role_evidence")
                fileset.roles[unit] = roles if isinstance(roles, dict) else {}
    if not problems:
        for first, second, why in path_collisions([dest for dest, _r, _d in entries]):
            problems.append(problem("SET_DUPLICATE_PATH", "%s: the kit paths %r and %r %s" % (label, first, second, why)))
        for first, second, why in path_collisions(sorted(seen_src)):
            problems.append(problem("SET_DUPLICATE_PATH", "%s: the sources %r and %r %s" % (label, first, second, why)))
    if not problems:
        _sweep(root, {rel for _k, rel, _d in entries}, label, problems)
    if not problems:
        _read_listed(fileset, entries, label, problems)
    if problems:
        raise Refusal(problems)
    return fileset


def read_list_set(list_path, root, label):
    """A set from a digest list (lines of `<sha256> *<relative path>`) with its root folder."""
    problems = []
    raw = _read_record_bytes(list_path, label, problems)
    if raw is None:
        raise Refusal(problems)
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        raise Refusal([problem("SET_RECORD_INVALID", "%s: the digest list is not UTF-8" % label)])
    if root is None or not os.path.isdir(root):
        raise Refusal([problem("SET_ROOT_INVALID", "%s: the set's root %s is not a folder" % (label, root))])
    fileset = FileSet("digest_list", _absolute(root), sha256_bytes(raw), None)
    entries, seen = [], set()
    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines = lines[:-1]
    for n, line in enumerate(lines):
        m = LIST_LINE_RX.match(line.rstrip("\r"))
        if not m:
            problems.append(problem("SET_RECORD_INVALID", "%s: line %d is not `<sha256> *<path>`" % (label, n + 1)))
            continue
        digest, rel = m.group(1), m.group(2)
        bad = rel_path_problem(rel)
        if bad:
            problems.append(problem("SET_PATH_ESCAPES", "%s: line %d: %s (%r)" % (label, n + 1, bad, rel)))
            continue
        if rel in seen:
            problems.append(problem("SET_DUPLICATE_PATH", "%s: line %d repeats %r" % (label, n + 1, rel)))
            continue
        seen.add(rel)
        entries.append((rel, rel, digest))
    if not problems:
        for first, second, why in path_collisions(seen):
            problems.append(problem("SET_DUPLICATE_PATH", "%s: the paths %r and %r %s" % (label, first, second, why)))
    if not problems:
        _sweep(fileset.root, seen, label, problems)
    if not problems:
        _read_listed(fileset, entries, label, problems)
    if problems:
        raise Refusal(problems)
    return fileset


def read_set(spec, label):
    if spec.form == "bundle_record":
        return read_bundle_set(spec.record, spec.root, label)
    return read_list_set(spec.record, spec.root, label)


# =====================================================================================================
# 2. the edit list
# =====================================================================================================
def _blank(line):
    return not line.strip()


def _paragraphs(lines, a, b):
    """(start, end) of each maximal run of non-blank lines within lines[a:b]."""
    out, k = [], a
    while k < b:
        if _blank(lines[k]):
            k += 1
            continue
        s = k
        while k < b and not _blank(lines[k]):
            k += 1
        out.append((s, k))
    return out


def line_edits(old, new):
    """The edits between two lists of lines (each keeping its line ending), as (i1, i2, j1, j2): old[i1:i2] is
    replaced by new[j1:j2]. The rule (docs/technical-review-model.md, "The edit rule"):

      1. Lines are matched with difflib.SequenceMatcher, blank lines as junk (never anchors), autojunk off.
      2. A run of changed lines between two unchanged non-blank lines is one run: unchanged blank lines inside
         it do not end it.
      3. A run is split by paragraph: from the front, then from the back, an earlier paragraph and its later
         counterpart that are alike (the pairing rule, a ratio of 0.6 or more) become an edit of their own when
         the blank lines before them (from the front) or after them (from the back) are the same in both
         files; a pair that is byte-identical gives no edit. What is left in the middle is one edit, without
         the blank lines both files share at its two ends.
    """
    sm = difflib.SequenceMatcher(_blank, old, new, autojunk=False)
    runs, cur = [], None
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            if cur is not None and all(_blank(x) for x in old[i1:i2]):
                cur = [cur[0], i2, cur[2], j2]
                continue
            if cur is not None:
                runs.append(cur)
                cur = None
        elif cur is None:
            cur = [i1, i2, j1, j2]
        else:
            cur = [cur[0], i2, cur[2], j2]
    if cur is not None:
        runs.append(cur)
    out = []
    for i1, i2, j1, j2 in runs:
        op, np_ = _paragraphs(old, i1, i2), _paragraphs(new, j1, j2)
        ci, cj, ei, ej = i1, j1, i2, j2
        front, back = [], []
        while op and np_:
            (s1, e1), (s2, e2) = op[0], np_[0]
            if old[ci:s1] != new[cj:s2] or not alike("".join(old[s1:e1]), "".join(new[s2:e2])):
                break
            if old[s1:e1] != new[s2:e2]:
                front.append((s1, e1, s2, e2))
            ci, cj = e1, e2
            op.pop(0)
            np_.pop(0)
        while op and np_:
            (s1, e1), (s2, e2) = op[-1], np_[-1]
            if old[e1:ei] != new[e2:ej] or not alike("".join(old[s1:e1]), "".join(new[s2:e2])):
                break
            if old[s1:e1] != new[s2:e2]:
                back.insert(0, (s1, e1, s2, e2))
            ei, ej = s1, s2
            op.pop()
            np_.pop()
        while ci < ei and cj < ej and _blank(old[ci]) and old[ci] == new[cj]:
            ci, cj = ci + 1, cj + 1
        while ci < ei and cj < ej and _blank(old[ei - 1]) and old[ei - 1] == new[ej - 1]:
            ei, ej = ei - 1, ej - 1
        mid = [(ci, ei, cj, ej)] if (ci < ei or cj < ej) else []
        out += front + mid + back
    return out


def _is_markdown(path):
    return path.lower().endswith((".qmd", ".md"))


def heading_lines(text):
    """[(0-based line index, level, heading text, full heading line)] outside fenced blocks."""
    prose = bundle_check.strip_fences(text).split("\n")
    out = []
    for i, line in enumerate(prose):
        m = HEADING_RX.match(line.rstrip("\r"))
        if m:
            out.append((i, len(m.group(1)), m.group(2), line.rstrip("\r").rstrip()))
    return out


def _heading_at_or_above(heads, line_index):
    best = None
    for i, _level, _title, full in heads:
        if i <= line_index:
            best = full
        else:
            break
    return best


def _words(path, text):
    if text is None or not path.lower().endswith(".qmd"):
        return None
    return draft.prose_word_count(text)


def _edit(path, kind, unit, **kw):
    e = {"edit_id": None, "path": path, "kind": kind, "unit": unit,
         "earlier_file": None, "earlier_line": None, "earlier_lines": 0, "earlier_heading": None,
         "later_file": None, "later_line": None, "later_lines": 0, "later_heading": None,
         "removed": None, "added": None, "words_removed": None, "words_added": None,
         "earlier_sha256": None, "later_sha256": None, "invisible_difference": None, "invisible_characters": None}
    e.update(kw)
    e["invisible_characters"] = invisible_characters(e["removed"], e["added"])
    return e


# A difference a reader cannot see in EDITS.md: the five kinds, in the order EDITS.md names them. The first three
# came with the corrective CURR-TECHNICAL-REVIEW-V01-002; the last line ending and blank lines with review point R2
# (mission CURR-TECHNICAL-REVIEW-V02-001), because EDITS.md shows a text without its final line endings.
INVISIBLE_KINDS = ("line endings", "trailing spaces or tabs", "a byte-order mark", "the last line ending",
                   "blank lines")
INVISIBLE_WORDS = {"line endings": "their line endings", "trailing spaces or tabs": "trailing spaces or tabs",
                   "a byte-order mark": "a byte-order mark at the start of the file",
                   "the last line ending": "whether they end in a line ending",
                   "blank lines": "blank lines"}
_TRAILING_RX = re.compile(r"[ \t]+(?=\r\n|\n|\r|\Z)")


def _made_alike(text, at_start, kinds):
    """The text with the named kinds of unseen difference taken away, always in one order: a leading byte-order
    mark, then line endings, then trailing spaces and tabs, then blank lines (every line that is empty or holds only
    spaces and tabs), then whether the text ends in a line ending (one is added where it does not)."""
    if "a byte-order mark" in kinds and at_start and text.startswith(BOM):
        text = text[1:]
    if "line endings" in kinds:
        text = text.replace("\r\n", "\n").replace("\r", "\n")
    if "trailing spaces or tabs" in kinds:
        text = _TRAILING_RX.sub("", text)
    if "blank lines" in kinds:
        text = "".join(ln for ln in split_lines(text) if ln.strip(" \t\r\n"))
    if "the last line ending" in kinds and text and not text.endswith(("\n", "\r")):
        text += "\n"                    # whether a text ends in a line ending at all; which ending is `line endings`
    return text


def invisible_difference(removed, added, removed_at_start, added_at_start):
    """For a text edit whose two texts are equal once the five kinds of unseen difference are taken away (line
    endings made the same, trailing spaces and tabs removed from each line, a leading byte-order mark removed only
    where a text starts the file, blank lines removed, and a line ending given to a text that ends without one): the
    kinds that make up the whole difference, in INVISIBLE_KINDS order. An insertion or a removal whose text is only
    blank lines is a difference in blank lines. None for an edit that differs in words."""
    if removed == added:
        return None
    if not removed or not added:
        text = removed or added or ""
        return ["blank lines"] if text and not text.strip(" \t\r\n") else None
    every = set(INVISIBLE_KINDS)
    if _made_alike(removed, removed_at_start, every) != _made_alike(added, added_at_start, every):
        return None
    whole = [k for k in INVISIBLE_KINDS if _made_alike(removed, removed_at_start, every - {k})
             != _made_alike(added, added_at_start, every - {k})]
    alone = [k for k in INVISIBLE_KINDS if _made_alike(removed, removed_at_start, {k})
             == _made_alike(added, added_at_start, {k})]
    return whole or alone or list(INVISIBLE_KINDS)


def invisible_sentence(kinds):
    return "Nothing visible differs: the two texts differ only in %s." % " and in ".join(
        INVISIBLE_WORDS[k] for k in kinds)


def is_unseen_character(ch):
    """A character a reader of EDITS.md cannot see (review point R2): a space other than U+0020, a line or
    paragraph separator, a format character such as a zero-width space or a byte-order mark, a combining mark,
    and a control character other than tab, line feed and carriage return."""
    if ch in "\t\n\r":
        return False
    cat = unicodedata.category(ch)
    return (cat == "Zs" and ch != " ") or cat in ("Zl", "Zp", "Cf", "Mn", "Mc", "Me", "Cc")


def _code_point_name(ch):
    return unicodedata.name(ch, "a character with no name")


def invisible_characters(removed, added):
    """Every character of an edit's two texts that a reader cannot see, as {text, line, column, code_point, name}
    (line and column 1-based within that text, the column counted in characters), in order; None when there is
    none. EDITS.md shows the same beside each text, by code point (review point R2)."""
    out = []
    for side, text in (("removed", removed), ("added", added)):
        if not text:
            continue
        for n, line in enumerate(text.split("\n")):
            for col, ch in enumerate(line):
                if is_unseen_character(ch):
                    out.append({"text": side, "line": n + 1, "column": col + 1, "code_point": "U+%04X" % ord(ch),
                                "name": _code_point_name(ch)})
    return out or None


def invisible_characters_line(chars, side):
    """The one line EDITS.md prints beside a text that holds characters a reader cannot see."""
    rows = [c for c in chars or [] if c["text"] == side]
    if not rows:
        return None
    return "Characters that cannot be seen in the %s text, by code point: %s." % (side, "; ".join(
        "%s %s at line %d, column %d" % (c["code_point"], c["name"], c["line"], c["column"]) for c in rows))


def compute_edits(earlier, later):
    """Every edit between the two sets, file by file, in order of path and position, with ids e001 on."""
    edits = []
    for path in sorted(set(earlier.files) | set(later.files)):
        a, b = earlier.files.get(path), later.files.get(path)
        if a is not None and b is not None and a == b:
            continue
        unit = later.units.get(path) or earlier.units.get(path)
        if a is None:
            text = b.decode("utf-8") if is_text(b) else None
            heads = heading_lines(text) if text is not None and _is_markdown(path) else []
            n = len(split_lines(text)) if text is not None else None
            edits.append(_edit(path, KIND_ADDED, unit, later_file="after/" + path,
                               later_line=1 if text is not None else None, later_lines=n or 0,
                               later_heading=_heading_at_or_above(heads, 0) if heads else None,
                               added=text, words_added=_words(path, text), later_sha256=sha256_bytes(b)))
            continue
        if b is None:
            text = a.decode("utf-8") if is_text(a) else None
            heads = heading_lines(text) if text is not None and _is_markdown(path) else []
            n = len(split_lines(text)) if text is not None else None
            edits.append(_edit(path, KIND_REMOVED, unit, earlier_file="before/" + path,
                               earlier_line=1 if text is not None else None, earlier_lines=n or 0,
                               earlier_heading=_heading_at_or_above(heads, 0) if heads else None,
                               removed=text, words_removed=_words(path, text), earlier_sha256=sha256_bytes(a)))
            continue
        if not (is_text(a) and is_text(b)):
            edits.append(_edit(path, KIND_BINARY, unit, earlier_file="before/" + path, later_file="after/" + path,
                               earlier_lines=None, later_lines=None,
                               earlier_sha256=sha256_bytes(a), later_sha256=sha256_bytes(b)))
            continue
        ta, tb = a.decode("utf-8"), b.decode("utf-8")
        old, new = split_lines(ta), split_lines(tb)
        ha = heading_lines(ta) if _is_markdown(path) else []
        hb = heading_lines(tb) if _is_markdown(path) else []
        for i1, i2, j1, j2 in line_edits(old, new):
            removed, added = "".join(old[i1:i2]), "".join(new[j1:j2])
            kind = KIND_REPLACED if (removed and added) else (KIND_INSERTED if added else KIND_DELETED)
            anchor_a = i1 if i2 > i1 else i1 - 1
            anchor_b = j1 if j2 > j1 else j1 - 1
            edits.append(_edit(path, kind, unit, earlier_file="before/" + path, earlier_line=i1 + 1,
                               earlier_lines=i2 - i1,
                               earlier_heading=_heading_at_or_above(ha, anchor_a) if anchor_a >= 0 else None,
                               later_file="after/" + path, later_line=j1 + 1, later_lines=j2 - j1,
                               later_heading=_heading_at_or_above(hb, anchor_b) if anchor_b >= 0 else None,
                               removed=removed, added=added, words_removed=_words(path, removed),
                               words_added=_words(path, added),
                               invisible_difference=invisible_difference(removed, added, i1 == 0, j1 == 0)))
    for n, e in enumerate(edits):
        e["edit_id"] = "e%03d" % (n + 1)
    return edits


def prove_edits(earlier_files, later_files, edits):
    """The three proofs of the edit list, before anything is written. Per file the checks run in order (overlap,
    then the stated places, then the round trip) and the first that fails is reported for that file."""
    problems = []
    by_path = {}
    for e in edits:
        by_path.setdefault(e["path"], []).append(e)
    paths = set(earlier_files) | set(later_files)
    differ = {p for p in paths if earlier_files.get(p) != later_files.get(p)}
    if differ != set(by_path):
        problems.append(problem("EDIT_COVERAGE", "files that differ without an edit: %s; edits of files that do "
                                "not differ: %s" % (sorted(differ - set(by_path)), sorted(set(by_path) - differ))))
    for path, es in sorted(by_path.items()):
        if path not in differ:
            continue
        a, b = earlier_files.get(path), later_files.get(path)
        kinds = [e["kind"] for e in es]
        if a is None or b is None or KIND_BINARY in kinds:
            want = KIND_ADDED if a is None else (KIND_REMOVED if b is None else KIND_BINARY)
            e = es[0]
            ok = len(es) == 1 and kinds[0] == want
            if ok and want == KIND_ADDED:
                ok = e["later_sha256"] == sha256_bytes(b) and (
                    e["added"] is None if not is_text(b) else e["added"] == b.decode("utf-8"))
            elif ok and want == KIND_REMOVED:
                ok = e["earlier_sha256"] == sha256_bytes(a) and (
                    e["removed"] is None if not is_text(a) else e["removed"] == a.decode("utf-8"))
            elif ok:
                ok = e["earlier_sha256"] == sha256_bytes(a) and e["later_sha256"] == sha256_bytes(b)
            if not ok:
                problems.append(problem("EDIT_ROUND_TRIP", "%s: its one %s edit does not give the later file"
                                        % (path, want)))
            continue
        if not (is_text(a) and is_text(b)) or any(k not in TEXT_KINDS for k in kinds):
            problems.append(problem("EDIT_ROUND_TRIP", "%s: text edits on a file that is not text" % path))
            continue
        old, new = split_lines(a.decode("utf-8")), split_lines(b.decode("utf-8"))
        k, prev = 0, None
        bad = None
        for e in es:
            s = e["earlier_line"] - 1
            if s < k:
                bad = ("EDIT_OVERLAP", "%s: %s starts at earlier line %d, inside %s" % (
                    path, e["edit_id"], e["earlier_line"], prev))
                break
            k, prev = s + e["earlier_lines"], e["edit_id"]
        if bad:
            problems.append(problem(*bad))
            continue
        k, assembled, n_lines = 0, [], 0
        for e in es:
            s, c, t, d = e["earlier_line"] - 1, e["earlier_lines"], e["later_line"] - 1, e["later_lines"]
            if "".join(old[s:s + c]) != (e["removed"] or "") or "".join(new[t:t + d]) != (e["added"] or "") \
                    or n_lines + (s - k) != t:
                bad = ("EDIT_PLACE", "%s: %s does not stand at earlier line %d (%d lines) and later line %d (%d "
                       "lines)" % (path, e["edit_id"], e["earlier_line"], c, e["later_line"], d))
                break
            assembled.append("".join(old[k:s]))
            assembled.append(e["added"] or "")
            n_lines += (s - k) + d
            k = s + c
        if bad:
            problems.append(problem(*bad))
            continue
        assembled.append("".join(old[k:]))
        if "".join(assembled).encode("utf-8") != b:
            problems.append(problem("EDIT_ROUND_TRIP", "%s: applying its %d edits to the earlier bytes does not "
                                    "give the later bytes" % (path, len(es))))
    return problems


# =====================================================================================================
# 3. items, sections and the coding list
# =====================================================================================================
def _extent(heads, index, level, n_lines):
    for i, lv, _t, _f in heads:
        if i > index and lv <= level:
            return i
    return n_lines


def page_items(text, roles, label):
    """The worked examples, the transfer example and the numbered practice questions of one page, found from
    the bundle record's own role_evidence. Returns ({"w": [...], "t": [...], "p": [...]}, problems)."""
    lines = split_lines(text)
    raw = [ln.rstrip("\r\n") for ln in lines]
    heads = heading_lines(text)
    prose = bundle_check.strip_fences(text).split("\n")
    problems = []
    found = {"w": [], "t": [], "p": []}

    def locate(anchor, role):
        want = str(anchor or "").strip()
        hits = [h for h in heads if h[3] == want]
        if len(hits) != 1:
            problems.append(problem("ITEM_ROLE_HEADING", "%s: the %s heading %r is %s heading of the page" % (
                label, role, want, "no" if not hits else "more than one")))
            return None
        return hits[0]

    worked = roles.get("worked_examples")
    worked = [worked] if isinstance(worked, str) else (worked if isinstance(worked, list) else [])
    for key, anchors in (("w", worked), ("t", [roles["transfer_example"]] if roles.get("transfer_example") else []),
                         ("p", [roles["low_stakes_practice"]] if roles.get("low_stakes_practice") else [])):
        for anchor in anchors:
            role = {"w": "worked_examples", "t": "transfer_example", "p": "low_stakes_practice"}[key]
            hit = locate(anchor, role)
            if hit is None:
                continue
            i, level, title, _full = hit
            end = _extent(heads, i, level, len(lines))
            if key in ("w", "t"):
                body = "".join(lines[i + 1:end]).strip()
                first = next((k for k in range(i + 1, end) if raw[k].strip()), None)
                found[key].append({"label": title, "line": (first + 1) if first is not None else i + 1,
                                   "heading_line": i + 1, "text": body})
                continue
            cur = None
            for k in range(i + 1, end):
                if NUMBERED_RX.match(prose[k].rstrip("\r")):
                    cur = {"label": "Practice %s" % NUMBERED_RX.match(prose[k]).group(1), "line": k + 1,
                           "heading_line": i + 1, "text": raw[k].strip()}
                    found["p"].append(cur)
                elif cur is not None and raw[k].strip():
                    cur["text"] += "\n" + raw[k].strip()
    return found, problems


def pair(first, second, same_label_needed):
    """The hand-built pairing rule (make_review_kit_2.py, `pair`): equal after whitespace is normalized is
    `same`; alike at a ratio of 0.6 or more, in order, is `changed`; otherwise `new` or `dropped`."""
    fs, ss = [norm_ws(x["text"]) for x in first], [norm_ws(x["text"]) for x in second]
    f_stat, s_stat = [None] * len(first), [None] * len(second)
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, fs, ss, autojunk=False).get_opcodes():
        if tag == "equal":
            for k in range(i2 - i1):
                f_stat[i1 + k], s_stat[j1 + k] = ("same", j1 + k), ("same", i1 + k)
            continue
        fi, sj = list(range(i1, i2)), list(range(j1, j2))
        while fi and sj:
            a, b = fi[0], sj[0]
            ok = difflib.SequenceMatcher(None, fs[a], ss[b], autojunk=False).ratio() >= PAIRING_RATIO
            if same_label_needed:
                ok = ok and norm_ws(first[a]["label"]) == norm_ws(second[b]["label"])
            if not ok:
                break
            f_stat[a], s_stat[b] = ("changed", b), ("changed", a)
            fi.pop(0)
            sj.pop(0)
        for a in fi:
            f_stat[a] = ("dropped", None)
        for b in sj:
            s_stat[b] = ("new", None)
    return f_stat, s_stat


def leaf_blocks(text):
    """Every heading of levels 1 to 3 outside fenced blocks, with the text up to the next such heading."""
    lines = split_lines(text)
    heads = [h for h in heading_lines(text) if h[1] <= 3]
    out = []
    for n, (i, level, title, _full) in enumerate(heads):
        end = heads[n + 1][0] if n + 1 < len(heads) else len(lines)
        body = "".join(lines[i + 1:end])
        out.append({"level": level, "heading": title, "line": i + 1, "text": body.strip(),
                    "words": draft.prose_word_count(body)})
    return out


def _page_kit_file(path, earlier, later, version):
    """Where a version's page bytes stand in the kit: `after/` holds the whole later set and `before/` the
    earlier copy of each file that differs or was removed, so an unchanged earlier page reads from `after/`."""
    if version == "later":
        return "after/" + path
    if later.files.get(path) == earlier.files.get(path):
        return "after/" + path
    return "before/" + path


def compute_items(earlier, later, units):
    """(items, sections, problems) for the named units of two bundle-record sets."""
    problems, items, sections = [], [], []
    for unit in units:
        pages = {}
        for version, fs in (("earlier", earlier), ("later", later)):
            path = fs.pages.get(unit)
            if path is None:
                continue
            text = fs.files[path].decode("utf-8") if is_text(fs.files[path]) else None
            if text is None:
                problems.append(problem("ITEM_ROLE_HEADING", "%s: the %s page of %s is not text" % (path, version, unit)))
                continue
            got, probs = page_items(text, fs.roles.get(unit) or {}, "%s %s" % (version, path))
            problems += probs
            pages[version] = (path, text, got)
        if not pages:
            problems.append(problem("ITEM_UNIT_UNKNOWN", "%s has a page in neither set" % unit))
            continue
        if problems:
            continue
        for key in ("w", "t", "p"):
            e_list = pages["earlier"][2][key] if "earlier" in pages else []
            l_list = pages["later"][2][key] if "later" in pages else []
            e_stat, l_stat = pair(e_list, l_list, same_label_needed=(key != "p"))
            ids = {"earlier": ["E-%s-%s%d" % (unit, key, n + 1) for n in range(len(e_list))],
                   "later": ["L-%s-%s%d" % (unit, key, n + 1) for n in range(len(l_list))]}
            for version, lst, stat_, other in (("earlier", e_list, e_stat, "later"),
                                               ("later", l_list, l_stat, "earlier")):
                for n, it in enumerate(lst):
                    status, twin = stat_[n]
                    path = pages[version][0]
                    items.append({
                        "item_id": ids[version][n], "version": version, "unit": unit, "kind": ITEM_KINDS[key],
                        "label": it["label"], "file": _page_kit_file(path, earlier, later, version),
                        "line": it["line"], "heading_line": it["heading_line"],
                        "words": draft.prose_word_count(it["text"]), "status": status,
                        "counterpart": ids[other][twin] if twin is not None else None,
                        "code": status != "same" or (version == "later" and key == "p"),
                        "text": it["text"]})
        eb = leaf_blocks(pages["earlier"][1]) if "earlier" in pages else []
        lb = leaf_blocks(pages["later"][1]) if "later" in pages else []
        by_head = {}
        for blk in eb:
            by_head.setdefault(blk["heading"], []).append(blk)
        used = set()
        for n, blk in enumerate(lb):
            same_head = by_head.get(blk["heading"]) or []
            twin = same_head.pop(0) if same_head else None
            if twin is not None:
                used.add(id(twin))
            sections.append({"section_id": "L-%s-s%02d" % (unit, n + 1), "version": "later", "unit": unit,
                             "level": blk["level"], "heading": blk["heading"],
                             "file": _page_kit_file(pages["later"][0], earlier, later, "later"),
                             "line": blk["line"], "words": blk["words"],
                             "status": "new" if twin is None else
                             ("same" if norm_ws(twin["text"]) == norm_ws(blk["text"]) else "changed"),
                             "words_earlier": None if twin is None else twin["words"]})
        for n, blk in enumerate(eb):
            if id(blk) not in used:
                sections.append({"section_id": "E-%s-s%02d" % (unit, n + 1), "version": "earlier", "unit": unit,
                                 "level": blk["level"], "heading": blk["heading"],
                                 "file": _page_kit_file(pages["earlier"][0], earlier, later, "earlier"),
                                 "line": blk["line"], "words": blk["words"], "status": "dropped",
                                 "words_earlier": blk["words"]})
    return items, sections, problems


def prove_places(kit_text, items, sections):
    """Every place the kit states for an item or a section, checked by finding the text there.
    kit_text: {kit path: text}."""
    problems = []
    for it in items:
        lines = (kit_text.get(it["file"]) or "").split("\n")
        first = (it["text"].split("\n")[0]).strip()
        line = it["line"]
        ok = isinstance(line, int) and 1 <= line <= len(lines) and (
            not first or lines[line - 1].strip().startswith(first))
        if not ok:
            problems.append(problem("ITEM_PLACE", "%s: its text does not start on %s line %s" % (
                it["item_id"], it["file"], line)))
    for sec in sections:
        lines = (kit_text.get(sec["file"]) or "").split("\n")
        line = sec["line"]
        m = HEADING_RX.match(lines[line - 1].rstrip("\r")) if isinstance(line, int) and 1 <= line <= len(lines) else None
        if not m or m.group(2) != sec["heading"]:
            problems.append(problem("ITEM_PLACE", "%s: its heading is not on %s line %s" % (
                sec["section_id"], sec["file"], line)))
    return problems


def coding_ids(item_ids, seed):
    """Opaque coding ids: 'c' and the first hex digits of HMAC-SHA256(seed, item id). The same seed gives the
    same ids and a different seed different ones; a collision lengthens every id, deterministically."""
    digests = {i: hmac.new(seed.encode("utf-8"), i.encode("utf-8"), hashlib.sha256).hexdigest() for i in item_ids}
    n = 10
    while len({d[:n] for d in digests.values()}) < len(digests):
        n += 2
    return {i: "c" + d[:n] for i, d in digests.items()}


def coding_list(items, seed, scale):
    """(coding list, key). The list holds every item to code once, with its kind, unit and full text, and
    nothing that tells the version; the key, for the withheld folder, maps each coding id back."""
    coded = [i for i in items if i["code"]]
    ids = coding_ids([i["item_id"] for i in coded], seed)
    entries = sorted(({"coding_id": ids[i["item_id"]], "kind": i["kind"], "unit": i["unit"], "text": i["text"]}
                      for i in coded), key=lambda e: e["coding_id"])
    key = sorted(({"coding_id": ids[i["item_id"]], "item_id": i["item_id"], "version": i["version"],
                   "unit": i["unit"], "kind": i["kind"], "status": i["status"], "counterpart": i["counterpart"]}
                  for i in coded), key=lambda e: e["coding_id"])
    return {"schema_type": CODING_SCHEMA, "scale": list(scale), "entries": entries}, key


# =====================================================================================================
# 4. the brief
# =====================================================================================================
REQUEST_FIELDS = {"request_id": (True, ("pattern", ENTRY_ID_RX)), "words": (True, ("text",)),
                  "said_by": (True, ("text",)), "said_on": (True, ("date",)),
                  "standing": (True, ("choice", STANDINGS)), "reading": (False, ("text",))}
RULE_FIELDS = {"rule_id": (True, ("pattern", ENTRY_ID_RX)), "words": (True, ("text",)),
               "said_by": (True, ("text",)), "said_on": (True, ("date",)), "effect": (True, ("text",)),
               "breach": (True, ("choice", BREACHES))}
PROTECTED_FIELDS = {"protection_id": (True, ("pattern", ENTRY_ID_RX)), "words": (True, ("text",)),
                    "said_by": (True, ("text",)), "said_on": (True, ("date",)),
                    "unchanged_files": (True, ("list", ("relpath",), 0)),
                    "protected_ideas": (True, ("list", ("text",), 1)),
                    "not_protected": (True, ("list", ("text",), 0)), "applies_to": (True, ("text",))}
FACT_FIELDS = {"fact_id": (True, ("pattern", ENTRY_ID_RX)), "statement": (True, ("text",)),
               "source": (True, ("text",))}
FINDINGS_FIELDS = {"path": (True, ("path",)), "sha256": (True, ("pattern", SHA_RX)),
                   "carry": (True, ("list", ("text",), 1)), "strip_prefix": (True, ("string",))}
ITEMS_FIELDS = {"units": (True, ("list", ("pattern", UNIT_RX), 1)),
                "coding_scale": (False, ("list", ("text",), 2))}
FORMS_FIELDS = {"kinds_added": (False, ("list", ("text",), 1)), "report_headings": (False, ("list", ("text",), 1)),
                "quote_window": (False, ("int", 0, 50))}
BRIEF_FIELDS = {
    "schema_type": (True, ("string",)),
    "grammar_version": (True, ("string",)),
    "brief_id": (True, ("pattern", BRIEF_ID_RX)),
    "review": (True, ("map", {"review_id": (True, ("pattern", REVIEW_ID_RX)),
                              "revision": (True, ("int", 1, 999))})),
    "subject": (True, ("text",)),
    "finding_letter": (True, ("pattern", LETTER_RX)),
    "surface": (True, ("surface",)),
    "requests": (True, ("list", ("map", REQUEST_FIELDS), 0)),
    "standing_rules": (True, ("list", ("map", RULE_FIELDS), 0)),
    "protected_content": (True, ("list", ("map", PROTECTED_FIELDS), 0)),
    "course_facts": (True, ("list", ("map", FACT_FIELDS), 0)),
    "earlier_findings": (False, ("map", FINDINGS_FIELDS)),
    "items": (False, ("map", ITEMS_FIELDS)),
    "parts": (True, ("list", ("choice", PARTS_0_1), 1)),
    "forms": (False, ("map", FORMS_FIELDS)),
    "withheld": (True, ("list", ("text",), 0)),
}
# The grammar of 0.2.0 (mission CURR-TECHNICAL-REVIEW-V02-001) adds three optional things and changes nothing else:
# the reference records (RS8), the writer's statement of how the numbers of the change were checked (RS10), and the
# part `reference_fit`, which uses the reference records. A brief of 0.1.0 is read as before.
REFERENCE_FIELDS = {"record_id": (True, ("pattern", ENTRY_ID_RX)), "name": (True, ("text",)),
                    "what_it_is": (True, ("text",)), "source": (True, ("text",)), "read_on": (True, ("date",)),
                    "file": (True, ("path",)), "sha256": (True, ("pattern", SHA_RX))}
NUMBER_CHECKS = ("recomputed_from_data", "recomputed_from_displayed_figures", "not_checked")
BRIEF_FIELDS_0_2 = dict(BRIEF_FIELDS)
BRIEF_FIELDS_0_2.update({
    "parts": (True, ("list", ("choice", PARTS), 1)),
    "reference_records": (False, ("list", ("map", REFERENCE_FIELDS), 1)),
    "number_check": (False, ("choice", NUMBER_CHECKS)),
})
# The grammar of 0.3.0 (mission CURR-TECHNICAL-REVIEW-V03-001, R5) adds one optional thing and changes nothing else:
# the finding sets, each a bundle record or a digest list with its digest, named as a brief's earlier and later sets
# are given to the build, so that a carried finding found in another set than this review's earlier set is checked
# against the set it was found in, and the kit pins that set and the file its quote stands in. A carried finding
# names its set in its `found_in`, which the ledger's carry writes (FOUND_IN_KEYS); one that names none is checked
# against the earlier set, as before. A brief of 0.1.0 or 0.2.0 is read as before, and a `found_in` in its carried
# findings means nothing to it.
SET_FORMS = ("bundle_record", "digest_list")
FINDING_SET_FIELDS = {"set_id": (True, ("pattern", ENTRY_ID_RX)), "form": (True, ("choice", SET_FORMS)),
                      "record": (True, ("path",)), "root": (False, ("path",)), "sha256": (True, ("pattern", SHA_RX))}
BRIEF_FIELDS_0_3 = dict(BRIEF_FIELDS_0_2)
BRIEF_FIELDS_0_3.update({"finding_sets": (False, ("list", ("map", FINDING_SET_FIELDS), 1))})
BRIEF_GRAMMARS = {"0.1.0": BRIEF_FIELDS, "0.2.0": BRIEF_FIELDS_0_2, "0.3.0": BRIEF_FIELDS_0_3}
# The set a finding was found in, as the ledger records it from the kit its return was checked against and as its
# carry writes it with the finding: the set's form, its bundle id (or null), the digest of its record or list, its
# number of files, and the prefix that stands before a path of that set in the finding's `file` (`after/` for a kit's
# later set, `before/` for its earlier set, and nothing for a set named directly).
FOUND_IN_KEYS = ("form", "bundle_id", "sha256", "files", "file_prefix")
FILE_PREFIXES = ("after/", "before/", "")
CARRIED_FOLDER = "carried"


def _check_value(value, spec, where, problems):
    """Validate one value against its spec; returns the normalized value (dates as text)."""
    kind = spec[0]
    if kind == "map":
        if not isinstance(value, dict):
            problems.append(problem("BRIEF_VALUE_INVALID", "%s is not a mapping" % where))
            return value
        out = {}
        for k in value:
            if k not in spec[1]:
                problems.append(problem("BRIEF_UNKNOWN_FIELD", "%s.%s is not a field of the brief" % (where, k)))
        for k, (required, sub) in spec[1].items():
            if k not in value:
                if required:
                    problems.append(problem("BRIEF_FIELD_MISSING", "%s.%s is required" % (where, k)))
                continue
            out[k] = _check_value(value[k], sub, "%s.%s" % (where, k), problems)
        return out
    if kind == "list":
        if not isinstance(value, list):
            problems.append(problem("BRIEF_VALUE_INVALID", "%s is not a list" % where))
            return value
        if len(value) < spec[2]:
            problems.append(problem("BRIEF_VALUE_INVALID", "%s needs at least %d entr%s" % (
                where, spec[2], "y" if spec[2] == 1 else "ies")))
        return [_check_value(v, spec[1], "%s[%d]" % (where, n), problems) for n, v in enumerate(value)]
    if kind == "date":
        value = _date_text(value)
        if not isinstance(value, str) or not DATE_RX.match(value):
            problems.append(problem("BRIEF_VALUE_INVALID", "%s is not a date written YYYY-MM-DD" % where))
        return value
    if kind == "text":
        if not isinstance(value, str) or not value.strip():
            problems.append(problem("BRIEF_VALUE_INVALID", "%s is not a non-empty text" % where))
        return value
    if kind == "string":
        if not isinstance(value, str):
            problems.append(problem("BRIEF_VALUE_INVALID", "%s is not a string" % where))
        return value
    if kind == "pattern":
        if not isinstance(value, str) or not spec[1].match(value):
            problems.append(problem("BRIEF_VALUE_INVALID", "%s %r does not have the required form" % (where, value)))
        return value
    if kind == "choice":
        if value not in spec[1]:
            problems.append(problem("BRIEF_VALUE_INVALID", "%s %r is not one of %s" % (where, value, list(spec[1]))))
        return value
    if kind == "int":
        if not isinstance(value, int) or isinstance(value, bool) or not spec[1] <= value <= spec[2]:
            problems.append(problem("BRIEF_VALUE_INVALID", "%s is not a whole number from %d to %d" % (
                where, spec[1], spec[2])))
        return value
    if kind == "relpath":
        bad = rel_path_problem(value)
        if bad:
            problems.append(problem("BRIEF_VALUE_INVALID", "%s: %s" % (where, bad)))
        return value
    if kind == "path":
        if not isinstance(value, str) or not value.strip() or "\x00" in value:
            problems.append(problem("BRIEF_VALUE_INVALID", "%s is not a path" % where))
        return value
    if kind == "surface":
        if value != "public":
            problems.append(problem("BRIEF_SURFACE_NOT_PUBLIC", "%s is %r; version 0.1 handles public material "
                                    "only, and assignments, keys, rubrics and guides wait for a named private-"
                                    "content grant" % (where, value)))
        return value
    raise ValueError(kind)


def check_brief_record(record):
    """(normalized brief, problems) for one parsed brief: the closed grammar and its consistency rules."""
    if not isinstance(record, dict) or record.get("schema_type") != BRIEF_SCHEMA:
        return None, [problem("BRIEF_UNREADABLE", "not a mapping of schema_type %s" % BRIEF_SCHEMA)]
    # A string that UTF-8 cannot hold would stop the render; refusing it here keeps check-brief and build agreed.
    problems = [problem("BRIEF_VALUE_INVALID", "%s holds a surrogate code point" % where)
                for where in surrogate_places(record, "brief")[:5]]
    grammar = BRIEF_GRAMMARS.get(record.get("grammar_version"), BRIEF_FIELDS_0_2)
    brief = _check_value(record, ("map", grammar), "brief", problems)
    if record.get("grammar_version") not in BRIEF_GRAMMAR_VERSIONS:
        problems.append(problem("BRIEF_VALUE_INVALID", "brief.grammar_version is %r, not one of %s" % (
            record.get("grammar_version"), list(BRIEF_GRAMMAR_VERSIONS))))
    if problems:
        return brief, problems
    ids = []
    for section, key in (("requests", "request_id"), ("standing_rules", "rule_id"),
                         ("protected_content", "protection_id"), ("course_facts", "fact_id"),
                         ("reference_records", "record_id"), ("finding_sets", "set_id")):
        ids += [e[key] for e in brief.get(section) or []]
    repeated = sorted({i for i in ids if ids.count(i) > 1})
    if repeated:
        problems.append(problem("BRIEF_VALUE_INVALID", "ids repeat across the brief: %s" % repeated))
    if len(set(brief["parts"])) != len(brief["parts"]):
        problems.append(problem("BRIEF_VALUE_INVALID", "brief.parts repeats a part"))
    for p in brief["protected_content"]:
        if len(set(p["unchanged_files"])) != len(p["unchanged_files"]):
            problems.append(problem("BRIEF_VALUE_INVALID", "%s lists a file twice" % p["protection_id"]))
    items = brief.get("items") or {}
    if items:
        if len(set(items["units"])) != len(items["units"]):
            problems.append(problem("BRIEF_VALUE_INVALID", "brief.items.units repeats a unit"))
        scale = items.get("coding_scale")
        if scale is not None and len({norm_ws(s) for s in scale}) != len(scale):
            problems.append(problem("BRIEF_VALUE_INVALID", "brief.items.coding_scale repeats a value"))
    found = brief.get("earlier_findings")
    if found and len(set(found["carry"])) != len(found["carry"]):
        problems.append(problem("BRIEF_VALUE_INVALID", "brief.earlier_findings.carry repeats an id"))
    forms = brief.get("forms") or {}
    if forms.get("kinds_added"):
        k = forms["kinds_added"]
        if len(set(k)) != len(k) or set(k) & set(BASE_KINDS):
            problems.append(problem("BRIEF_VALUE_INVALID", "brief.forms.kinds_added repeats a kind or one the "
                                    "forms already have"))
    if forms.get("report_headings") and len({norm_ws(h).casefold() for h in forms["report_headings"]}) \
            != len(forms["report_headings"]):
        problems.append(problem("BRIEF_VALUE_INVALID", "brief.forms.report_headings repeats a heading"))
    parts = set(brief["parts"])
    if "edits" not in parts:
        problems.append(problem("BRIEF_PARTS_INCONSISTENT", "every review has the part `edits`"))
    if ("corrections" in parts) != bool(found):
        problems.append(problem("BRIEF_PARTS_INCONSISTENT", "the part `corrections` and earlier_findings go "
                                "together"))
    if ("coding" in parts) != bool(items.get("coding_scale")):
        problems.append(problem("BRIEF_PARTS_INCONSISTENT", "the part `coding` and items.coding_scale go together"))
    refs = brief.get("reference_records") or []
    if ("reference_fit" in parts) != bool(refs):
        problems.append(problem("BRIEF_PARTS_INCONSISTENT", "the part `reference_fit` and reference_records go "
                                "together"))
    names = [reference_kit_path(r).casefold() for r in refs]
    if len(set(names)) != len(names):
        problems.append(problem("BRIEF_VALUE_INVALID", "two reference records have files of one name, so they "
                                "would stand at one place in the kit"))
    for r in refs:
        bad = rel_path_problem(reference_kit_path(r))
        if bad:
            problems.append(problem("BRIEF_VALUE_INVALID", "%s: its file's name is %s" % (r["record_id"], bad)))
    fsets = brief.get("finding_sets") or []
    keys = [(s["form"], s["sha256"]) for s in fsets]
    if len(set(keys)) != len(keys):
        problems.append(problem("BRIEF_VALUE_INVALID", "two finding sets name one record (the same form and digest)"))
    for s in fsets:
        if s["form"] == "digest_list" and not s.get("root"):
            problems.append(problem("BRIEF_VALUE_INVALID", "the finding set %s is a digest list and names no root"
                                    % s["set_id"]))
    return brief, problems


def load_brief(path):
    """(normalized brief, raw bytes, problems) for one brief file."""
    try:
        with open(path, "rb") as fh:
            raw = fh.read()
    except OS_FAULTS as exc:
        return None, None, [problem("BRIEF_UNREADABLE", "%s cannot be read (%s)" % (
            _shown_path(path), _first_line(exc)))]
    try:
        record = strict_yaml(raw)
    except RecordError as exc:
        return None, raw, [problem("BRIEF_UNREADABLE", "the brief %s" % exc)]
    brief, problems = check_brief_record(record)
    return brief, raw, problems


def findings_path(brief, brief_path):
    p = brief["earlier_findings"]["path"]
    return p if os.path.isabs(p) else os.path.join(os.path.dirname(_absolute(brief_path)), *p.split("/"))


def load_carried(brief, brief_path):
    """(carried findings in carry order, problems): the findings file read, digest-checked, and each carried id
    found once with the fields the rechecks need."""
    found = brief.get("earlier_findings")
    if not found:
        return [], []
    path = findings_path(brief, brief_path)
    try:
        with open(path, "rb") as fh:
            raw = fh.read()
    except OS_FAULTS as exc:
        return [], [problem("BRIEF_FINDINGS_FILE", "the earlier findings file cannot be read (%s)" % _first_line(exc))]
    if sha256_bytes(raw) != found["sha256"]:
        return [], [problem("BRIEF_FINDINGS_FILE", "the earlier findings file does not match the brief's digest")]
    try:
        rows = strict_json(raw)
    except RecordError as exc:
        return [], [problem("BRIEF_FINDINGS_FILE", "the earlier findings file %s" % exc)]
    if not isinstance(rows, list) or not all(isinstance(r, dict) for r in rows):
        return [], [problem("BRIEF_FINDINGS_FILE", "the earlier findings file is not an array of objects")]
    places = surrogate_places(rows, "findings")
    if places:
        # every carried object is copied into the kit exactly, and UTF-8 cannot hold a surrogate
        return [], [problem("BRIEF_FINDINGS_FILE", "the earlier findings file holds a surrogate code point at %s"
                            % ", ".join(places[:5]))]
    problems, carried = [], []
    for fid in found["carry"]:
        hits = [r for r in rows if r.get("finding_id") == fid]
        if len(hits) != 1:
            problems.append(problem("BRIEF_FINDINGS_FILE", "%s stands %d times in the findings file" % (fid, len(hits))))
            continue
        f = hits[0]
        place = f.get("place", "line")       # a finding of the 0.1 forms has no place and names one line
        if place not in PLACES:
            problems.append(problem("BRIEF_FINDINGS_FILE", "%s: its place %r is not one of %s" % (fid, place,
                                                                                         list(PLACES))))
            continue
        files = _carried_files(f, place)
        if place == "line" and (not isinstance(f.get("file"), str) or not isinstance(f.get("line"), int)
                                or isinstance(f.get("line"), bool) or f["line"] < 1
                                or not isinstance(f.get("quote"), str) or not f["quote"]):
            problems.append(problem("BRIEF_FINDINGS_FILE", "%s lacks a file, a line or a quote" % fid))
            continue
        if files is None:
            problems.append(problem("BRIEF_FINDINGS_FILE", "%s: its place %r and its file disagree" % (fid, place)))
            continue
        prefix = found["strip_prefix"]
        if names_its_set(brief, f):
            bad_form = found_in_problem(f["found_in"])
            if bad_form:
                problems.append(problem("BRIEF_FINDINGS_FILE", "%s: its found_in %s" % (fid, bad_form)))
                continue
            prefix = f["found_in"]["file_prefix"]
        bad = [x for x in files if not x.startswith(prefix)]
        if bad:
            problems.append(problem("BRIEF_FINDINGS_FILE", "%s: its file %r does not begin with %r" % (
                fid, bad[0], prefix)))
            continue
        carried.append(f)
    return carried, problems


def names_its_set(brief, finding):
    """True when a carried finding names the set it was found in, for this brief: only a brief of grammar 0.3.0 reads
    a carried finding's `found_in` (mission CURR-TECHNICAL-REVIEW-V03-001, R5); to a brief of 0.1.0 or 0.2.0 it means
    nothing, so every such brief reads exactly as before."""
    return brief.get("grammar_version") == "0.3.0" and "found_in" in finding


def found_in_problem(fi):
    """What is wrong with a `found_in` (FOUND_IN_KEYS), or None."""
    if not isinstance(fi, dict) or tuple(sorted(fi)) != tuple(sorted(FOUND_IN_KEYS)):
        return "is not an object with exactly %s" % ", ".join(FOUND_IN_KEYS)
    if fi["form"] not in SET_FORMS or not (isinstance(fi["sha256"], str) and SHA_RX.match(fi["sha256"])):
        return "does not give a set's form (%s) and a 64-hex SHA-256" % " or ".join(SET_FORMS)
    if not (fi["bundle_id"] is None or _text(fi["bundle_id"])) or not _count(fi["files"]) or fi["files"] is None:
        return "does not give a bundle id (or null) and a count of files"
    if fi["file_prefix"] not in FILE_PREFIXES:
        return "gives the file prefix %r, not one of %s" % (fi["file_prefix"], list(FILE_PREFIXES))
    return None


def finding_set_spec(brief_path, fset):
    """The SetSpec of a finding set the brief names; its record and root are relative to the brief's folder, or
    absolute, as the earlier findings file's path is."""
    base = os.path.dirname(_absolute(brief_path))

    def at(p):
        return p if os.path.isabs(p) else os.path.join(base, *p.split("/"))
    root = at(fset["root"]) if fset.get("root") else None
    return SetSpec(fset["form"], at(fset["record"]), root)


def match_finding_sets(brief, carried):
    """({finding id: set id}, problems): each carried finding that names its set matched, by form and digest, to a
    finding set the brief names (BRIEF_FINDING_SET when none is), and every finding set named by at least one."""
    fsets = brief.get("finding_sets") or []
    by_key = {(s["form"], s["sha256"]): s["set_id"] for s in fsets}
    mapping, problems = {}, []
    for f in carried:
        if not names_its_set(brief, f):
            continue
        sid = by_key.get((f["found_in"]["form"], f["found_in"]["sha256"]))
        if sid is None:
            problems.append(problem("BRIEF_FINDING_SET", "%s was found in a %s with SHA-256 %s, which the brief does "
                                    "not name among its finding sets" % (f["finding_id"], f["found_in"]["form"],
                                                                         f["found_in"]["sha256"][:12])))
            continue
        mapping[f["finding_id"]] = sid
    for s in fsets:
        if s["set_id"] not in mapping.values():
            problems.append(problem("BRIEF_FINDING_SET", "the finding set %s is named by no carried finding"
                                    % s["set_id"]))
    return mapping, problems


def check_finding_set_records(brief, brief_path):
    """BRIEF_FINDING_SET for a finding set whose record cannot be read or does not match the brief's digest. The
    build reads each set in full (read_set); this reads its record only, as check-brief reads a reference record."""
    problems = []
    for s in brief.get("finding_sets") or []:
        spec = finding_set_spec(brief_path, s)
        try:
            with open(spec.record, "rb") as fh:
                raw = fh.read()
        except OS_FAULTS as exc:
            problems.append(problem("BRIEF_FINDING_SET", "the finding set %s: its record cannot be read (%s)" % (
                s["set_id"], _first_line(exc))))
            continue
        if sha256_bytes(raw) != s["sha256"]:
            problems.append(problem("BRIEF_FINDING_SET", "the finding set %s: its record does not match the brief's "
                                    "digest" % s["set_id"]))
    return problems


def _carried_files(f, place):
    """The files a carried finding names, by its place (RS8), or None when the place and the file disagree."""
    v = f.get("file")
    if place in ("line", "page"):
        return [v] if isinstance(v, str) and v else None
    if place == "pages":
        return list(v) if isinstance(v, list) and len(v) >= 2 and all(isinstance(x, str) and x for x in v) else None
    return [] if v is None else None


def check_brief_file(path):
    """The path mode for one brief: its grammar, and its findings file when it names one."""
    brief, _raw, problems = load_brief(path)
    if problems:
        return brief, problems
    carried, problems = load_carried(brief, path)
    _references, more = load_references(brief, path)
    problems = problems + more + check_finding_set_records(brief, path)
    if not problems:
        problems = match_finding_sets(brief, carried)[1]
    return brief, problems


def check_brief_against_sets(brief, carried, earlier, later, finding_sets=None, set_of=None):
    """`finding_sets`: {set id: FileSet} of the brief's finding sets; `set_of`: {finding id: set id} of the carried
    findings that name the set they were found in (match_finding_sets)."""
    problems = []
    items = brief.get("items")
    if items and (earlier.form != "bundle_record" or later.form != "bundle_record"):
        problems.append(problem("ITEM_NEEDS_BUNDLE", "the brief names units, and items are found only from a "
                                "bundle record's role_evidence"))
    elif items:
        for unit in items["units"]:
            if unit not in earlier.pages and unit not in later.pages:
                problems.append(problem("ITEM_UNIT_UNKNOWN", "%s has a page in neither set" % unit))
    for p in brief["protected_content"]:
        for path in p["unchanged_files"]:
            a, b = earlier.files.get(path), later.files.get(path)
            if a is None or b is None or a != b:
                problems.append(problem("BRIEF_PROTECTED_CHANGED", "%s: %s is %s" % (
                    p["protection_id"], path, "missing from a set" if a is None or b is None else
                    "not byte for byte the same in both sets")))
    prefix = (brief.get("earlier_findings") or {}).get("strip_prefix", "")
    for f in carried:
        place = f.get("place", "line")
        # R5 (mission CURR-TECHNICAL-REVIEW-V03-001): a finding that names the set it was found in is checked
        # against that set, by the same codes; one that names none, against the earlier set, as before
        sid = (set_of or {}).get(f["finding_id"])
        fs, where = (finding_sets[sid], "its set %s" % sid) if sid else (earlier, "the earlier set")
        cut = len(f["found_in"]["file_prefix"]) if sid else len(prefix)
        rels = [x[cut:] for x in _carried_files(f, place)]
        missing = [r for r in rels if fs.files.get(r) is None or not is_text(fs.files[r])]
        if missing:
            problems.append(problem("BRIEF_FINDINGS_FILE", "%s: %r is not a text file of %s" % (
                f["finding_id"], missing[0], where)))
            continue
        if place != "line":
            continue                      # a whole page, several pages or nothing: no quote to find (RS8)
        rel = rels[0]
        data = fs.files[rel]
        lines = data.decode("utf-8").split("\n")
        if not (f["line"] <= len(lines) and f["quote"] in lines[f["line"] - 1]):
            problems.append(problem("BRIEF_FINDING_QUOTE", "%s: its quote is not on line %d of %s in %s" % (
                f["finding_id"], f["line"], rel, where)))
    return problems


STANDING_WORDS = {"own_words": "in their own words", "accepted_recommendation": "a recommendation accepted by %s"}
BREACH_WORDS = {"refused": "refused", "noted": "noted", "human_decides": "decided by the human"}


def render_requests(brief, carried_ids):
    """REQUESTS.md, deterministically: every words value verbatim in quotation marks, with who and when."""
    out = ["# The brief of this review (generated)", "",
           "Review `%s`, revision %d. Brief `%s`." % (brief["review"]["review_id"], brief["review"]["revision"],
                                                   brief["brief_id"]), "",
           brief["subject"].strip(), "",
           "Every passage in quotation marks below is quoted verbatim, with who said it and when. A reading by "
           "the orchestrating session is introduced as that and kept apart from the words.", ""]
    out += ["## The requests", ""]
    if not brief["requests"]:
        out += ["None.", ""]
    for r in brief["requests"]:
        standing = STANDING_WORDS[r["standing"]]
        if "%s" in standing:
            standing = standing % r["said_by"]
        out += ['**%s.** "%s" (%s, %s; %s)' % (r["request_id"], r["words"], r["said_by"], r["said_on"], standing), ""]
        if r.get("reading"):
            out += ["A reading by the orchestrating session, kept apart from the words: %s" % r["reading"].strip(), ""]
    out += ["## Rules every file must still meet", ""]
    if not brief["standing_rules"]:
        out += ["None.", ""]
    for r in brief["standing_rules"]:
        out += ['**%s.** "%s" (%s, %s)' % (r["rule_id"], r["words"], r["said_by"], r["said_on"]), "",
                "Effect: %s" % r["effect"].strip(), "",
                "A breach is %s." % BREACH_WORDS[r["breach"]], ""]
    out += ["## Protected content", ""]
    if not brief["protected_content"]:
        out += ["None.", ""]
    for p in brief["protected_content"]:
        out += ['**%s.** "%s" (%s, %s)' % (p["protection_id"], p["words"], p["said_by"], p["said_on"]), "",
                "Applies to: %s" % p["applies_to"].strip(), ""]
        if p["unchanged_files"]:
            out += ["Files that must be the same in both sets (the builder checked that they are, byte for byte):", ""]
            out += ["- `%s`" % f for f in p["unchanged_files"]] + [""]
        out += ["The protected ideas:", ""] + ["- %s" % i.strip() for i in p["protected_ideas"]] + [""]
        out += ["Expressly not protected:", ""]
        out += (["- %s" % i.strip() for i in p["not_protected"]] or ["- (nothing is named)"]) + [""]
        out += ["Text that the earlier set already had is not a finding under this rule.", ""]
    out += ["## Course facts", ""]
    if not brief["course_facts"]:
        out += ["None.", ""]
    out += ["- **%s.** %s (source: %s)" % (f["fact_id"], f["statement"].strip(), f["source"].strip())
            for f in brief["course_facts"]]
    if brief["course_facts"]:
        out += [""]
    found = brief.get("earlier_findings")
    if found:
        out += ["## Earlier findings to recheck", "",
                "`earlier-findings.json` holds %d findings, each exactly as it was returned: %s. In each, `file` "
                "names a file of the earlier set once the prefix `%s` is removed. In this kit that file is under "
                "`before/` when it differs or was removed, and under `after/` otherwise. The builder checked that "
                "each quote stands on the line its finding gives." % (len(carried_ids), ", ".join(carried_ids),
                                                                     found["strip_prefix"]), ""]
    items = brief.get("items")
    if items:
        out += ["## Items", "",
                "The worked examples, transfer examples and practice questions of these units are in `items.json` "
                "and `ITEMS.md`: %s." % ", ".join(items["units"]), ""]
        if items.get("coding_scale"):
            out += ["The coding uses this scale, in order: %s. The items to code are in `coding_items.json`, "
                    "which does not say which version each item is." % ", ".join(items["coding_scale"]), ""]
    out += ["## The parts of this review", "", ", ".join(brief["parts"]) + ".", ""]
    out += ["## Withheld from the reviewer", ""]
    out += (["- %s" % w.strip() for w in brief["withheld"]] or ["- (nothing is named)"]) + [""]
    return "\n".join(out)


def brief_words(brief):
    """Every words value of the brief, with where it stands."""
    out = []
    for section, key in (("requests", "request_id"), ("standing_rules", "rule_id"),
                         ("protected_content", "protection_id")):
        out += [(e[key], e["words"]) for e in brief[section]]
    return out


def prove_render(brief, text):
    """The requests file holds every words value verbatim, in quotation marks, after its own entry's id (so one
    entry's words standing inside another's cannot stand in for them)."""
    return [problem("BRIEF_RENDER", "%s: its words do not stand verbatim in the requests file" % eid)
            for eid, words in brief_words(brief) if '**%s.** "%s"' % (eid, words) not in text]


# =====================================================================================================
# 5. the forms of the return
# =====================================================================================================
def report_headings(brief):
    forms = brief.get("forms") or {}
    if forms.get("report_headings"):
        return list(forms["report_headings"])
    out = ["Preflight", "Summary"]
    if brief.get("earlier_findings"):
        out.append("Earlier findings")
    out.append("The requests")
    if "coding" in brief["parts"]:
        out.append("The coding")
    return out + ["What was validated and what was not", "What remains uncertain",
                  "Decisions reserved for the human", "Stop point"]


# The rules that tie a return's rows to each other, stated in forms.json and FORMS.md and checked by check_return.
LINK_RULES = (
    "An edit check's `result` is `finding` exactly when its `finding_ids` is not empty.",
    "A finding whose `edit_id` is not null is listed in the `finding_ids` of that edit's check.",
    "A correction that is not `resolved`, or has `new_problem` true, or names `other_places`, names a finding.",
    "Every finding id a row names is a finding of this return, and every edit id a finding names is an edit of "
    "this kit.",
)


def build_forms(brief, edit_ids, coding, carried_ids):
    forms = brief.get("forms") or {}
    letter = brief["finding_letter"]
    window = forms.get("quote_window", QUOTE_WINDOW_DEFAULT)
    kinds = list(BASE_KINDS) + list(forms.get("kinds_added") or [])
    parts = list(brief["parts"]) + [OUTSIDE_SCOPE]
    files = [
        {"name": "edit_checks.json", "required": True, "id_field": "edit_id", "ids": list(edit_ids),
         "fields": [{"name": "edit_id", "type": "id"},
                    {"name": "what_was_checked", "type": "text", "min_words": MIN_WORDS["what_was_checked"]},
                    {"name": "recomputed", "type": "recomputed"},
                    {"name": "result", "type": "choice", "values": list(RESULTS)},
                    {"name": "finding_ids", "type": "finding_ids"}]},
        {"name": "findings.json", "required": True, "id_field": "finding_id", "ids": None,
         "fields": [{"name": "finding_id", "type": "finding_id"},
                    {"name": "part", "type": "choice", "values": parts},
                    {"name": "unit", "type": "unit_or_null"},
                    {"name": "place", "type": "choice", "values": list(PLACES)},
                    {"name": "file", "type": "place_file"},
                    {"name": "line", "type": "place_line"},
                    {"name": "edit_id", "type": "edit_or_null"},
                    {"name": "quote", "type": "place_quote"},
                    {"name": "kind", "type": "choice", "values": kinds},
                    {"name": "what_is_wrong", "type": "text"},
                    {"name": "evidence", "type": "text"},
                    {"name": "proposed_action", "type": "text"},
                    {"name": "finding_class", "type": "choice", "values": list(FINDING_CLASSES)},
                    {"name": "priority", "type": "choice", "values": list(LOW_MEDIUM_HIGH)},
                    {"name": "confidence", "type": "choice", "values": list(LOW_MEDIUM_HIGH)}]},
    ]
    if carried_ids:
        files.append(
            {"name": "corrections.json", "required": True, "id_field": "finding_id", "ids": list(carried_ids),
             "fields": [{"name": "finding_id", "type": "id"},
                        {"name": "judgment", "type": "choice", "values": list(JUDGMENTS)},
                        {"name": "new_problem", "type": "boolean"},
                        {"name": "other_places", "type": "places"},
                        {"name": "evidence", "type": "text", "min_words": MIN_WORDS["evidence_correction"]},
                        {"name": "finding_ids", "type": "finding_ids"}]})
    if coding is not None:
        files.append(
            {"name": "levels.json", "required": True, "id_field": "coding_id",
             "ids": [e["coding_id"] for e in coding["entries"]],
             "fields": [{"name": "coding_id", "type": "id"},
                        {"name": "level", "type": "choice", "values": list(coding["scale"])},
                        {"name": "reason", "type": "text", "min_words": MIN_WORDS["reason"]}]})
    files += [
        {"name": "observations.json", "required": True, "id_field": "observation_id", "ids": None,
         "fields": [{"name": "observation_id", "type": "observation_id"},
                    {"name": "file", "type": "kit_file"},
                    {"name": "line", "type": "line"},
                    {"name": "quote", "type": "text"},
                    {"name": "note", "type": "text"}]},
        {"name": "TECHNICAL_REVIEW.md", "required": True, "headings": report_headings(brief)},
        {"name": "manifest.json", "required": True,
         "fields": [{"name": "name", "type": "text"}, {"name": "bytes", "type": "count"},
                    {"name": "sha256", "type": "sha256"}]},
    ]
    return {"schema_type": FORMS_SCHEMA, "grammar_version": GRAMMAR_VERSION,
            "contract": "contract:technical_review_return",
            "review_id": brief["review"]["review_id"], "brief_id": brief["brief_id"],
            "finding_id_pattern": "^%s-[0-9]{3}$" % letter, "observation_id_pattern": "^O-[0-9]{3}$",
            "quote_window": window, "allowed_folder": RETURN_FOLDER_ALLOWED,
            "recomputed_fields": [{"name": "quantity", "type": "text"}, {"name": "page_value", "type": "string"},
                                  {"name": "reviewer_value", "type": "string"}, {"name": "agrees", "type": "boolean"}],
            "link_rules": list(LINK_RULES),
            "files": files}


TYPE_WORDS = {"id": "one of the ids listed for this file", "text": "a non-empty text",
              "string": "a text, which may be empty", "boolean": "true or false",
              "line": "a line number, 1 or more", "kit_file": "a path of a pinned kit file, with forward slashes",
              "edit_or_null": "an edit id, or null when the row is not about one edit",
              "unit_or_null": "a unit id, or null", "finding_ids": "a list of this return's finding ids",
              "finding_id": "the finding id pattern", "observation_id": "the observation id pattern",
              "places": "a list of `<kit file>:<line>` places", "recomputed": "a list of recomputed entries",
              "count": "a whole number of bytes", "sha256": "a 64-hex SHA-256", "choice": "one of the values listed",
              # RS8: the place of a finding
              "place_file": "the path of a pinned kit file for the place `line` or `page`, a list of two or more for "
                            "`pages`, or null for `absent`",
              "place_line": "a line number, 1 or more, for the place `line`; null otherwise",
              "place_quote": "the exact words at that line, for the place `line`; null otherwise"}


def render_forms(forms):
    out = ["# The forms of the return (generated)", "",
           "The same forms as `forms.json`. Write each file below in `return/`, and nothing else there except "
           "working files under `return/%s/`, which are not read. Every JSON file is an array of objects with "
           "exactly the fields given, written in UTF-8." % forms["allowed_folder"], "",
           "- A finding's id matches `%s`; an observation's id matches `%s`." % (
               forms["finding_id_pattern"], forms["observation_id_pattern"]),
           "- A quote must stand within %d lines of its stated line, in the kit file the row names." % forms["quote_window"]]
    out += ["- %s" % rule for rule in forms["link_rules"]]
    out += ["- `manifest.json` lists every other file at the top of `return/`, with its bytes and its SHA-256.", ""]
    for f in forms["files"]:
        out += ["## `%s`" % f["name"], ""]
        if "headings" in f:
            out += ["The report, in plain words, with these headings in this order:", ""]
            out += ["%d. %s" % (n + 1, h) for n, h in enumerate(f["headings"])] + [""]
            continue
        if f.get("ids"):
            out += ["One row for each of these %d ids (`%s`): %s." % (len(f["ids"]), f["id_field"], ", ".join(f["ids"])), ""]
        out += ["| Field | Form |", "|---|---|"]
        for fld in f["fields"]:
            form = TYPE_WORDS[fld["type"]]
            if fld.get("values"):
                form += ": " + ", ".join("`%s`" % v for v in fld["values"])
            if fld.get("min_words"):
                form += " (at least %d words)" % fld["min_words"]
            out.append("| `%s` | %s |" % (fld["name"], form))
        out.append("")
        if f["name"] == "edit_checks.json":
            out += ["Each entry of `recomputed` has exactly: %s." % ", ".join(
                "`%s` (%s)" % (r["name"], TYPE_WORDS[r["type"]]) for r in forms["recomputed_fields"]), ""]
    return "\n".join(out)


# =====================================================================================================
# 6. the readable lists
# =====================================================================================================
def _fence(text):
    shown = (text or "").replace("\r\n", "\n").rstrip("\n")
    mark = "````"
    while mark in shown:
        mark += "`"
    return [mark + "text"] + (shown.split("\n") if shown else []) + [mark]


def render_edits(edits):
    files = []
    for e in edits:
        if not files or files[-1][0] != e["path"]:
            files.append((e["path"], []))
        files[-1][1].append(e)
    out = ["# The edits between the two sets (generated)", "",
           "The same list as `edits.json`: %d edit%s in %d file%s. Each edit shows the text the earlier file had "
           "and the text the later file has, in full (line endings as in `edits.json`). `before/` holds the earlier "
           "copy of each file that differs or was removed, and `after/` the whole later set. Lines are where each "
           "text starts. An edit whose two texts differ only in what cannot be seen here says so in one line, and a "
           "character that cannot be seen is named by its code point beside its text. No text from the writer of "
           "the change is here." % (
               len(edits), "" if len(edits) == 1 else "s", len(files), "" if len(files) == 1 else "s"), ""]
    for path, es in files:
        unit = es[0]["unit"]
        out += ["## `%s`%s: %d edit%s" % (path, " (%s)" % unit if unit else "", len(es), "" if len(es) == 1 else "s"), ""]
        current = object()
        for e in es:
            head = e["later_heading"] if e["later_heading"] is not None else e["earlier_heading"]
            if head != current:
                current = head
                out += ["### Under %s" % ("`%s`" % head if head else "no heading"), ""]
            out += ["#### %s: %s" % (e["edit_id"], e["kind"]), ""]
            where = []
            if e["earlier_file"]:
                where.append("`%s`%s" % (e["earlier_file"], "" if e["earlier_line"] is None else
                                         " line %d, %d line%s" % (e["earlier_line"], e["earlier_lines"],
                                                                  "" if e["earlier_lines"] == 1 else "s")))
            if e["later_file"]:
                where.append("`%s`%s" % (e["later_file"], "" if e["later_line"] is None else
                                         " line %d, %d line%s" % (e["later_line"], e["later_lines"],
                                                                  "" if e["later_lines"] == 1 else "s")))
            words = ""
            if e["words_removed"] is not None or e["words_added"] is not None:
                words = " Prose words removed %s, added %s." % (
                    0 if e["words_removed"] is None else e["words_removed"],
                    0 if e["words_added"] is None else e["words_added"])
            out += ["; ".join(where) + "." + words, ""]
            if e["kind"] == KIND_BINARY or (e["removed"] is None and e["added"] is None):
                out += ["A binary file: no text is shown. Earlier SHA-256 `%s`; later SHA-256 `%s`." % (
                    e["earlier_sha256"], e["later_sha256"]), ""]
                continue
            if e.get("invisible_difference"):
                out += [invisible_sentence(e["invisible_difference"]), ""]
            for kind_absent, side, label in ((KIND_ADDED, "removed", "Removed:"), (KIND_REMOVED, "added", "Added:")):
                if e["kind"] == kind_absent:
                    continue
                out += [label, ""] + (_fence(e[side]) if e[side] else ["(nothing)"]) + [""]
                line = invisible_characters_line(e.get("invisible_characters"), side)
                if line:
                    out += [line, ""]
    return "\n".join(out)


def _cell(text):
    return norm_ws(str(text)).replace("|", "/")


def render_items(items, sections, units):
    coded = [i for i in items if i["code"]]
    out = ["# The items and sections of %s (generated)" % ", ".join(units), "",
           "The same lists as `items.json` and `sections.json`. Paths are inside the kit. The pairs are a "
           "mechanical aid: `same` is equal text after whitespace is normalized, `changed` is alike at a ratio "
           "of 0.6 or more in order, and `new` and `dropped` are the rest.", "",
           "## Worked examples, transfer examples and practice questions (%d, of which %d to code)" % (
               len(items), len(coded)), "",
           "An item is coded when its status is not `same`, and every practice question of the later set is "
           "coded. An earlier item whose text is the same later takes its later counterpart's level.", "",
           "| Item | Kind | Status | Counterpart | Coded | File and line | Words | Starts |",
           "|---|---|---|---|---|---|---|---|"]
    out += ["| %s | %s | %s | %s | %s | %s:%d | %d | %s |" % (
        i["item_id"], i["kind"], i["status"], i["counterpart"] or "", "yes" if i["code"] else "no", i["file"],
        i["line"], i["words"], _cell(i["text"])[:110]) for i in items]
    out += ["", "## Sections (%d), for information" % len(sections), "",
            "| Section | Status | Heading | File and line | Words | Words earlier |", "|---|---|---|---|---|---|"]
    out += ["| %s | %s | %s | %s:%d | %d | %s |" % (
        s["section_id"], s["status"], _cell(s["heading"]), s["file"], s["line"], s["words"],
        "" if s["words_earlier"] is None else s["words_earlier"]) for s in sections]
    return "\n".join(out) + "\n"


# =====================================================================================================
# 6a. the reference records, the pointers into a file that lost text, and the reviewer's mission file
#     (mission CURR-TECHNICAL-REVIEW-V02-001: RS8, RS9, RS2 and RS10)
# =====================================================================================================
REFERENCES_FOLDER = "references"


def reference_path(brief, brief_path, record):
    p = record["file"]
    return p if os.path.isabs(p) else os.path.join(os.path.dirname(_absolute(brief_path)), *p.split("/"))


def reference_kit_path(record):
    """Where a reference record's file stands in the kit: `references/<its file name>`."""
    return "%s/%s" % (REFERENCES_FOLDER, re.split(r"[\\/]", record["file"].rstrip("\\/"))[-1])


def load_references(brief, brief_path):
    """([(record, raw bytes, kit path)] in the brief's order, problems): each reference record's file read and
    checked against its digest (RS8). A brief without reference records gives ([], [])."""
    out, problems = [], []
    for rec in brief.get("reference_records") or []:
        path = reference_path(brief, brief_path, rec)
        try:
            with open(path, "rb") as fh:
                raw = fh.read()
        except OS_FAULTS as exc:
            problems.append(problem("BRIEF_REFERENCE_FILE", "%s: its file cannot be read (%s)" % (
                rec["record_id"], _first_line(exc))))
            continue
        if sha256_bytes(raw) != rec["sha256"]:
            problems.append(problem("BRIEF_REFERENCE_FILE", "%s: its file does not match the brief's digest"
                                    % rec["record_id"]))
            continue
        out.append((rec, raw, reference_kit_path(rec)))
    return out, problems


# The link forms the list of pointers matches (RS9). It cannot see a reference in words with no link ("as unit 13
# shows"), a cross-reference a site resolves by a label, or a file pulled in by an include; the mission file says so.
POINTER_LINK_RXS = (
    re.compile(r"\]\(\s*<([^>\r\n]*)>"),                     # [text](<target>) and ![alt](<target>)
    re.compile(r"\]\(\s*([^<)\s][^)\s]*)"),                 # [text](target) and [text](target "title")
    re.compile(r"^\s{0,3}\[[^\]]+\]:\s*<?([^>\s]+)>?"),      # a reference definition: [label]: target
    re.compile(r"""\b(?:href|src)\s*=\s*["']([^"'\r\n]+)["']""", re.IGNORECASE),   # an HTML or SVG attribute
)
POINTER_FORMS = ("a Markdown link or image, `[text](target)` or `![alt](target)`, with or without a title or angle "
                 "brackets; a reference definition, `[label]: target`; an HTML or SVG `href` or `src` attribute",
                 "the target is read relative to the linking file's folder, after a `#` fragment or a `?` query is "
                 "taken off; a link to `name.html` also counts as a link to `name.qmd` or `name.md` in that folder; "
                 "a target with a scheme (`https:`, `mailto:`), one that starts with `/`, and one that leaves the "
                 "set are not followed")
POINTER_BLIND = ("a reference in words with no link, such as \"as unit 13 shows\"; a cross-reference a site resolves "
                 "by a label; a file pulled in by an include; and a link split across two lines")
_SCHEME_RX = re.compile(r"^[A-Za-z][A-Za-z0-9+.-]*:")
POINTER_FIELDS = ("pointer_id", "file", "line", "text", "target", "links_to", "edit_ids")


def _link_targets(line):
    out = []
    for rx in POINTER_LINK_RXS:
        for m in rx.finditer(line):
            if m.group(1) not in out:
                out.append(m.group(1))
    return out


def _link_resolves_to(from_path, target):
    """The set path a link's target names, or None (a scheme, an absolute or empty target, or one that leaves the set)."""
    t = target.split("#", 1)[0].split("?", 1)[0].strip()
    if not t or _SCHEME_RX.match(t) or t.startswith(("/", "\\")):
        return None
    folder = from_path.rsplit("/", 1)[0] if "/" in from_path else ""
    joined = posixpath.normpath(posixpath.join(folder, t)) if folder else posixpath.normpath(t)
    if joined.startswith("../") or joined in ("..", "."):
        return None
    return joined


def _link_names(resolved, target_path):
    if resolved == target_path:
        return True
    if resolved.lower().endswith(".html"):
        stem = resolved[:-5]
        return target_path in (stem + ".qmd", stem + ".md")
    return False


def compute_pointers(later_files, edits):
    """RS9: for every edit that removes or replaces text in a file of the later set, each line of every OTHER text
    file of that set that links to the file, with the file, the line and the line's text. One row per linking line
    and file that lost text, naming every edit that removed text from that file; ordered by file, line and target.
    R3 (mission CURR-TECHNICAL-REVIEW-V03-001): then, for every file of the earlier set that the change removed (a
    file absent from the later set), each line of every text file of the later set that links to it, by the same link
    forms, with `links_to` the removed file as it stood in the earlier set (under before/) and the edit that removed
    it. These rows follow the others, numbered on from them, so the rows of 0.2.0 keep their ids."""
    lost, removed = {}, {}
    for e in edits:
        if e["kind"] in (KIND_REPLACED, KIND_DELETED) and e["removed"] and e["path"] in later_files:
            lost.setdefault(e["path"], []).append(e["edit_id"])
        elif e["kind"] == KIND_REMOVED and e["path"] not in later_files:
            removed.setdefault(e["path"], []).append(e["edit_id"])
    rows = _pointer_rows(later_files, lost, "after/") + _pointer_rows(later_files, removed, "before/")
    for n, r in enumerate(rows):
        r["pointer_id"] = "p%03d" % (n + 1)
    return rows


def _pointer_rows(later_files, targets, prefix):
    """The rows of the list of pointers for one kind of target ({set path: edit ids}): each line of a text file of the
    later set, other than the target itself, that links to a target; `links_to` is the target under `prefix`."""
    rows = []
    for path in sorted(later_files):
        data = later_files[path]
        if not targets or not is_text(data):
            continue
        for n, line in enumerate(split_lines(data.decode("utf-8"))):
            seen = set()
            for target in _link_targets(line):
                resolved = _link_resolves_to(path, target)
                if resolved is None:
                    continue
                for t in sorted(targets):
                    if t != path and t not in seen and _link_names(resolved, t):
                        seen.add(t)
                        rows.append({"pointer_id": None, "file": "after/" + path, "line": n + 1,
                                     "text": line.rstrip("\r\n"), "target": target, "links_to": prefix + t,
                                     "edit_ids": list(targets[t])})
    rows.sort(key=lambda r: (r["file"], r["line"], r["links_to"]))
    return rows


def removed_pointers(pointers):
    """R3: the rows of the list of pointers that link to a file the change removed."""
    return [p for p in pointers if p["links_to"].startswith("before/")]


# ---- the template of the reviewer's mission file ------------------------------------------------------------
MISSION_TEMPLATE_REL = "scripts/technical_review_mission_template.md"
MISSION_TEMPLATE = os.path.join(ROOT, *MISSION_TEMPLATE_REL.split("/"))
# The brief's content fields, each of which the template must place when the brief gives it (schema_type and
# grammar_version are the record's own form, not content for the reviewer).
BRIEF_CONTENT_FIELDS = ("brief_id", "review", "subject", "finding_letter", "surface", "requests", "standing_rules",
                        "protected_content", "course_facts", "earlier_findings", "items", "parts", "forms",
                        "withheld", "reference_records", "number_check", "finding_sets")
# RS10, in the words Matt Hester approved on 2026-11-16 ("RS9-RS11 as recommended"); the mission file prints them.
NUMBER_RULE = "the writer's own number check recomputes from the data, never from the figures a page displays."
NUMBER_STATEMENTS = {
    "recomputed_from_data": "The writer states that the numbers of this change were recomputed from the data.",
    "recomputed_from_displayed_figures": "The writer states that the numbers of this change were recomputed from the "
                                         "figures the pages display.",
    "not_checked": "The writer states that the numbers of this change were not checked.",
    None: "The writer made no statement of how the numbers of this change were checked.",
}
NUMBER_SENTENCE = "A number checked only against displayed figures has not been checked against the data."
_PLACEHOLDER_RX = re.compile(r"\{\{([a-z_]+)\}\}")
_BLOCK_RX = re.compile(r"^\{\{(#if|#part) ([a-z_]+)\}\}$|^\{\{(/if|/part|parts)\}\}$")
MISSION_FLAGS = ("earlier_findings", "items", "coding", "reference_records", "pointers",
                 # mission CURR-TECHNICAL-REVIEW-V03-001 (R5): a carried finding names the set it was found in, or
                 # every carried finding stands in the earlier set, as before
                 "carried_by_set", "carried_unset_only",
                 # R3: a line of the later set links to a file the change removed
                 "removed_pointers")


def _and_list(values):
    values = list(values)
    if not values:
        return "none"
    if len(values) == 1:
        return values[0]
    return "%s and %s" % (", ".join(values[:-1]), values[-1])


def _ticked(values):
    return ["`%s`" % v for v in values]


def _thousands(n):
    return "{:,}".format(n)


class MissionContext:
    """What the template's placeholders are filled from: the brief and the kit the build computed."""

    def __init__(self, brief, b, kit, forms, pointers, references):
        self.brief, self.b, self.kit, self.forms = brief, b, kit, forms
        self.pointers, self.references = pointers, references

    def given(self, field):
        if field == "forms":
            return bool(self.brief.get("forms"))
        return field in self.brief

    def flag(self, name):
        if name == "coding":
            return "coding" in self.brief["parts"]
        if name == "pointers":
            return bool(self.pointers)
        if name == "carried_by_set":
            return bool(self.b.set_of)
        if name == "carried_unset_only":
            return bool(self.b.carried) and not self.b.set_of
        if name == "removed_pointers":
            return bool(removed_pointers(self.pointers))
        return self.given(name)


def _change_size(c):
    edits = c.b.edits
    files = sorted({e["path"] for e in edits})
    added = sorted({e["path"] for e in edits if e["kind"] == KIND_ADDED})
    removed = sorted({e["path"] for e in edits if e["kind"] == KIND_REMOVED})
    return "%d edit%s in %d file%s (%d changed, %d added and %d removed)." % (
        len(edits), "" if len(edits) == 1 else "s", len(files), "" if len(files) == 1 else "s",
        len(files) - len(added) - len(removed), len(added), len(removed))


def _pages_of(fs):
    if fs.form == "bundle_record":
        return set(fs.pages.values())
    return {p for p in fs.files if p.lower().endswith((".qmd", ".md"))}


def _named(path, fs_list):
    for fs in fs_list:
        unit = fs.units.get(path)
        if unit:
            return "`%s` (%s)" % (path, unit)
    return "`%s`" % path


def _material_facts(c):
    b = c.b
    edits = b.edits
    pages = _pages_of(b.later) | _pages_of(b.earlier)
    by_kind = {}
    for e in edits:
        by_kind.setdefault(e["path"], set()).add(e["kind"])
    changed_pages = sorted(p for p in by_kind if p in pages and not by_kind[p] & {KIND_ADDED, KIND_REMOVED})
    same_pages = sorted(p for p in _pages_of(b.later) if p not in by_kind)
    lines = ["- The pages that changed (%d): %s." % (len(changed_pages), _and_list(
        [_named(p, (b.later, b.earlier)) for p in changed_pages])) if changed_pages else
             "- No page that stands in both sets changed."]
    for kind, words in ((KIND_ADDED, "added"), (KIND_REMOVED, "removed")):
        hit = sorted(p for p, k in by_kind.items() if kind in k)
        if hit:
            lines.append("- Files %s (%d): %s." % (words, len(hit), _and_list(_ticked(hit))))
    others = sorted(p for p in by_kind if p not in pages and not by_kind[p] & {KIND_ADDED, KIND_REMOVED})
    if others:
        lines.append("- Other files that changed (%d): %s." % (len(others), _and_list(_ticked(others))))
    lines.append("- %d page%s of the later set %s the same in both sets, byte for byte." % (
        len(same_pages), "" if len(same_pages) == 1 else "s", "is" if len(same_pages) == 1 else "are"))
    invisible = [e["edit_id"] for e in edits if e.get("invisible_difference")]
    if invisible:
        lines.append("- Edits whose two texts differ only in what cannot be seen: %s. `EDITS.md` says which kind." %
                     _and_list(_ticked(invisible)))
    unseen = [e["edit_id"] for e in edits if e.get("invisible_characters")]
    if unseen:
        lines.append("- Edits that hold a character that cannot be seen: %s. `EDITS.md` names each by its code "
                     "point." % _and_list(_ticked(unseen)))
    return "\n".join(lines)


def _kit_table(c):
    b, kit = c.b, c.kit
    after = sorted(k for k in kit if k.startswith("after/"))
    before = sorted(k for k in kit if k.startswith("before/"))
    rows = [("`after/`", "The whole later set, %d files. Byte copies. These are the files under review." % len(after))]
    if before:
        rows.append(("`before/`", "The earlier copy of each file that differs or was removed, %d files, and only those. "
                                  "Every other file is the same in both sets, byte for byte." % len(before)))
    rows.append(("`edits.json`, `EDITS.md`", "The %d edits, `e001` and so on, each with the full text it removed and "
                 "added and the line where that text starts in each file. They are computed from the two sets, so no "
                 "word of the writer's is in them" % len(b.edits)))
    gone = removed_pointers(c.pointers)
    rows.append(("`pointers.json`", "The lines of other files that link to a file from which an edit removed text "
                 "(%d%s)" % (len(c.pointers), ", %d of them to a file the change removed" % len(gone) if gone else "")))
    if "items.json" in kit:
        rows.append(("`items.json`, `ITEMS.md`, `sections.json`", "Every worked example, transfer example and practice "
                     "question of %s, earlier and later, paired, and every section of those units, for information"
                     % _and_list((c.brief.get("items") or {}).get("units") or [])))
    if "coding_items.json" in kit:
        rows.append(("`coding_items.json`", "The %d entries to code, which do not say which version each is" %
                     len(b.coding["entries"])))
    if "earlier-findings.json" in kit and not b.set_of:
        rows.append(("`earlier-findings.json`", "The earlier findings to recheck, %s, each exactly as it was returned"
                     % _and_list([f["finding_id"] for f in b.carried])))
    elif "earlier-findings.json" in kit:
        carried_files = sorted(k for k in kit if k.startswith(CARRIED_FOLDER + "/"))
        rows.append(("`earlier-findings.json`", "The earlier findings to recheck, %s, each exactly as the earlier "
                     "findings file holds it: as it was returned, and, where it names it, with the set it was found in "
                     "(`found_in`)" % _and_list([f["finding_id"] for f in b.carried])))
        rows.append(("`%s/`" % CARRIED_FOLDER, "The file each carried quote stands in, as it stood in the set its "
                     "finding was found in, %d file%s, one folder per set (part `corrections`)" % (
                         len(carried_files), "" if len(carried_files) == 1 else "s")))
    br = c.brief
    rows.append(("`REQUESTS.md`", "What the change was asked to do (%s), the rules every file must still meet (%s), the "
                 "protected content (%s) and the course facts (%s), each in the words of the person who said them" % (
                     _and_list(_ticked(r["request_id"] for r in br["requests"])),
                     _and_list(_ticked(r["rule_id"] for r in br["standing_rules"])),
                     _and_list(_ticked(p["protection_id"] for p in br["protected_content"])),
                     _and_list(_ticked(f["fact_id"] for f in br["course_facts"])))))
    for rec, _raw, kpath in c.references:
        rows.append(("`%s`" % kpath, "The reference record %s, %s (section 5)" % (rec["record_id"], rec["name"].strip())))
    rows += [("`forms.json`, `FORMS.md`", "The forms of the return"),
             ("`KIT.yml`", "The kit's manifest: the digests of the brief and the two sets, the counts, the rules and "
                           "what the build proved"),
             ("`PINS.sha256`", "The SHA-256 of every other file of the kit"),
             ("`MISSION.md`", "This file")]
    return "\n".join("| %s | %s |" % r for r in rows)


def _return_files(c):
    out = []
    for f in c.forms["files"]:
        n = f["name"]
        if n == "TECHNICAL_REVIEW.md":
            out.append("- `return/%s`: the report, with the headings below." % n)
        elif n == "manifest.json":
            out.append("- `return/%s`: your own list of the other files of `return/`, each with its bytes and its "
                       "SHA-256." % n)
        elif f.get("ids") is not None:
            out.append("- `return/%s`: one row for each of the %d ids of `%s` that `FORMS.md` lists." % (
                n, len(f["ids"]), f["id_field"]))
        else:
            out.append("- `return/%s`: one row for each %s; an empty array is a valid return." % (
                n, "finding, from any part" if n == "findings.json" else "thing you noticed that is not a finding"))
    return "\n".join(out)


def _reference_list(c):
    out = []
    for rec, _raw, kpath in c.references:
        out.append("- **%s. %s** (`%s`): %s. Source: %s. Read on %s." % (
            rec["record_id"], rec["name"].strip(), kpath, rec["what_it_is"].strip().rstrip("."),
            rec["source"].strip().rstrip("."), rec["read_on"]))
    return "\n".join(out)


def _section(c, offset):
    return str(offset + (1 if c.given("reference_records") else 0))


def _forms_file(c, name):
    return next(f for f in c.forms["files"] if f["name"] == name)


def _order_of_work(c):
    parts = list(c.brief["parts"])
    if "coding" in parts and parts[0] != "coding":
        return ("Do the parts in the order given here, except that part `coding` comes first, before you open any "
                "file that tells what the change was meant to do: `coding`, then %s." % _and_list(
                    _ticked(p for p in parts if p != "coding")))
    return "Do the parts in the order given here: %s." % _and_list(_ticked(parts))


def _finding_kinds(c):
    kinds = next(x["values"] for x in _forms_file(c, "findings.json")["fields"] if x["name"] == "kind")
    return _and_list(_ticked(kinds))


def _set_words(fs):
    what = "the bundle record `%s`" % fs.identity if fs.form == "bundle_record" else "a digest list"
    return "%s of %d files, SHA-256 `%s`" % (what, len(fs.files), fs.record_sha256[:12])


def _carried_where(c):
    """R5 (mission CURR-TECHNICAL-REVIEW-V03-001): for each carried finding that names the set it was found in, that
    set and where the file its quote stands in is in this kit, beside the same path of the later set."""
    b = c.b
    out = ["A finding whose `found_in` names a set was found in that set, which need not be this kit's earlier set. The "
           "build has proved that its quote stands on its line in that set, and the file it stands in is in this kit "
           "under `%s/`, as it stood in that set, while the same path of the later set is under `after/`." %
           CARRIED_FOLDER]
    if any(f["finding_id"] not in b.set_of for f in b.carried):
        out.append("A finding with no `found_in` names a file of the earlier set once the prefix `%s` is removed; in "
                   "this kit that file is under `before/` when it differs or was removed, and under `after/` "
                   "otherwise." % c.brief["earlier_findings"]["strip_prefix"])
    out.append("")
    for f in b.carried:
        sid = b.set_of.get(f["finding_id"])
        if not sid:
            continue
        line = "- `%s`%s was found in the set `%s` (%s)" % (
            f["finding_id"], " (a find of %s, not a reviewer's)" % OWN_ROLE_WORDS[f["found_by"]]
            if f.get("found_by") in OWN_ROLE_WORDS else "", sid, _set_words(b.finding_sets[sid]))
        rels = carried_rels(f)
        if not rels:
            line += "; it names no file, being about something the course does not have."
        else:
            at = ", line %d" % f["line"] if f.get("place", "line") == "line" else ""
            line += ": " + "; ".join("`%s/%s/%s`%s, and in the later set %s" % (
                CARRIED_FOLDER, sid, rel, at, "`after/%s`" % rel if rel in b.later.files else "no file of that path")
                for rel in rels) + "."
        out.append(line)
    return "\n".join(out)


# name: (the brief field it needs, or None; the brief fields it places; how it is filled)
FILLERS = {
    "review_id": (None, ("review",), lambda c: c.brief["review"]["review_id"]),
    "review_revision": (None, ("review",), lambda c: str(c.brief["review"]["revision"])),
    "brief_id": (None, ("brief_id",), lambda c: c.brief["brief_id"]),
    "subject": (None, ("subject",), lambda c: c.brief["subject"].strip()),
    "surface": (None, ("surface",), lambda c: c.brief["surface"]),
    "finding_id_example": (None, ("finding_letter",), lambda c: "`%s-001`, `%s-002` and so on" % (
        c.brief["finding_letter"], c.brief["finding_letter"])),
    "request_ids": (None, ("requests",), lambda c: _and_list(_ticked(r["request_id"] for r in c.brief["requests"]))),
    "rule_ids": (None, ("standing_rules",), lambda c: _and_list(_ticked(r["rule_id"] for r in c.brief["standing_rules"]))),
    "protection_ids": (None, ("protected_content",), lambda c: _and_list(_ticked(
        p["protection_id"] for p in c.brief["protected_content"]))),
    "fact_ids": (None, ("course_facts",), lambda c: _and_list(_ticked(f["fact_id"] for f in c.brief["course_facts"]))),
    "withheld_list": (None, ("withheld",), lambda c: "\n".join("- %s" % w.strip() for w in c.brief["withheld"])
                      or "- Nothing is named."),
    "carried_ids": ("earlier_findings", ("earlier_findings",), lambda c: _and_list(_ticked(
        f["finding_id"] for f in c.b.carried))),
    "carried_prefix": ("earlier_findings", ("earlier_findings",), lambda c: c.brief["earlier_findings"]["strip_prefix"]),
    "carried_file_named": (None, (), lambda c: (", `earlier-findings.json` or `%s/`" % CARRIED_FOLDER if c.b.set_of
                                                else " or `earlier-findings.json`") if c.b.carried else ""),
    "carried_where": ("earlier_findings", ("earlier_findings", "finding_sets"), _carried_where),
    "units": ("items", ("items",), lambda c: _and_list(c.brief["items"]["units"])),
    "coding_scale": ("items", ("items",), lambda c: _and_list(_ticked(c.brief["items"].get("coding_scale") or []))),
    "coding_count": ("items", (), lambda c: str(len(c.b.coding["entries"])) if c.b.coding else "0"),
    "edit_count": (None, (), lambda c: str(len(c.b.edits))),
    "change_size": (None, (), _change_size),
    "words_removed": (None, (), lambda c: _thousands(sum(e["words_removed"] or 0 for e in c.b.edits))),
    "words_added": (None, (), lambda c: _thousands(sum(e["words_added"] or 0 for e in c.b.edits))),
    "kit_file_count": (None, (), lambda c: str(len(c.kit) + 3)),
    "pinned_count": (None, (), lambda c: str(len(c.kit) + 2)),
    "kit_table": (None, ("requests", "standing_rules", "protected_content", "course_facts", "items",
                         "earlier_findings", "reference_records"), _kit_table),
    "material_facts": (None, (), _material_facts),
    "proofs": (None, (), lambda c: "\n".join("- %s;" % p for p in PROOFS[:-1]) + "\n- %s." % PROOFS[-1]),
    "number_rule": (None, (), lambda c: NUMBER_RULE),
    "number_statement": (None, ("number_check",), lambda c: NUMBER_STATEMENTS[c.brief.get("number_check")]),
    "reference_list": ("reference_records", ("reference_records",), _reference_list),
    "references_named": (None, (), lambda c: " and in the reference records" if c.references else ""),
    "pointer_count": (None, (), lambda c: "%d line%s" % (len(c.pointers), "" if len(c.pointers) == 1 else "s")),
    "pointer_blind": (None, (), lambda c: POINTER_BLIND),
    "removed_pointer_count": (None, (), lambda c: "%d" % len(removed_pointers(c.pointers))),
    "order_of_work": (None, ("parts",), _order_of_work),
    "part_values": (None, ("parts",), lambda c: _and_list(_ticked(list(c.brief["parts"]) + [OUTSIDE_SCOPE]))),
    "finding_kinds": (None, ("forms",), _finding_kinds),
    "report_headings": (None, ("forms",), lambda c: "\n".join("%d. %s" % (n + 1, h) for n, h in enumerate(
        _forms_file(c, "TECHNICAL_REVIEW.md")["headings"]))),
    "quote_window": (None, ("forms",), lambda c: str(c.forms["quote_window"])),
    "allowed_folder": (None, (), lambda c: c.forms["allowed_folder"]),
    "return_files": (None, (), _return_files),
    "work_section": (None, (), lambda c: _section(c, 5)),
    "rules_section": (None, (), lambda c: _section(c, 6)),
    "return_section": (None, (), lambda c: _section(c, 7)),
}


def read_template(path=None):
    """(the template's text with LF line endings, its SHA-256 over those bytes, problems)."""
    path = path or MISSION_TEMPLATE
    try:
        with open(path, "rb") as fh:
            raw = fh.read()
        text = raw.decode("utf-8").replace("\r\n", "\n")
    except (OSError, ValueError) as exc:
        return None, None, [problem("MISSION_TEMPLATE_INVALID", "the mission file's template cannot be read as UTF-8 "
                                    "(%s)" % _first_line(exc))]
    return text, sha256_bytes(text.encode("utf-8")), []


def parse_template(text):
    """(top-level lines, {part: lines}, problems): the template's comment lines dropped, its blocks checked, its part
    blocks taken out. Every placeholder must be one of FILLERS, every `#if` one of MISSION_FLAGS, every part one of
    PARTS, each part block once, `parts` exactly once at the top level, and every block closed."""
    problems, top, parts, stack, current = [], [], {}, [], None
    seen_parts_line = 0
    for n, line in enumerate(text.split("\n")):
        if line.startswith("{{!"):
            continue
        where = "line %d of the template" % (n + 1)
        m = _BLOCK_RX.match(line.strip())
        if m:
            opener, name, closer = m.group(1), m.group(2), m.group(3)
            if opener == "#part":
                if current is not None or stack:
                    problems.append(problem("MISSION_TEMPLATE_INVALID", "%s: a part block inside another block" % where))
                elif name not in PARTS:
                    problems.append(problem("MISSION_TEMPLATE_INVALID", "%s: %r is not a part" % (where, name)))
                elif name in parts:
                    problems.append(problem("MISSION_TEMPLATE_INVALID", "%s: the part %r has a second block" % (
                        where, name)))
                else:
                    current, parts[name] = name, []
                continue
            if closer == "/part":
                if current is None or stack:
                    problems.append(problem("MISSION_TEMPLATE_INVALID", "%s: a /part with no open part block" % where))
                current = None
                continue
            if closer == "parts":
                seen_parts_line += 1
                if current is not None or stack:
                    problems.append(problem("MISSION_TEMPLATE_INVALID", "%s: the parts line inside a block" % where))
            if opener == "#if":
                if name not in MISSION_FLAGS:
                    problems.append(problem("MISSION_TEMPLATE_INVALID", "%s: %r is not a condition the template may "
                                            "test" % (where, name)))
                stack.append(name)
            if closer == "/if":
                if not stack:
                    problems.append(problem("MISSION_TEMPLATE_INVALID", "%s: an /if with no open #if" % where))
                else:
                    stack.pop()
            (parts[current] if current is not None else top).append(line.strip())
            continue
        for name in _PLACEHOLDER_RX.findall(line):
            if name not in FILLERS:
                problems.append(problem("MISSION_TEMPLATE_INVALID", "%s: the placeholder %r is not one the build "
                                        "fills" % (where, name)))
        if "{{" in _PLACEHOLDER_RX.sub("", line) or "}}" in _PLACEHOLDER_RX.sub("", line):
            problems.append(problem("MISSION_TEMPLATE_INVALID", "%s: a mark in braces the template grammar does not "
                                    "know" % where))
        (parts[current] if current is not None else top).append(line)
    if current is not None or stack:
        problems.append(problem("MISSION_TEMPLATE_INVALID", "the template ends inside an open block"))
    if seen_parts_line != 1:
        problems.append(problem("MISSION_TEMPLATE_INVALID", "the template holds the parts line %d times, not once" %
                                seen_parts_line))
    return top, parts, problems


def _render(lines, ctx, used, part_blocks, problems):
    """The kept lines with their placeholders filled: a line inside an `#if` whose condition does not hold is
    dropped, and the `parts` line becomes the brief's parts' blocks, in the brief's order."""
    out, keep = [], []
    for line in lines:
        if line.startswith("{{#if "):
            keep.append(ctx.flag(line[len("{{#if "):-2]))
            continue
        if line == "{{/if}}":
            keep.pop()
            continue
        if not all(keep):
            continue
        if line == "{{parts}}":
            used.add("parts")
            for part in ctx.brief["parts"]:
                if part not in part_blocks:
                    problems.append(problem("MISSION_FIELD_UNPLACED", "the brief's part %r has no block in the "
                                            "template" % part))
                    continue
                out += _render(part_blocks[part], ctx, used, part_blocks, problems)
            continue
        out.append(_PLACEHOLDER_RX.sub(lambda m: _fill(m.group(1), ctx, used), line))
    return out


def _fill(name, ctx, used):
    needs, _places, fn = FILLERS[name]
    used.add(name)
    if needs and not ctx.given(needs):
        used.add("!missing:%s:%s" % (name, needs))
        return ""
    return fn(ctx)


def render_mission(template_text, ctx):
    """(MISSION.md text, problems): the template filled only from the brief and the kit. Refused, each under its
    rule code: a template the grammar does not admit (MISSION_TEMPLATE_INVALID); a placeholder the template renders
    whose brief field the brief does not give (MISSION_FIELD_MISSING); and a content field the brief gives, or a part
    it names, that nothing the template renders places (MISSION_FIELD_UNPLACED)."""
    top, part_blocks, problems = parse_template(template_text)
    if problems:
        return None, problems
    used = set()
    out = _render(top, ctx, used, part_blocks, problems)
    for mark in sorted(u for u in used if u.startswith("!missing:")):
        _m, name, field = mark.split(":")
        problems.append(problem("MISSION_FIELD_MISSING", "the template fills %r from the brief's %s, which this brief "
                                "does not give" % (name, field)))
    placed = {f for name in used if name in FILLERS for f in FILLERS[name][1]}
    if "parts" in used:
        placed.add("parts")
    for field in BRIEF_CONTENT_FIELDS:
        if ctx.given(field) and field not in placed:
            problems.append(problem("MISSION_FIELD_UNPLACED", "the brief gives %s, and nothing the template renders "
                                    "places it" % field))
    if problems:
        return None, problems
    text, blank = [], False
    for line in out:
        if not line.strip():
            if text and not blank:
                text.append("")
            blank = True
            continue
        text.append(line.rstrip())
        blank = False
    while text and not text[-1]:
        text.pop()
    return "\n".join(text) + "\n", []


# =====================================================================================================
# 7. the build
# =====================================================================================================
EDIT_RULE_TEXT = ("lines that keep their own line endings, split on LF only; difflib.SequenceMatcher over lines, "
                  "blank lines as junk (never anchors), autojunk off; a run of changed lines between two unchanged "
                  "non-blank lines is one run, unchanged blank lines inside it included; a run is split by "
                  "paragraph from the front and then from the back, an earlier paragraph and its later counterpart "
                  "alike at a ratio of 0.6 or more (whitespace normalized) becoming an edit of their own when the "
                  "blank lines before them (front) or after them (back) are the same in both files; the middle is "
                  "one edit without the blank lines both files share at its ends; a file only in the later set is "
                  "`file added`, only in the earlier set `file removed`, and a non-text file whose bytes differ "
                  "`binary file replaced`")
PAIRING_RULE = {"text": "whitespace runs collapsed to one space and the ends stripped",
                "same": "equal texts",
                "changed": "alike at a ratio of 0.6 or more (difflib.SequenceMatcher, autojunk off), taken in "
                           "order; worked and transfer examples must also keep their heading",
                "ratio": PAIRING_RATIO, "otherwise": "new (later only) or dropped (earlier only)",
                "coded": "every item whose status is not same, and every practice question of the later set",
                "source": "the bundle record's role_evidence: each worked_examples heading, the transfer_example "
                          "heading, and the numbered questions under the low_stakes_practice heading"}


class Build:
    """Everything a build computed, so the checks and the proofs can be run on it."""

    def __init__(self):
        self.problems = []
        self.stage = None
        self.brief = self.brief_raw = None
        self.earlier = self.later = None
        self.carried = []
        self.edits = []
        self.items, self.sections = [], []
        self.coding = self.key = None
        self.requests = None
        self.kit = {}            # kit path -> bytes (PINS.sha256 included)
        self.references = []     # [(reference record, raw bytes, kit path)] (RS8)
        self.pointers = []       # the lines of other files that link to a file that lost text (RS9)
        self.finding_sets = {}   # set id -> FileSet: the sets the brief names that carried findings were found in (R5)
        self.set_of = {}         # finding id -> set id, for each carried finding that names its set (R5)
        self.template_sha256 = None
        self.withheld = {}       # name -> bytes
        self.report = {}


def check_places(out, withheld, set_roots):
    problems = []
    for label, path in (("output", out), ("withheld", withheld)):
        if os.path.lexists(path):
            problems.append(problem("KIT_OUTPUT_EXISTS", "the %s folder %s exists" % (label, path)))
        if is_inside(path, ROOT):
            problems.append(problem("KIT_OUTPUT_IN_REPOSITORY", "the %s folder sits inside this repository" % label))
        if has_state_segment(path):
            problems.append(problem("KIT_OUTPUT_IN_STATE", "the %s folder has a _state folder in its path" % label))
        for root in set_roots or []:
            if is_inside(path, root):
                problems.append(problem("KIT_OUTPUT_IN_SET", "the %s folder sits inside a set's root" % label))
                break
    if set_roots is None and (is_inside(withheld, out) or is_inside(out, withheld)):
        problems.append(problem("KIT_OUTPUTS_NESTED", "the withheld folder and the output folder are nested"))
    return problems


def prepare(brief_path, earlier_spec, later_spec, out, withheld, seed=None, template=None):
    """Compute and prove the whole kit in memory; nothing is written. Stops at the first stage with a problem."""
    b = Build()

    def stop(stage, problems):
        b.stage, b.problems = stage, list(problems)
        return b

    places = check_places(out, withheld, None)
    if places:
        return stop("places", places)
    b.brief, b.brief_raw, probs = load_brief(brief_path)
    if probs:
        return stop("brief", probs)
    coding_asked = "coding" in b.brief["parts"]
    if coding_asked and not seed:
        return stop("seed", [problem("KIT_SEED", "the brief asks for a coding and no seed is given")])
    if seed and not coding_asked:
        return stop("seed", [problem("KIT_SEED", "a seed is given and the brief asks for no coding")])
    if seed and has_surrogate_text(seed):
        return stop("seed", [problem("KIT_SEED", "the seed holds a surrogate code point, which UTF-8 cannot hold")])
    probs = []
    for label, spec in (("earlier", earlier_spec), ("later", later_spec)):
        try:
            setattr(b, label, read_set(spec, "the %s set" % label))
        except Refusal as r:
            probs += r.problems
    for s in b.brief.get("finding_sets") or []:          # R5: each finding set, read in full as the two sets are
        try:
            fs = read_set(finding_set_spec(brief_path, s), "the finding set %s" % s["set_id"])
        except Refusal as r:
            probs += r.problems
            continue
        if fs.record_sha256 != s["sha256"]:
            probs.append(problem("BRIEF_FINDING_SET", "the finding set %s: its record does not match the brief's "
                                 "digest" % s["set_id"]))
        b.finding_sets[s["set_id"]] = fs
    if probs:
        return stop("sets", probs)
    probs = check_places(out, withheld, [b.earlier.root, b.later.root] + [fs.root for fs in b.finding_sets.values()])
    if probs:
        return stop("places", probs)
    b.carried, probs = load_carried(b.brief, brief_path)
    b.references, more = load_references(b.brief, brief_path)
    probs += more
    if not probs:
        b.set_of, probs = match_finding_sets(b.brief, b.carried)
    if not probs:
        probs = check_brief_against_sets(b.brief, b.carried, b.earlier, b.later, b.finding_sets, b.set_of)
    if probs:
        return stop("brief_and_sets", probs)
    b.edits = compute_edits(b.earlier, b.later)
    probs = prove_edits(b.earlier.files, b.later.files, b.edits)
    if probs:
        return stop("edits", probs)
    units = (b.brief.get("items") or {}).get("units") or []
    if units:
        b.items, b.sections, probs = compute_items(b.earlier, b.later, units)
        if probs:
            return stop("items", probs)
    kit = {}
    for path, data in b.later.files.items():
        kit["after/" + path] = data
    for path, data in b.earlier.files.items():
        if b.later.files.get(path) != data:
            kit["before/" + path] = data
    for kpath, data in carried_kit_files(b).items():   # R5: each carried quote's file, as it stands in its own set
        kit[kpath] = data
    kit_text = {k: v.decode("utf-8") for k, v in kit.items() if is_text(v)}
    probs = prove_places(kit_text, b.items, b.sections)
    if probs:
        return stop("places_of_items", probs)
    carried_ids = [f["finding_id"] for f in b.carried]
    b.requests = render_requests(b.brief, carried_ids)
    probs = prove_render(b.brief, b.requests)
    if probs:
        return stop("render", probs)
    if coding_asked:
        b.coding, b.key = coding_list(b.items, seed, b.brief["items"]["coding_scale"])
    forms = build_forms(b.brief, [e["edit_id"] for e in b.edits], b.coding, carried_ids)
    kit["REQUESTS.md"] = b.requests.encode("utf-8")
    kit["edits.json"] = dump_json(b.edits)
    kit["EDITS.md"] = (render_edits(b.edits) + "\n").encode("utf-8")
    kit["forms.json"] = dump_json(forms)
    kit["FORMS.md"] = (render_forms(forms) + "\n").encode("utf-8")
    if units:
        kit["items.json"] = dump_json(b.items)
        kit["sections.json"] = dump_json(b.sections)
        kit["ITEMS.md"] = render_items(b.items, b.sections, units).encode("utf-8")
    if b.coding is not None:
        kit["coding_items.json"] = dump_json(b.coding)
    if b.carried:
        kit["earlier-findings.json"] = dump_json(b.carried)
    for _rec, raw, kpath in b.references:
        kit[kpath] = raw
    b.pointers = compute_pointers(b.later.files, b.edits)
    kit["pointers.json"] = dump_json(b.pointers)
    template_text, b.template_sha256, probs = read_template(template)
    if not probs:
        mission, probs = render_mission(template_text, MissionContext(b.brief, b, kit, forms, b.pointers,
                                                                      b.references))
    if probs:
        return stop("mission", probs)
    kit["MISSION.md"] = mission.encode("utf-8")
    by_kind = {}
    for e in b.edits:
        by_kind[e["kind"]] = by_kind.get(e["kind"], 0) + 1
    counts = {"files_in_after": len(b.later.files), "files_in_before": sum(1 for k in kit if k.startswith("before/")),
              "files_that_differ": len({e["path"] for e in b.edits}), "edits": len(b.edits),
              "edits_by_kind": dict(sorted(by_kind.items())),
              "items": len(b.items) if units else None,
              "items_to_code": sum(1 for i in b.items if i["code"]) if units else None,
              "coding_entries": len(b.coding["entries"]) if b.coding is not None else None,
              "sections": len(b.sections) if units else None,
              "earlier_findings": len(b.carried),
              "pointers": len(b.pointers), "reference_records": len(b.references)}
    manifest = {"schema_type": KIT_SCHEMA, "grammar_version": GRAMMAR_VERSION, "tool_version": TOOL_VERSION,
                "brief": {"brief_id": b.brief["brief_id"], "sha256": sha256_bytes(b.brief_raw)},
                "review": {"review_id": b.brief["review"]["review_id"], "revision": b.brief["review"]["revision"]},
                "sets": {label: {"form": fs.form, "bundle_id": fs.identity, "sha256": fs.record_sha256,
                                 "files": len(fs.files)}
                         for label, fs in (("earlier", b.earlier), ("later", b.later))},
                "parts": list(b.brief["parts"]), "units": list(units), "counts": counts,
                "edit_rule": EDIT_RULE_TEXT, "pairing_rule": dict(PAIRING_RULE),
                "proofs": list(PROOFS),
                "mission_file": {"file": "MISSION.md", "template": MISSION_TEMPLATE_REL,
                                 "template_sha256": b.template_sha256},
                "reference_records": [{"record_id": rec["record_id"], "file": kpath, "sha256": rec["sha256"]}
                                      for rec, _raw, kpath in b.references],
                "finding_sets": kit_finding_sets(b)}
    kit["KIT.yml"] = dump_yaml(manifest)
    pins = "".join("%s *%s\n" % (sha256_bytes(kit[k]), k) for k in sorted(kit)).encode("utf-8")
    kit["PINS.sha256"] = pins
    b.kit = kit
    b.report = {"schema_type": REPORT_SCHEMA, "tool_version": TOOL_VERSION, "brief_id": b.brief["brief_id"],
                "review_id": b.brief["review"]["review_id"], "proved": list(PROOFS), "counts": counts,
                "kit_files": len(kit), "pins_sha256": sha256_bytes(pins)}
    b.withheld = {"BUILD_REPORT.json": dump_json(b.report)}
    if b.coding is not None:
        b.withheld["coding_key.json"] = dump_json(b.key)
        b.withheld["seed.txt"] = (seed + "\n").encode("utf-8")
    b.stage = "ready"
    return b


def carried_rels(f):
    """The paths, in the set a carried finding names it was found in, of the files it names."""
    cut = len(f["found_in"]["file_prefix"])
    return [x[cut:] for x in _carried_files(f, f.get("place", "line"))]


def carried_kit_files(b):
    """R5: {kit path: bytes} for each file a carried finding that names its set names, as it stands in that set,
    under carried/<set id>/ (a file two findings name stands once)."""
    out = {}
    for f in b.carried:
        sid = b.set_of.get(f["finding_id"])
        if sid:
            for rel in carried_rels(f):
                out["%s/%s/%s" % (CARRIED_FOLDER, sid, rel)] = b.finding_sets[sid].files[rel]
    return out


FINDING_SET_KEYS = ("set_id", "form", "bundle_id", "sha256", "files", "folder", "findings")


def kit_finding_sets(b):
    """KIT.yml's `finding_sets` (R5): each finding set the brief names, in the brief's order, as the build read it,
    with the folder its files stand in and the carried findings found in it; empty when the brief names none."""
    rows = []
    for s in b.brief.get("finding_sets") or []:
        fs = b.finding_sets[s["set_id"]]
        rows.append({"set_id": s["set_id"], "form": fs.form, "bundle_id": fs.identity, "sha256": fs.record_sha256,
                     "files": len(fs.files), "folder": "%s/%s" % (CARRIED_FOLDER, s["set_id"]),
                     "findings": [f["finding_id"] for f in b.carried if b.set_of.get(f["finding_id"]) == s["set_id"]]})
    return rows


PROOFS = ("each listed file of both sets is present and matches its digest, and no unlisted file or link stands "
          "in either set's folder",
          "applying each file's edits in order to its earlier bytes gives its later bytes, byte for byte",
          "no two edits overlap",
          "the files that differ are exactly the files that carry an edit",
          "each edit's lines are where its texts stand",
          "each item's line is the line where its text starts, and each section's line is its heading's line",
          "each carried finding's quote stands in the earlier set on the line it gives",
          "each file a protected-content entry lists is byte for byte the same in both sets",
          "the requests file holds every words value of the brief verbatim",
          "the reviewer's mission file is filled only from the brief and the kit, and places every content field "
          "and every part the brief gives")


class KitWriteError(Exception):
    """The operating system refused one path while a prepared kit was written."""

    def __init__(self, path, exc):
        super().__init__("%s: %s" % (path, exc))
        self.path, self.exc = path, exc


def write_build(b, out, withheld):
    """Write a prepared kit: the output folder (kit and an empty return folder) and the withheld folder. Each
    must not exist; files are created, never overwritten. A refusal by the operating system raises KitWriteError
    naming the path; what was written stays, and nothing is removed."""
    step = out
    try:
        os.makedirs(out)
        step = withheld
        os.makedirs(withheld)
        for rel in sorted(b.kit):
            step = os.path.join(out, "kit", *rel.split("/"))
            os.makedirs(os.path.dirname(step), exist_ok=True)
            with open(step, "xb") as fh:
                fh.write(b.kit[rel])
        step = os.path.join(out, "return")
        os.makedirs(step)
        for name in sorted(b.withheld):
            step = os.path.join(withheld, name)
            with open(step, "xb") as fh:
                fh.write(b.withheld[name])
    except OS_FAULTS as exc:
        raise KitWriteError(step, exc) from None


def build(brief_path, earlier_spec, later_spec, out, withheld, seed=None, check_only=False, template=None):
    """`template`, for the proofs only: another template file than the function's own (the command line always
    uses the function's own, scripts/technical_review_mission_template.md)."""
    b = prepare(brief_path, earlier_spec, later_spec, out, withheld, seed, template)
    if b.stage == "ready" and not check_only:
        try:
            write_build(b, out, withheld)
        except KitWriteError as err:
            b.stage = "write"
            b.problems = [problem("KIT_WRITE_FAILED", "the operating system refused %s (%s); the output folder %s and "
                                  "the withheld folder %s are incomplete, and nothing was removed" % (
                                      err.path, _first_line(err.exc), out, withheld))]
    return b


# =====================================================================================================
# 8. the check of a kit and of a return
# =====================================================================================================
KIT_KEYS = ("schema_type", "grammar_version", "tool_version", "brief", "review", "sets", "parts", "units",
            "counts", "edit_rule", "pairing_rule", "proofs", "mission_file", "reference_records", "finding_sets")
FORMS_KEYS = ("schema_type", "grammar_version", "contract", "review_id", "brief_id", "finding_id_pattern",
              "observation_id_pattern", "quote_window", "allowed_folder", "recomputed_fields", "link_rules", "files")
FIELD_TYPES = tuple(TYPE_WORDS)
RECOMPUTED_TYPES = ("text", "string", "boolean")
ALWAYS_RETURN_FILES = ("edit_checks.json", "findings.json", "observations.json", "TECHNICAL_REVIEW.md",
                       "manifest.json")
MANIFEST_FIELDS = [("name", "text"), ("bytes", "count"), ("sha256", "sha256")]
FINDING_PATTERN_RX = re.compile(r"^\^[A-NP-Z]-\[0-9\]\{3\}\$$")
OBSERVATION_PATTERN = "^O-[0-9]{3}$"
KEY_FIELDS = ("coding_id", "item_id", "version", "unit", "kind", "status", "counterpart")
KIT_RECORDS_NEEDED = ("KIT.yml", "forms.json", "edits.json", "pointers.json", "MISSION.md")


def _read_pins(kit):
    path = os.path.join(kit, "PINS.sha256")
    try:
        with open(path, "rb") as fh:
            raw = fh.read()
        text = raw.decode("utf-8")
    except (OSError, ValueError) as exc:          # UnicodeDecodeError is a ValueError
        return None, None, [problem("RET_PINS_CHANGED", "the kit's pins file cannot be read (%s)" % _first_line(exc))]
    pins = {}
    for n, line in enumerate(text.split("\n")):
        if not line:
            continue
        m = LIST_LINE_RX.match(line)
        if not m or rel_path_problem(m.group(2)) or m.group(2) in pins or m.group(2) == "PINS.sha256":
            return None, raw, [problem("RET_PINS_CHANGED", "line %d of the pins file is not a pin" % (n + 1))]
        pins[m.group(2)] = m.group(1)
    return pins, raw, []


def _require(condition, what):
    if not condition:
        raise ValueError(what)


def _count(v):
    return v is None or (isinstance(v, int) and not isinstance(v, bool) and v >= 0)


def _text(v):
    return isinstance(v, str) and bool(v.strip())


def _distinct_texts(values):
    return isinstance(values, list) and all(_text(v) for v in values) and len(set(values)) == len(values)


def check_forms_record(forms):
    """forms.json, in full, before anything uses it (raises ValueError naming the first part that does not
    follow contract:technical_review_return). The patterns are the two fixed forms the build writes, so no
    pattern of another shape is ever compiled or matched."""
    _require(not surrogate_places(forms, "forms"), "a surrogate code point")
    _require(isinstance(forms, dict) and tuple(forms) == FORMS_KEYS, "its fields")
    _require(forms["schema_type"] == FORMS_SCHEMA and forms["grammar_version"] == GRAMMAR_VERSION
             and forms["contract"] == "contract:technical_review_return", "its schema_type, grammar_version or contract")
    _require(_text(forms["review_id"]) and _text(forms["brief_id"]), "its review_id or brief_id")
    _require(isinstance(forms["finding_id_pattern"], str) and FINDING_PATTERN_RX.match(forms["finding_id_pattern"]),
             "its finding_id_pattern")
    _require(forms["observation_id_pattern"] == OBSERVATION_PATTERN, "its observation_id_pattern")
    _require(_count(forms["quote_window"]) and forms["quote_window"] is not None, "its quote_window")
    _require(isinstance(forms["allowed_folder"], str) and "/" not in forms["allowed_folder"]
             and not rel_path_problem(forms["allowed_folder"]), "its allowed_folder")
    rec = forms["recomputed_fields"]
    _require(isinstance(rec, list) and rec and all(
        isinstance(r, dict) and set(r) == {"name", "type"} and _text(r["name"]) and r["type"] in RECOMPUTED_TYPES
        for r in rec) and len({r["name"] for r in rec}) == len(rec), "its recomputed_fields")
    _require(isinstance(forms["link_rules"], list) and all(_text(r) for r in forms["link_rules"]), "its link_rules")
    files = forms["files"]
    _require(isinstance(files, list) and all(isinstance(f, dict) for f in files), "its files")
    names = [f.get("name") for f in files]
    _require(all(isinstance(n, str) and n and "/" not in n and not rel_path_problem(n) for n in names)
             and len(set(names)) == len(names), "its file names")
    _require(set(ALWAYS_RETURN_FILES) <= set(names), "the files every return has")
    for f in files:
        n = f["name"]
        _require(isinstance(f.get("required"), bool), "%s: required" % n)
        if n == "TECHNICAL_REVIEW.md" or "headings" in f:
            _require(set(f) == {"name", "required", "headings"}, "%s: its keys" % n)
            _require(isinstance(f["headings"], list) and all(_text(h) for h in f["headings"]), "%s: a heading" % n)
            continue
        if n == "manifest.json":
            _require(set(f) == {"name", "required", "fields"} and isinstance(f["fields"], list) and all(
                isinstance(x, dict) and set(x) == {"name", "type"} for x in f["fields"])
                and [(x["name"], x["type"]) for x in f["fields"]] == MANIFEST_FIELDS, "manifest.json: its fields")
            continue
        _require(set(f) == {"name", "required", "id_field", "ids", "fields"}, "%s: its keys" % n)
        fields = f["fields"]
        _require(isinstance(fields, list) and fields and all(isinstance(x, dict) for x in fields), "%s: its fields" % n)
        field_names = [x.get("name") for x in fields]
        _require(all(_text(x) for x in field_names) and len(set(field_names)) == len(field_names),
                 "%s: its field names" % n)
        for x in fields:
            where = "%s.%s" % (n, x["name"])
            _require(set(x) <= {"name", "type", "values", "min_words"} and x.get("type") in FIELD_TYPES,
                     "%s: its type" % where)
            _require((x["type"] == "choice") == ("values" in x), "%s: its values" % where)
            if x["type"] == "choice":
                _require(isinstance(x["values"], list) and x["values"] and all(isinstance(v, str) for v in x["values"]),
                         "%s: its values" % where)
            if "min_words" in x:
                _require(x["type"] == "text" and _count(x["min_words"]) and x["min_words"] is not None
                         and x["min_words"] >= 1, "%s: its min_words" % where)
        _require(isinstance(f["id_field"], str) and f["id_field"] in field_names, "%s: its id_field" % n)
        _require(f["ids"] is None or (isinstance(f["ids"], list) and all(isinstance(i, str) for i in f["ids"])
                                      and len(set(f["ids"])) == len(f["ids"])), "%s: its ids" % n)


def check_coding_list_record(clist):
    """A coding list (coding_items.json) before anything uses it: raises ValueError naming what is wrong."""
    _require(not surrogate_places(clist, "coding list"), "a surrogate code point")
    _require(isinstance(clist, dict) and clist.get("schema_type") == CODING_SCHEMA, "its schema_type")
    _require(_distinct_texts(clist.get("scale")), "its scale is not a list of distinct non-empty texts")
    entries = clist.get("entries")
    _require(isinstance(entries, list) and all(
        isinstance(e, dict) and _text(e.get("coding_id")) and isinstance(e.get("text"), str)
        and (e.get("unit") is None or isinstance(e.get("unit"), str)) for e in entries),
        "its entries are not objects each with a text coding_id, a text, and a unit that is a text or null")
    ids = [e["coding_id"] for e in entries]
    _require(len(set(ids)) == len(ids), "it repeats a coding id")


def _kit_records_problems(kit_files):
    problems = []
    try:
        manifest = strict_yaml(kit_files["KIT.yml"])
        _require(not surrogate_places(manifest, "KIT"), "a surrogate code point")
        _require(isinstance(manifest, dict) and tuple(manifest) == KIT_KEYS, "its fields")
        _require(manifest["schema_type"] == KIT_SCHEMA and manifest["grammar_version"] == GRAMMAR_VERSION,
                 "its schema_type or grammar_version")
        counts = manifest["counts"]
        _require(isinstance(counts, dict) and all(_count(v) for k, v in counts.items() if k != "edits_by_kind"),
                 "its counts")
        _require(all(isinstance(manifest["sets"].get(s), dict) and SHA_RX.match(str(manifest["sets"][s].get("sha256")))
                     and _count(manifest["sets"][s].get("files")) for s in ("earlier", "later")), "its sets")
        _require(isinstance(manifest["brief"], dict) and SHA_RX.match(str(manifest["brief"].get("sha256"))),
                 "its brief")
        fsets = manifest["finding_sets"]
        _require(isinstance(fsets, list) and all(
            isinstance(s, dict) and tuple(s) == FINDING_SET_KEYS and _text(s["set_id"]) and s["form"] in SET_FORMS
            and (s["bundle_id"] is None or _text(s["bundle_id"])) and SHA_RX.match(str(s["sha256"]))
            and _count(s["files"]) and s["folder"] == "%s/%s" % (CARRIED_FOLDER, s["set_id"])
            and isinstance(s["findings"], list) and s["findings"] and all(_text(x) for x in s["findings"])
            for s in fsets) and len({s["set_id"] for s in fsets}) == len(fsets), "its finding_sets")
    except (ValueError, KeyError, TypeError, AttributeError) as exc:
        problems.append(problem("KIT_RECORD_INVALID", "KIT.yml does not follow contract:technical_review_kit (%s)"
                                % exc))
    try:
        check_forms_record(strict_json(kit_files["forms.json"]))
    except (ValueError, KeyError, TypeError, AttributeError) as exc:
        problems.append(problem("KIT_RECORD_INVALID", "forms.json does not follow contract:technical_review_return "
                                "(%s)" % exc))
    try:
        edits = strict_json(kit_files["edits.json"])
        _require(not surrogate_places(edits, "edits"), "a surrogate code point")
        _require(isinstance(edits, list) and all(isinstance(e, dict) and _text(e.get("edit_id")) for e in edits),
                 "its edits are not objects each with a text edit_id")
        _require(len({e["edit_id"] for e in edits}) == len(edits), "an edit id repeats")
    except (ValueError, KeyError, TypeError, AttributeError) as exc:
        problems.append(problem("KIT_RECORD_INVALID", "edits.json does not follow contract:technical_review_kit "
                                "(%s)" % exc))
    if "items.json" in kit_files:
        try:
            items = strict_json(kit_files["items.json"])
            _require(not surrogate_places(items, "items"), "a surrogate code point")
            _require(isinstance(items, list) and all(
                isinstance(i, dict) and _text(i.get("item_id")) and i.get("version") in ("earlier", "later")
                and _text(i.get("unit")) and i.get("status") in STATUSES and isinstance(i.get("code"), bool)
                and (i.get("counterpart") is None or isinstance(i.get("counterpart"), str)) for i in items),
                "its items are not objects with an item_id, a version, a unit, a status, a code mark and a "
                "counterpart")
            _require(len({i["item_id"] for i in items}) == len(items), "an item id repeats")
        except (ValueError, KeyError, TypeError, AttributeError) as exc:
            problems.append(problem("KIT_RECORD_INVALID", "items.json does not follow contract:technical_review_kit "
                                    "(%s)" % exc))
    try:
        rows = strict_json(kit_files["pointers.json"])
        _require(not surrogate_places(rows, "pointers"), "a surrogate code point")
        _require(isinstance(rows, list) and all(
            isinstance(r, dict) and tuple(r) == POINTER_FIELDS and _text(r["pointer_id"]) and _text(r["file"])
            and isinstance(r["line"], int) and not isinstance(r["line"], bool) and r["line"] >= 1
            and isinstance(r["text"], str) and _text(r["target"]) and _text(r["links_to"])
            and isinstance(r["edit_ids"], list) and r["edit_ids"] and all(_text(x) for x in r["edit_ids"])
            for r in rows), "its rows are not objects with exactly the fields %s" % ", ".join(POINTER_FIELDS))
        _require(len({r["pointer_id"] for r in rows}) == len(rows), "a pointer id repeats")
    except (ValueError, KeyError, TypeError, AttributeError) as exc:
        problems.append(problem("KIT_RECORD_INVALID", "pointers.json does not follow contract:technical_review_kit "
                                "(%s)" % exc))
    try:
        kit_files["MISSION.md"].decode("utf-8")
    except UnicodeDecodeError as exc:
        problems.append(problem("KIT_RECORD_INVALID", "MISSION.md is not UTF-8 text (%s)" % _first_line(exc)))
    if "coding_items.json" in kit_files:
        try:
            check_coding_list_record(strict_json(kit_files["coding_items.json"]))
        except (ValueError, KeyError, TypeError, AttributeError) as exc:
            problems.append(problem("KIT_RECORD_INVALID", "coding_items.json does not follow "
                                    "contract:technical_review_kit (%s)" % exc))
    return problems


def _walk_kit(kit):
    """What stands under kit/, by lstat: (regular files, links, `_state` folders, folders that cannot be listed,
    other entries), each a set of paths relative to kit/ with forward slashes. A link is never followed and a
    `_state` folder is never entered, so nothing behind either is listed or read."""
    files, links, states, unlisted, others = set(), set(), set(), set(), set()
    stack = [""]
    while stack:
        rel_dir = stack.pop()
        full_dir = os.path.join(kit, *rel_dir.split("/")) if rel_dir else kit
        try:
            with os.scandir(full_dir) as it:
                entries = sorted(it, key=lambda entry: entry.name)
        except OS_FAULTS:
            unlisted.add(rel_dir or ".")
            continue
        for entry in entries:
            rel = rel_dir + "/" + entry.name if rel_dir else entry.name
            try:
                if is_link(entry.path):
                    links.add(rel)
                elif entry.is_dir(follow_symlinks=False):
                    if entry.name.lower() == "_state":
                        states.add(rel)
                    else:
                        stack.append(rel)
                elif entry.is_file(follow_symlinks=False):
                    files.add(rel)
                else:
                    others.add(rel)
            except OS_FAULTS:
                others.add(rel)
    return files, links, states, unlisted, others


def _read_build_report_digest(withheld):
    """(the pins digest the build report recorded, None) or (None, a problem): the report read strictly."""
    try:
        with open(os.path.join(withheld, "BUILD_REPORT.json"), "rb") as fh:
            raw = fh.read()
    except OS_FAULTS as exc:
        return None, problem("RET_PINS_CHANGED", "the build report cannot be read (%s)" % _first_line(exc))
    try:
        report = strict_json(raw)
    except RecordError as exc:
        return None, problem("RET_PINS_CHANGED", "the build report %s" % exc)
    places = surrogate_places(report, "report")
    if places:
        return None, problem("RET_PINS_CHANGED", "the build report holds a surrogate code point at %s" % places[0])
    recorded = report.get("pins_sha256") if isinstance(report, dict) else None
    if not isinstance(recorded, str) or not SHA_RX.match(recorded):
        return None, problem("RET_PINS_CHANGED", "the build report does not record the pins file's digest")
    return recorded, None


def check_kit(out, withheld=None, covered=None):
    """(problems, kit files) for one output folder: every pinned file matches, none is missing or extra, no link
    and no `_state` folder stands anywhere under kit/ (neither is entered or read), the pins file is the one the
    build report recorded (when the withheld folder is given), and the kit's records follow their contracts.
    `covered`, when given, is a dict this fills with what the check covered: `pins_compared_with_build_report`
    is true only when the withheld folder was given and the comparison ran."""
    if covered is not None:
        covered.setdefault("pins_compared_with_build_report", False)
        covered.setdefault("coding_summary_made", False)
    kit = os.path.join(out, "kit")
    if is_link(kit):
        return [problem("RET_KIT_LINK", "kit is a link; it is not followed")], {}
    if not os.path.isdir(kit):
        return [problem("RET_PINS_CHANGED", "the kit's pins file cannot be read (there is no kit folder)")], {}
    on_disk, links, states, unlisted, others = _walk_kit(kit)
    if "PINS.sha256" in links:
        return [problem("RET_KIT_LINK", "PINS.sha256 is a link; it is not followed")], {}
    pins, raw, problems = _read_pins(kit)
    if problems:
        return problems, {}
    if withheld is not None:
        recorded, trouble = _read_build_report_digest(withheld)
        if trouble:
            problems.append(trouble)
        else:
            if covered is not None:
                covered["pins_compared_with_build_report"] = True
            if recorded != sha256_bytes(raw):
                problems.append(problem("RET_PINS_CHANGED", "the pins file is not the one the build report recorded"))

    def behind(rel, places):
        return any(rel == p or rel.startswith(p + "/") for p in places)
    files = {}
    for rel, digest in sorted(pins.items()):
        if behind(rel, links):
            continue                      # the link is the problem, below; nothing behind it is read
        if rel not in on_disk:
            problems.append(problem("RET_KIT_FILE_MISSING", "%s is pinned and missing" % rel))
            continue
        try:
            with open(os.path.join(kit, *rel.split("/")), "rb") as fh:
                data = fh.read()
        except OS_FAULTS as exc:
            problems.append(problem("RET_KIT_FILE_MISSING", "%s is pinned and cannot be read (%s)" % (
                rel, _first_line(exc))))
            continue
        if sha256_bytes(data) != digest:
            problems.append(problem("RET_KIT_FILE_CHANGED", "%s does not match its pin" % rel))
        files[rel] = data
    for rel in sorted((on_disk | others) - set(pins) - {"PINS.sha256"}):
        problems.append(problem("RET_KIT_FILE_EXTRA", "%s is in the kit and not pinned" % rel))
    for rel in sorted(states):
        problems.append(problem("RET_KIT_FILE_EXTRA", "%s is a _state folder in the kit; it is not entered" % rel))
    for rel in sorted(unlisted):
        problems.append(problem("RET_KIT_FILE_EXTRA", "%s cannot be listed, so what stands in it cannot be compared "
                                "with the pins" % rel))
    for rel in sorted(links):
        pinned = any(behind(p, [rel]) for p in pins)
        problems.append(problem("RET_KIT_LINK", "%s is a link in the kit; it is not followed%s" % (
            rel, ", and the pinned files at or behind it are not read" if pinned else "")))
    if problems:
        return problems, files
    for name in KIT_RECORDS_NEEDED:
        if name not in files:
            return [problem("KIT_RECORD_INVALID", "the kit has no pinned %s" % name)], files
    return _kit_records_problems(files), files


def _norm_heading(text):
    t = norm_ws(re.sub(r"^\s*\d+[.)]\s*", "", text or ""))
    return t.casefold()


def _report_heading_problems(text, wanted):
    prose = bundle_check.strip_fences(text).split("\n")
    seen = [_norm_heading(m.group(2)) for m in (HEADING_RX.match(ln.rstrip("\r")) for ln in prose) if m]
    k = 0
    for h in seen:
        if k < len(wanted) and h == _norm_heading(wanted[k]):
            k += 1
    if k < len(wanted):
        return [problem("RET_HEADING", "the report lacks the heading %r, or has it out of order" % wanted[k])]
    return []


def _quote_place(text, line, quote, window):
    """(within the window, offset of the nearest place the quote stands, or None)."""
    lines = [ln.rstrip("\r") for ln in text.split("\n")]
    lo, hi = max(0, line - 1 - window), min(len(lines), line + window)
    inside = quote in "\n".join(lines[lo:hi])
    starts, pos = [], text.find(quote)
    while pos >= 0:
        starts.append(text.count("\n", 0, pos) + 1)
        pos = text.find(quote, pos + 1)
    offset = min((s - line for s in starts), key=abs) if starts else None
    return inside, offset


def _value_problems(name, row, fld, forms, ctx):
    """RET_VALUE and RET_TOO_SHORT problems for one field of one row."""
    v, t = row.get(fld["name"]), fld["type"]
    where = "%s %s.%s" % (name, ctx, fld["name"])
    bad = False
    if t in ("id", "kit_file"):
        bad = not isinstance(v, str) or not v
    elif t == "text":
        bad = not isinstance(v, str) or not v.strip()
        if not bad and fld.get("min_words") and len(v.split()) < fld["min_words"]:
            return [problem("RET_TOO_SHORT", "%s has %d words, fewer than %d" % (where, len(v.split()), fld["min_words"]))]
    elif t == "string":
        bad = not isinstance(v, str)
    elif t == "choice":
        bad = v not in fld["values"]
    elif t == "boolean":
        bad = not isinstance(v, bool)
    elif t in ("line", "count"):
        bad = not isinstance(v, int) or isinstance(v, bool) or v < (1 if t == "line" else 0)
    elif t == "sha256":
        bad = not isinstance(v, str) or not SHA_RX.match(v)
    elif t == "place_file":
        bad = not (v is None or (isinstance(v, str) and v) or (isinstance(v, list) and all(
            isinstance(x, str) and x for x in v)))
    elif t == "place_line":
        bad = v is not None and (not isinstance(v, int) or isinstance(v, bool) or v < 1)
    elif t == "place_quote":
        bad = v is not None and (not isinstance(v, str) or not v)
    elif t == "edit_or_null":
        bad = v is not None and (not isinstance(v, str) or not v)
    elif t == "unit_or_null":
        bad = v is not None and (not isinstance(v, str) or not v.strip())
    elif t == "finding_ids":
        bad = not isinstance(v, list) or not all(isinstance(x, str) for x in v)
    elif t == "finding_id":
        bad = not isinstance(v, str) or not re.match(forms["finding_id_pattern"], v)
    elif t == "observation_id":
        bad = not isinstance(v, str) or not re.match(forms["observation_id_pattern"], v)
    elif t == "places":
        bad = not isinstance(v, list) or not all(
            isinstance(x, str) and re.match(r"^[^:]+:\d+$", x) and x.rsplit(":", 1)[0] in ctx_kit_files(forms)
            for x in v)
    elif t == "recomputed":
        if not isinstance(v, list) or not all(isinstance(x, dict) for x in v):
            bad = True
        else:
            out = []
            want = [r["name"] for r in forms["recomputed_fields"]]
            for n, x in enumerate(v):
                if set(x) != set(want):
                    out.append(problem("RET_FIELDS", "%s[%d] has fields %s, not %s" % (where, n, sorted(x), want)))
                    continue
                for r in forms["recomputed_fields"]:
                    out += _value_problems(name, x, r, forms, "%s.recomputed[%d]" % (ctx, n))
            return out
    if bad:
        return [problem("RET_VALUE", "%s has the wrong form or a value outside its list: %r" % (where, v))]
    return []


def _place_problems(r, kit_files):
    """RET_PLACE and RET_QUOTE_FILE for one finding's place (RS8): `line` gives a file, a line and a quote; `page`
    one file and no line or quote; `pages` a list of two or more distinct files and no line or quote; `absent` no file,
    line or quote. Every file it names is a pinned text file of the kit."""
    place, f, line, quote = r.get("place"), r.get("file"), r.get("line"), r.get("quote")
    fid = r.get("finding_id")
    if place not in PLACES:
        return []                         # RET_VALUE, from the forms
    shape = {"line": isinstance(f, str) and isinstance(line, int) and isinstance(quote, str),
             "page": isinstance(f, str) and line is None and quote is None,
             "pages": isinstance(f, list) and len(f) >= 2 and len(set(map(str, f))) == len(f) and line is None
             and quote is None,
             "absent": f is None and line is None and quote is None}[place]
    if not shape:
        return [problem("RET_PLACE", "finding %s: the place %r and its file, line and quote disagree" % (fid, place))]
    out = []
    if place in ("page", "pages"):
        for path in ([f] if isinstance(f, str) else f):
            data = kit_files.get(path)
            if data is None or not is_text(data) or path == "PINS.sha256":
                out.append(problem("RET_QUOTE_FILE", "findings.json %s: %s is not a pinned text file of the kit" % (
                    fid, path)))
    return out


def ctx_kit_files(forms):
    return forms.get("_kit_files", ())


def check_return(out, withheld=None, covered=None):
    """(problems, summary) for the return in one output folder. It reads only, and decides nothing about
    whether a finding is right. `covered`, when given, is filled as check_kit fills it, and with
    `coding_summary_made`: true only when the summary holds the coding tables."""
    if covered is None:
        covered = {}
    problems, kit_files = check_kit(out, withheld, covered)
    if problems:
        return problems, {}
    forms = strict_json(kit_files["forms.json"])          # checked in full by check_kit
    forms["_kit_files"] = tuple(kit_files)
    edits = strict_json(kit_files["edits.json"])          # checked by check_kit
    window = forms["quote_window"]
    ret = os.path.join(out, "return")
    wanted = {f["name"]: f for f in forms["files"]}
    present, top_files, unreadable = {}, {}, set()
    if not os.path.isdir(ret):
        return [problem("RET_FILE_MISSING", "the output folder has no return folder")], {}
    try:
        listed = sorted(os.listdir(ret))
    except OS_FAULTS as exc:
        return [problem("RET_FILE_MISSING", "the return folder cannot be listed (%s)" % _first_line(exc))], {}
    for name in listed:
        full = os.path.join(ret, name)
        if name == forms["allowed_folder"] and os.path.isdir(full) and not is_link(full):
            continue
        if os.path.isfile(full) and not is_link(full):
            try:
                with open(full, "rb") as fh:
                    top_files[name] = fh.read()
            except OS_FAULTS as exc:
                problems.append(problem("RET_MALFORMED", "return/%s cannot be read (%s)" % (name, _first_line(exc))))
                unreadable.add(name)
                continue
        if name in wanted and name in top_files:
            present[name] = top_files[name]
            continue
        problems.append(problem("RET_FILE_EXTRA", "return/%s is not a return file" % name))
    for name, f in wanted.items():
        if f.get("required") and name not in present and name not in unreadable:
            problems.append(problem("RET_FILE_MISSING", "return/%s is missing" % name))
    parsed = {}
    for name, data in present.items():
        if not name.endswith(".json"):
            try:
                parsed[name] = data.decode("utf-8")
            except UnicodeDecodeError:
                problems.append(problem("RET_MALFORMED", "return/%s is not UTF-8" % name))
            continue
        try:
            value = strict_json(data)
        except RecordError as exc:
            problems.append(problem("RET_MALFORMED", "return/%s %s" % (name, exc)))
            continue
        if not isinstance(value, list) or not all(isinstance(r, dict) for r in value):
            problems.append(problem("RET_MALFORMED", "return/%s is not an array of objects" % name))
            continue
        if has_surrogate(value):
            problems.append(problem("RET_SURROGATE", "return/%s holds a string with a surrogate code point" % name))
        parsed[name] = value
    if "manifest.json" in parsed:
        rows = parsed["manifest.json"]
        others = {n: d for n, d in top_files.items() if n != "manifest.json"}
        mf = wanted["manifest.json"]["fields"]           # name, bytes and sha256, by check_forms_record
        if any(set(r) != {x["name"] for x in mf} for r in rows):
            problems.append(problem("RET_FIELDS", "manifest.json rows need exactly name, bytes and sha256"))
        else:
            # each row's values are checked before any is used, so a name that is not a text is a problem
            value_problems = [p for n, r in enumerate(rows) for fld in mf
                              for p in _value_problems("manifest.json", r, fld, forms, "row %d" % (n + 1))]
            problems += value_problems
            names = [r["name"] for r in rows]
            if not value_problems and (sorted(names) != sorted(others) or len(set(names)) != len(names) or any(
                    r["bytes"] != len(others[r["name"]]) or r["sha256"] != sha256_bytes(others[r["name"]])
                    for r in rows)):
                problems.append(problem("RET_MANIFEST", "manifest.json does not list the other return files as "
                                        "they are"))
    finding_ids = set()
    finding_rows = parsed.get("findings.json") if isinstance(parsed.get("findings.json"), list) else []
    for r in finding_rows:
        if isinstance(r.get("finding_id"), str):
            finding_ids.add(r["finding_id"])
    edit_ids = {e["edit_id"] for e in edits}
    for name, f in wanted.items():
        rows = parsed.get(name)
        if not isinstance(rows, list) or "fields" not in f or name == "manifest.json":
            continue
        want_fields = [x["name"] for x in f["fields"]]
        for n, row in enumerate(rows):
            ctx = "row %d" % (n + 1)
            if set(row) != set(want_fields):
                problems.append(problem("RET_FIELDS", "%s %s: missing %s, extra %s" % (
                    name, ctx, sorted(set(want_fields) - set(row)), sorted(set(row) - set(want_fields)))))
            for fld in f["fields"]:
                if fld["name"] in row:
                    problems += _value_problems(name, row, fld, forms, ctx)
        got = [r.get(f["id_field"]) for r in rows]
        repeated = sorted({str(x) for x in got if got.count(x) > 1})
        if repeated:
            problems.append(problem("RET_ID_REPEATED", "%s covers %s more than once" % (name, repeated)))
        if f.get("ids") is not None:
            want, have = set(f["ids"]), {x for x in got if isinstance(x, str)}
            if want - have:
                problems.append(problem("RET_ID_MISSING", "%s does not cover %s" % (name, sorted(want - have))))
            if have - want:
                problems.append(problem("RET_ID_EXTRA", "%s names %s, which the kit does not give" % (
                    name, sorted(have - want))))
    for r in parsed.get("edit_checks.json") or []:
        ids = r.get("finding_ids") if isinstance(r.get("finding_ids"), list) else []
        if r.get("result") in RESULTS and (r.get("result") == "finding") != bool(ids):
            problems.append(problem("RET_LINK_RESULT", "edit check %s: result %r and finding ids %s disagree" % (
                r.get("edit_id"), r.get("result"), ids)))
        unknown = sorted(set(x for x in ids if isinstance(x, str)) - finding_ids)
        if unknown:
            problems.append(problem("RET_LINK_UNKNOWN_ID", "edit check %s names %s, not a finding of this return"
                                    % (r.get("edit_id"), unknown)))
    for r in parsed.get("corrections.json") or []:
        ids = r.get("finding_ids") if isinstance(r.get("finding_ids"), list) else []
        places = r.get("other_places") if isinstance(r.get("other_places"), list) else []
        needs = r.get("judgment") != "resolved" or r.get("new_problem") is True or bool(places)
        if r.get("judgment") in JUDGMENTS and needs and not ids:
            problems.append(problem("RET_LINK_CORRECTION", "correction %s is %r%s and names no finding" % (
                r.get("finding_id"), r.get("judgment"), ", with another place" if places else "")))
        unknown = sorted(set(x for x in ids if isinstance(x, str)) - finding_ids)
        if unknown:
            problems.append(problem("RET_LINK_UNKNOWN_ID", "correction %s names %s, not a finding of this return"
                                    % (r.get("finding_id"), unknown)))
    for r in finding_rows:
        if isinstance(r.get("edit_id"), str) and r["edit_id"] not in edit_ids:
            problems.append(problem("RET_LINK_UNKNOWN_ID", "finding %s names the edit %s, which the kit does not "
                                    "give" % (r.get("finding_id"), r["edit_id"])))
    # A finding that names an edit is listed by that edit's own check (CR5). The rule is read where the edit's
    # check stands with a list of finding ids; a missing or malformed check is its own problem above.
    listed_by = {}
    for r in parsed.get("edit_checks.json") or []:
        if isinstance(r.get("edit_id"), str) and isinstance(r.get("finding_ids"), list):
            listed_by.setdefault(r["edit_id"], set()).update(x for x in r["finding_ids"] if isinstance(x, str))
    for r in finding_rows:
        eid, fid = r.get("edit_id"), r.get("finding_id")
        if isinstance(eid, str) and isinstance(fid, str) and eid in listed_by and fid not in listed_by[eid]:
            problems.append(problem("RET_LINK_EDIT", "finding %s names the edit %s, and that edit's check does not "
                                    "list it among its finding ids" % (fid, eid)))
    for r in finding_rows:
        problems += _place_problems(r, kit_files)
    for name, id_field in (("findings.json", "finding_id"), ("observations.json", "observation_id")):
        for r in parsed.get(name) or []:
            if name == "findings.json" and r.get("place") != "line":
                continue                  # a finding that names no line has no quote to find (RS8)
            fpath, line, quote = r.get("file"), r.get("line"), r.get("quote")
            if not isinstance(fpath, str) or not isinstance(line, int) or isinstance(line, bool) \
                    or not isinstance(quote, str) or not quote:
                continue
            data = kit_files.get(fpath)
            if data is None or not is_text(data) or fpath == "PINS.sha256":
                problems.append(problem("RET_QUOTE_FILE", "%s %s: %s is not a pinned text file of the kit" % (
                    name, r.get(id_field), fpath)))
                continue
            inside, offset = _quote_place(data.decode("utf-8"), line, quote, window)
            if not inside:
                problems.append(problem("RET_QUOTE_PLACE", "%s %s: the quote is not within %d lines of %s line %d "
                                        "(%s)" % (name, r.get(id_field), window, fpath, line,
                                                  "not found" if offset is None else "found %+d lines away" % offset)))
    report = wanted.get("TECHNICAL_REVIEW.md")
    if report and isinstance(parsed.get("TECHNICAL_REVIEW.md"), str):
        problems += _report_heading_problems(parsed["TECHNICAL_REVIEW.md"], report["headings"])
    key = None
    if withheld is not None and "coding_items.json" in kit_files:
        key, trouble = read_coding_key(withheld, kit_files)
        if trouble:
            problems.append(trouble)
    summary = summarize(parsed, kit_files, key)
    covered["coding_summary_made"] = "coding_by_unit_version_level" in summary
    return problems, summary


def read_coding_key(withheld, kit_files):
    """(the key's rows, None) or (None, a RET_CODING_KEY problem): the withheld coding key, read strictly, with
    exactly its fields and exactly the kit's coding ids, once each. Never passed over in silence."""
    want = [e["coding_id"] for e in strict_json(kit_files["coding_items.json"])["entries"]]   # checked by check_kit
    try:
        with open(os.path.join(withheld, "coding_key.json"), "rb") as fh:
            raw = fh.read()
    except OS_FAULTS as exc:
        return None, problem("RET_CODING_KEY", "the coding key cannot be read (%s)" % _first_line(exc))
    try:
        rows = strict_json(raw)
    except RecordError as exc:
        return None, problem("RET_CODING_KEY", "the coding key %s" % exc)
    if surrogate_places(rows, "key"):
        return None, problem("RET_CODING_KEY", "the coding key holds a surrogate code point")
    if not isinstance(rows, list) or not all(
            isinstance(r, dict) and set(r) == set(KEY_FIELDS)
            and all(_text(r[k]) for k in KEY_FIELDS if k != "counterpart")
            and r["version"] in ("earlier", "later")
            and (r["counterpart"] is None or isinstance(r["counterpart"], str)) for r in rows):
        return None, problem("RET_CODING_KEY", "the coding key is not a list of rows with exactly the fields %s"
                             % ", ".join(KEY_FIELDS))
    got = [r["coding_id"] for r in rows]
    if sorted(got) != sorted(want) or len(set(got)) != len(got):
        return None, problem("RET_CODING_KEY", "the coding key does not hold exactly the kit's %d coding ids, once "
                             "each" % len(want))
    return rows, None


def summarize(parsed, kit_files, key_rows):
    """What the check prints beside the problems, from the files and not from the reviewer's report. The coding
    tables are made only from a coding key that read_coding_key admitted. Every row is used defensively: a value
    of the wrong form is reported by check_return and does not stop the summary."""
    def rows(name):
        v = parsed.get(name)
        return v if isinstance(v, list) else []

    checks = rows("edit_checks.json")
    by_result = {}
    for r in checks:
        by_result[str(r.get("result"))] = by_result.get(str(r.get("result")), 0) + 1
    recomputed = [(r.get("edit_id"), x) for r in checks
                  for x in (r.get("recomputed") if isinstance(r.get("recomputed"), list) else []) if isinstance(x, dict)]
    out = {"edit_checks_by_result": dict(sorted(by_result.items())),
           "recomputed_entries": len(recomputed),
           "recomputed_that_do_not_agree": [[eid, x.get("quantity")] for eid, x in recomputed
                                            if x.get("agrees") is not True],
           "corrections": [[r.get("finding_id"), r.get("judgment"), r.get("new_problem"), r.get("other_places"),
                            r.get("finding_ids")] for r in rows("corrections.json")],
           "findings": [[r.get("finding_id"), r.get("part"), r.get("unit"), r.get("kind"), r.get("finding_class"),
                         r.get("priority"), r.get("confidence")] for r in rows("findings.json")],
           "observations": len(rows("observations.json"))}
    if key_rows is None or "items.json" not in kit_files:
        return out
    key = {k["coding_id"]: k for k in key_rows}
    items = {i["item_id"]: i for i in strict_json(kit_files["items.json"])}       # checked by check_kit
    levels = {r["coding_id"]: r for r in rows("levels.json") if isinstance(r.get("coding_id"), str)}
    by_item = {k["item_id"]: levels.get(cid) for cid, k in key.items()}
    table = {}
    for cid, k in sorted(key.items()):
        lv = (levels.get(cid) or {}).get("level")
        cell = table.setdefault(k["unit"], {}).setdefault(k["version"], {})
        cell[str(lv)] = cell.get(str(lv), 0) + 1
    out["coding_by_unit_version_level"] = table
    pairs = []
    for i in items.values():
        if i["version"] != "later" or i["status"] == "same" or not i["code"]:
            continue
        twin = i["counterpart"]
        if twin is None:  # a new item replaces the dropped earlier item at the same place in its list
            cand = "E" + i["item_id"][1:]
            twin = cand if cand in items and items[cand]["status"] == "dropped" else None
        before, after = by_item.get(twin) or {}, by_item.get(i["item_id"]) or {}
        pairs.append({"later_item": i["item_id"], "status": i["status"], "earlier_item": twin,
                      "level_before": before.get("level"), "level_after": after.get("level"),
                      "reason_before": before.get("reason"), "reason_after": after.get("reason")})
    out["changed_or_replaced_items"] = pairs
    return out


# =====================================================================================================
# 9. the comparison of two codings
# =====================================================================================================
def _load_coding_json(path, label, problems):
    """(True, value) for one coding or coding list read strictly, or (False, None) with a CMP_INPUT_INVALID
    problem appended."""
    try:
        with open(path, "rb") as fh:
            raw = fh.read()
    except OS_FAULTS as exc:
        problems.append(problem("CMP_INPUT_INVALID", "%s cannot be read (%s)" % (label, _first_line(exc))))
        return False, None
    try:
        value = strict_json(raw)
    except RecordError as exc:
        problems.append(problem("CMP_INPUT_INVALID", "%s %s" % (label, exc)))
        return False, None
    if surrogate_places(value, ""):
        problems.append(problem("CMP_INPUT_INVALID", "%s holds a surrogate code point" % label))
        return False, None
    return True, value


def _coding_entries(levels, clist, label, problems):
    """([(normalized text, coding id, unit, level, text)], scale) for one coding and its coding list, both
    checked before they are used; (None, None) with a problem appended otherwise."""
    try:
        check_coding_list_record(clist)
    except (ValueError, KeyError, TypeError, AttributeError) as exc:
        problems.append(problem("CMP_INPUT_INVALID", "%s: the coding list is not a %s (%s)" % (
            label, CODING_SCHEMA, exc)))
        return None, None
    if not isinstance(levels, list) or not all(isinstance(r, dict) for r in levels):
        problems.append(problem("CMP_INPUT_INVALID", "%s: the coding is not an array of objects" % label))
        return None, None
    ids = [e["coding_id"] for e in clist["entries"]]
    got = [r.get("coding_id") for r in levels]
    if not all(isinstance(g, str) for g in got) or sorted(got) != sorted(ids) or len(set(got)) != len(got):
        problems.append(problem("CMP_INPUT_INVALID", "%s: the coding does not cover the coding list's ids once each"
                                % label))
        return None, None
    by_id = {e["coding_id"]: e for e in clist["entries"]}
    out = []
    for r in levels:
        lv = r.get("level")
        if not isinstance(lv, str) or lv not in clist["scale"]:
            problems.append(problem("CMP_LEVEL_UNKNOWN", "%s: %s has the level %r, not on the scale" % (
                label, r["coding_id"], lv)))
            continue
        e = by_id[r["coding_id"]]
        out.append((norm_ws(e["text"]), r["coding_id"], e.get("unit"), lv, e["text"]))
    return out, clist["scale"]


def _by_text(entries):
    """One coding's entries grouped by their normalized text: {text: entries, levels, units, texts}."""
    groups = {}
    for t, _cid, unit, level, full in entries:
        g = groups.setdefault(t, {"entries": 0, "levels": set(), "units": set(), "texts": set()})
        g["entries"] += 1
        g["levels"].add(level)
        g["units"].add(str(unit))
        g["texts"].add(full)
    return groups


def kappa(pairs):
    """(observed agreement, agreement expected by chance, Cohen's kappa or None when chance agreement is 1)."""
    n = len(pairs)
    po = sum(1 for a, b in pairs if a == b) / n
    ca, cb = {}, {}
    for a, b in pairs:
        ca[a] = ca.get(a, 0) + 1
        cb[b] = cb.get(b, 0) + 1
    pe = sum(ca[k] * cb.get(k, 0) for k in ca) / (n * n)
    return po, pe, (None if pe >= 1 else (po - pe) / (1 - pe))


def _log_binomial_coefficients(n, start):
    """log C(n, j) for j = start .. n, by math.lgamma, so that no n the inputs allow overflows (review point R1)."""
    top = math.lgamma(n + 1)
    return [top - math.lgamma(j + 1) - math.lgamma(n - j + 1) for j in range(start, n + 1)]


def _beta_cdf(x, a, b, log_coefficients=None):
    """The regularized incomplete beta function for whole a and b: I_x(a, b) = P(Binomial(a + b - 1, x) >= a).

    Computed in logarithms (corrective point R1 of the review of CURR-TECHNICAL-REVIEW-V01-002): each term's
    logarithm, log C(n, j) + j log x + (n - j) log(1 - x), is formed with math.lgamma, and the terms are added as
    exp(term - largest) and scaled back (the log-sum-exp form), so no term and no sum can overflow for any count
    of texts. The 0.1 form multiplied a whole-number coefficient by a float and overflowed above about a thousand
    texts. The terms carry a relative error of about n log(n) times 1e-16 (below 1e-9 up to a million texts), which
    is far inside the six decimals the report prints."""
    n = a + b - 1
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    logs_c = log_coefficients if log_coefficients is not None else _log_binomial_coefficients(n, a)
    lx, l1x = math.log(x), math.log1p(-x)
    logs = [lc + j * lx + (n - j) * l1x for lc, j in zip(logs_c, range(a, n + 1))]
    top = max(logs)
    return min(1.0, math.exp(top) * math.fsum(math.exp(v - top) for v in logs))


def _beta_quantile(q, a, b):
    """The q quantile of Beta(a, b), whole a and b, by bisection on [0, 1] (100 halvings, which reaches the
    resolution of a float), with the coefficients' logarithms computed once."""
    logs_c = _log_binomial_coefficients(a + b - 1, a)
    lo, hi = 0.0, 1.0
    for _ in range(100):
        mid = (lo + hi) / 2
        if _beta_cdf(mid, a, b, logs_c) < q:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def compare_codings(first_levels, first_list, second_levels, second_list, split_at):
    """Two codings, each with its coding list. Within one coding, entries whose texts are equal after whitespace
    is normalized are one text: with one level among them it counts once; with two or more levels it is listed
    under `texts_coded_two_ways`, with its levels and its coding, and left out of the agreement figures. The
    report accounts for every entry of each coding, and nothing in it depends on the order of the coding ids.
    Returns (problems, report)."""
    problems = []
    loaded = []
    for path, label in ((first_levels, "the first coding"), (first_list, "the first coding list"),
                        (second_levels, "the second coding"), (second_list, "the second coding list")):
        _ok, value = _load_coding_json(path, label, problems)
        loaded.append(value)
    if problems:
        return problems, {}
    a, scale_a = _coding_entries(loaded[0], loaded[1], "the first coding", problems)
    b, scale_b = _coding_entries(loaded[2], loaded[3], "the second coding", problems)
    if problems:
        return problems, {}
    if scale_a != scale_b:
        return [problem("CMP_INPUT_INVALID", "the two coding lists use different scales")], {}
    if not isinstance(split_at, str) or split_at not in scale_a:
        return [problem("CMP_LEVEL_UNKNOWN", "the level to split at, %r, is not on the scale" % split_at)], {}
    idx = {lv: n for n, lv in enumerate(scale_a)}
    group_a, group_b = _by_text(a), _by_text(b)
    two_ways_a = {t for t, g in group_a.items() if len(g["levels"]) > 1}
    two_ways_b = {t for t, g in group_b.items() if len(g["levels"]) > 1}
    shared = sorted(set(group_a) & set(group_b))
    compared = [t for t in shared if t not in two_ways_a and t not in two_ways_b]
    if not shared:
        return [problem("CMP_NO_SHARED_TEXT", "the two codings share no text")], {}
    if not compared:
        # review point R4: the message lists those texts, each with its levels and the coding that gave them
        listed = []
        for t in shared:
            ways = ["the %s coding as %s" % (which, " and ".join(sorted(groups[t]["levels"], key=idx.get)))
                    for which, groups, two_ways in (("first", group_a, two_ways_a), ("second", group_b, two_ways_b))
                    if t in two_ways]
            listed.append("%r (coded two ways in %s)" % (min(group_a[t]["texts"]), "; in ".join(ways)))
        return [problem("CMP_NO_SHARED_TEXT", "every text the two codings share is coded two ways in one of them, "
                        "so no text is left to compare: %s" % "; ".join(listed))], {}
    rows = [{"text": min(group_a[t]["texts"]), "unit": ", ".join(sorted(group_a[t]["units"])),
             "first": next(iter(group_a[t]["levels"])), "second": next(iter(group_b[t]["levels"]))} for t in compared]

    def accounting(groups, two_ways):
        entries = sum(g["entries"] for g in groups.values())
        return {"entries": entries, "distinct_texts": len(groups), "repeated_entries": entries - len(groups),
                "texts_coded_two_ways": len(two_ways)}
    coded_two_ways = [{"text": min(groups[t]["texts"]), "coding": which,
                       "levels": sorted(groups[t]["levels"], key=idx.get), "entries": groups[t]["entries"],
                       "in_both": t in group_a and t in group_b}
                      for which, groups, two_ways in (("first", group_a, two_ways_a), ("second", group_b, two_ways_b))
                      for t in sorted(two_ways)]
    pairs = [(r["first"], r["second"]) for r in rows]
    po, pe, k = kappa(pairs)
    cut = idx[split_at]
    po2, pe2, k2 = kappa([(idx[x] >= cut, idx[y] >= cut) for x, y in pairs])
    agree = sum(1 for x, y in pairs if x == y)
    n = len(pairs)
    a_post, b_post = agree + 1, n - agree + 1
    by_unit = {}
    for r in rows:
        u = by_unit.setdefault(str(r["unit"]), {"texts": 0, "agree": 0})
        u["texts"] += 1
        u["agree"] += r["first"] == r["second"]
    report = {"first_coding": accounting(group_a, two_ways_a), "second_coding": accounting(group_b, two_ways_b),
              "texts_in_both": len(shared), "texts_in_both_left_out": len(shared) - n, "texts_compared": n,
              "agree": agree,
              "scale": {"observed": round(po, 6), "chance": round(pe, 6),
                        "kappa": None if k is None else round(k, 6)},
              "split_at": split_at,
              "two_groups": {"observed": round(po2, 6), "chance": round(pe2, 6),
                             "kappa": None if k2 is None else round(k2, 6)},
              "agreement_rate_flat_prior": {"prior": "Beta(1, 1)", "posterior": "Beta(%d, %d)" % (a_post, b_post),
                                            "mean": round(a_post / (a_post + b_post), 6),
                                            "central_95": [round(_beta_quantile(0.025, a_post, b_post), 6),
                                                           round(_beta_quantile(0.975, a_post, b_post), 6)]},
              "by_unit": dict(sorted(by_unit.items())),
              "coded_differently": [{"text": r["text"], "unit": r["unit"], "first": r["first"], "second": r["second"],
                                     "levels_moved": idx[r["second"]] - idx[r["first"]]}
                                    for r in rows if r["first"] != r["second"]],
              "texts_coded_two_ways": coded_two_ways,
              "texts_only_in_first": len(set(group_a) - set(group_b)),
              "texts_only_in_second": len(set(group_b) - set(group_a))}
    return [], report


# =====================================================================================================
# 10. the findings ledger of one offering's revision, the closing of a finding, the decision list, and the
#     earlier findings for a next review (mission CURR-TECHNICAL-REVIEW-V02-001: RS3, RS4, RS5, RS8)
# =====================================================================================================
LEDGER_SCHEMA = "technical_review_findings_ledger"
LEDGER_ID_RX = re.compile(r"^trl-[a-z0-9][a-z0-9-]{2,78}$")
LEDGER_FILE_RX = re.compile(r"^(trl-[a-z0-9][a-z0-9-]{2,78})\.r([1-9][0-9]{0,5})\.jsonl$")
WHEN_RX = re.compile(r"^(\d{4}-\d{2}-\d{2})(?:$|[T ,][^\r\n]{0,60}$)")
ROLES = ("orchestrating_session", "reviewer", "human")
# Polish's disposition values where they mean the same (open, selected, resolved, rejected), and two the ledger
# defines in contract:technical_review_ledger because Polish has none for them: `changed` (the human chose a change
# and a change set or bundle record that carries it is linked, and no later review has rechecked it) and
# `closed_without_recheck` (the human's recorded words close it without a recheck).
DISPOSITIONS = ("open", "selected", "changed", "resolved", "rejected", "closed_without_recheck")
ANSWER_DISPOSITIONS = ("selected", "rejected", "closed_without_recheck")
WAITING_ON_HUMAN = ("open", "changed")
DECISION_AUTHORITY = "human_reserved"      # every decision about a finding is the human's (contract:technical_review_return)
ENTRY_KINDS = ("ledger_started", "return_added", "finding", "human_answer", "change_linked", "recheck",
               "recommendation")
# The entry kinds that enter a finding: a reviewer's, from a checked return, and since 0.3.0 one of the writer's own.
FINDING_KINDS = ("finding", "own_finding")
_COMMON = ("entry_id", "entry_kind", "made_by", "made_on", "recorded_by", "recorded_on")
ENTRY_FIELDS = {
    "ledger_started": _COMMON + ("ledger_id", "subject", "decider"),
    "return_added": _COMMON + ("review_id", "review_revision", "brief_id", "kit_pins_sha256", "return_manifest_sha256",
                               "pins_compared_with_build_report", "finding_ids"),
    "finding": _COMMON + ("finding_id", "review_id", "kit_pins_sha256", "return_manifest_sha256", "decision_authority",
                          "returned", "returned_key_order"),
    "human_answer": _COMMON + ("finding_ids", "words", "said_by", "said_on", "record", "answered", "disposition",
                               "reading"),
    "change_linked": _COMMON + ("finding_ids", "change_refs"),
    "recheck": _COMMON + ("finding_id", "review_id", "kit_pins_sha256", "return_manifest_sha256", "judgment",
                          "new_problem", "other_places", "evidence", "finding_ids"),
    "recommendation": _COMMON + ("finding_ids", "recommendation"),
}
# The entries of grammar 0.3.0 (mission CURR-TECHNICAL-REVIEW-V03-001): a finding also holds the set it was found in
# (`found_in`, taken from the kit its return was checked against, or null when its file stands in neither of that
# kit's sets), and a recheck the digest of the object its kit carried for the finding (`carried_sha256`), which is the
# object the ledger's carry writes for it (R1). The entries of 0.2.0 are read as 0.2.0 read them.
ENTRY_FIELDS_0_3 = dict(ENTRY_FIELDS)
ENTRY_FIELDS_0_3.update({"finding": ENTRY_FIELDS["finding"] + ("found_in",),
                         "recheck": ENTRY_FIELDS["recheck"] + ("carried_sha256",),
                         # R6: a finding made by the change set's writer or by the orchestrating session, not by a
                         # reviewer, entered by ledger-own-find
                         "own_finding": _COMMON + ("finding_id", "label", "decision_authority", "found", "found_in",
                                                   "record")})
ENTRY_FIELDS_BY_GRAMMAR = {"0.2.0": ENTRY_FIELDS, "0.3.0": ENTRY_FIELDS_0_3}
# The roles of 0.3.0 add the change set's writer, who makes a find of the writer's own (R6).
OWN_ROLES = ("change_writer", "orchestrating_session")
ROLES_BY_GRAMMAR = {"0.2.0": ROLES, "0.3.0": ROLES + ("change_writer",)}
OWN_ROLE_WORDS = {"change_writer": "the change's writer", "orchestrating_session": "the orchestrating session"}
# An own find's id: OWN, a hyphen and three digits, given by the command in the order the finds are entered. A
# return's finding id is one capital letter other than O, a hyphen and three digits (FINDING_PATTERN_RX), and an
# observation's is O, a hyphen and three digits, so no return can give this form.
OWN_ID_RX = re.compile(r"^OWN-[0-9]{3}$")
# An own find's object, in the forms of a return's finding where the return has the field, in this order: what the
# carry writes for it, with the role of who found it and the set it was found in after these.
OWN_FOUND_KEYS = ("finding_id", "unit", "place", "file", "line", "quote", "kind", "what_is_wrong", "evidence",
                  "proposed_action")
HEADER_FIELDS = ("schema_type", "grammar_version", "ledger_id", "revision", "previous", "entries", "dispositions")


def canonical(value):
    """The one form a ledger line is written in: JSON with sorted keys, UTF-8 kept as it is, on one line."""
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(", ", ": "))


def _when_ok(value):
    if not isinstance(value, str):
        return False
    m = WHEN_RX.match(value)
    if not m:
        return False
    try:
        datetime.date.fromisoformat(m.group(1))
    except ValueError:
        return False
    return True


def revision_name(ledger_id, n):
    return "%s.r%d.jsonl" % (ledger_id, n)


class LedgerRevision:
    def __init__(self, n, name, raw, header, entries, lines):
        self.n, self.name, self.raw, self.header, self.entries, self.lines = n, name, raw, header, entries, lines


def _entry_problems(e, n, decider, grammar=GRAMMAR_VERSION):
    """The form of one entry (LEDGER_REVISION_INVALID), in its revision's grammar; `n` is its place, from 1."""
    out = []
    fields_of, roles = ENTRY_FIELDS_BY_GRAMMAR[grammar], ROLES_BY_GRAMMAR[grammar]
    kind = e.get("entry_kind") if isinstance(e, dict) else None
    if kind not in fields_of:
        return ["entry %d: its entry_kind %r is not one of %s" % (n, kind, list(fields_of))]
    if tuple(sorted(e)) != tuple(sorted(fields_of[kind])):
        return ["entry %d (%s): its fields are not exactly %s" % (n, kind, ", ".join(fields_of[kind]))]
    if e["entry_id"] != "L%04d" % n:
        out.append("entry %d: its id is %r, not L%04d" % (n, e["entry_id"], n))
    mb = e["made_by"]
    if not (isinstance(mb, dict) and set(mb) == {"role", "name"} and mb["role"] in roles and _text(mb["name"])):
        out.append("entry %d: made_by is not {role, name} with a role of %s" % (n, list(roles)))
    if "found_in" in e and not (e["found_in"] is None or found_in_problem(e["found_in"]) is None):
        out.append("entry %d: found_in is not null or {%s}" % (n, ", ".join(FOUND_IN_KEYS)))
    if "carried_sha256" in e and not (isinstance(e["carried_sha256"], str) and SHA_RX.match(e["carried_sha256"])):
        out.append("entry %d: carried_sha256 is not a 64-hex SHA-256" % n)
    for f in ("made_on", "recorded_on"):
        if not _when_ok(e[f]):
            out.append("entry %d: %s does not begin with a date YYYY-MM-DD" % (n, f))
    if not _text(e["recorded_by"]):
        out.append("entry %d: recorded_by is not a text" % n)
    ids = e.get("finding_ids")
    if "finding_ids" in e and not (isinstance(ids, list) and all(_text(x) for x in ids)
                                   and len(set(ids)) == len(ids) and (ids or kind in ("return_added", "recheck"))):
        out.append("entry %d: finding_ids is not a list of distinct ids%s" % (
            n, "" if kind in ("return_added", "recheck") else ", at least one"))
    for f in ("kit_pins_sha256", "return_manifest_sha256"):
        if f in e and not (isinstance(e[f], str) and SHA_RX.match(e[f])):
            out.append("entry %d: %s is not a 64-hex SHA-256" % (n, f))
    if kind == "ledger_started":
        if not (isinstance(e["ledger_id"], str) and LEDGER_ID_RX.match(e["ledger_id"])) or not _text(e["subject"]) \
                or not _text(e["decider"]):
            out.append("entry %d: a ledger needs an id trl-..., a subject and a decider" % n)
    elif kind == "return_added":
        if not (_text(e["review_id"]) and _text(e["brief_id"]) and isinstance(e["review_revision"], int)
                and not isinstance(e["review_revision"], bool) and isinstance(e["pins_compared_with_build_report"], bool)):
            out.append("entry %d: the return's review id, revision, brief id or coverage" % n)
    elif kind == "finding":
        r, order = e["returned"], e["returned_key_order"]
        if not (_text(e["finding_id"]) and _text(e["review_id"]) and e["decision_authority"] == DECISION_AUTHORITY
                and isinstance(r, dict) and r.get("finding_id") == e["finding_id"]
                and isinstance(order, list) and sorted(order) == sorted(r)):
            out.append("entry %d: a finding needs its id, its review, decision_authority %s and the object as "
                       "returned" % (n, DECISION_AUTHORITY))
    elif kind == "human_answer":
        rec, ans = e["record"], e["answered"]
        rec_ok = lambda x: isinstance(x, dict) and set(x) == {"path", "sha256", "place"} and _text(x["path"]) \
            and isinstance(x["sha256"], str) and SHA_RX.match(x["sha256"]) and _text(x["place"])  # noqa: E731
        if not (_text(e["words"]) and _text(e["said_by"]) and _when_ok(e["said_on"]) and rec_ok(rec)
                and isinstance(ans, dict) and set(ans) == {"quote", "record"} and _text(ans["quote"])
                and rec_ok(ans["record"]) and e["disposition"] in ANSWER_DISPOSITIONS
                and (e["reading"] is None or _text(e["reading"]))):
            out.append("entry %d: a human answer needs the words, who and when, the record, the message answered, "
                       "a disposition of %s and a reading or null" % (n, list(ANSWER_DISPOSITIONS)))
        elif decider is not None and e["said_by"] != decider:
            out.append(("LEDGER_DECIDER", "entry %d: the words are %s's, and this ledger's decider is %s" % (
                n, e["said_by"], decider)))
    elif kind == "change_linked":
        refs = e["change_refs"]
        if not (isinstance(refs, list) and refs and all(
                isinstance(x, dict) and set(x) == {"path", "sha256"} and _text(x["path"])
                and isinstance(x["sha256"], str) and SHA_RX.match(x["sha256"]) for x in refs)):
            out.append("entry %d: change_refs is not a list of {path, sha256}" % n)
    elif kind == "recheck":
        if not (_text(e["finding_id"]) and _text(e["review_id"]) and e["judgment"] in JUDGMENTS
                and isinstance(e["new_problem"], bool) and isinstance(e["other_places"], list)
                and all(_text(x) for x in e["other_places"]) and _text(e["evidence"])):
            out.append("entry %d: a recheck needs its finding, review, judgment, new_problem, places and evidence" % n)
    elif kind == "recommendation":
        if not _text(e["recommendation"]):
            out.append("entry %d: a recommendation needs its text" % n)
    elif kind == "own_finding":
        found, rec = e["found"], e["record"]
        if not (isinstance(e["finding_id"], str) and OWN_ID_RX.match(e["finding_id"])
                and (e["label"] is None or _text(e["label"])) and e["decision_authority"] == DECISION_AUTHORITY
                and isinstance(mb, dict) and mb.get("role") in OWN_ROLES
                and isinstance(found, dict) and tuple(sorted(found)) == tuple(sorted(OWN_FOUND_KEYS))
                and found.get("finding_id") == e["finding_id"] and own_find_problem(found) is None
                and isinstance(e["found_in"], dict) and e["found_in"].get("file_prefix") == ""
                and isinstance(rec, dict) and set(rec) == {"path", "sha256", "place"} and _text(rec["path"])
                and isinstance(rec["sha256"], str) and SHA_RX.match(rec["sha256"]) and _text(rec["place"])):
            out.append("entry %d: a find of the writer's own needs an id OWN-nnn, a label or null, decision_authority "
                       "%s, a role of %s, the find in its forms, the set it was found in and its record" % (
                           n, DECISION_AUTHORITY, list(OWN_ROLES)))
    return out


def own_find_problem(found):
    """What is wrong with the forms of an own find's object (its fields but finding_id), or None. The forms are a
    return's finding's (contract:technical_review_return): a unit or null, a place, a file, line and quote that fit
    it (own_place_problem), a kind of the forms' base list, and three non-empty texts."""
    if not (found.get("unit") is None or _text(found.get("unit"))):
        return "its unit is not a text or null"
    if found.get("place") not in PLACES:
        return "its place is not one of %s" % list(PLACES)
    if found.get("kind") not in BASE_KINDS:
        return "its kind is not one of the forms' kinds"
    for f in ("what_is_wrong", "evidence", "proposed_action"):
        if not _text(found.get(f)) or has_surrogate_text(found.get(f)):
            return "its %s is not a non-empty text" % f
    f, line, quote = found.get("file"), found.get("line"), found.get("quote")
    if not (f is None or isinstance(f, str) or (isinstance(f, list) and all(isinstance(x, str) for x in f))):
        return "its file is not a text, a list of texts or null"
    if not (line is None or (isinstance(line, int) and not isinstance(line, bool) and line >= 1)):
        return "its line is not a whole number from 1 or null"
    if not (quote is None or isinstance(quote, str)):
        return "its quote is not a text or null"
    return None


def own_place_problem(found):
    """RS8's place rule, for an own find: `line` gives a file, a line and a quote; `page` one file; `pages` two or
    more distinct files; `absent` none. None when it holds."""
    place, f, line, quote = found["place"], found["file"], found["line"], found["quote"]
    ok = {"line": isinstance(f, str) and bool(f) and isinstance(line, int) and isinstance(quote, str) and bool(quote),
          "page": isinstance(f, str) and bool(f) and line is None and quote is None,
          "pages": isinstance(f, list) and len(f) >= 2 and len(set(f)) == len(f) and all(f) and line is None
          and quote is None,
          "absent": f is None and line is None and quote is None}[place]
    return None if ok else "its place %r and its file, line and quote disagree" % place


def derive_dispositions(entries):
    """THE derivation of each finding's disposition from its entries, in ledger order (RS4; the check computes it
    again). A finding entry opens it. A human answer sets the disposition its recorded words decide: `selected` (a
    change), `rejected` (no change) or `closed_without_recheck`. A change linked while it is `selected` makes it
    `changed`; a change alone does nothing else. A later review's recheck that judges it `resolved` and brings no new
    problem makes it `resolved`; any other recheck makes it `open` again, for a new decision. A recommendation and a
    reading change nothing. Returns ({finding id: disposition}, {finding id: the id of the entry that set it})."""
    disp, setter = {}, {}
    for e in entries:
        kind = e["entry_kind"]
        if kind in FINDING_KINDS:
            disp[e["finding_id"]], setter[e["finding_id"]] = "open", e["entry_id"]
        elif kind == "human_answer":
            for f in e["finding_ids"]:
                if f in disp:
                    disp[f], setter[f] = e["disposition"], e["entry_id"]
        elif kind == "change_linked":
            for f in e["finding_ids"]:
                if disp.get(f) == "selected":
                    disp[f], setter[f] = "changed", e["entry_id"]
        elif kind == "recheck":
            f = e["finding_id"]
            if f in disp:
                ok = e["judgment"] == "resolved" and e["new_problem"] is False
                disp[f], setter[f] = ("resolved" if ok else "open"), e["entry_id"]
    return disp, setter


def _ledger_folder_problems(folder, must_exist=True):
    if is_inside(folder, ROOT):
        return [problem("LEDGER_FOLDER_INVALID", "the ledger folder sits inside this repository")]
    if has_state_segment(folder):
        return [problem("LEDGER_FOLDER_INVALID", "the ledger folder has a _state folder in its path")]
    if not must_exist:
        if os.path.lexists(folder):
            return [problem("LEDGER_FOLDER_INVALID", "the ledger folder %s exists; a new ledger starts in a new "
                            "folder" % _shown_path(folder))]
        return []
    if is_link(folder) or not os.path.isdir(folder):
        return [problem("LEDGER_FOLDER_INVALID", "the ledger folder %s is not a folder, or is a link" %
                        _shown_path(folder))]
    return []


def read_ledger(folder):
    """(revisions in order, problems): every revision of the ledger in `folder`, each read strictly and checked:
    its lines in their canonical form, its header, its entries' forms, the sequence r1, r2 ... with each header
    naming the revision before it by digest, each revision holding every entry of the one before it byte for byte
    and adding at least one, the references between entries, and the dispositions each header records against
    the derivation (derive_dispositions)."""
    problems = _ledger_folder_problems(folder)
    if problems:
        return [], problems
    try:
        with os.scandir(folder) as it:
            names = sorted((e.name, e.is_dir(follow_symlinks=False) or is_link(e.path)) for e in it)
    except OS_FAULTS as exc:
        return [], [problem("LEDGER_FOLDER_INVALID", "the ledger folder cannot be listed (%s)" % _first_line(exc))]
    found, ledger_ids = {}, set()
    for name, not_file in names:
        m = LEDGER_FILE_RX.match(name)
        if not_file or not m:
            problems.append(problem("LEDGER_FOLDER_INVALID", "%s stands in the ledger folder and is not a revision "
                                    "of the ledger%s" % (name, "; it is not entered" if not_file else "")))
            continue
        ledger_ids.add(m.group(1))
        found[int(m.group(2))] = name
    if len(ledger_ids) > 1:
        problems.append(problem("LEDGER_FOLDER_INVALID", "the folder holds revisions of %d ledgers: %s" % (
            len(ledger_ids), sorted(ledger_ids))))
    if problems:
        return [], problems
    if not found:
        return [], [problem("LEDGER_REVISION_SEQUENCE", "the ledger folder holds no revision")]
    numbers = sorted(found)
    if numbers != list(range(1, len(numbers) + 1)):
        return [], [problem("LEDGER_REVISION_SEQUENCE", "the revisions are %s, not r1 to r%d without a gap" % (
            ["r%d" % n for n in numbers], len(numbers)))]
    revisions = []
    for n in numbers:
        name = found[n]
        try:
            with open(os.path.join(folder, name), "rb") as fh:
                raw = fh.read()
        except OS_FAULTS as exc:
            problems.append(problem("LEDGER_REVISION_INVALID", "%s cannot be read (%s)" % (name, _first_line(exc))))
            break
        trouble, header, entries, lines = _parse_revision(name, raw)
        if trouble:
            problems += trouble
            break
        revisions.append(LedgerRevision(n, name, raw, header, entries, lines))
    if problems:
        return revisions, problems
    ledger_id = LEDGER_FILE_RX.match(revisions[0].name).group(1)
    decider = None
    grammar = revisions[0].header["grammar_version"]
    for k, rev in enumerate(revisions):
        h = rev.header
        if h["grammar_version"] != grammar:
            problems.append(problem("LEDGER_REVISION_INVALID", "%s: its grammar is %s, and the ledger's first revision's "
                                    "is %s; the revisions of one ledger are of one grammar" % (
                                        rev.name, h["grammar_version"], grammar)))
        if h["ledger_id"] != ledger_id or h["revision"] != rev.n:
            problems.append(problem("LEDGER_REVISION_SEQUENCE", "%s: its header names ledger %r, revision %r" % (
                rev.name, h["ledger_id"], h["revision"])))
        want_prev = None if k == 0 else {"file": revisions[k - 1].name, "sha256": sha256_bytes(revisions[k - 1].raw)}
        if h["previous"] != want_prev:
            problems.append(problem("LEDGER_REVISION_SEQUENCE", "%s: its header does not name %s by its digest" % (
                rev.name, "no revision before it" if k == 0 else revisions[k - 1].name)))
        if k and (rev.lines[:len(revisions[k - 1].lines)] != revisions[k - 1].lines
                  or len(rev.lines) <= len(revisions[k - 1].lines)):
            problems.append(problem("LEDGER_NOT_EXTENDED", "%s does not hold every entry of %s, byte for byte and in "
                                    "order, before at least one entry of its own" % (rev.name, revisions[k - 1].name)))
        if h["entries"] != len(rev.entries):
            problems.append(problem("LEDGER_REVISION_INVALID", "%s: its header counts %r entries, and it holds %d" % (
                rev.name, h["entries"], len(rev.entries))))
        if not rev.entries or rev.entries[0]["entry_kind"] != "ledger_started" \
                or rev.entries[0]["ledger_id"] != ledger_id \
                or any(e["entry_kind"] == "ledger_started" for e in rev.entries[1:]):
            problems.append(problem("LEDGER_REVISION_INVALID", "%s: its first entry, and only its first, starts the "
                                    "ledger %s" % (rev.name, ledger_id)))
            continue
        decider = rev.entries[0]["decider"]
        problems += _reference_problems(rev, decider, h["grammar_version"])
        disp, _setter = derive_dispositions(rev.entries)
        if h["dispositions"] != disp:
            diff = sorted(f for f in set(disp) | set(h["dispositions"]) if disp.get(f) != h["dispositions"].get(f))
            problems.append(problem("LEDGER_STATE_MISMATCH", "%s: the dispositions its header records differ from the "
                                    "derivation's for %s" % (rev.name, diff)))
    return revisions, problems


def _parse_revision(name, raw):
    """(problems, header, entries, entry lines) for one revision file, read strictly and in its canonical form."""
    def bad(msg):
        return [problem("LEDGER_REVISION_INVALID", "%s: %s" % (name, msg))], None, [], []
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        return bad("it is not UTF-8")
    if "\r" in text or not text.endswith("\n"):
        return bad("its lines do not each end in one LF")
    lines = text[:-1].split("\n")
    values = []
    for k, line in enumerate(lines):
        try:
            v = strict_json(line.encode("utf-8"))
        except RecordError as exc:
            return bad("line %d %s" % (k + 1, exc))
        if surrogate_places(v, "line"):
            return bad("line %d holds a surrogate code point" % (k + 1))
        if canonical(v) != line:
            return bad("line %d is not in the ledger's one canonical form (JSON with sorted keys on one line)" % (k + 1))
        values.append(v)
    header = values[0]
    if not (isinstance(header, dict) and tuple(sorted(header)) == tuple(sorted(HEADER_FIELDS))
            and header["schema_type"] == LEDGER_SCHEMA and header["grammar_version"] in LEDGER_GRAMMARS
            and isinstance(header["dispositions"], dict)
            and all(v in DISPOSITIONS for v in header["dispositions"].values())):
        return bad("its first line is not the header {%s} of %s %s" % (", ".join(HEADER_FIELDS), LEDGER_SCHEMA,
                                                                       " or ".join(LEDGER_GRAMMARS)))
    entries, msgs = values[1:], []
    for n, e in enumerate(entries):
        for m in _entry_problems(e, n + 1, None, header["grammar_version"]):
            msgs.append(m)
    if msgs:
        return [problem("LEDGER_REVISION_INVALID", "%s: %s" % (name, m)) for m in msgs[:5]], None, [], []
    return [], header, entries, lines[1:]


def _reference_problems(rev, decider, grammar=GRAMMAR_VERSION):
    """The references between one revision's entries: a finding id once, a return once, every id an entry names a
    finding entered before it, and every human answer the decider's. In grammar 0.3.0, also: each recheck's carried
    digest is the digest of the object the ledger's carry writes for its finding (R1)."""
    out, findings, manifests, own = [], {}, set(), 0
    for n, e in enumerate(rev.entries):
        kind = e["entry_kind"]
        if kind == "own_finding":
            own += 1
            if e["finding_id"] != "OWN-%03d" % own:
                out.append(problem("LEDGER_REVISION_INVALID", "%s: entry %s enters the find %s of the writer's own, and "
                                   "the finds of the writer's own are numbered OWN-001 on in the order entered, so "
                                   "this one is OWN-%03d" % (rev.name, e["entry_id"], e["finding_id"], own)))
        if kind == "return_added":
            if e["return_manifest_sha256"] in manifests:
                out.append(problem("LEDGER_RETURN_TWICE", "%s: entry %s adds a return the ledger already holds" % (
                    rev.name, e["entry_id"])))
            manifests.add(e["return_manifest_sha256"])
        elif kind in FINDING_KINDS:
            if e["finding_id"] in findings:
                out.append(problem("LEDGER_DUPLICATE_FINDING", "%s: entry %s enters %s a second time" % (
                    rev.name, e["entry_id"], e["finding_id"])))
            findings[e["finding_id"]] = e
        named = e.get("finding_ids") if kind in ("human_answer", "change_linked", "recommendation") else (
            [e["finding_id"]] if kind == "recheck" else [])
        unknown = [f for f in named if f not in findings]
        if unknown:
            out.append(problem("LEDGER_UNKNOWN_FINDING", "%s: entry %s names %s, which no earlier entry of the ledger "
                               "enters" % (rev.name, e["entry_id"], unknown)))
        elif kind == "recheck" and "carried_sha256" in e and \
                e["carried_sha256"] != carried_digest(carry_object(findings[e["finding_id"]])):
            out.append(problem("LEDGER_RECHECK_NOT_CARRIED", "%s: entry %s rechecks %s, and the object its kit carried "
                               "(SHA-256 %s) is not the one the ledger's carry writes for it" % (
                                   rev.name, e["entry_id"], e["finding_id"], e["carried_sha256"][:12])))
        for m in _entry_problems(e, n + 1, decider, grammar):
            if isinstance(m, tuple):
                out.append(problem(*m))
    return out


def check_ledger(folder):
    """The path mode for one ledger folder: (problems, summary)."""
    revisions, problems = read_ledger(folder)
    summary = {}
    if revisions and not problems:
        last = revisions[-1]
        disp = last.header["dispositions"]
        summary = {"ledger_id": last.header["ledger_id"], "revisions": len(revisions), "entries": len(last.entries),
                   "findings": len(disp), "by_disposition": {d: sum(1 for v in disp.values() if v == d)
                                                             for d in DISPOSITIONS},
                   "dispositions": dict(sorted(disp.items()))}
    return problems, summary


def _write_next(folder, revisions, new_entries):
    """Write the next revision: every entry of the last, byte for byte, and the new ones, with the header's
    dispositions from the derivation. Created, never overwritten; the ledger is checked again afterwards."""
    last = revisions[-1] if revisions else None
    entries = (list(last.entries) if last else []) + []
    start = len(entries)
    for k, e in enumerate(new_entries):
        e["entry_id"] = "L%04d" % (start + k + 1)
        entries.append(e)
    ledger_id = (last.header["ledger_id"] if last else new_entries[0]["ledger_id"])
    n = (last.n + 1) if last else 1
    disp, _setter = derive_dispositions(entries)
    header = {"schema_type": LEDGER_SCHEMA, "grammar_version": GRAMMAR_VERSION, "ledger_id": ledger_id,
              "revision": n, "previous": None if last is None else {"file": last.name, "sha256": sha256_bytes(last.raw)},
              "entries": len(entries), "dispositions": disp}
    lines = [canonical(header)] + (list(last.lines) if last else []) + [canonical(e) for e in entries[start:]]
    name = revision_name(ledger_id, n)
    try:
        with open(os.path.join(folder, name), "xb") as fh:
            fh.write(("\n".join(lines) + "\n").encode("utf-8"))
    except OS_FAULTS as exc:
        return None, [problem("LEDGER_FOLDER_INVALID", "the revision %s cannot be written (%s); nothing was removed"
                              % (name, _first_line(exc)))]
    _revs, problems = read_ledger(folder)
    return name, problems


def _entry(kind, made_by, made_on, recorded_by, recorded_on, **fields):
    e = {"entry_id": None, "entry_kind": kind, "made_by": made_by, "made_on": made_on, "recorded_by": recorded_by,
         "recorded_on": recorded_on}
    e.update(fields)
    return e


def _command_values(problems, **values):
    """LEDGER_VALUE_INVALID for a command's values: dates (`*_on`), texts and finding id lists."""
    for name, v in values.items():
        if name.endswith("_on"):
            if not _when_ok(v):
                problems.append(problem("LEDGER_VALUE_INVALID", "--%s %r does not begin with a date YYYY-MM-DD" % (
                    name.replace("_", "-"), v)))
        elif name == "finding_ids":
            if not (isinstance(v, list) and v and all(_text(x) for x in v) and len(set(v)) == len(v)):
                problems.append(problem("LEDGER_VALUE_INVALID", "--findings names no finding, or one twice"))
        elif not _text(v):
            problems.append(problem("LEDGER_VALUE_INVALID", "--%s is empty" % name.replace("_", "-")))
        elif has_surrogate_text(v):
            problems.append(problem("LEDGER_VALUE_INVALID", "--%s holds a surrogate code point" % name.replace("_", "-")))


def ledger_start(folder, ledger_id, subject, decider, recorded_by, recorded_on):
    problems = _ledger_folder_problems(folder, must_exist=False)
    _command_values(problems, subject=subject, decider=decider, recorded_by=recorded_by, recorded_on=recorded_on)
    if not (isinstance(ledger_id, str) and LEDGER_ID_RX.match(ledger_id)):
        problems.append(problem("LEDGER_VALUE_INVALID", "the ledger id %r is not trl-<slug>" % ledger_id))
    if problems:
        return problems, {}
    try:
        os.makedirs(folder)
    except OS_FAULTS as exc:
        return [problem("LEDGER_FOLDER_INVALID", "the ledger folder cannot be made (%s)" % _first_line(exc))], {}
    e = _entry("ledger_started", {"role": "orchestrating_session", "name": recorded_by}, recorded_on, recorded_by,
               recorded_on, ledger_id=ledger_id, subject=subject, decider=decider)
    name, problems = _write_next(folder, [], [e])
    return problems, {"wrote": name}


def _open_ledger(folder):
    revisions, problems = read_ledger(folder)
    if problems:
        return None, problems
    return revisions, []


def _open_for_writing(folder):
    """The ledger's revisions, for a command that writes the next one: refused (LEDGER_GRAMMAR_OLD) when the ledger
    was begun at grammar 0.2.0, which the check still reads and no command of 0.3.0 extends (mission
    CURR-TECHNICAL-REVIEW-V03-001)."""
    revisions, problems = _open_ledger(folder)
    if problems:
        return None, problems
    grammar = revisions[-1].header["grammar_version"]
    if grammar != GRAMMAR_VERSION:
        return None, [problem("LEDGER_GRAMMAR_OLD", "the ledger %s was begun at grammar %s; the check reads it as %s "
                              "did, and no command of %s writes a revision of it: a new ledger starts in a new "
                              "folder" % (revisions[-1].header["ledger_id"], grammar, grammar, GRAMMAR_VERSION))]
    return revisions, []


def _known_findings(revisions):
    return {e["finding_id"]: e for e in revisions[-1].entries if e["entry_kind"] in FINDING_KINDS}


def _checked_return(out, withheld):
    """(the parsed return files, the kit's forms, the kit pins digest, the return manifest digest, covered, problems)
    for a return that check-return passes against its kit; otherwise LEDGER_RETURN_NOT_CLEAN naming its codes."""
    covered = {}
    probs, _summary = check_return(out, withheld, covered)
    if probs:
        return None, [problem("LEDGER_RETURN_NOT_CLEAN", "the return does not pass check-return against its kit: %s"
                              % ", ".join(codes_of(probs)))]
    kit = os.path.join(out, "kit")
    ret = os.path.join(out, "return")
    with open(os.path.join(kit, "PINS.sha256"), "rb") as fh:
        pins = fh.read()
    with open(os.path.join(ret, "manifest.json"), "rb") as fh:
        manifest = fh.read()
    with open(os.path.join(kit, "forms.json"), "rb") as fh:
        forms = strict_json(fh.read())
    with open(os.path.join(kit, "KIT.yml"), "rb") as fh:
        kit_manifest = strict_yaml(fh.read())
    parsed = {}
    for f in forms["files"]:
        path = os.path.join(ret, f["name"])
        if f["name"].endswith(".json") and os.path.isfile(path):
            with open(path, "rb") as fh:
                parsed[f["name"]] = strict_json(fh.read())
    return {"parsed": parsed, "forms": forms, "kit": kit_manifest, "pins_sha256": sha256_bytes(pins),
            "manifest_sha256": sha256_bytes(manifest), "covered": covered}, []


def ledger_add_return(folder, out, withheld, returned_on, recorded_by, recorded_on):
    """Add the findings of a return that check-return passes against its kit: one `return_added` entry and one
    `finding` entry for each finding, each citing the kit's pins digest and the return's manifest digest."""
    problems = []
    _command_values(problems, returned_on=returned_on, recorded_by=recorded_by, recorded_on=recorded_on)
    if problems:
        return problems, {}
    revisions, problems = _open_for_writing(folder)
    if problems:
        return problems, {}
    got, problems = _checked_return(out, withheld)
    if problems:
        return problems, {}
    last = revisions[-1].entries
    if any(e["entry_kind"] == "return_added" and e["return_manifest_sha256"] == got["manifest_sha256"] for e in last):
        return [problem("LEDGER_RETURN_TWICE", "the ledger already holds this return (manifest %s)" %
                        got["manifest_sha256"][:12])], {}
    known = _known_findings(revisions)
    rows = got["parsed"].get("findings.json") or []
    twice = sorted(r["finding_id"] for r in rows if r["finding_id"] in known)
    if twice:
        return [problem("LEDGER_DUPLICATE_FINDING", "the ledger already holds %s, from another return" % twice)], {}
    review_id = got["forms"]["review_id"]
    who = {"role": "reviewer", "name": review_id}
    new = [_entry("return_added", who, returned_on, recorded_by, recorded_on, review_id=review_id,
                  review_revision=got["kit"]["review"]["revision"], brief_id=got["forms"]["brief_id"],
                  kit_pins_sha256=got["pins_sha256"], return_manifest_sha256=got["manifest_sha256"],
                  pins_compared_with_build_report=bool(got["covered"].get("pins_compared_with_build_report")),
                  finding_ids=[r["finding_id"] for r in rows])]
    for r in rows:
        new.append(_entry("finding", who, returned_on, recorded_by, recorded_on, finding_id=r["finding_id"],
                          review_id=review_id, kit_pins_sha256=got["pins_sha256"],
                          return_manifest_sha256=got["manifest_sha256"], decision_authority=DECISION_AUTHORITY,
                          returned=r, returned_key_order=list(r), found_in=found_in_from_kit(r, got["kit"])))
    name, problems = _write_next(folder, revisions, new)
    return problems, {"wrote": name, "findings_added": [r["finding_id"] for r in rows]}


def found_in_from_kit(finding, kit_manifest):
    """R5: the set a returned finding's file and quote stand in, taken from the KIT.yml of the kit its return was
    checked against and never typed by hand: the kit's later set for a finding whose files are under `after/` (and
    for one about something absent, which was found in a review of the later set), its earlier set for one whose
    files are under `before/`, and null for one whose file stands in neither set (such as `REQUESTS.md`)."""
    place = finding.get("place", "line")
    files = _carried_files(finding, place) or []
    tops = {f.split("/", 1)[0] + "/" if "/" in f else None for f in files}
    side = "later" if place == "absent" or tops == {"after/"} else "earlier" if tops == {"before/"} else None
    if side is None:
        return None
    s = kit_manifest["sets"][side]
    return {"form": s["form"], "bundle_id": s["bundle_id"], "sha256": s["sha256"], "files": s["files"],
            "file_prefix": "after/" if side == "later" else "before/"}


def _record_ref(path, place, problems):
    try:
        with open(path, "rb") as fh:
            raw = fh.read()
        text = raw.decode("utf-8")
    except (OSError, ValueError) as exc:
        problems.append(problem("LEDGER_RECORD_FILE", "the record %s cannot be read as UTF-8 text (%s)" % (
            _shown_path(path), _first_line(exc))))
        return None, None
    return {"path": str(path), "sha256": sha256_bytes(raw), "place": place}, text


def ledger_human_answer(folder, finding_ids, words, said_by, said_on, record, place, answered, answered_record,
                        answered_place, disposition, reading, recorded_by, recorded_on):
    """Record a decision of the human: his words verbatim (they must stand in the record named, whitespace runs
    taken as one), who said them and when, the record and the place there, the message they answered (a quote that
    must stand in its record), and the disposition the words decide. The orchestrating session's reading, where
    there is one, is its own field and is never the decision."""
    problems = []
    _command_values(problems, finding_ids=finding_ids, words=words, said_by=said_by, said_on=said_on, place=place,
                    answered=answered, answered_place=answered_place, recorded_by=recorded_by, recorded_on=recorded_on)
    if disposition not in ANSWER_DISPOSITIONS:
        problems.append(problem("LEDGER_VALUE_INVALID", "--disposition %r is not one a human answer decides (%s); "
                                "`resolved` comes only from a later review's recheck" % (disposition,
                                                                                         ", ".join(ANSWER_DISPOSITIONS))))
    if reading is not None and not _text(reading):
        problems.append(problem("LEDGER_VALUE_INVALID", "--reading is empty"))
    if problems:
        return problems, {}
    revisions, problems = _open_for_writing(folder)
    if problems:
        return problems, {}
    decider = revisions[-1].entries[0]["decider"]
    if said_by != decider:
        return [problem("LEDGER_DECIDER", "the words are %s's; this ledger's decider is %s, whose recorded words alone "
                        "decide" % (said_by, decider))], {}
    unknown = sorted(set(finding_ids) - set(_known_findings(revisions)))
    if unknown:
        return [problem("LEDGER_UNKNOWN_FINDING", "the ledger holds no finding %s" % unknown)], {}
    rec, rec_text = _record_ref(record, place, problems)
    ans, ans_text = _record_ref(answered_record or record, answered_place, problems)
    if problems:
        return problems, {}
    if norm_ws(words) not in norm_ws(rec_text):
        problems.append(problem("LEDGER_WORDS_NOT_IN_RECORD", "the words %r do not stand verbatim in %s" % (
            words[:80], _shown_path(record))))
    if norm_ws(answered) not in norm_ws(ans_text):
        problems.append(problem("LEDGER_WORDS_NOT_IN_RECORD", "the message answered, %r, does not stand verbatim in "
                                "%s" % (answered[:80], _shown_path(answered_record or record))))
    if problems:
        return problems, {}
    e = _entry("human_answer", {"role": "human", "name": said_by}, said_on, recorded_by, recorded_on,
               finding_ids=list(finding_ids), words=words, said_by=said_by, said_on=said_on, record=rec,
               answered={"quote": answered, "record": ans}, disposition=disposition, reading=reading)
    name, problems = _write_next(folder, revisions, [e])
    return problems, {"wrote": name}


def ledger_link_change(folder, finding_ids, change_paths, changed_on, recorded_by, recorded_on):
    """Link a change: the change set or bundle record that carries it, each by path and digest."""
    problems = []
    _command_values(problems, finding_ids=finding_ids, changed_on=changed_on, recorded_by=recorded_by,
                    recorded_on=recorded_on)
    if not change_paths:
        problems.append(problem("LEDGER_VALUE_INVALID", "--change names no record"))
    if problems:
        return problems, {}
    revisions, problems = _open_for_writing(folder)
    if problems:
        return problems, {}
    unknown = sorted(set(finding_ids) - set(_known_findings(revisions)))
    if unknown:
        return [problem("LEDGER_UNKNOWN_FINDING", "the ledger holds no finding %s" % unknown)], {}
    refs = []
    for p in change_paths:
        try:
            with open(p, "rb") as fh:
                refs.append({"path": str(p), "sha256": sha256_bytes(fh.read())})
        except OS_FAULTS as exc:
            problems.append(problem("LEDGER_RECORD_FILE", "the change record %s cannot be read (%s)" % (
                _shown_path(p), _first_line(exc))))
    if problems:
        return problems, {}
    e = _entry("change_linked", {"role": "orchestrating_session", "name": recorded_by}, changed_on, recorded_by,
               recorded_on, finding_ids=list(finding_ids), change_refs=refs)
    name, problems = _write_next(folder, revisions, [e])
    return problems, {"wrote": name}


def ledger_recheck(folder, out, withheld, returned_on, recorded_by, recorded_on):
    """Record a later review's recheck from that review's corrections.json, in a return that check-return passes:
    one `recheck` entry per carried finding. R1 (mission CURR-TECHNICAL-REVIEW-V03-001): only when the review's kit
    carried each finding exactly as the ledger holds it (recheck_match); otherwise nothing is written."""
    problems = []
    _command_values(problems, returned_on=returned_on, recorded_by=recorded_by, recorded_on=recorded_on)
    if problems:
        return problems, {}
    revisions, problems = _open_for_writing(folder)
    if problems:
        return problems, {}
    got, problems = _checked_return(out, withheld)
    if problems:
        return problems, {}
    rows = got["parsed"].get("corrections.json")
    if rows is None:
        return [problem("LEDGER_NO_CORRECTIONS", "the return holds no corrections.json: its kit carried no finding, "
                        "so it rechecks nothing")], {}
    known = _known_findings(revisions)
    unknown = sorted(r["finding_id"] for r in rows if r["finding_id"] not in known)
    if unknown:
        return [problem("LEDGER_UNKNOWN_FINDING", "the return rechecks %s, which the ledger does not hold" % unknown)], {}
    digests, problems = recheck_match(out, got["kit"], [r["finding_id"] for r in rows], known)
    if problems:
        return problems, {}
    review_id = got["forms"]["review_id"]
    who = {"role": "reviewer", "name": review_id}
    new = [_entry("recheck", who, returned_on, recorded_by, recorded_on, finding_id=r["finding_id"], review_id=review_id,
                  kit_pins_sha256=got["pins_sha256"], return_manifest_sha256=got["manifest_sha256"],
                  judgment=r["judgment"], new_problem=r["new_problem"], other_places=list(r["other_places"]),
                  evidence=r["evidence"], finding_ids=list(r["finding_ids"]), carried_sha256=digests[r["finding_id"]])
           for r in rows]
    name, problems = _write_next(folder, revisions, new)
    return problems, {"wrote": name, "rechecked": [r["finding_id"] for r in rows]}


def recheck_match(out, kit_manifest, finding_ids, known):
    """R1: ({finding id: digest of the object the kit carried}, problems). A recheck is taken for a finding only when
    the review's kit (its pinned earlier-findings.json, which check-return has proved unchanged) carried, for that
    id, exactly the object the ledger's carry writes for the finding: the same keys in the same order with the same
    values, its set (`found_in`) among them; and when the kit checked it against that set (its KIT.yml lists it
    under the finding set of that form and digest, and lists a finding that names no set under none). Otherwise
    LEDGER_RECHECK_NOT_CARRIED, for every such finding, and nothing is written."""
    try:
        with open(os.path.join(out, "kit", "earlier-findings.json"), "rb") as fh:
            carried = strict_json(fh.read())
        carried = {r["finding_id"]: r for r in carried}
    except (OSError, ValueError, KeyError, TypeError) as exc:
        return {}, [problem("LEDGER_RECHECK_NOT_CARRIED", "the review's kit carried no finding that can be read (%s)"
                            % _first_line(exc))]
    in_set = {fid: (s["form"], s["sha256"]) for s in kit_manifest.get("finding_sets") or [] for fid in s["findings"]}
    digests, problems = {}, []
    for fid in finding_ids:
        want = carry_object(known[fid])
        got = carried.get(fid)
        if got is None:
            problems.append(problem("LEDGER_RECHECK_NOT_CARRIED", "the review's kit did not carry %s, so its recheck "
                                    "is not taken" % fid))
            continue
        if carried_digest(got) != carried_digest(want):
            problems.append(problem("LEDGER_RECHECK_NOT_CARRIED", "the review's kit carried %s in another form than "
                                    "the ledger holds it (%s), so its recheck is not taken" % (
                                        fid, _object_difference(got, want))))
            continue
        fi = want.get("found_in")
        if in_set.get(fid) != ((fi["form"], fi["sha256"]) if fi else None):
            problems.append(problem("LEDGER_RECHECK_NOT_CARRIED", "the review's kit carried %s as the ledger holds it, "
                                    "and did not check it against the set it was found in, so its recheck is not "
                                    "taken" % fid))
            continue
        digests[fid] = carried_digest(got)
    return digests, problems


def _object_difference(got, want):
    if list(got) != list(want) and sorted(got) == sorted(want):
        return "its keys in another order"
    keys = [k for k in sorted(set(got) | set(want)) if got.get(k, KeyError) != want.get(k, KeyError)]
    return "it differs in %s" % ", ".join(keys[:6])


def ledger_recommend(folder, finding_ids, recommendation, made_on, recorded_by, recorded_on):
    """Record a recommendation of the orchestrating session for the decision list. A recommendation is never a
    decision: the derivation passes over it."""
    problems = []
    _command_values(problems, finding_ids=finding_ids, recommendation=recommendation, made_on=made_on,
                    recorded_by=recorded_by, recorded_on=recorded_on)
    if problems:
        return problems, {}
    revisions, problems = _open_for_writing(folder)
    if problems:
        return problems, {}
    unknown = sorted(set(finding_ids) - set(_known_findings(revisions)))
    if unknown:
        return [problem("LEDGER_UNKNOWN_FINDING", "the ledger holds no finding %s" % unknown)], {}
    e = _entry("recommendation", {"role": "orchestrating_session", "name": recorded_by}, made_on, recorded_by,
               recorded_on, finding_ids=list(finding_ids), recommendation=recommendation)
    name, problems = _write_next(folder, revisions, [e])
    return problems, {"wrote": name}


def ledger_own_find(folder, find_path, role, found_by, found_on, label, record, place, set_spec, set_sha256,
                    recorded_by, recorded_on):
    """R6 (mission CURR-TECHNICAL-REVIEW-V03-001): enter a finding made by the change set's writer or by the
    orchestrating session, not by a reviewer, marked as such. `find_path` is a JSON file of one object with the fields
    of OWN_FOUND_KEYS but finding_id, in the forms of a return's finding; the command gives the id, OWN-001 on. The
    find's place is checked against the set named (`set_spec`, whose record must have the digest `set_sha256`): its
    file is a text file of that set, given as a path of it, and its quote stands on its line there. Its what_is_wrong
    stands verbatim in `record`, whitespace runs taken as one, as a decision's words must. It is then a finding like
    any other: decided, changed, rechecked and closed by the same rule, and carried."""
    problems = []
    _command_values(problems, found_by=found_by, found_on=found_on, place=place, recorded_by=recorded_by,
                    recorded_on=recorded_on)
    if role not in OWN_ROLES:
        problems.append(problem("LEDGER_VALUE_INVALID", "--role %r is not one of %s: a reviewer's finding comes from a "
                                "checked return, and the human decides" % (role, ", ".join(OWN_ROLES))))
    if label is not None and (not _text(label) or has_surrogate_text(label)):
        problems.append(problem("LEDGER_VALUE_INVALID", "--label is empty"))
    if not (isinstance(set_sha256, str) and SHA_RX.match(set_sha256)):
        problems.append(problem("LEDGER_VALUE_INVALID", "--set-sha256 is not a 64-hex SHA-256"))
    if problems:
        return problems, {}
    revisions, problems = _open_for_writing(folder)
    if problems:
        return problems, {}
    try:
        with open(find_path, "rb") as fh:
            find = strict_json(fh.read())
    except (OSError, ValueError) as exc:            # RecordError is a ValueError
        return [problem("LEDGER_VALUE_INVALID", "the find file %s cannot be read as strict UTF-8 JSON (%s)" % (
            _shown_path(find_path), _first_line(exc)))], {}
    want = [k for k in OWN_FOUND_KEYS if k != "finding_id"]
    if not isinstance(find, dict) or sorted(find) != sorted(want):
        return [problem("LEDGER_VALUE_INVALID", "the find file holds not one object with exactly the fields %s" %
                        ", ".join(want))], {}
    bad = own_find_problem(find)
    if bad:
        return [problem("LEDGER_VALUE_INVALID", "the find %s" % bad)], {}
    bad = own_place_problem(find)
    if bad:
        return [problem("LEDGER_FIND_PLACE", "the find: %s" % bad)], {}
    try:
        fs = read_set(set_spec, "the find's set")
    except Refusal as r:
        return [problem("LEDGER_FIND_PLACE", "the set the find names cannot be read as a set (%s: %s)" % (
            r.problems[0][0], r.problems[0][1]))], {}
    if fs.record_sha256 != set_sha256:
        return [problem("LEDGER_FIND_PLACE", "the set the find names does not match the digest given (its record's is "
                        "%s)" % fs.record_sha256[:12])], {}
    files = [] if find["file"] is None else [find["file"]] if isinstance(find["file"], str) else list(find["file"])
    missing = [x for x in files if fs.files.get(x) is None or not is_text(fs.files[x])]
    if missing:
        return [problem("LEDGER_FIND_PLACE", "the find's file %r is not a text file of the set it names" %
                        missing[0])], {}
    if find["place"] == "line":
        lines = fs.files[find["file"]].decode("utf-8").split("\n")
        if not (find["line"] <= len(lines) and find["quote"] in lines[find["line"] - 1]):
            return [problem("LEDGER_FIND_PLACE", "the find's quote is not on line %d of %s in the set it names" % (
                find["line"], find["file"]))], {}
    rec, rec_text = _record_ref(record, place, problems)
    if problems:
        return problems, {}
    if norm_ws(find["what_is_wrong"]) not in norm_ws(rec_text):
        return [problem("LEDGER_WORDS_NOT_IN_RECORD", "the find's what_is_wrong does not stand verbatim in %s" %
                        _shown_path(record))], {}
    fid = "OWN-%03d" % (1 + sum(1 for e in revisions[-1].entries if e["entry_kind"] == "own_finding"))
    found = {"finding_id": fid}
    found.update((k, find[k]) for k in want)
    e = _entry("own_finding", {"role": role, "name": found_by}, found_on, recorded_by, recorded_on, finding_id=fid,
               label=label, decision_authority=DECISION_AUTHORITY, found=found,
               found_in={"form": fs.form, "bundle_id": fs.identity, "sha256": fs.record_sha256,
                         "files": len(fs.files), "file_prefix": ""}, record=rec)
    name, problems = _write_next(folder, revisions, [e])
    return problems, {"wrote": name, "finding_id": fid}


# ---- the per-finding view, the decision list and the earlier findings for a next brief --------------------------
def finding_views(entries):
    """{finding id: view} in Polish's words: disposition, disposition_reason, human_answers, change_refs,
    recheck_history, and the recommendations made since the disposition was last set."""
    disp, setter = derive_dispositions(entries)
    by_id = {e["entry_id"]: e for e in entries}
    pos = {e["entry_id"]: n for n, e in enumerate(entries)}
    views = {}
    for e in entries:
        if e["entry_kind"] in FINDING_KINDS:
            views[e["finding_id"]] = {"finding": e, "human_answers": [], "change_refs": [], "recheck_history": [],
                                      "recommendations": []}
    for e in entries:
        kind = e["entry_kind"]
        ids = e.get("finding_ids") if kind != "recheck" else [e["finding_id"]]
        for f in ids or []:
            v = views.get(f)
            if v is None or kind in ("return_added",):
                continue
            key = {"human_answer": "human_answers", "change_linked": "change_refs", "recheck": "recheck_history",
                   "recommendation": "recommendations"}.get(kind)
            if key:
                v[key].append(e)
    for f, v in views.items():
        v["disposition"] = disp[f]
        set_by = by_id[setter[f]]
        v["disposition_reason"] = _disposition_reason(set_by, disp[f])
        v["recommendations"] = [r for r in v["recommendations"] if pos[r["entry_id"]] > pos[set_by["entry_id"]]]
    return views


def _disposition_reason(e, disposition):
    kind = e["entry_kind"]
    if kind == "finding":
        return "entered from the return of %s (%s); no decision is recorded" % (e["review_id"], e["entry_id"])
    if kind == "own_finding":
        return "entered as a find of %s, %s (%s); no decision is recorded" % (
            OWN_ROLE_WORDS[e["made_by"]["role"]], e["made_by"]["name"], e["entry_id"])
    if kind == "human_answer":
        return "%s's recorded words of %s, \"%s\" (%s, %s; %s)" % (e["said_by"], e["said_on"], e["words"],
                                                                   e["record"]["path"], e["record"]["place"], e["entry_id"])
    if kind == "change_linked":
        return "the change the decider chose is linked (%s; %s)" % (", ".join(r["path"] for r in e["change_refs"]),
                                                                    e["entry_id"])
    return "the recheck of %s judged it %s%s (%s)" % (e["review_id"], e["judgment"],
                                                     ", with a new problem" if e["new_problem"] else "", e["entry_id"])


def _place_words(r):
    place = r.get("place", "line")
    if place == "line" or place is None:
        return "`%s`, line %s" % (r.get("file"), r.get("line"))
    if place == "page":
        return "`%s`, the whole page" % r.get("file")
    if place == "pages":
        return "%s, several pages" % _and_list(_ticked(r.get("file") or []))
    return "nothing in the course: the finding is about something the course does not have"


QUESTION_OPEN = ("What is to be done about this finding: change the course, or leave it as it is (no change)?")
QUESTION_REOPENED = ("The recheck of %s judged it %s%s. What is to be done now: change the course again, or leave it "
                     "as it is (no change)?")
QUESTION_CHANGED = ("The change is made and no later review has rechecked it. Is it to be rechecked by a later "
                    "review, or closed without a recheck?")


def render_decisions(revision):
    """The decision list (RS5), made from the ledger: numbered, one item per finding that waits on the decider (no
    decision recorded, or changed and not yet rechecked or closed on the decider's words), each with the place and
    the quote, what is wrong, the reviewer's proposal, what has been done, the question, and the recommendation when
    one is recorded. It ends with the count of findings in each disposition. Nothing else is on it."""
    entries = revision.entries
    decider = entries[0]["decider"]
    views = finding_views(entries)
    waiting = [f for f in views if views[f]["disposition"] in WAITING_ON_HUMAN]
    out = ["# Decisions waiting on %s: ledger %s, revision %d" % (decider, revision.header["ledger_id"], revision.n), "",
           "One item for each finding that waits on a decision of %s's: no decision is recorded for it, or it was "
           "changed and no later review has rechecked it and the decider's recorded words have not closed it. A "
           "recommendation is never a decision." % decider, ""]
    for n, f in enumerate(waiting):
        v = views[f]
        e = v["finding"]
        if e["entry_kind"] == "own_finding":
            # R6: marked as a find of the writer's or of the orchestrating session's, never a reviewer's
            r, who = e["found"], OWN_ROLE_WORDS[e["made_by"]["role"]]
            fi = e["found_in"]
            out += ["## %d. %s%s (a find of %s, not a reviewer's; %s)" % (
                        n + 1, f, ", %s" % e["label"] if e["label"] else "", who, v["disposition"]), "",
                    "- **Found by:** %s, %s, on %s; recorded in %s (%s)." % (
                        who, e["made_by"]["name"], e["made_on"], e["record"]["path"], e["record"]["place"]),
                    "- **Where:** %s, in the set it was found in (%s, SHA-256 %s)." % (
                        _place_words(r), "the bundle record `%s`" % fi["bundle_id"] if fi["form"] == "bundle_record"
                        else "a digest list", fi["sha256"][:12])]
            proposal = "- **The proposal (of %s, not a reviewer's):** %s" % (who, r["proposed_action"].strip())
        else:
            r = e["returned"]
            out += ["## %d. %s (%s, %s)" % (n + 1, f, e["review_id"], v["disposition"]), "",
                    "- **Where:** %s." % _place_words(r)]
            proposal = "- **The reviewer's proposal:** %s" % r["proposed_action"].strip()
        if r.get("quote"):
            out.append("- **The quote:** \"%s\"" % r["quote"])
        out += ["- **What is wrong:** %s" % r["what_is_wrong"].strip(), proposal]
        done = []
        for a in v["human_answers"]:
            done.append("%s's words of %s, \"%s\" (%s, %s), recorded as %s.%s" % (
                a["said_by"], a["said_on"], a["words"], a["record"]["path"], a["record"]["place"], a["disposition"],
                (" A reading by the orchestrating session, not a decision: %s" % a["reading"]) if a["reading"] else ""))
        for c in v["change_refs"]:
            done.append("A change linked on %s: %s." % (c["made_on"], "; ".join(
                "`%s` (SHA-256 %s)" % (x["path"], x["sha256"][:12]) for x in c["change_refs"])))
        for c in v["recheck_history"]:
            done.append("Rechecked by %s: %s%s." % (c["review_id"], c["judgment"],
                                                    ", with a new problem" if c["new_problem"] else ""))
        out.append("- **What has been done:** %s" % (" ".join(done) if done else "nothing yet."))
        if v["disposition"] == "changed":
            question = QUESTION_CHANGED
        elif v["recheck_history"] and v["disposition"] == "open" and \
                v["recheck_history"][-1]["entry_id"] == _last_setter(entries, f):
            c = v["recheck_history"][-1]
            question = QUESTION_REOPENED % (c["review_id"], c["judgment"], ", with a new problem" if c["new_problem"]
                                            else "")
        else:
            question = QUESTION_OPEN
        out.append("- **The question:** %s" % question)
        if v["recommendations"]:
            rec = v["recommendations"][-1]
            out.append("- **Recommendation of the orchestrating session (%s, %s; not a decision):** %s" % (
                rec["made_by"]["name"], rec["made_on"], rec["recommendation"].strip()))
        out.append("")
    counts = {d: sum(1 for v in views.values() if v["disposition"] == d) for d in DISPOSITIONS}
    out += ["## Findings by disposition", "", "| Disposition | Findings |", "|---|---|"]
    out += ["| %s | %d |" % (d, counts[d]) for d in DISPOSITIONS] + ["| all | %d |" % len(views), ""]
    own = [v for v in views.values() if v["finding"]["entry_kind"] == "own_finding"]
    if own:
        # R6: the counts give the finds of the writer's own apart; a ledger with none ends as at 0.2.0
        out += ["Of them, finds of the change's writer or of the orchestrating session, not a reviewer's:", "",
                "| Disposition | Finds of the writer's own |", "|---|---|"]
        out += ["| %s | %d |" % (d, sum(1 for v in own if v["disposition"] == d)) for d in DISPOSITIONS]
        out += ["| all | %d |" % len(own), ""]
    return "\n".join(out)


def _last_setter(entries, finding_id):
    return derive_dispositions(entries)[1].get(finding_id)


def _output_problems(path):
    if os.path.lexists(path):
        return [problem("LEDGER_OUTPUT_EXISTS", "%s exists; the command writes a new file" % _shown_path(path))]
    if is_inside(path, ROOT) or has_state_segment(path):
        return [problem("LEDGER_OUTPUT_EXISTS", "%s sits inside this repository or under a _state folder" %
                        _shown_path(path))]
    return []


def _write_new_file(path, data):
    try:
        with open(path, "xb") as fh:
            fh.write(data)
    except OS_FAULTS as exc:
        return [problem("LEDGER_OUTPUT_EXISTS", "%s cannot be written (%s)" % (_shown_path(path), _first_line(exc)))]
    return []


def ledger_decisions(folder, out_file):
    """Write the decision list of the ledger's last revision to a new file."""
    problems = _output_problems(out_file)
    if problems:
        return problems, {}
    revisions, problems = _open_ledger(folder)
    if problems:
        return problems, {}
    text = render_decisions(revisions[-1])
    problems = _write_new_file(out_file, text.encode("utf-8"))
    views = finding_views(revisions[-1].entries)
    return problems, {"revision": revisions[-1].n, "items": [f for f in views if views[f]["disposition"] in
                                                             WAITING_ON_HUMAN],
                      "sha256": sha256_bytes(text.encode("utf-8"))}


def _as_returned(entry):
    """A finding entry's object with its keys in the order the return wrote them (the ledger's canonical form sorts
    the keys of every line, and keeps that order in returned_key_order)."""
    return {k: entry["returned"][k] for k in entry["returned_key_order"]}


def carry_object(entry):
    """The object the ledger's carry writes for a finding entry, and the one a later review's kit must have carried
    for its recheck to be taken (R1): the finding as it was returned, its keys in the order returned, and, since
    0.3.0, with the set it was found in as its last key, `found_in` (FOUND_IN_KEYS, in that order), when the ledger
    knows it. A finding of a ledger of 0.2.0 is carried as 0.2.0 carried it. A find of the writer's own (R6) is carried
    like any other: its object (OWN_FOUND_KEYS, in that order), then `found_by`, the role of who found it (the change's
    writer or the orchestrating session, never a reviewer), then the set it was found in."""
    if entry["entry_kind"] == "own_finding":
        obj = {k: entry["found"][k] for k in OWN_FOUND_KEYS}
        obj["found_by"] = entry["made_by"]["role"]
    else:
        obj = _as_returned(entry)
    if entry.get("found_in"):
        obj["found_in"] = {k: entry["found_in"][k] for k in FOUND_IN_KEYS}
    return obj


def carried_digest(obj):
    """The SHA-256 of a carried object in one form that keeps its key order: JSON on one line, UTF-8 as it is."""
    return sha256_bytes(json.dumps(obj, ensure_ascii=False, separators=(", ", ": ")).encode("utf-8"))


def ledger_carry(folder, out_file, finding_ids=None):
    """Write, for a next brief, the earlier findings to recheck, in the form a brief's earlier findings file holds (a
    JSON array of findings), each as carry_object writes it. Given none, every finding `changed` and not yet
    rechecked, as at 0.2.0; given finding ids, those, each of which must wait for a recheck (mission
    CURR-TECHNICAL-REVIEW-V03-001: a review may recheck some of the changed findings and not others). The order is the
    ledger's either way."""
    problems = _output_problems(out_file)
    if finding_ids is not None:
        _command_values(problems, finding_ids=finding_ids)
    if problems:
        return problems, {}
    revisions, problems = _open_ledger(folder)
    if problems:
        return problems, {}
    views = finding_views(revisions[-1].entries)
    if finding_ids is not None:
        unknown = sorted(set(finding_ids) - set(views))
        if unknown:
            return [problem("LEDGER_UNKNOWN_FINDING", "the ledger holds no finding %s" % unknown)], {}
        idle = [f for f in finding_ids if views[f]["disposition"] != "changed"]
        if idle:
            return [problem("LEDGER_CARRY_NOT_WAITING", "%s %s not wait for a recheck (%s); the carry takes only a "
                            "finding that is changed and not yet rechecked" % (
                                ", ".join(idle), "does" if len(idle) == 1 else "do",
                                ", ".join("%s is %s" % (f, views[f]["disposition"]) for f in idle)))], {}
    carry = [f for f in views if views[f]["disposition"] == "changed" and (finding_ids is None or f in finding_ids)]
    rows = [carry_object(views[f]["finding"]) for f in carry]
    data = dump_json(rows)
    problems = _write_new_file(out_file, data)
    return problems, {"carry": carry, "sha256": sha256_bytes(data),
                      "from_reviews": {f: views[f]["finding"].get("review_id") or "a find of %s" % OWN_ROLE_WORDS[
                          views[f]["finding"]["made_by"]["role"]] for f in carry},
                      "from_kits": {f: views[f]["finding"].get("kit_pins_sha256") for f in carry},
                      "from_sets": {f: (rows[n].get("found_in") or {}).get("sha256") for n, f in enumerate(carry)}}


def unforeseen(exc):
    """The commands' last line: an exception nobody foresaw, as one problem under TOOL_EXCEPTION."""
    return problem("TOOL_EXCEPTION", "%s: %s" % (exc.__class__.__name__, str(exc)[:2000]))
