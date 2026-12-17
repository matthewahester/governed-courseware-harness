#!/usr/bin/env python3
"""_course_production — AW-2: the bounded executor for ONE grant-authorized Course Production run.

WHAT THIS MODULE IS. The `produce` seam behind `authoring_cli.py`: it takes ONE execution request, ONE
human-issued contract:course_production_grant, and turns them into ONE staged course draft — the shell plus
every granted unit x family — confined to the grant's target root. It is a WRAPPER around the bounded
Authoring runtime, not a parallel runtime: every record it stages is compiled by `_authoring_runtime`'s own
seams, every record-level verdict comes from the same shared checks that judge an AW-0 candidate, and the
observed-page verdicts come from the same two observers AW-1 hands its staged candidate to. What this module
adds is exactly what the grant adds: the single-use ledger discipline, the grant/request match, the
session-rendered figure verification, and the honest course-level report.

WHY `_authoring_runtime.execute` IS COMPOSED FROM ITS SEAMS RATHER THAN CALLED WHOLE. Three of its design
decisions are correct for AW-0 and wrong for a grant-bounded run, and each would have to be silently
un-decided to reuse it directly:
  (1) it stages in a throwaway directory beside its declared target and promotes atomically — which writes
      bytes OUTSIDE the grant's authorized target root, and the one rule of the staging boundary is that no
      byte lands anywhere the human did not authorize;
  (2) its assembled-candidate gate (`check:authoring_runtime`) enforces AW-0's closed source vocabulary, and
      the AW-2 candidate legitimately carries members that vocabulary refuses — staged figures below
      `assets/figures/<unit>/` and the produce-level `_state` records this runbook requires. That check is
      deliberately absent from runbook:authoring:produce_course_draft's check set; the AW-2 candidate is
      validated by the runbook's own declared checks instead;
  (3) the staged figure references (with `fig-alt`) must be IN the page bytes before the page is observed
      and digested, and `execute` has no seam to interleave a verified asset into a page mid-staging.
So this module runs `validate_request`, `_resolve_operations`, `_resolve_authoring_template_bindings`,
`_course_records`, `_shell_records`, `_week_records`, `_page_text`, `compose_section_block`,
`_week_runtime_evidence`, `_visual_decision_document`, `_observed_expectation_context`,
`_validate_generated`, and `_write_operation_evidence` in `execute`'s own order, inside the authorized
root, and adds nothing those seams already decide.

THE LEDGER SEQUENCE IS AW-1's, CARRIED WHOLE (authoring_preview is the precedent): `reserve` immediately
before the run may write, `write_started` at the boundary — recorded BEFORE the first byte below the target
root, so a crash still leaves a spent grant — and a terminal `settle` in a finally block. A refusal BEFORE
the boundary releases the grant; nothing after the boundary ever returns it to unused.

THE FIGURES ARE VERIFIED, NEVER RENDERED. Rendering happened in the authoring session (matplotlib or
similar), OUTSIDE this stdlib-only harness. For every visual_id a unit's visual plan declares, this executor
requires a real supplied asset file, hashes it, stages it below the target root, writes the page's reference
to it with an explicit `fig-alt` text, and records the visual_id -> staged-asset mapping. A missing mapping
is a STRUCTURAL finding (contract:course_production_grant) and blocks the run before the boundary; an asset
no visual_id accounts for is refused the same way. Advisory findings — density, instructional extent, visual
sufficiency — stay warn-only per preserved doctrine and NEVER gate, and every one the run observes is
surfaced on the course report rather than absorbed.

THE PROSE IS MODEL-DRAFTED, SAID HONESTLY. Under this grant the operating assistant drafted the substantive
pedagogical prose (it arrives in the request's week fields), and every produced page record carries exactly
the `model_drafted_under_grant` label — never laundered into human authorship and never omitted.
Mathematical/statistical correctness, pedagogical adequacy, accessibility conformance, and release remain
human-reserved, and no candidate is ever reported release-ready.

Evidence, not certification. A completed run is evidence that one authorized draft was staged and measured.
It certifies no pedagogy, no correctness, no accessibility, no source rights, and no readiness.
"""
from __future__ import annotations

import datetime
import os
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import _authoring_runtime as art  # noqa: E402  (the shared compiler/validator seams; the error idiom)
import _check_accounting as acct  # noqa: E402
import authoring_preflight as preflight  # noqa: E402  (UNHOMED_STATUS / UNHOMED_DECISION_ID, single source)
import check_page_observed_anatomy as anat_check  # noqa: E402
import check_page_observed_visual_evidence as vis_check  # noqa: E402
import check_run_report_structure as report_check  # noqa: E402
import check_week_visual_links as wvl_check  # noqa: E402
import course_production_grant as cpg  # noqa: E402  (AW-2's grant model: load, measure, refuse, ledger)
from _key_free_draft_safety import normalize_visible_text, unsafe_visible_markup_match  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

RUNBOOK_REF = "runbook:authoring:produce_course_draft"
RECEIPT_SCHEMA = "course_production_receipt"
OBSERVATION_SCHEMA = "page_instructional_observation"
UNIT_RECORD_SCHEMA = "course_production_unit_record"
GRANT_STRUCTURE_CHECK = "check:course_production_grant_structure"

# The three bounded operations one course-production run composes, exactly. The umbrella runbook is
# produce_course_draft; each operation still resolves through its own approved runbook, so the resolver's
# evidence trail stays per-operation and nothing about the AW-0 selection grammar is bypassed.
REQUIRED_OPERATIONS = ("intake_diagnose", "author_course_shell", "author_week_slice")

# The one artifact family this executor has a bounded production path for in 0.1.0: weekly notes pages,
# produced through author_week_slice under the granted composition. There is NO default family (ratified
# option C, carried to the family level 2026-08-04): a granted family this table does not name is a refusal,
# never a closest-fit routing — and the lab/workshop family is refused with its OWN recorded status, because
# that family is unhomed by owner decision, not unsupported by accident.
FAMILY_PRODUCTION_PATHS = {"weekly_notes": "author_week_slice"}
UNHOMED_FAMILY_TOKENS = frozenset({"lab", "labs", "workshop", "workshops"})

# The request-side supply of session-rendered figures. Each entry maps ONE declared visual_id to ONE local
# asset file rendered in the authoring session. The executor verifies and stages; it renders nothing.
ASSET_FIELD = "session_rendered_assets"
FIGURE_SUFFIXES = (".svg", ".png")
MAX_FIGURE_BYTES = 4 * 1024 * 1024
FIGURE_DIRNAME = "assets/figures"

# A course-production run IS a full-course build, and says so, so check:visual_decision_summary binds.
RUN_SCOPES = ("full_course", "full_course_express")

# The ONE compiler-owned figure-reference form this executor may write into a page, and the only image
# syntax it strips before running the shared unsafe-render scan over its own output. Everything about it is
# bounded: the caption and fig-alt lengths, the slug charsets, the ../assets/figures/ prefix, the inert
# suffixes. Request prose still passes through the stricter shared input scan unchanged — this exception is
# only for text THIS module composed from a verified, hash-recorded staged asset.
STAGED_FIGURE_IMAGE_RX = re.compile(
    r"!\[[^\]\r\n]{1,240}\]\(\.\./assets/figures/[a-z0-9][a-z0-9-]{0,63}/"
    r"[a-z0-9][a-z0-9_-]{0,95}\.(?:svg|png)\)\{fig-alt=\"[^\"\r\n]{1,240}\"\}")

# Compiler-owned page sections this module appends after the shared page assembly. Guarded against heading
# collision with the pinned anatomy rather than silently doubled.
FIGURES_SECTION = "Staged figures"
PROVENANCE_SECTION = "Prose provenance"

PRODUCTION_LIMITATIONS = tuple(art.AUTHORING_RUNTIME_LIMITATIONS) + (
    "Substantive pedagogical prose is model_drafted_under_grant; human review of every candidate remains "
    "reserved and no candidate is release-ready.",
    "Figures were rendered in the authoring session, outside this harness; the executor verified and staged "
    "them and rendered nothing.",
    "Single-use enforcement is a LOCAL single-operator guarantee: an exclusive per-grant lock serializes "
    "ordinary concurrent invocations, the hash-chained ledger detects edits of a surviving file, and the "
    "boundary witness detects deletion of an individual ledger — none of which survives deletion of all "
    "local state, and none of which is a cryptographic or tamper-proof claim.",
)


def _refuse(message):
    raise art.AuthoringRuntimeError(message)


def _now(when=None):
    return when or datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")


