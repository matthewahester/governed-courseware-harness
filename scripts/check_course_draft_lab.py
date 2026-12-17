#!/usr/bin/env python3
"""check:course_draft_instructional_lab — structural check of the public instructional-lab family.

WHAT THIS GOVERNS. The Course Draft family `instructional_labs`, proposed in
decisions/authoring/course_draft_instructional_lab_v01_proposal.yml and activated for ordinary Course Draft plans
on 2026-09-26 by Matt Hester's owner record (contract:course_draft_instructional_lab):
public, UNGRADED learning activities, demonstrations, practice, and reproducible student work, owned by
Authoring. Assessment Production keeps graded prompts, rubrics, points, deadlines, submission contracts,
keys, and secure material; nothing here admits them.

WHAT THIS CHECK MEASURES (structure only; it reads files, decides nothing, and writes nothing):
  * the plan's `instructional_labs` block — a CLOSED grammar: one lab per lab-bearing unit, its role
    (`primary`: the lab is the unit's instructional artifact; `companion`: attached to a notes unit), title,
    purpose, syllabus-or-curation basis, workload, setup, demonstration, the download INVENTORY, and any
    visible adjustment with its reason;
  * the bundle's `labs` and `downloads` entries — closed routes (labs/<unit>.qmd,
    downloads/<unit>/<name>), path safety, digest AND size, declared role and purpose, the v0.2 page
    grammar for lab pages, the obligation evidence a lab page declares, and the download allowlist
    (suffix, text-only content, no executable or archive signature, bounded size, well-formed CSV, no
    graded-material names, https-only addresses, the shared private/graded lexicon and the closed
    governance vocabulary);
  * the two authority grammars the kernel's gate reads (an owner ACTIVATION, instantiated on 2026-09-26 as
    Matt Hester's record at decisions/authoring/course_draft_instructional_lab_activation.yml; and a SYNTHETIC
    EVALUATION authority that claims no human decision and admits only exact committed synthetic syllabi), and
    the proposal record itself.

Plan-digest binding, the authority gate, production-scope measurement, reconciliation against the plan's
inventory, staging, and rendering belong to the Course Draft kernel (scripts/_course_draft.py and
scripts/_course_draft_labs.py). Evidence, not certification: a clean result says the records and files
are well formed and admissible; it says nothing about whether a lab teaches well. Exit 0 = clean.
"""
import argparse
import csv
import datetime
import glob
import io
import os
import posixpath
import re
import sys

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import authoring_draft_grant as _adg  # noqa: E402  (file_digest, non_human_author — shared, not rebuilt)
import check_course_draft_bundle as bundle_check  # noqa: E402  (the v0.2 page grammar and its primitives)
import check_course_draft_public_separation as sep_check  # noqa: E402  (the closed governance vocabulary)
from _authoring_runtime import PRIVATE_VALUE_RX, private_value_match  # noqa: E402  (the SINGLE private/graded lexicon)
from _key_free_draft_safety import normalize_visible_text  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHECK_ID = "check:course_draft_instructional_lab"
FIXTURES = os.path.join(ROOT, "examples", "course_draft_lab_fixtures")

FAMILY_ID = "instructional_labs"
PROPOSAL_PATH = "decisions/authoring/course_draft_instructional_lab_v01_proposal.yml"
PROPOSAL_SCHEMA = "authoring_implementation_proposal"
PROPOSAL_ID = "course_draft_instructional_lab_v01"
AUTHORITY_SCHEMA = "course_draft_instructional_lab_authority"
# The ONLY two places the kernel's gate reads an admitting authority from. The owner activation stands in the
# committed repository since 2026-09-26 (Matt Hester's record); the synthetic evaluation authority never does:
# it is copied from its committed fixture source into disposable validation worlds only.
AUTHORITY_PATHS = {
    "ordinary_activation": "decisions/authoring/course_draft_instructional_lab_activation.yml",
    "synthetic_evaluation": "decisions/authoring/course_draft_instructional_lab_synthetic_evaluation.yml",
}
SYNTHETIC_AUTHORITY_SOURCE = "examples/course_draft_lab_fixtures/authority/synthetic_evaluation.yml"
SYNTHETIC_FIXTURE_ROUTE = "examples/course_draft_lab_fixtures/"
SYNTHETIC_MARKER = "# SYNTHETIC SYLLABUS"
SYNTHETIC_COURSE_ID_RX = re.compile(r"^SYN-[0-9]{3,5}$")

SHA_RX = re.compile(r"^[0-9a-f]{64}$")
SLUG_RX = bundle_check.SLUG_RX
DATE_RX = re.compile(r"^\d{4}-\d{2}-\d{2}$")

# --- the plan's lab block -----------------------------------------------------------------------------
LAB_ROLES = ("primary", "companion")
BASIS_KINDS = ("syllabus", "curation")
# Plain-language names for the closed setup vocabulary (the approval summary shows these, never the ids).
SETUP_LABELS = {"none": "nothing to install", "browser": "a web browser", "r": "R", "quarto": "Quarto",
                "latex": "a LaTeX installation", "spreadsheet": "a spreadsheet program"}
DEMONSTRATION_VALUES = ("expected", "not_planned")
DOWNLOAD_ROLES = ("dataset", "starter_code", "template", "reference", "demonstration")
LAB_ENTRY_REQUIRED = ("unit_id", "role", "title", "purpose", "basis", "basis_note", "workload", "setup",
                      "demonstration", "downloads")
LAB_ENTRY_OPTIONAL = ("demonstration_reason", "adjusted", "adjustment_reason")
PLAN_DOWNLOAD_KEYS = ("name", "role", "purpose")
ADJUSTABLE_RANGES = ("prose_words",)
ADJUSTABLE_FLOORS = ("task_steps_floor", "checkpoints_floor")
BLOCK_KEYS = ("labs", "baseline", "capability", "authority", "scope", "qualifications")
BASELINE_KEYS = ("profile", "version", "resolution", "display_title", "record_path", "record_sha256")
LAB_BASELINE_RESOLUTION = "plan_override"   # the lab baseline is always an explicit selection
PROSE_BOUND = 20000
FLOOR_BOUND = 20

# --- the bundle's lab entries -----------------------------------------------------------------------
LAB_PAGE_KEYS = ("unit_id", "dest", "source", "sha256", "bytes", "title", "role", "purpose",
                 "obligation_evidence")
DOWNLOAD_KEYS = ("unit_id", "dest", "source", "sha256", "bytes", "role", "purpose")
OBLIGATIONS_REQUIRED = ("purpose_outcomes", "prerequisites_setup", "required_inputs", "task_sequence",
                        "checkpoints", "interpretation_reflection", "learning_artifact")
OBLIGATIONS_CONDITIONAL = ("worked_demonstration",)
OBLIGATION_LABELS = {"purpose_outcomes": "purpose and outcomes", "prerequisites_setup": "prerequisites and setup",
                     "required_inputs": "required inputs", "worked_demonstration": "worked demonstration",
                     "task_sequence": "task sequence", "checkpoints": "checkpoints",
                     "interpretation_reflection": "interpretation and reflection",
                     "learning_artifact": "learning artifact"}

# --- the download allowlist: small, explicit, text only -----------------------------------------------
DOWNLOAD_SUFFIXES = (".R", ".csv", ".qmd", ".tex", ".bib")
DOWNLOAD_NAME_RX = re.compile(r"^[a-z0-9][a-z0-9_-]{0,63}\.(R|csv|qmd|tex|bib)$")
DOWNLOAD_LINK_RX = re.compile(r"^\.\./(downloads/[a-z0-9][a-z0-9-]{0,63}/[a-z0-9][a-z0-9_-]{0,63}"
                              r"\.(?:R|csv|qmd|tex|bib))(?:#[A-Za-z0-9._-]+)?$")
MAX_DOWNLOAD_BYTES = 1024 * 1024
MAX_DOWNLOADS_TOTAL_BYTES = 16 * 1024 * 1024
MAX_CSV_ROWS = 50000
MAX_CSV_FIELD = 10000
# A name token that says the file is graded material. Such material belongs to Assessment Production.
GRADED_NAME_TOKENS = frozenset({"answer", "answers", "key", "keys", "solution", "solutions", "rubric",
                                "rubrics", "grade", "grades", "graded", "grading", "gradebook", "exam",
                                "exams", "quiz", "quizzes", "midterm", "midterms", "homework",
                                "submission", "submissions"})
# Executable and archive signatures, refused by name before the text rules even run.
BINARY_SIGNATURES = ((b"MZ", "a Windows executable"), (b"\x7fELF", "an ELF executable"),
                     (b"PK\x03\x04", "a zip archive"), (b"PK\x05\x06", "an empty zip archive"),
                     (b"\x1f\x8b", "a gzip archive"), (b"7z\xbc\xaf\x27\x1c", "a 7z archive"),
                     (b"Rar!", "a rar archive"), (b"%PDF", "a PDF document"),
                     (b"\xca\xfe\xba\xbe", "a Mach-O or Java class binary"),
                     (b"\xcf\xfa\xed\xfe", "a Mach-O executable"), (b"\xfe\xed\xfa\xce", "a Mach-O executable"),
                     (b"\xd0\xcf\x11\xe0", "an OLE compound document"))
