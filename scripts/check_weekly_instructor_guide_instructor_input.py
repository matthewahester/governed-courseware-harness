#!/usr/bin/env python3
"""check:weekly_instructor_guide_instructor_input — human teaching judgments, screened honestly.

CANDIDATE checker of the Weekly Instructor Guide kernel v0.1 (corrective mission
CURR-WEEKLY-INSTRUCTOR-GUIDE-KERNEL-V01-002). Validates one instructor-input record
(contract:weekly_instructor_guide_instructor_input): exact course/term/version identity, the
required human privacy attestation, closed decision identities and kinds, named-human authorship,
term-or-named-week scope, and refusal of the enumerated high-risk carriers. HONEST LIMIT, stated
here as everywhere: free pedagogical text means these screens plus the attestation REDUCE RISK and
never prove universal absence of personal information. Evidence, not certification. Exit 0 = clean.
Writes nothing.
"""
import argparse
import glob
import os
import re
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import _weekly_instructor_guide_screens as screens  # noqa: E402
import authoring_draft_grant as _adg  # noqa: E402

ROOT = os.path.dirname(HERE)
CHECK_ID = "check:weekly_instructor_guide_instructor_input"
SCHEMA = "weekly_instructor_guide_instructor_input"
FIXTURES = os.path.join(ROOT, "examples", "weekly_instructor_guide_fixtures")

RECORD_FIELDS = ("schema_type", "record_id", "course_label", "term", "course_version",
                 "offering", "input_version", "privacy_attestation", "decisions")
ATTESTATION_FIELDS = ("attested_by", "attested_on", "statement")
ATTESTATION_STATEMENT = ("I attest this record carries no student-identifying information, no "
                         "individual accommodation detail, and no student performance data.")
DECISION_FIELDS = ("decision_id", "kind", "control_ref", "decided_by", "decided_on", "scope",
                   "week", "meeting_scope", "value", "statement")
# NO hard-coded decision-kind table lives here either (V01-006). The admissible kinds, their
# carriers, their value shapes, and the scopes they may name are the PINNED PROFILE'S declaration,
# read through `normalize_decision_kinds` and threaded exactly as `controls` is. What stays here is
# only what a profile cannot supply: the closed set of CARRIERS this runtime knows how to bind.
DECISION_CARRIERS = ("control_ref", "none")
DECISION_KIND_FIELDS = ("kind", "carrier", "value_shape", "selection_scopes", "gloss")
DECISION_SCOPE_VOCAB = ("term", "week", "meeting")
KIND_RX = re.compile(r"^[a-z][a-z0-9_]{2,60}$")
# THE CONTROL AUTHORITY IS THE PINNED CONTENT PROFILE, NOT THIS FILE (V01-005). Control identities,
# selection scopes, option sets, and value shapes are READ FROM the plan's pinned, digest-verified
# profile and passed in as one normalized representation. What lives here is only what a profile
# cannot supply: the closed vocabulary of SCOPES a declaration may name, and the closed set of value
# SHAPES this runtime is actually able to enforce — a profile that declares a shape nothing can
# validate is decoration, and it refuses at profile-validation time rather than passing silently.
SELECTION_SCOPES = ("term", "meeting")
CONTROL_FIELDS = ("control_id", "selection_scope", "option_set", "value_shape", "gloss")
CONTROL_ID_RX = re.compile(r"^[a-z][a-z0-9_]{1,60}$")
OPTION_RX = re.compile(r"^[a-z][a-z0-9_]{0,60}$")
CANONICAL_PROFILE = os.path.join(ROOT, "template_profiles", "instructor_guide.weekly_guide.yml")
SCOPE_ID_RX = re.compile(r"^[a-z0-9][a-z0-9-]{0,40}$")
FORBIDDEN_CARRIERS = ("basis", "notes", "roster", "students", "gradebook", "grades",
                      "accommodations", "performance")
# The high-risk carriers, the logistics probes, the email/phone shapes, the private-path shape, and
# the syllabus-owned obligation probe all live in ONE place — the kernel's own screens module — and
# are applied here through ONE entry point. No parallel token list survives in this checker, and no
# successor surface depends on the legacy section-neutrality lexicon.
DATE_RX = re.compile(r"^\d{4}-\d{2}-\d{2}$")
DECISION_ID_RX = re.compile(r"^[a-z0-9][a-z0-9-]{1,60}$")


def normalize_statement(text):
    """THE one narrow normalization a selected claim may apply: whitespace runs (including
    newlines) collapse to single spaces and the edges are trimmed. Nothing else — no semantic
    equivalence, no model judgment, no paraphrase."""
    return " ".join(str(text or "").split())


def _statement_problems(text, where):
    """One admitted human string, screened by the kernel's own canonical instructor-text screen."""
    return screens.instructor_text_problems([(where, text)])


