#!/usr/bin/env python3
"""curriculum-agent-v3 — resolve the OBSERVED-EVIDENCE EXPECTATIONS from a control-profile composition.

    control_profile:base_invariant
        -> control_profile:authoring_weekly_course_page                 (the established default)
            -> control_profile:authoring_weekly_course_page_stats_visual_intensive   (family adaptation)
            -> control_profile:authoring_weekly_course_page_reading_guide_unit_note          (family adaptation)

WHY THIS MODULE EXISTS. The point of putting course-construction choices in control profiles is that a reader
can SEE which choice a course made and where it came from. That only holds if something actually reads them:
a setting nobody resolves is no more visible than the checker constant it replaced. This module is that
reader. It composes a profile chain, merges the `settings` blocks, and — this is the part that matters —
records for every resolved key WHICH PROFILE supplied it, so a run's evidence can name the provenance of
every number it was measured against.

WHAT IT REFUSES TO DO.

* It never invents a default. A key absent from the whole chain resolves to `None`, and a consumer must
  report the corresponding property `not_evaluated` rather than substituting a value. A silent fallback
  constant would put the expectation back inside the code, which is the failure this whole layer removes.
* It never lets a child WEAKEN a `structural` posture. A child may add a setting, tighten one, or relax an
  `advisory` one (which changes what is reported, not what is enforced); relaxing a structural posture to
  advisory, or removing a structural expectation, is refused. `contract:control_profile` states the same rule
  for controls; this extends it to the settings layer, because a setting that can quietly become advisory is
  an escape hatch.
* It grants no authority and reads no control. Settings are swappable authoring expectations
  (`profile_settings_do_not_override_controls`); nothing here inspects, resolves, or re-weighs a control.

TWO LAYERS OF SETTING, AND WHY THE SECOND ONE EXISTS (added 2026-07-30).

Not every setting is a course-style choice. Four of them — the numeric tolerance a claim is matched within,
the shortest anchor a record may cite, how many distinct lines one anchor may blanket, and what happens to a
stale digest — are EVIDENCE-INTEGRITY thresholds. They decide whether a piece of evidence counts, not what a
course looks like, and a course that could set them could decide its own evidence bar. They therefore live in
an INVARIANT LAYER: a settings group carrying `invariant_layer: true`, which NO descendant profile may name
at all.

The `structural` posture alone was not sufficient to hold them, and the reason is worth stating because it
was a live hole rather than a theoretical one. `_relaxes()` recognises weakening as "a flag turned off, or a
number lowered". That is correct for a FLOOR (`minimum_counted_visuals`) and exactly backwards for a
CEILING: raising `blanket_anchor_distinct_line_limit` from 3 to 50, or `numeric_tolerance_relative_max` from
0.25 to 0.9, weakens the guard while reading to the direction test as a tightening. Rather than teach the
resolver which numbers are floors and which are ceilings — a per-key table that would rot the moment a key
was added — the invariant layer removes the question: a locked group may not be re-declared in either
direction, by any child, for any reason. Changing one of these values means editing the base profile, where
the change is visible to everyone who inherits it.

The layer is also what makes "can this composition govern an ordinary weekly page?" answerable. A
composition that resolves ONLY `control_profile:base_invariant` now supplies a full evidence-integrity floor
and NO page-construction expectation whatsoever, and `page_construction_capability()` reports exactly that,
with the blocking decision it implies, rather than leaving a caller to infer it from an anatomy lookup that
happened to fail.
"""
from __future__ import annotations

import collections
import copy
import glob
import hashlib
import io
import os
import threading

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# The two governed setting postures. Deliberately only two: see the base profile's own note on why there is
# no third value that could promote a pedagogical judgment into an automated acceptance.
POSTURES = ("structural", "advisory")
POSTURE_RANK = {"advisory": 1, "structural": 2}


class ExpectationError(Exception):
    """Fail-closed composition violation (missing profile, cycle, or an attempted structural weakening)."""


# A CONTENT-KEYED PARSE CACHE (CURR-HARNESS-V1-VERIFY-SPEED-001, B1). Every composition re-reads the whole
# control_profiles/ and template_profiles/ trees (index_control_profiles, anatomy_profile_path), and parsing them
# with PyYAML's pure-Python loader was most of the time a preparation took. The file is still read from disk on
# every call and keyed by the SHA-256 of its bytes, so an edited file is parsed afresh and nothing depends on a
# path, a modification time or call order. A hit returns a DEEP COPY of the cached document, and the cache keeps
# its own copy of a fresh parse, so a caller mutating what it got can never change what another call gets. The
# parse itself is unchanged: the same bytes, decoded as UTF-8 through a text stream that carries the file's name,
# so a malformed file raises exactly the error it raised before (with its path and line), and a failed parse is
# never cached. Bounded: at most _LOAD_CACHE_MAX_ENTRIES documents, least recently used dropped first, and a file
# over _LOAD_CACHE_MAX_BYTES is parsed every time and never held.
_LOAD_CACHE_MAX_ENTRIES = 512
_LOAD_CACHE_MAX_BYTES = 4 * 1024 * 1024
_LOAD_CACHE = collections.OrderedDict()   # sha256 digest of the file's bytes -> the cache's own parsed copy
_LOAD_CACHE_LOCK = threading.Lock()


