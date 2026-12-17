#!/usr/bin/env python3
"""_course_draft_labs — the public instructional-lab family inside the Course Draft kernel.

WHAT THIS IS. The kernel half of the family `instructional_labs`, proposed in
decisions/authoring/course_draft_instructional_lab_v01_proposal.yml and activated for ordinary Course Draft plans
on 2026-09-26 (contract:course_draft_instructional_lab; check:course_draft_instructional_lab owns the record
shapes). Public, UNGRADED learning activities,
demonstrations, practice and reproducible student work, owned by Authoring. It supports three course
shapes under the SAME plan / one-approval / bundle / receipt lifecycle: a notes-only course (nothing here
runs), a lab-led course whose units are labs with no fabricated lecture-note wrappers, and a mixed course in
which only selected units carry a companion lab.

ADMITTED ONLY BY AN AUTHORITY. Every entry point is reached only when a plan declares the family. A plan that does
is resolved only under an ADMITTING AUTHORITY read from one of two fixed governed paths: the owner's activation
(Matt Hester's record of 2026-09-26, which stands in the committed repository and is read first), or a synthetic
evaluation authority that claims no human decision and admits only exact committed synthetic syllabi, present
only in disposable validation worlds. With neither, a lab plan refuses before any write, and an invalid owner
record refuses outright rather than falling through. There is no CLI flag, parameter, or environment switch that
relabels work as synthetic. The activation approves no plan: each real course takes its own plan and approval.

WHAT THE HARNESS DOES WITH A LAB. It measures the plan-bound half (inventory reconciliation, the lab
obligations, the lab production scope), stages lab pages and student downloads BYTE-PRESERVED, composes the
labs overview and lab-aware schedule, keeps downloads out of every render target, verifies the rendered
copies, and records everything in the existing private records. It NEVER executes student code: downloads
are data, copied as Quarto resources under a config that disables execution and a --no-execute render.

Evidence, not certification: every measure here is mechanical completeness. Whether a lab teaches well,
whether its code is correct, and whether its files are fit for students stay with the human reviewer.
"""
from __future__ import annotations

import html.parser
import io
import os
import posixpath
import re
import shutil
import sys
import urllib.parse
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import yaml  # noqa: E402

import _authoring_runtime as art  # noqa: E402
import authoring_draft_grant as _adg  # noqa: E402  (file digest, link/ancestor helpers)
import check_course_draft_bundle as bundle_check  # noqa: E402
import check_course_draft_lab as lab_check  # noqa: E402  (the record shapes this module relies on)
import check_course_draft_public_separation as sep_check  # noqa: E402

FAMILY_ID = lab_check.FAMILY_ID
CHECK_ID = lab_check.CHECK_ID
AUTHORITY_PATHS = lab_check.AUTHORITY_PATHS
PROPOSAL_PATH = lab_check.PROPOSAL_PATH
LAB_SITE_PROFILE = "template_profile:site_layout_course_family_instructional_labs"
LAB_BASELINE_PROFILE = "control_profile:course_draft_instructional_lab_baseline"
LAB_RECORD_SCHEMA = "course_draft_lab_record"
LABS_STATE_DIRNAME = "_state/course_draft/labs"
LABS_INDEX = "labs/index.qmd"
DOWNLOADS_ROUTE = "downloads/"
NOTES_FAMILY = "weekly_notes"

file_digest = _adg.file_digest

# The lab production-scope fields the selected lab baseline must record (no fallbacks live in this module).
_LAB_RANGES = (("prose_words", "prose_words_target", 20000), ("visuals", "visuals_target", 50))
_LAB_FLOORS = ("h2_sections_floor", "task_steps_floor", "checkpoints_floor", "checkpoints_target")
_ORDERED_ITEM_RX = re.compile(r"(?m)^ {0,3}\d{1,3}[.)][ \t]+(\S.*)$")
TASK_STEP_MIN_WORDS = 3


def _cd():
    """The kernel module, imported lazily: it imports this one."""
    import _course_draft
    return _course_draft


def _refuse(message):
    raise art.AuthoringRuntimeError(message)


# =====================================================================================================
# plan shape helpers
# =====================================================================================================
def plan_has_labs(plan):
    return FAMILY_ID in lab_check.plan_families(plan)


def lab_entries(plan):
    block = (plan or {}).get(FAMILY_ID) or {}
    return [e for e in (block.get("labs") or []) if isinstance(e, dict)] if isinstance(block, dict) else []


def labs_by_unit(plan):
    return {str(e.get("unit_id")): e for e in lab_entries(plan)}


def unit_has_notes(unit):
    return NOTES_FAMILY in lab_check.unit_families(unit)


def notes_units(plan):
    return [u for u in ((plan or {}).get("units") or []) if isinstance(u, dict) and unit_has_notes(u)]


def unit_position(plan, unit_id):
    for index, unit in enumerate((plan or {}).get("units") or [], start=1):
        if str((unit or {}).get("unit_id")) == str(unit_id):
            return index
    return 0


def lab_scope(plan, unit_id):
    block = (plan or {}).get(FAMILY_ID) or {}
    scope = block.get("scope") or {}
    return dict(scope.get("default") or {}, **((scope.get("per_lab") or {}).get(str(unit_id)) or {}))


def _plain(text):
    return " ".join(str(text or "").split())


def setup_phrase(setup):
    labels = [lab_check.SETUP_LABELS.get(str(s), str(s)) for s in (setup or [])]
    if not labels:
        return "nothing to install"
    return labels[0] if len(labels) == 1 else ", ".join(labels[:-1]) + " and " + labels[-1]


# =====================================================================================================
# PLAN RESOLUTION: hygiene, the authority gate, the lab baseline, the lab scope, the site gate
# =====================================================================================================
def printed_plan_fields(plan):
    """Every lab string a composed page or the summary interpolates: (the string, the field's name, whether it
    sits in a table row or a link label)."""
    fields = []
    for lab in lab_entries(plan) if plan_has_labs(plan) else []:
        uid = lab.get("unit_id")
        fields.append((_plain(lab.get("title")), "lab %s title" % uid, True))
        for key in ("purpose", "basis_note", "workload", "demonstration_reason", "adjustment_reason"):
            if lab.get(key) is not None:
                fields.append((_plain(lab.get(key)), "lab %s %s" % (uid, key), False))
        for item in lab.get("downloads") or []:
            if isinstance(item, dict):
                for key in ("name", "purpose"):
                    fields.append((_plain(item.get(key)), "lab %s download %s" % (uid, key), key == "name"))
    return fields


def plan_field_problems(plan):
    """Shell-field hygiene over every lab string a composed page or the summary interpolates (the same
    measure the kernel applies to every other interpolated plan string)."""
    cd = _cd()
    found = [cd._shell_field_problem(value, what, table_or_link=in_table)
             for value, what, in_table in printed_plan_fields(plan)]
    return [problem for problem in found if problem]


