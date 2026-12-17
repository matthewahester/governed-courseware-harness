#!/usr/bin/env python3
"""curriculum-agent-v3 — bounded Polish repair engine (proof-scoped, v3-native).

A REAL, owner-scoped, hash-gated write engine with an exact bounded rollback and fail-closed enforcement.
It reads and writes ONLY files explicitly named in a change batch's baseline_manifest, within the batch's
single declared target_surface. It is intentionally minimal — scoped to what the public-course-repair
vertical proof needs — and is NOT a general Author/AP engine, resolver, or renderer.

It builds no real course, opens no private content, renders nothing, and certifies no human-reserved
decision. Every guard fails closed by raising PolishError.
"""
import hashlib
import os
import re
import tempfile

HEADING_RE = re.compile(r"^(#{1,6})\s+(.*?)\s*$")

import os as _os
import sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
# ONE surface model, shared with the bounded resolver. See _boundary_terms.LANE_PERMITTED_SURFACES for why
# the old 1:1 lane->surface map was wrong and what replaced it.
from _boundary_terms import (LANE_PERMITTED_SURFACES, PRIVATE_PATHS,  # noqa: E402
                             PRIVATE_SEGMENTS, lane_may_target, path_leaks)

VALID_LANES = ("authoring", "assessment_production")
# RETAINED for the boundary-marker predicate below and for importers (polish_page_anatomy.is_private_path).
# These are the markers that make a path unambiguously PRIVATE/AP by name.
PRIVATE_MARKERS = ("_key.", "/holds/", "/assessment_production/", "_secure", "/lms/")


class PolishError(Exception):
    """Raised on any owner-scope / hash / authorization / rollback violation (fail closed)."""


# ---- hashing / bytes -------------------------------------------------------------------------
def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def sha256_file(path):
    with open(path, "rb") as f:
        return sha256_bytes(f.read())


def read_bytes(path):
    with open(path, "rb") as f:
        return f.read()


def write_bytes(path, data):
    with open(path, "wb") as f:
        f.write(data)


def atomic_write_bytes(path, data):
    """Write bytes via a temp sibling + atomic os.replace — NEVER a truncating in-place write. A partial or
    interrupted write can never leave a half-written target: the target is either the old complete file or the
    new complete file. The temp file is created in the target's own directory (same filesystem, so os.replace is
    atomic) and is cleaned up on any failure."""
    d = os.path.dirname(os.path.abspath(path)) or "."
    fd, tmp = tempfile.mkstemp(dir=d, prefix=".polish_tmp_", suffix=".part")
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


# ---- markdown heading anatomy ----------------------------------------------------------------
def parse_headings(text):
    out = []
    for i, line in enumerate(text.splitlines()):
        m = HEADING_RE.match(line)
        if m:
            out.append({"level": len(m.group(1)), "name": m.group(2).strip(), "line": i})
    return out


def conformance(text, expectation):
    """Return {conformant, findings}: does the page carry the required sections at their expected levels?"""
    heads = parse_headings(text)
    findings = []
    tl = expectation.get("title_level", 1)
    if not any(h["level"] == tl for h in heads):
        findings.append({"kind": "missing_title", "expected_level": tl})
    by_name = {h["name"]: h for h in heads}
    for rs in expectation.get("required_sections", []):
        nm, lvl = rs["name"], rs["level"]
        h = by_name.get(nm)
        if h is None:
            findings.append({"kind": "missing_section", "name": nm, "expected_level": lvl})
        elif h["level"] != lvl:
            findings.append({"kind": "wrong_level", "name": nm,
                             "expected_level": lvl, "actual_level": h["level"]})
    return {"conformant": len(findings) == 0, "findings": findings}


def repair_heading_level(text, name, to_level):
    """The ONE mechanical, meaning-preserving repair this proof performs: re-level a heading whose text is
    unchanged. Preserves each line's original ending. Raises if the heading is not present."""
    out, changed = [], False
    for line in text.splitlines(keepends=True):
        core = line.rstrip("\r\n")
        ending = line[len(core):]
        m = HEADING_RE.match(core)
        if m and m.group(2).strip() == name:
            out.append("#" * to_level + " " + name + ending)
            changed = True
        else:
            out.append(line)
    if not changed:
        raise PolishError("heading to repair not found: %r" % name)
    return "".join(out)


# ---- owner-scope + hash enforcement ----------------------------------------------------------
def _is_private_path(p):
    q = p.replace("\\", "/")
    return any(marker in q for marker in PRIVATE_MARKERS)