def _norm(path):
    return os.path.normcase(os.path.abspath(str(path)))


def _assert_within(grant, path, label):
    """Boundary check immediately before a write. The human authorized ONE root; anywhere else is refused
    however it was reached (traversal, absolute path, symlink, junction)."""
    if not cpg.within_target_root(grant, str(path)):
        _refuse("%s resolves outside the grant's authorized target root and is refused: %s" % (label, path))


def _dump(grant, data, path):
    _assert_within(grant, path, "generated record %s" % path)
    art.dump_yaml(data, Path(path))


def _write_page_text(grant, text, path, rel):
    """Write one generated public QMD after the same three scans the assembled-candidate gate applies,
    with exactly one owned exception: the staged-figure image form this module itself composed."""
    if str(text).lstrip("﻿").startswith("---\n"):
        _refuse("generated public source may not carry mutable QMD YAML front matter: %s" % rel)
    private = art.PRIVATE_VALUE_RX.search(normalize_visible_text(text))
    if private:
        _refuse("generated public source carries forbidden private/graded content %r: %s"
                % (private.group(0), rel))
    markup = unsafe_visible_markup_match(text)
    if markup:
        _refuse("generated public source carries unsupported raw HTML or presentation/link TeX markup %r: %s"
                % (markup.group(0), rel))
    directive = art.generated_qmd_unsafe_match(STAGED_FIGURE_IMAGE_RX.sub("", str(text)))
    if directive:
        _refuse("generated public source carries an unsafe render directive %r: %s"
                % (directive.group(0), rel))
    _assert_within(grant, path, "generated page %s" % rel)
    art.write_text(text, Path(path))


# =====================================================================================================
# THE GRANT/REQUEST MATCH — the request may only ask for exactly what the human granted
# =====================================================================================================
def _family_index(grant):
    return {str(f.get("family_id")): f for f in (grant.get("artifact_families") or []) if isinstance(f, dict)}


def _pin(family, slot):
    pin = ((family or {}).get("composition") or {}).get(slot) or {}
    return str(pin.get("profile") or ""), str(pin.get("version") or "")


def request_grant_problems(grant, request, resolved_plans, template_bindings, target):
    """Every way this request asks for something other than what the grant authorizes. Empty list = match.

    The grant is the authority and the request is the ask; a mismatch is a refusal BEFORE any write, never a
    silent narrowing to the intersection. Deliberately re-derives from the resolver's own pinned bindings
    rather than trusting request prose about which profiles were selected.
    """
    problems = []

    # --- the operation set: exactly the three bounded operations one course production composes ------
    operations = list(request.get("operations") or [])
    if sorted(operations) != sorted(REQUIRED_OPERATIONS):
        problems.append(
            "a course-production request composes exactly %s; this request asks for %s. The public "
            "assessment outline and the synthetic fixture path are other bounded runs, not this one."
            % (list(REQUIRED_OPERATIONS), operations))
    if "rich_course_manifest" in request:
        problems.append(
            "the request carries a synthetic rich_course_manifest. AW-2 stages session-rendered figures "
            "through the grant's verified asset mapping; admitting the synthetic fixture vocabulary beside "
            "it would give the run two asset paths with different guarantees.")
    scope = str(request.get("authoring_run_scope") or "")
    if scope not in RUN_SCOPES:
        problems.append("authoring_run_scope %r is not one of %s — a course production run IS a full-course "
                        "build and must say so, so the visual-decision summary obligation binds"
                        % (scope or None, list(RUN_SCOPES)))

    # --- one course, one decider, one confirmation ---------------------------------------------------
    course_title = str(((request.get("course") or {}).get("title")) or "")
    if course_title != str(grant.get("course") or ""):
        problems.append("the request authors course %r; the grant authorizes %r — one grant, one course"
                        % (course_title, grant.get("course")))
    granted_by = str(((request.get("authority") or {}).get("granted_by")) or "").strip()
    if granted_by != str(grant.get("authorized_by") or "").strip():
        problems.append("the request's authority.granted_by %r is not the grant's authorized_by %r — the "
                        "grant is the authorization this run rests on, and a second decider is a second "
                        "authority" % (granted_by, grant.get("authorized_by")))
    req_conf = request.get("charter_confirmation") or {}
    grant_conf = grant.get("charter_confirmation") or {}
    for field in ("value", "confirmation_ref", "confirmed_by", "source", "scope"):
        if str(req_conf.get(field) or "").strip() != str(grant_conf.get(field) or "").strip():
            problems.append(
                "the request's charter_confirmation.%s %r does not match the grant's %r — the FULL "
                "confirmation record is matched, field by field, because two records that differ "
                "anywhere are two different human acts, and this run rests on the one the grant binds"
                % (field, req_conf.get(field), grant_conf.get(field)))

    # --- the EFFECTIVE charter, identified by canonical digest, never merely by title ----------------
    binding = request.get("charter_binding")
    if not isinstance(binding, dict):
        problems.append(
            "the request carries no charter_binding mapping. A production request names the EFFECTIVE "
            "charter it was drafted against — charter_ref plus its canonical charter_digest — and is "
            "matched to the grant's binding, so a request drafted against different charter content "
            "refuses before any write rather than silently overriding the charter the human confirmed.")
    else:
        for field in ("charter_ref", "charter_digest"):
            got = str(binding.get(field) or "").strip()
            expected = str(grant.get(field) or "").strip()
            if got != expected:
                problems.append(
                    "the request's charter_binding.%s %r is not the grant's %r. The grant binds the "
                    "effective charter by content; a request identifying any other charter — or none — "
                    "is asking for a different run than the one authorized." % (field, got or None,
                                                                                expected or None))

    # --- families: every granted family must have a bounded production path --------------------------
    families = _family_index(grant)
    unhomed = [fid for fid in families
               if UNHOMED_FAMILY_TOKENS & set(re.split(r"[^a-z0-9]+", fid.casefold()))]
    for fid in unhomed:
        problems.append(
            "%s: the grant names family %r, the lab/workshop page family, which is UNHOMED by owner "
            "decision — no anatomy profile on disk describes it. The blocking question is %s; this run "
            "stops and raises it rather than routing the family to the closest-fit profile."
            % (preflight.UNHOMED_STATUS, fid, preflight.UNHOMED_DECISION_ID))
    unsupported = sorted(set(families) - set(FAMILY_PRODUCTION_PATHS) - set(unhomed))
    for fid in unsupported:
        problems.append("the grant names family %r, which this bounded executor has no production path "
                        "for. There is no default family and no closest fit: an unproducible family is a "
                        "refusal, never an inference." % fid)
    if "weekly_notes" not in families:
        problems.append("the grant names no weekly_notes family, and weekly notes are the one family this "
                        "executor can produce in 0.1.0 — a grant this run can honour no part of authorizes "
                        "no run at all")

    # --- units: the request's weeks are exactly the grant's enumerated units -------------------------
    weeks = request.get("weeks") or []
    week_ids = [str((w or {}).get("week_id") or "") for w in weeks if isinstance(w, dict)]
    unit_rows = [u for u in (grant.get("units") or []) if isinstance(u, dict)]
    unit_ids = [str(u.get("unit_id") or "") for u in unit_rows]
    if sorted(week_ids) != sorted(unit_ids):
        problems.append(
            "the request's weeks %s are not exactly the grant's enumerated units %s. A unit absent from "
            "the grant is out of scope however plausible it looks, and a granted unit the request omits "
            "would make the run claim a course it did not produce." % (sorted(week_ids), sorted(unit_ids)))
    for unit in unit_rows:
        uid = str(unit.get("unit_id") or "")
        if art._safe_slug(uid) != uid:
            problems.append("unit id %r is not in slug form; the runbook's <unit-id> output paths "
                            "(notes/<unit-id>.qmd, assets/figures/<unit-id>/) require slug-form unit ids"
                            % uid)
        producible = [f for f in (unit.get("families") or []) if str(f) in FAMILY_PRODUCTION_PATHS]
        if not producible:
            problems.append("unit %s names no family this executor can produce (%s) — the unit would be "
                            "enumerated and then silently skipped, which is an omission wearing a pass"
                            % (uid, sorted(unit.get("families") or [])))
    for week in weeks:
        if isinstance(week, dict):
            wid = str(week.get("week_id") or "")
            slug = art._safe_slug(week.get("slug") or wid)
            if slug != wid:
                problems.append("week %r would stage as slug %r; under this runbook the page and figure "
                                "paths are keyed by <unit-id>, so a week's slug must be its unit id" % (wid, slug))

    # --- composition pins: the resolver-pinned bindings must be the grant's exact pins ---------------
    notes = families.get("weekly_notes")
    if notes is not None:
        try:
            site = art._bound_template(template_bindings, "author_course_shell", "site_layout")
            anatomy = art._bound_template(template_bindings, "author_week_slice", "page_anatomy")
        except art.AuthoringRuntimeError as exc:
            problems.append(str(exc))
        else:
            for slot, binding in (("site_layout", site), ("anatomy_profile", anatomy)):
                pid, version = _pin(notes, slot)
                bound_ref = str(binding["pin"].get("ref") or "")
                bound_version = str(binding["pin"].get("resolved_version") or "")
                if (bound_ref, bound_version) != (pid, version):
                    problems.append(
                        "family weekly_notes pins %s %s@%s; this run resolved %s@%s. The grant's pin is "
                        "the human's selection, and a run under a different profile or version is a "
                        "different run than the one authorized." % (slot, pid, version, bound_ref, bound_version))
            plan = (resolved_plans.get("author_week_slice") or {}).get("resolved_run_plan") or {}
            control = str(plan.get("control_profile") or "")
            control_id, _, control_version = control.partition("@")
            pid, version = _pin(notes, "control_profile")
            if control_id != pid:
                problems.append("family weekly_notes pins control_profile %s; this run resolved %s"
                                % (pid, control_id or None))
            elif control_version and control_version != version:
                problems.append("family weekly_notes pins control_profile %s@%s; this run resolved version %s"
                                % (pid, version, control_version))
            # (Where the resolved plan states no version, the pin's exactness is still discharged:
            # match_problems already required the pinned version to be the registry-known one, and the
            # resolver reads the same registry.)

    # --- the site chrome's Labs section is the LAYOUT's, never a family claim ------------------------
    # The pinned site_layout may select a Labs nav section (the one committed public layout does). That
    # section is chrome owned by the profile the human pinned; it is not a grant of lab-family production.
    # A grant that NAMES a lab family is refused as unhomed above; a labs-bearing layout with no lab family
    # materializes the shared runtime's honest empty labs index ("no lab drafts are included"), exactly as
    # the AW-0 executor stages it — no lab production is claimed and no nav route is left dead. Refusing the
    # pair instead deadlocked AW-2 outright: the only committed site_layout selects Labs, and the lab family
    # itself is unhomed by owner decision, so no grant could ever have run (found and repaired 2026-08-04).

    # --- the declared output is the grant's authorized root, exactly ---------------------------------
    output = request.get("output")
    declared = str((output or {}).get("course_root") or "") if isinstance(output, dict) else ""
    if not declared:
        problems.append("output.course_root is required and must name the grant's authorized target root")
    else:
        raw = declared.replace("\\", "/")
        declared_abs = os.path.abspath(raw if os.path.isabs(raw) else os.path.join(ROOT, raw))
        if _norm(declared_abs) != _norm(target):
            problems.append(
                "output.course_root %s is not the grant's authorized target root %s. The human authorized "
                "one place; a run that would write anywhere else is not the run that was authorized."
                % (declared_abs, target))
    return problems