def _load_governed(base, rel, what, expected_sha=None):
    """Read one governed record from its FIXED path, link-swept, optionally digest-verified."""
    path = os.path.abspath(os.path.join(base, *rel.split("/")))
    for anc in _adg._ancestors(path):
        if os.path.exists(anc) and _adg._link_like(anc):
            _refuse("%s reaches through a symlink or junction at %s" % (what, anc))
    if not os.path.isfile(path):
        return None, None, None
    digest = file_digest(path)
    if expected_sha is not None and digest != str(expected_sha):
        _refuse("LAB AUTHORITY DRIFT: %s hashes to %s… and the plan binds %s… — the record the plan was "
                "resolved under changed; resolve a revised plan and record a fresh approval"
                % (rel, digest[:12], str(expected_sha)[:12]))
    try:
        with io.open(path, encoding="utf-8") as fh:
            record = yaml.safe_load(fh) or {}
    except (OSError, yaml.YAMLError) as exc:
        _refuse("%s could not be read as YAML (%s)" % (rel, " ".join(str(exc).split())[:160]))
    return path, record, digest


NOT_ACTIVATED = (
    "the plan declares the instructional_labs family, the PROPOSED public instructional-lab path "
    "(decisions/authoring/course_draft_instructional_lab_v01_proposal.yml). It is not activated in this "
    "repository: no owner activation record stands at %s, and no synthetic evaluation authority stands at %s. "
    "Ordinary activation follows the owner's disposition of the reviewed design; nothing here relabels a "
    "course as synthetic. The plan was not summarized and nothing was written."
    % (AUTHORITY_PATHS["ordinary_activation"], AUTHORITY_PATHS["synthetic_evaluation"]))


def resolve_authority(resolved, base):
    """The admitting authority for a lab plan: (binding, record). Refuses whenever none admits it."""
    block = resolved.get(FAMILY_ID) if isinstance(resolved.get(FAMILY_ID), dict) else {}
    recorded = block.get("authority")
    if isinstance(recorded, dict) and recorded.get("record"):
        kind = str(recorded.get("kind") or "")
        rel = str(recorded.get("record") or "")
        if kind not in AUTHORITY_PATHS or rel != AUTHORITY_PATHS[kind]:
            _refuse("the plan binds the lab authority %r (%s), which is not one of the two governed authority "
                    "records" % (rel, kind))
        _path, record, digest = _load_governed(base, rel, "the plan's lab authority",
                                               expected_sha=recorded.get("sha256"))
        if record is None:
            _refuse("the lab authority this plan was resolved under (%s) no longer stands — a withdrawn "
                    "authority admits nothing; resolve a revised plan under whatever authority now stands"
                    % rel)
    else:
        kind = rel = record = digest = None
        for candidate in ("ordinary_activation", "synthetic_evaluation"):
            _path, found, found_digest = _load_governed(base, AUTHORITY_PATHS[candidate],
                                                        "the %s lab authority" % candidate)
            if found is not None:
                kind, rel, record, digest = candidate, AUTHORITY_PATHS[candidate], found, found_digest
                break
        if record is None:
            _refuse(NOT_ACTIVATED)
    problems = lab_check.validate_authority(record, root=base, expected_kind=kind)
    if problems:
        _refuse("the %s lab authority at %s does not validate, and a malformed authority admits nothing:\n  - %s"
                % (kind, rel, "\n  - ".join(problems[:6])))
    if not lab_check.authority_admits(record, resolved):
        _refuse("the synthetic evaluation authority at %s admits only its named synthetic syllabi (exact "
                "syllabus digest and SYN course id); this plan's syllabus and course %r are not among them. "
                "Synthetic evaluation never stands in for the ordinary activation a real course needs."
                % (rel, ((resolved.get("course") or {}).get("course_id"))))
    return {"kind": kind, "record": rel, "sha256": digest}, record


def resolve_capability(resolved, base):
    block = resolved.get(FAMILY_ID) if isinstance(resolved.get(FAMILY_ID), dict) else {}
    recorded = block.get("capability") if isinstance(block.get("capability"), dict) else {}
    _path, record, digest = _load_governed(base, PROPOSAL_PATH, "the lab proposal",
                                           expected_sha=recorded.get("sha256") or None)
    if record is None:
        _refuse("the lab proposal record %s is missing; the candidate family has no capability record"
                % PROPOSAL_PATH)
    problems = lab_check.validate_proposal(record)
    if problems:
        _refuse("the lab proposal record does not validate:\n  - " + "\n  - ".join(problems[:6]))
    return {"record": PROPOSAL_PATH, "sha256": digest}


def lab_default_scope(baseline_record):
    """The lab baseline's recorded ranges and floors — validated, never defaulted."""
    cd = _cd()
    name = str((baseline_record or {}).get("id") or "the selected lab baseline")
    settings = ((baseline_record or {}).get("settings") or {}).get("lab_production_scope")
    if not isinstance(settings, dict) or not settings:
        _refuse("%s declares no settings.lab_production_scope — a lab baseline records its own ranges, and "
                "a notes baseline cannot serve the lab slot" % name)
    scope = {}
    for key, settings_key, bound in _LAB_RANGES:
        value = settings.get(settings_key)
        problems = cd._range_problems(list(value) if isinstance(value, (list, tuple)) else value,
                                      "%s %s" % (name, settings_key), bound)
        if problems:
            _refuse("the selected lab baseline does not validate:\n  - " + "\n  - ".join(problems))
        scope[key] = [int(value[0]), int(value[1])]
    floor = settings.get("prose_words_floor")
    if floor is not None and floor != scope["prose_words"][0]:
        _refuse("%s declares prose_words_floor %r unequal to its target's low edge %r"
                % (name, floor, scope["prose_words"][0]))
    for key in _LAB_FLOORS:
        problems = cd._floor_problems(settings.get(key), "%s %s" % (name, key))
        if problems:
            _refuse("the selected lab baseline does not validate:\n  - " + "\n  - ".join(problems))
        scope[key] = int(settings.get(key))
    if scope["checkpoints_target"] < scope["checkpoints_floor"]:
        _refuse("%s declares a checkpoint target below its floor" % name)
    if "demonstration_expected" not in settings:
        _refuse("%s declares no demonstration_expected" % name)
    scope["demonstration_expected"] = bool(settings.get("demonstration_expected"))
    return scope