_CONTROL_RX = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")
_BARE_CR_RX = re.compile(r"\r(?!\n)")
_URL_SCHEME_RX = re.compile(r"(?i)(?<![\w.-])([a-z][a-z0-9+.-]*)://")
_UNSAFE_SCHEME_RX = re.compile(r"(?i)(?<![\w.-])(?:javascript|vbscript|file):|(?<![\w.-])data:[a-z]+/")
_ACTIVE_FIELD_RX = re.compile(r"\{\{<|<!--|</?[A-Za-z][A-Za-z0-9:-]*(?:\s|/?>)")
DISPLAY_MAX = 240
LONG_TEXT_MAX = 400
PURPOSE_MIN = 12


# =====================================================================================================
# small shared measures
# =====================================================================================================
def _text_problems(value, what, *, min_len=1, max_len=DISPLAY_MAX, table_or_link=False, topic_title=False):
    """Every reason one single-line plan/manifest string may not be shown to a human or a student."""
    if not isinstance(value, str):
        return ["%s is not a string" % what]
    text = value.strip()
    problems = []
    if len(text) < min_len:
        problems.append("%s is empty or shorter than %d characters" % (what, min_len))
    if len(text) > max_len:
        problems.append("%s exceeds %d characters" % (what, max_len))
    if "\n" in value or "\r" in value:
        problems.append("%s carries a line break" % what)
    if _ACTIVE_FIELD_RX.search(text):
        problems.append("%s carries active Quarto/HTML syntax %r" % (what, _ACTIVE_FIELD_RX.search(text).group(0)))
    if "](" in text or _URL_SCHEME_RX.search(text):
        problems.append("%s carries a link seam or an address; addresses belong in the plan's structured "
                        "sources" % what)
    if table_or_link and re.search(r"[|\[\]]", text):
        problems.append("%s carries '|', '[' or ']', which change a table row or link label" % what)
    titles = (text,) if topic_title else ()
    leak = private_value_match(text, titles) or private_value_match(normalize_visible_text(text), titles)
    if leak:
        problems.append("%s carries forbidden private/graded content %r" % (what, leak.group(0)))
    for kind, matched in sep_check.scan_text(text):
        problems.append("%s carries %s (%r)" % (what, kind, matched))
    return problems


def _range_problems(value, what, bound):
    if not isinstance(value, (list, tuple)) or len(value) != 2 \
            or any(isinstance(v, bool) or not isinstance(v, int) for v in value):
        return ["%s is not a two-integer [low, high] range" % what]
    lo, hi = value
    if lo < 0 or hi < lo or hi > bound:
        return ["%s [%s, %s] is not ordered, nonnegative, and within %d" % (what, lo, hi, bound)]
    return []


def _floor_problems(value, what):
    if isinstance(value, bool) or not isinstance(value, int) or value < 0 or value > FLOOR_BOUND:
        return ["%s %r is not an integer in 0..%d" % (what, value, FLOOR_BOUND)]
    return []


def _date_ok(value):
    text = str(value or "")
    if not DATE_RX.match(text):
        return False
    try:
        datetime.date(int(text[:4]), int(text[5:7]), int(text[8:10]))
        return True
    except ValueError:
        return False


def graded_name_problem(name, label):
    """One reason a file name reads as graded material, or None."""
    stem = str(name or "").rsplit(".", 1)[0]
    hit = sorted(set(re.split(r"[-_.]+", stem.casefold())) & GRADED_NAME_TOKENS)
    if hit:
        return ("%s names %r, whose name marks it as graded material (%s); graded prompts, keys, rubrics "
                "and submissions belong to Assessment Production, never to the public lab family"
                % (label, name, ", ".join(hit)))
    return None


def plan_families(plan):
    return [str((f or {}).get("family_id") or "") for f in ((plan or {}).get("artifact_families") or [])
            if isinstance(f, dict)]


def unit_families(unit):
    return [str(f) for f in ((unit or {}).get("families") or [])] \
        if isinstance((unit or {}).get("families"), list) else []


# =====================================================================================================
# THE PLAN'S LAB BLOCK
# =====================================================================================================
def validate_lab_plan_block(plan):
    """Everything structurally wrong with a plan's `instructional_labs` block. Empty list = well formed.

    A plan with neither the family nor the block is not this check's business and returns no finding, so
    every notes-only plan is measured exactly as before.
    """
    if not isinstance(plan, dict):
        return ["the plan is not a mapping"]
    declared = FAMILY_ID in plan_families(plan)
    block = plan.get(FAMILY_ID)
    if not declared and block is None:
        return []
    if block is None:
        return ["the plan declares the %s family and carries no %s block; the syllabus and explicit "
                "curation name each lab, so a declared family with no labs plans nothing" % (FAMILY_ID, FAMILY_ID)]
    if not declared:
        return ["the plan carries an %s block but its artifact_families do not declare the family" % FAMILY_ID]
    if not isinstance(block, dict):
        return ["the %s block is not a mapping" % FAMILY_ID]
    errors = []
    for key in sorted(set(block) - set(BLOCK_KEYS)):
        errors.append("the %s block carries %r, which its closed grammar does not admit" % (FAMILY_ID, key))

    baseline = block.get("baseline")
    if not isinstance(baseline, dict):
        errors.append("the %s block selects no lab baseline — the lab baseline is an explicit selection, never "
                      "a default" % FAMILY_ID)
    else:
        for key in sorted(set(baseline) - set(BASELINE_KEYS)):
            errors.append("the lab baseline selection carries %r, outside its grammar" % key)
        for key in ("profile", "version"):
            if not str(baseline.get(key) or "").strip():
                errors.append("the lab baseline selection names no %s" % key)
        if baseline.get("resolution") not in (None, LAB_BASELINE_RESOLUTION):
            errors.append("the lab baseline resolution %r is not %r — the lab baseline is never a standing "
                          "default" % (baseline.get("resolution"), LAB_BASELINE_RESOLUTION))
        if baseline.get("record_sha256") is not None and not SHA_RX.match(str(baseline.get("record_sha256"))):
            errors.append("the lab baseline record_sha256 is not 64-hex")

    units = {str((u or {}).get("unit_id")): u for u in (plan.get("units") or []) if isinstance(u, dict)}
    labs = block.get("labs")
    seen = set()
    if not isinstance(labs, list) or not labs:
        errors.append("the %s block names no labs" % FAMILY_ID)
        labs = []
    for index, entry in enumerate(labs, start=1):
        label = "%s.labs[%d]" % (FAMILY_ID, index)
        if not isinstance(entry, dict):
            errors.append("%s is not a mapping" % label)
            continue
        for key in sorted(set(entry) - set(LAB_ENTRY_REQUIRED) - set(LAB_ENTRY_OPTIONAL)):
            errors.append("%s carries %r, which the closed lab grammar does not admit" % (label, key))
        for key in LAB_ENTRY_REQUIRED:
            if key not in entry or entry.get(key) is None:
                errors.append("%s declares no %s" % (label, key))
        uid = str(entry.get("unit_id") or "")
        unit = units.get(uid)
        if unit is None:
            errors.append("%s names unit %r, which the plan's unit inventory does not carry" % (label, uid))
        else:
            fams = unit_families(unit)
            if FAMILY_ID not in fams:
                errors.append("%s is attached to unit %s, whose families do not include %s" % (label, uid, FAMILY_ID))
            role = entry.get("role")
            if role not in LAB_ROLES:
                errors.append("%s role %r is not one of %s" % (label, role, list(LAB_ROLES)))
            elif role == "companion" and "weekly_notes" not in fams:
                errors.append("%s is a companion lab on unit %s, which carries no notes page to accompany — a "
                              "lab that IS the unit's instruction is role primary" % (label, uid))
            elif role == "primary" and "weekly_notes" in fams:
                errors.append("%s is a primary lab on unit %s, which also carries notes — a lab attached to a "
                              "notes unit is role companion" % (label, uid))
        if uid in seen:
            errors.append("unit %s carries more than one lab; this candidate admits one lab per unit" % uid)
        seen.add(uid)
        errors.extend(_text_problems(entry.get("title"), "%s title" % label, table_or_link=True,
                                     topic_title=True))
        errors.extend(_text_problems(entry.get("purpose"), "%s purpose" % label, min_len=PURPOSE_MIN,
                                     max_len=LONG_TEXT_MAX))
        if entry.get("basis") not in BASIS_KINDS:
            errors.append("%s basis %r is not one of %s — a lab rests on the syllabus or on explicit curation"
                          % (label, entry.get("basis"), list(BASIS_KINDS)))
        errors.extend(_text_problems(entry.get("basis_note"), "%s basis_note" % label, min_len=PURPOSE_MIN,
                                     max_len=LONG_TEXT_MAX))
        errors.extend(_text_problems(entry.get("workload"), "%s workload" % label, min_len=6))
        setup = entry.get("setup")
        if not isinstance(setup, list) or not setup:
            errors.append("%s setup is not a non-empty list" % label)
        else:
            for item in setup:
                if item not in SETUP_LABELS:
                    errors.append("%s setup item %r is not one of %s" % (label, item, sorted(SETUP_LABELS)))
            if len(set(map(str, setup))) != len(setup):
                errors.append("%s setup repeats an item" % label)
            if "none" in setup and len(setup) > 1:
                errors.append("%s setup says 'none' beside other requirements" % label)
        demonstration = entry.get("demonstration")
        if demonstration not in DEMONSTRATION_VALUES:
            errors.append("%s demonstration %r is not one of %s" % (label, demonstration, list(DEMONSTRATION_VALUES)))
        elif demonstration == "not_planned":
            if not str(entry.get("demonstration_reason") or "").strip():
                errors.append("%s plans no worked demonstration and records no reason — the deviation is "
                              "visible with its reason or it is refused" % label)
            else:
                errors.extend(_text_problems(entry.get("demonstration_reason"), "%s demonstration_reason" % label,
                                             min_len=PURPOSE_MIN, max_len=LONG_TEXT_MAX))
        elif entry.get("demonstration_reason") is not None:
            errors.append("%s gives a demonstration_reason for an expected demonstration" % label)
        downloads = entry.get("downloads")
        if not isinstance(downloads, list):
            errors.append("%s downloads is not a list (an empty list states that the lab uses no files)" % label)
            downloads = []
        names = set()
        for d_index, item in enumerate(downloads, start=1):
            d_label = "%s.downloads[%d]" % (label, d_index)
            if not isinstance(item, dict):
                errors.append("%s is not a mapping" % d_label)
                continue
            for key in sorted(set(item) - set(PLAN_DOWNLOAD_KEYS)):
                errors.append("%s carries %r, outside the closed download grammar" % (d_label, key))
            name = str(item.get("name") or "")
            if not DOWNLOAD_NAME_RX.match(name):
                errors.append("%s name %r is outside the download allowlist (lowercase stem, suffix one of %s)"
                              % (d_label, name, list(DOWNLOAD_SUFFIXES)))
            problem = graded_name_problem(name, d_label)
            if problem:
                errors.append(problem)
            if name.casefold() in names:
                errors.append("%s repeats the download name %r" % (d_label, name))
            names.add(name.casefold())
            if item.get("role") not in DOWNLOAD_ROLES:
                errors.append("%s role %r is not one of %s" % (d_label, item.get("role"), list(DOWNLOAD_ROLES)))
            errors.extend(_text_problems(item.get("purpose"), "%s purpose" % d_label, min_len=PURPOSE_MIN,
                                         max_len=LONG_TEXT_MAX))
        adjusted = entry.get("adjusted")
        reason = entry.get("adjustment_reason")
        if adjusted is not None:
            if not isinstance(adjusted, dict) or not adjusted:
                errors.append("%s adjusted is not a non-empty mapping" % label)
            else:
                for key in sorted(set(adjusted) - set(ADJUSTABLE_RANGES) - set(ADJUSTABLE_FLOORS)):
                    errors.append("%s adjusts %r, which the lab baseline does not let a plan adjust" % (label, key))
                for key in ADJUSTABLE_RANGES:
                    if key in adjusted:
                        errors.extend(_range_problems(adjusted[key], "%s adjusted.%s" % (label, key), PROSE_BOUND))
                for key in ADJUSTABLE_FLOORS:
                    if key in adjusted:
                        errors.extend(_floor_problems(adjusted[key], "%s adjusted.%s" % (label, key)))
            if not str(reason or "").strip():
                errors.append("%s adjusts its targets and records no adjustment_reason — every deviation is "
                              "visible with why" % label)
            else:
                errors.extend(_text_problems(reason, "%s adjustment_reason" % label, min_len=PURPOSE_MIN,
                                             max_len=LONG_TEXT_MAX))
        elif reason is not None:
            errors.append("%s records an adjustment_reason with no adjustment" % label)

    for uid, unit in sorted(units.items()):
        if FAMILY_ID in unit_families(unit) and uid not in seen:
            errors.append("unit %s names the %s family and the block declares no lab for it" % (uid, FAMILY_ID))

    # resolver-completed fields, when present, keep their shapes
    capability = block.get("capability")
    if capability is not None:
        if not isinstance(capability, dict) or str(capability.get("record") or "") != PROPOSAL_PATH \
                or not SHA_RX.match(str(capability.get("sha256") or "")):
            errors.append("the %s block's capability binding is not {record: %s, sha256: <64 hex>}"
                          % (FAMILY_ID, PROPOSAL_PATH))
    authority = block.get("authority")
    if authority is not None:
        kind = str((authority or {}).get("kind") or "") if isinstance(authority, dict) else ""
        if kind not in AUTHORITY_PATHS or str(authority.get("record") or "") != AUTHORITY_PATHS[kind] \
                or not SHA_RX.match(str(authority.get("sha256") or "")):
            errors.append("the %s block's authority binding does not name one of the two governed authority "
                          "records by its fixed path and a 64-hex digest" % FAMILY_ID)
    scope = block.get("scope")
    if scope is not None:
        if not isinstance(scope, dict) or not isinstance(scope.get("default"), dict) \
                or not isinstance(scope.get("per_lab"), dict):
            errors.append("the %s block's scope is not {default: {...}, per_lab: {...}}" % FAMILY_ID)
    qualifications = block.get("qualifications")
    if qualifications is not None and (not isinstance(qualifications, list)
                                       or not all(isinstance(q, str) for q in qualifications)):
        errors.append("the %s block's qualifications are not a list of plain sentences" % FAMILY_ID)
    return errors


