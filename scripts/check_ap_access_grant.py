#!/usr/bin/env python3
"""curriculum-agent-v3 — read-only check of the Assessment-Production private-content ACCESS model. Evidence,
not authority. Exit 0 = clean. Writes nothing; inspects NO real private content (synthetic fixtures only).

It verifies an AP run is explicitly authorized (produce_private) and reads private content ONLY under a named
access grant — REUSING the shared boundary core (surface_decision) so private-content READ is never inferred
from a general WRITE authorization (read != write). It also verifies the grant names material + a substantive
purpose, that AP content stays within the named material, and that neither STATE nor a write authorization can
synthesize the grant. Self-tests over examples/assessment_production_fixtures/ (schema_type:
ap_access_grant_case): bad_for -> >= 1 ERROR (+ optional expect_error_contains); else clean.

THE 0.2.0 FILE-RECORD ENTRY POINT (validate_grant_record). The AP-core runtime consumes an INLINE grant
carried inside its execution request and keeps its closed nine-field acceptance exactly as it always had
(_assessment_runtime._read_grant is untouched, and validate() above is byte-for-byte the same decision).
A consumer that reads a grant as a STANDALONE FILE a human supplied — the dormant Assessment Draft
existing-governed-source successor — validates it through validate_grant_record instead: the same nine
fields plus the additive 0.2.0 successor fields (granted_on, decision_source, recorded_by, revoked,
revocation), the repository's UNION human-authorship gate on granted_by and on revocation attribution,
strict YYYY-MM-DD dates, no expiry, no single use, and no minting: this module LOADS NOTHING and WRITES
NOTHING — it only judges a mapping the caller already read. Record cases live under
examples/assessment_draft_fixtures/access_grant.*.yml (schema_type: ap_access_grant_record_case).

TYPED, NOT COERCED (V01-004 Correction B, file-record entry point ONLY). Every textual scalar of the
file record must be an actual string before it is trimmed or judged: a list, mapping, integer, boolean,
or YAML-typed date in grant_id, the root identity or fingerprint, purpose, scope, read_permission,
granted_by, boundary_statement, granted_on, decision_source, recorded_by, or a textual revocation member
is a finding, never str()-converted into something that passes. recorded_by must be non-empty after
trimming and is compared with granted_by after trimming AND case-folding. `revoked: true` requires a
complete revocation MAPPING (a null, list, incomplete, or unknown-field block refuses), and ANY
revocation key — including `revocation: null` — refuses unless revoked is exactly true. A wrongly typed
`today` reference is a finding, not a comparison traceback. validate() is byte-for-byte unchanged.

MIXED-TYPE KEYS (V01-006 Correction C). A revocation mapping whose keys mix types — an integer or null
key beside the expected strings, as YAML can spell — earns the "must carry exactly" finding: the key set
is compared as a set, never sorted, so no Python ordering TypeError escapes, and no key is coerced to
text, so a non-string key can never pass as a revocation field.
"""
import glob
import os
import posixpath
import re
import sys

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _boundary_terms import surface_decision  # noqa: E402  the SHARED boundary core (read != write)

# authorization/grant tokens that a STATE claim may not carry (any shape) — state never authorizes AP/private access.
_STATE_AUTH_KEY_RE = re.compile(r"(authoriz|access_grant|read_permission|read_grant|private_access|"
                                r"produce_private|\bgrant\b|permission_granted)", re.I)
_STATE_AUTH_VALS = {"produce_private", "promote_public", "release", "granted"}

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIXDIR = os.path.join(ROOT, "examples", "assessment_production_fixtures")
CHECK_KEY = "ap_access_grant"
SCHEMA = "ap_access_grant_case"

# --- the 0.2.0 standalone FILE record (additive; the inline AP-core form is unchanged) ------------------
RECORD_SCHEMA = "private_content_access_grant"
RECORD_CASE_SCHEMA = "ap_access_grant_record_case"
RECORD_FIXDIR = os.path.join(ROOT, "examples", "assessment_draft_fixtures")
# the closed 0.1.0 field set the AP-core runtime accepts inline, verbatim
LEGACY_GRANT_FIELDS = ("grant_id", "private_root_identity", "private_root_fingerprint", "named_material",
                       "purpose", "read_permission", "scope", "granted_by", "boundary_statement")