# =====================================================================================================
# THE EFFECTIVE CHARTER'S GOVERNED CONTENT — derived into the staged records, never overridden
# =====================================================================================================
# The narrative facts the bound charter governs. The staged charter record is composed from the request
# by the shared compiler, so these fields are equality-validated against the BOUND effective charter:
# a request that kept the title and the confirmation but changed the intent, audience, constraints, or
# outcomes is a different course wearing the confirmed one's name, and it refuses BEFORE any write.
# Week-level pedagogical prose is not in this set — draft prose remains a draft input under the grant.
CHARTER_GOVERNED_FIELDS = ("course", "course_intent", "audience", "constraints")


def _governed_value_digest(value):
    return cpg.wb.canonical_digest({"value": value})


def _charter_content_problems(bound_charter, composed_charter, request):
    """Every governed fact on which the composed (request-derived) charter differs from the BOUND one.

    Compared on the intersection of fields both records carry, so a sparse charter constrains only what
    it states — but what it states, it governs. Outcomes are compared whenever the bound charter records
    them, against the request's outcomes exactly as the shared compiler normalizes them."""
    problems = []
    for field in CHARTER_GOVERNED_FIELDS:
        if field in bound_charter and field in composed_charter:
            bound_v = " ".join(str(bound_charter.get(field)).split())
            composed_v = " ".join(str(composed_charter.get(field)).split())
            if bound_v != composed_v:
                problems.append(
                    "charter-governed %s differs from the bound effective charter: the charter the human "
                    "confirmed says %r and this request would stage %r. Request fields do not override "
                    "the effective charter; revise the charter (a human-confirmed revision record) and "
                    "re-issue the grant instead." % (field, bound_v[:120], composed_v[:120]))
    if isinstance(bound_charter.get("outcomes"), list):
        course = request.get("course") or {}
        normalized = []
        for idx, item in enumerate(course.get("outcomes") or [], start=1):
            if isinstance(item, dict):
                normalized.append({"id": str(item.get("id") or "OUT_%02d" % idx),
                                   "outcome": str(item.get("label") or item.get("outcome")
                                                  or "Outcome %d" % idx)})
            else:
                normalized.append({"id": "OUT_%02d" % idx, "outcome": str(item)})
        if _governed_value_digest(bound_charter["outcomes"]) != _governed_value_digest(normalized):
            problems.append(
                "the bound effective charter records %d outcome(s) and the request's outcomes do not "
                "match them. Outcomes are charter-governed scope facts; changing them is a charter "
                "revision, not a request field." % len(bound_charter["outcomes"]))
    return problems


# =====================================================================================================
# SESSION-RENDERED FIGURES — verified and staged, never rendered and never trusted
# =====================================================================================================
def _display_text(value, label, *, maximum=240, forbid=""):
    """A bounded public display atom for the one compiler-owned figure form."""
    text = art._profile_public_text(value, label)
    if len(text) > maximum:
        _refuse("%s exceeds %d characters" % (label, maximum))
    if any(ch in text for ch in forbid) or "\n" in text or "\r" in text:
        _refuse("%s carries a character the bounded figure-reference form cannot admit" % label)
    return text


def verify_session_assets(request, units, input_root):
    """Bind every declared visual_id to exactly one supplied, existing, hashed asset file. Fail closed.

    Returns {visual_id: entry}. Every problem is STRUCTURAL per contract:course_production_grant: a
    declared visual with no asset, an asset no visual accounts for, a hash that does not match its bytes, a
    non-inert or oversized file. Nothing is staged yet — this runs BEFORE the grant is reserved, so a
    refusal here leaves the grant untouched.
    """
    declared = {}
    for row in units:
        visual_plan = row["visual_plan"]
        if not visual_plan:
            continue
        vid = str(visual_plan.get("visual_id") or "")
        if vid in declared:
            _refuse("visual_id %r is declared by more than one unit; one visual, one declaration" % vid)
        declared[vid] = row
    supplied = request.get(ASSET_FIELD)
    if supplied is None:
        supplied = []
    if not isinstance(supplied, list) or any(not isinstance(e, dict) for e in supplied):
        _refuse("%s must be a list of visual_id -> asset mappings" % ASSET_FIELD)
    problems, verified = [], {}
    for index, entry in enumerate(supplied, start=1):
        vid = str(entry.get("visual_id") or "").strip()
        label = "%s[%d]" % (ASSET_FIELD, index)
        if not vid:
            problems.append("%s names no visual_id" % label)
            continue
        if vid not in declared:
            problems.append("%s supplies an asset for %r, which no unit's visual plan declares — a staged "
                            "or claimed asset no visual_id accounts for is a structural finding" % (label, vid))
            continue
        if vid in verified:
            problems.append("%s supplies a second asset for %r" % (label, vid))
            continue
        row = declared[vid]
        if str(entry.get("unit_id") or "") != row["week"]["week_id"]:
            problems.append("%s binds %r to unit %r; the declaring unit is %r"
                            % (label, vid, entry.get("unit_id"), row["week"]["week_id"]))
            continue
        try:
            path = art._resolve_under(input_root, entry.get("source_path"),
                                      "%s source_path" % label, must_exist=True)
        except art.AuthoringRuntimeError as exc:
            problems.append(str(exc))
            continue
        if art._is_link_like(path) or not path.is_file():
            problems.append("%s source_path is not a regular local file" % label)
            continue
        suffix = path.suffix.lower()
        if suffix not in FIGURE_SUFFIXES:
            problems.append("%s names a %s file; session-rendered figures are inert %s only"
                            % (label, suffix or "suffixless", "/".join(FIGURE_SUFFIXES)))
            continue
        size = os.path.getsize(str(path))
        if not size or size > MAX_FIGURE_BYTES:
            problems.append("%s is empty or exceeds the bounded figure size" % label)
            continue
        digest = cpg.file_digest(str(path))
        recorded = str(entry.get("sha256") or "").strip()
        if recorded and recorded != digest:
            problems.append("%s records sha256 %s and the file's bytes hash to %s — an asset whose "
                            "recorded hash does not match its bytes is refused, not re-hashed into "
                            "agreement" % (label, recorded[:12], digest[:12]))
            continue
        fig_alt = _display_text(entry.get("fig_alt"), "%s fig_alt" % label, forbid='"')
        caption = _display_text(entry.get("caption", row["visual_plan"].get("caption")),
                                "%s caption" % label, forbid="]")
        name = art._safe_slug(vid)
        if len(name) > 96:
            problems.append("%s visual_id slugs to %r, which exceeds the bounded asset-name length" % (label, name))
            continue
        verified[vid] = {"visual_id": vid, "unit_id": row["week"]["week_id"], "slug": row["slug"],
                         "path": path, "declared_source": str(entry.get("source_path")),
                         "suffix": suffix, "sha256": digest, "bytes": size,
                         "fig_alt": fig_alt, "caption": caption, "asset_name": name + suffix}
    for vid in sorted(set(declared) - set(verified)):
        problems.append(
            "visual %s (unit %s) is declared by the run's visual plan and no session-rendered asset file "
            "was supplied for it. A missing visual_id -> staged-asset mapping is a STRUCTURAL finding "
            "(contract:course_production_grant) and blocks staging of that page — an asset is staged "
            "because it exists and hashes, not because the session says it was made."
            % (vid, declared[vid]["week"]["week_id"]))
    if problems:
        _refuse("session-rendered figure verification refused the run:\n  - " + "\n  - ".join(problems))
    return verified


