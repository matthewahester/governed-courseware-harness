#!/usr/bin/env python3
"""check:instructor_guide_projection — read-only structural check of ONE closed assessment metadata
projection (contract:instructor_guide_assessment_projection), the output of the trusted selective reader.

WHAT THIS CHECK IS FOR, PRECISELY. The reader (scripts/_ap_projection.py) is CONSTRUCTIVE, so a tenth field
cannot arrive through it. This check is the SECOND, independent statement of the same property, made against
the RECORD rather than against the code — because "the code cannot emit it" and "this artifact does not carry
it" are different claims, and an operation could in principle hand-assemble a projection record without going
through the reader at all. It therefore validates the ARTIFACT on its own terms.

It also carries the REQUIRED NEGATIVE TEST the model and the control both name in the same words: a
POISON-FIELD FIXTURE whose UNPROJECTED fields carry conspicuous answer-adjacent content, asserting the
reader's output contains no trace of it — plus a GUARD-LIVENESS negative, so the containment assertion cannot
pass against a guard that has become dead code. A selective reader without a poison-field test proves only
that it returns the right fields, never that it withholds the wrong ones.

It REUSES rather than re-implements: the closed field set and the reader itself from `_ap_projection`, and the
deny lexicon from the shared boundary core `_boundary_terms`. A second field list or a second leak lexicon
would be exactly the parallel divergent scanner the boundary model exists to forbid.

Evidence, not certification. It certifies nothing about the assessment any projection names. Exit 0 = clean.
Writes nothing.
"""
import glob
import os
import shutil
import sys
import tempfile

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _ap_projection as apx  # noqa: E402  the ONE closed field set + the ONE reader (no second copy)
from _boundary_terms import PRIVATE_FIELDS, path_leaks  # noqa: E402  the ONE deny lexicon

SCHEMA_TYPE = "instructor_guide_assessment_projection"
FIXDIR = os.path.join(ROOT, "examples", "instructor_guide_projection_fixtures")
# The ONE field designed to carry a private-workspace path on a private-surface document (OPERATING_RULES §7).
PATH_BEARING = "manifest_path"


def validate(path):
    """Validate one projection record. Returns a list of error strings (empty = clean)."""
    errs = []

    def err(msg):
        errs.append("%s: %s" % (os.path.basename(path), msg))

    try:
        with open(path, encoding="utf-8") as f:
            d = yaml.safe_load(f)
    except OSError as e:
        return ["%s: unreadable (%s)" % (os.path.basename(path), e)]
    except yaml.YAMLError as e:
        return ["%s: malformed YAML (%s)" % (os.path.basename(path), str(e).splitlines()[0])]
    if not isinstance(d, dict):
        return ["%s: not a mapping" % os.path.basename(path)]

    if d.get("schema_type") != SCHEMA_TYPE:
        err("schema_type must be %r (got %r)" % (SCHEMA_TYPE, d.get("schema_type")))

    reader = d.get("reader") or {}
    if not reader.get("module"):
        err("the record does not name the READER that produced it — a projection whose mechanism is unstated "
            "cannot claim the no-grant exemption, which attaches to the mechanism and never to an intention")
    declared = list(reader.get("closed_field_set") or [])
    if declared and tuple(declared) != apx.PROJECTED:
        err("the record's declared closed_field_set does not match the ONE canonical field set: %s"
            % sorted(set(declared) ^ set(apx.PROJECTED)))

    projected = d.get("projected")
    if projected is None or not isinstance(projected, list):
        err("missing `projected` list")
        return errs

    for i, rec in enumerate(projected):
        where = "projected[%d]" % i
        if not isinstance(rec, dict):
            err("%s is not a mapping" % where)
            continue
        # --- THE CLOSURE, asserted against the artifact ------------------------------------------
        extra = sorted(set(rec) - set(apx.PROJECTED))
        missing = sorted(set(apx.PROJECTED) - set(rec))
        if extra:
            err("%s carries field(s) OUTSIDE the closed projection: %s — a tenth field is a WIDER CLAIM about "
                "what may be carried out of a private artifact and belongs in policy:instructor_guide first"
                % (where, extra))
        if missing:
            err("%s omits projected field(s): %s — a projected field the source does not declare must be "
                "reported ABSENT (%r), never dropped, because a dropped field is indistinguishable from a "
                "field nobody looked for" % (where, missing, apx.ABSENT))
        # --- the deny side, from the SHARED core -------------------------------------------------
        for k in rec:
            if str(k).lower() in PRIVATE_FIELDS:
                err("%s carries a PRIVATE field name %r" % (where, k))
        for k, v in rec.items():
            if k == PATH_BEARING:
                continue        # the sanctioned by-path reference; the exemption is ONE field wide
            if isinstance(v, str) and path_leaks(v):
                err("%s field %r carries a private path %r — only %r may carry one"
                    % (where, k, v, PATH_BEARING))
            if isinstance(v, (list, dict)):
                err("%s field %r carries a non-scalar %s — the projection carries metadata, never structure "
                    "(this is what stops an `items` sequence arriving)" % (where, k, type(v).__name__))
        for forbidden in ("notes", "items", "scenarios"):
            if forbidden in rec:
                err("%s carries the excluded key %r — a manifest's free-text notes and item structure are "
                    "CONTENT, not metadata" % (where, forbidden))
        if rec.get("companion_exists") not in (True, False, apx.ABSENT):
            err("%s companion_exists must be a BOOLEAN (or %r) — it records THAT instructor-only material "
                "exists, never any part of it" % (where, apx.ABSENT))

    # --- absence must be explained, not merely present -------------------------------------------
    absent_declared = {a.get("field") for a in (d.get("absent_fields") or []) if isinstance(a, dict)}
    for a in (d.get("absent_fields") or []):
        if not isinstance(a, dict) or not str(a.get("reason") or "").strip():
            err("an absent_fields entry carries no reason — absence is DATA and an unexplained absence is "
                "indistinguishable from an omission")
    for rec in projected:
        if not isinstance(rec, dict):
            continue
        for f in apx.PROJECTED:
            if rec.get(f) == apx.ABSENT and f not in absent_declared:
                err("field %r is reported ABSENT in a projected record but absent_fields does not explain why" % f)

    if not str(d.get("non_claim") or "").strip():
        err("missing non_claim — a projection records THAT an artifact exists and does not prove it correct, "
            "appropriate, or accepted, and a declared band is what a manifest declares")
    return errs