def resolve_block(resolved, input_root, base, index):
    """The resolved `instructional_labs` block: the labs as the plan states them plus the resolver-bound
    lab baseline, proposal (capability), admitting authority, per-lab scope, and plain qualifications.
    Deterministic; an already-resolved block re-measures exactly the records it binds."""
    del input_root  # the syllabus digest the authority admits is already verified by the kernel
    cd = _cd()
    block = resolved.get(FAMILY_ID)
    problems = lab_check.validate_lab_plan_block(resolved)
    if problems:
        _refuse("the plan's instructional-lab block does not validate:\n  - " + "\n  - ".join(problems[:8]))
    capability = resolve_capability(resolved, base)
    authority, _record = resolve_authority(resolved, base)
    selection = dict(block.get("baseline") or {})
    path, baseline_record, baseline_sha = cd._resolve_pin(index, selection.get("profile"),
                                                          selection.get("version"), "lab_baseline")
    default = lab_default_scope(baseline_record)
    per_lab = {}
    for lab in lab_entries(resolved):
        merged = dict(default)
        for key, value in (lab.get("adjusted") or {}).items():
            merged[key] = list(value) if isinstance(value, (list, tuple)) else int(value)
        merged["demonstration_expected"] = lab.get("demonstration") == "expected"
        if merged["checkpoints_target"] < merged["checkpoints_floor"]:
            merged["checkpoints_target"] = merged["checkpoints_floor"]
        per_lab[str(lab.get("unit_id"))] = merged
    computed_scope = {"default": default, "per_lab": per_lab}
    declared_scope = block.get("scope")
    if isinstance(declared_scope, dict) and declared_scope:
        if cd.wb.canonical_digest(declared_scope) != cd.wb.canonical_digest(computed_scope):
            _refuse("SILENT WEAKENING REFUSED: the plan's lab scope does not equal the scope its lab baseline "
                    "and recorded per-lab adjustments resolve to — a lab deviation is recorded only through "
                    "an adjustment with its reason")
    qualifications = []
    if authority["kind"] == "synthetic_evaluation":
        qualifications.append("The lab part of this plan runs under a synthetic evaluation arrangement for the "
                              "proposed lab path, not under an ordinary activation; a draft made this way is "
                              "validation material, not a course")
    qualifications.append("Lab pages are measured for their structure (purpose, setup, inputs, a task sequence, "
                          "checkpoints, reflection, and what students make), never for how well they teach")
    declared_q = block.get("qualifications")
    if declared_q not in (None, []) and list(declared_q) != qualifications:
        _refuse("the plan's lab qualifications differ from the ones its authority and baseline resolve to; "
                "qualifications are computed and shown, never edited")
    out = {}
    for key in ("labs", "baseline", "capability", "authority", "scope", "qualifications"):
        if key == "labs":
            out["labs"] = block.get("labs")
        elif key == "baseline":
            out["baseline"] = {"profile": selection.get("profile"), "version": str(selection.get("version")),
                               "resolution": lab_check.LAB_BASELINE_RESOLUTION,
                               "display_title": str(baseline_record.get("title") or "lab baseline"),
                               "record_path": os.path.relpath(path, base).replace("\\", "/"),
                               "record_sha256": baseline_sha}
        elif key == "capability":
            out["capability"] = capability
        elif key == "authority":
            out["authority"] = authority
        elif key == "scope":
            out["scope"] = computed_scope
        else:
            out["qualifications"] = qualifications
    return out


def site_problems(resolved, site_record):
    """The site gate. A presentation that REQUIRES a family serves only plans declaring it, and a lab plan
    needs a presentation with a navigation section for the lab family and none advertising absent notes."""
    pres = (site_record or {}).get("site_presentation") or {}
    families = lab_check.plan_families(resolved)
    problems = []
    required = str(pres.get("requires_family") or "").strip()
    if required and required not in families:
        problems.append("the site presentation %s is the candidate lab layout and serves only plans that declare "
                        "the %s family" % ((site_record or {}).get("id"), required))
    if FAMILY_ID in families:
        sections = [e for where in ("navbar", "sidebar")
                    for e in ((pres.get(where) or {}).get("sections") or []) if isinstance(e, dict)]
        if not any(str(e.get("conditional_on_family") or "") == FAMILY_ID for e in sections):
            problems.append("the selected site presentation %s carries no navigation section for the "
                            "instructional_labs family; select %s explicitly (plan_override). The Labs section "
                            "some presentations hold ready belongs to a different, unhomed family and is never "
                            "borrowed" % ((site_record or {}).get("id"), LAB_SITE_PROFILE))
        if not notes_units(resolved):
            for entry in sections:
                if str(entry.get("section")) == "notes" and not entry.get("conditional_on_family"):
                    problems.append("the selected site presentation always shows a Notes section, and this "
                                    "lab-led plan has no notes; a lab-led course takes a presentation whose "
                                    "Notes section is conditional on the notes family")
                    break
    return problems


# =====================================================================================================
# THE APPROVAL SUMMARY — plain language for a lab plan
# =====================================================================================================
def _authority_phrase(resolved):
    kind = (((resolved.get(FAMILY_ID) or {}).get("authority")) or {}).get("kind")
    if kind == "synthetic_evaluation":
        return ("a synthetic evaluation arrangement for the proposed lab path (it admits only named synthetic "
                "syllabi and is not an ordinary activation)")
    return "the lab path as its owner activated it"


def navigation_lines(resolved, overview):
    """'Course organization' lines that replace the notes-only navigation description."""
    labs = lab_entries(resolved)
    notes = notes_units(resolved)
    lines = []
    if notes:
        lines.append("- Under Notes: %s, then the %d unit%s that have notes, in order."
                     % (overview, len(notes), "" if len(notes) == 1 else "s"))
    lines.append("- Under Labs: %s, then %s in unit order; each lab page links the files it uses."
                 % (overview, "the course's one lab" if len(labs) == 1 else "the %d labs" % len(labs)))
    lines.append("- Under Resources: %s only, for now — one page listing the readings and tools. More pages "
                 "appear there only if this course later has them." % overview)
    return lines


def depth_lines(resolved, notes_depth):
    """'Teaching depth' lines: the notes lines (nested, and only when the course has notes), then one line
    per lab. The notes lines are the kernel's own, unchanged."""
    lines = []
    if notes_units(resolved):
        lines.append("- Units with notes keep the standard teaching depth:")
        lines += ["  " + ln for ln in notes_depth]
    lines.append("- Labs are held to their own lab targets, not to the notes targets:")
    for lab in lab_entries(resolved):
        scope = lab_scope(resolved, lab.get("unit_id"))
        prose = scope.get("prose_words") or ["?", "?"]
        demo = ("a worked demonstration" if scope.get("demonstration_expected")
                else "no worked demonstration (%s)" % _plain(lab.get("demonstration_reason")).rstrip("."))
        lines.append("  - %s: about %s to %s words of lab guidance, at least %s ordered task steps, at least %s "
                     "checkpoint%s, and %s." % (_plain(lab.get("title")), prose[0], prose[1],
                                                scope.get("task_steps_floor"), scope.get("checkpoints_floor"),
                                                "" if scope.get("checkpoints_floor") == 1 else "s", demo))
    return lines


def unit_suffix(resolved, unit):
    lab = labs_by_unit(resolved).get(str((unit or {}).get("unit_id")))
    if lab is None:
        return ""
    if lab.get("role") == "primary":
        return " — this unit is a lab: %s" % _plain(lab.get("title"))
    return " — with a companion lab: %s" % _plain(lab.get("title"))