def _load(path):
    with open(path, "rb") as fh:
        raw = fh.read()
    key = hashlib.sha256(raw).digest()
    with _LOAD_CACHE_LOCK:
        hit = _LOAD_CACHE.get(key)
        if hit is not None:
            _LOAD_CACHE.move_to_end(key)
    if hit is not None:
        return copy.deepcopy(hit)
    stream = io.BytesIO(raw)
    stream.name = path
    data = yaml.safe_load(io.TextIOWrapper(stream, encoding="utf-8")) or {}
    if len(raw) <= _LOAD_CACHE_MAX_BYTES:
        held = copy.deepcopy(data)
        with _LOAD_CACHE_LOCK:
            _LOAD_CACHE[key] = held
            _LOAD_CACHE.move_to_end(key)
            while len(_LOAD_CACHE) > _LOAD_CACHE_MAX_ENTRIES:
                _LOAD_CACHE.popitem(last=False)
    return data


def index_control_profiles(root=None):
    """{profile_id: (path, record)} over every canonical control profile on disk."""
    base = root or ROOT
    out = {}
    for path in sorted(glob.glob(os.path.join(base, "control_profiles", "**", "*.yml"), recursive=True)):
        rec = _load(path)
        pid = rec.get("id")
        if pid:
            out[str(pid)] = (os.path.relpath(path, base).replace(os.sep, "/"), rec)
    return out


def profile_chain(profile_id, root=None):
    """Base-first list of {id, path, record} for `profile_id` and its transitive parents.

    Fails closed on an unknown parent and on a cycle. A chain that silently dropped an unresolvable parent
    would resolve a child's settings while losing the floor it was supposed to inherit.
    """
    index = index_control_profiles(root)
    chain, seen = [], set()

    def walk(pid, stack):
        if pid in stack:
            raise ExpectationError("control-profile inheritance cycle: %s" % " -> ".join(list(stack) + [pid]))
        if pid in seen:
            return
        if pid not in index:
            raise ExpectationError("control profile %r is not a canonical record under control_profiles/" % pid)
        path, rec = index[pid]
        for parent in (rec.get("inherits") or []):
            walk(str(parent), stack | {pid})
        seen.add(pid)
        chain.append({"id": pid, "path": path, "record": rec})

    walk(str(profile_id), frozenset())
    return chain


# Keys inside a setting GROUP that are documentation rather than expectation values. They are carried into
# the provenance record but never treated as a value a check compares against.
_NARRATIVE_KEYS = ("evidence", "note", "posture_reasoning", "posture_scope", "posture_note",
                   "non_binding_reason", "scope_reasoning", "minimum_agreement_reasoning",
                   "declared_vs_observed_reasoning", "rendered_output_reasoning", "not_carried_reasoning",
                   "v2_value_disposition", "measure", "scope", "honest_note", "carried_note",
                   "still_not_carried_reasoning", "carried_2026_07_30", "still_not_carried",
                   "not_carried_yet", "honest_counting", "invariant_layer_reasoning",
                   "vocabulary_reasoning", "renamed_from", "rename_reasoning", "corpus_evidence",
                   "family_binding_reasoning", "product_failure_prevented", "stale_digest_reasoning",
                   "relocation_reasoning", "claim_integrity_thresholds_relocated",
                   "artifact_family_reasoning", "order_reasoning", "selection_reasoning",
                   "not_a_quality_claim", "v2_disposition")

# Group-level control keys. Like `posture`, these describe the GROUP rather than supplying an expectation
# value, so they are never merged into `values` and never compared against an artifact.
_GROUP_CONTROL_KEYS = ("posture", "invariant_layer")