def _shape_sentence(value, tag, control_ref):
    if not isinstance(value, str) or not value.strip():
        return ["%s.value must be one non-empty sentence for control %s" % (tag, control_ref)]
    if len(value) > 300:
        return ["%s.value is longer than 300 characters; %s names ONE move" % (tag, control_ref)]
    return []


def _filled_string(value):
    """A leaf must BE a string, not merely stringify into one. `screens.string_leaves` deliberately
    yields nothing for a non-string, so a coerced test would let a dict or list leaf pass structural
    validation and then be skipped by the privacy screen — the exact smuggling route."""
    return isinstance(value, str) and bool(value.strip())


def _shape_confusion_list(value, tag, control_ref):
    if not isinstance(value, list) or not value:
        return ["%s.value must be a non-empty list of {confusion, one_line_fix} for control %s"
                % (tag, control_ref)]
    problems = []
    for i, item in enumerate(value):
        if not isinstance(item, dict) or sorted(item) != ["confusion", "one_line_fix"] \
                or any(not _filled_string(item.get(k)) for k in item):
            problems.append("%s.value[%d] must be exactly {confusion, one_line_fix}, both filled "
                            "with text" % (tag, i))
    return problems


def _shape_scope_pair(value, tag, control_ref):
    if not isinstance(value, dict) or sorted(value) != ["explicitly_out", "in_scope"]:
        return ["%s.value must be exactly {in_scope, explicitly_out} for control %s"
                % (tag, control_ref)]
    problems = []
    for k in ("in_scope", "explicitly_out"):
        v = value.get(k)
        if not isinstance(v, list) or not v or any(not _filled_string(x) for x in v):
            problems.append("%s.value.%s must be a non-empty list of statements" % (tag, k))
    return problems


# The closed set of value shapes THIS RUNTIME can enforce. A pinned profile may declare any of
# these against any control; it may not declare one that is absent here.
VALUE_SHAPES = {"sentence": _shape_sentence,
                "confusion_list": _shape_confusion_list,
                "scope_pair": _shape_scope_pair}


def normalize_controls(profile_record):
    """Read a PINNED content profile's own `teaching_controls` block into the ONE normalized
    representation every consumer uses, and report every grammar problem found doing it.

    This is the inversion the independent review required: the profile is the authority, and this
    function is the only reader of its declarations. Returns (controls, problems)."""
    problems = []
    controls = {}
    declared = (profile_record or {}).get("teaching_controls")
    if not isinstance(declared, list) or not declared:
        return controls, ["the content profile declares no teaching_controls list — the control "
                          "authority is the pinned profile, and a profile that declares none "
                          "authorizes no teaching control at all"]
    for i, entry in enumerate(declared):
        tag = "teaching_controls[%d]" % i
        if not isinstance(entry, dict):
            problems.append("%s is not a mapping" % tag)
            continue
        for k in entry:
            if str(k) not in CONTROL_FIELDS:
                problems.append("%s carries unknown key %r; the control declaration grammar is "
                                "closed" % (tag, k))
        cid = str(entry.get("control_id") or "")
        if not CONTROL_ID_RX.match(cid):
            problems.append("%s control_id %r is not a lowercase identifier" % (tag, cid))
            continue
        if cid in controls:
            problems.append("%s repeats control_id %r" % (tag, cid))
            continue
        scope = entry.get("selection_scope")
        if scope not in SELECTION_SCOPES:
            problems.append("%s selection_scope %r is outside %s — an unscoped control cannot say "
                            "what a citing decision must bind" % (tag, scope, list(SELECTION_SCOPES)))
        options = entry.get("option_set")
        shape = entry.get("value_shape")
        if (options is None) == (shape is None):
            problems.append("%s must declare exactly one of option_set or value_shape — a control "
                            "with neither types nothing, and one with both types two things" % tag)
        if options is not None:
            if not isinstance(options, list) or not options:
                problems.append("%s option_set must be a non-empty list" % tag)
                options = None
            elif len(set(map(str, options))) != len(options):
                problems.append("%s option_set repeats an option" % tag)
                options = None
            elif any(not OPTION_RX.match(str(o or "")) for o in options):
                problems.append("%s option_set carries an option that is not a lowercase "
                                "identifier" % tag)
                options = None
        if shape is not None and shape not in VALUE_SHAPES:
            problems.append("%s declares value_shape %r, which this runtime cannot enforce (it "
                            "enforces %s) — a shape nothing validates is decoration, and a profile "
                            "may not declare one" % (tag, shape, sorted(VALUE_SHAPES)))
            shape = None
        if scope not in SELECTION_SCOPES or (options is None) == (shape is None):
            # A declaration this reader could not normalize is OMITTED, never inserted half-formed:
            # a consumer that reports the grammar problem and keeps going must not then find a
            # usable-looking entry for the very control that failed to parse.
            problems.append("%s could not be normalized, so control %r is not admitted as a "
                            "governed control at all" % (tag, cid))
            continue
        controls[cid] = {"selection_scope": scope,
                         "option_set": tuple(str(o) for o in options) if options else None,
                         "value_shape": str(shape) if shape else None,
                         "gloss": str(entry.get("gloss") or "")}
    return controls, problems