# =====================================================================================================
# DOWNLOAD CONTENT — data to the harness, measured as text, never executed
# =====================================================================================================
def download_content_problems(data, name, label):
    """Every reason one download's BYTES may not reach a student. Empty list = admitted."""
    problems = []
    if not data:
        return ["%s is empty" % label]
    if len(data) > MAX_DOWNLOAD_BYTES:
        return ["%s is %d bytes, above the %d-byte download bound" % (label, len(data), MAX_DOWNLOAD_BYTES)]
    for signature, what in BINARY_SIGNATURES:
        if data.startswith(signature):
            return ["%s carries the signature of %s; downloads are plain text only, never executables, "
                    "archives, or binary documents" % (label, what)]
    if data.startswith(b"\xef\xbb\xbf"):
        problems.append("%s starts with a byte-order mark; downloads are plain UTF-8 without one" % label)
    if b"\x00" in data:
        return problems + ["%s carries a NUL byte, so it is not a text file" % label]
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        return problems + ["%s is not UTF-8 text" % label]
    control = _CONTROL_RX.search(text)
    if control:
        problems.append("%s carries the control character %r" % (label, control.group(0)))
    if _BARE_CR_RX.search(text):
        problems.append("%s carries a bare carriage return; line endings are LF or CRLF" % label)
    if name.endswith(".csv"):
        # The standard dialect with strict quoting: an unterminated quoted field, or a closing quote followed by
        # anything but a delimiter or a line end, is malformed CSV and refuses. The permissive parser would read
        # such a file as some other table; the bytes are refused as supplied, never repaired or normalized.
        reader = csv.reader(io.StringIO(text), strict=True)
        try:
            rows = list(reader)
        except csv.Error as exc:
            rows = None
            problems.append("%s is not well-formed CSV: line %d: %s — a malformed quoted field is refused as "
                            "supplied, never repaired" % (label, reader.line_num, exc))
        if rows is not None:
            if not rows or not any(str(cell).strip() for cell in rows[0]):
                problems.append("%s has no header row" % label)
            else:
                width = len(rows[0])
                for number, row in enumerate(rows[1:], start=2):
                    if row and len(row) != width:
                        problems.append("%s row %d has %d fields and the header has %d" % (label, number, len(row), width))
                        break
                if len(rows) > MAX_CSV_ROWS:
                    problems.append("%s has %d rows, above the %d-row bound" % (label, len(rows), MAX_CSV_ROWS))
                if any(len(cell) > MAX_CSV_FIELD for row in rows for cell in row):
                    problems.append("%s carries a field longer than %d characters" % (label, MAX_CSV_FIELD))
    for match in _URL_SCHEME_RX.finditer(text):
        if match.group(1).lower() != "https":
            problems.append("%s carries the non-https address scheme %r" % (label, match.group(0)))
            break
    unsafe = _UNSAFE_SCHEME_RX.search(text)
    if unsafe:
        problems.append("%s carries the unsafe scheme %r" % (label, unsafe.group(0)))
    leak = PRIVATE_VALUE_RX.search(text) or PRIVATE_VALUE_RX.search(normalize_visible_text(text))
    if leak:
        problems.append("%s carries forbidden private/graded content %r" % (label, leak.group(0)))
    for kind, matched in sep_check.scan_text(text):
        problems.append("%s carries %s (%r)" % (label, kind, matched))
    return problems


def download_urls(text):
    """The https addresses one download carries — the kernel binds each to the approved source posture."""
    return re.findall(r"(?i)(?<![\w.-])https://[^\s\"'<>(){}\[\]\\,;`]+", str(text or ""))


# =====================================================================================================
# LAB PAGES — the obligation evidence shape
# =====================================================================================================
def obligation_shape_problems(evidence, label):
    """Shape of one lab page's `obligation_evidence`: closed keys, required obligations present, every
    anchor a meaningful bounded span, and anchors pairwise distinct across all obligations."""
    errors = []
    if not isinstance(evidence, dict):
        return ["%s obligation_evidence is not a mapping" % label]
    for key in sorted(set(evidence) - set(OBLIGATIONS_REQUIRED) - set(OBLIGATIONS_CONDITIONAL)):
        errors.append("%s obligation_evidence names %r, which is not a lab obligation" % (label, key))
    for key in OBLIGATIONS_REQUIRED:
        if evidence.get(key) in (None, "", []):
            errors.append("%s obligation_evidence declares no anchor for %s" % (label, OBLIGATION_LABELS[key]))
    if "checkpoints" in evidence and not isinstance(evidence.get("checkpoints"), list):
        errors.append("%s obligation_evidence.checkpoints is not a list — each checkpoint declares its own "
                      "anchor" % label)
    seen = {}
    for key in OBLIGATIONS_REQUIRED + OBLIGATIONS_CONDITIONAL:
        value = evidence.get(key)
        if value in (None, "", []):
            continue
        for anchor in (value if isinstance(value, list) else [value]):
            errors.extend(bundle_check._anchor_shape_problems(anchor, key, label))
            normalized = " ".join(str(anchor or "").split()).casefold()
            for other, other_key in sorted(seen.items()):
                if normalized and (normalized == other or normalized in other or other in normalized):
                    errors.append("%s obligation anchor %r for %s overlaps the anchor already declared for %s "
                                  "— one span evidences one obligation" % (label, str(anchor)[:40], key, other_key))
                    break
            else:
                seen[normalized] = key
    return errors


