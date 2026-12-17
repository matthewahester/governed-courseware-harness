#!/usr/bin/env python3
"""authoring_draft_grant — AW-1: the human-issued `draft` grant that makes ONE RP-1 plan runnable.

WHAT GAP THIS CLOSES. RP-1 ends by RECORDING that a future weekly Authoring run would need `draft`
authorization, and having no path that grants it. That was correct and it was also a dead end: the plan could
never become runnable, so nothing downstream could be built or tested against it. This module is the narrow
seam that a human — and only a human — uses to close that gap for ONE plan, ONE target, ONE composition, and
ONE bounded staging root.

WHAT IT IS NOT. It is not an authorization service. It has no role model, no scopes, no delegation, no
expiry policy engine, and no ladder of its own: the one authorization it carries is `draft`, which already
exists in the run grammar, and it may never raise it. It grants no read of private assessment material, no
apply, no promotion, no publication, no release, and no LMS write. Holding one lets exactly one bounded
candidate-preparation run happen, outside the accepted course.

THE ONE RULE EVERYTHING ELSE SERVES: THE HARNESS MAY NEVER BE THE AUTHOR OF A GRANT.
This module deliberately exposes NO function that mints, issues, forges, upgrades, or self-signs a grant. It
can only LOAD one a human wrote, MEASURE it against a plan and a world, and REFUSE. `validate_v3_authoring_
preview.py` asserts that absence by source inspection, in the same style as
`polish_workbench.runtime_purity_problems`, so the property is discharged rather than merely intended.

FOUR THINGS THAT ARE NOT EACH OTHER (the RP-1 sequence, extended by one):

    a RECOMMENDATION is not a SELECTION      (RP-1)
    a SELECTION      is not an AUTHORIZATION (RP-1 recorded the gap; this module is the gap's only door)
    an AUTHORIZATION is not an EXECUTION     (a valid grant makes a plan runnable; running it is separate)
    an EXECUTION     is not an ACCEPTANCE    (a produced candidate is observed, never declared adequate)

BINDING, NOT NAMING. A grant that named its plan by id alone would still authorize a plan whose content had
been edited afterwards. Every binding here is by DIGEST over the authorization-bearing content: the plan's
own immutable digest, the target artifact's observed digest at issuance, and the exact staging root. Change
any of them and the grant stops matching — fail closed, never "close enough".

Evidence, not certification. A valid grant is evidence that a named human authorized one bounded preparation
run. It certifies no pedagogy, no correctness, no accessibility, and no readiness.
"""
import argparse
import hashlib
import io
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import yaml  # noqa: E402

import _authoring_runtime as _art  # noqa: E402  (the Authoring runtime's own named-human marker set)
import _name_screen  # noqa: E402  (the shared name matcher every name screen applies)
import check_ap_operation_grant as _apg  # noqa: E402  (the repository's grant-FABRICATION vocabulary)
import check_polish_external_operation_structure as ceos  # noqa: E402  (the human-authorizer gate)
import polish_workbench as wb  # noqa: E402  (the SINGLE canonical-digest primitive)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SCHEMA = "weekly_authoring_draft_grant"
GRANT_VERSION = "0.1.0"

# The one authorization this grant may carry. Recorded as a constant so a grant asking for anything else is
# refused by identity rather than by a range check that could quietly widen.
AUTHORIZATION = "draft"
PURPOSE = "author"
LANE = "authoring"
PERMITTED_SURFACES = ("public",)

# How a human's decision reached the record. `explicit_grant_file` is the hand-authored audit path;
# `direct_human_approval` is reserved for an interface that materializes a record behind a plain-language
# approval. Both name a HUMAN as the decider; neither lets the recorder BE the decider.
DECISION_SOURCES = ("explicit_grant_file", "direct_human_approval")

# =====================================================================================================
# THE EXERCISE LEDGER — an ORDERED EVENT HISTORY, not a status field
#
# AW-1 recorded use as a settled state and derived it from whether the staging root's bytes had changed.
# That was wrong in a way that only shows up on the unhappy path: a run that wrote a candidate and then
# cleaned up after itself restored the staging root byte-for-byte, so the digest said "nothing happened"
# and the grant went back to unused — one approval, two runs. Use is not a property of the filesystem's
# final state. It is a property of whether the authorized WRITE BOUNDARY was crossed, which is an event.
#
# So the ledger records events, in order, hash-chained. `write_started` is the boundary: once it is
# appended, no later event and no filesystem outcome can return the grant to unused. That is what
# MONOTONIC means here, and it is the whole point of the change.
# =====================================================================================================
E_RESERVED = "reserved"                    # the single use is claimed; nothing has been written
E_WRITE_STARTED = "write_started"          # THE BOUNDARY. Past this, the grant is spent, whatever follows.
E_SUCCEEDED = "exercised_successfully"     # the authorized write completed
E_FAILED = "exercised_failed"              # the write boundary was crossed and the run did not complete
E_RELEASED = "released"                    # the run stopped BEFORE the boundary; the grant is still unused

EVENTS = (E_RESERVED, E_WRITE_STARTED, E_SUCCEEDED, E_FAILED, E_RELEASED)
TERMINAL_EVENTS = (E_SUCCEEDED, E_FAILED, E_RELEASED)
# Terminal events that are only legitimate ON THE FAR SIDE of the boundary, and the one that is only
# legitimate on the near side. A `released` recorded after `write_started` is the rollback laundering this
# model exists to refuse, and it is detected as a contradiction rather than obeyed.
POST_BOUNDARY_TERMINALS = (E_SUCCEEDED, E_FAILED)

# Exercise DISPOSITIONS — the answer to "was this grant spent, and how did that go?". Operation outcomes,
# deliberately NOT gate_status values and deliberately not a lifecycle: docs/vocabulary.md keeps those
# vocabularies apart and this adds no ordinal ladder.
NOT_EXERCISED = "not_exercised"
EXERCISED_SUCCESSFULLY = "exercised_successfully"
EXERCISED_FAILED = "exercised_failed"
# Not a disposition a run reports about itself — a reading of a ledger that cannot be trusted or completed.
INDETERMINATE = "indeterminate_fails_closed"

# Retained names for the two readings a caller asks about most.
UNUSED = NOT_EXERCISED
RESERVED = "reserved_unsettled"