def labs_section_lines(resolved):
    lines = ["## Labs", ""]
    lines.append("- The labs below come from %s. Every lab is ungraded practice; graded work stays in the LMS."
                 % ("the syllabus and explicit curation"
                    if len({lab.get("basis") for lab in lab_entries(resolved)}) > 1
                    else ("the syllabus" if all(lab.get("basis") == "syllabus" for lab in lab_entries(resolved))
                          else "explicit curation")))
    for lab in lab_entries(resolved):
        uid = lab.get("unit_id")
        kind = ("the lab is the unit's teaching" if lab.get("role") == "primary"
                else "a companion to the unit's notes")
        lines.append("- %s (%s; %s)." % (_plain(lab.get("title")), uid, kind))
        lines.append("  - Purpose: %s" % _plain(lab.get("purpose")).rstrip(".") + ".")
        lines.append("  - Why it is here: %s (%s)." % (_plain(lab.get("basis_note")).rstrip("."),
                                                        "from the syllabus" if lab.get("basis") == "syllabus"
                                                        else "chosen by explicit curation"))
        lines.append("  - Time and setup: %s; students need %s." % (_plain(lab.get("workload")).rstrip("."),
                                                                   setup_phrase(lab.get("setup"))))
        downloads = [d for d in (lab.get("downloads") or []) if isinstance(d, dict)]
        if downloads:
            lines.append("  - Files students download: %s."
                         % "; ".join("%s (%s: %s)" % (d.get("name"), str(d.get("role")).replace("_", " "),
                                                      _plain(d.get("purpose")).rstrip("."))
                                     for d in downloads))
        else:
            lines.append("  - Files students download: none.")
        if lab.get("demonstration") == "not_planned":
            lines.append("  - Deviation: no worked demonstration, because %s."
                         % _plain(lab.get("demonstration_reason")).rstrip("."))
        if lab.get("adjusted"):
            lines.append("  - Deviation: adjusted targets, because %s."
                         % _plain(lab.get("adjustment_reason")).rstrip("."))
    lines.append("- Lab files are plain text (R scripts, data tables, Quarto and LaTeX sources) served with the "
                 "site. Building the preview never runs them; students run them on their own machines.")
    lines.append("")
    return lines


NO_NOTES_DEPTH = "- Teaching depth for notes: not used, because every unit of this course is a lab."
NO_ADJUSTMENTS = "- None: every unit with notes runs on its baseline unchanged, and every lab on the lab baseline."


def delivery_label(resolved, label):
    """A lab-led course is not a lecture course, whatever three-credit pattern it follows."""
    if notes_units(resolved):
        return label
    return label.replace(" lecture course", " course taught through labs")


def construction_lines(resolved):
    block = resolved.get(FAMILY_ID) or {}
    baseline = block.get("baseline") or {}
    return ["- Lab depth: %s — an explicit selection recorded on this plan."
            % _cd()._human_label(baseline.get("display_title"), "the lab baseline"),
            "- Labs: planned under %s." % _authority_phrase(resolved)]


def site_sentence(resolved, label):
    if notes_units(resolved):
        return ("- %s — a public course site: landing page with course overview, syllabus summary, schedule, "
                "unit notes, labs with their files, and resources, with the site's own typography and styling."
                % label)
    return ("- %s — a public course site: landing page with course overview, syllabus summary, schedule, labs "
            "with their files, and resources, with the site's own typography and styling." % label)


def target_lines(resolved, notes_line):
    lines = [notes_line.replace("Each ordinary unit:", "Each ordinary unit with notes:")] \
        if notes_units(resolved) else []
    default = ((resolved.get(FAMILY_ID) or {}).get("scope") or {}).get("default") or {}
    prose = default.get("prose_words") or ["?", "?"]
    lines.append("- Each lab: about %s-%s words of lab guidance in at least %s substantial sections, at least %s "
                 "ordered task steps, %s-%s checkpoints, a worked demonstration unless the plan says why not, "
                 "and a clear statement of what students make."
                 % (prose[0], prose[1], default.get("h2_sections_floor"), default.get("task_steps_floor"),
                    default.get("checkpoints_floor"), default.get("checkpoints_target")))
    return lines


def adjustment_lines(resolved):
    lines = []
    for lab in lab_entries(resolved):
        adjusted = lab.get("adjusted") or {}
        if adjusted:
            parts = []
            if adjusted.get("prose_words"):
                parts.append("about %s-%s words" % tuple(adjusted["prose_words"]))
            if "task_steps_floor" in adjusted:
                parts.append("at least %s task steps" % adjusted["task_steps_floor"])
            if "checkpoints_floor" in adjusted:
                parts.append("at least %s checkpoints" % adjusted["checkpoints_floor"])
            lines.append("- %s runs on adjusted lab targets (%s): %s."
                         % (_plain(lab.get("title")), ", ".join(parts),
                            _plain(lab.get("adjustment_reason")).rstrip(".")))
        if lab.get("demonstration") == "not_planned":
            lines.append("- %s plans no worked demonstration: %s."
                         % (_plain(lab.get("title")), _plain(lab.get("demonstration_reason")).rstrip(".")))
    return lines


def qualification_lines(resolved):
    return [q for q in ((resolved.get(FAMILY_ID) or {}).get("qualifications") or [])]


# =====================================================================================================
# THE BUNDLE — plan-bound lab verification and measurement (before the target boundary)
# =====================================================================================================
def _task_steps(prose, sections, spot):
    start, end = lab_check.section_extent(sections, spot)
    return sum(1 for m in _ORDERED_ITEM_RX.finditer(prose[start:end])
               if len(re.findall(r"[A-Za-z0-9]+", m.group(1))) >= TASK_STEP_MIN_WORDS)