def anchor_locations(text, evidence):
    """{obligation: [section index or None, ...]} for every declared anchor, located in the page's PROSE."""
    prose = bundle_check.strip_fences(text)
    sections = bundle_check.page_sections(text)
    out = {}
    for key, value in (evidence or {}).items():
        out[key] = [bundle_check.anchor_section_index(sections, prose, str(anchor))
                    if prose.find(str(anchor)) >= 0 else None
                    for anchor in (value if isinstance(value, list) else [value])]
    return out, sections, prose


def section_extent(sections, index):
    """(start, end) of a section together with its deeper subsections."""
    level, _title, start, end = sections[index]
    for later in sections[index + 1:]:
        if later[0] and level and later[0] <= level:
            break
        end = later[3]
    return start, end


def download_links(text):
    """[(target, offset)] of every ../downloads/ destination the page's prose links."""
    body = bundle_check.strip_fences(str(text or ""))
    return [(m.group(2).strip().split(" ")[0], m.start(2)) for m in bundle_check.LINK_RX.finditer(body)
            if m.group(2).strip().startswith("../downloads/")]


# =====================================================================================================
# INTERNAL PAGE LINKS — closed against the course's pages, not only by their shape
# =====================================================================================================
# The lab-bearing link grammars (check_course_draft_bundle.NOTES_WITH_LABS_LINK_RX / LAB_PAGE_LINK_RX) admit a
# route SHAPE. A notes or lab page link must also name a page the course produces, owned by the family whose
# route it uses: notes/<unit>.qmd only for a unit that carries notes, labs/<unit>.qmd only for a unit that carries a
# lab, notes/index.qmd only when the course has notes, and labs/index.qmd (the composed labs overview) in every lab
# course. Root routes are compiler-owned pages; whether the resolved presentation stages one (resources.qmd or
# resources/index.qmd, schedule.qmd) is settled against the staged tree by the kernel, exactly as for every
# notes-only draft. Downloads keep their own checks (validate_lab_entries); same-page anchors are admitted.
PAGE_ROUTE_RX = re.compile(r"^(notes|labs)/([a-z0-9][a-z0-9-]*)\.qmd$")
COMPILER_ROOT_ROUTES = frozenset({"index.qmd", "syllabus.qmd", "schedule.qmd", "resources.qmd",
                                  "resources/index.qmd"})


def page_link_route(page_route, target):
    """The staged route one authored link on the page at `page_route` names, or None when the link is not an
    internal page link (a same-page anchor, an external address, a student download, or a figure)."""
    path = str(target or "").strip().split(" ")[0].split("#", 1)[0]
    if not path or bundle_check.REMOTE_RX.match(path) or bundle_check.UNSAFE_LINK_RX.match(path) \
            or not path.endswith(".qmd") or path.startswith(("../downloads/", "../assets/")):
        return None
    return posixpath.normpath(posixpath.join(posixpath.dirname(str(page_route)), path))


def page_link_problems(text, page_route, notes_units, lab_units, label):
    """Every internal page link on one page of a LAB-BEARING course that names no page the course produces, or a
    page of the wrong family. `notes_units` and `lab_units` are the unit ids that carry a notes page and a lab
    page: the manifest's pages and labs for the structural check, the approved plan's units for the kernel."""
    problems, seen = [], set()
    _shape, targets = bundle_check.link_shape_problems(text, label=label)
    for target in targets:
        route = page_link_route(page_route, target)
        if route is None or route in COMPILER_ROOT_ROUTES or target in seen:
            continue
        seen.add(target)
        match = PAGE_ROUTE_RX.match(route)
        if not match:
            problems.append("%s links %r, which resolves to %s: no page of this course lives there"
                            % (label, target, route))
            continue
        family, unit = match.groups()
        if family == "notes" and unit == "index":
            if not notes_units:
                problems.append("%s links %r, the notes index, and this course has no notes: a lab-led course "
                                "stages no notes pages and no notes index" % (label, target))
        elif family == "notes" and unit not in notes_units:
            owner = (" (it is a lab-led unit whose page is labs/%s.qmd)" % unit if unit in lab_units
                     else " (no unit of this course carries that id)")
            problems.append("%s links %r, and unit %s carries no notes page%s — a link to an absent page is "
                            "refused before anything is staged" % (label, target, unit, owner))
        elif family == "labs" and unit != "index" and unit not in lab_units:
            owner = (" (its only page is notes/%s.qmd)" % unit if unit in notes_units
                     else " (no unit of this course carries that id)")
            problems.append("%s links %r, and unit %s carries no lab page%s — a link to an absent page is refused "
                            "before anything is staged" % (label, target, unit, owner))
    return problems