EXERCISE_SCHEMA = "weekly_authoring_draft_grant_exercise"
LEDGER_VERSION = "0.2.0"
LEDGER_DIRNAME = os.path.join("_state", "authoring_preview", "grant_exercises")


def non_human_author(who, grant_id=""):
    """True if `who` is not a genuine human, under EVERY authorship gate this repository already has.

    The union is the point, and it is a union rather than a fourth vocabulary. Three gates existed, each
    written for a slightly different question, and each misses names the others catch:

      * `check_polish_external_operation_structure.non_human_authorizer` — the Polish write-authorization
        gate. Focused on model IDENTITY (`claude`, `gpt`, `assistant`, a standalone `ai`).
      * `_authoring_runtime.AUTOMATION_MARKERS` — what the bounded Authoring runtime already applies to
        `authority.granted_by` for a `draft` run. That is the SAME field asking the SAME question about the
        SAME authorization this grant carries, so applying it here is consistency, not addition. Catches
        `agent`, `runtime`, `engine`, `script`, `bot`, `automation`.
      * `check_ap_operation_grant.FABRICATION_SOURCES` — the repository's grant-fabrication vocabulary,
        applied today to an AP operation grant's `granted_by`. Catches `harness`, `resolver`, `runbook`,
        `checker`, `generated`, `derived`, `inferred`.

    AW-1 found the gap empirically: a grant authored by "the harness" passed the Polish gate alone. Picking
    one list would have left it open; writing a fourth would have added a vocabulary that drifts from the
    three it duplicates. The union fails closed, which is the required direction for an authorship boundary.

    WORDS, NOT SUBSTRINGS (CURR-AUTHORSHIP-NAME-SCREEN-V01-001). The union is two screens, run in turn. The
    Polish gate runs first, as its own screen: its whole-value and operation-id rules, then its tokens and its
    standalone `ai` under the shared name matcher. Then the union is ONE screen over the other two vocabularies
    combined (`UNION_REST_MARKERS`: `AUTOMATION_MARKERS`, sorted, then `FABRICATION_SOURCES`): it refuses a
    value only when their old substring union AND the shared name matcher both match (scripts/_name_screen.py
    states the rule, rule B). So this module reads nothing of the Polish gate's module but
    `non_human_authorizer`. The matcher reads the value's words and finds a marker as itself, as a derived form
    ("recording", "scripted", "a robot"), as a run-together of machine words ("claudebot", "llmagent"), or as a
    several-word marker run together ("selfgrant"). So "the harness", "Claude Code", "a bot", "a robot" and
    "claudebot" are refused, while "Jane Abbott", "Sam Talbot", "Pat Selfridge" and "Ann Recordon", whose names
    merely contain `bot`, `self` or `record`, pass; the union is strictly narrower than the substring union it
    replaces. KNOWN LIMITS, kept deliberately because a false ACCEPT is a machine authorizing a write: a person
    whose name is itself a marker word ("Claude" as a first name, "Ai", "Self", "Harness" or "Model" as a
    surname) is still refused, and so is a camel-cased surname whose capitalized part is one ("LeBot") or a rare
    surname that is a marker plus listed suffixes ("Botes", "Stater", "Recorder", "Modeler"); a marker run
    together with an ordinary word ("botuser", "autoapprove", "copilotx", "authoringharness") is not refused.
    """
    text = str(who or "").strip().lower()
    if not text:
        return True
    # First the Polish gate, as its own screen: its whole-value and operation-id rules, then its tokens and its
    # standalone "ai" under rule B (it lower-cases for itself and is handed the stripped value, so the matcher
    # still sees the case changes, "ClaudeCode", that split words).
    if ceos.non_human_authorizer(str(who or "").strip(), grant_id):
        return True
    # Then ONE screen over the other two vocabularies combined: their old substring union AND rule B over
    # UNION_REST_MARKERS.
    old = (any(marker in text for marker in _art.AUTOMATION_MARKERS)
           or any(source in text for source in _apg.FABRICATION_SOURCES))
    return old and _name_screen.matches(who, UNION_REST_MARKERS)


# The union gate's second screen, its vocabulary in the order its matcher names a marker: the Authoring runtime's
# AUTOMATION_MARKERS (sorted), then the AP fabrication vocabulary. The Polish gate's tokens are not here: that gate
# is its own screen and runs first, so this module reads nothing of check_polish_external_operation_structure but
# `non_human_authorizer` (AW-1's pinned surface).
UNION_REST_MARKERS = tuple(sorted(_art.AUTOMATION_MARKERS)) + tuple(_apg.FABRICATION_SOURCES)


class GrantError(Exception):
    """The grant could not be read, or is structurally not a grant."""


class GrantRefused(GrantError):
    """A well-formed grant does not authorize this plan, target, composition, world, or run."""


# =====================================================================================================
# THE PLAN DIGEST — what "this exact plan" means
#
# A grant that named its plan by path or id would still match a plan whose content changed after issuance.
# The digest is taken over exactly the authorization-bearing content and nothing volatile, so a plan that is
# saved, reloaded, and re-read produces the same digest, while a plan whose selection, resolution, target, or
# bound evidence was edited produces a different one. `construction_space`, the human-facing prose, the
# `no_write_evidence` counters and the render text are deliberately EXCLUDED: they are description, they can
# change without changing what is authorized, and including them would make the grant brittle in the one
# direction that produces false refusals rather than false accepts.
# =====================================================================================================
PLAN_DIGEST_FIELDS = (
    "schema_type",
    "plan_state",
    "request.course_root",
    "request.target_page",
    "request.target_surface",
    "request.intent",
    "request.lane",
    "course_evidence.source_digest",
    "selection.page_construction",
    "selection.emphasis",
    "selection.production_stage",
    "selection.selected_composition",
    "selection.selected_by",
    "resolved_composition.composition",
    "resolved_composition.profile_chain",
    "resolved_composition.anatomy_profile",
    "resolved_composition.anatomy_lifecycle",
    "resolved_composition.selected_controls",
    "resolved_composition.emphasis_controls",
    "resolved_composition.invariant_evidence_policy.locked_groups",
    "planned_operation.purpose",
    "planned_operation.lane",
    "planned_operation.target_surface",
    "planned_operation.authorization_required",
    "production_stage.observed_current",
    "production_stage.requested_next",
    "production_stage.resolved_transition",
    "required.checks",
)