def resolve_settings(profile_id, root=None):
    """Merge the chain's `settings` blocks base-first and record each key's provenance.

    Returns {group: {"values": {...}, "posture": str|None, "invariant_layer": bool,
                     "sources": {key: profile_id}, "narrative": {key: str}, "set_by": [profile_id, ...]}}.

    Merging is per-GROUP and per-KEY, not whole-group replacement: a family child that sets only
    `minimum_counted_visuals` inside `visual_frequency` must not silently discard a sibling key the parent set
    in the same group. Whole-group replacement is exactly how an inherited expectation would vanish without
    anybody editing it away.

    A group whose FIRST declarer marks it `invariant_layer: true` is LOCKED: any later profile in the chain
    that names that group at all is refused, in either direction. See the module docstring for why the
    direction-sensitive `_relaxes` guard is not sufficient for a ceiling-shaped threshold.
    """
    chain = profile_chain(profile_id, root)
    resolved = {}
    for link in chain:
        pid = link["id"]
        settings = link["record"].get("settings") or {}
        if not isinstance(settings, dict):
            raise ExpectationError("%s: settings must be a mapping" % pid)
        for group, block in settings.items():
            if not isinstance(block, dict):
                raise ExpectationError("%s: settings.%s must be a mapping" % (pid, group))
            slot = resolved.setdefault(group, {"values": {}, "posture": None, "invariant_layer": False,
                                               "sources": {}, "narrative": {}, "set_by": []})
            if slot["set_by"] and slot["invariant_layer"]:
                raise ExpectationError(
                    "%s names settings.%s, which %s declared an INVARIANT EVIDENCE-POLICY LAYER. A layered "
                    "group may not be re-declared by any descendant in any direction: these are "
                    "evidence-integrity thresholds, not course-style choices, and several of them are "
                    "CEILINGS whose weakening reads as a tightening to a direction test. Changing one means "
                    "editing %s, where the change is visible to everyone who inherits it."
                    % (pid, group, slot["set_by"][0], slot["set_by"][0]))
            declared_layer = block.get("invariant_layer")
            if declared_layer is not None:
                if not isinstance(declared_layer, bool):
                    raise ExpectationError("%s: settings.%s.invariant_layer must be a boolean, got %r"
                                           % (pid, group, declared_layer))
                slot["invariant_layer"] = declared_layer
            new_posture = block.get("posture")
            if new_posture is not None:
                if new_posture not in POSTURES:
                    raise ExpectationError("%s: settings.%s.posture %r is not one of %s"
                                           % (pid, group, new_posture, list(POSTURES)))
                if slot["posture"] is not None and \
                        POSTURE_RANK[new_posture] < POSTURE_RANK[slot["posture"]]:
                    raise ExpectationError(
                        "%s weakens settings.%s.posture from %r to %r — a child may add or tighten an "
                        "expectation, never relax a structural one to advisory"
                        % (pid, group, slot["posture"], new_posture))
                slot["posture"] = new_posture
            effective_posture = slot["posture"] or new_posture
            for key, value in block.items():
                if key in _GROUP_CONTROL_KEYS:
                    continue
                if key in _NARRATIVE_KEYS:
                    slot["narrative"][key] = value
                    continue
                # A STRUCTURAL group's VALUES may be tightened, never relaxed. Guarding only the group posture
                # left the obvious back door open: a child could keep `posture: structural` and simply set
                # `required_on_page: false`, or lower a structural minimum, and relax the invariant without
                # touching anything the posture guard inspects. Selecting a different anatomy PROFILE is not a
                # relaxation — it is how a family declares its own shape — so profile-id values are exempt and
                # named explicitly rather than inferred.
                if effective_posture == "structural" and key in slot["values"] and key not in _SELECTOR_KEYS:
                    old = slot["values"][key]
                    if _relaxes(old, value):
                        raise ExpectationError(
                            "%s relaxes STRUCTURAL settings.%s.%s from %r to %r — a child may tighten a "
                            "structural expectation, never loosen one. Weakening it requires changing the "
                            "parent profile, where the change is visible to everyone who inherits it."
                            % (pid, group, key, old, value))
                slot["values"][key] = value
                slot["sources"][key] = pid
            slot["set_by"].append(pid)
    return resolved


# Values inside a structural group that SELECT rather than constrain. Re-selecting one is a family choice, not
# a relaxation: the derivation child selects its own anatomy profile precisely so it is not measured against
# another family's shape.
_SELECTOR_KEYS = ("anatomy_profile", "measure", "claim_detection", "claim_integrity_guards",
                  "delivery_mode")


def _relaxes(old, new):
    """True when `new` is a strictly weaker expectation than `old`.

    Deliberately narrow and total: it recognises the two ways a value can weaken (a required flag turned off, a
    numeric floor lowered) and treats every other change as NOT a relaxation rather than guessing. A guard that
    tried to interpret arbitrary values would either block legitimate edits or quietly miss real ones.
    """
    if isinstance(old, bool) or isinstance(new, bool):
        return bool(old) and not bool(new)
    if isinstance(old, (int, float)) and isinstance(new, (int, float)):
        return float(new) < float(old)
    return False


def value(resolved, group, key, default=None):
    """One resolved expectation value, or `default` when the whole chain is silent about it."""
    return ((resolved.get(group) or {}).get("values") or {}).get(key, default)


def posture(resolved, group):
    """The resolved posture for a group, or None when no profile in the chain declared one."""
    return (resolved.get(group) or {}).get("posture")


def source_of(resolved, group, key):
    """Which profile in the chain supplied this value — the provenance a run records."""
    return ((resolved.get(group) or {}).get("sources") or {}).get(key)


def selects_control(profile_id, control_ref, root=None):
    """Does this composition's chain pin `control_ref` in any profile's `selected_controls`?

    THE BINDING FOR A SELECTION-BOUND CONTROL. Since the owner ratified `family_binding_by_discipline_name`
    (option B, 2026-07-30), control:statistics_visual_argument_standard applies because a run's composition
    SELECTED it — not because the course's name matched a stem list. This is the one place that question is
    answered, so a caller recording an honest `not_applicable` never re-derives it and drifts.

    Matching ignores a version pin (`@0.1.0`), because a composition selects a control at a version and the
    question here is whether it selected the control at all. It reads only `selected_controls`; it does not
    resolve, re-weigh, or grant anything.
    """
    want = str(control_ref).split("@", 1)[0]
    for link in profile_chain(profile_id, root):
        for entry in (link["record"].get("selected_controls") or []):
            if not isinstance(entry, dict):
                continue
            if str(entry.get("ref") or "").split("@", 1)[0] == want:
                return True
    return False


def is_invariant_layer(resolved, group):
    """True when this group is a locked evidence-policy layer no descendant may re-declare."""
    return bool((resolved.get(group) or {}).get("invariant_layer"))