# =====================================================================================================
# THE BUNDLE'S LAB ENTRIES
# =====================================================================================================
def validate_lab_entries(manifest, input_root=None, asset_rows=(), dests=None):
    """Structural verification of a lab-bearing bundle's `labs` and `downloads` (and the `bytes` every page
    of such a bundle declares). Called by check_course_draft_bundle.validate_bundle, which owns the rest of
    the manifest. Returns {errors, sources, referenced_assets, lab_rows, download_rows}."""
    errors = []
    out = {"errors": errors, "sources": set(), "referenced_assets": set(), "lab_rows": [], "download_rows": []}
    dests = dests if dests is not None else set()
    folded = {str(d).casefold() for d in dests if d}
    labs = manifest.get("labs", [])
    downloads = manifest.get("downloads", [])
    if not isinstance(labs, list):
        errors.append("labs must be a list")
        labs = []
    if not isinstance(downloads, list):
        errors.append("downloads must be a list")
        downloads = []
    for index, page in enumerate(manifest.get("pages") or [], start=1):
        if isinstance(page, dict):
            size = page.get("bytes")
            if isinstance(size, bool) or not isinstance(size, int) or size < 1:
                errors.append("pages[%d] declares no byte size; every page of a lab-bearing bundle is bound by "
                              "digest AND size" % index)

    def _dest_claim(dest, label):
        if dest in dests or dest.casefold() in folded:
            errors.append("%s destination %s collides with another manifest destination (the draft tree is "
                          "case-insensitive on this platform)" % (label, dest))
        dests.add(dest)
        folded.add(dest.casefold())

    lab_units = {}
    for index, entry in enumerate(labs, start=1):
        label = "labs[%d]" % index
        if not isinstance(entry, dict):
            errors.append("%s is not a mapping" % label)
            continue
        for key in sorted(set(entry) - set(LAB_PAGE_KEYS)):
            errors.append("%s carries %r, which the closed lab-page grammar does not admit" % (label, key))
        for key in LAB_PAGE_KEYS:
            if entry.get(key) in (None, "", [], {}):
                errors.append("%s declares no %s" % (label, key))
        unit = str(entry.get("unit_id") or "")
        if unit and not SLUG_RX.match(unit):
            errors.append("%s unit_id %r is not in slug form" % (label, unit))
        elif unit in bundle_check.RESERVED_UNIT_IDS:
            errors.append("%s unit_id %r collides with a compiler-owned route" % (label, unit))
        if unit in lab_units:
            errors.append("%s is a second lab page for unit %s; one lab per unit" % (label, unit))
        dest = str(entry.get("dest") or "").replace("\\", "/")
        if bundle_check.unsafe_destination(dest, label, errors):
            dest = ""
        elif unit and dest != "labs/%s.qmd" % unit:
            errors.append("%s dest %r is outside the closed lab route (labs/%s.qmd)" % (label, dest, unit))
        if dest:
            _dest_claim(dest, label)
        sha = str(entry.get("sha256") or "")
        if sha and not SHA_RX.match(sha):
            errors.append("%s sha256 is not 64-hex" % label)
        size = entry.get("bytes")
        if isinstance(size, bool) or not isinstance(size, int) or size < 1 or size > bundle_check.MAX_PAGE_BYTES:
            errors.append("%s bytes %r is not a size in 1..%d" % (label, size, bundle_check.MAX_PAGE_BYTES))
        errors.extend(_text_problems(entry.get("title"), "%s title" % label, table_or_link=True,
                                     topic_title=True))
        if entry.get("role") not in LAB_ROLES:
            errors.append("%s role %r is not one of %s" % (label, entry.get("role"), list(LAB_ROLES)))
        errors.extend(_text_problems(entry.get("purpose"), "%s purpose" % label, min_len=PURPOSE_MIN,
                                     max_len=LONG_TEXT_MAX))
        errors.extend(obligation_shape_problems(entry.get("obligation_evidence"), label))
        lab_units[unit] = entry
        out["lab_rows"].append((label, unit, dest, sha, entry))

    total = 0
    download_units = {}
    for index, entry in enumerate(downloads, start=1):
        label = "downloads[%d]" % index
        if not isinstance(entry, dict):
            errors.append("%s is not a mapping" % label)
            continue
        for key in sorted(set(entry) - set(DOWNLOAD_KEYS)):
            errors.append("%s carries %r, which the closed download grammar does not admit" % (label, key))
        for key in DOWNLOAD_KEYS:
            if entry.get(key) in (None, "", [], {}):
                errors.append("%s declares no %s" % (label, key))
        unit = str(entry.get("unit_id") or "")
        if unit and not SLUG_RX.match(unit):
            errors.append("%s unit_id %r is not in slug form" % (label, unit))
        dest = str(entry.get("dest") or "").replace("\\", "/")
        name = dest.rsplit("/", 1)[-1] if dest else ""
        if bundle_check.unsafe_destination(dest, label, errors):
            dest = ""
        elif unit:
            parts = dest.split("/")
            if len(parts) != 3 or parts[0] != "downloads" or parts[1] != unit:
                errors.append("%s dest %r is outside the closed download route downloads/%s/<name>"
                              % (label, dest, unit))
                dest = ""
            elif not DOWNLOAD_NAME_RX.match(name):
                errors.append("%s file name %r is outside the download allowlist (lowercase stem, suffix one "
                              "of %s); executables, archives and other formats are never staged"
                              % (label, name, list(DOWNLOAD_SUFFIXES)))
                dest = ""
        problem = graded_name_problem(name, label) if name else None
        if problem:
            errors.append(problem)
        if dest:
            _dest_claim(dest, label)
        sha = str(entry.get("sha256") or "")
        if sha and not SHA_RX.match(sha):
            errors.append("%s sha256 is not 64-hex" % label)
        size = entry.get("bytes")
        if isinstance(size, bool) or not isinstance(size, int) or size < 1 or size > MAX_DOWNLOAD_BYTES:
            errors.append("%s bytes %r is not a size in 1..%d" % (label, size, MAX_DOWNLOAD_BYTES))
        else:
            total += size
        if entry.get("role") not in DOWNLOAD_ROLES:
            errors.append("%s role %r is not one of %s" % (label, entry.get("role"), list(DOWNLOAD_ROLES)))
        errors.extend(_text_problems(entry.get("purpose"), "%s purpose" % label, min_len=PURPOSE_MIN,
                                     max_len=LONG_TEXT_MAX))
        if unit and unit not in lab_units:
            errors.append("%s belongs to unit %r, which carries no lab page — a student download is always a "
                          "lab's file" % (label, unit))
        download_units.setdefault(unit, []).append(dest)
        out["download_rows"].append((label, unit, dest, sha, entry))
    if total > MAX_DOWNLOADS_TOTAL_BYTES:
        errors.append("the downloads total %d bytes, above the %d-byte bundle bound" % (total, MAX_DOWNLOADS_TOTAL_BYTES))

    if input_root is None:
        return out
    input_root = os.path.abspath(str(input_root))
    asset_units = {row[2]: row[1] for row in asset_rows if row[2]}
    download_dests = {row[2] for row in out["download_rows"] if row[2]}
    # the course's page inventory as this manifest supplies it: an internal notes/lab page link must name one
    notes_page_units = {str(p.get("unit_id")) for p in (manifest.get("pages") or [])
                        if isinstance(p, dict) and p.get("unit_id")}
    lab_page_units = {unit for unit in lab_units if unit}
    linked = {}
    for label, unit, dest, sha, entry in out["lab_rows"]:
        path = bundle_check._resolve_source(input_root, entry.get("source"), label, errors)
        if path is None:
            continue
        out["sources"].add(os.path.normcase(path))
        size = os.path.getsize(path)
        if size != entry.get("bytes"):
            errors.append("%s is %d bytes and the manifest binds %r — size is bound with the digest"
                          % (label, size, entry.get("bytes")))
            continue
        actual = _adg.file_digest(path)
        if sha and actual != sha:
            errors.append("%s sha256 %s… does not match the file's bytes %s… — refused, never re-hashed into "
                          "agreement" % (label, sha[:12], actual[:12]))
            continue
        try:
            with io.open(path, encoding="utf-8", errors="strict") as fh:
                text = fh.read()
        except UnicodeDecodeError:
            errors.append("%s is not UTF-8 text" % label)
            continue
        errors.extend(bundle_check.scan_page_text(text, label="%s (%s)" % (label, dest),
                                                  internal_link_rx=bundle_check.LAB_PAGE_LINK_RX,
                                                  topic_titles=bundle_check.bundle_titles(manifest)))
        errors.extend(page_link_problems(text, dest or "labs/%s.qmd" % unit, notes_page_units, lab_page_units,
                                         "%s (%s)" % (label, dest or "labs/%s.qmd" % unit)))
        located, sections, prose = anchor_locations(text, entry.get("obligation_evidence") or {})
        for key, spots in sorted(located.items()):
            anchors = entry["obligation_evidence"][key]
            for anchor, spot in zip(anchors if isinstance(anchors, list) else [anchors], spots):
                if spot is None:
                    errors.append("%s obligation anchor %r for %s does not appear in the page's PROSE — a "
                                  "declaration the page does not carry (or carries only inside a code fence) "
                                  "evidences nothing" % (label, str(anchor)[:60], OBLIGATION_LABELS.get(key, key)))
                elif not bundle_check.section_is_substantive(sections, spot, prose):
                    errors.append("%s obligation anchor %r for %s sits in a section with no substantive body — "
                                  "a heading label with nothing under it evidences nothing"
                                  % (label, str(anchor)[:60], OBLIGATION_LABELS.get(key, key)))
        for target in bundle_check.page_image_targets(text):
            out["referenced_assets"].add(target)
            if target not in asset_units:
                errors.append("%s references image %s, which the manifest does not declare" % (label, target))
            elif asset_units[target] != unit:
                errors.append("%s references %s, which the manifest binds to unit %r" % (label, target, asset_units[target]))
        inputs_spots = [s for s in located.get("required_inputs") or [] if s is not None]
        inputs_extent = section_extent(sections, inputs_spots[0]) if inputs_spots else None
        in_inputs = False
        for target, offset in download_links(text):
            match = DOWNLOAD_LINK_RX.match(target)
            resolved = match.group(1) if match else None
            if resolved is None or resolved not in download_dests:
                errors.append("%s links the download %r, which no manifest download accounts for" % (label, target))
                continue
            linked.setdefault(resolved, set()).add(unit)
            if inputs_extent and inputs_extent[0] <= offset < inputs_extent[1] and resolved in (download_units.get(unit) or []):
                in_inputs = True
        if download_units.get(unit) and inputs_extent is not None and not in_inputs:
            errors.append("%s lists its required inputs but links none of its own downloads there — a student "
                          "reaches a lab's files from its required-inputs section" % label)
    for label, unit, dest, sha, entry in out["download_rows"]:
        path = bundle_check._resolve_source(input_root, entry.get("source"), label, errors)
        if path is None:
            continue
        out["sources"].add(os.path.normcase(path))
        size = os.path.getsize(path)
        if size != entry.get("bytes"):
            errors.append("%s is %d bytes and the manifest binds %r — size is bound with the digest"
                          % (label, size, entry.get("bytes")))
            continue
        actual = _adg.file_digest(path)
        if sha and actual != sha:
            errors.append("%s sha256 %s… does not match the file's bytes %s… — refused, never re-hashed into "
                          "agreement" % (label, sha[:12], actual[:12]))
            continue
        with open(path, "rb") as fh:
            data = fh.read()
        errors.extend(download_content_problems(data, dest.rsplit("/", 1)[-1] if dest else "", label))
        if dest and unit not in (linked.get(dest) or set()):
            errors.append("%s (%s) is linked by no lab page of its own unit %s — a download no lab points a "
                          "student to is refused" % (label, dest, unit))
    # notes pages of a lab-bearing bundle are size-bound too; their digests are verified by the bundle
    # checker, so only the size is measured here
    for index, page in enumerate(manifest.get("pages") or [], start=1):
        if not isinstance(page, dict) or not isinstance(page.get("bytes"), int):
            continue
        path = bundle_check._resolve_source(input_root, page.get("source"), "pages[%d]" % index, [])
        if path is not None and os.path.getsize(path) != page.get("bytes"):
            errors.append("pages[%d] is %d bytes and the manifest binds %r — size is bound with the digest"
                          % (index, os.path.getsize(path), page.get("bytes")))
    # a notes page of a lab-bearing course may link its companion lab and other pages: each such link must name a
    # page this manifest supplies (the bundle checker owns the notes pages' grammar, digests and anchors)
    for index, page in enumerate(manifest.get("pages") or [], start=1):
        unit = str((page or {}).get("unit_id") or "") if isinstance(page, dict) else ""
        if not unit or not SLUG_RX.match(unit):
            continue
        path = bundle_check._resolve_source(input_root, page.get("source"), "pages[%d]" % index, [])
        if path is None:
            continue
        try:
            with io.open(path, encoding="utf-8", errors="strict") as fh:
                text = fh.read()
        except UnicodeDecodeError:
            continue
        errors.extend(page_link_problems(text, "notes/%s.qmd" % unit, notes_page_units, lab_page_units,
                                         "pages[%d] (notes/%s.qmd)" % (index, unit)))
    return out


# =====================================================================================================
# THE AUTHORITY RECORDS AND THE PROPOSAL
# =====================================================================================================
AUTHORITY_COMMON = ("schema_type", "authority_id", "authority_kind", "status", "recorded_by", "capability",
                    "grants_no_authority", "meaning")