def _dig(record, dotted):
    node = record
    for part in dotted.split("."):
        if not isinstance(node, dict):
            return None
        node = node.get(part)
    return node


def plan_digest(plan):
    """The immutable identity of ONE resolved plan, over its authorization-bearing content only."""
    if not isinstance(plan, dict):
        raise GrantError("a plan digest was requested for something that is not a plan record")
    fields = {name: _dig(plan, name) for name in PLAN_DIGEST_FIELDS}
    return wb.canonical_digest(fields)


def file_digest(path):
    """SHA-256 of a file's raw bytes — used to record WHICH grant file a run read."""
    with io.open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


# =====================================================================================================
# loading — a grant is a FILE a human wrote, never a value a run assembled
# =====================================================================================================
def load(path):
    """Read one grant record from disk. There is deliberately no counterpart that WRITES one."""
    if not os.path.isfile(path):
        raise GrantError("no grant record at %s. A missing grant is not a weaker grant; it is none." % path)
    with io.open(path, encoding="utf-8") as fh:
        record = yaml.safe_load(fh) or {}
    if not isinstance(record, dict):
        raise GrantError("the grant record at %s is not a YAML mapping" % path)
    if record.get("schema_type") != SCHEMA:
        raise GrantError("not a %s record: %s (schema_type=%r)" % (SCHEMA, path, record.get("schema_type")))
    record = dict(record)
    record["_source_path"] = os.path.abspath(path).replace("\\", "/")
    record["_source_digest"] = file_digest(path)
    return record


# =====================================================================================================
# SHAPE — is this a grant at all, and did a human issue it?
# =====================================================================================================
REQUIRED_FIELDS = (
    "grant_id", "authorized_by", "decision_source", "issued_on",
    "plan_ref", "plan_digest",
    "course_root", "target_page", "target_page_digest",
    "page_construction", "production_stage", "resolved_composition",
    "purpose", "lane", "target_surface", "authorization",
    "staging_root", "single_use",
)

# Fields a MACHINE legitimately derives at issuance (identities of things that already exist) versus fields
# only a HUMAN may supply. The separation is the point: a fixture may supply the machine-derived binding for
# a synthetic world built moments earlier, and may never supply the authority.
HUMAN_AUTHORITY_FIELDS = ("authorized_by", "decision_maker", "issued_on", "basis", "single_use")


def shape_problems(grant):
    """Everything structurally wrong with a grant, independent of any plan. Empty list = well formed."""
    problems = []
    if not isinstance(grant, dict):
        return ["the grant is not a mapping"]
    for field in REQUIRED_FIELDS:
        value = grant.get(field)
        if value is None or (isinstance(value, str) and not value.strip()):
            problems.append("the grant declares no %s" % field)

    gid = str(grant.get("grant_id") or "")

    # --- human authority ---------------------------------------------------------------------------
    who = str(grant.get("authorized_by") or "")
    if non_human_author(who, gid):
        problems.append(
            "authorized_by %r is not a named human. A grant records HUMAN authority; a harness, a model, a "
            "runtime, a state file, a report or the operation itself may materialize a record but may never "
            "be the one who decided (OPERATING_RULES.md section 5)." % (grant.get("authorized_by"),))
    decider = grant.get("decision_maker")
    if decider is not None and non_human_author(str(decider), gid):
        problems.append("decision_maker %r is not a named human" % (decider,))
    if decider is not None and str(decider).strip() and str(decider).strip() != who.strip():
        problems.append("decision_maker %r disagrees with authorized_by %r — one grant, one decider"
                        % (decider, grant.get("authorized_by")))
    source = grant.get("decision_source")
    if source not in DECISION_SOURCES:
        problems.append("decision_source %r is not one of %s" % (source, list(DECISION_SOURCES)))
    recorded_by = grant.get("recorded_by")
    if recorded_by is not None and str(recorded_by).strip() and str(recorded_by).strip() == who.strip():
        problems.append(
            "recorded_by equals authorized_by. The interface that WROTE the file and the human who DECIDED "
            "are different roles, and collapsing them is how a machine-written record acquires human "
            "provenance.")

    # --- the operation this grant authorizes -------------------------------------------------------
    if grant.get("purpose") != PURPOSE:
        problems.append("purpose %r is not %r — this grant authorizes weekly Authoring and nothing else"
                        % (grant.get("purpose"), PURPOSE))
    if grant.get("lane") != LANE:
        problems.append("lane %r is not %r" % (grant.get("lane"), LANE))
    if grant.get("target_surface") not in PERMITTED_SURFACES:
        problems.append("target_surface %r is not one of %s — AW-1 is public-surface bounded"
                        % (grant.get("target_surface"), list(PERMITTED_SURFACES)))
    if grant.get("authorization") != AUTHORIZATION:
        problems.append(
            "authorization %r is not %r. This grant carries exactly one authorization and may never raise "
            "it: `produce_private`, `promote_public` and release are other authorities entirely and are not "
            "reachable from here." % (grant.get("authorization"), AUTHORIZATION))

    # --- single use --------------------------------------------------------------------------------
    if grant.get("single_use") is not True:
        problems.append(
            "single_use is %r, not True. AW-1 issues one bounded candidate-preparation run per grant; a "
            "reusable draft grant is a standing write authorization, which is not what this seam is."
            % (grant.get("single_use"),))

    # --- revocation --------------------------------------------------------------------------------
    if grant.get("revoked") is True:
        rec = grant.get("revocation") or {}
        if not str(rec.get("revoked_by") or "").strip() or not str(rec.get("revoked_on") or "").strip():
            problems.append("the grant is revoked but the revocation names no revoked_by/revoked_on")
    elif grant.get("revoked") not in (None, False):
        problems.append("revoked %r is neither True nor False" % (grant.get("revoked"),))

    # --- staging boundary shape --------------------------------------------------------------------
    if str(grant.get("staging_root") or "").strip():
        try:
            _resolve_staging_root(grant)
        except GrantError as e:
            problems.append(str(e))

    # --- nothing here may claim a capability AW-1 does not have ------------------------------------
    for forbidden in ("may_apply", "may_promote", "may_publish", "may_deploy", "may_release",
                      "may_write_lms", "may_read_private_assessment_content", "reusable",
                      "authorization_ceiling_override"):
        if grant.get(forbidden):
            problems.append("the grant asserts %s, which AW-1 has no path to honour and refuses rather than "
                            "silently ignores" % forbidden)
    return problems