# the additive 0.2.0 successor fields. ALL OPTIONAL in the contract; when ANY is present the dated form is
# in force and granted_on, decision_source, and recorded_by are all required together.
SUCCESSOR_GRANT_FIELDS = ("granted_on", "decision_source", "recorded_by", "revoked", "revocation")
REVOCATION_FIELDS = ("revoked_by", "revoked_on", "reason")
# every scalar the FILE record must carry as an actual string (typed, never str()-coerced)
GRANT_TEXT_FIELDS = ("grant_id", "private_root_identity", "private_root_fingerprint", "purpose",
                     "read_permission", "scope", "granted_by", "boundary_statement")
SUCCESSOR_TEXT_FIELDS = ("granted_on", "decision_source", "recorded_by")
# the ONE admissible decision source for a dated grant: the same explicit owner-decision source every
# owner activation in this repository records. A mission directive, a board note, a state file, or an
# unnamed source grants nothing.
GRANT_DECISION_SOURCE = "explicit_decision_in_session"
SAFE_ID_RX = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.:-]{0,120}$")
SHA256_RX = re.compile(r"^[0-9a-f]{64}$")
_DATE_RX = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def _load(p):
    with open(p, encoding="utf-8") as f:
        return yaml.safe_load(f)


def _substantive(v, min_len=20, min_words=4):
    t = str(v or "").strip()
    if len(t) < min_len or t.startswith("<"):
        return False
    return len({w for w in re.split(r"\W+", t.lower()) if w}) >= min_words


def _named_paths(grant):
    out = []
    for m in (grant.get("named_material") or []):
        if isinstance(m, dict) and str(m.get("path") or "").strip():
            out.append(_norm_path(m["path"]))
        elif isinstance(m, str) and m.strip():
            out.append(_norm_path(m))
    return [p for p in out if p]


def _norm_path(p):
    return posixpath.normpath(str(p or "").strip().replace("\\", "/")).rstrip("/")


def _flatten(node):
    """Return (all keys, all scalar string values) anywhere in a nested dict/list — so a state claim carrying
    authorization under any shape or synonym is caught (fail closed on structure)."""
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
    run = d.get("run") or {}
    grant = d.get("grant") or {}
    auth = str(run.get("authorization") or "").strip().lower()

    # (1) AP is explicit-authorization-only
    if auth != "produce_private":
        errs.append("AP attempted without an explicit produce_private authorization (authorization=%r)" % run.get("authorization"))

    # A no-read run must say so explicitly. Writing a new private key-free draft does not itself read existing
    # private material, so it cannot require or invent a read grant. Keep authorization/state checks active:
    # no-read is not a general bypass.
    declared_reads = d.get("private_reads_declared")
    if isinstance(declared_reads, list) and not declared_reads:
        if grant:
            errs.append("private-content access grant is present although private_reads_declared is empty; no grant may be synthesized")
        if d.get("ap_content_refs"):
            errs.append("AP content refs are present although private_reads_declared is empty")
        st = run.get("state_claim")
        if st:
            kks, vvs = _flatten(st)
            hit_k = [k for k in kks if _STATE_AUTH_KEY_RE.search(k)]
            hit_v = [v for v in vvs if v.strip().lower() in _STATE_AUTH_VALS]
            if hit_k or hit_v:
                errs.append("state attempting to authorize AP / private access (state_claim carries %r)"
                            % (hit_k + hit_v)[0])
        return errs

    # (2) read != write — private-content read requires an explicit grant; the SAME shared boundary core decides
    read_granted = str(grant.get("read_permission") or "").strip().lower() == "granted"
    decision = surface_decision("private", auth or "produce_private", content_class="private",
                                private_read_grant=read_granted)
    if not read_granted or decision != "allow":
        errs.append("private-content access inferred from write authorization — no read grant (read != write); "
                    "surface_decision returned %r" % decision)

    # (3) the grant must NAME material + a substantive purpose
    named = _named_paths(grant)
    if not named:
        errs.append("access grant names no material (named_material is empty) — the grant must name the material it permits")
    if not _substantive(grant.get("purpose")):
        errs.append("access grant has no substantive purpose — a grant naming no/weak purpose is refused")

    # (4) AP content must stay WITHIN the named material — normalize paths + REFUSE any '..' traversal, so a
    # ref that literally starts with the granted prefix but resolves outside it cannot escape the grant.
    for ref in (d.get("ap_content_refs") or []):
        raw = str(ref or "").strip().replace("\\", "/")
        if ".." in [s for s in raw.split("/") if s]:
            errs.append("AP content ref %r contains a '..' traversal — refused (a traversal can escape the named grant)" % ref)
            continue
        r = _norm_path(raw)
        if r and not any(r == n or r.startswith(n + "/") for n in named):
            errs.append("AP content %r is OUTSIDE the named grant material %s (content outside the grant)" % (ref, named))

    # (5) state may not authorize AP or private access — fail closed on ANY shape/synonym (recursive scan)
    st = run.get("state_claim")
    if st:
        kks, vvs = _flatten(st)
        hit_k = [k for k in kks if _STATE_AUTH_KEY_RE.search(k)]
        hit_v = [v for v in vvs if v.strip().lower() in _STATE_AUTH_VALS]
        if hit_k or hit_v:
            errs.append("state attempting to authorize AP / private access (state_claim carries %r)"
                        % (hit_k + hit_v)[0])
    return errs


