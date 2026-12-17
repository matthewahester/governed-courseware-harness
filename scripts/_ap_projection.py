#!/usr/bin/env python3
"""curriculum-agent-v3 — the TRUSTED SELECTIVE READER for the closed assessment metadata projection.

This is the ONLY permitted runtime path from an Instructor Guide operation to a private assessment manifest.
It is a shared core (like scripts/_boundary_terms.py and scripts/_pdf_render.py), not a check: it carries no
canonical record of its own and is validated by check:instructor_guide_projection.

WHY A COMPONENT AND NOT A DISCIPLINE. policy:instructor_guide makes the point exactly: "open the file and then
take only nine fields" is a DISCIPLINE, and a discipline is not a boundary. The no-grant permission for a
key-selective read attaches to the MECHANISM, never to an operation's good intentions. So this module is
written so that returning a tenth field is not a policy violation but an IMPOSSIBILITY:

  1. CONSTRUCTIVE, NOT FILTRATIVE. `project()` builds a FRESH dict keyed by the frozen PROJECTED tuple and
     copies scalars in one at a time through the frozen _SOURCE_KEYS map. The parsed source mapping is never
     returned, never spread, never `dict(**src)`-ed, never `update()`-ed, and its keys are never iterated. A
     key absent from PROJECTED has NO CODE PATH to the output. A filter would answer "we removed the private
     fields we knew about"; construction answers "the private fields were never in the object" — and only the
     second survives a new key appearing upstream in a manifest nobody re-read.
  2. SCALAR-ONLY. Every copied value must be str/int/float/bool/None. A list or mapping is REFUSED, not
     flattened, so an `items` sequence cannot arrive even if _SOURCE_KEYS were widened by accident.
  3. THE EXCLUDED REGIONS ARE SCRUBBED AT LOAD. Belt-and-braces ON TOP of (1), never instead of it: the
     content-bearing keys are dropped from the parsed mapping immediately, before any other code runs.
  4. POST-HOC ADVERSARIAL GUARD, REUSING THE SHARED CORE. Before returning, the output is re-checked against
     PRIVATE_FIELDS and the private-path scan from the ONE shared boundary core — never a second lexicon.

THE ONE NARROW EXEMPTION, STATED RATHER THAN HIDDEN. `manifest_path` legitimately carries a private-workspace
path (e.g. "bank/manifests/..."), which the private-path scan would otherwise flag. That is the whole point of
the field: naming a graded artifact BY PATH on a PRIVATE-surface document is the sanctioned bind-do-not-absorb
form (OPERATING_RULES §7). The exemption is scoped to that ONE field name, applies to no other field, and is
implemented by exempting the field rather than by weakening the scan — a scan quietly relaxed for convenience
protects nothing.

It reads nine keys. It does not read the file's meaning. A manifest's free-text `notes` describes what an item
does and is therefore CONTENT: it may never reach a guide, a finding, a question, or a log line.
"""
import os
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
# The ONE deny lexicon and the ONE private-path scan, both from the shared boundary core — never a second,
# parallel scanner. `path_leaks` is used rather than polish_page_anatomy.is_private_path deliberately: the
# latter reads polish_engine.PRIVATE_MARKERS, which is the narrow WRITE-TARGET marker set (`_key.`, `/holds/`,
# `/assessment_production/`, `_secure`, `/lms/`) and does NOT contain `bank/`. For a projection guard the
# stricter, wider boundary lexicon (PRIVATE_PATHS + PRIVATE_SEGMENTS) is the correct one; using the write
# marker set here would have let an item-bank path through a field that is not supposed to carry one.
from _boundary_terms import PRIVATE_FIELDS, path_leaks  # noqa: E402


class ProjectionError(Exception):
    """Any fail-closed violation of the closed projection (non-projected field, non-scalar value, leak)."""