# =====================================================================================================
# THE STAGING BOUNDARY — where a candidate may be written, measured rather than promised
# =====================================================================================================
def _link_like(path):
    """Treat a Windows junction exactly like a symlink at a containment seam."""
    try:
        junction = getattr(os.path, "isjunction", None)
        return os.path.islink(path) or bool(junction and junction(path))
    except OSError:
        return True


def _ancestors(path):
    out, current = [], os.path.abspath(path)
    while True:
        out.append(current)
        parent = os.path.dirname(current)
        if parent == current:
            return out
        current = parent


def _resolve_staging_root(grant):
    """The ONE directory this grant permits output in, resolved and boundary-checked.

    Returns the absolute, real path. Raises rather than returning a fallback: a staging root that cannot be
    established is not a reason to pick a safer-looking one, because the human authorized a place, not a
    policy.
    """
    import _authoring_runtime as art  # imported here so the grant model stays importable on its own
    from pathlib import Path

    declared = str(grant.get("staging_root") or "").strip()
    if not declared:
        raise GrantError("the grant declares no staging_root")
    raw = declared.replace("\\", "/")
    if ".." in [p for p in raw.split("/") if p]:
        raise GrantError("staging_root contains a traversal segment: %s" % declared)

    parent = str(grant.get("staging_parent") or "").strip()
    if parent:
        parent_abs = os.path.abspath(parent if os.path.isabs(parent) else os.path.join(ROOT, parent))
        target_abs = os.path.abspath(raw if os.path.isabs(raw) else os.path.join(ROOT, raw))
        try:
            Path(target_abs).relative_to(Path(parent_abs))
        except ValueError:
            raise GrantError("staging_root %s is not inside the declared staging_parent %s"
                             % (declared, parent))
    target_abs = os.path.abspath(raw if os.path.isabs(raw) else os.path.join(ROOT, raw))

    # A symlink or junction ANYWHERE in the lineage can redirect a lexically-safe path elsewhere. The
    # existing ancestors are checked (a not-yet-created leaf cannot be a link), and the resolved real path
    # must still equal the lexical one.
    for anc in _ancestors(target_abs):
        if os.path.exists(anc) and _link_like(anc) and os.path.realpath(anc) != anc:
            raise GrantError(
                "staging_root reaches its destination through a symlink/junction at %s. A redirected write "
                "root is refused: the human authorized a path, and a reparse point can make that path mean "
                "somewhere else." % anc)
    real = os.path.realpath(target_abs)
    if os.path.normcase(real) != os.path.normcase(target_abs):
        raise GrantError("staging_root %s resolves to a different real path %s" % (target_abs, real))

    # The course this grant names may not contain the staging root, in either direction.
    course = str(grant.get("course_root") or "").strip()
    if course:
        course_abs = os.path.realpath(os.path.abspath(course))
        if art._paths_overlap(Path(real), Path(course_abs)):
            raise GrantError(
                "staging_root %s overlaps the accepted course root %s. A preview that writes inside the "
                "course it previews against is not a preview; the whole point of AW-1 is that the accepted "
                "course is byte-identical afterwards." % (real, course_abs))

    # Reuse the runtime's own unsafe-target vocabulary rather than inventing a second one.
    if art._unsafe_authoring_target(Path(real)):
        raise GrantError("staging_root %s names a publication, render-output, LMS, or private-production "
                         "surface segment" % real)
    # The full EXISTING ancestry decides, whether or not the leaf or its immediate parent exists yet
    # (the identical guard correction as AW-2's target preflight, 2026-08-04): the scan reads only
    # what exists, so calling it unconditionally examines exactly the ancestors that are there.
    markers = art._public_project_markers_in_lineage(Path(real))
    if markers:
        raise GrantError(
            "staging_root %s sits inside a public course/site tree (%s). A candidate written there would "
            "mix a staged preview with an operational public surface." % (real, ", ".join(markers[:3])))
    return real


def staging_root(grant):
    """The authorized staging root, or a refusal that says why."""
    return _resolve_staging_root(grant)


def within_staging_root(grant, path):
    """True only if `path` is inside the authorized staging root, after link resolution."""
    from pathlib import Path
    root = _resolve_staging_root(grant)
    target = os.path.abspath(path)
    for anc in _ancestors(target):
        if os.path.exists(anc) and _link_like(anc) and os.path.realpath(anc) != anc:
            return False
    try:
        Path(os.path.realpath(target)).relative_to(Path(root))
        return True
    except ValueError:
        return False