def normalize_decision_kinds(profile_record):
    """Read a PINNED content profile's own `decision_kinds` block into the ONE normalized
    representation every consumer uses. Returns (kinds, problems).

    The same inversion the controls already went through. A profile may declare which human-decision
    kinds exist; it may NOT declare a carrier this runtime cannot bind or a value shape nothing can
    enforce — a declaration nothing validates is decoration. An entry that cannot be normalized is
    OMITTED, so no consumer finds a usable-looking record for a kind that failed to parse."""
    problems = []
    kinds = {}
    declared = (profile_record or {}).get("decision_kinds")
    if not isinstance(declared, list) or not declared:
        return kinds, ["the content profile declares no decision_kinds list — the kind authority is "
                       "the pinned profile, and a profile that declares none admits no recorded "
                       "human decision at all"]
    control_bearing = []
    for i, entry in enumerate(declared):
        tag = "decision_kinds[%d]" % i
        if not isinstance(entry, dict):
            problems.append("%s is not a mapping" % tag)
            continue
        for k in entry:
            if str(k) not in DECISION_KIND_FIELDS:
                problems.append("%s carries unknown key %r; the declaration grammar is closed"
                                % (tag, k))
        name = str(entry.get("kind") or "")
        if not KIND_RX.match(name):
            problems.append("%s kind %r is not a lowercase identifier" % (tag, name))
            continue
        if name in kinds:
            problems.append("%s repeats kind %r" % (tag, name))
            continue
        carrier = entry.get("carrier")
        if carrier not in DECISION_CARRIERS:
            problems.append("%s declares carrier %r, which this runtime cannot bind (it binds %s) "
                            "— a carrier nothing binds is decoration, and a profile may not declare "
                            "one" % (tag, carrier, list(DECISION_CARRIERS)))
            continue
        shape = entry.get("value_shape")
        scopes = entry.get("selection_scopes")
        if carrier == "control_ref":
            control_bearing.append(name)
            if shape is not None:
                problems.append("%s carries control_ref AND declares a value_shape — the cited "
                                "control's own declaration types the value, so two declarations "
                                "would type one thing" % tag)
                continue
            if scopes is not None:
                problems.append("%s carries control_ref AND declares selection_scopes — the cited "
                                "control's own selection_scope decides" % tag)
                continue
            scopes = None
        else:
            if shape is not None and shape not in VALUE_SHAPES:
                problems.append("%s declares value_shape %r, which this runtime cannot enforce "
                                "(it enforces %s)" % (tag, shape, sorted(VALUE_SHAPES)))
                continue
            if not isinstance(scopes, list) or not scopes or                     any(sc not in DECISION_SCOPE_VOCAB for sc in scopes):
                problems.append("%s must declare a non-empty selection_scopes drawn from %s — a "
                                "non-control kind that names no scope cannot say what a citing "
                                "decision must bind" % (tag, list(DECISION_SCOPE_VOCAB)))
                continue
            scopes = tuple(str(sc) for sc in scopes)
        kinds[name] = {"carrier": carrier,
                       "value_shape": str(shape) if shape else None,
                       "selection_scopes": scopes,
                       "gloss": str(entry.get("gloss") or "")}
    if len(control_bearing) != 1:
        problems.append("exactly one decision kind must carry `control_ref` (found %s) — zero makes "
                        "the profile's teaching_controls unreachable, and more than one has two "
                        "kinds claiming a binding this runtime implements once"
                        % (control_bearing or "none"))
    return kinds, problems


def control_bearing_kind(kinds):
    """The one kind whose declared carrier is `control_ref`, or None."""
    for name, spec in sorted(kinds.items()):
        if spec.get("carrier") == "control_ref":
            return name
    return None


def canonical_decision_kinds():
    """The canonical synthetic profile's decision kinds, loaded EXPLICITLY. Standalone use only — a
    governed runtime act reads its kinds from the plan's pinned, digest-verified profile and never
    falls back to this."""
    with open(CANONICAL_PROFILE, encoding="utf-8") as fh:
        record = yaml.safe_load(fh)
    kinds, problems = normalize_decision_kinds(record)
    if problems:
        raise ValueError("the canonical content profile's decision kinds do not validate: %s"
                         % problems[0])
    return kinds