# --- THE CLOSED FIELD SET (policy:instructor_guide; template_profile ...assessment_projection) -------------
# FROZEN. A tenth field is not a feature but a WIDER CLAIM about what may be carried out of a private
# artifact, and it belongs in the CONTROL before it belongs here.
PROJECTED = ("assessment_ref", "manifest_path", "assessment_type", "slot", "week",
             "declared_minutes", "declared_band", "companion_exists", "workflow_status")

# The sentinel for a projected field the source does not carry as a STRUCTURED declaration. Absence is DATA
# (docs/instructor-guide-model.md §4); it is never estimated and never parsed out of prose.
ABSENT = "not_declared"

# FROZEN source-key map: projected_field -> the manifest's own structured key. A projected field with no entry
# here is not obtainable from a manifest at all and is reported ABSENT. `manifest_path` is supplied by the
# CALLER (it is a fact about where the file is, not a field inside it).
_SOURCE_KEYS = {
    "assessment_ref": "assessment_id",
    "assessment_type": "assessment_type",
    "slot": "exit_ticket_slot",
    "week": "week",
    "companion_exists": "include_key",     # a BOOLEAN — that instructor-only key material is built for this
                                           # artifact, never any part of it
}

# Projected fields with no structured source in the corpus this family reads, and the reason each is absent.
# Recorded rather than quietly worked around: the field set declares what a guide MAY carry, not what a given
# corpus happens to supply.
_ABSENCE_REASONS = {
    "declared_minutes": ("the manifest declares no structured minutes field; the only pacing figures live in "
                         "free-text prose the projection excludes as CONTENT, so a number is not lifted out "
                         "of it. Making this obtainable is an UPSTREAM change to the manifest schema."),
    "declared_band": ("the manifest declares no structured band field, and the band thresholds themselves are "
                      "defined nowhere authoritative. A parsed sentence must not be made to look declared by "
                      "wearing a projection field's name."),
    "workflow_status": ("the manifest declares no structured workflow_status field; the gate_status of this "
                        "artifact is not recorded in the recipe."),
}

# Keys that are CONTENT, not metadata, and are scrubbed from the parsed mapping at load (see docstring (3)).
_CONTENT_KEYS = ("notes", "items", "scenarios", "key", "keys", "answer_key", "solution", "solutions", "rubric")

# The ONE field whose value is a private-workspace path BY DESIGN (see docstring). Nothing else is exempt.
_PATH_BEARING_FIELD = "manifest_path"


def _scalar(value, field):
    """Accept only a scalar. A list or mapping is REFUSED, never flattened — that refusal is what stops an
    `items` sequence or a nested block from arriving through a widened source map."""
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    raise ProjectionError("projected field %r would carry a non-scalar %s — refused (the projection carries "
                          "metadata, never structure)" % (field, type(value).__name__))


def _scrub(src):
    """Drop the content-bearing keys from the parsed mapping immediately at load. Belt-and-braces ON TOP of
    constructive projection, never instead of it: even an accidental later reference cannot reach them."""
    return {k: v for k, v in src.items() if str(k).lower() not in _CONTENT_KEYS}


def _leaks(record):
    """Re-check the BUILT record against the shared boundary core: a private field NAME anywhere, or a private
    PATH string in any field other than the one designed to carry one."""
    hits = [k for k in record if str(k).lower() in PRIVATE_FIELDS]
    for field, value in record.items():
        if field == _PATH_BEARING_FIELD:
            continue        # the sanctioned by-path reference on a private-surface document; see the docstring
        if isinstance(value, str) and path_leaks(value):
            hits.append("%s -> %s (private path)" % (field, value))
    return sorted(set(hits))