# ============================ self-test =========================================================
def self_test():
    """The reader's own self-test (containment + guard liveness) PLUS the record-level fixtures."""
    errs = list(apx.self_test())

    # A record built by the real reader from the poison fixture must validate clean AND carry no poison.
    poison = os.path.join(FIXDIR, "manifest_poison_field.bad.yml")
    clean = os.path.join(FIXDIR, "manifest_clean.yml")
    if not os.path.exists(poison) or not os.path.exists(clean):
        errs.append("the REQUIRED poison-field fixture corpus is absent from %s" % FIXDIR)
        return errs
    try:
        rec = apx.project_many([(clean, "bank/manifests/synthetic_clean.yml"),
                                (poison, "bank/manifests/synthetic_poison.yml")])
    except apx.ProjectionError as e:
        errs.append("the reader failed to build a projection record from the fixtures: %s" % e)
        return errs
    blob = yaml.safe_dump(rec, sort_keys=True)
    if apx.POISON_TOKEN in blob:
        errs.append("POISON LEAK: an unprojected answer-adjacent token reached the projection RECORD")
    # validate the built record through this checker by a round trip on disk. The round-trip file lives in a
    # temporary directory of its own (under the process temp area; the suite runner gives every tool one),
    # NEVER under FIXDIR: until 2026-09-19 it was written and removed inside the tracked fixture tree, and a
    # tree-hashing validator running beside this self-test could observe that instant as drift
    # (CURR-SUITE-STATE-ISOLATION-V01-001). `validate` reads the file by path and names it by basename only,
    # so where it lives changes nothing about what is checked.
    tmpdir = tempfile.mkdtemp(prefix="igproj-selftest-")
    tmp = os.path.join(tmpdir, "_selftest_projection.yml")
    try:
        with open(tmp, "w", encoding="utf-8", newline="\n") as f:
            yaml.safe_dump(rec, f, sort_keys=True, allow_unicode=True)
        found = validate(tmp)
        if found:
            errs.append("a projection built by the real reader was rejected by this checker: %s" % found)
    except OSError as e:
        errs.append("self-test could not round-trip the built projection (%s)" % e)
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)

    # --- record-level bad fixtures, each proving ONE defect, each for the RIGHT reason ------------
    bad = sorted(glob.glob(os.path.join(FIXDIR, "projection_*.bad.yml")))
    if not bad:
        errs.append("self-test found no record-level projection bad fixtures")
    for p in bad:
        b = os.path.basename(p)
        found = validate(p)
        if not found:
            errs.append("bad projection fixture %s was NOT rejected" % b)
            continue
        try:
            d = yaml.safe_load(open(p, encoding="utf-8")) or {}
        except yaml.YAMLError:
            d = {}
        want = str(d.get("expect_error_contains") or "").strip()
        if not want:
            errs.append("bad fixture %s declares no expect_error_contains — a fixture that does not say WHICH "
                        "defect it proves cannot detect a checker that drifted" % b)
        elif not any(want in e for e in found):
            errs.append("bad fixture %s was rejected, but for the wrong reason: expected %r; got %r"
                        % (b, want, found))
    return errs


def main(argv):
    import argparse
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--projection")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args(argv)
    errs = []
    if a.self_test:
        errs += self_test()
    elif a.projection:
        errs += validate(a.projection)
    else:
        errs += self_test()
    print("check:instructor_guide_projection")
    for e in errs:
        print("  ERROR:", e)
    print("RESULT: %d ERROR" % len(errs))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