def canonical_controls():
    """The canonical synthetic profile's controls, loaded EXPLICITLY. Standalone use only — a
    governed runtime act reads its controls from the plan's pinned, digest-verified profile and
    never falls back to this."""
    with open(CANONICAL_PROFILE, encoding="utf-8") as fh:
        record = yaml.safe_load(fh)
    controls, problems = normalize_controls(record)
    if problems:
        raise ValueError("the canonical content profile's control declarations do not validate: %s"
                         % problems[0])
    return controls


def value_problems(control_ref, value, tag, controls):
    """The PINNED PROFILE's declared option_set / value_shape are MATERIAL: a decision carries a
    typed value and it is validated against what the profile says that control types.

    And the side channel is closed: EVERY admitted string leaf of the typed value is screened
    exactly as the statement is. The leaf walk is generic, so a value shape the profile declares
    tomorrow is screened the same day it is admitted."""
    problems = []
    spec = controls.get(control_ref) or {}
    options = spec.get("option_set")
    shape = spec.get("value_shape")
    if options:
        if value not in options:
            problems.append("%s.value %r is outside control %s's closed option set %s"
                            % (tag, value, control_ref, list(options)))
    elif shape:
        problems.extend(VALUE_SHAPES[shape](value, tag, control_ref))
    else:
        # NO SILENT NO-OP. A control whose normalized spec types nothing cannot have its value
        # validated, and skipping quietly is how an unvalidated value reaches a governed record.
        problems.append("%s cites control %s, whose declaration types no value (neither a closed "
                        "option set nor a value shape) — nothing validates its typed value, so it "
                        "is refused rather than admitted unchecked" % (tag, control_ref))
    for label, text in screens.string_leaves(value, "%s.value" % tag):
        problems.extend(screens.instructor_text_problems([(label, text)]))
    return problems


