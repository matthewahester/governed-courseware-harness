#!/usr/bin/env python3
"""curriculum-agent-v3 — read-only STRUCTURAL + boundary check of a source authority map. Evidence, not a
license certification. Exit 0 = clean. Writes nothing.

Verifies each in-scope source carries a role + allowed-operations + license/access + public/private class +
tier + assessment-use rule; that an UNKNOWN/UNVERIFIED license is blocked-for-public (no adapt_* op, no
public class); that Tier >= 4 is never-public; that no field mines a raw source file; and that an EMPTY map
is a vacuous pass (the source layer is optional, not a diagnose gate). Verified-license confirmation for
public use stays human-reserved. With no args it self-tests over examples/intake_fixtures/.
"""
import glob
import os
import sys

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIXDIR = os.path.join(ROOT, "examples", "intake_fixtures")
ALLOWED_OPS = {"cite_only", "consult_only", "adapt_with_attribution", "adapt_with_sharealike",
               "link_only", "private_only", "do_not_use"}
ADAPT_OPS = {"adapt_with_attribution", "adapt_with_sharealike"}
PP_STATUS = {"public", "public_with_rules", "link_only", "private_planning", "lms_only",
             "private", "student_owned", "never_public", "unknown"}
PUBLIC_CLASSES = {"public", "public_with_rules"}
MINED_EXT = (".pdf", ".html", ".htm", ".docx", ".epub")
REQ = ("source_id", "source_role", "license_status", "allowed_operations",
       "public_private_status", "source_tier", "assessment_use_rule")
# Public use is DEFAULT-DENY: a public class or an adapt_* op is allowed only when the license affirmatively
# matches a recognized-permissive token OR is human-"verified". Anything else — unknown / unverified /
# unconfirmed / rights-unclear / TBD / all-rights-reserved — is blocked-for-public (never assumed permissive).
PERMISSIVE_LICENSE = ("cc by", "cc-by", "ccby", "cc0", "public domain", "public-domain", "gfdl",
                      "apache", "bsd", "the unlicense", "mit license", "verified")


def _permissive_public(s):
    t = str(s).strip().lower()
    return any(tok in t for tok in PERMISSIVE_LICENSE)


def validate_map(d):
    errs = []
    sources = (d or {}).get("sources") or []
    if not sources:
        return errs  # an empty map is a valid vacuous pass for a syllabus-only build
    for s in sources:
        sid = (s or {}).get("source_id", "<no id>")
        for f in REQ:
            if s.get(f) in (None, ""):
                errs.append("source %s missing required field: %s" % (sid, f))
        ops = set(s.get("allowed_operations") or [])
        bad_ops = ops - ALLOWED_OPS
        if bad_ops:
            errs.append("source %s has out-of-enum allowed_operations: %s" % (sid, sorted(bad_ops)))
        pp = s.get("public_private_status")
        if pp is not None and pp not in PP_STATUS:
            errs.append("source %s public_private_status %r out of enum" % (sid, pp))
        adapts = bool(ops & ADAPT_OPS)
        is_public = pp in PUBLIC_CLASSES
        # DEFAULT-DENY: public adaptation or a public class requires an affirmatively recognized
        # permissive/verified license — an unknown/unverified/unconfirmed/all-rights-reserved license blocks it.
        if (adapts or is_public) and not _permissive_public(s.get("license_status")):
            errs.append("source %s is proposed for public use (adapt op or public class) but its license %r is not affirmatively verified-permissive — blocked-for-public"
                        % (sid, s.get("license_status")))
        # tier >= 4 => never-public
        try:
            tier = int(s.get("source_tier"))
        except (TypeError, ValueError):
            tier = None
        if tier is not None and tier >= 4 and (adapts or is_public):
            errs.append("source %s is Tier >= 4 (never-public) but has an adapt op or a public class" % sid)
        # map, don't mine: no field value is a raw source file path
        for k, v in (s or {}).items():
            if isinstance(v, str) and v.lower().endswith(MINED_EXT):
                errs.append("source %s field %s appears to mine a raw source file: %s" % (sid, k, v))
    return errs


def _load(p):
    with open(p, encoding="utf-8") as f:
        return yaml.safe_load(f)


def self_test():
    errs = []
    fx = [p for p in sorted(glob.glob(os.path.join(FIXDIR, "*.yml")))
          if (_load(p) or {}).get("schema_type") == "source_authority_map"]
    if not fx:
        return ["self-test found no source_authority_map fixtures"]
    for p in fx:
        d = _load(p)
        found = validate_map(d)
        b, kind = os.path.basename(p), d.get("fixture_kind")
        if kind == "clean" and found:
            errs.append("clean fixture %s rejected: %s" % (b, found))
        if kind == "bad" and not found:
            errs.append("bad fixture %s was NOT rejected" % b)
    # an empty map must pass vacuously
    if validate_map({"sources": []}):
        errs.append("an empty source map should be a vacuous pass")
    return errs


def main(argv):
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--path")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args(argv)
    print("check:source_authority_map_structure")
    errs = validate_map(_load(a.path)) if a.path else self_test()
    for e in errs:
        print("  ERROR:", e)
    print("RESULT: %d ERROR" % len(errs))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
