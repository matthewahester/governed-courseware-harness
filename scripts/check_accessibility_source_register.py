#!/usr/bin/env python3
"""check:accessibility_source_register — read-only STRUCTURAL check of an OFFLINE accessibility source
register (`kind: accessibility_source_register`), per docs/accessibility-readiness-model.md §8.

The register is EVIDENCE, not operating or legal authority. This checker validates that it says so
(`authority: evidence_only`), that every entry carries the governed shape (source_type, authority_posture,
dates, retrieval_date, source_basis, maintenance_state, changelog), that supersession references resolve
WITHIN the register, and that NOTHING in it decides applicability, conformance, or a legal question — and
that `human_confirmed_applicability` is a NOTE, never a boolean decision. It performs and requires NO
network access. Evidence, not certification. Exit 0 = clean. Writes nothing. With no args it validates
every accessibility source register under registries/.
"""
import glob
import os
import sys

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

KIND = "accessibility_source_register"
MAINTENANCE_STATES = ("active", "superseded", "watch_only", "review_required")
SOURCE_TYPES = ("legal_rule", "regulation_text", "technical_standard", "official_guidance", "informative_method")
AUTHORITY_POSTURES = ("normative", "binding_if_applicable", "informative", "advisory")
TARGETS = ("wcag_2_0", "wcag_2_1", "wcag_2_2")
LEVELS = ("A", "AA", "AAA")
ENTRY_REQUIRED = ("source_id", "official_publisher", "exact_title", "source_type", "authority_posture",
                  "publication_date", "artifact_surface_scope", "human_confirmed_applicability",
                  "retrieval_date", "source_basis", "maintenance_state", "changelog")
# The register is EVIDENCE. It may not carry a field that DECIDES applicability/conformance, a runtime
# authority, or a live fetch. Matched as exact key names anywhere in the record.
FORBIDDEN = ("gate_status", "conformance_verdict", "is_conformant", "certified", "certifies",
             "legal_applicability", "applies_to_entity", "population_tier_decided", "compliance_date_governs",
             "write_authorization", "release_authority", "operating_authorization", "fetch_url",
             "live_endpoint", "runtime_fetch")
# A byte-hash field NAME (digest / sha256 / source_digest) may exist ONLY when derived from captured bytes.
# This OFFLINE register captures no bytes, so such a name would be dishonest — it uses source_basis (a
# citation identity) instead.
FORBIDDEN_HASH_NAMES = ("digest", "sha256", "source_digest", "sha256_digest", "content_hash", "byte_digest")


def _keys_hit(node, forbidden, path=""):
    hits = []
    if isinstance(node, dict):
        for k, v in node.items():
            if str(k) in forbidden:
                hits.append(path + str(k))
            hits += _keys_hit(v, forbidden, path + str(k) + ".")
    elif isinstance(node, list):
        for v in node:
            hits += _keys_hit(v, forbidden, path)
    return hits