def bundle_lab_problems(bundle, resolved_plan, input_root, forbidden_names=(), approved_urls=()):
    """(problems, advisories, measurements) for the lab half of a lab-bearing bundle."""
    cd = _cd()
    problems, advisories, measurements = [], [], []
    plan_labs = labs_by_unit(resolved_plan)
    # the pages the APPROVED PLAN produces: every internal notes/lab page link must name one of them
    plan_notes = {str(u.get("unit_id")) for u in notes_units(resolved_plan)}
    bundle_labs = [e for e in (bundle.get("labs") or []) if isinstance(e, dict)]
    bundle_downloads = [e for e in (bundle.get("downloads") or []) if isinstance(e, dict)]
    got = sorted(str(e.get("unit_id")) for e in bundle_labs)
    if got != sorted(plan_labs):
        problems.append("the bundle's lab pages cover units %s and the approved plan's labs are %s — one lab page "
                        "per approved lab, no extras and no omissions" % (got, sorted(plan_labs)))
    for entry in bundle_labs:
        lab = plan_labs.get(str(entry.get("unit_id")))
        if lab is None:
            continue
        for key in ("role", "title", "purpose"):
            if _plain(entry.get(key)) != _plain(lab.get(key)):
                problems.append("the bundle's lab page for unit %s declares %s %r and the approved plan states %r"
                                % (entry.get("unit_id"), key, entry.get(key), lab.get(key)))
    planned = {(uid, str(d.get("name"))): d for uid, lab in plan_labs.items()
               for d in (lab.get("downloads") or []) if isinstance(d, dict)}
    supplied = {}
    for entry in bundle_downloads:
        key = (str(entry.get("unit_id")), str(entry.get("dest") or "").replace("\\", "/").rsplit("/", 1)[-1])
        supplied[key] = entry
    for key in sorted(set(planned) - set(supplied)):
        problems.append("the approved plan lists the download %s for unit %s and the bundle supplies none"
                        % (key[1], key[0]))
    for key in sorted(set(supplied) - set(planned)):
        problems.append("the bundle supplies the download %s for unit %s, which the approved plan's inventory "
                        "does not list — a new student file is a plan change and takes a fresh approval"
                        % (key[1], key[0]))
    for key in sorted(set(planned) & set(supplied)):
        for field in ("role", "purpose"):
            if _plain(supplied[key].get(field)) != _plain(planned[key].get(field)):
                problems.append("the bundle's download %s (unit %s) declares %s %r and the approved plan states %r"
                                % (key[1], key[0], field, supplied[key].get(field), planned[key].get(field)))
    if problems:
        return problems, advisories, measurements

    downloads_by_unit = {}
    for entry in bundle_downloads:
        downloads_by_unit.setdefault(str(entry.get("unit_id")), []).append(entry)
    for entry in bundle_labs:
        uid = str(entry.get("unit_id"))
        scope = lab_scope(resolved_plan, uid)
        source = os.path.join(str(input_root), *str(entry.get("source")).replace("\\", "/").split("/"))
        with io.open(source, encoding="utf-8") as fh:
            text = fh.read()
        evidence = entry.get("obligation_evidence") or {}
        located, sections, prose = lab_check.anchor_locations(text, evidence)
        if scope.get("demonstration_expected"):
            spots = [s for s in (located.get("worked_demonstration") or []) if s is not None]
            if not spots:
                problems.append("lab %s: the plan expects a worked demonstration and the page declares no "
                                "located demonstration anchor" % uid)
        elif evidence.get("worked_demonstration"):
            advisories.append({"unit_id": uid, "kind": "lab_demonstration",
                               "detail": "the plan records no planned demonstration, and the page carries one"})
        h2 = sum(1 for i, s in enumerate(sections) if s[0] == 2
                 and bundle_check.section_is_substantive(sections, i, prose))
        if h2 < int(scope.get("h2_sections_floor") or 0):
            problems.append("lab %s shows %d substantial top-level section(s) against the lab floor of %s — a lab "
                            "page is organized, not one undivided block" % (uid, h2, scope.get("h2_sections_floor")))
        task_spots = [s for s in (located.get("task_sequence") or []) if s is not None]
        steps = _task_steps(prose, sections, task_spots[0]) if task_spots else 0
        if steps < int(scope.get("task_steps_floor") or 0):
            problems.append("lab %s: its task sequence carries %d ordered step(s) of at least %d words against the "
                            "floor of %s — a heading alone is not a task sequence"
                            % (uid, steps, TASK_STEP_MIN_WORDS, scope.get("task_steps_floor")))
        checkpoints = len([s for s in (located.get("checkpoints") or []) if s is not None])
        if checkpoints < int(scope.get("checkpoints_floor") or 0):
            problems.append("lab %s: %d located checkpoint(s) against the floor of %s"
                            % (uid, checkpoints, scope.get("checkpoints_floor")))
        elif checkpoints < int(scope.get("checkpoints_target") or 0):
            advisories.append({"unit_id": uid, "kind": "lab_checkpoints",
                               "detail": "%d checkpoint(s) against the ordinary target of %s"
                                         % (checkpoints, scope.get("checkpoints_target"))})
        words = cd.prose_word_count(text)
        lo, hi = (scope.get("prose_words") or [0, 10 ** 9])[:2]
        if words < int(lo):
            problems.append("lab %s is BELOW ITS APPROVED LAB SCOPE: %d words of lab guidance against the floor of "
                            "%s. The bundle is repaired before promotion or refused." % (uid, words, lo))
        elif words > int(hi):
            advisories.append({"unit_id": uid, "kind": "lab_prose_extent",
                               "detail": "%d words exceeds the planned ceiling of %s" % (words, hi)})
        images = len(set(bundle_check.page_image_targets(text)))
        vis_hi = (scope.get("visuals") or [0, 10 ** 9])[1]
        if images > int(vis_hi):
            advisories.append({"unit_id": uid, "kind": "lab_visual_count",
                               "detail": "%d figures exceeds the planned ceiling of %s" % (images, vis_hi)})
        shape_problems, destinations = bundle_check.link_shape_problems(text, label="lab %s" % uid)
        problems.extend(shape_problems)
        problems.extend(lab_check.page_link_problems(text, "labs/%s.qmd" % uid, plan_notes, set(plan_labs),
                                                     "lab %s" % uid))
        for destination in destinations:
            if bundle_check.REMOTE_RX.match(destination) and not cd._matches_approved_source(destination,
                                                                                            approved_urls):
                problems.append("lab %s: the page links the external source %r, which the approved source posture "
                                "does not declare — revise the plan's sources and record a fresh approval"
                                % (uid, destination))
        for what, matched in sep_check.scan_text(text, forbidden_names=forbidden_names):
            problems.append("lab %s: the page carries %s (%r) — machine/governance terminology never reaches a "
                            "student-visible surface" % (uid, what, matched))
        total_bytes = 0
        for d in downloads_by_unit.get(uid) or []:
            path = os.path.join(str(input_root), *str(d.get("source")).replace("\\", "/").split("/"))
            with open(path, "rb") as fh:
                data = fh.read()
            total_bytes += len(data)
            body = data.decode("utf-8", errors="replace")
            for url in lab_check.download_urls(body):
                if not cd._matches_approved_source(url, approved_urls):
                    problems.append("lab %s: the download %s carries the address %r, which the approved source "
                                    "posture does not declare" % (uid, d.get("dest"), url))
            for what, matched in sep_check.scan_text(body, forbidden_names=forbidden_names):
                problems.append("lab %s: the download %s carries %s (%r)" % (uid, d.get("dest"), what, matched))
        measurements.append({"unit_id": uid, "role": str(entry.get("role")), "prose_words": words,
                             "h2_sections": h2, "task_steps": steps, "checkpoints": checkpoints,
                             "demonstration": bool([s for s in (located.get("worked_demonstration") or [])
                                                    if s is not None]),
                             "figures": images, "downloads": len(downloads_by_unit.get(uid) or []),
                             "download_bytes": total_bytes, "scope": scope})
    # the notes pages of a lab-bearing plan: a link to a companion lab (or any notes/lab page) must name a page the
    # approved plan produces, so a dangling one refuses here, before the target boundary and before any attempt
    for page in bundle.get("pages") or []:
        if not isinstance(page, dict):
            continue
        uid = str(page.get("unit_id"))
        source = os.path.join(str(input_root), *str(page.get("source")).replace("\\", "/").split("/"))
        with io.open(source, encoding="utf-8") as fh:
            text = fh.read()
        problems.extend(lab_check.page_link_problems(text, "notes/%s.qmd" % uid, plan_notes, set(plan_labs),
                                                     "unit %s" % uid))
    return problems, advisories, measurements