def validate_record(d, controls, kinds, course_label=None, term=None, course_version=None,
                    offering=None, meeting_scopes=None, week=None):
    """`controls` is the normalized control authority read from the plan's PINNED content profile.
    It is a required argument on purpose: there is no silent fallback to the canonical record, so a
    governed act cannot validate teaching decisions against semantics no plan pinned."""
    errs = []

    def err(msg):
        errs.append(msg)

    if not isinstance(controls, dict) or not controls:
        return ["no pinned control authority was supplied — control identities, scopes, option "
                "sets, and value shapes come from the plan's pinned content profile, and nothing "
                "validates a teaching decision without them"]
    if not isinstance(kinds, dict) or not kinds:
        return ["no pinned decision-kind authority was supplied — which human-decision kinds exist, "
                "what each carries, and what each types come from the plan's pinned content "
                "profile, and nothing validates a decision without them"]
    control_kind = control_bearing_kind(kinds)
    if not isinstance(d, dict):
        return ["instructor-input record is not a mapping"]
    for k in d:
        if str(k) in FORBIDDEN_CARRIERS:
            err("carries the forbidden field %r — a free-text side channel never returns" % k)
        elif str(k) not in RECORD_FIELDS and str(k) != "expect_error_contains":
            err("carries unknown key %r; the grammar is closed" % k)
    if d.get("schema_type") != SCHEMA:
        err("schema_type must be %s (found %r)" % (SCHEMA, d.get("schema_type")))
    for f in ("record_id", "course_label", "term", "course_version", "offering", "input_version"):
        if not str(d.get(f) or "").strip():
            err("missing %s — instructor input binds ONE course, term, course version, offering, "
                "and record version exactly" % f)
    for field, bound, what in (("course_label", course_label, "course"),
                               ("term", term, "term"),
                               ("course_version", course_version, "course version"),
                               ("offering", offering, "offering")):
        if bound is not None and str(d.get(field)) != str(bound):
            err("the record names %s %r and the plan binds %r — exact %s binding; a sibling "
                "offering's teaching decisions are a different instructor's decisions"
                % (what, d.get(field), bound, what))

    att = d.get("privacy_attestation")
    if not isinstance(att, dict):
        err("missing privacy_attestation — free pedagogical text cannot be proven clean by a "
            "scanner, so a named human attests it")
    else:
        for k in att:
            if str(k) not in ATTESTATION_FIELDS:
                err("privacy_attestation carries unknown key %r" % k)
        who = str(att.get("attested_by") or "")
        if not who.strip():
            err("privacy_attestation names no human")
        else:
            if _adg.non_human_author(who):
                err("privacy_attestation.attested_by %r is not a named human — an attestation is a "
                    "person's statement, and a harness, a model, or a runtime cannot make it" % (who,))
        if not DATE_RX.match(str(att.get("attested_on") or "")):
            err("privacy_attestation.attested_on must be YYYY-MM-DD")
        if normalize_statement(att.get("statement")) != ATTESTATION_STATEMENT:
            err("privacy_attestation.statement is not the exact attestation literal — a reworded "
                "attestation attests something else")

    decisions = d.get("decisions")
    if not isinstance(decisions, list):
        err("decisions must be a list")
        decisions = []
    seen = set()
    for i, dec in enumerate(decisions):
        tag = "decisions[%d]" % i
        if not isinstance(dec, dict):
            err("%s is not a mapping" % tag)
            continue
        for k in dec:
            if str(k) in FORBIDDEN_CARRIERS:
                err("%s carries the forbidden field %r" % (tag, k))
            elif str(k) not in DECISION_FIELDS:
                err("%s carries unknown key %r; the decision grammar is closed" % (tag, k))
        did = str(dec.get("decision_id") or "")
        if not DECISION_ID_RX.match(did):
            err("%s decision_id %r is not a lowercase slug" % (tag, did))
        elif did in seen:
            err("%s repeats decision_id %r" % (tag, did))
        seen.add(did)
        kind = dec.get("kind")
        if kind not in kinds:
            err("%s kind %r is outside %s — the admissible decision kinds are the pinned content "
                "profile's own declaration" % (tag, kind, sorted(kinds)))
        kind_spec = kinds.get(kind) or {}
        cr = dec.get("control_ref")
        if kind == control_kind:
            if cr not in controls:
                # THE DIAGNOSTIC NAMES THE PROFILE'S KIND, NOT A LITERAL (V01-008). The LOGIC
                # here already followed the pinned profile's declaration; only the message still
                # said `teaching_control`, so a renamed kind produced a refusal naming a kind that
                # no longer existed.
                err("%s is a %r decision — this profile's control-bearing kind — but names no "
                    "control the pinned content profile declares (found %r; the profile declares "
                    "%s)" % (tag, kind, cr, sorted(controls)))
            else:
                errs.extend(value_problems(cr, dec.get("value"), tag, controls))
        elif kind in kinds:
            # A NON-CONTROL KIND is validated against its OWN declared semantics, never against a
            # name: what it may carry, what it types, and which scopes it may name are the pinned
            # profile's declaration (V01-006).
            if cr is not None:
                err("%s is %r, whose declared carrier is `none`, but names a control_ref — only "
                    "the control-bearing kind cites a governed teaching control" % (tag, kind))
            shape = kind_spec.get("value_shape")
            if shape is None:
                if dec.get("value") is not None:
                    err("%s is %r, which its profile declares types no value, but carries one"
                        % (tag, kind))
            else:
                errs.extend(VALUE_SHAPES[shape](dec.get("value"), tag, kind))
            for label, text in screens.string_leaves(dec.get("value"), "%s.value" % tag):
                errs.extend(screens.instructor_text_problems([(label, text)]))
            scopes = kind_spec.get("selection_scopes") or ()
            if scopes and dec.get("scope") not in scopes:
                err("%s is %r-scoped and its profile declares kind %r admissible only at %s"
                    % (tag, dec.get("scope"), kind, list(scopes)))
        decider = str(dec.get("decided_by") or "")
        if not decider.strip():
            err("%s names no human decider" % tag)
        else:
            if _adg.non_human_author(decider):
                err("%s decided_by %r is not a named human — a harness, a model, or a runtime may "
                    "carry a decision but never be the one who made it" % (tag, decider))
        if not DATE_RX.match(str(dec.get("decided_on") or "")):
            err("%s decided_on must be YYYY-MM-DD" % tag)
        scope = dec.get("scope")
        if scope not in ("term", "week", "meeting"):
            err("%s scope must be term, week, or meeting — an unscoped decision is the one that "
                "gets carried forward by accident" % tag)
        w = dec.get("week")
        ms = dec.get("meeting_scope")
        spec = controls.get(cr) or {}
        control_scope = spec.get("selection_scope")
        # THE SCOPE CHAIN IS MATERIAL: a meeting-scoped control binds a week AND one exact
        # schedule-derived meeting; a term-scoped control binds neither.
        if control_scope == "meeting" and scope != "meeting":
            err("%s cites the MEETING-scoped control %s but is %r-scoped — a meeting control binds "
                "one exact meeting, and a week-only or term-only decision cannot ground it"
                % (tag, cr, scope))
        if control_scope == "term" and scope != "term":
            err("%s cites the TERM-scoped control %s but is %r-scoped" % (tag, cr, scope))
        if scope in ("week", "meeting"):
            if not isinstance(w, int) or isinstance(w, bool) or w < 1:
                err("%s is %s-scoped but names no positive integer week — such a decision binds "
                    "its named week only and is never silently carried forward" % (tag, scope))
            elif week is not None and w != week:
                err("%s binds week %r and the plan's selected week is %r — a sibling week's "
                    "decision is never carried in" % (tag, w, week))
        elif w is not None:
            err("%s is term-scoped but names a week" % tag)
        if scope == "meeting":
            if not isinstance(ms, str) or not SCOPE_ID_RX.match(ms or ""):
                err("%s is meeting-scoped but names no meeting_scope slug — the meeting a decision "
                    "binds is exact, never inferred" % tag)
            elif meeting_scopes is not None and ms not in meeting_scopes:
                err("%s binds meeting %r, which the schedule-derived meetings of this week do not "
                    "declare (%s) — a dropped, unknown, or sibling meeting binds nothing"
                    % (tag, ms, list(meeting_scopes)))
        elif ms is not None:
            err("%s is %s-scoped but names a meeting_scope" % (tag, scope))
        statement = str(dec.get("statement") or "")
        if not statement.strip():
            err("%s carries no statement" % tag)
        else:
            errs.extend(_statement_problems(statement, "%s statement" % tag))
    return errs