# =====================================================================================================
# MATCHING — does this grant authorize THIS plan, against THIS world, right now?
# =====================================================================================================
def match_problems(plan, grant, root=None):
    """Every reason this grant does not authorize this plan. Empty list = it does.

    Deliberately re-derives rather than trusting: the plan digest is recomputed from the plan in hand, and
    the target artifact is RE-OBSERVED from disk. A grant issued against evidence that has since moved does
    not authorize the artifact it now points at.
    """
    problems = []
    if not isinstance(plan, dict):
        return ["the plan is not a plan record"]

    # (1) the plan must be RESOLVED — selection is not authorization, and a grant cannot supply the
    #     selection a human never made.
    if plan.get("plan_state") != "resolved_with_human_selection" or not plan.get("selection"):
        problems.append(
            "the plan carries no explicit human selection, so a grant has nothing to authorize. A grant does "
            "not substitute for a selection: they are different human decisions about different questions.")
        return problems
    sel = plan.get("selection") or {}
    req = plan.get("request") or {}
    po = plan.get("planned_operation") or {}

    # (2) exact plan identity, by digest
    want = plan_digest(plan)
    have = str(grant.get("plan_digest") or "")
    if have != want:
        problems.append(
            "the grant is bound to plan digest %s but this plan digests to %s. Either the grant was issued "
            "for a different plan, or this plan's authorization-bearing content changed after issuance. "
            "Both are refusals: an approval follows the exact thing approved."
            % (have[:12] or "<none>", want[:12]))

    # (3) the target — path AND observed bytes
    grant_course = os.path.realpath(os.path.abspath(str(grant.get("course_root") or "")))
    plan_course = os.path.realpath(os.path.abspath(str(req.get("course_root") or "")))
    if os.path.normcase(grant_course) != os.path.normcase(plan_course):
        problems.append("the grant names course root %s; the plan targets %s"
                        % (grant.get("course_root"), req.get("course_root")))
    if str(grant.get("target_page") or "").replace("\\", "/") != str(req.get("target_page") or ""):
        problems.append("the grant names target page %r; the plan targets %r"
                        % (grant.get("target_page"), req.get("target_page")))

    bound_digest = str(grant.get("target_page_digest") or "")
    plan_digest_of_target = str((plan.get("course_evidence") or {}).get("source_digest") or "")
    if bound_digest and plan_digest_of_target and bound_digest != plan_digest_of_target:
        problems.append(
            "the grant was issued against target digest %s; the plan is bound to %s. The human authorized a "
            "change to the page as they saw it." % (bound_digest[:12], plan_digest_of_target[:12]))
    # ...and the artifact as it is NOW
    full = os.path.join(plan_course, *str(req.get("target_page") or "").split("/"))
    if not os.path.isfile(full):
        problems.append("the target artifact %s no longer exists" % req.get("target_page"))
    elif bound_digest:
        import _artifact_observation as ao
        now = ((ao.observe_instructional_file(plan_course, str(req.get("target_page"))) or {})
               .get("provenance") or {}).get("source_digest")
        if now != bound_digest:
            problems.append(
                "TARGET DRIFT: the artifact digests to %s now and %s when the grant was issued. The grant "
                "authorized a change to a page that is not this page. Re-observe, re-plan, and re-issue; a "
                "grant is never silently re-pointed." % (str(now)[:12], bound_digest[:12]))

    # (4) the composition — construction, emphasis, stage, resolved identity
    if str(grant.get("page_construction")) != str(sel.get("page_construction")):
        problems.append("the grant authorizes construction %r; the plan selected %r"
                        % (grant.get("page_construction"), sel.get("page_construction")))
    if sorted(grant.get("emphasis") or []) != sorted(sel.get("emphasis") or []):
        problems.append("the grant authorizes emphasis %s; the plan selected %s"
                        % (sorted(grant.get("emphasis") or []), sorted(sel.get("emphasis") or [])))
    if str(grant.get("production_stage")) != str(sel.get("production_stage")):
        problems.append("the grant authorizes production stage %r; the plan selected %r"
                        % (grant.get("production_stage"), sel.get("production_stage")))
    if str(grant.get("resolved_composition")) != str(sel.get("selected_composition")):
        problems.append("the grant names composition %r; the plan resolved %r"
                        % (grant.get("resolved_composition"), sel.get("selected_composition")))

    # (5) the operation the plan says it would be
    if str(grant.get("purpose")) != str(po.get("purpose")):
        problems.append("the grant authorizes purpose %r; the plan's operation is %r"
                        % (grant.get("purpose"), po.get("purpose")))
    if str(grant.get("lane")) != str(po.get("lane")):
        problems.append("the grant authorizes lane %r; the plan's operation is %r"
                        % (grant.get("lane"), po.get("lane")))
    if str(grant.get("target_surface")) != str(po.get("target_surface")):
        problems.append("the grant authorizes surface %r; the plan's operation targets %r"
                        % (grant.get("target_surface"), po.get("target_surface")))
    if str(grant.get("authorization")) != str(po.get("authorization_required")):
        problems.append("the grant carries authorization %r; the plan's operation requires %r"
                        % (grant.get("authorization"), po.get("authorization_required")))

    # (6) revocation
    if grant.get("revoked") is True:
        rec = grant.get("revocation") or {}
        problems.append("the grant was REVOKED by %s on %s (%s)"
                        % (rec.get("revoked_by"), rec.get("revoked_on"),
                           rec.get("reason") or "no reason recorded"))

    # (7) gates the plan itself leaves unresolved
    gates = plan.get("gates") or {}
    unresolved = sorted(k for k, v in gates.items()
                        if k != "gate_note" and str(v) in ("blocked", "evidence_missing"))
    if unresolved:
        problems.append("the plan leaves gate(s) %s unresolved; a grant does not close a gate" % unresolved)
    return problems


# =====================================================================================================
# SINGLE USE — durable exercise evidence, kept OUTSIDE the human's record
# =====================================================================================================
def ledger_path(grant, root=None):
    base = root or ROOT
    gid = str(grant.get("grant_id") or "").strip()
    safe = "".join(c if (c.isalnum() or c in "-_.") else "_" for c in gid) or "unnamed"
    return os.path.join(base, LEDGER_DIRNAME, "%s.yml" % safe)


_CHAIN_SEED = "weekly_authoring_draft_grant_exercise/0.2.0"
# The fields a chain link covers. `chain_sha256` itself is excluded, and so is nothing else: a field left
# outside the chain is a field an editor may change without detection, which is the whole failure this
# guards against.
_CHAIN_EXCLUDED = ("chain_sha256",)


def _chain_link(previous, event):
    payload = {k: v for k, v in sorted(event.items()) if k not in _CHAIN_EXCLUDED}
    return hashlib.sha256(("%s\n%s" % (previous, wb.canonical_digest(payload)))
                          .encode("utf-8")).hexdigest()


def load_ledger(grant, root=None):
    path = ledger_path(grant, root)
    if not os.path.isfile(path):
        return path, {"schema_type": EXERCISE_SCHEMA, "ledger_version": LEDGER_VERSION,
                      "grant_id": grant.get("grant_id"), "events": []}
    with io.open(path, encoding="utf-8") as fh:
        record = yaml.safe_load(fh) or {}
    if not isinstance(record, dict):
        raise GrantError("the exercise ledger at %s is not a mapping" % path)
    return path, record