# =====================================================================================================
# COMPOSED PAGES
# =====================================================================================================
def nav_pages(resolved, pres):
    """The Labs sidebar entries, numbered by unit position when the presentation asks for it."""
    entry = next((e for e in ((pres.get("sidebar") or {}).get("sections") or [])
                  if str(e.get("section")) == "labs"), {})
    rows = []
    for lab in lab_entries(resolved):
        uid = str(lab.get("unit_id"))
        title = _plain(lab.get("title"))
        text = ("%d — %s" % (unit_position(resolved, uid), title)) if entry.get("number_units") else title
        rows.append(("labs/%s.qmd" % uid, text))
    return rows


def notes_unit_pages(resolved):
    return [("notes/%s.qmd" % u.get("unit_id"), str(u.get("title")), unit_position(resolved, u.get("unit_id")))
            for u in notes_units(resolved)]


def start_pages(resolved):
    """The landing page's first link: the first unit's primary page (its notes, or its lab)."""
    first = ((resolved.get("units") or [None])[0]) or {}
    uid = str(first.get("unit_id"))
    if unit_has_notes(first):
        return [("notes/%s.qmd" % uid, str(first.get("title")))]
    lab = labs_by_unit(resolved).get(uid) or {}
    return [("labs/%s.qmd" % uid, _plain(lab.get("title")) or str(first.get("title")))]


def usage_note(resolved):
    if notes_units(resolved):
        return ("Everything you need is on this site, at no cost: unit notes, labs and the files they use, the "
                "syllabus summary, the schedule, and supporting resources. The LMS remains authoritative for "
                "section logistics and graded details.")
    return ("Everything you need is on this site, at no cost: the labs and the files they use, the syllabus "
            "summary, the schedule, and supporting resources. The LMS remains authoritative for section "
            "logistics and graded details.")


def labs_index_page(resolved):
    lines = ["# Labs", "",
             "Each lab below is a hands-on session. Its page says what the lab is for, what to set up, which "
             "files to download, the steps to work through, how to check your progress, and what you will "
             "have made by the end. Labs are ungraded practice; graded work stays in the LMS.", ""]
    for lab in lab_entries(resolved):
        uid = str(lab.get("unit_id"))
        files = ", ".join(str(d.get("name")) for d in (lab.get("downloads") or []) if isinstance(d, dict))
        lines.append("- [%s](%s.qmd) — %s Time: %s. Setup: %s.%s"
                     % (_plain(lab.get("title")), uid, _plain(lab.get("purpose")).rstrip(".") + ".",
                        _plain(lab.get("workload")).rstrip("."), setup_phrase(lab.get("setup")),
                        (" Files: %s." % files) if files else ""))
    return "\n".join(lines) + "\n"


def notes_index_page(resolved):
    lines = ["# Unit notes", "", "The units below are the teaching spine of the course:", ""]
    labs = labs_by_unit(resolved)
    for unit in notes_units(resolved):
        uid = str(unit.get("unit_id"))
        lines.append("- [%s](%s.qmd)%s" % (unit.get("title"), uid,
                                           " — with a companion lab" if uid in labs else ""))
    return "\n".join(lines) + "\n"


def schedule_page(resolved, pres):
    facts = resolved.get("syllabus_facts") or {}
    calendar = facts.get("calendar") or {}
    labs = labs_by_unit(resolved)
    # a presentation with student wording words the term line (or, as a course reference, prints none)
    lead = _cd()._schedule_lead(resolved, pres)
    lines = ["# %s" % ((pres.get("schedule_page") or {}).get("heading") or "Schedule"), "",
             lead if lead is not None else
             "Term %s: %s through %s." % (facts.get("term"), calendar.get("start_date"), calendar.get("end_date")),
             "", "| Unit | Topic focus | Lab |", "|------|-------------|-----|"]
    for unit in resolved.get("units") or []:
        uid = str(unit.get("unit_id"))
        lab = labs.get(uid)
        topics = ", ".join(str(t) for t in unit.get("topics") or [])
        if unit_has_notes(unit):
            head = "[%s](notes/%s.qmd)" % (unit.get("title"), uid)
            lab_cell = "[%s](labs/%s.qmd)" % (_plain(lab.get("title")), uid) if lab else "—"
        else:
            head = "[%s](labs/%s.qmd)" % (unit.get("title"), uid)
            lab_cell = "this unit is a lab"
        lines.append("| %s | %s | %s |" % (head, topics, lab_cell))
    lines += ["", str((pres.get("schedule_page") or {}).get("logistics_note") or "")]
    return "\n".join(lines) + "\n"


# =====================================================================================================
# STAGING, RECONCILIATION, AND THE RENDER BOUNDARY
# =====================================================================================================
def stage_bundle(bundle, input_root, target_p):
    """Copy lab pages and downloads BYTE-PRESERVED, verifying digest and size after the copy."""
    staged_labs, staged_downloads = [], []
    for kind, entries, out in (("lab page", bundle.get("labs") or [], staged_labs),
                               ("download", bundle.get("downloads") or [], staged_downloads)):
        for entry in entries:
            dest_rel = str(entry.get("dest")).replace("\\", "/")
            problems = []
            if bundle_check.unsafe_destination(dest_rel, "%s %s" % (kind, dest_rel), problems):
                _refuse("; ".join(problems))
            source = os.path.join(input_root, *str(entry.get("source")).replace("\\", "/").split("/"))
            dest = target_p.joinpath(*dest_rel.split("/"))
            if dest.exists():
                _refuse("the staged %s destination %s is already occupied — a destination collision is refused, "
                        "never overwritten" % (kind, dest_rel))
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, str(dest))
            digest = file_digest(str(dest))
            if digest != str(entry.get("sha256")) or os.path.getsize(str(dest)) != entry.get("bytes"):
                _refuse("the staged %s %s does not match its verified source by digest and size — staged bytes "
                        "are byte-preserved, never rewritten" % (kind, dest_rel))
            row = {"unit_id": entry.get("unit_id"), "dest": dest_rel, "sha256": digest,
                   "bytes": int(entry.get("bytes")), "role": entry.get("role")}
            if kind == "lab page":
                row["title"] = entry.get("title")
            out.append(row)
    return staged_labs, staged_downloads


