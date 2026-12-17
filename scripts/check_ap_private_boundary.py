#!/usr/bin/env python3
"""curriculum-agent-v3 — read-only PRIVATE-boundary check over Assessment-Production artifacts. Boundary
evidence, not authority. Exit 0 = clean. Writes nothing; inspects NO real private content (synthetic fixtures).

It REUSES the ONE shared boundary core (scripts/_boundary_terms.py) — the same lexicons + surface_decision the
public leak scan uses — so there is NO AP-only competing boundary taxonomy. It verifies: the AP tree stays off
every public/render/export surface (a private artifact on such a path is a leak); a student draft is KEY-FREE
(no answer key, correct answer, worked solution, rubric, point value, due date, secure variant, or LMS
mechanic); and an unverified answer is HELD (accounting), never EMITTED into the draft. Self-tests over
examples/assessment_production_fixtures/ (schema_type: ap_private_artifact).
"""
import glob
import os
import re
import sys

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _boundary_terms import (CONTENT_LEAKS, PRIVATE_FIELDS,  # noqa: E402  the ONE shared core (no AP-only taxonomy)
                             on_public_render_surface)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIXDIR = os.path.join(ROOT, "examples", "assessment_production_fixtures")
CHECK_KEY = "ap_private_boundary"
SCHEMA = "ap_private_artifact"
# an EMITTED computed answer value on a student draft (an unverified answer must be HELD, not emitted).
EMITTED_ANSWER_FIELDS = {"answer", "answers", "final_answer", "model_answer", "model_answers",
                         "expected_result", "expected_results", "computed_answer", "computed_value"}
# a STUDENT DRAFT is key-free: ANY answer / solution / key / rubric / scoring / marks / secure / LMS field name
# (matched by stem, so a spelling not in the exact lexicon still fails closed). Complements PRIVATE_FIELDS.
DRAFT_FORBIDDEN_KEY_RE = re.compile(
    r"(answer_key|answer_keys|correct_answer|worked_solution|solutions?|\bkeys?\b|rubric|scoring|grading|"
    r"grade_scheme|mark_scheme|marking|\bmarks?\b|criteri|weights?|point_value|points_per|secure_variant|"
    r"secure_exam|due_date|\blms\b|canvas|blackboard|moodle|submission_url|assignment_url|gradebook)", re.I)
# fields inside a held_answers entry that would EMIT the held value (a held answer records ref + reason only).
HELD_VALUE_FIELDS = ("value", "answer", "solution", "model_answer", "computed_value", "key")


def _load(p):
    with open(p, encoding="utf-8") as f:
        return yaml.safe_load(f)


def _keys(node):
    out = []
    if isinstance(node, dict):
        for k, v in node.items():
            out.append(str(k))
            out += _keys(v)
    elif isinstance(node, list):
        for v in node:
            out += _keys(v)
    return out


def _strings(node):
    out = []
    if isinstance(node, dict):
        for v in node.values():
            out += _strings(v)
    elif isinstance(node, list):
        for v in node:
            out += _strings(v)
    elif isinstance(node, str):
        out.append(node)
    return out


def validate(d):
    errs = []
    kind = str(d.get("artifact_kind") or "").strip().lower()
    surface = str(d.get("surface") or "").strip().lower()

    # (1) the AP artifact must sit on the PRIVATE surface (never public)
    if surface and surface != "private":
        errs.append("AP artifact on a non-private surface %r — the AP tree is private by construction" % d.get("surface"))
    # a package must be render_excluded
    if kind in ("private_package", "package") and not (d.get("render_excluded") in (True, "true", "yes", 1)):
        errs.append("AP package is not render_excluded — the whole tree must be excluded from every render/export allow-list")

    # (2) no AP path on a public/render/export surface — a private artifact there is a leak (shared detector,
    # segment-based so a repo-root docs/ or _book/ is caught while a private course_build/ root is not)
    for pth in (d.get("paths") or []):
        if on_public_render_surface(pth):
            errs.append("AP (private) artifact on a public/render/export path: %r" % pth)

    # (3) content leaks (student draft KEY-FREE) — reuse the shared PRIVATE_FIELDS + CONTENT_LEAKS lexicons,
    # PLUS a stem regex so an answer/rubric/scoring/LMS field name not in the exact lexicon still fails closed.
    content = d.get("content") or {}
    for fk in _keys(content):
        fkl = fk.lower()
        if fkl in EMITTED_ANSWER_FIELDS:
            errs.append("an answer is EMITTED into the student draft (field %s) — an unverified answer must be "
                        "HELD with a reason, not emitted" % fk)
        elif fkl in PRIVATE_FIELDS or DRAFT_FORBIDDEN_KEY_RE.search(fk):
            errs.append("private-content field in an AP-core student draft: %s (key/answer/rubric/scoring/"
                        "point/date/secure/LMS)" % fk)
    for s in _strings(content):
        low = s.lower()
        for term in CONTENT_LEAKS:
            if term in low:
                errs.append("graded-content leak in an AP student draft: %r" % term)

    # (4) a held answer records ref + reason ONLY — reason-coded (never silent) and never emits the value
    for h in (d.get("held_answers") or []):
        if not isinstance(h, dict):
            continue
        if not str(h.get("reason") or "").strip():
            errs.append("a held answer carries no reason (held answers are reason-coded, never silent)")
        for vf in HELD_VALUE_FIELDS:
            if str(h.get(vf) or "").strip():
                errs.append("a held answer EMITS its value (field %s) — a held answer records ref + reason "
                            "only, never the value" % vf)
    return errs


def self_test():
    errs = []
    fx = [p for p in sorted(glob.glob(os.path.join(FIXDIR, "*.yml")))
          if (_load(p) or {}).get("schema_type") == SCHEMA]
    if not fx:
        return ["self-test found no ap_private_artifact fixtures"]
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
            errs.append("clean fixture %s falsely flagged: %s" % (b, e))
    return errs


def main(argv):
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--path")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args(argv)
    print("check:ap_private_boundary (AP tree private + key-free; reuses the shared boundary core)")
    errs = validate(_load(a.path)) if a.path else self_test()
    for e in errs:
        print("  ERROR:", e)
    print("RESULT: %d ERROR" % len(errs))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