def _stage_figure(grant, target, entry):
    """Copy ONE verified asset below the target root and re-hash the staged bytes."""
    rel = "%s/%s/%s" % (FIGURE_DIRNAME, entry["slug"], entry["asset_name"])
    dest = Path(target).joinpath(*rel.split("/"))
    _assert_within(grant, dest.parent, "staged figure directory %s" % rel)
    dest.parent.mkdir(parents=True, exist_ok=True)
    _assert_within(grant, dest, "staged figure %s" % rel)
    shutil.copyfile(str(entry["path"]), str(dest))
    staged_digest = cpg.file_digest(str(dest))
    if staged_digest != entry["sha256"]:
        _refuse("staged figure %s does not hash to its verified source (%s vs %s)"
                % (rel, staged_digest[:12], entry["sha256"][:12]))
    return {"visual_id": entry["visual_id"], "unit_id": entry["unit_id"],
            "staged_path": rel, "sha256": staged_digest, "bytes": entry["bytes"],
            "fig_alt": entry["fig_alt"], "caption": entry["caption"],
            "source_path": entry["declared_source"], "source_sha256": entry["sha256"]}


def _figure_section_text(staged):
    return "\n".join([
        '![%s](../%s){fig-alt="%s"}' % (staged["caption"], staged["staged_path"], staged["fig_alt"]),
        "",
        "Session-rendered figure %s, staged by content hash (sha256 %s). Rendered accessibility review "
        "remains human-reserved." % (staged["visual_id"], staged["sha256"][:12]),
    ])


def _provenance_section_text(grant):
    return ("Substantive instructional prose on this page is model_drafted_under_grant: drafted by the "
            "operating assistant under course production grant %s, issued by %s. Mathematical and "
            "statistical correctness, pedagogical adequacy, accessibility conformance, and release remain "
            "human-reserved. This page is a draft candidate and is not release-ready."
            % (grant.get("grant_id"), grant.get("authorized_by")))


def _appended_sections(page_anatomy, staged, grant):
    """The two compiler-owned sections this module appends after the shared page assembly."""
    keys = {re.sub(r"[^a-z0-9]+", "", s["name"].casefold())
            for s in page_anatomy["compiled"]["required_sections"]}
    out = []
    for name, text in ((FIGURES_SECTION, _figure_section_text(staged) if staged else None),
                       (PROVENANCE_SECTION, _provenance_section_text(grant))):
        if text is None:
            continue
        key = re.sub(r"[^a-z0-9]+", "", name.casefold())
        if key in keys:
            _refuse("the pinned anatomy profile already declares a %r section; the compiler-owned %s "
                    "block cannot be appended without doubling a heading, and doubling it silently is "
                    "worse than refusing" % (name, name))
        out.extend(art.compose_section_block(2, name, text))
    return out


# =====================================================================================================
# advisory shortfalls — collected everywhere they can occur, absorbed nowhere
# =====================================================================================================
def _property_detail(prop):
    for key in ("finding", "detail", "reason", "status_reason", "note"):
        if str((prop or {}).get(key) or "").strip():
            return str(prop[key])
    return str({k: v for k, v in sorted((prop or {}).items()) if k not in ("status",)})[:240]


def _shortfalls_from_entries(entries, scope, unit_id=None):
    rows = []
    for entry in entries or []:
        for warning in entry.get("warnings") or []:
            rows.append({"scope": scope, "unit_id": unit_id, "check": entry.get("check"),
                         "kind": "warning", "detail": str(warning)})
        for prop in entry.get("properties") or []:
            if acct.normalise(prop.get("status")) == "warning":
                rows.append({"scope": scope, "unit_id": unit_id, "check": entry.get("check"),
                             "kind": "advisory_property",
                             "property": str(prop.get("property") or prop.get("id") or "?"),
                             "detail": _property_detail(prop)})
    return rows


# =====================================================================================================
# the course report — six separated sections, every advisory shortfall on its face
# =====================================================================================================
def _course_report_markdown(grant, request, units, staged_assets, shortfalls, checks,
                            ledger_path, capability):
    scope = str(request.get("authoring_run_scope"))
    blocking = (capability or {}).get("blocking_decision")
    unresolved_extra, reserved_extra = [], []
    if blocking:
        unresolved_extra = ["- **BLOCKER — %s.** %s" % (blocking["decision_id"], blocking["why_it_blocks"])]
        unresolved_extra += ["  - missing: %s" % m for m in blocking.get("what_is_missing") or []]
        reserved_extra = ["- **%s** (human-reserved): %s" % (blocking["decision_id"], blocking["decision"])]
    staged_by_unit = {row["unit_id"]: row for row in staged_assets}
    decision_rows = []
    for row in units:
        week = row["week"]
        visual = week.get("visual") or {}
        decision = str(visual.get("decision", "not_needed"))
        staged = staged_by_unit.get(week["week_id"])
        status = ("staged %s (sha256 %s)" % (staged["staged_path"], staged["sha256"][:12]) if staged
                  else "no asset (visual_need_decision: %s)" % decision)
        decision_rows.append("- %s: decision=%s; rationale: %s; staged asset: %s"
                             % (week["week_id"], decision, str(visual.get("rationale")).strip(), status))
    if shortfalls:
        warning_lines = ["- ADVISORY SHORTFALL%s (%d) — advisory by preserved doctrine, surfaced in full, "
                         "never a gate:" % ("S" if len(shortfalls) != 1 else "", len(shortfalls))]
        for row in shortfalls:
            where = row.get("unit_id") or row.get("scope")
            prop = (" property %s" % row["property"]) if row.get("property") else ""
            warning_lines.append("  - [%s] %s%s: %s" % (where, row.get("check"), prop, row.get("detail")))
    else:
        warning_lines = ["- No advisory shortfall (density, instructional extent, visual sufficiency) was "
                         "observed by this run's checks. Advisory floors remain advisory either way."]
    # check:run_report_structure necessarily runs AFTER this report is written; it is named here so the
    # Gates list is the run's whole declared-check story, and its outcome lives on the receipt.
    check_ids = sorted({str(entry.get("check")) for entry in checks} | {"check:run_report_structure"})
    return "\n".join([
        "# Run identity",
        "",
        "- Operation: `produce_course_draft`",
        "- Resolved runbook: `%s`" % RUNBOOK_REF,
        "- authoring_run_scope: %s" % scope,
        "- Course: %s — grant `%s` issued by %s [%s]"
        % (grant.get("course"), grant.get("grant_id"), grant.get("authorized_by"),
           grant.get("decision_source")),
        "- Execution: bounded autonomous draft executor; no publication, deployment, LMS, or release action.",
        "- Prose authority: model_drafted_under_grant (human review reserved on every candidate).",
        "- Single-use ledger: `%s` — `write_started` was recorded before the first byte below the target "
        "root, and the run settles exercised_successfully or exercised_failed THERE. The authoritative "
        "disposition is the ledger's; the human's grant record is never edited to carry it. The ledger, "
        "its lock, and its boundary witness are LOCAL single-operator records: the hash chain detects "
        "edits of a surviving file and the witness detects deletion of an individual ledger, but none of "
        "this survives deletion of all local state and none of it is cryptographic identity or "
        "tamper-proof storage." % ledger_path,
        "",
        "# Changed files",
        "",
        "- `_state/resolution/produce_course_draft/selected_control_set.yml`",
        "- `_state/run_reports/produce_course_draft.md`",
        "- `_state/authoring/production_receipt.yml`",
        "- %d unit page(s) under `notes/`, with plans under `_authoring/week_plans/` and "
        "`_authoring/visual_plans/`, observations under `_state/authoring/page_observations/`, and "
        "per-unit production records under `_state/authoring/profile_applications/`." % len(units),
        "- %d staged session-rendered figure(s) under `%s/<unit-id>/`, each hash-recorded on its unit's "
        "visual plan." % (len(staged_assets), FIGURE_DIRNAME),
        "",
        "# Unresolved issues",
        "",
        "- Content correctness, rendered accessibility conformance, source rights, and release remain "
        "unresolved human decisions — doubly so here, because the substantive prose is model-drafted.",
        *unresolved_extra,
        "",
        "# Warnings",
        "",
        *warning_lines,
        "- Advisory visual sufficiency/density/extent findings, if any, remain advisory and are not "
        "release gates.",
        "",
        "# Gates",
        "",
        "- Authorization: effective_run_authorization passed_by_human, from grant `%s` — the gate says this "
        "run MAY happen, and nothing about whether what it produced is any good." % grant.get("grant_id"),
        "- Checks recorded on the production receipt: %s." % ", ".join("`%s`" % c for c in check_ids),
        "- A passing check is evidence, not human acceptance. This report establishes no promotion, "
        "verification, or release authority.",
        "",
        "## Visual decision summary",
        "",
        *decision_rows,
        "",
        "# Human-reserved decisions",
        "",
        "- Issuing or revoking the grant; confirming the charter; mathematical/statistical correctness; "
        "pedagogical adequacy; visual sufficiency; rendered accessibility conformance; source license "
        "confirmation; whether any candidate is ever applied to a course; public promotion; release.",
        "- No candidate produced by this run is release-ready, and none is reported so.",
        *reserved_extra,
    ])