def enforce_owner_scope(batch):
    """Fail closed on owner-scope / authorization violations. Returns True or raises PolishError."""
    lane = batch.get("owner_lane")
    surface = batch.get("target_surface")
    auth = batch.get("authorization") or {}
    manifest = batch.get("baseline_manifest") or []

    if lane not in VALID_LANES:
        raise PolishError("invalid owner_lane: %r" % lane)
    if not lane_may_target(lane, surface):
        raise PolishError("target_surface %r is not owner-scoped for lane %r (permitted: %s)"
                          % (surface, lane, list(LANE_PERMITTED_SURFACES.get(lane, ())) or "nothing"))
    if not auth.get("value") or not auth.get("granted_by"):
        raise PolishError("absent or incomplete write authorization")
    if auth.get("value") == "release":
        raise PolishError("a release authorization may not drive a Polish write")
    if lane == "assessment_production" and not auth.get("private_content_grant_ref"):
        raise PolishError("a private-assessment batch requires a named private-content grant")
    if not manifest:
        raise PolishError("empty baseline_manifest")

    owners_seen = set()
    for entry in manifest:
        tf = entry.get("target_file")
        if not tf:
            raise PolishError("manifest entry missing target_file")
        # THE PATH GUARD, now load-bearing. Authoring may write the PRIVATE surface (authoring support:
        # an instructor guide, a planning note), so the surface no longer separates Authoring from AP by
        # itself and this guard does (docs/run-model.md §3a). It therefore uses the SHARED boundary lexicon
        # rather than the narrow marker tuple: `_is_private_path` alone would miss bank/, item_bank/,
        # solutions/, /keys and answer-key paths, which are exactly the AP material an Authoring batch must
        # never touch on either surface.
        if lane == "authoring":
            hits = path_leaks(tf)
            if hits or _is_private_path(tf):
                raise PolishError("private ASSESSMENT target under an Authoring-owned batch: %s (%s). "
                                  "Authoring may write the private surface for authoring support, but never "
                                  "AP material — that needs lane assessment_production and a named "
                                  "private-content grant."
                                  % (tf, ", ".join(hits) if hits else "private marker"))
        eo = entry.get("owner")
        if eo and eo != lane:
            owners_seen.add(eo)
    if owners_seen:
        raise PolishError("cross-owner batch: manifest mixes owners %s with lane %s"
                          % (sorted(owners_seen), lane))
    return True


def verify_preimages(root, batch):
    """Every target file's current on-disk SHA-256 must match its recorded preimage. Else STALE."""
    for entry in batch["baseline_manifest"]:
        tf, recorded = entry["target_file"], entry["preimage_hash"]
        full = os.path.join(root, tf)
        if not os.path.exists(full):
            raise PolishError("target file missing: %s" % tf)
        cur = sha256_file(full)
        if cur != recorded:
            raise PolishError("stale/mismatched baseline hash for %s (on-disk %s.. != preimage %s..)"
                              % (tf, cur[:12], recorded[:12]))
    return True


def check_targets_in_manifest(batch, written_paths):
    declared = {e["target_file"] for e in batch["baseline_manifest"]}
    for w in written_paths:
        if w not in declared:
            raise PolishError("write target outside the declared manifest: %s" % w)
    return True


def apply_batch(root, batch, transform):
    """Enforced, owner-scoped, hash-gated REAL write. transform(target_file, preimage_bytes)->postimage_bytes.
    Returns an application_result carrying per-file postimage hashes and the saved preimages for rollback."""
    enforce_owner_scope(batch)
    verify_preimages(root, batch)
    saved, written = {}, []
    for entry in batch["baseline_manifest"]:
        tf = entry["target_file"]
        full = os.path.join(root, tf)
        pre = read_bytes(full)
        saved[tf] = pre
        post = transform(tf, pre)
        if not isinstance(post, (bytes, bytearray)):
            raise PolishError("transform must return bytes for %s" % tf)
        atomic_write_bytes(full, bytes(post))   # temp-sibling + os.replace: no partial/interrupted write
        written.append(tf)
    check_targets_in_manifest(batch, written)
    files_written = [{"target_file": tf, "postimage_hash": sha256_file(os.path.join(root, tf))}
                     for tf in written]
    return {"files_written": files_written, "saved_preimages": saved, "stale": False}


def rollback_batch(root, batch, saved_preimages):
    """Bounded inverse: restore the exact preimage bytes for THIS batch's target files only (never a
    repository-wide reset). Verifies each restored file's SHA-256 == recorded preimage. Raises otherwise."""
    restored = []
    for entry in batch["baseline_manifest"]:
        tf, recorded = entry["target_file"], entry["preimage_hash"]
        pre = saved_preimages.get(tf)
        if pre is None:
            raise PolishError("no saved preimage for %s; cannot restore the exact preimage" % tf)
        # VERIFY the archived preimage BEFORE writing — never overwrite the (possibly live) target with corrupted /
        # mismatched archive bytes and only then discover the mismatch. A bad archive fails closed with the target
        # untouched.
        if sha256_bytes(pre) != recorded:
            raise PolishError("archived preimage for %s does not match the recorded hash (%s.. != %s..); refusing to "
                              "write it" % (tf, sha256_bytes(pre)[:12], str(recorded)[:12]))
        full = os.path.join(root, tf)
        atomic_write_bytes(full, pre)           # atomic restore of the exact governed preimage bytes
        if sha256_file(full) != recorded:       # post-write confirmation (belt and suspenders)
            raise PolishError("rollback did not restore the exact preimage for %s" % tf)
        restored.append(tf)
    return restored