def validate_path(path, controls, kinds, course_label=None, term=None, course_version=None,
                  offering=None, meeting_scopes=None, week=None):
    try:
        with open(path, encoding="utf-8") as fh:
            d = yaml.safe_load(fh)
    except yaml.YAMLError as e:
        return ["malformed YAML (%s)" % str(e).splitlines()[0]]
    except OSError as e:
        return ["unreadable instructor-input record: %s" % e]
    return validate_record(d, controls, kinds, course_label=course_label, term=term,
                           course_version=course_version, offering=offering,
                           meeting_scopes=meeting_scopes, week=week)


def self_test():
    import copy
    errs = []
    # EXPLICIT, never a fallback: a standalone self-test names the canonical synthetic profile it
    # reads its control authority from.
    try:
        controls = canonical_controls()
        kinds = canonical_decision_kinds()
    except (OSError, ValueError, yaml.YAMLError) as e:
        return ["the canonical content profile's authority could not be read: %s" % e]
    clean_path = os.path.join(FIXTURES, "instructor_input", "teaching_decisions.yml")
    with open(clean_path, encoding="utf-8") as fh:
        clean = yaml.safe_load(fh)
    base_identity = {"course_label": "STAT 20100", "term": "Fall 2099",
                     "course_version": "course-version-2099", "offering": "02",
                     "meeting_scopes": ("monday", "wednesday", "friday"), "week": 5}
    found = validate_record(clean, controls, kinds, **base_identity)
    if found:
        errs.append("clean fixture record rejected: %s" % found[:3])
    if not validate_record(clean, {}, kinds, **base_identity):
        errs.append("a record validated with NO pinned control authority — the profile is the "
                    "authority and its absence is a refusal, never a permissive default")

    bad = sorted(glob.glob(os.path.join(FIXTURES, "instructor_input",
                                        "instructor_input.*.bad.yml")))
    if not bad:
        errs.append("self-test found no bad instructor-input fixtures")
    for p in bad:
        b = os.path.basename(p)
        found = validate_path(p, controls, kinds, **base_identity)
        if not found:
            errs.append("bad fixture %s was NOT rejected" % b)
            continue
        with open(p, encoding="utf-8") as fh:
            dd = yaml.safe_load(fh) or {}
        want = str(dd.get("expect_error_contains") or "").strip() if isinstance(dd, dict) else ""
        if not want:
            errs.append("bad fixture %s declares no expect_error_contains" % b)
        elif not any(want in e for e in found):
            errs.append("bad fixture %s refused for the wrong reason: wanted %r, got %r"
                        % (b, want, found[:3]))

    def _dec(m, did):
        return next(x for x in m["decisions"] if x["decision_id"] == did)

    mutations = {
        "wrong course": ({"course_label": "STAT 99999"}, lambda m: None),
        "wrong term": ({"term": "Spring 2099"}, lambda m: None),
        "sibling offering's decisions": ({"offering": "01"}, lambda m: None),
        "sibling course version": ({"course_version": "course-version-2098"}, lambda m: None),
        "offering missing": ({}, lambda m: m.pop("offering")),
        "meeting control given only a week": ({}, lambda m: _dec(m, "wk05-mon-emphasis").update(
            {"scope": "week", "meeting_scope": None})),
        "meeting decision for an unknown meeting": ({}, lambda m: _dec(
            m, "wk05-mon-emphasis").update({"meeting_scope": "saturday"})),
        "meeting decision for a sibling week": ({}, lambda m: _dec(
            m, "wk05-mon-emphasis").update({"week": 6})),
        "term control given a meeting": ({}, lambda m: _dec(m, "term-interaction").update(
            {"scope": "meeting", "week": 5, "meeting_scope": "monday"})),
        "term control carrying a week": ({}, lambda m: _dec(m, "term-interaction").update(
            {"week": 5})),
        "option outside the closed set": ({}, lambda m: _dec(m, "term-interaction").update(
            {"value": "improvise"})),
        "malformed confusion list": ({}, lambda m: _dec(m, "wk05-wed-confusion").update(
            {"value": ["just a string"]})),
        "malformed scope pair": ({}, lambda m: _dec(m, "wk05-fri-scope").update(
            {"value": {"in_scope": []}})),
        "typed value dropped": ({}, lambda m: _dec(m, "term-interaction").pop("value")),
        "accessibility decision carrying a control value": ({}, lambda m: _dec(
            m, "term-access-prep").update({"value": "quiet_class_fallback"})),
        "missing attestation": ({}, lambda m: m.pop("privacy_attestation")),
        "machine attestor": ({}, lambda m: m["privacy_attestation"].update(
            {"attested_by": "screening bot"})),
        "reworded attestation": ({}, lambda m: m["privacy_attestation"].update(
            {"statement": "I promise this is fine."})),
        "basis field returns": ({}, lambda m: m["decisions"][0].update({"basis": "because"})),
        "roster carrier": ({}, lambda m: m.update({"roster": []})),
        "grade token": ({}, lambda m: m["decisions"][0].update(
            {"statement": "Curve the grades gently this week."})),
        "accommodation token": ({}, lambda m: m["decisions"][0].update(
            {"statement": "One accommodation needs extended time."})),
        "email shape": ({}, lambda m: m["decisions"][0].update(
            {"statement": "Write to casey.quill@example.edu first."})),
        "machine decider": ({}, lambda m: m["decisions"][0].update(
            {"decided_by": "planning assistant bot"})),
        "unscoped decision": ({}, lambda m: m["decisions"][0].update({"scope": "always"})),
        "week scope without week": ({}, lambda m: (m["decisions"][2].pop("week"),)),
        "term scope with week": ({}, lambda m: m["decisions"][0].update({"week": 5})),
        "control on accessibility": ({}, lambda m: m["decisions"][1].update(
            {"control_ref": "interaction_model"})),
        "teaching control without ref": ({}, lambda m: m["decisions"][0].pop("control_ref")),
        "duplicate decision id": ({}, lambda m: m["decisions"].append(dict(m["decisions"][0]))),
        "unknown decision key": ({}, lambda m: m["decisions"][0].update({"mood": "hopeful"})),
        # THE TYPED-VALUE SIDE CHANNEL (V01-005). Every string leaf of every value shape is
        # screened exactly as the statement is; before this repair each of these passed.
        "email inside a sentence value": ({}, lambda m: _dec(m, "wk05-mon-emphasis").update(
            {"value": "Ask casey.quill@example.edu before class."})),
        "phone inside a sentence value": ({}, lambda m: _dec(m, "wk05-mon-emphasis").update(
            {"value": "Call 555-867-5309 if the projector fails."})),
        "clock time inside a sentence value": ({}, lambda m: _dec(m, "wk05-mon-emphasis").update(
            {"value": "Start the comparison at 10:30 sharp."})),
        "performance carrier inside a sentence value": ({}, lambda m: _dec(
            m, "wk05-mon-emphasis").update({"value": "Push the ones whose scores slipped."})),
        "roster carrier inside a confusion list": ({}, lambda m: _dec(
            m, "wk05-wed-confusion")["value"][0].update({"confusion": "The roster shows drift."})),
        "accommodation detail inside a confusion-list fix": ({}, lambda m: _dec(
            m, "wk05-wed-confusion")["value"][0].update(
                {"one_line_fix": "Give the 504 student extra time."})),
        "syllabus obligation inside a scope pair": ({}, lambda m: _dec(
            m, "wk05-fri-scope")["value"]["in_scope"].append(
                "This section counts towards the course grade.")),
        "local path inside a scope pair": ({}, lambda m: _dec(
            m, "wk05-fri-scope")["value"]["explicitly_out"].append(
                "Skip whatever sits in D:/private/keys.")),
        "LMS shell inside a scope pair": ({}, lambda m: _dec(
            m, "wk05-fri-scope")["value"]["in_scope"].append("Mirror the Canvas module order.")),
        "nested value structure that is not the declared shape": ({}, lambda m: _dec(
            m, "wk05-wed-confusion").update({"value": [{"confusion": {"nested": "wrong"}}]})),
    }
    for name, (kwargs, mutate) in mutations.items():
        m = copy.deepcopy(clean)
        try:
            mutate(m)
        except Exception as e:
            errs.append("mutation %s failed to apply: %s" % (name, e))
            continue
        base = dict(base_identity)
        base.update(kwargs)
        if not validate_record(m, controls, kinds, **base):
            errs.append("mutation not caught: %s" % name)

    # --- the profile IS the authority, proven material in both directions (V01-005) --------------
    def _ctl(record, cid):
        return next(c for c in record["teaching_controls"] if c["control_id"] == cid)

    with open(CANONICAL_PROFILE, encoding="utf-8") as fh:
        canonical_record = yaml.safe_load(fh)

    # (a) TIGHTENING a pinned declaration refuses a record the canonical profile admits — with no
    #     edit to any code path, only to the profile the plan pins.
    tighten = {
        "a term control re-declared meeting-scoped now demands a meeting binding":
            lambda r: _ctl(r, "interaction_model").update({"selection_scope": "meeting"}),
        "a meeting control re-declared term-scoped now refuses its meeting binding":
            lambda r: _ctl(r, "meeting_emphasis").update({"selection_scope": "term"}),
        "narrowing an option set refuses the value the record carries":
            lambda r: _ctl(r, "interaction_model").update({"option_set": ["discussion_led"]}),
        "swapping a value shape refuses the value the record carries":
            lambda r: _ctl(r, "meeting_emphasis").update({"value_shape": "confusion_list",
                                                          "option_set": None}),
        "dropping a cited control refuses every decision that cites it":
            lambda r: r["teaching_controls"].remove(_ctl(r, "named_confusion")),
    }
    for name, mutate in tighten.items():
        rec = copy.deepcopy(canonical_record)
        mutate(rec)
        rec["teaching_controls"] = [{k: v for k, v in c.items() if v is not None}
                                    for c in rec["teaching_controls"]]
        ctl, probs = normalize_controls(rec)
        if probs:
            errs.append("profile case %r produced a grammar problem instead of a verdict: %s"
                        % (name, probs[:2]))
            continue
        if not validate_record(copy.deepcopy(clean), ctl, kinds, **base_identity):
            errs.append("profile declaration is NOT material: %s" % name)

    # (b) WIDENING a pinned option set ADMITS a value the canonical closed set refuses. Materiality
    #     that only ever refuses would be indistinguishable from a hard-coded table.
    widened = copy.deepcopy(clean)
    _dec(widened, "term-interaction")["value"] = "improvise"
    if not validate_record(copy.deepcopy(widened), controls, kinds, **base_identity):
        errs.append("the canonical option set admitted a value outside it")
    rec = copy.deepcopy(canonical_record)
    _ctl(rec, "interaction_model")["option_set"].append("improvise")
    ctl, probs = normalize_controls(rec)
    if probs:
        errs.append("widening the canonical option set produced a grammar problem: %s" % probs[:2])
    elif validate_record(copy.deepcopy(widened), ctl, kinds, **base_identity):
        errs.append("widening a pinned option set did NOT admit the value it now declares — the "
                    "profile is not actually the authority")

    # (c) The profile's own declaration grammar refuses what this runtime cannot enforce.
    grammar = {
        "an unenforceable value shape": lambda r: _ctl(r, "meeting_emphasis").update(
            {"value_shape": "freeform_blob"}),
        "a control declaring neither an option set nor a shape": lambda r: _ctl(
            r, "meeting_emphasis").pop("value_shape"),
        "a control declaring both": lambda r: _ctl(r, "meeting_emphasis").update(
            {"option_set": ["a", "b"]}),
        "an unknown selection scope": lambda r: _ctl(r, "site_role").update(
            {"selection_scope": "semester"}),
        "a repeated control id": lambda r: r["teaching_controls"].append(
            copy.deepcopy(_ctl(r, "site_role"))),
        "an unknown declaration key": lambda r: _ctl(r, "site_role").update({"mood": "hopeful"}),
        "no controls at all": lambda r: r.update({"teaching_controls": []}),
    }
    for name, mutate in grammar.items():
        rec = copy.deepcopy(canonical_record)
        mutate(rec)
        _, probs = normalize_controls(rec)
        if not probs:
            errs.append("the control-declaration grammar accepted %s" % name)
    return errs


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--path", help="an instructor-input YAML to validate")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args(argv)
    if args.self_test:
        errs = self_test()
        for e in errs:
            print("SELF-TEST FAIL: %s" % e)
        print("check_weekly_instructor_guide_instructor_input self-test: %s"
              % ("FAIL" if errs else "OK"))
        return 1 if errs else 0
    if args.path:
        try:
            controls = canonical_controls()
            kinds = canonical_decision_kinds()
        except (OSError, ValueError, yaml.YAMLError) as e:
            print("ERROR: %s" % e)
            return 1
        errs = validate_path(args.path, controls, kinds)
        print(CHECK_ID)
        print("  control authority: the CANONICAL profile at %s, loaded explicitly for this "
              "standalone check; a governed act reads its controls from the plan's pinned, "
              "digest-verified profile instead"
              % os.path.relpath(CANONICAL_PROFILE, ROOT).replace("\\", "/"))
        for e in errs:
            print("  ERROR: %s" % e)
        print("RESULT: %d ERROR" % len(errs))
        return 1 if errs else 0
    parser.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