def invariant_layer_groups(resolved):
    """The locked evidence-policy groups, sorted. Reported so a receipt can name what could not be tuned."""
    return sorted(g for g, slot in (resolved or {}).items() if slot.get("invariant_layer"))


def page_construction_groups(resolved):
    """The groups that describe how a PAGE IS BUILT, as opposed to how evidence is judged.

    Derived, never listed. A group is a page-construction expectation exactly when it is not an invariant
    evidence-policy layer, so adding a construction group to a profile needs no edit here — which is the whole
    point of moving these expectations out of code in the first place.
    """
    return sorted(g for g, slot in (resolved or {}).items() if not slot.get("invariant_layer"))


# The one page-construction expectation an ordinary weekly artifact operation cannot proceed without. It is
# named as data rather than assumed inside a caller, so the blocking decision below can say WHICH selection is
# missing instead of reporting that "something" failed to resolve.
_REQUIRED_PAGE_CONSTRUCTION_SELECTION = ("page_anatomy", "anatomy_profile")


def page_construction_capability(profile_id, resolved, root=None):
    """Can this composition supply EVALUABLE page-construction expectations for an ordinary weekly page?

    THE HOLE THIS CLOSES. `control_profile:base_invariant` is a complete, correct composition: it resolves,
    it pins every invariant control, and — since the evidence-policy layer landed — it supplies a full
    claim-integrity floor. What it does not supply is a single expectation about how a weekly page is BUILT.
    An artifact-producing weekly operation resolving only that floor therefore wrote a page, observed it, and
    reported every observed property `not_started` with an honest reason, which is truthful and yet reads to
    a scanning human like a run with nothing to say. The absence of a page-construction profile is a
    SELECTION that was never made, and a selection nobody made is a decision, not a silence.

    This function does not answer it. It reports that the answer is missing, names what is missing, and hands
    back the blocking decision a caller must surface. Installing a default here would be exactly the
    self-escalation OPERATING_RULES.md section 5 forbids: which page-construction profile a course is held to
    is a pedagogical selection, and pedagogical selection is human-reserved.
    """
    construction = page_construction_groups(resolved)
    layers = invariant_layer_groups(resolved)
    group, key = _REQUIRED_PAGE_CONSTRUCTION_SELECTION
    selected = value(resolved, group, key)
    anatomy_ref = anatomy_error = None
    if selected:
        try:
            _path, rec = anatomy_profile_path(resolved, root=root)
            anatomy_ref = rec.get("id")
        except ExpectationError as exc:
            anatomy_error = str(exc)
    missing = []
    if not construction:
        missing.append("the composition declares no page-construction settings group at all; every group it "
                       "resolves is an invariant evidence-policy layer (%s)" % (", ".join(layers) or "none"))
    if not selected:
        missing.append("no profile in the chain sets settings.%s.%s, so no course-family page anatomy was "
                       "selected and the artifact can be measured against no shape" % (group, key))
    elif anatomy_error:
        missing.append("settings.%s.%s names %r, which resolves to no canonical template_profiles/ record: %s"
                       % (group, key, selected, anatomy_error))
    evaluable = not missing
    record = {
        "schema_type": "page_construction_capability",
        "selected_control_profile": str(profile_id),
        "evaluable_for_ordinary_weekly_production": evaluable,
        "page_construction_groups": construction,
        "invariant_evidence_policy_groups": layers,
        "selected_anatomy_profile": anatomy_ref,
        "missing": missing,
    }
    if not evaluable:
        record["blocking_decision"] = {
            "decision_id": "weekly_page_construction_profile_selection",
            "severity": "blocker",
            "status": "open",
            "decision_authority": "human_reserved",
            "decision": (
                "Select a page-construction control profile for ordinary weekly production, or record that "
                "this operation is deliberately not producing a weekly course page."),
            "why_it_blocks": (
                "The resolved composition %s supplies no evaluable page-construction expectation, so the "
                "observed-evidence checks can report nothing but `not_started`. Producing a weekly artifact "
                "under it means writing a page that NOTHING is measured against, while the receipt still "
                "shows two checks with honest-looking reasons. That is a silent absence of standard, and it "
                "is the failure the observed-evidence layer exists to prevent."
                % str(profile_id)),
            "what_is_missing": missing,
            "why_no_default_is_installed": (
                "Which construction a course is held to is a pedagogical selection. OPERATING_RULES.md "
                "section 5 forbids the harness assuming an authorization or a human-reserved choice it was "
                "not given, and docs/authority-model.md forbids lowering a human-reserved decision to "
                "automated. A default installed here would make every future course inherit a standard "
                "nobody chose, invisibly."),
            # RECOMMENDATION WITHOUT DEFAULTING, added 2026-07-30 on the owner's ratified decision
            # `house_default_for_a_new_weekly_page` = C (no default), qualified: "recommend
            # assembled_weekly_note but require explicit confirmation". Refusing to default is not a reason
            # to refuse to advise — the two were conflated, and a blocking decision that offers a bare menu
            # makes the reader do work the evidence has already done.
            "recommended_selection": _RECOMMENDED_PAGE_CONSTRUCTION_PROFILE,
            "recommendation_basis": (
                "Six of the ten published courses carry the assembled weekly note, and its spine is the one "
                "construction the observed-evidence layer can fully measure "
                "(migration/live-course-profile-calibration.2026-07-30.yml)."),
            "recommendation_is_not_a_default": (
                "THIS RECOMMENDATION DOES NOT RESOLVE THE DECISION AND DOES NOT LET THE RUN PROCEED. The "
                "owner ratified `house_default_for_a_new_weekly_page` as option C — no default — with the "
                "qualification that the recommendation be shown and explicit confirmation still required. A "
                "run reaching this decision stays blocked until a human records a selection, and recording "
                "the recommended one is as much a decision as recording any other."),
            "candidate_selections": _candidate_page_construction_profiles(root),
        }
    return record


