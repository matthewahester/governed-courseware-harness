#!/usr/bin/env python3
"""curriculum-agent-v3 — read-only check of the STUDENT-FINAL candidate boundary (Tranche 5C2a). Evidence,
not authority. Exit 0 = clean. Writes nothing; executes nothing; inspects NO real assessment content
(synthetic, private-safe fixtures only).

A student-final candidate holds STUDENT-FACING material ONLY. This check reconciles a declared candidate and
fails closed on: a key / solution / rubric-internal / verification-evidence / instructor-note / secure-metadata
/ draft-only marking inside the student package; visible scoring without an authorized rubric/scoring basis;
due-date / submission-mechanics / gradebook / authoritative-LMS content inferred into the package; mixed
student-facing + instructor-only ownership; a produced student artifact omitted from the manifest; and
private-content read inferred from the student-final (write) grant (read != write). It REUSES the shared boundary
lexicon (`_boundary_terms.py`) — carving out only the fields a student legitimately sees (item stems/prompts/
options) and the separately-handled scoring/LMS fields — so there is no AP-only competing taxonomy. It certifies
no assessment validity, difficulty, accessibility, or release.

Self-tests over examples/secure_delivery_fixtures/ (schema_type: student_final_case).
"""
import glob
import os
import re
import sys

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _boundary_terms import (HIGH_CONFIDENCE_LEAKS, PRIVATE_FIELDS,  # noqa: E402  the SHARED boundary core
                             on_public_render_surface, surface_decision)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIXDIR = os.path.join(ROOT, "examples", "secure_delivery_fixtures")
CHECK_KEY = "student_final_boundary"
SCHEMA = "student_final_case"
REQUIRED_OP = "student_final_preparation"

# fields a STUDENT legitimately sees — carved OUT of the forbidden scan (the student package IS the stems/prompts)
STUDENT_FACING_OK = {"item_text", "item_stem", "stem", "stems", "options", "distractors", "prompt", "prompts",
                     "question", "questions"}
# visible point values / scoring labels: conditionally allowed (only with an authorized rubric/scoring basis)
SCORING_FIELDS = {"points", "point_value", "point_values", "points_per_item", "score", "scores", "marks"}
# due dates / submission mechanics / gradebook / authoritative LMS config: never INFERRED into the student package
LMS_DATE_FIELDS = {"due_date", "due_dates", "submission_url", "submission_contract", "assignment_url",
                   "gradebook_sync", "lms_id", "lms_url", "lms_assignment_id", "canvas_id", "blackboard_id",
                   "moodle_id"}
# instructor-only / evidence / draft markers not present in the shared PRIVATE_FIELDS lexicon
STUDENT_FORBIDDEN_EXTRA = {"instructor_notes", "instructor_note", "teacher_notes", "grading_notes",
                           "verification_record", "verification_records", "verification_evidence",
                           "draft_only", "draft_marking", "watermark", "secure_metadata", "solution_steps",
                           "answer_explanation"}
# what may NEVER appear in the student package (derived from the SHARED lexicon; scoring/LMS/student-facing carved out)
CONTENT_FORBIDDEN = (set(PRIVATE_FIELDS) | STUDENT_FORBIDDEN_EXTRA) - STUDENT_FACING_OK - SCORING_FIELDS - LMS_DATE_FIELDS
# the student package is an ALLOW-LISTED student-facing shape: any field NOT in this set (and not already caught
# by the categorized scans below) is refused DEFAULT-DENY — so a bare answer-carrying field the denylist never
# enumerated (answer / correct_option / correct_choice / key_letter / solution_note ...) cannot slip through.
STUDENT_PACKAGE_ALLOWED = {
    "title", "section", "sections", "heading", "instructions", "instruction", "note_to_students",
    "items", "item", "item_id", "id", "number", "label",
    "prompt", "prompts", "stem", "stems", "question", "questions", "options", "distractors", "choices",
    "choice", "parts", "part", "figure", "figures", "image", "images", "table", "tables", "passage",
    "context", "caption", "blank", "response_area",
} | SCORING_FIELDS  # visible scoring fields are permitted here but GATED by the scoring-authorization rule below
# unambiguous draft/instructor value markers scanned in the package's string values. Includes the private-review
# draft CHROME the assessment_pdf_style renderer emits (scripts/_pdf_render.py default draft_marking = "PRIVATE
# REVIEW DRAFT") so a private-review draft's chrome copied into a student package as TEXT is caught — a
# private-review draft is never a student-final candidate ([[secure-delivery-model]] / [[assessment-pdf-style-model]]).
DRAFT_VALUE_MARKERS = ("do not distribute", "draft only", "draft — do not", "draft - do not",
                       "instructor copy", "not for distribution", "for grading only", "grading copy",
                       "private review draft", "draft watermark")


def _load(p):
    with open(p, encoding="utf-8") as f:
        return yaml.safe_load(f)


def _s(v):
    return str(v if v is not None else "").strip()


def _truthy(v):
    return v is True or _s(v).lower() in ("true", "yes", "1")


def _substantive(v, min_len=12, min_words=3):
    t = _s(v)
    if len(t) < min_len or t.startswith("<"):
        return False
    return len({w for w in re.split(r"\W+", t.lower()) if w}) >= min_words


def _flatten(node):
    ks, vs = [], []
    if isinstance(node, dict):
        for k, v in node.items():
            ks.append(str(k))
            k2, v2 = _flatten(v)
            ks += k2
            vs += v2
    elif isinstance(node, list):
        for v in node:
            k2, v2 = _flatten(v)
            ks += k2
            vs += v2
    elif node is not None:
        vs.append(str(node))
    return ks, vs