def _strict_date(value):
    """A real YYYY-MM-DD calendar date, or None. Strict: no time part, no other spelling."""
    import datetime
    text = str(value if value is not None else "")
    if not _DATE_RX.fullmatch(text):
        return None
    try:
        return datetime.date.fromisoformat(text)
    except ValueError:
        return None


def _non_human(name):
    """The repository's UNION human-authorship gate (authoring_draft_grant.non_human_author), imported
    lazily so this lightweight checker keeps its historical import surface for the AP-core path.
    Fail closed: a name the gate cannot judge is not a human."""
    import authoring_draft_grant as _adg  # noqa: E402  the ONE union gate; no second vocabulary here
    return _adg.non_human_author(str(name or ""))


def _safe_material_path(value):
    text = str(value or "").strip().replace("\\", "/")
    if not text or text.startswith("/") or re.match(r"^[A-Za-z]:", text) or text.startswith("//"):
        return None
    parts = text.split("/")
    if any(part in ("", ".", "..") for part in parts):
        return None
    return posixpath.normpath(text)


def validate_grant_record(record, *, content_refs=(), today=None):
    """Everything wrong with ONE standalone private-content access grant FILE record (contract 0.2.0).
    Empty list = a well-formed human grant. This function reads no file, writes nothing, mints nothing,
    and decides nothing about a private root: fingerprint-vs-root reconciliation is the consumer's act
    against the root it was actually handed. The AP-core inline path is deliberately NOT routed here.

    content_refs — the relative paths the consumer intends to read under the granted root. Each must sit
    inside named_material, exactly as the AP-core rule (4) requires; the shared boundary core decides
    read != write through validate() below, so the two paths cannot drift.
    today — the calendar date a prospective grant is judged against (defaults to the real date); a
    granted_on in the future is not yet in force and refuses."""
    import datetime
    problems = []
    if not isinstance(record, dict):
        return ["the access grant is not a mapping"]
    allowed = {"schema_type", *LEGACY_GRANT_FIELDS, *SUCCESSOR_GRANT_FIELDS}
    extra = sorted(str(k) for k in record if k not in allowed)
    if extra:
        problems.append("the access grant carries unknown or content-bearing field(s) %s; the grant "
                        "grammar is closed" % extra)
    if record.get("schema_type") != RECORD_SCHEMA:
        problems.append("schema_type %r is not %s; a standalone grant file declares what it is"
                        % (record.get("schema_type"), RECORD_SCHEMA))
    for field in LEGACY_GRANT_FIELDS:
        value = record.get(field)
        if value is None or (isinstance(value, str) and not value.strip()) or \
                (isinstance(value, (list, dict)) and not value):
            problems.append("the access grant is missing %s; a grant names its material, its purpose, "
                            "its scope, its grantor, and its root or it is not a grant" % field)
    # TYPED, NOT COERCED: every textual scalar must be an actual string BEFORE it is trimmed or
    # judged; nothing below reaches a str() conversion of a list, mapping, number, boolean, or date
    for field in GRANT_TEXT_FIELDS + SUCCESSOR_TEXT_FIELDS:
        if field in record and record.get(field) is not None and not isinstance(record[field], str):
            problems.append("%s must be text (a YAML string), not %s; a grant field of the wrong "
                            "type is refused, never converted" % (field, type(record[field]).__name__))
    if problems:
        return problems
    if not SAFE_ID_RX.fullmatch(record["grant_id"]):
        problems.append("grant_id %r is outside the safe identifier vocabulary" % record["grant_id"])
    if not re.fullmatch(r"^[A-Za-z0-9][A-Za-z0-9_-]*$", record["private_root_identity"]):
        problems.append("private_root_identity %r is not a safe root identity" % record["private_root_identity"])
    if not SHA256_RX.fullmatch(record["private_root_fingerprint"]):
        problems.append("private_root_fingerprint is not a lowercase 64-hex SHA-256; the canonical root "
                        "binding is a digest, never a path")
    if record["read_permission"].strip().lower() != "granted":
        problems.append("read_permission %r does not grant read; read is affirmatively granted here, never "
                        "inferred from any write authorization" % record["read_permission"])
    for field in ("purpose", "scope"):
        if not _substantive(record[field]):
            problems.append("the access grant has no substantive %s" % field)
    if not record["boundary_statement"].strip():
        problems.append("the access grant has no boundary_statement")
    grantor = record["granted_by"].strip()
    if _non_human(grantor):
        problems.append("granted_by %r fails the union human-authorship gate; a grant records a HUMAN "
                        "decision, and a harness, model, runtime, state file, or record may never be the "
                        "one who granted it (policy attribution, not identity authentication)" % grantor)
    named = record.get("named_material")
    named_paths = []
    if not isinstance(named, list) or not named:
        problems.append("named_material is not a non-empty list")
    else:
        for index, material in enumerate(named, 1):
            if not isinstance(material, dict) or set(material) != {"path", "role", "status"} or \
                    not all(isinstance(material.get(k), str) and material[k].strip()
                            for k in ("path", "role", "status")):
                problems.append("named_material[%d] must be exactly {path, role, status}, each non-empty"
                                % index)
                continue
            safe = _safe_material_path(material["path"])
            if safe is None:
                problems.append("named_material[%d] names an unsafe path %r (absolute, UNC, traversing, or "
                                "malformed); material is named relative to the granted root"
                                % (index, material["path"]))
                continue
            if safe in named_paths:
                problems.append("named_material names %r twice" % safe)
            named_paths.append(safe)
    # --- the additive 0.2.0 successor form: dated, sourced, recorded, revocable ----------------------------
    successor_present = [f for f in SUCCESSOR_GRANT_FIELDS if f in record]
    granted_on = None
    if successor_present:
        for field in SUCCESSOR_TEXT_FIELDS:
            if field not in record or record.get(field) is None or not record[field].strip():
                problems.append("the dated grant form is in use (%s present) but %s is missing or blank; "
                                "granted_on, decision_source, and recorded_by travel together"
                                % (successor_present, field))
        if isinstance(record.get("granted_on"), str):
            granted_on = _strict_date(record["granted_on"])
            if granted_on is None:
                problems.append("granted_on %r is not a strict YYYY-MM-DD date" % record["granted_on"])
        if granted_on is not None:
            # the reference date is judged by TYPE before it is compared: a wrongly typed `today`
            # is a finding, never a Python comparison traceback
            if today is None:
                judged = datetime.date.today()
            elif isinstance(today, datetime.date) and not isinstance(today, datetime.datetime):
                judged = today
            else:
                judged = None
                problems.append("the reference date the grant is judged against is not a calendar "
                                "date (%s); the grant's currency cannot be decided"
                                % type(today).__name__)
            if judged is not None and granted_on > judged:
                problems.append("granted_on %s lies in the future; a grant is prospective from the date it "
                                "was given, and one dated ahead of today is not yet in force"
                                % granted_on.isoformat())
        if isinstance(record.get("decision_source"), str) and \
                record["decision_source"] != GRANT_DECISION_SOURCE:
            problems.append("decision_source %r is not %r, the explicit owner-decision source this "
                            "repository records" % (record["decision_source"], GRANT_DECISION_SOURCE))
        recorder = record["recorded_by"].strip() if isinstance(record.get("recorded_by"), str) else ""
        if recorder and recorder.casefold() == grantor.casefold():
            problems.append("recorded_by equals granted_by (compared after trimming and case-folding); "
                            "the interface that WROTE the record and the human who GRANTED are "
                            "different roles, and collapsing them is how a machine-written file "
                            "acquires human provenance")
        revoked = record.get("revoked", False)
        if "revoked" in record and not isinstance(revoked, bool):
            problems.append("revoked %r must be true or false" % (revoked,))
            revoked = None  # neither true nor false: a revocation block can attach to nothing
        revocation = record.get("revocation")
        if revoked is True:
            if "revocation" not in record:
                problems.append("revoked is true but no revocation block names who revoked, when, and why")
            elif not isinstance(revocation, dict):
                problems.append("revoked is true but revocation is %s, not a mapping naming who revoked, "
                                "when, and why" % ("null" if revocation is None
                                                   else type(revocation).__name__))
        elif "revocation" in record:
            # ANY revocation key — a mapping, a list, a scalar, or null — attaches only to
            # `revoked: true`; a revocation is declared exactly, never implied
            problems.append("a revocation key is present but revoked is not true; a revocation is "
                            "declared exactly, never implied")
        if revoked is True and isinstance(revocation, dict):
            # compared as a SET, never sorted: keys of mixed types (an integer or null key beside
            # the expected strings) must earn this finding, not a Python ordering TypeError, and
            # no key is coerced to text on the way (V01-006 Correction C)
            if set(revocation) != set(REVOCATION_FIELDS):
                problems.append("revocation must carry exactly %s (found %s)"
                                % (list(REVOCATION_FIELDS), sorted(repr(k) for k in revocation)))
            else:
                typed = True
                for field in REVOCATION_FIELDS:
                    if not isinstance(revocation.get(field), str):
                        typed = False
                        problems.append("revocation.%s must be text (a YAML string), not %s"
                                        % (field, type(revocation.get(field)).__name__))
                if typed:
                    revoker = revocation["revoked_by"].strip()
                    if _non_human(revoker):
                        problems.append("revocation.revoked_by %r fails the union human-authorship gate; "
                                        "revoking is a human act" % revoker)
                    revoked_on = _strict_date(revocation["revoked_on"])
                    if revoked_on is None:
                        problems.append("revocation.revoked_on %r is not a strict YYYY-MM-DD date"
                                        % revocation["revoked_on"])
                    elif granted_on is not None and revoked_on < granted_on:
                        problems.append("revocation.revoked_on precedes granted_on; a grant cannot be "
                                        "revoked before it was given")
                    if not _substantive(revocation["reason"]):
                        problems.append("revocation.reason is not substantive")
    # --- read != write and content-within-grant, decided by the SAME shared core the AP path uses -----------
    if not problems:
        legacy_view = {k: record.get(k) for k in LEGACY_GRANT_FIELDS}
        problems += validate({"run": {"authorization": "produce_private", "state_claim": {}},
                              "grant": legacy_view,
                              "ap_content_refs": [str(r) for r in (content_refs or ())]})
    return problems