def verify_ledger(record, grant=None):
    """Every way this history could have been edited rather than appended to. Empty list = intact.

    THE CLAIM IS 'APPEND-ONLY', SO THE CLAIM IS DISCHARGED. A file that merely happens to be written by
    append-only code is append-only until somebody opens it in an editor. The chain makes a rewrite,
    a deletion, a reordering, and a duplication all detectable from the file alone.
    """
    findings = []
    if record.get("schema_type") != EXERCISE_SCHEMA:
        findings.append("the ledger has schema_type %r, not %r" % (record.get("schema_type"), EXERCISE_SCHEMA))
    if grant is not None and str(record.get("grant_id") or "") != str(grant.get("grant_id") or ""):
        findings.append("the ledger names grant %r; this grant is %r"
                        % (record.get("grant_id"), grant.get("grant_id")))
    events = record.get("events")
    if events is None:
        findings.append("the ledger carries no `events` history — a status field is not an event history, "
                        "and calling a mutable field append-only is the claim this check exists to refuse")
        return findings
    if not isinstance(events, list):
        findings.append("the ledger's `events` is not a list")
        return findings

    previous = _CHAIN_SEED
    seen_seq = set()
    for index, event in enumerate(events, start=1):
        if not isinstance(event, dict):
            findings.append("event %d is not a mapping" % index)
            return findings
        seq = event.get("seq")
        if seq != index:
            findings.append(
                "event %d carries seq %r. The sequence is contiguous from 1, so a gap means an event was "
                "DELETED and a jump or repeat means the history was REORDERED or DUPLICATED." % (index, seq))
            return findings
        if seq in seen_seq:
            findings.append("event seq %r appears twice" % seq)
            return findings
        seen_seq.add(seq)
        name = event.get("event")
        if name not in EVENTS:
            findings.append("event %d names %r, which is not one of %s" % (index, name, list(EVENTS)))
            return findings
        expected = _chain_link(previous, event)
        if event.get("chain_sha256") != expected:
            findings.append(
                "event %d (%s) breaks the hash chain: recorded %s, recomputed %s. Its own fields, or an "
                "earlier event it is chained to, were REWRITTEN after the fact."
                % (index, name, str(event.get("chain_sha256"))[:12], expected[:12]))
            return findings
        previous = expected
    if record.get("chain_head") not in (None, previous):
        findings.append("the ledger's chain_head does not match its own events — the history was TRUNCATED")

    # Ordering rules, per run. These are what make the terminal interpretation monotonic.
    by_run = {}
    for event in events:
        by_run.setdefault(str(event.get("run_id")), []).append(event.get("event"))
    for run, names in by_run.items():
        if names.count(E_RESERVED) > 1:
            findings.append("run %s reserved the same single-use grant more than once" % run)
        if names and names[0] != E_RESERVED:
            findings.append("run %s has events before its reservation: %s" % (run, names[:3]))
        if names.count(E_WRITE_STARTED) > 1:
            findings.append("run %s crossed the write boundary more than once" % run)
        terminals = [n for n in names if n in TERMINAL_EVENTS]
        if len(terminals) > 1:
            findings.append("run %s recorded %d terminal events (%s); a run settles once"
                            % (run, len(terminals), terminals))
        if E_WRITE_STARTED in names and E_RELEASED in names:
            findings.append(
                "run %s recorded `released` AFTER crossing the write boundary. Release means the grant was "
                "never spent, and the boundary means it was — a rollback that restored the staging root does "
                "not un-write the write. This is the rewrite the monotonic rule exists to refuse." % run)
        if E_RELEASED in names and names.index(E_RELEASED) < len(names) - 1:
            findings.append("run %s recorded events after releasing" % run)
    return findings


def exercise_state(grant, root=None):
    """What the durable history says about this grant's one permitted use. FAIL-CLOSED on any doubt.

    The human's grant record is NEVER edited to say "used". Rewriting the record of a decision to carry the
    consequence of that decision destroys the ability to tell what was authorized from what happened.

    The disposition is derived from EVENTS and is MONOTONIC at the write boundary:

        no events                                   -> not_exercised
        reserved, then released                     -> not_exercised   (the boundary was never crossed)
        reserved, unsettled                         -> reserved_unsettled  (fails closed)
        write_started reached, whatever follows     -> exercised_*     (never returns to unused)
        any integrity finding                       -> indeterminate   (fails closed)
    """
    path, record = load_ledger(grant, root)
    events = [e for e in (record.get("events") or []) if isinstance(e, dict)]
    out = {"ledger": path.replace("\\", "/"), "events": events,
           "integrity": verify_ledger(record, grant)}
    if out["integrity"]:
        return dict(out, state=INDETERMINATE,
                    note=("the exercise history does not verify, so nothing can be concluded from it. An "
                          "unverifiable ledger is read as a spent grant, because the alternative is handing "
                          "out an approval on the strength of a record somebody may have edited."))
    names = [e.get("event") for e in events]
    if not names:
        return dict(out, state=NOT_EXERCISED)

    # MONOTONIC. The boundary decides, and nothing after it can undo it.
    if E_WRITE_STARTED in names:
        if E_FAILED in names:
            return dict(out, state=EXERCISED_FAILED,
                        note="the authorized write began and the run did not complete; the grant is spent")
        if E_SUCCEEDED in names:
            return dict(out, state=EXERCISED_SUCCESSFULLY)
        return dict(out, state=EXERCISED_FAILED,
                    note=("the authorized write began and no terminal event followed — a crash, a kill, or a "
                          "power loss. Crossing the boundary spends the grant; an unsettled crossing is "
                          "read as a failed exercise, never as an unused grant."))

    open_runs = [str(e.get("run_id")) for e in events if e.get("event") == E_RESERVED]
    closed = {str(e.get("run_id")) for e in events if e.get("event") in TERMINAL_EVENTS}
    dangling = [r for r in open_runs if r not in closed]
    if dangling:
        return dict(out, state=RESERVED, dangling_runs=dangling,
                    note=("a reservation was opened and never settled. It fails closed: a run that claimed "
                          "the single use and cannot say what it did must not be given the grant again. "
                          "There is deliberately no command to release one — such a command is exactly what "
                          "would let a second run claim a spent grant. Re-issuing is a human act."))
    return dict(out, state=NOT_EXERCISED,
                released_runs=[str(e.get("run_id")) for e in events if e.get("event") == E_RELEASED],
                note=("a run claimed the single use and stopped BEFORE the authorized write boundary, so "
                      "nothing was written and the grant was never spent."))