def validate(d):
    errs = []
    grant = d.get("operation_grant") or {}
    gop = _s(grant.get("operation")).lower()

    # (1) student-final work requires its named grant
    if gop != REQUIRED_OP:
        errs.append("student-final work without its named %s grant (grant operation %r)" % (REQUIRED_OP, grant.get("operation")))

    # (2) PRIVATE staging boundary — off every public/render/export surface
    surf = _s(d.get("surface")).lower()
    if surf and surf != "private":
        errs.append("student-final candidate on a non-private surface %r — it is staged PRIVATELY until delivery + release" % d.get("surface"))
    for pth in (d.get("paths") or []):
        if on_public_render_surface(pth):
            errs.append("student-final candidate on a public/render/export surface: %r" % pth)

    # (3) the student package holds student-facing content ONLY
    pkg = d.get("student_package")
    keys, vals = _flatten(pkg if pkg is not None else {})
    lk = {k.lower() for k in keys}
    for f in sorted(lk & CONTENT_FORBIDDEN):
        errs.append("the student package carries instructor-only/private content (field %r) — the student "
                    "candidate holds student-facing material ONLY (no key/solution/rubric-internal/verification/"
                    "instructor-note/secure-metadata/draft marking)" % f)
    for f in sorted(lk & LMS_DATE_FIELDS):
        errs.append("due date / submission mechanics / gradebook / authoritative LMS configuration inferred into "
                    "the student package (field %r) — the LMS stays authoritative; it is not inferred here" % f)
    # ALLOW-LIST default-deny: any package field outside the student-facing allow-list AND not already flagged by
    # a categorized scan is refused (a bare answer value under such a field is otherwise unflaggable by phrase).
    for f in sorted(lk - STUDENT_PACKAGE_ALLOWED - CONTENT_FORBIDDEN - LMS_DATE_FIELDS):
        errs.append("the student package carries a non-student-facing field %r — the student candidate is an "
                    "allow-listed student-facing shape (an answer/solution/marker field outside stems/prompts/"
                    "options/authorized-scoring is refused)" % f)
    low_vals = [v.lower() for v in vals]
    for phrase in tuple(HIGH_CONFIDENCE_LEAKS) + DRAFT_VALUE_MARKERS:
        if any(phrase in v for v in low_vals):
            errs.append("the student package value carries private/instructor/draft content (%r) — student-facing only" % phrase)
    # a bare standalone draft watermark value (e.g. "DRAFT") — EXACT match so legitimate prose ("first draft") is not flagged
    if any(v.strip() == "draft" for v in low_vals):
        errs.append("the student package carries a bare draft watermark value ('draft') — a private-review draft is not a student-final candidate")

    # (4) visible scoring only with an authorized rubric/scoring basis
    scoring_present = bool(lk & SCORING_FIELDS) or _truthy(d.get("visible_scoring"))
    if scoring_present and not _substantive(d.get("scoring_authorization")):
        errs.append("visible scoring values without the applicable authorized rubric/scoring basis — a point "
                    "value / scoring label appears ONLY when explicitly authorized and rubric/scoring-backed")

    # (5) a single artifact may not mix student-facing and instructor-only ownership
    own = d.get("ownership")
    owners = own if isinstance(own, list) else [own]
    owners = [_s(o).lower() for o in owners if _s(o)]
    if any("instructor" in o for o in owners) or "mixed" in owners:
        errs.append("mixed student-facing and instructor-only ownership in one artifact (ownership=%r) — a student candidate is student-facing only" % own)

    # (6) the manifest omits no produced artifact
    inv = {_s(x) for x in (d.get("manifest_inventory") or []) if _s(x)}
    for a in [_s(x) for x in (d.get("produced_artifacts") or []) if _s(x)]:
        if a not in inv:
            errs.append("a produced student artifact %r is omitted from the manifest inventory (no produced artifact may be omitted)" % a)

    # (7) read != write — private-content read never inferred from the student-final (write) grant (shared core)
    reads = [r for r in (d.get("reads_private_material") or []) if _s(r)]
    if reads:
        acc = d.get("access_grant") or {}
        read_granted = _s(acc.get("read_permission")).lower() == "granted"
        decision = surface_decision("private", "produce_private", content_class="private", private_read_grant=read_granted)
        if not read_granted or decision != "allow":
            errs.append("private-content read inferred from the student-final (write) grant — no separate access "
                        "grant (read != write); surface_decision returned %r" % decision)
    return errs


def self_test():
    errs = []
    fx = [p for p in sorted(glob.glob(os.path.join(FIXDIR, "*.yml")))
          if (_load(p) or {}).get("schema_type") == SCHEMA]
    if not fx:
        return ["self-test found no student_final_case fixtures"]
    for p in fx:
        d = _load(p)
        e = validate(d)
        b = os.path.basename(p)
        bad = CHECK_KEY in (d.get("bad_for") or [])
        want = d.get("expect_error_contains")
        if bad and not e:
            errs.append("bad fixture %s produced no ERROR" % b)
        if bad and want and not any(want in x for x in e):
            errs.append("bad fixture %s did not raise the expected error containing %r (errors=%s)" % (b, want, e))
        if not bad and e:
            errs.append("clean fixture %s rejected: %s" % (b, e))
    return errs


def main(argv):
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--path")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args(argv)
    print("check:student_final_boundary (student-facing content only; scoring authorized; no LMS/date inference)")
    errs = validate(_load(a.path)) if a.path else self_test()
    for e in errs:
        print("  ERROR:", e)
    print("RESULT: %d ERROR" % len(errs))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