AUTHORITY_KEYS = {
    "ordinary_activation": AUTHORITY_COMMON + ("decision_maker", "decision_source", "activated_on"),
    "synthetic_evaluation": AUTHORITY_COMMON + ("human_decision", "admits"),
}
AUTHORITY_STATUS = {"ordinary_activation": "ratified", "synthetic_evaluation": "synthetic_evaluation_only"}
AUTHORITY_NO_AUTHORITY_KEYS = ("standing_default_epoch", "selector_repoint", "real_course_run",
                               "course_plan_approval", "publication", "release", "correctness_certification",
                               "accessibility_certification")
AUTHORITY_ID_RX = re.compile(r"^cdl-[a-z0-9][a-z0-9.-]{2,80}$")
ADMIT_KEYS = ("syllabus", "syllabus_sha256", "course_id")

PROPOSAL_REQUIRED = ("schema_type", "proposal_id", "family_id", "owner", "proposed_by", "proposed_on", "status",
                     "ratification", "capability", "exclusions", "activation_requirements",
                     "activation_grammar", "synthetic_evaluation_grammar", "records", "human_reserved",
                     "grants_no_authority", "provenance", "limitations")
PROPOSAL_GRANT_KEYS = ("write_authorization", "correctness_certification", "accessibility_certification",
                       "release_authority", "operating_authorization", "profile_activation")


def load_record(path):
    with io.open(path, encoding="utf-8") as fh:
        return yaml.safe_load(fh) or {}


def validate_proposal(record):
    """The lab-family proposal: a PROPOSED record written by the operating session, never a ratification."""
    errors = []
    if not isinstance(record, dict):
        return ["the proposal is not a mapping"]
    for key in PROPOSAL_REQUIRED:
        if record.get(key) in (None, "", [], {}):
            errors.append("the proposal declares no %s" % key)
    if record.get("schema_type") != PROPOSAL_SCHEMA:
        errors.append("the proposal schema_type %r is not %r" % (record.get("schema_type"), PROPOSAL_SCHEMA))
    if record.get("proposal_id") != PROPOSAL_ID:
        errors.append("the proposal_id %r is not %r" % (record.get("proposal_id"), PROPOSAL_ID))
    if record.get("family_id") != FAMILY_ID:
        errors.append("the proposal names family %r, not %r" % (record.get("family_id"), FAMILY_ID))
    if record.get("owner") != "authoring":
        errors.append("the proposal names owner %r; the public instructional-lab family is Authoring's"
                      % record.get("owner"))
    if record.get("status") != "proposed":
        errors.append("the proposal status %r is not 'proposed' — ratification is recorded by the owner's "
                      "separate activation record, never by editing the proposal" % record.get("status"))
    if not _date_ok(record.get("proposed_on")):
        errors.append("the proposal's proposed_on %r is not a real YYYY-MM-DD date" % record.get("proposed_on"))
    grants = record.get("grants_no_authority")
    if not isinstance(grants, dict):
        errors.append("the proposal's grants_no_authority is not a mapping")
    else:
        for key in PROPOSAL_GRANT_KEYS:
            if grants.get(key) is not False:
                errors.append("the proposal's grants_no_authority.%s is %r, not False" % (key, grants.get(key)))
    if record.get("human_reserved") is not None and not isinstance(record.get("human_reserved"), list):
        errors.append("the proposal's human_reserved is not a list")
    return errors


def _safe_repo_file(root, rel, what, errors):
    raw = str(rel or "").replace("\\", "/")
    if not raw or os.path.isabs(raw) or (len(raw) > 1 and raw[1] == ":") \
            or ".." in [p for p in raw.split("/") if p]:
        errors.append("%s %r is not a safe repository-relative path" % (what, rel))
        return None
    path = os.path.join(root, *raw.split("/"))
    for anc in _adg._ancestors(os.path.abspath(path)):
        if os.path.exists(anc) and _adg._link_like(anc):
            errors.append("%s reaches through a symlink or junction at %s" % (what, anc))
            return None
    if not os.path.isfile(path):
        errors.append("%s %s does not exist" % (what, raw))
        return None
    return path


def validate_authority(record, root=None, expected_kind=None):
    """Everything wrong with one lab authority record. Empty list = sound. With `root`, the capability and
    admitted-syllabus bindings are verified against the files on disk."""
    errors = []
    if not isinstance(record, dict):
        return ["the lab authority record is not a mapping"]
    if record.get("schema_type") != AUTHORITY_SCHEMA:
        return ["the lab authority record schema_type %r is not %r" % (record.get("schema_type"), AUTHORITY_SCHEMA)]
    kind = record.get("authority_kind")
    if kind not in AUTHORITY_KEYS:
        return ["the lab authority kind %r is not one of %s" % (kind, sorted(AUTHORITY_KEYS))]
    if expected_kind is not None and kind != expected_kind:
        errors.append("the record at the %s path declares authority_kind %r" % (expected_kind, kind))
    allowed = set(AUTHORITY_KEYS[kind])
    for key in sorted(set(record) - allowed):
        errors.append("the %s record carries %r, which its closed grammar does not admit" % (kind, key))
    for key in AUTHORITY_KEYS[kind]:
        if record.get(key) in (None, "", [], {}):
            errors.append("the %s record declares no %s" % (kind, key))
    if not AUTHORITY_ID_RX.match(str(record.get("authority_id") or "")):
        errors.append("authority_id %r is outside the safe vocabulary %s"
                      % (record.get("authority_id"), AUTHORITY_ID_RX.pattern))
    if record.get("status") != AUTHORITY_STATUS[kind]:
        errors.append("the %s record's status %r is not %r" % (kind, record.get("status"), AUTHORITY_STATUS[kind]))
    grants = record.get("grants_no_authority")
    if not isinstance(grants, dict):
        errors.append("grants_no_authority is not a mapping")
    else:
        if set(grants) != set(AUTHORITY_NO_AUTHORITY_KEYS):
            errors.append("grants_no_authority must name exactly %s" % list(AUTHORITY_NO_AUTHORITY_KEYS))
        for key in AUTHORITY_NO_AUTHORITY_KEYS:
            if grants.get(key) is not False:
                errors.append("grants_no_authority.%s is %r, not False — a lab authority admits a family into "
                              "plan resolution and grants nothing else" % (key, grants.get(key)))
    capability = record.get("capability")
    proposal = None
    if not isinstance(capability, dict) or set(capability) != {"record", "sha256"}:
        errors.append("capability is not exactly {record, sha256}")
    else:
        if str(capability.get("record") or "") != PROPOSAL_PATH:
            errors.append("capability names %r, not the proposal %s" % (capability.get("record"), PROPOSAL_PATH))
        if not SHA_RX.match(str(capability.get("sha256") or "")):
            errors.append("capability.sha256 is not 64-hex")
        elif root is not None and str(capability.get("record") or "") == PROPOSAL_PATH:
            path = _safe_repo_file(root, PROPOSAL_PATH, "the capability proposal", errors)
            if path is not None:
                if _adg.file_digest(path) != capability.get("sha256"):
                    errors.append("capability binds the proposal at %s… and the proposal hashes to %s… — an "
                                  "authority over a changed proposal authorizes nothing"
                                  % (str(capability.get("sha256"))[:12], _adg.file_digest(path)[:12]))
                proposal = load_record(path)
                errors.extend("the capability proposal: %s" % e for e in validate_proposal(proposal))
    if kind == "ordinary_activation":
        maker = str(record.get("decision_maker") or "")
        # the repository's shared human-authorship screen AND the Course Draft owner-decision screen, exactly
        # as check:course_draft_plan_structure applies them to a standing-default decision: its vocabulary and
        # its name matcher (scripts/_name_screen.py), both read through the plan checker
        import check_course_draft_plan_structure as plan_check
        if maker and (_adg.non_human_author(maker, str(record.get("authority_id") or ""))
                      or (any(token in maker.casefold() for token in plan_check.NON_HUMAN_DECIDERS)
                          and plan_check._name_screen.matches(maker, plan_check.NON_HUMAN_DECIDERS))):
            errors.append("decision_maker %r is not a named human — activating the lab family is the owner's "
                          "decision" % maker)
        if maker and str(record.get("recorded_by") or "").strip() == maker.strip():
            errors.append("recorded_by equals decision_maker; the interface that wrote the record and the human "
                          "who decided are different roles")
        if record.get("decision_source") != "explicit_decision_in_session":
            errors.append("decision_source %r is not explicit_decision_in_session" % record.get("decision_source"))
        if not _date_ok(record.get("activated_on")):
            errors.append("activated_on %r is not a real YYYY-MM-DD date" % record.get("activated_on"))
        elif isinstance(proposal, dict) and _date_ok(proposal.get("proposed_on")) \
                and str(record.get("activated_on")) < str(proposal.get("proposed_on")):
            errors.append("activated_on precedes the proposal's proposed_on")
    else:
        if record.get("human_decision") != "none":
            errors.append("a synthetic evaluation authority records human_decision %r; it claims no human "
                          "decision at all, and must say 'none'" % record.get("human_decision"))
        for forbidden in ("decision_maker", "decision_source", "activated_on"):
            if forbidden in record:
                errors.append("a synthetic evaluation authority carries %s — it may never read as a human decision"
                              % forbidden)
        admits = record.get("admits")
        if not isinstance(admits, list) or not admits:
            errors.append("a synthetic evaluation authority admits nothing")
            admits = []
        pairs = set()
        for index, item in enumerate(admits, start=1):
            label = "admits[%d]" % index
            if not isinstance(item, dict) or set(item) != set(ADMIT_KEYS):
                errors.append("%s is not exactly %s" % (label, list(ADMIT_KEYS)))
                continue
            rel = str(item.get("syllabus") or "").replace("\\", "/")
            if not rel.startswith(SYNTHETIC_FIXTURE_ROUTE) or not rel.endswith(".md"):
                errors.append("%s syllabus %r is not a committed synthetic fixture under %s"
                              % (label, rel, SYNTHETIC_FIXTURE_ROUTE))
            if not SHA_RX.match(str(item.get("syllabus_sha256") or "")):
                errors.append("%s syllabus_sha256 is not 64-hex" % label)
            if not SYNTHETIC_COURSE_ID_RX.match(str(item.get("course_id") or "")):
                errors.append("%s course_id %r is not a synthetic course id (SYN-<digits>)" % (label, item.get("course_id")))
            pair = (str(item.get("syllabus_sha256")), str(item.get("course_id")))
            if pair in pairs:
                errors.append("%s repeats an admitted pair" % label)
            pairs.add(pair)
            if root is not None and rel.startswith(SYNTHETIC_FIXTURE_ROUTE):
                path = _safe_repo_file(root, rel, "%s syllabus" % label, errors)
                if path is not None:
                    if _adg.file_digest(path) != item.get("syllabus_sha256"):
                        errors.append("%s syllabus %s hashes to %s…, not the admitted %s…"
                                      % (label, rel, _adg.file_digest(path)[:12], str(item.get("syllabus_sha256"))[:12]))
                    with io.open(path, encoding="utf-8", errors="replace") as fh:
                        first = fh.readline()
                    if not first.startswith(SYNTHETIC_MARKER):
                        errors.append("%s syllabus %s does not open with the %r marker — only a wholly synthetic "
                                      "syllabus may be admitted for synthetic evaluation" % (label, rel, SYNTHETIC_MARKER))
    return errors