# The composition a human is ADVISED to select when none has been recorded. It is advice attached to a
# blocking decision, never a fallback the resolver applies: nothing reads this to proceed.
_RECOMMENDED_PAGE_CONSTRUCTION_PROFILE = "control_profile:authoring_weekly_course_page"


def _candidate_page_construction_profiles(root=None):
    """Every canonical control profile that DOES supply the required page-construction selection.

    Offered so the blocking decision hands a human a real menu rather than an error. Enumerated from disk, so
    a profile added later appears without this function being edited.
    """
    out = []
    for pid in sorted(index_control_profiles(root)):
        try:
            res = resolve_settings(pid, root=root)
        except ExpectationError:
            continue
        group, key = _REQUIRED_PAGE_CONSTRUCTION_SELECTION
        if value(res, group, key):
            out.append(pid)
    return out


def provenance_record(profile_id, resolved, root=None):
    """A compact, receipt-ready record of the composition and every expectation it produced.

    This is what makes the customization VISIBLE in a run's evidence: not "the page was measured", but
    "the page was measured against minimum_prose_words=2500, which came from
    control_profile:authoring_weekly_course_page_stats_visual_intensive".
    """
    chain = profile_chain(profile_id, root)
    # A composition may legitimately supply NO PAGE-CONSTRUCTION expectations — selecting only the invariant
    # floor is a real and visible choice, and the consuming checks then report every observed property
    # `not_started` with that as the reason. The record therefore DECLARES the empty case rather than leaving a
    # reader to infer it from an empty list, which would be indistinguishable from a record that failed to
    # resolve anything.
    #
    # `supplies_observed_expectations` deliberately counts PAGE-CONSTRUCTION groups only. Since the invariant
    # evidence-policy layer moved onto the base profile, `bool(resolved)` is true even for a composition that
    # says nothing whatsoever about how a page is built — so the old test would have started answering a
    # different question under the same name, which is the quietest way for a record to become wrong.
    construction = page_construction_groups(resolved)
    layers = invariant_layer_groups(resolved)
    supplies = bool(construction)
    return {
        "schema_type": "observed_expectation_resolution",
        "selected_control_profile": str(profile_id),
        "profile_chain": [link["id"] for link in chain],
        "profile_paths": [link["path"] for link in chain],
        "supplies_observed_expectations": supplies,
        "page_construction_groups": construction,
        "invariant_evidence_policy_groups": layers,
        "no_expectations_reason": None if supplies else (
            "the resolved composition declares no PAGE-CONSTRUCTION settings group in any profile of its "
            "chain (it resolves only the invariant evidence-policy layer%s), so it supplies no expectation "
            "about how a weekly page is built. Every observed property is therefore reported `not_started` "
            "with that reason; nothing is defaulted and nothing passes by omission."
            % ((": " + ", ".join(layers)) if layers else "")),
        "expectations": [
            {"group": group,
             "posture": slot["posture"],
             "invariant_layer": bool(slot.get("invariant_layer")),
             "values": dict(sorted(slot["values"].items())),
             "value_sources": dict(sorted(slot["sources"].items())),
             "declared_by": slot["set_by"]}
            for group, slot in sorted(resolved.items())
        ],
    }


def anatomy_profile_path(resolved, root=None):
    """Resolve the selected anatomy profile id to its canonical template_profiles/ path.

    Fails closed rather than falling back to a generic profile: certifying a page against an anatomy nobody
    selected is the failure `check:public_page_structure` already refuses (it fails closed on a missing or
    empty profile), and this path must refuse it the same way.
    """
    base = root or ROOT
    pid = value(resolved, "page_anatomy", "anatomy_profile")
    if not pid:
        raise ExpectationError(
            "the resolved control-profile composition selects no page_anatomy.anatomy_profile — a page may "
            "not be measured against an anatomy nobody chose")
    for path in sorted(glob.glob(os.path.join(base, "template_profiles", "**", "*.yml"), recursive=True)):
        rec = _load(path)
        if rec.get("id") == pid:
            return os.path.relpath(path, base).replace(os.sep, "/"), rec
    raise ExpectationError("selected anatomy profile %r resolves to no canonical template_profiles/ record" % pid)