# =====================================================================================================
# the operation
# =====================================================================================================
def produce(request_path, input_root, grant_path, *, dry_run=False, when=None):
    """Stage ONE bounded course draft under ONE human course production grant. Returns a result mapping.

    Refusals raise AuthoringRuntimeError (the CLI's exit-2 idiom). Everything that can refuse BEFORE the
    grant is reserved does so; between `reserve` and the write boundary a refusal releases the grant; past
    `write_started` the grant is spent whatever happens, and a failed run leaves no partial course tree.

    THE CANONICAL EXECUTION ROOT. Ledger, lock, and witness state live under THIS repository root
    (`ROOT`), full stop. There is deliberately no `root=` or `ledger_root=` parameter on this seam: a
    caller that could redirect the spend record to an alternate empty directory would be minting second
    uses, and a failed or cleaned target must never let the same grant run again from a second empty
    state root. Synthetic validation exercises this seam inside a MIRRORED repository, whose own
    canonical root plays this role — a test mechanism, not an operational parameter.
    """
    base = ROOT

    # ---- read-only preflight: cheap refusals and the dry run; nothing here is trusted later --------
    try:
        grant = cpg.load(grant_path)
    except cpg.GrantError as exc:
        _refuse("the course production grant could not be read: %s" % exc)
    verdict = cpg.runnable_verdict(grant, root=base)
    if not verdict["runnable"]:
        _refuse("the grant does not make this run runnable:\n  - "
                + "\n  - ".join(" ".join(str(r).split()) for r in verdict["reasons"]))
    target = Path(verdict["target_root"])

    # ---- the request, through the shared validation and resolution seams --------------------------
    raw_input_root = Path(input_root)
    if raw_input_root.exists() and art._is_link_like(raw_input_root):
        _refuse("input_root may not be a symlink or junction")
    input_root = raw_input_root.resolve()
    if not input_root.is_dir():
        _refuse("input_root must exist and be a directory")
    request_file = art._resolve_under(input_root, request_path, "request path", must_exist=True)
    request = art.load_yaml(request_file)
    art.validate_request(request, input_root=input_root)
    if art._paths_overlap(input_root, target):
        _refuse("the grant's target root must be disjoint from input_root")
    resolved_plans = art._resolve_operations(request)
    template_bindings = art._resolve_authoring_template_bindings(resolved_plans)
    problems = request_grant_problems(grant, request, resolved_plans, template_bindings, target)
    if problems:
        _refuse("the request does not match the grant:\n  - " + "\n  - ".join(problems))

    # ---- the bound EFFECTIVE charter — preflight read (early refusal only; the LOCKED snapshot
    # below re-reads it and is the ONLY charter object staging trusts) ------------------------------
    charter_ref = str(grant.get("charter_ref") or "").strip()
    charter_file = charter_ref if os.path.isabs(charter_ref) else os.path.join(base, *charter_ref.split("/"))
    try:
        bound_charter = cpg.load_charter(charter_file)
    except cpg.GrantError as exc:
        _refuse("the bound effective charter could not be re-read: %s" % exc)
    if cpg.charter_digest(bound_charter) != str(grant.get("charter_digest") or ""):
        _refuse("CHARTER DRIFT at preflight: the effective charter no longer digests to the grant's "
                "charter_digest")

    # ---- pre-compose through the pure seams, so a malformed week refuses before the spend ----------
    charter_status, confirmation = art._charter_confirmation(request)
    site_layout = art._bound_template(template_bindings, "author_course_shell", "site_layout")
    page_anatomy = art._bound_template(template_bindings, "author_week_slice", "page_anatomy")
    intake = art._course_records(request, charter_status, confirmation)
    charter_problems = _charter_content_problems(bound_charter, intake[1], request)
    if charter_problems:
        _refuse("the request does not stage the bound effective charter's governed content:\n  - "
                + "\n  - ".join(charter_problems))
    shell = art._shell_records(request, target, site_layout)
    units = []
    for index in range(len(request.get("weeks") or [])):
        slug, week, week_plan, visual_plan, page = art._week_records(request, index, page_anatomy, site_layout)
        units.append({"slug": slug, "week": week, "week_plan": week_plan,
                      "visual_plan": visual_plan, "page": page})
    assets = verify_session_assets(request, units, input_root)

    if dry_run:
        return {"dry_run": True, "course_root": str(target),
                "resolved_operations": sorted(resolved_plans),
                "units": [row["week"]["week_id"] for row in units],
                "verified_session_rendered_assets": len(assets)}

    # ---- THE LOCKED FINAL AUTHORIZATION SNAPSHOT, then reserve -> boundary -> stage -> settle ------
    # Everything above was read-only preflight and is NOT trusted past this line. Under the exclusive
    # per-grant lock, every dynamic authorization measurement is repeated from fresh state: the grant
    # verdict (world, target-preflight-while-absent, registered check, ledger state), ONE fresh read of
    # the effective charter whose recomputed canonical digest must equal grant.charter_digest exactly,
    # and the charter-governed content equality — against THAT verified snapshot, which is the only
    # charter object staging consumes. There is no path on which charter A passes preflight, charter B
    # is read later, and B-shaped output is staged under A's digest: the staged content is validated
    # against the locked snapshot, and the locked snapshot is digest-equal to what the human granted.
    # Contention on the lock fails closed with the holder named; corrupt ledger or witness evidence
    # inside the lifecycle is converted to the controlled refusal path rather than a raw traceback.
    run_id = str(request["request_id"])
    stamp = _now(when)
    try:
        _lock = cpg.grant_lock(grant, base)
        _lock.__enter__()
    except cpg.GrantError as exc:
        _refuse(str(exc))
    try:
        # The GRANT itself is re-read first: the preflight object is in-memory history, and a grant
        # edited or revoked between preflight and this point must never reserve, spend, create a
        # target, or touch ledger/witness evidence. Raw byte digest, not field comparison — a grant is
        # a human's record, and ANY change to it un-decides what preflight measured.
        try:
            locked_grant = cpg.load(grant_path)
        except cpg.GrantError as exc:
            _refuse("the grant could not be re-read under the lock: %s" % exc)
        if str(locked_grant.get("_source_digest")) != str(grant.get("_source_digest")):
            _refuse("GRANT DRIFT under the lock: the grant file was changed (edited, revoked, or "
                    "replaced) between preflight and the final authorization snapshot. Nothing was "
                    "reserved and nothing was written; re-read and re-run against the grant as it now "
                    "stands.")
        grant = locked_grant  # every final authorization decision below runs on the FRESH object
        try:
            locked_charter = cpg.load_charter(charter_file)
        except cpg.GrantError as exc:
            _refuse("the effective charter could not be re-read under the lock: %s" % exc)
        if cpg.charter_digest(locked_charter) != str(grant.get("charter_digest") or ""):
            _refuse("CHARTER DRIFT under the lock: the effective charter was changed between preflight "
                    "and the final authorization snapshot; nothing was reserved and nothing was written")
        verdict = cpg.runnable_verdict(grant, root=base)
        if not verdict["runnable"]:
            _refuse("the final locked authorization snapshot is not runnable:\n  - "
                    + "\n  - ".join(" ".join(str(r).split()) for r in verdict["reasons"]))
        target = Path(verdict["target_root"])
        locked_problems = _charter_content_problems(locked_charter, intake[1], request)
        if locked_problems:
            _refuse("under the lock, the request does not stage the bound effective charter's governed "
                    "content:\n  - " + "\n  - ".join(locked_problems))
        charter_binding_record = {
            "schema_type": "course_production_charter_binding",
            "charter_ref": grant.get("charter_ref"),
            "charter_digest": grant.get("charter_digest"),
            "charter_revision_ref": grant.get("charter_revision_ref"),
            "equality_validated_fields": [f for f in CHARTER_GOVERNED_FIELDS
                                          if f in locked_charter and f in intake[1]]
                                         + (["outcomes"] if isinstance(locked_charter.get("outcomes"), list)
                                            else []),
            "meaning": ("the staged charter-bearing records derive from the request AND were "
                        "equality-validated, field by governed field, against the LOCKED snapshot of the "
                        "effective charter — read once under the per-grant lock, digest-equal to the "
                        "grant's binding; a mismatch refused the run before any reservation or write"),
        }
        try:
            cpg.reserve(grant, run_id, grant["_source_digest"], str(target), root=base, when=stamp)
        except cpg.GrantError as exc:
            _refuse(str(exc))
        crossed = completed = False
        made = False
        failure = None
        receipt = None
        try:
            if target.exists():
                # Still on the near side of the boundary: nothing was written, so the grant is released.
                # The refusal is the bounded runtime's own, verbatim in spirit and in wording. The
                # release settle itself can meet corrupted ledger/witness evidence (the one remaining
                # settlement seam), and that failure stays on the controlled refusal path too: the
                # corrupt bytes are left exactly as found, the reservation stands unsettled and fails
                # closed, and nothing was written either way.
                try:
                    cpg.settle(grant, run_id, cpg.E_RELEASED, root=base, when=_now(when),
                               detail="refused before the boundary: the course root already exists")
                except cpg.GrantError as exc:
                    _refuse("refusing to overwrite an existing course root: %s — and the release "
                            "event could not be recorded (%s). Nothing was written and the boundary "
                            "was never crossed; the reservation stands unsettled and fails closed, "
                            "the corrupted evidence is left exactly as found, and the ledger and "
                            "witness need human inspection." % (target, exc))
                _refuse("refusing to overwrite an existing course root: %s" % target)
            try:
                cpg.write_boundary(grant, run_id, root=base, when=_now(when),
                                   detail="about to create the authorized course root %s" % target)
            except cpg.GrantError as exc:
                _refuse("STOP AND FLAG — the ledger or witness refused the boundary event and nothing "
                        "was written: %s" % exc)
            crossed = True
            try:
                os.makedirs(str(target))
                made = True
                receipt = _stage_course(grant, verdict, request, resolved_plans, template_bindings,
                                        site_layout, page_anatomy, intake, shell, units, assets,
                                        target, charter_status, charter_binding_record, run_id,
                                        base, when)
                completed = True
            except art.AuthoringRuntimeError as exc:
                failure = str(exc)
                raise
            except Exception as exc:  # noqa: BLE001
                failure = "%s: %s" % (type(exc).__name__, exc)
                raise
            finally:
                if crossed and made and not completed:
                    # No partial FINAL course tree — but only a tree THIS invocation demonstrably
                    # created (os.makedirs succeeded above) is ever removed. A root that already
                    # existed, or that a rival created in the same instant, is somebody's work and
                    # is left exactly where it stands. The boundary was crossed either way, so the
                    # grant stays spent.
                    shutil.rmtree(str(target), ignore_errors=True)
        finally:
            if crossed:
                try:
                    cpg.settle(grant, run_id, cpg.E_SUCCEEDED if completed else cpg.E_FAILED,
                               root=base, when=_now(when),
                               detail=(failure or "the bounded course draft was staged and validated"))
                except cpg.GrantError as exc:
                    # The boundary was crossed and the terminal event could not be recorded — the most
                    # serious state this module can be in. It surfaces as the controlled refusal shape
                    # (never a raw traceback), names both facts, and leaves the ledger for the human.
                    _refuse("STOP AND FLAG — the run crossed the write boundary and its terminal event "
                            "could not be recorded (%s)%s. The grant must be treated as spent; the "
                            "ledger and witness need human inspection."
                            % (exc, ("; staging failure: %s" % failure) if failure else ""))
    finally:
        _lock.__exit__(None, None, None)
    return {"dry_run": False, "course_root": str(target), "receipt": receipt}