def authority_admits(record, plan):
    """Whether a VALID authority record admits this plan. The ordinary activation admits every plan (each
    still needs its own human approval); a synthetic evaluation authority admits only its exact committed
    synthetic (syllabus digest, course id) pairs."""
    if (record or {}).get("authority_kind") == "ordinary_activation":
        return True
    pair = (str(((plan or {}).get("syllabus") or {}).get("sha256") or ""),
            str(((plan or {}).get("course") or {}).get("course_id") or ""))
    return any((str(i.get("syllabus_sha256")), str(i.get("course_id"))) == pair
               for i in ((record or {}).get("admits") or []) if isinstance(i, dict))


# =====================================================================================================
# SELF-TEST
# =====================================================================================================
def _fixture(*parts):
    return os.path.join(FIXTURES, *parts)


def self_test():
    errs = []
    # (1) the committed clean fixtures are clean
    for name in ("plan.lab_led.yml", "plan.mixed.yml"):
        path = _fixture(name)
        if not os.path.isfile(path):
            errs.append("self-test found no lab plan fixture %s" % name)
            continue
        found = validate_lab_plan_block(load_record(path))
        if found:
            errs.append("the clean lab plan fixture %s was rejected: %s" % (name, found[:3]))
    for name in ("bundle.lab_led.clean.yml", "bundle.mixed.clean.yml"):
        path = _fixture(name)
        if not os.path.isfile(path):
            errs.append("self-test found no lab bundle fixture %s" % name)
            continue
        found = bundle_check.validate_bundle(bundle_check.load_manifest(path), input_root=FIXTURES)
        if found:
            errs.append("the clean lab bundle fixture %s was rejected: %s" % (name, found[:3]))
    proposal_path = os.path.join(ROOT, *PROPOSAL_PATH.split("/"))
    if not os.path.isfile(proposal_path):
        errs.append("the proposal record is missing at %s" % PROPOSAL_PATH)
    else:
        found = validate_proposal(load_record(proposal_path))
        if found:
            errs.append("the committed proposal was rejected: %s" % found[:3])
    source = os.path.join(ROOT, *SYNTHETIC_AUTHORITY_SOURCE.split("/"))
    synthetic = load_record(source) if os.path.isfile(source) else None
    if synthetic is None:
        errs.append("the synthetic evaluation authority source is missing at %s" % SYNTHETIC_AUTHORITY_SOURCE)
    else:
        found = validate_authority(synthetic, root=ROOT, expected_kind="synthetic_evaluation")
        if found:
            errs.append("the synthetic evaluation authority source was rejected: %s" % found[:3])
    # (2) the committed repository carries exactly one lab authority, the owner activation (2026-09-26): it stands at
    # its fixed path and validates against the committed proposal, which it binds by digest. The synthetic evaluation
    # authority never stands here; it exists only in disposable validation worlds.
    activation_rel = AUTHORITY_PATHS["ordinary_activation"]
    activation_path = os.path.join(ROOT, *activation_rel.split("/"))
    activation = load_record(activation_path) if os.path.isfile(activation_path) else None
    if activation is None:
        errs.append("no owner activation stands at %s — Matt Hester activated the family by that record on "
                    "2026-09-26, and it is missing" % activation_rel)
    else:
        found = validate_authority(activation, root=ROOT, expected_kind="ordinary_activation")
        if found:
            errs.append("the committed owner activation does not validate: %s" % found[:3])
        proposal_digest = _adg.file_digest(proposal_path) if os.path.isfile(proposal_path) else None
        if str((activation.get("capability") or {}).get("sha256") or "") != str(proposal_digest):
            errs.append("the committed owner activation does not bind the committed proposal's digest")
    if os.path.exists(os.path.join(ROOT, *AUTHORITY_PATHS["synthetic_evaluation"].split("/"))):
        errs.append("a synthetic_evaluation authority stands in the committed repository at %s — it belongs only in "
                    "disposable validation worlds" % AUTHORITY_PATHS["synthetic_evaluation"])
    # (3) committed bad bundles are refused
    bad = sorted(glob.glob(_fixture("bad", "bundle.*.bad.yml")))
    if not bad:
        errs.append("self-test found no bad lab bundle fixtures")
    for path in bad:
        if not bundle_check.validate_bundle(bundle_check.load_manifest(path), input_root=FIXTURES):
            errs.append("bad lab bundle fixture %s was NOT rejected" % os.path.basename(path))
    # (4) in-memory degradations of the plan block
    import copy
    plan_path = _fixture("plan.mixed.yml")
    if os.path.isfile(plan_path):
        clean = load_record(plan_path)
        lab = (clean.get(FAMILY_ID) or {}).get("labs", [{}])[0]

        def with_lab(**changes):
            plan = copy.deepcopy(clean)
            plan[FAMILY_ID]["labs"][0] = dict(copy.deepcopy(lab), **changes)
            return plan
        degradations = {
            "an unknown lab key": with_lab(points_possible=10),
            "a companion lab on a lab-only unit": with_lab(role="primary"),
            "a graded download name": with_lab(downloads=[{"name": "answers.csv", "role": "dataset",
                                                           "purpose": "the answers to every task"}]),
            "an executable download name": with_lab(downloads=[{"name": "setup.exe", "role": "starter_code",
                                                                "purpose": "an installer for the lab"}]),
            "a demonstration dropped without a reason": with_lab(demonstration="not_planned"),
            "an adjustment without a reason": with_lab(adjusted={"prose_words": [100, 900]}),
            "a private label in the purpose": with_lab(purpose="Practice posteriors. Due date: next week."),
            "an unknown setup item": with_lab(setup=["r", "docker"]),
            "a link smuggled into the workload": with_lab(workload="about an hour, see https://example.org"),
        }
        for name, plan in degradations.items():
            if not validate_lab_plan_block(plan):
                errs.append("a degraded lab plan block (%s) was NOT rejected" % name)
        no_block = copy.deepcopy(clean)
        no_block.pop(FAMILY_ID, None)
        if not validate_lab_plan_block(no_block):
            errs.append("a declared lab family with no block was NOT rejected")
        stray = copy.deepcopy(clean)
        stray["artifact_families"] = [f for f in stray["artifact_families"] if f.get("family_id") != FAMILY_ID]
        if not validate_lab_plan_block(stray):
            errs.append("a lab block with no declared family was NOT rejected")
    # (5) in-memory degradations of the synthetic authority
    if isinstance(synthetic, dict):
        auth_degradations = {
            "a human decision claimed": dict(synthetic, human_decision="Matt Hester"),
            "a decision maker added": dict(synthetic, decision_maker="Casey Human Owner"),
            "a flipped grant": dict(synthetic, grants_no_authority=dict(synthetic.get("grants_no_authority") or {},
                                                                         real_course_run=True)),
            "a real syllabus admitted": dict(synthetic, admits=[{"syllabus": "D:/courses/syllabus.tex",
                                                                 "syllabus_sha256": "a" * 64,
                                                                 "course_id": "MATH-21003"}]),
            "a changed proposal digest": dict(synthetic, capability={"record": PROPOSAL_PATH, "sha256": "0" * 64}),
            "an ordinary status on a synthetic record": dict(synthetic, status="ratified"),
        }
        for name, record in auth_degradations.items():
            if not validate_authority(record, root=ROOT, expected_kind="synthetic_evaluation"):
                errs.append("a degraded synthetic authority (%s) was NOT rejected" % name)
        ordinary = {k: v for k, v in synthetic.items() if k not in ("human_decision", "admits")}
        ordinary.update({"authority_kind": "ordinary_activation", "status": "ratified",
                         "authority_id": "cdl-activation-selftest", "decision_maker": "Casey Human Owner",
                         "decision_source": "explicit_decision_in_session", "activated_on": "2099-01-01",
                         "recorded_by": "recording interface (self-test)"})
        if validate_authority(ordinary, root=ROOT, expected_kind="ordinary_activation"):
            errs.append("a well-formed synthetic-world ordinary activation shape was rejected: %s"
                        % validate_authority(ordinary, root=ROOT)[:3])
        for name, record in {"a machine decider": dict(ordinary, decision_maker="the course draft kernel"),
                             "recorder equals decider": dict(ordinary, recorded_by="Casey Human Owner"),
                             "a mission as decision source": dict(ordinary, decision_source="mission_directive"),
                             "an unknown key": dict(ordinary, may_publish=True)}.items():
            if not validate_authority(record, root=ROOT):
                errs.append("a degraded ordinary activation (%s) was NOT rejected" % name)
    # (6) the download content policy refuses by name
    bad_bytes = {
        "a Windows executable": b"MZ\x90\x00\x03\x00\x00\x00",
        "a zip archive": b"PK\x03\x04\x14\x00",
        "a NUL byte": b"x,y\n1,\x002\n",
        "a byte-order mark": b"\xef\xbb\xbfx,y\n1,2\n",
        "an http address": b"x <- read.csv('http://example.org/data.csv')\n",
        "a javascript scheme": b"see javascript:alert(1)\n",
        "a private label": b"# Answer key: 42\n",
        "a governance term": b"# model_drafted_under_approved_plan\n",
        "ragged CSV": b"a,b\n1,2,3\n",
    }
    for what, data in bad_bytes.items():
        name = "data.csv" if b"," in data and b"read.csv" not in data else "script.R"
        if not download_content_problems(data, name, "download"):
            errs.append("download content with %s was NOT rejected" % what)
    if download_content_problems(b"x,y\n1,2\n3,4\n", "data.csv", "download"):
        errs.append("a clean CSV download was rejected: %s" % download_content_problems(b"x,y\n1,2\n", "data.csv", "d"))
    # (7) CSV quoting under the standard dialect, parsed strictly: malformed quoting refuses by name, and every
    # well-formed quoting the dialect admits stays admitted (the bytes are measured as supplied, never repaired)
    malformed_csv = {
        "an unterminated quoted field in a one-column file": b'value\n"3\n',
        "a closing quote followed by other text": b'x,y\n"ab"c,2\n',
        "an unterminated quoted field before later rows": b'x,y\n1,"open\n2,3\n',
    }
    for what, data in malformed_csv.items():
        found = download_content_problems(data, "data.csv", "download")
        if not any("not well-formed CSV" in f for f in found):
            errs.append("a CSV download with %s was NOT rejected as malformed: %s" % (what, found))
    wellformed_csv = {
        "quoted commas": b'x,y\n"a,b",2\n',
        "escaped (doubled) quotes": b'x,y\n"he said ""hi""",2\n',
        "an embedded newline in a quoted field": b'x,y\n"line one\nline two",2\n',
        "CRLF line endings": b'x,y\r\n1,2\r\n3,4\r\n',
        "an embedded CRLF in a quoted field": b'x,y\r\n"a\r\nb",2\r\n',
        "no final line ending": b'x,y\n1,2',
    }
    for what, data in wellformed_csv.items():
        found = download_content_problems(data, "data.csv", "download")
        if found:
            errs.append("a well-formed CSV download with %s was rejected: %s" % (what, found))
    # (8) internal page links in a lab-bearing course close against its pages, by owner, not only by shape
    lab_led = (set(), {"unit-01", "unit-02"})
    mixed = ({"unit-01", "unit-02"}, {"unit-02"})
    partly_lab_led = ({"unit-01"}, {"unit-02"})
    dangling = [
        ("a lab page linking notes a lab-led course does not have", "labs/unit-01.qmd", lab_led,
         "[the notes](../notes/unit-01.qmd)"),
        ("a lab page linking the notes index of a course with no notes", "labs/unit-01.qmd", lab_led,
         "[notes](../notes/index.qmd)"),
        ("a lab page linking a missing sibling lab", "labs/unit-01.qmd", lab_led, "[Lab 3](unit-03.qmd)"),
        ("a lab page linking a missing lab by route", "labs/unit-02.qmd", lab_led, "[Lab 3](../labs/unit-03.qmd#go)"),
        ("a notes page linking a companion lab its unit does not have", "notes/unit-01.qmd", mixed,
         "[its lab](../labs/unit-01.qmd)"),
        ("a lab page linking notes of a unit that does not exist", "labs/unit-02.qmd", mixed,
         "[unit 3](../notes/unit-03.qmd)"),
        ("a notes page linking a lab-led unit as if it had notes", "notes/unit-01.qmd", partly_lab_led,
         "[unit 2](unit-02.qmd)"),
    ]
    for what, route, (notes_u, labs_u), link in dangling:
        if not page_link_problems("# Page\n\nSee %s now.\n" % link, route, notes_u, labs_u, route):
            errs.append("a dangling page link (%s) was NOT rejected" % what)
    admitted = [
        ("labs/unit-01.qmd", lab_led, "[Lab 2](unit-02.qmd), [its task](unit-02.qmd#task), [all labs](index.qmd), "
         "[the overview](../labs/index.qmd), [step one](#step-one), [home](../index.qmd), [syllabus](../syllabus.qmd), "
         "[schedule](../schedule.qmd), [resources](../resources/index.qmd), [the data](../downloads/unit-01/data.csv)"),
        ("notes/unit-02.qmd", mixed, "[the companion lab](../labs/unit-02.qmd#what-this-lab-is-for), "
         "[unit 1](unit-01.qmd), [the notes index](index.qmd), [the labs](../labs/index.qmd)"),
        ("labs/unit-02.qmd", mixed, "[the notes](../notes/unit-02.qmd#exact), [unit 1](../notes/unit-01.qmd), "
         "[the notes index](../notes/index.qmd)"),
        ("notes/unit-01.qmd", partly_lab_led, "[the lab-led unit](../labs/unit-02.qmd)"),
    ]
    for route, (notes_u, labs_u), links in admitted:
        found = page_link_problems("# Page\n\nSee %s now.\n" % links, route, notes_u, labs_u, route)
        if found:
            errs.append("valid page links on %s were rejected: %s" % (route, found[:3]))
    # (9) degraded copies of the ACTUAL committed owner activation are refused (in memory; nothing is written):
    # a non-human or self-recording decider, a flipped or missing grant flag, an unknown or missing key, another
    # decision source or status, a date that is impossible or precedes the proposal, and a capability bound to
    # a changed proposal digest or to another record
    if isinstance(activation, dict):
        grants = dict(activation.get("grants_no_authority") or {})
        capability = dict(activation.get("capability") or {})
        actual_degradations = {
            "a machine decider": dict(activation, decision_maker="the course draft kernel"),
            "a model decider": dict(activation, decision_maker="Claude assistant"),
            "recorder equals decider": dict(activation, recorded_by=activation.get("decision_maker")),
            "a flipped grant": dict(activation, grants_no_authority=dict(grants, course_plan_approval=True)),
            "a missing grant flag": dict(activation, grants_no_authority={k: v for k, v in grants.items()
                                                                          if k != "release"}),
            "an unknown key": dict(activation, may_publish=True),
            "a missing meaning": {k: v for k, v in activation.items() if k != "meaning"},
            "a mission as decision source": dict(activation, decision_source="mission_directive"),
            "a proposed status": dict(activation, status="proposed"),
            "a date before the proposal": dict(activation, activated_on="2026-09-24"),
            "an impossible date": dict(activation, activated_on="2026-02-30"),
            "a changed proposal digest": dict(activation, capability=dict(capability, sha256="0" * 64)),
            "a capability naming another record": dict(activation, capability=dict(
                capability, record="decisions/authoring/course_draft_default_epoch.2026-09-10.yml")),
            "a synthetic kind at the owner path": dict(activation, authority_kind="synthetic_evaluation"),
            "an unsafe authority id": dict(activation, authority_id="activation 2026"),
        }
        for name, record in actual_degradations.items():
            if not validate_authority(record, root=ROOT, expected_kind="ordinary_activation"):
                errs.append("a degraded copy of the committed owner activation (%s) was NOT rejected" % name)
    return errs


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--plan", help="a course_draft_plan YAML whose instructional_labs block to check")
    ap.add_argument("--bundle", help="a course_draft_bundle manifest carrying lab entries")
    ap.add_argument("--input-root", help="the root bundle sources resolve under")
    ap.add_argument("--authority", help="a course_draft_instructional_lab_authority record")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args(argv)
    errs = []
    if a.self_test:
        errs += self_test()
    if a.plan:
        errs += validate_lab_plan_block(load_record(a.plan))
    if a.bundle:
        errs += bundle_check.validate_bundle(bundle_check.load_manifest(a.bundle), input_root=a.input_root)
    if a.authority:
        errs += validate_authority(load_record(a.authority), root=ROOT)
    if not (a.self_test or a.plan or a.bundle or a.authority):
        errs.append("nothing to check: pass --plan, --bundle, --authority, or --self-test")
    print(CHECK_ID)
    for e in errs:
        print("  ERROR: %s" % e)
    print("RESULT: %d ERROR" % len(errs))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