def staged_tree_problems(target_p, resolved, staged_notes, staged_labs, staged_downloads):
    """The staged tree against the manifest: exactly the manifest's lab pages (plus the composed overview),
    exactly its downloads, and notes only for the units that have them."""
    problems = []

    def _files(folder):
        root = target_p / folder
        if not root.exists():
            return None
        out = set()
        for dirpath, _dirs, filenames in os.walk(str(root)):
            for name in filenames:
                out.add(os.path.relpath(os.path.join(dirpath, name), str(target_p)).replace("\\", "/"))
        return out

    want_labs = {LABS_INDEX} | {row["dest"] for row in staged_labs}
    found = _files("labs") or set()
    if found != want_labs:
        problems.append("the staged labs/ tree %s is not exactly the manifest's lab pages and the overview %s"
                        % (sorted(found), sorted(want_labs)))
    want_downloads = {row["dest"] for row in staged_downloads}
    found = _files("downloads")
    if (found or set()) != want_downloads:
        problems.append("the staged downloads/ tree %s is not exactly the manifest's downloads %s"
                        % (sorted(found or []), sorted(want_downloads)))
    if found is not None and not want_downloads:
        problems.append("a downloads/ directory was staged for a course with no downloads")
    want_notes = ({"notes/index.qmd"} | {str(p.get("dest")) for p in staged_notes}) if notes_units(resolved) else set()
    found = _files("notes")
    if (found or set()) != want_notes:
        problems.append("the staged notes/ tree %s is not exactly the notes this plan carries %s"
                        % (sorted(found or []), sorted(want_notes)))
    art._assert_no_symlinks(target_p, "staged draft tree")
    return problems


def _glob_rx(pattern):
    out, i = [], 0
    while i < len(pattern):
        c = pattern[i]
        if pattern[i:i + 2] == "**":
            out.append(".*")
            i += 2
            continue
        out.append("[^/]*" if c == "*" else "[^/]" if c == "?" else re.escape(c))
        i += 1
    return re.compile("^" + "".join(out) + "$")


def render_target_problems(config, download_dests):
    """No render-list entry may be able to match a download (conservatively: a pattern without a slash is
    treated as matching at any depth), and downloads reach the site only as copied resources."""
    project = (config or {}).get("project") or {}
    problems = []
    for pattern in [str(p) for p in (project.get("render") or [])]:
        if pattern.startswith("!"):
            continue
        rx = _glob_rx(pattern)
        for dest in download_dests:
            if rx.match(dest) or ("/" not in pattern and rx.match(dest.rsplit("/", 1)[-1])) \
                    or dest.startswith(pattern.rstrip("/") + "/"):
                problems.append("the render allow-list entry %r could treat the download %s as a render target"
                                % (pattern, dest))
    if download_dests and DOWNLOADS_ROUTE not in [str(r) for r in (project.get("resources") or [])]:
        problems.append("the emitted configuration does not carry downloads/ as a copied resource")
    return problems


def _html_route(route):
    """The rendered route a staged .qmd page maps to (Quarto's source-to-output mapping)."""
    route = str(route)
    return route[:-len(".qmd")] + ".html" if route.endswith(".qmd") else route


def page_link_map(source_root, page_routes):
    """{staged page route: [the internal page routes it links]} for the staged notes and lab pages of a lab draft,
    read from the staged source (its bytes were verified by the caller: just staged at production, against the
    receipt's source digest at rerender)."""
    out = {}
    for rel in page_routes:
        with io.open(str(Path(source_root).joinpath(*str(rel).split("/"))), encoding="utf-8") as fh:
            text = fh.read()
        _shape, targets = bundle_check.link_shape_problems(text, label=str(rel))
        out[str(rel)] = sorted({route for route in (lab_check.page_link_route(rel, t) for t in targets) if route})
    return out


def expected_render(staged_labs, staged_downloads, staged_pages=None, source_root=None):
    """What a render of a lab draft must show: every lab page and the overview rendered, every download
    copied byte-identical and nothing rendered from them. With `source_root`, also the route map of every staged
    notes and lab page, so the rendered site is measured against the source-to-output mapping before promotion."""
    out = {"lab_pages": ["labs/index.html"] + ["%s.html" % row["dest"][:-len(".qmd")] for row in staged_labs],
           "downloads": [{"dest": row["dest"], "sha256": row["sha256"], "bytes": row["bytes"]}
                         for row in staged_downloads]}
    if source_root is not None:
        routes = [str(row.get("dest")) for row in (staged_pages or []) if isinstance(row, dict)] \
            + [str(row["dest"]) for row in staged_labs]
        out["page_links"] = page_link_map(source_root, routes)
    return out