def _append_event(grant, root, name, run_id, **fields):
    """Append ONE chained event. Never rewrites an existing one, and re-verifies before extending."""
    if name not in EVENTS:
        raise GrantError("%r is not a governed exercise event" % name)
    path, record = load_ledger(grant, root)
    findings = verify_ledger(record, grant)
    if findings:
        raise GrantRefused("refusing to extend a ledger that does not verify: %s" % findings[0])
    record.setdefault("schema_type", EXERCISE_SCHEMA)
    record["ledger_version"] = LEDGER_VERSION
    record["grant_id"] = grant.get("grant_id")
    events = list(record.get("events") or [])
    previous = events[-1]["chain_sha256"] if events else _CHAIN_SEED
    event = dict(fields)
    event.update({"seq": len(events) + 1, "event": name, "run_id": run_id})
    event["chain_sha256"] = _chain_link(previous, event)
    events.append(event)
    record["events"] = events
    record["chain_head"] = event["chain_sha256"]
    record["history_is_chained"] = (
        "Each event's chain_sha256 covers every one of its own fields and the previous link. A deleted, "
        "reordered, duplicated, or rewritten event breaks the chain and is reported rather than obeyed. The "
        "human's grant record is untouched: what was AUTHORIZED and what HAPPENED are different facts kept "
        "in different files.")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with io.open(path, "w", encoding="utf-8", newline="\n") as fh:
        yaml.safe_dump(record, fh, sort_keys=False, allow_unicode=True, width=110)
    return event


def reserve(grant, run_id, digest, staging, root=None, when=None):
    """Claim the single permitted use. Refuses if the grant is spent, dangling, or unverifiable."""
    state = exercise_state(grant, root)
    if grant.get("single_use") is not False and state["state"] != NOT_EXERCISED:
        raise GrantRefused(
            "grant %s is single-use and its durable exercise history reports %s. A second bounded run on one "
            "approval is exactly what single-use means it must not get. Ledger: %s"
            % (grant.get("grant_id"), state["state"], state["ledger"]))
    if any(e.get("event") == E_RESERVED and str(e.get("run_id")) == str(run_id)
           for e in state["events"]):
        raise GrantRefused("run %s already holds a reservation on grant %s; a concurrent second reservation "
                           "is refused" % (run_id, grant.get("grant_id")))
    _append_event(grant, root, E_RESERVED, run_id, plan_digest=digest,
                  staging_root=str(staging).replace("\\", "/"), at=when,
                  meaning="the single use is claimed; nothing has been written")
    return state


def write_boundary(grant, run_id, root=None, when=None, detail=None):
    """THE WRITE BOUNDARY. Appending this event spends the grant — permanently, whatever happens next.

    It is recorded BEFORE the first authorized write is attempted, so a crash between this event and the
    write still leaves a spent grant. That direction is deliberate: the cost of being wrong here is one
    re-issued grant, and the cost of being wrong the other way is two runs on one approval.
    """
    return _append_event(grant, root, E_WRITE_STARTED, run_id, at=when, detail=detail,
                         meaning=("the authorized write is beginning. From this event the grant is SPENT: no "
                                  "later event, exception, cleanup, or byte-for-byte rollback returns it to "
                                  "unused, because use is crossing this boundary and not the state the "
                                  "filesystem happens to end in"))


def settle(grant, run_id, outcome, root=None, detail=None, when=None):
    """Record the run's terminal event. Refuses an outcome that contradicts the boundary."""
    if outcome not in TERMINAL_EVENTS:
        raise GrantError("an exercise may settle only as one of %s" % list(TERMINAL_EVENTS))
    _path, record = load_ledger(grant, root)
    crossed = any(e.get("event") == E_WRITE_STARTED and str(e.get("run_id")) == str(run_id)
                  for e in (record.get("events") or []) if isinstance(e, dict))
    if outcome == E_RELEASED and crossed:
        raise GrantError(
            "run %s crossed the write boundary and may not settle as `released`. Release asserts the grant "
            "was never spent; the boundary asserts it was. A rollback that restored the staging root does "
            "not un-write the write." % run_id)
    if outcome in POST_BOUNDARY_TERMINALS and not crossed:
        raise GrantError("run %s never crossed the write boundary and may not settle as %r" % (run_id, outcome))
    _append_event(grant, root, outcome, run_id, at=when, detail=detail,
                  meaning=({E_SUCCEEDED: "the authorized write completed; the grant is spent",
                            E_FAILED: ("the authorized write began and the run did not complete; the grant "
                                       "is spent whether or not anything survives on disk"),
                            E_RELEASED: ("the run stopped BEFORE the write boundary; nothing was written and "
                                         "the grant was never spent")})[outcome])
    return outcome


# =====================================================================================================
# runnable — the joint property of a plan, a grant, and the world right now
# =====================================================================================================
def runnable_verdict(plan, grant, root=None, consume=None, ledger_root=None):
    """Why this plan is or is not runnable. Never mutates the plan, the grant, or the ledger.

    `consume` is RP-1's own fail-closed consumption seam, passed in so this module never re-implements
    staleness, supersession, or tamper detection — there is one such implementation and it lives in RP-1.
    """
    verdict = {
        "runnable": False,
        "plan_consumable": False,
        "grant_present": grant is not None,
        "grant_shape_problems": [],
        "grant_match_problems": [],
        "consumption_problem": None,
        "exercise_state": None,
        "staging_root": None,
        "reasons": [],
    }
    if consume is not None:
        try:
            consume(plan, root=root)
            verdict["plan_consumable"] = True
        except Exception as e:                                                       # noqa: BLE001
            verdict["consumption_problem"] = str(e)
            verdict["reasons"].append("the plan is not consumable under RP-1: %s" % str(e).split(".")[0])
    else:
        verdict["reasons"].append("no RP-1 consumption seam was supplied, so consumability is unproven")

    if grant is None:
        verdict["reasons"].append(
            "no human-issued `draft` grant was supplied. A resolved plan is a recorded decision about which "
            "construction governs; it is not permission to write. Selection is not authorization.")
        verdict["effective_run_authorization"] = effective_run_authorization(None, verdict)
        return verdict

    verdict["grant_shape_problems"] = shape_problems(grant)
    verdict["grant_match_problems"] = match_problems(plan, grant, root=root)
    try:
        verdict["staging_root"] = staging_root(grant).replace("\\", "/")
    except GrantError as e:
        verdict["reasons"].append("the authorized staging root is unusable: %s" % e)
    state = exercise_state(grant, ledger_root or root)
    verdict["exercise_state"] = state
    if state.get("integrity"):
        verdict["reasons"].append("the grant's exercise history does not verify: %s" % state["integrity"][0])
    if grant.get("single_use") is not False and state["state"] != NOT_EXERCISED:
        verdict["reasons"].append("the single-use grant is already %s" % state["state"])

    verdict["reasons"].extend(verdict["grant_shape_problems"])
    verdict["reasons"].extend(verdict["grant_match_problems"])
    verdict["runnable"] = bool(verdict["plan_consumable"] and not verdict["reasons"])
    verdict["effective_run_authorization"] = effective_run_authorization(grant, verdict)
    verdict["what_runnable_does_not_mean"] = (
        "Runnable means one bounded candidate-preparation run may proceed OUTSIDE the accepted course. It "
        "does not mean the candidate will be adequate, that it may be applied, promoted, published, "
        "released, or written to an LMS, or that any human-reserved judgement has been made.")
    return verdict