def _stage_course(grant, verdict, request, resolved_plans, template_bindings, site_layout,
                  page_anatomy, intake, shell, units, assets, target, charter_status,
                  charter_binding_record, run_id, base_root, when):
    """Everything between the write boundary and the terminal settle. Mirrors execute()'s staging order."""
    records = {}
    grant_id = grant.get("grant_id")

    # ---- intake records (the shared compiler's own five) -------------------------------------------
    records["intake"] = intake
    for name, record in zip(("course_brief.yml", "course_charter.yml", "derived_course_model.yml",
                             "production_strategy.yml", "source_authority_map.yml"), intake):
        _dump(grant, record, target / "_state" / "intake" / name)
    # The binding record: which effective charter these staged intake records were equality-validated
    # against, by digest — the lineage a reviewer needs to see that no request field overrode it.
    _dump(grant, charter_binding_record, target / "_state" / "intake" / "charter_binding.yml")

    # ---- the public shell, per the grant's pinned site_layout (execute's materialization, verbatim) --
    config, shell_rec, nav, syllabus, manifest = shell
    records["shell"] = shell
    _dump(grant, config, target / "_quarto.yml")
    _dump(grant, shell_rec, target / "_state" / "authoring" / "course_site_shell.yml")
    _dump(grant, nav, target / "_state" / "authoring" / "course_navigation.yml")
    _dump(grant, syllabus, target / "_state" / "authoring" / "public_syllabus_stub.yml")
    _dump(grant, manifest, target / "public_surface_manifest.yml")
    _write_page_text(grant, "# %s\n\nThis is a local draft course candidate. It is not released or deployed."
                     % request["course"]["title"], target / "index.qmd", "index.qmd")
    syllabus_lines = [
        "# Syllabus summary", "", "## Course identity", "", syllabus["course_identity_summary"],
        "", "## Outcomes overview", "",
    ] + ["- %s" % outcome for outcome in syllabus["outcomes_overview"]] + [
        "", "## Public policy summary", "", syllabus["public_policy_summary"],
        "", "## Assessment overview", "", syllabus["assessment_overview_descriptive"],
        "", "## LMS boundary", "", syllabus["lms_authoritative_note"],
    ]
    _write_page_text(grant, "\n".join(syllabus_lines), target / "syllabus.qmd", "syllabus.qmd")
    _write_page_text(grant, "# Notes\n\nDraft notes are listed in the site navigation.",
                     target / "notes" / "index.qmd", "notes/index.qmd")
    selected_sections = dict(site_layout["compiled"]["navbar_sections"] + site_layout["compiled"]["sidebar_sections"])
    if "schedule" in selected_sections:
        _write_page_text(grant, "# %s\n\nThis draft schedule is structural only. Calendar specifics remain "
                         "human-confirmed in the LMS." % selected_sections["schedule"],
                         target / "schedule.qmd", "schedule.qmd")
    if "resources" in selected_sections:
        _write_page_text(grant, "\n".join(["# %s" % selected_sections["resources"], "",
                                           "Public resource links remain subject to human source-rights review."]),
                         target / "resources.qmd", "resources.qmd")
    if "labs" in selected_sections:
        # The pinned layout's Labs chrome, materialized as the shared runtime stages it when a request
        # supplies no lab routes: an honest empty index, never a dead nav target and never a lab-family
        # production claim. A grant NAMING a lab family never reaches here — it is refused as unhomed
        # before the boundary.
        _write_page_text(grant, "\n".join([
            "# %s" % selected_sections["labs"], "",
            "These are local draft lab routes. Code execution is disabled; the LMS remains authoritative "
            "for any graded work.", "",
            "No lab drafts are included in this bounded request."]),
            target / "labs" / "index.qmd", "labs/index.qmd")
    (target / "assets").mkdir(exist_ok=True)
    _assert_within(grant, target / "styles.css", "styles.css")
    art.write_text(art.GENERATED_STYLESHEET, target / "styles.css")
    _assert_within(grant, target / ".gitignore", ".gitignore")
    art.write_text("_site/\n.quarto/\n_freeze/\n_state/\n/.quarto/\n**/*.quarto_ipynb", target / ".gitignore")

    # ---- the granted units: verify+stage figure, write the page, then observe the written bytes ----
    records["weeks"] = []
    records["week_runtime_evidence"] = []
    staged_assets = []
    visual_standard_selected = art._visual_standard_selected(resolved_plans)
    for row in units:
        slug, week, week_plan, visual_plan, page = (row["slug"], row["week"], row["week_plan"],
                                                    row["visual_plan"], row["page"])
        staged = None
        if visual_plan:
            staged = _stage_figure(grant, target, assets[str(visual_plan["visual_id"])])
            staged_assets.append(staged)
        # The page is assembled through the shared seam FIRST — with the visual section carrying the
        # plan's caption and nonvisual equivalent, exactly as the bounded runtime writes it — and the
        # compiler-owned figure block (the fig-alt reference to the staged asset) and the honest
        # provenance block are appended after it. Only then does the visual plan learn its staged
        # binding, so the shared compiler never emits a second, fig-alt-less image form.
        page_text = art._page_text(week, page, visual_plan, page_anatomy)
        appended = _appended_sections(page_anatomy, staged, grant)
        if appended:
            # Each appended block carries its own leading separator line; the extra newline here is the
            # line break the join cannot supply between the assembled body and the first block.
            page_text = page_text + "\n" + "\n".join(appended)
        if staged:
            visual_plan["asset_target_path"] = staged["staged_path"]
            visual_plan["asset_alt_text"] = staged["fig_alt"]
            visual_plan["session_rendered_asset"] = {
                "staged_path": staged["staged_path"], "sha256": staged["sha256"],
                "bytes": staged["bytes"], "fig_alt": staged["fig_alt"],
                "source_path": staged["source_path"], "source_sha256": staged["source_sha256"],
                "verified_by": "scripts/_course_production.py — staged because it exists and hashes, "
                               "never because the session said it was made",
            }
            if page.get("visuals"):
                page["visuals"][0]["evidence"] = (
                    "session-rendered asset staged at %s (sha256 %s); rendered review remains "
                    "human-reserved" % (staged["staged_path"], staged["sha256"][:12]))
        # The provenance label, exactly and on every page record. `model_drafted_under_grant` is the
        # honest name for what happened here; the shared compiler's default names a human author and
        # would be a laundered claim on this run.
        page["provenance"]["provenance_owner"] = cpg.PROVENANCE_LABEL
        page["provenance"]["prose_authorship"] = cpg.PROVENANCE_LABEL
        page["provenance"]["drafted_under_grant"] = grant_id
        page["provenance"]["human_review"] = "reserved; a draft is never release-ready"
        records["weeks"].append((slug, week, week_plan, visual_plan, page))
        _dump(grant, week_plan, target / "_authoring" / "week_plans" / (slug + ".yml"))
        if visual_plan:
            _dump(grant, visual_plan, target / "_authoring" / "visual_plans" / (slug + ".yml"))
        _dump(grant, page, target / "_state" / "authoring" / "page_records" / (slug + ".yml"))
        page_rel = "notes/%s.qmd" % slug
        _write_page_text(grant, page_text, target / "notes" / (slug + ".qmd"), page_rel)
        reconciliation, argument, execution = art._week_runtime_evidence(
            request, week, slug, visual_plan, course_root=target, page_rel=page_rel,
            visual_standard_selected=visual_standard_selected)
        records["week_runtime_evidence"].append((slug, reconciliation, argument, execution))
        _dump(grant, reconciliation, target / "_state" / "authoring" / "visual_reconciliation" / (slug + ".yml"))
        _dump(grant, argument, target / "_state" / "authoring" / "visual_argument" / (slug + ".yml"))
        if execution is not None:
            _dump(grant, execution, target / "_state" / "execution_evidence" / (slug + ".yml"))
    records["visual_decision_document"] = art._visual_decision_document(request, records["weeks"])
    _dump(grant, records["visual_decision_document"],
          target / "_state" / "authoring" / "visual_decision_summary.yml")

    # ---- shared record validation + resolver evidence, exactly as execute orders them --------------
    observed_context, observed_provenance = art._observed_expectation_context(resolved_plans)
    if observed_provenance is not None:
        _dump(grant, observed_provenance,
              target / "_state" / "authoring" / "observed_expectation_resolution.yml")
    checks = art._validate_generated(records, target, template_bindings, observed_context)
    capability = (observed_context or {}).get("capability")
    operation_evidence, evidence_checks = art._write_operation_evidence(
        target, resolved_plans, template_bindings, capability=capability)
    checks.extend(evidence_checks)

    # ---- per-unit observation and production records, over the STAGED bytes ------------------------
    control_ref = (observed_context or {}).get("control_profile")
    anatomy_available = observed_context is not None and observed_context.get("anatomy") is not None
    observations = []
    # The three unit-scoped checks are collected below WITH their unit ids; collecting them here too would
    # list every advisory shortfall twice, and a doubled list reads as more findings than the run had.
    unit_scoped = {"check:page_observed_anatomy", "check:page_observed_visual_evidence",
                   "check:week_visual_links"}
    shortfalls = _shortfalls_from_entries(
        [entry for entry in checks if entry.get("check") not in unit_scoped], "course")
    for row in records["weeks"]:
        slug, week, week_plan, visual_plan, _page = row
        page_rel = "notes/%s.qmd" % slug
        obs_path = "_state/authoring/page_observations/produce_course_draft.%s.yml" % slug
        if anatomy_available:
            declared = art._declared_plan_for_observation(week, visual_plan, records, slug)
            anat = anat_check.run_path(str(target), page_rel, control_ref, declared=declared)
            vis = vis_check.run_path(str(target), page_rel, control_ref, declared=declared)
            entries = [
                {"check": "check:page_observed_anatomy", "status": anat["receipt_entry"]["status"],
                 "errors": anat["errors"], "warnings": anat["warnings"], "properties": anat["properties"],
                 "status_reason": anat["receipt_entry"].get("status_reason")},
                {"check": "check:page_observed_visual_evidence", "status": vis["receipt_entry"]["status"],
                 "errors": vis["errors"], "warnings": vis["warnings"], "properties": vis["properties"],
                 "status_reason": vis["receipt_entry"].get("status_reason")},
            ]
            observed_note = ("the STAGED BYTES below the authorized target root — the written page and its "
                             "staged assets, never the request and never the session's account of itself")
        else:
            reason = ("the resolved control-profile composition selects no course-family page anatomy "
                      "profile, so the written page was observed against nothing; each property is "
                      "recorded not_started WITH this reason rather than dropped")
            entries = [{"check": name, "status": "not_started", "errors": [], "warnings": [],
                        "properties": [], "status_reason": reason}
                       for name in ("check:page_observed_anatomy", "check:page_observed_visual_evidence")]
            observed_note = "no observation was evaluable; see status_reason"
        unit_shortfalls = _shortfalls_from_entries(entries, "unit", unit_id=week["week_id"])
        unit_shortfalls.extend(_shortfalls_from_entries(
            [{"check": "check:week_visual_links",
              "warnings": wvl_check.reconcile(next(r for s, r, _a, _e in records["week_runtime_evidence"]
                                                   if s == slug))}],
            "unit", unit_id=week["week_id"]))
        shortfalls.extend(unit_shortfalls)
        observation = {"schema_type": OBSERVATION_SCHEMA, "unit_id": week["week_id"], "page_ref": page_rel,
                       "observed_from": observed_note, "checks": entries,
                       "expectation_source": control_ref}
        _dump(grant, observation, Path(target).joinpath(*obs_path.split("/")))
        observations.append({"unit_id": week["week_id"], "observation_ref": obs_path,
                             "checks": [{k: e.get(k) for k in ("check", "status", "status_reason")}
                                        for e in entries]})
        # The per-unit production record: which pinned profiles shaped which outputs, what the visual
        # decision was and where its asset stands, and every advisory shortfall observed for the unit —
        # none absorbed. Evidence, not acceptance.
        family = _family_index(grant).get("weekly_notes") or {}
        staged = next((s for s in staged_assets if s["unit_id"] == week["week_id"]), None)
        unit_record = {
            "schema_type": UNIT_RECORD_SCHEMA,
            "unit_id": week["week_id"],
            "families_produced": ["weekly_notes"],
            "composition": {slot: dict((family.get("composition") or {}).get(slot) or {})
                            for slot in cpg.COMPOSITION_SLOTS},
            "outputs": {"page": page_rel,
                        "week_plan": "_authoring/week_plans/%s.yml" % slug,
                        "visual_plan": ("_authoring/visual_plans/%s.yml" % slug) if visual_plan else None,
                        "page_record": "_state/authoring/page_records/%s.yml" % slug,
                        "observation": obs_path},
            "visual": {"visual_need_decision": str((week.get("visual") or {}).get("decision", "not_needed")),
                       "rationale": str((week.get("visual") or {}).get("rationale")),
                       "visual_id": visual_plan.get("visual_id") if visual_plan else None,
                       "staged_asset": staged},
            "advisory_shortfalls": unit_shortfalls,
            "unresolved_issues": ["correctness, pedagogy, rendered accessibility, source rights, and "
                                  "release remain human-reserved for this model-drafted draft"],
            "prose_provenance": cpg.PROVENANCE_LABEL,
        }
        _dump(grant, unit_record,
              target / "_state" / "authoring" / "profile_applications" / ("produce_course_draft.%s.yml" % slug))

    # ---- the consolidated selection record (the preflight step's product) --------------------------
    seen, selected_controls = set(), []
    for operation in sorted(resolved_plans):
        for item in (resolved_plans[operation].get("selected_control_set") or {}).get("selected_controls") or []:
            key = repr(item)
            if key not in seen:
                seen.add(key)
                selected_controls.append(item)
    consolidated = {
        "schema_type": "selected_control_set",
        "for_operation": "produce_course_draft",
        "selected_controls": selected_controls,
        "operation_selections": {op: "_state/resolution/%s/selected_control_set.yml" % op
                                 for op in sorted(resolved_plans)},
        "family_composition_bindings": [
            {"family_id": str(f.get("family_id")),
             "class_structure_basis": str(f.get("class_structure_basis")),
             "composition": {slot: dict((f.get("composition") or {}).get(slot) or {})
                             for slot in cpg.COMPOSITION_SLOTS}}
            for f in (grant.get("artifact_families") or []) if isinstance(f, dict)],
        "grant": {"grant_id": grant_id, "grant_file_sha256": grant.get("_source_digest"),
                  "charter_digest": grant.get("charter_digest")},
        "note": "Consolidated from the per-operation resolver selections; the pins are the grant's, "
                "re-resolved rather than restated.",
    }
    _dump(grant, consolidated,
          target / "_state" / "resolution" / "produce_course_draft" / "selected_control_set.yml")

    # The grant-structure check, recorded AS IT ACTUALLY RAN: the registered checkable executed during
    # preflight (course_production_grant.runnable_verdict), before any reservation, target creation, or
    # ledger write, and this entry is its real result carried forward — never a restatement on the
    # checker's behalf. A grant the checker refuses never reaches this line.
    registered = dict(verdict.get("registered_check") or {})
    if registered.get("status") != "passed_automated":
        _refuse("the registered grant-structure check did not pass preflight and this run should never "
                "have reached staging: %s" % (registered.get("errors") or ["no recorded result"]))
    checks.append({"check": GRANT_STRUCTURE_CHECK,
                   "errors": list(registered.get("errors") or []),
                   "status": registered.get("status"),
                   "ran": registered.get("ran")})

    # ---- the course report, validated by the same structural check every report answers to ---------
    ledger = cpg.ledger_path(grant, base_root).replace("\\", "/")
    report_rel = "_state/run_reports/produce_course_draft.md"
    report_text = _course_report_markdown(grant, request, units, staged_assets, shortfalls, checks,
                                          ledger, capability)
    report_path = Path(target).joinpath(*report_rel.split("/"))
    _assert_within(grant, report_path, report_rel)
    art.write_text(report_text, report_path)
    report_errors = report_check.validate(str(report_path))
    checks.append({"check": "check:run_report_structure", "operation": "produce_course_draft",
                   "errors": list(report_errors or []),
                   "status": "passed_automated" if not report_errors else "blocked",
                   "status_reason": None if not report_errors else "the run report checker returned findings"})
    if report_errors:
        _refuse("check:run_report_structure rejected the course report: %s" % "; ".join(report_errors))

    # ---- the durable receipt -----------------------------------------------------------------------
    source_digest, source_rows = art._source_digest(target)
    state_digest, state_rows = art._state_evidence_digest(target)
    receipt = {
        "schema_type": RECEIPT_SCHEMA,
        "request_id": request["request_id"],
        "run_id": run_id,
        "produced_on": _now(when),
        "runbook_ref": RUNBOOK_REF,
        "run_attributes": {"purpose": "author", "lane": "authoring",
                           "authorization": "draft", "target_surface": "public"},
        "execution_classification": "autonomous_executor",
        "authoring_run_scope": str(request.get("authoring_run_scope")),
        "charter_authority_status": charter_status,
        "course_root": str(target).replace("\\", "/"),
        "grant": {
            "grant_id": grant_id,
            "grant_file": grant.get("_source_path"),
            "grant_file_sha256": grant.get("_source_digest"),
            "authorized_by": grant.get("authorized_by"),
            "decision_source": grant.get("decision_source"),
            "issued_on": grant.get("issued_on"),
            "course": grant.get("course"),
            "charter_ref": grant.get("charter_ref"),
            "charter_digest": grant.get("charter_digest"),
            "effective_run_authorization": verdict.get("effective_run_authorization"),
        },
        "exercise": {
            "ledger": ledger,
            "boundary": "write_started was recorded before the first byte below the target root; the "
                        "terminal disposition is settled in the ledger and never edited onto the grant",
        },
        "artifact_families": consolidated["family_composition_bindings"],
        "units": [{"unit_id": row["week"]["week_id"], "slug": row["slug"],
                   "page": "notes/%s.qmd" % row["slug"]} for row in units],
        "staged_visual_assets": staged_assets,
        "prose_provenance": {
            "label": cpg.PROVENANCE_LABEL,
            "statement": "Substantive pedagogical prose was drafted by the operating assistant under this "
                         "grant's explicit prose authority and is labelled so on every page record; human "
                         "review of every candidate remains reserved.",
        },
        "resolved_runbooks": [resolved_plans[op]["resolved_run_plan"]["runbook"]["ref"]
                              for op in sorted(resolved_plans)],
        "operation_evidence": operation_evidence,
        "observations": observations,
        "checks": checks,
        "advisory_shortfalls": shortfalls,
        "advisory_posture": "Every advisory shortfall the run observed is listed here and on the course "
                            "report; density, instructional extent, and visual sufficiency never gate.",
        "source_digest": source_digest,
        "source_files": [r[0] for r in source_rows],
        "state_evidence_digest": state_digest,
        "state_evidence_files": [r[0] for r in state_rows],
        "state_evidence_note": "computed before this receipt was written; the receipt itself is the one "
                               "_state record the digest cannot cover",
        "render_resources_note": "staged figures live under assets/figures/ as source; the generated "
                                 "_quarto.yml does not list assets/ as a render resource in 0.1.0, and the "
                                 "separate bounded render command remains the only local-render path",
        "limitations": list(PRODUCTION_LIMITATIONS),
    }
    if capability is not None:
        receipt["page_construction_capability"] = capability.get("evaluable_for_ordinary_weekly_production")
        receipt["blocking_human_reserved_decisions"] = (
            [capability["blocking_decision"]] if capability.get("blocking_decision") else [])
    _dump(grant, receipt, target / "_state" / "authoring" / "production_receipt.yml")
    return receipt