def self_test():
    """Prove the composition resolves, records provenance, and cannot be weakened."""
    errs = []
    try:
        chain = [link["id"] for link in profile_chain(
            "control_profile:authoring_weekly_course_page_stats_visual_intensive")]
    except ExpectationError as e:
        return ["the stats family chain does not resolve: %s" % e]
    if chain[0] != "control_profile:base_invariant":
        errs.append("the chain must be BASE-FIRST so a child's value overrides its parent's, got %s" % chain)
    if "control_profile:authoring_weekly_course_page" not in chain:
        errs.append("the stats child must inherit the weekly-page default, got %s" % chain)

    stats = resolve_settings("control_profile:authoring_weekly_course_page_stats_visual_intensive")
    base = resolve_settings("control_profile:authoring_weekly_course_page")

    # the child TIGHTENS extent, and the provenance says so
    if value(stats, "instructional_extent", "minimum_prose_words") != 2500:
        errs.append("the stats child should tighten minimum_prose_words to 2500, got %r"
                    % value(stats, "instructional_extent", "minimum_prose_words"))
    if source_of(stats, "instructional_extent", "minimum_prose_words") != \
            "control_profile:authoring_weekly_course_page_stats_visual_intensive":
        errs.append("a tightened value must be attributed to the child that set it, got %r"
                    % source_of(stats, "instructional_extent", "minimum_prose_words"))
    if value(base, "instructional_extent", "minimum_prose_words") != 2400:
        errs.append("the base default should remain 2400, got %r"
                    % value(base, "instructional_extent", "minimum_prose_words"))

    # GROUP SPLIT: a family child sets advisory COUNTS in `visual_frequency` and must inherit the parent's
    # STRUCTURAL `visual_evidence` group untouched. This is the property that made the split necessary.
    if value(stats, "visual_frequency", "minimum_counted_visuals") != 3:
        errs.append("the stats child should set a visual floor of 3, got %r"
                    % value(stats, "visual_frequency", "minimum_counted_visuals"))
    if posture(stats, "visual_frequency") != "advisory":
        errs.append("visual_frequency must stay advisory, got %r" % posture(stats, "visual_frequency"))
    if posture(stats, "visual_evidence") != "structural":
        errs.append("visual_evidence must stay STRUCTURAL through a family child, got %r"
                    % posture(stats, "visual_evidence"))
    for key in ("declared_visual_must_be_observed_in_artifact", "local_output_asset_must_resolve",
                "source_without_output_reported"):
        if value(stats, "visual_evidence", key) is not True:
            errs.append("a family child must not discard the parent's inherited structural key %r — got %r"
                        % (key, value(stats, "visual_evidence", key)))
        if source_of(stats, "visual_evidence", key) != "control_profile:authoring_weekly_course_page":
            errs.append("inherited key %r must stay attributed to the parent that set it, got %r"
                        % (key, source_of(stats, "visual_evidence", key)))
    # presence stays structural while cadence is advisory, in BOTH family children
    for pid, label in ((stats, "stats"), (resolve_settings(
            "control_profile:authoring_weekly_course_page_reading_guide_unit_note"), "derivation")):
        if posture(pid, "worked_examples") != "structural":
            errs.append("%s: worked_examples presence must stay structural, got %r"
                        % (label, posture(pid, "worked_examples")))
        if posture(pid, "worked_example_cadence") != "advisory":
            errs.append("%s: worked_example_cadence must be advisory, got %r"
                        % (label, posture(pid, "worked_example_cadence")))

    # the derivation child RELAXES an advisory extent (permitted) and reselects its own anatomy profile
    deriv = resolve_settings("control_profile:authoring_weekly_course_page_reading_guide_unit_note")
    if value(deriv, "instructional_extent", "minimum_prose_words") != 1900:
        errs.append("the derivation child should relax advisory extent to 1900, got %r"
                    % value(deriv, "instructional_extent", "minimum_prose_words"))
    if value(deriv, "page_anatomy", "anatomy_profile") == value(base, "page_anatomy", "anatomy_profile"):
        errs.append("the derivation child must select its own anatomy profile, not the default")

    # the anatomy profile resolves to a real record for every composition
    for pid in ("control_profile:authoring_weekly_course_page",
                "control_profile:authoring_weekly_course_page_stats_visual_intensive",
                "control_profile:authoring_weekly_course_page_reading_guide_unit_note"):
        try:
            path, rec = anatomy_profile_path(resolve_settings(pid))
            if rec.get("template_kind") != "course_family_page_anatomy":
                errs.append("%s resolves to %s, which is not a course-family anatomy profile" % (pid, path))
        except ExpectationError as e:
            errs.append("%s: %s" % (pid, e))

    # a MISSING key resolves to None rather than to an invented default
    if value(base, "instructional_extent", "no_such_key") is not None:
        errs.append("an unset expectation must resolve to None, never to a code-side default")

    # ---- the INVARIANT EVIDENCE-POLICY LAYER ------------------------------------------------------
    # The four claim-integrity thresholds must reach every composition, and must be attributed to the BASE
    # profile rather than to whichever course-family child happens to be selected.
    for pid, label in ((base, "weekly default"), (stats, "stats child"), (deriv, "derivation child")):
        if not is_invariant_layer(pid, "claim_evidence_integrity"):
            errs.append("%s: claim_evidence_integrity must resolve as an INVARIANT LAYER" % label)
        for key, want in (("minimum_anchor_length", 6), ("blanket_anchor_distinct_line_limit", 3),
                          ("numeric_tolerance_relative_max", 0.25), ("numeric_tolerance_absolute_floor", 0.1)):
            if value(pid, "claim_evidence_integrity", key) != want:
                errs.append("%s: claim_evidence_integrity.%s must be %r, got %r"
                            % (label, key, want, value(pid, "claim_evidence_integrity", key)))
            if source_of(pid, "claim_evidence_integrity", key) != "control_profile:base_invariant":
                errs.append("%s: %s must be attributed to the base profile, got %r"
                            % (label, key, source_of(pid, "claim_evidence_integrity", key)))
        if value(pid, "evidence_observation_policy", "final_rendering_inspected") is not False:
            errs.append("%s: evidence_observation_policy must declare final_rendering_inspected false" % label)
        if value(pid, "evidence_observation_policy", "code_execution_performed") is not False:
            errs.append("%s: evidence_observation_policy must declare code_execution_performed false" % label)
        if value(pid, "evidence_observation_policy", "interpretation_quality") != "human_reserved":
            errs.append("%s: interpretation quality must stay human_reserved" % label)
    # ...and the layer must NOT be counted as a page-construction expectation, or a base-only composition
    # would look capable of governing a weekly page.
    if "claim_evidence_integrity" in page_construction_groups(base):
        errs.append("an invariant evidence-policy layer must not count as a page-construction group")

    # A DESCENDANT MAY NOT RE-DECLARE A LAYERED GROUP, in either direction. This is the guard the `structural`
    # posture could not supply: two of these thresholds are CEILINGS, so weakening them reads as a tightening
    # to the direction test. Asserted with a synthetic chain in BOTH directions.
    import tempfile as _tf
    lock_tmp = _tf.mkdtemp()
    try:
        os.makedirs(os.path.join(lock_tmp, "control_profiles"))
        with open(os.path.join(lock_tmp, "control_profiles", "p.yml"), "w", encoding="utf-8") as fh:
            yaml.safe_dump({"id": "control_profile:p", "profile_kind": "base", "inherits": [],
                            "settings": {"lock": {"invariant_layer": True, "posture": "structural",
                                                  "ceiling": 3, "floor": 6}}}, fh)
        for label, child_settings in (
                ("a RAISED ceiling (the weakening the direction test cannot see)", {"ceiling": 50}),
                ("a LOWERED floor (the weakening the direction test can see)", {"floor": 1}),
                ("an unchanged restatement", {"ceiling": 3})):
            with open(os.path.join(lock_tmp, "control_profiles", "c.yml"), "w", encoding="utf-8") as fh:
                child = {"invariant_layer": True, "posture": "structural"}
                child.update(child_settings)
                yaml.safe_dump({"id": "control_profile:c", "profile_kind": "child",
                                "inherits": ["control_profile:p"], "settings": {"lock": child}}, fh)
            try:
                resolve_settings("control_profile:c", root=lock_tmp)
                errs.append("a child re-declaring an invariant-layer group with %s must be refused, but it "
                            "resolved" % label)
            except ExpectationError:
                pass
    finally:
        import shutil as _sh
        _sh.rmtree(lock_tmp, ignore_errors=True)

    # ---- PAGE-CONSTRUCTION CAPABILITY -------------------------------------------------------------
    # The base floor alone must be reported INCAPABLE of governing an ordinary weekly artifact, with a
    # blocking human-reserved decision rather than a defaulted profile.
    base_only = resolve_settings("control_profile:base_invariant")
    cap = page_construction_capability("control_profile:base_invariant", base_only)
    if cap["evaluable_for_ordinary_weekly_production"]:
        errs.append("a base-invariant-only composition must NOT be reported evaluable for weekly production")
    if not cap.get("blocking_decision"):
        errs.append("a non-evaluable composition must carry a blocking decision, not merely a false flag")
    elif cap["blocking_decision"].get("decision_authority") != "human_reserved":
        errs.append("the blocking page-construction decision must stay human_reserved")
    elif not cap["blocking_decision"].get("candidate_selections"):
        errs.append("the blocking decision must offer the compositions that DO supply a construction profile")
    if cap["page_construction_groups"]:
        errs.append("base_invariant must supply NO page-construction group, got %s"
                    % cap["page_construction_groups"])
    if "claim_evidence_integrity" not in cap["invariant_evidence_policy_groups"]:
        errs.append("base_invariant must still supply the invariant evidence-policy layer")
    if provenance_record("control_profile:base_invariant", base_only)["supplies_observed_expectations"]:
        errs.append("supplies_observed_expectations must count PAGE-CONSTRUCTION groups only, so a "
                    "base-only composition reports False even though it resolves an evidence-policy layer")
    # ...and every shipped page-construction composition must be reported CAPABLE.
    for pid in ("control_profile:authoring_weekly_course_page",
                "control_profile:authoring_weekly_course_page_stats_visual_intensive",
                "control_profile:authoring_weekly_course_page_reading_guide_unit_note",
                "control_profile:authoring_weekly_course_page_v3_generated_draft"):
        c = page_construction_capability(pid, resolve_settings(pid))
        if not c["evaluable_for_ordinary_weekly_production"]:
            errs.append("%s must be evaluable for weekly production, got missing=%s" % (pid, c["missing"]))

    # a structural posture may not be weakened by a child — asserted with a synthetic chain, because no
    # shipped profile does it and the guard must still be live.
    import tempfile
    tmp = tempfile.mkdtemp()
    try:
        os.makedirs(os.path.join(tmp, "control_profiles"))
        with open(os.path.join(tmp, "control_profiles", "p.yml"), "w", encoding="utf-8") as fh:
            yaml.safe_dump({"id": "control_profile:p", "profile_kind": "base", "inherits": [],
                            "settings": {"g": {"posture": "structural", "x": 1}}}, fh)
        with open(os.path.join(tmp, "control_profiles", "c.yml"), "w", encoding="utf-8") as fh:
            yaml.safe_dump({"id": "control_profile:c", "profile_kind": "child",
                            "inherits": ["control_profile:p"],
                            "settings": {"g": {"posture": "advisory", "x": 0}}}, fh)
        try:
            resolve_settings("control_profile:c", root=tmp)
            errs.append("a child weakening a STRUCTURAL posture to advisory must be refused, but it resolved")
        except ExpectationError:
            pass
        # ...and a child that keeps the posture but relaxes a structural VALUE must be refused too, by both
        # routes: a required flag turned off, and a structural minimum lowered.
        for label, parent_val, child_val in (("boolean", True, False), ("numeric floor", 4, 1)):
            with open(os.path.join(tmp, "control_profiles", "p.yml"), "w", encoding="utf-8") as fh:
                yaml.safe_dump({"id": "control_profile:p", "profile_kind": "base", "inherits": [],
                                "settings": {"g": {"posture": "structural", "x": parent_val}}}, fh)
            with open(os.path.join(tmp, "control_profiles", "c.yml"), "w", encoding="utf-8") as fh:
                yaml.safe_dump({"id": "control_profile:c", "profile_kind": "child",
                                "inherits": ["control_profile:p"],
                                "settings": {"g": {"posture": "structural", "x": child_val}}}, fh)
            try:
                resolve_settings("control_profile:c", root=tmp)
                errs.append("a child relaxing a structural %s (%r -> %r) must be refused, but it resolved"
                            % (label, parent_val, child_val))
            except ExpectationError:
                pass
        # TIGHTENING the same structural value must still be allowed
        with open(os.path.join(tmp, "control_profiles", "p.yml"), "w", encoding="utf-8") as fh:
            yaml.safe_dump({"id": "control_profile:p", "profile_kind": "base", "inherits": [],
                            "settings": {"g": {"posture": "structural", "x": 4}}}, fh)
        with open(os.path.join(tmp, "control_profiles", "c.yml"), "w", encoding="utf-8") as fh:
            yaml.safe_dump({"id": "control_profile:c", "profile_kind": "child",
                            "inherits": ["control_profile:p"],
                            "settings": {"g": {"posture": "structural", "x": 9}}}, fh)
        try:
            tightened = resolve_settings("control_profile:c", root=tmp)
            if value(tightened, "g", "x") != 9:
                errs.append("tightening a structural value must be permitted, got %r"
                            % value(tightened, "g", "x"))
        except ExpectationError as e:
            errs.append("tightening a structural value was wrongly refused: %s" % e)
        # ...and an ADVISORY value may still be relaxed, which is what makes a family adaptation possible
        with open(os.path.join(tmp, "control_profiles", "p.yml"), "w", encoding="utf-8") as fh:
            yaml.safe_dump({"id": "control_profile:p", "profile_kind": "base", "inherits": [],
                            "settings": {"g": {"posture": "advisory", "x": 2400}}}, fh)
        with open(os.path.join(tmp, "control_profiles", "c.yml"), "w", encoding="utf-8") as fh:
            yaml.safe_dump({"id": "control_profile:c", "profile_kind": "child",
                            "inherits": ["control_profile:p"],
                            "settings": {"g": {"posture": "advisory", "x": 1900}}}, fh)
        try:
            relaxed = resolve_settings("control_profile:c", root=tmp)
            if value(relaxed, "g", "x") != 1900:
                errs.append("an advisory value must remain relaxable, got %r" % value(relaxed, "g", "x"))
        except ExpectationError as e:
            errs.append("relaxing an ADVISORY value was wrongly refused: %s" % e)
        # ...and a cycle must be refused rather than recursing
        with open(os.path.join(tmp, "control_profiles", "p.yml"), "w", encoding="utf-8") as fh:
            yaml.safe_dump({"id": "control_profile:p", "profile_kind": "base",
                            "inherits": ["control_profile:c"], "settings": {}}, fh)
        try:
            resolve_settings("control_profile:c", root=tmp)
            errs.append("an inheritance cycle must be refused")
        except ExpectationError:
            pass
    finally:
        import shutil
        shutil.rmtree(tmp, ignore_errors=True)
    return errs


def main(argv=None):
    import argparse
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--profile", help="resolve this control profile and print its expectation provenance")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args(argv)
    if a.profile:
        rec = provenance_record(a.profile, resolve_settings(a.profile))
        print(yaml.safe_dump(rec, sort_keys=False, allow_unicode=True, width=110))
        return 0
    errs = self_test()
    print("observed-expectation composition (control-profile settings resolver)")
    for e in errs:
        print("  ERROR:", e)
    print("RESULT: %d ERROR" % len(errs))
    return 1 if errs else 0


if __name__ == "__main__":
    raise SystemExit(main())