def effective_run_authorization(grant, verdict):
    """The AW-1 OPERATION's authorization gate, derived from a validated human grant.

    WHY THIS IS NOT ON THE PLAN. RP-1's `downstream_authorization` gate is `not_started` and stays that way
    forever: it is the planner's honest statement that the planner granted nothing, and it must remain
    readable as that. This gate answers a different question — whether THIS bounded operation is authorized
    right now — and it lives only on the operation's own verdict and receipt. Writing it back into the plan
    would replace a true statement about the planner with a claim about somebody else's decision, and it
    would change the plan's digest, breaking the very binding the grant rests on.

    `passed_by_human` is the only passing value, and only a validated human grant produces it. Nothing here
    can close it automatically, and a passed gate says the operation MAY run — never that it did, never that
    what it produced is any good.
    """
    if grant is None:
        return {"required": AUTHORIZATION, "grant_id": None, "authorized_by": None,
                "status": "not_started",
                "basis": "no human grant was supplied, so the question has not been asked",
                "recorded_on_the_plan": False}
    blocked = (verdict.get("grant_shape_problems") or []) + (verdict.get("grant_match_problems") or [])
    if blocked or not verdict.get("plan_consumable"):
        return {"required": AUTHORIZATION, "grant_id": grant.get("grant_id"),
                "authorized_by": grant.get("authorized_by"),
                "status": "blocked",
                "basis": ("a grant was supplied and did not validate against this plan, target, composition, "
                          "operation, or world"),
                "problems": blocked[:8] or ["the plan is not consumable under RP-1"],
                "recorded_on_the_plan": False}
    return {"required": AUTHORIZATION, "grant_id": grant.get("grant_id"),
            "authorized_by": grant.get("authorized_by"),
            "status": "passed_by_human",
            "decision_source": grant.get("decision_source"),
            "issued_on": grant.get("issued_on"),
            "basis": ("a named human issued a grant that binds this exact plan digest, this target's "
                      "observed digest, this resolved composition, and one staging root"),
            "authorization_is_not_execution": (
                "This gate says the operation MAY run. It does not say it ran, that it succeeded, or that "
                "anything it produced is adequate."),
            "recorded_on_the_plan": False}


# =====================================================================================================
# human-facing surface
# =====================================================================================================
def render(verdict, grant=None):
    L = []
    L.append("DRAFT AUTHORIZATION  (one plan · one target · one staging root · one run)")
    if grant is not None:
        L.append("  grant     : %s" % grant.get("grant_id"))
        L.append("  issued by : %s on %s  [%s]"
                 % (grant.get("authorized_by"), grant.get("issued_on"), grant.get("decision_source")))
        L.append("  authorizes: purpose=%s lane=%s surface=%s authorization=%s"
                 % (grant.get("purpose"), grant.get("lane"), grant.get("target_surface"),
                    grant.get("authorization")))
        L.append("  bound to  : plan %s… · target %s @ %s…"
                 % (str(grant.get("plan_digest"))[:12], grant.get("target_page"),
                    str(grant.get("target_page_digest"))[:12]))
        L.append("  output in : %s" % (verdict.get("staging_root") or grant.get("staging_root")))
        L.append("  single use: %s   (durable ledger state: %s)"
                 % (grant.get("single_use"), (verdict.get("exercise_state") or {}).get("state")))
    L.append("")
    L.append("RUNNABLE: %s" % ("YES — one staged preview may proceed" if verdict.get("runnable") else "NO"))
    for reason in verdict.get("reasons") or []:
        L.append("  - %s" % " ".join(str(reason).split()))
    L.append("")
    L.append("  A SELECTION is not an AUTHORIZATION. An AUTHORIZATION is not an EXECUTION.")
    L.append("  An EXECUTION is not an ACCEPTANCE. An ACCEPTANCE is not an APPLICATION.")
    L.append("")
    L.append("THIS GRANT WILL NOT: apply the candidate to the course · promote it · change a release gate ·")
    L.append("publish, deploy or write LMS · permit reading private assessment content.")
    return "\n".join(L)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--grant", required=True, help="a weekly_authoring_draft_grant YAML file")
    ap.add_argument("--plan", default=None, help="the RP-1 plan record to measure it against")
    a = ap.parse_args(argv)
    try:
        grant = load(a.grant)
    except GrantError as e:
        print("GRANT REFUSED: %s" % e, file=sys.stderr)
        return 2
    if not a.plan:
        problems = shape_problems(grant)
        print("weekly Authoring `draft` grant — structural read of %s" % a.grant)
        for p in problems:
            print("  ERROR: %s" % p)
        print("RESULT: %d ERROR" % len(problems))
        return 1 if problems else 0
    import authoring_run_plan as rp
    plan = rp.load(a.plan)
    verdict = runnable_verdict(plan, grant, consume=rp.consume)
    print(render(verdict, grant))
    return 0 if verdict["runnable"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