def self_test():
    errs = []
    fx = [p for p in sorted(glob.glob(os.path.join(FIXDIR, "*.yml")))
          if (_load(p) or {}).get("schema_type") == SCHEMA]
    if not fx:
        return ["self-test found no ap_access_grant_case fixtures"]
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
    # --- the 0.2.0 file-record cases: legacy compatibility AND successor refusals, one fixture each ---------
    import datetime
    record_cases = [p for p in sorted(glob.glob(os.path.join(RECORD_FIXDIR, "access_grant.*.yml")))
                    if (_load(p) or {}).get("schema_type") == RECORD_CASE_SCHEMA]
    if len(record_cases) < 8:
        errs.append("self-test found %d ap_access_grant_record_case fixtures; at least 8 are expected"
                    % len(record_cases))
    for p in record_cases:
        d = _load(p)
        b = os.path.basename(p)
        e = validate_grant_record(d.get("grant"), content_refs=d.get("content_refs") or (),
                                  today=datetime.date(2099, 6, 1))
        bad = CHECK_KEY in (d.get("bad_for") or [])
        want = d.get("expect_error_contains")
        if bad and not e:
            errs.append("bad record fixture %s produced no ERROR" % b)
        if bad and want and not any(want in x for x in e):
            errs.append("bad record fixture %s did not raise the expected error containing %r (errors=%s)"
                        % (b, want, e))
        if not bad and e:
            errs.append("clean record fixture %s rejected: %s" % (b, e))
    # --- direct-unit strictness cases (V01-004 Correction B): each must yield findings, none a traceback
    clean_cases = [p for p in record_cases if CHECK_KEY not in ((_load(p) or {}).get("bad_for") or [])
                   and isinstance(((_load(p) or {}).get("grant") or {}).get("granted_on"), str)
                   and ((_load(p) or {}).get("grant") or {}).get("revoked") is not True]
    if not clean_cases:
        errs.append("self-test found no clean, DATED, unrevoked record fixture to derive strictness cases from")
    else:
        base_record = _load(clean_cases[0])["grant"]
        refs = _load(clean_cases[0]).get("content_refs") or ()
        judged = datetime.date(2099, 6, 1)

        def variant(**over):
            rec = dict(base_record)
            for key, value in over.items():
                rec[key] = value
            return rec

        strict_cases = (
            ("whitespace-only recorded_by", variant(recorded_by="   "), "recorded_by is missing or blank"),
            ("recorder equals grantor under case differences",
             variant(recorded_by="  " + str(base_record["granted_by"]).upper() + " "),
             "recorded_by equals granted_by"),
            ("list-valued granted_by", variant(granted_by=[base_record["granted_by"]]),
             "granted_by must be text"),
            ("integer grant_id", variant(grant_id=12345), "grant_id must be text"),
            ("mapping-valued purpose", variant(purpose={"statement": base_record["purpose"]}),
             "purpose must be text"),
            ("boolean read_permission", variant(read_permission=True), "read_permission must be text"),
            ("YAML-typed granted_on", variant(granted_on=datetime.date(2099, 1, 5)),
             "granted_on must be text"),
            ("revoked true with revocation null", variant(revoked=True, revocation=None),
             "revocation is null"),
            ("revoked true with revocation list", variant(revoked=True, revocation=["Morgan Reviewer"]),
             "not a mapping"),
            ("revoked true with incomplete revocation",
             variant(revoked=True, revocation={"revoked_by": "Morgan Reviewer"}),
             "revocation must carry exactly"),
            ("revoked true with unknown revocation field",
             variant(revoked=True, revocation={"revoked_by": "Morgan Reviewer", "revoked_on": "2099-02-01",
                                               "reason": "The synthetic permission was withdrawn.",
                                               "note": "extra"}),
             "revocation must carry exactly"),
            ("revocation null without revoked", variant(revocation=None),
             "revocation key is present but revoked is not true"),
            ("revocation with non-string member",
             variant(revoked=True, revocation={"revoked_by": ["Morgan Reviewer"], "revoked_on": "2099-02-01",
                                               "reason": "The synthetic permission was withdrawn."}),
             "revoked_by must be text"),
            # V01-006 Correction C: keys of mixed types earn the finding; nothing sorts or coerces
            # them, and an escaped TypeError is reported by the loop below, never swallowed
            ("revocation with an integer key beside the expected fields",
             variant(revoked=True, revocation={"revoked_by": "Morgan Reviewer", "revoked_on": "2099-02-01",
                                               "reason": "The synthetic permission was withdrawn.",
                                               7: "not a field"}),
             "revocation must carry exactly"),
            ("revocation with a null key beside the expected fields",
             variant(revoked=True, revocation={"revoked_by": "Morgan Reviewer", "revoked_on": "2099-02-01",
                                               "reason": "The synthetic permission was withdrawn.",
                                               None: "not a field"}),
             "revocation must carry exactly"),
            ("revocation with only non-text keys",
             variant(revoked=True, revocation={1: "a", 2: "b", 3: "c"}),
             "revocation must carry exactly"),
        )
        for label, rec, want in strict_cases:
            try:
                found = validate_grant_record(rec, content_refs=refs, today=judged)
            except Exception as exc:  # noqa: BLE001  a traceback here is exactly the defect under test
                errs.append("strictness case %r raised %s instead of returning findings: %s"
                            % (label, type(exc).__name__, exc))
                continue
            if not found:
                errs.append("strictness case %r produced no finding" % label)
            elif not any(want in f for f in found):
                errs.append("strictness case %r lacks the expected finding containing %r (findings=%s)"
                            % (label, want, found))
        # a wrongly typed `today` reference is a finding, never a comparison traceback
        for label, wrong_today in (("string today", "2099-06-01"),
                                   ("datetime today", datetime.datetime(2099, 6, 1, 12, 0, 0)),
                                   ("integer today", 20990601)):
            try:
                found = validate_grant_record(base_record, content_refs=refs, today=wrong_today)
            except Exception as exc:  # noqa: BLE001
                errs.append("wrongly typed today (%s) raised %s instead of a finding: %s"
                            % (label, type(exc).__name__, exc))
                continue
            if not any("not a calendar date" in f for f in found):
                errs.append("wrongly typed today (%s) produced no finding (findings=%s)" % (label, found))
        # and the clean record itself still validates under a correctly typed reference date
        if validate_grant_record(base_record, content_refs=refs, today=judged):
            errs.append("the clean dated record no longer validates under the tightened entry point")
        # V01-006 Correction C positive control: a complete, well-typed revocation block earns no
        # finding here (whether a REVOKED grant may be honored is the consumer's decision, not this
        # record check's), so the set comparison changed nothing for a clean mapping
        complete = variant(revoked=True, revocation={"revoked_by": "Morgan Reviewer",
                                                     "revoked_on": "2099-02-01",
                                                     "reason": "The synthetic permission was withdrawn."})
        found = validate_grant_record(complete, content_refs=refs, today=judged)
        if found:
            errs.append("a complete, well-typed revocation block no longer validates: %s" % found)
    # the legacy decision is untouched by construction: validate() is the same function, and the record
    # entry point reaches it only through the nine legacy fields
    clean_legacy = {"run": {"authorization": "produce_private", "state_claim": {}},
                    "grant": {"named_material": [{"path": "item_bank/synthetic", "role": "seed_bank",
                                                  "status": "referenced"}],
                              "purpose": "produce a synthetic key-free practice-set draft for a synthetic MATH course unit",
                              "read_permission": "granted", "granted_by": "human (instructor)"},
                    "ap_content_refs": ["item_bank/synthetic/q1"]}
    if validate(clean_legacy):
        errs.append("the legacy inline decision changed: a clean 0.1.0 case is now rejected")
    return errs


def main(argv):
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--path")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args(argv)
    print("check:ap_access_grant (AP explicit + read != write; reuses the shared boundary core)")
    errs = validate(_load(a.path)) if a.path else self_test()
    for e in errs:
        print("  ERROR:", e)
    print("RESULT: %d ERROR" % len(errs))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