def validate(path):
    b = os.path.basename(path)
    errs = []

    def err(msg):
        errs.append("%s: %s" % (b, msg))

    try:
        d = yaml.safe_load(open(path, encoding="utf-8"))
    except yaml.YAMLError as e:
        return ["%s: malformed YAML (%s)" % (b, str(e).splitlines()[0])]
    if not isinstance(d, dict):
        return ["%s: register is not a mapping" % b]

    if not d.get("id"):
        err("missing id")
    if d.get("kind") != KIND:
        err("kind must be %s (found %r)" % (KIND, d.get("kind")))
    if not str(d.get("version") or "").strip():
        err("missing version")
    if d.get("authority") != "evidence_only":
        err("authority must be exactly evidence_only (a source register is EVIDENCE, not authority) — found %r"
            % d.get("authority"))
    pv = d.get("provenance")
    if not (isinstance(pv, dict) and (pv.get("v3_native") or pv.get("v2_source"))):
        err("missing provenance (v2_source or v3_native)")
    if not str(d.get("retrieved_on") or "").strip():
        err("missing retrieved_on (the date this OFFLINE snapshot was taken from primary sources)")
    if d.get("offline") is False:
        err("offline must not be false — the register is a pinned snapshot with no live network dependency")

    hits = sorted(set(_keys_hit(d, FORBIDDEN)))
    if hits:
        err("carries authority/decision/fetch field(s) %s — the register is EVIDENCE: it decides no "
            "applicability or conformance and fetches nothing at runtime" % hits)
    hashnames = sorted(set(_keys_hit(d, FORBIDDEN_HASH_NAMES)))
    if hashnames:
        err("carries byte-hash field name(s) %s — this OFFLINE register captures no bytes, so a digest/"
            "sha256 name is dishonest; use source_basis (a citation identity)" % hashnames)

    sources = d.get("sources")
    if not isinstance(sources, list) or not sources:
        err("sources must be a non-empty list")
        return errs

    ids = []
    for s in sources:
        if not isinstance(s, dict):
            err("a sources entry is not a mapping")
            continue
        sid = s.get("source_id")
        if sid:
            ids.append(sid)
    for s in sources:
        if not isinstance(s, dict):
            continue
        sid = s.get("source_id") or "<no id>"
        for f in ENTRY_REQUIRED:
            if s.get(f) in (None, "") or not str(s.get(f)).strip():
                err("source %s is missing %s" % (sid, f))
        if s.get("source_type") not in SOURCE_TYPES:
            err("source %s source_type %r is not one of %s" % (sid, s.get("source_type"), list(SOURCE_TYPES)))
        if s.get("authority_posture") not in AUTHORITY_POSTURES:
            err("source %s authority_posture %r is not one of %s"
                % (sid, s.get("authority_posture"), list(AUTHORITY_POSTURES)))
        if s.get("maintenance_state") not in MAINTENANCE_STATES:
            err("source %s maintenance_state %r is not one of %s"
                % (sid, s.get("maintenance_state"), list(MAINTENANCE_STATES)))
        nt = s.get("normative_target")
        if nt not in (None, "") and nt not in TARGETS:
            err("source %s normative_target %r is not one of %s (or null)" % (sid, nt, list(TARGETS)))
        cl = s.get("conformance_level")
        if cl not in (None, "") and cl not in LEVELS:
            err("source %s conformance_level %r is not one of %s (or null)" % (sid, cl, list(LEVELS)))
        # applicability is a NOTE, never a decision: a boolean here would read as "applicability confirmed"
        hca = s.get("human_confirmed_applicability")
        if isinstance(hca, bool):
            err("source %s human_confirmed_applicability is a boolean — it must be a NOTE describing that "
                "applicability is a human/legal determination, never a decision the register makes" % sid)
        for f in ("supersedes", "superseded_by"):
            v = s.get(f)
            for ref in ([v] if isinstance(v, str) else (v or [])):
                if ref and ref not in ids:
                    err("source %s %s names %r, which is not a source_id in this register" % (sid, f, ref))
    dup = sorted({x for x in ids if ids.count(x) > 1})
    if dup:
        err("duplicate source_id(s): %s" % dup)
    return errs


def _registers():
    out = []
    for p in sorted(glob.glob(os.path.join(ROOT, "registries", "*.yml"))):
        try:
            d = yaml.safe_load(open(p, encoding="utf-8"))
        except yaml.YAMLError:
            continue
        if isinstance(d, dict) and d.get("kind") == KIND:
            out.append(p)
    return out


def self_test():
    errs = []
    canon = _registers()
    if not canon:
        errs.append("self-test found no canonical accessibility source register")
    for p in canon:
        e = validate(p)
        if e:
            errs.append("clean accessibility source register rejected: %s" % e)
    bad = sorted(glob.glob(os.path.join(ROOT, "examples", "accessibility_source_register_fixtures", "*.bad.yml")))
    if not bad:
        errs.append("self-test found no accessibility-source-register bad fixtures")
    for p in bad:
        if not validate(p):
            errs.append("bad accessibility-source-register fixture %s was NOT rejected" % os.path.basename(p))
    return errs


def main(argv):
    import argparse
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--register")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args(argv)
    errs = []
    if a.self_test:
        errs += self_test()
    elif a.register:
        errs += validate(a.register)
    else:
        for p in _registers():
            errs += validate(p)
    print("check:accessibility_source_register")
    for e in errs:
        print("  ERROR:", e)
    print("RESULT: %d ERROR" % len(errs))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