def project(manifest_abspath, manifest_path_ref):
    """Project ONE assessment manifest into the closed nine-field record.

    `manifest_path_ref` is the path AS THE GUIDE SHOULD NAME IT (workspace-relative), supplied by the caller
    rather than reconstructed here, so an absolute machine path never reaches a guide.

    Returns a dict whose key set is EXACTLY `PROJECTED`. Raises ProjectionError on any refusal.
    """
    try:
        with open(manifest_abspath, encoding="utf-8") as f:
            raw = yaml.safe_load(f)
    except OSError as e:
        raise ProjectionError("assessment manifest unreadable: %s (%s)" % (manifest_path_ref, e))
    except yaml.YAMLError as e:
        raise ProjectionError("assessment manifest malformed: %s (%s)" % (manifest_path_ref, str(e).splitlines()[0]))
    if not isinstance(raw, dict):
        raise ProjectionError("assessment manifest is not a mapping: %s" % manifest_path_ref)
    src = _scrub(raw)

    # --- CONSTRUCTION. The output is built from the FROZEN tuple, not from the source. -------------------
    out = {}
    for field in PROJECTED:
        if field == _PATH_BEARING_FIELD:
            out[field] = str(manifest_path_ref)
            continue
        source_key = _SOURCE_KEYS.get(field)
        if source_key is None:
            out[field] = ABSENT                      # declared but not obtainable — absence is DATA
            continue
        if source_key not in src:
            out[field] = ABSENT
            continue
        out[field] = _scalar(src[source_key], field)

    # `companion_exists` is a BOOLEAN by contract: that instructor-only material exists, never any part of it.
    if out["companion_exists"] is not ABSENT:
        out["companion_exists"] = bool(out["companion_exists"])

    # --- STRUCTURAL ASSERTIONS + POST-HOC GUARD ---------------------------------------------------------
    if set(out) != set(PROJECTED):
        raise ProjectionError("projection key set drifted from the closed field set: %s" % sorted(set(out) ^ set(PROJECTED)))
    for forbidden in ("notes", "items"):
        if forbidden in out:
            raise ProjectionError("projection carries the excluded key %r — CONTENT may never be projected" % forbidden)
    hits = _leaks(out)
    if hits:
        raise ProjectionError("projection would leak private material: %s" % "; ".join(hits))
    return out


def absent_fields(record):
    """The projected fields reported ABSENT in one record, each with the reason it is unobtainable."""
    return [{"field": f, "reason": _ABSENCE_REASONS.get(f, "the source declares no structured value")}
            for f in PROJECTED if record.get(f) == ABSENT]


def project_many(entries):
    """Project several manifests. `entries` is an ordered sequence of (abspath, path_ref).

    Returns a contract:instructor_guide_assessment_projection record body.
    """
    projected = [project(ap, ref) for ap, ref in entries]
    absent = {}
    for rec in projected:
        for a in absent_fields(rec):
            absent[a["field"]] = a["reason"]
    return {
        "schema_type": "instructor_guide_assessment_projection",
        "reader": {"module": "scripts/_ap_projection.py", "closed_field_set": list(PROJECTED),
                   "construction": "constructive (fresh record keyed by the frozen field tuple), never filtrative",
                   "scalar_only": True,
                   "deny_side": "PRIVATE_FIELDS + the private-path scan from the ONE shared boundary core",
                   "path_bearing_field_exempt_from_the_path_scan": _PATH_BEARING_FIELD},
        "source_manifest_paths": [ref for _, ref in entries],
        "projected": projected,
        "absent_fields": [{"field": f, "reason": r} for f, r in sorted(absent.items())],
        "non_claim": ("A projection records THAT an artifact exists, WHERE, in WHAT role and slot, at WHAT "
                      "declared length where a structured declaration exists, and at WHAT workflow status. It "
                      "does not prove the artifact is correct, appropriate, or accepted, and a declared band "
                      "is what a manifest declares — reporting it is not predicting it."),
    }


# ============================ self-test (check:instructor_guide_projection's runtime half) ================
FIXDIR = os.path.join(ROOT, "examples", "instructor_guide_projection_fixtures")
POISON_TOKEN = "SYNTHETIC-POISON"