class _Anchors(html.parser.HTMLParser):
    """The href of every <a> element of one rendered page."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.hrefs = []

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            href = dict(attrs).get("href")
            if href:
                self.hrefs.append(href)


def _rendered_navigation(stage_output, rendered):
    """(the routes its local <a href> links reach, the local hrefs that reach no file) for one rendered page."""
    parser = _Anchors()
    with io.open(str(stage_output.joinpath(*rendered.split("/"))), encoding="utf-8", errors="replace") as fh:
        parser.feed(fh.read())
    reached, dangling = set(), []
    for href in parser.hrefs:
        parts = urllib.parse.urlsplit(href)
        path = urllib.parse.unquote(parts.path)
        if parts.scheme or parts.netloc or not path:
            continue  # an external address, or a same-page anchor
        route = posixpath.normpath(posixpath.join(posixpath.dirname(rendered), path))
        if path.endswith("/") or (not route.startswith("..") and stage_output.joinpath(*route.split("/")).is_dir()):
            route = posixpath.normpath(posixpath.join(route, "index.html"))
        if route.startswith("..") or not stage_output.joinpath(*route.split("/")).is_file():
            dangling.append(href)
        else:
            reached.add(route)
    return reached, dangling


def rendered_problems(stage_output, expected, forbidden_names=()):
    """Every way a STAGED rendered site disagrees with what the lab draft must render."""
    stage_output = Path(stage_output)
    problems = []
    for rel in expected.get("lab_pages") or []:
        if not stage_output.joinpath(*rel.split("/")).is_file():
            problems.append("the rendered site carries no %s" % rel)
    want = {row["dest"]: row for row in expected.get("downloads") or []}
    root = stage_output / "downloads"
    found = set()
    if root.exists():
        for dirpath, _dirs, filenames in os.walk(str(root)):
            for name in filenames:
                found.add(os.path.relpath(os.path.join(dirpath, name), str(stage_output)).replace("\\", "/"))
    for rel in sorted(found - set(want)):
        problems.append("the rendered site carries %s, which is no manifest download — nothing is rendered from "
                        "a download and nothing unmanifested is published beside one" % rel)
    for rel, row in sorted(want.items()):
        path = stage_output.joinpath(*rel.split("/"))
        if not path.is_file():
            problems.append("the rendered site does not carry the download %s" % rel)
            continue
        if file_digest(str(path)) != row["sha256"]:
            problems.append("the rendered copy of %s is not byte-identical to the staged download" % rel)
            continue
        with io.open(str(path), encoding="utf-8", errors="replace") as fh:
            for what, matched in sep_check.scan_text(fh.read(), forbidden_names=forbidden_names):
                problems.append("%s: the rendered download carries %s (%r)" % (rel, what, matched))
    # the rendered site against the source-to-output route mapping: every staged notes and lab page rendered to its
    # .html, every page it links rendered to the .html that link maps to (and reached by a rendered link), and no
    # navigation link on the rendered page pointing at a file the staged site does not carry
    for page, targets in sorted((expected.get("page_links") or {}).items()):
        rendered = _html_route(page)
        if not stage_output.joinpath(*rendered.split("/")).is_file():
            problems.append("the staged page %s has no rendered %s in the staged site" % (page, rendered))
            continue
        reached, dangling = _rendered_navigation(stage_output, rendered)
        for target in targets:
            out_target = _html_route(target)
            if not stage_output.joinpath(*out_target.split("/")).is_file():
                problems.append("%s links %s, and the staged site carries no %s: the preview would carry a dead link"
                                % (page, target, out_target))
            elif out_target not in reached:
                problems.append("the rendered %s carries no link to %s although its source links %s: the rendered "
                                "routes disagree with the source-to-output mapping" % (rendered, out_target, target))
        for href in dangling:
            problems.append("the rendered %s links %r, which reaches no file of the staged site" % (rendered, href))
    return problems


# =====================================================================================================
# PRIVATE RECORDS
# =====================================================================================================
def lab_record(row, advisories, provenance_label):
    scope = row["scope"]
    within = (row["prose_words"] >= int((scope.get("prose_words") or [0])[0])
              and row["h2_sections"] >= int(scope.get("h2_sections_floor") or 0)
              and row["task_steps"] >= int(scope.get("task_steps_floor") or 0)
              and row["checkpoints"] >= int(scope.get("checkpoints_floor") or 0)
              and (row["demonstration"] or not scope.get("demonstration_expected")))
    return {"schema_type": LAB_RECORD_SCHEMA, "unit_id": row["unit_id"], "role": row["role"],
            "measurements": {k: row[k] for k in ("prose_words", "h2_sections", "task_steps", "checkpoints",
                                                 "figures", "downloads", "download_bytes")},
            "demonstration_present": bool(row["demonstration"]),
            "approved_scope": scope, "within_approved_scope": bool(within),
            "advisory_notes": [a for a in advisories if a.get("unit_id") == row["unit_id"]],
            "prose_provenance": provenance_label,
            "human_review": "reserved; mechanical lab completeness is not a judgment of teaching quality"}


def receipt_block(resolved, staged_labs, staged_downloads, measurements):
    block = resolved.get(FAMILY_ID) or {}
    baseline = block.get("baseline") or {}
    return {"family": FAMILY_ID,
            "authority": dict(block.get("authority") or {}),
            "capability": dict(block.get("capability") or {}),
            "baseline": {"profile": baseline.get("profile"), "version": baseline.get("version"),
                         "record_sha256": baseline.get("record_sha256")},
            "staged_labs": staged_labs, "staged_downloads": staged_downloads,
            "measurements": measurements,
            "execution": "downloads are copied as site resources; the render runs --no-execute and no student "
                         "code was executed"}


def report_lines(lab_measurements, staged_downloads):
    lines = ["- Lab scope: every lab verified within its approved lab targets before promotion:"]
    for row in lab_measurements:
        scope = row["scope"]
        lines.append("  - %s (%s lab): %d words, %d section(s), %d task step(s), %d checkpoint(s), demonstration "
                     "%s, %d download(s) against %s-%s words / floors %s sections, %s steps, %s checkpoints."
                     % (row["unit_id"], row["role"], row["prose_words"], row["h2_sections"], row["task_steps"],
                        row["checkpoints"], "present" if row["demonstration"] else "not planned",
                        row["downloads"], scope["prose_words"][0], scope["prose_words"][1],
                        scope.get("h2_sections_floor"), scope.get("task_steps_floor"),
                        scope.get("checkpoints_floor")))
    lines.append("- Student downloads: %d file(s) staged byte-preserved as site resources; none was executed."
                 % len(staged_downloads))
    return lines


def rerender_problems(receipt, base, plan=None):
    """At rerender, everything a produced lab draft rests on must still stand exactly as it was bound: the lab
    authority and the proposal (path and digest), and the lab baseline and site presentation the receipt pins.
    Those two are re-resolved with the kernel's own typed resolution and compared with the receipt's digest and,
    where the approved plan binds one, its record path (`plan`: the live resolved plan the caller has already
    verified against the live approval's plan digest). A withdrawn, edited, or substituted record refuses before
    the rerender attempt begins; restoring its exact bytes restores the rerender. A receipt without the lab block
    (every notes-only draft) returns no finding, so notes-only rerender policy is unchanged."""
    block = (receipt or {}).get("instructional_labs")
    if not block:
        return []
    problems = []
    for what, binding in (("authority", block.get("authority") or {}), ("capability", block.get("capability") or {})):
        rel = str(binding.get("record") or "")
        allowed = set(AUTHORITY_PATHS.values()) if what == "authority" else {PROPOSAL_PATH}
        if rel not in allowed:
            problems.append("the receipt's lab %s binding %r is not a governed record" % (what, rel))
            continue
        path = os.path.join(base, *rel.split("/"))
        if not os.path.isfile(path):
            problems.append("the lab %s record %s this draft was produced under no longer stands" % (what, rel))
        elif file_digest(path) != str(binding.get("sha256") or ""):
            problems.append("the lab %s record %s changed since this draft was produced" % (what, rel))
    cd = _cd()
    index = cd._profile_index(base)
    plan = plan if isinstance(plan, dict) else {}
    plan_block = plan.get(FAMILY_ID) if isinstance(plan.get(FAMILY_ID), dict) else {}
    for what, slot, pin, bound_path in (
            ("lab baseline", "lab_baseline", block.get("baseline") or {},
             (plan_block.get("baseline") or {}).get("record_path")),
            ("site presentation", "site_presentation", (receipt or {}).get("site_presentation") or {},
             (plan.get("site_presentation") or {}).get("record_path"))):
        name = "%s@%s" % (pin.get("profile"), pin.get("version"))
        try:
            path, _record, digest = cd._resolve_pin(index, pin.get("profile"), pin.get("version"), slot)
        except art.AuthoringRuntimeError as exc:
            problems.append("the %s %s this lab draft was produced under no longer resolves: %s" % (what, name, exc))
            continue
        rel = os.path.relpath(path, base).replace("\\", "/")
        bound = str(pin.get("record_sha256") or "")
        if digest != bound:
            problems.append("LAB PROFILE DRIFT: the %s %s now hashes to %s… (%s) and this draft's receipt binds %s… — "
                            "the record the draft was produced under was edited or replaced; restore its exact bytes, "
                            "or revise the plan and record a fresh approval" % (what, name, digest[:12], rel, bound[:12]))
        if bound_path and rel != str(bound_path).replace("\\", "/"):
            problems.append("the %s %s now resolves from %s and the approved plan bound %s — a relocated or "
                            "substituted record is drift" % (what, name, rel, bound_path))
    return problems