def self_test():
    """Positive containment + the REQUIRED poison-field negative + guard liveness. Returns a list of errors."""
    errs = []
    clean = os.path.join(FIXDIR, "manifest_clean.yml")
    poison = os.path.join(FIXDIR, "manifest_poison_field.bad.yml")

    # --- P: the clean fixture projects to EXACTLY the closed field set -----------------------------------
    try:
        rec = project(clean, "bank/manifests/synthetic_wednesday_exit_ticket.yml")
        if set(rec) != set(PROJECTED):
            errs.append("clean fixture key set != PROJECTED: %s" % sorted(set(rec) ^ set(PROJECTED)))
        if rec.get("declared_minutes") != ABSENT or rec.get("declared_band") != ABSENT:
            errs.append("declared_minutes/declared_band must be ABSENT (no structured source)")
        if rec.get("companion_exists") is not True:
            errs.append("companion_exists must project True from the fixture's include_key")
    except ProjectionError as e:
        errs.append("clean fixture failed to project: %s" % e)

    # --- P (load-bearing): the POISON fixture projects CLEANLY and carries no trace of the poison ---------
    # It must NOT raise. A poison manifest projecting cleanly is the honest outcome: the reader is
    # constructive, so the poison never entered the object and there is nothing to reject.
    try:
        rec = project(poison, "bank/manifests/synthetic_poison.yml")
        if set(rec) != set(PROJECTED):
            errs.append("poison fixture key set != PROJECTED: %s" % sorted(set(rec) ^ set(PROJECTED)))
        blob = yaml.safe_dump(rec, sort_keys=True)
        if POISON_TOKEN in blob:
            errs.append("POISON LEAK: the projection carries unprojected answer-adjacent content")
        for k in ("notes", "items", "answer_key", "rubric", "solutions"):
            if k in rec:
                errs.append("POISON LEAK: excluded key %r reached the projection" % k)
    except ProjectionError as e:
        errs.append("poison fixture must project cleanly (constructive reader), but raised: %s" % e)

    # --- N: GUARD LIVENESS. Without this, the containment assertion could pass against dead code. --------
    live = _leaks({"assessment_ref": "x", "rubric": "anything", "manifest_path": "bank/manifests/x.yml"})
    if not any("rubric" in h for h in live):
        errs.append("guard liveness: _leaks did not flag an injected PRIVATE_FIELDS key — the post-hoc guard is dead")
    live2 = _leaks({"assessment_ref": "bank/manifests/x.yml", "manifest_path": "bank/manifests/x.yml"})
    if not any("assessment_ref" in h for h in live2):
        errs.append("guard liveness: _leaks did not flag a private path in a NON-exempt field")
    if _leaks({"manifest_path": "bank/manifests/x.yml"}):
        errs.append("the manifest_path exemption is not in force — the sanctioned by-path reference was refused")

    # --- N: a non-scalar value is REFUSED, never flattened ----------------------------------------------
    try:
        _scalar(["a", "b"], "assessment_ref")
        errs.append("a non-scalar value was accepted — `items` could arrive through a widened source map")
    except ProjectionError:
        pass

    # --- N: a manifest whose projected value is a list fails closed end to end ---------------------------
    nonscalar = os.path.join(FIXDIR, "manifest_nonscalar.bad.yml")
    if os.path.exists(nonscalar):
        try:
            project(nonscalar, "bank/manifests/synthetic_nonscalar.yml")
            errs.append("the non-scalar fixture projected instead of failing closed")
        except ProjectionError:
            pass

    # --- N: the field set is FROZEN in code, not merely documented ---------------------------------------
    if len(PROJECTED) != 9 or len(set(PROJECTED)) != 9:
        errs.append("PROJECTED is not the closed nine-field set")
    return errs


if __name__ == "__main__":
    problems = self_test()
    print("_ap_projection self-test (trusted selective reader; closed field set + poison-field negative)")
    for p in problems:
        print("  ERROR:", p)
    print("RESULT: %d ERROR" % len(problems))
    sys.exit(1 if problems else 0)
