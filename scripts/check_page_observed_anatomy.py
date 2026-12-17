#!/usr/bin/env python3
"""check:page_observed_anatomy — read-only reconciliation of a course page's INSTRUCTIONAL STRUCTURE against
the profile composition that was selected for it.

    selected control-profile composition  (the declared expectation)
                    versus
    independently observed artifact       (scripts/_artifact_observation.py)

WHAT MAKES THIS DIFFERENT FROM WHAT IT REPLACES. The v3 checks this restores read a record the Authoring
runtime wrote from its own request, so a declaration was its own proof and the check could not fail
(migration/v2-v3-enforcement-comparison.2026-07-29.yml). Here the OBSERVED side comes from the artifact's
bytes and nothing else. A request may establish intent; it can no longer establish that the resulting page
contains what was intended. The `--declared` input is compared AGAINST the observation and is never a
substitute for it — and the self-test proves that a declaration alone cannot satisfy any property here.

PROPERTIES REPORTED, each with its own ladder disposition and an evidence reference:

    page_anatomy             every role the profile requires is bound to a heading on the page
    instructional_extent     observed prose extent against the profile's expectation
    worked_examples          a studiable worked example exists; its cadence against the expectation
    practice                 independent practice exists and is marked ungraded; guided practice observed
    learning_outcomes        outcomes stated on the page, and DECLARED outcomes reconciled against them
    cross_week_consistency   role-sequence agreement across a course's weekly pages (corpus-scoped)

POSTURE IS THE PROFILE'S, NOT THIS FILE'S. A `structural` expectation that fails produces `blocked`; an
`advisory` one produces `warning`. This module contains no threshold, no section label, and no course
identifier: every number it compares against is resolved from the control-profile composition, and a value
the composition does not supply yields `not_started` WITH its reason rather than a code-side default.

AN UNRATIFIED ANATOMY PROFILE MAY NOT BLOCK (added 2026-07-30). Two shipped records already PROMISED this —
`control_profile:authoring_weekly_course_page` says "while that profile is `proposed`, its role expectations
evaluate at advisory posture", and the weekly-note anatomy profile says "all roles are evaluated at advisory
posture while this profile is `proposed`" — and nothing implemented it, so a profile awaiting its owner's
approval produced blocking findings against real courses.

That is not a cosmetic gap. It was found by preflighting a published, taught, human-reviewed course week
(intro-stats Week 5) against the default: the run reported "0 worked examples, below the minimum of 1". The
page carries a worked example. What it does not carry is a heading the *unratified* profile's label
vocabulary recognises — its accepted labels are "Worked example(s)" and the page says "A worked example:
meat consumption and life expectancy". A false structural finding, produced by a standard nobody has yet
approved, against a course that already exists.

So: every property whose evidence depends on the anatomy profile's ROLE BINDINGS evaluates at ADVISORY
posture until that profile is `lifecycle: active`, with the reason recorded on the row. Profile-independent
properties (instructional extent, and everything in the visual/executable check) are untouched — their
evidence does not come from an unratified vocabulary. Ratifying the profile is a human act recorded outside
it, and it is what turns these findings blocking.

Evidence, not certification. Exit 0 = clean. Writes nothing. A clean result is not a statement that the page
teaches well (OPERATING_RULES.md section 9); pedagogical quality stays reviewer-owned.
"""
import glob
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import yaml  # noqa: E402

import _artifact_observation as ao  # noqa: E402
import _check_accounting as acct  # noqa: E402
import _observed_expectations as exp  # noqa: E402
import _page_benchmarks as bench  # noqa: E402
import polish_profile_eval as pev  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BENCHDIR = os.path.join(ROOT, "examples", "page_observation_benchmarks")
CHECK_ID = "check:page_observed_anatomy"

# The instructional functions this check reasons about, named by the ENGINE vocabulary the observer exposes.
# There is deliberately no section label anywhere in this file: a role's display name is profile data.
FN_OUTCOMES = "fn_learning_outcomes"
FN_WORKED = "fn_worked_example"
FN_INDEPENDENT = "fn_independent_practice"
FN_GUIDED = "fn_guided_practice"


def _prop(name, status, reason=None, evidence_ref=None, observed=None, expected=None, source=None):
    row = {"property": name, "status": status}
    if reason:
        row["status_reason"] = reason
    if evidence_ref:
        row["evidence_ref"] = evidence_ref
    if observed is not None:
        row["observed"] = observed
    if expected is not None:
        row["expected"] = expected
    if source:
        row["expectation_source"] = source
    return row


def _posture_status(posture):
    """Map a profile posture onto the ladder word for 'the artifact misses this expectation'."""
    return "blocked" if posture == "structural" else "warning"


# The properties whose EVIDENCE comes from the anatomy profile's role bindings. Each of them answers "did a
# heading match one of this profile's accepted labels or anchors?", so each of them is only as trustworthy as
# the label vocabulary — which, in an unratified profile, nobody has approved. Listed explicitly rather than
# inferred, so adding a property forces a decision about which side of this line it falls on.
_PROFILE_ROLE_DERIVED_PROPERTIES = (
    "page_anatomy", "worked_examples", "practice", "learning_outcomes", "cross_week_consistency",
)


def _unobservable_by_family(function_view, property_name, expectation):
    """An ADVISORY role that did not bind is NOT-OBSERVED, not OBSERVED-ABSENT. Returns a row or None.

    WHY THIS EXISTS, AND WHY IT IS NOT AN ESCAPE HATCH. It was found by ratifying the instructor-supported
    family and re-preflighting: intro-stats Week 12 reported `worked_examples: blocked, 0 observed instance(s)
    is below the selected minimum of 1`. That page HAS a worked example. From Week 7 on this family moves its
    examples inside the day-named topic sections, where they carry no heading of their own — which the
    profile says in that role's own evidence, and which is exactly why the role is declared `advisory` there.
    A heading observer cannot reach an example embedded in prose, so "0 instances" was a statement about the
    instrument, reported as a defect in the course.

    The requirement is NOT relaxed. `worked_examples.minimum_instances` stays structural in every family, and
    a role the profile declares REQUIRED that fails to bind still blocks. What changes is the disposition when
    the profile itself has recorded that the beat is not reliably heading-visible in this family: the honest
    word for that is `not_started` WITH the reason — never a pass, never a block. That is the same discipline
    `not_evaluated` already carries everywhere else in this layer, and it is non-passing, so it can never read
    as compliance.

    The declaration is auditable rather than silent: `applicability` is profile data, the profile is
    human-ratified, and the role carries the evidence for why it is advisory.
    """
    if not function_view or function_view.get("status") == ao.EVIDENCE_OBSERVED:
        return None
    if function_view.get("applicability") == "required":
        return None
    return _prop(
        property_name, "not_started",
        reason=("the selected anatomy profile declares the role(s) carrying this function at "
                "`applicability: %s` rather than `required`, meaning this family does not reliably express "
                "the beat as a heading, and no heading bound it. The property was therefore NOT EVALUATED "
                "rather than observed absent — a heading observer cannot see a beat carried inside prose, "
                "and reporting that as a shortfall would report the instrument's reach as the course's. "
                "This is NOT a finding that the page satisfies %r."
                % (function_view.get("applicability") or "unspecified", property_name)),
        observed={"function_status": function_view.get("status"),
                  "declared_applicability": function_view.get("applicability"),
                  "roles": function_view.get("roles")},
        expected=expectation)


def _anatomy_grounding(anatomy_profile):
    """Is the selected anatomy profile RATIFIED? Returns (is_active, downgrade_reason_or_None).

    A profile that is not `lifecycle: active` describes a proposed standard. Its role expectations are
    evidence for a human decision, never a verdict — the profile records say exactly that, and this is where
    the saying becomes doing.
    """
    lifecycle = str((anatomy_profile or {}).get("lifecycle") or "").strip()
    if lifecycle == "active":
        return True, None
    return False, (
        "the selected anatomy profile %s is `lifecycle: %s`, not `active`, so its role expectations are a "
        "PROPOSED standard awaiting the owner's ratification. Every property derived from its role bindings "
        "is therefore reported at ADVISORY posture: a missing role is recorded and carried to a reviewer and "
        "blocks nothing. A profile nobody has approved may not reject a course that already exists, and a "
        "label vocabulary nobody has approved may not be treated as the definition of a missing beat."
        % ((anatomy_profile or {}).get("id") or "?", lifecycle or "unset"))


def _ref(observation, line=None):
    path = (observation.get("provenance") or {}).get("artifact_path") or "?"
    return "%s:%s" % (path, line) if line else path


def _apply_unratified_profile_downgrade(anatomy_profile, errors, warnings, properties):
    """Demote profile-role-derived BLOCKED rows to `warning` while the anatomy profile is unratified.

    Applied as a single post-pass rather than threaded through every branch, deliberately: the rule is one
    sentence ("an unapproved standard reports, it does not reject") and it is auditable in one place. Threading
    a conditional posture through eight branches would put the same rule in eight places, where the ninth
    branch added later would quietly miss it.

    The finding TEXT is preserved exactly and the reason is appended, so nothing is hidden — the evidence a
    reviewer needs is identical; only its authority to stop a run changes.
    """
    active, reason = _anatomy_grounding(anatomy_profile)
    if active:
        return errors, warnings, properties
    demoted, kept_errors = [], []
    for row in properties:
        if row.get("property") in _PROFILE_ROLE_DERIVED_PROPERTIES and row.get("status") == "blocked":
            demoted.append(row.get("status_reason"))
            row["status"] = "warning"
            row["status_reason"] = "%s [ADVISORY: %s]" % (row.get("status_reason") or "", reason)
            row["posture_downgraded_because_profile_unratified"] = True
        elif row.get("property") in _PROFILE_ROLE_DERIVED_PROPERTIES:
            row.setdefault("notes", []).append(reason)
    for msg in errors:
        if msg in demoted:
            warnings.append("%s [ADVISORY: the anatomy profile is unratified]" % msg)
        else:
            kept_errors.append(msg)
    return kept_errors, warnings, properties


def evaluate(observation, projection, resolved, declared=None, corpus=None, anatomy_profile=None):
    """Reconcile one observed artifact against the resolved expectations.

    Returns (errors, warnings, properties). `errors` are structural findings (the check fails);
    `warnings` are advisory findings (reported, never fatal). `properties` is the per-property ledger.
    """
    errors, warnings, properties = [], [], []
    declared = declared or {}
    functions = projection.get("functions") or {}
    roles = projection.get("roles") or {}

    def fn(name):
        return functions.get(name) or {}

    # ---------------------------------------------------------------------------------------------
    # page_anatomy — every role the profile REQUIRES is bound to a real heading
    # ---------------------------------------------------------------------------------------------
    posture = exp.posture(resolved, "page_anatomy")
    anatomy_id = exp.value(resolved, "page_anatomy", "anatomy_profile")
    if not anatomy_id:
        properties.append(_prop(
            "page_anatomy", "not_started",
            reason="the resolved control-profile composition selects no page anatomy profile, so the page "
                   "was not measured against any anatomy. This is NOT a finding that its structure is sound.",
            evidence_ref=_ref(observation)))
    else:
        required = sorted(rid for rid, row in roles.items() if row.get("applicability") == "required")
        missing = sorted(rid for rid in required if not roles[rid].get("bound"))
        ambiguous = projection.get("ambiguous_headings") or []
        if projection.get("variant_id") is None:
            # An unresolved variant means the profile could not decide which expectations apply. Reporting a
            # pass here would measure the page against whichever reading happened to be convenient.
            properties.append(_prop(
                "page_anatomy", "not_started",
                reason="the anatomy profile's variant could not be resolved for this artifact (%s), so no "
                       "applicability set was determined" % projection.get("variant_resolution"),
                evidence_ref=_ref(observation), source=anatomy_id))
        elif missing:
            msg = ("page anatomy: %d role(s) the selected profile requires are absent from the artifact: %s"
                   % (len(missing), ", ".join(missing)))
            status = _posture_status(posture)
            (errors if status == "blocked" else warnings).append(msg)
            properties.append(_prop(
                "page_anatomy", status, reason=msg, evidence_ref=_ref(observation),
                observed={"bound_roles": sorted(r for r, v in roles.items() if v.get("bound")),
                          "unmatched_headings": projection.get("unmatched_headings") or []},
                expected={"required_roles": required, "variant": projection.get("variant_id")},
                source=anatomy_id))
        else:
            if ambiguous:
                warnings.append("page anatomy: %d heading(s) match more than one role and were not assigned: %s"
                                % (len(ambiguous), ", ".join(h["heading"] for h in ambiguous)))
            properties.append(_prop(
                "page_anatomy", "passed_automated", evidence_ref=_ref(observation),
                observed={"bound_roles": sorted(r for r, v in roles.items() if v.get("bound")),
                          "variant": projection.get("variant_id")},
                expected={"required_roles": required}, source=anatomy_id))

    # ---------------------------------------------------------------------------------------------
    # instructional_extent
    # ---------------------------------------------------------------------------------------------
    floor = exp.value(resolved, "instructional_extent", "minimum_prose_words")
    observed_words = (observation.get("extent") or {}).get("prose_words")
    posture = exp.posture(resolved, "instructional_extent")
    if floor is None:
        properties.append(_prop(
            "instructional_extent", "not_started",
            reason="the resolved composition supplies no instructional_extent.minimum_prose_words, so extent "
                   "was measured (%s prose words) but compared against nothing" % observed_words,
            evidence_ref=_ref(observation), observed={"prose_words": observed_words}))
    elif observed_words < floor:
        msg = ("instructional extent: %d observed prose words is below the selected expectation of %d"
               % (observed_words, floor))
        status = _posture_status(posture)
        (errors if status == "blocked" else warnings).append(msg)
        properties.append(_prop(
            "instructional_extent", status, reason=msg, evidence_ref=_ref(observation),
            observed={"prose_words": observed_words}, expected={"minimum_prose_words": floor},
            source=exp.source_of(resolved, "instructional_extent", "minimum_prose_words")))
    else:
        properties.append(_prop(
            "instructional_extent", "passed_automated", evidence_ref=_ref(observation),
            observed={"prose_words": observed_words}, expected={"minimum_prose_words": floor},
            source=exp.source_of(resolved, "instructional_extent", "minimum_prose_words")))

    # ---------------------------------------------------------------------------------------------
    # worked_examples — presence is structural, cadence is advisory, and they are separate groups
    # ---------------------------------------------------------------------------------------------
    worked = fn(FN_WORKED)
    minimum = exp.value(resolved, "worked_examples", "minimum_instances")
    expected_n = exp.value(resolved, "worked_example_cadence", "expected_instances")
    instances = worked.get("instances", 0)
    if not worked:
        properties.append(_prop(
            "worked_examples", "not_started",
            reason="the selected anatomy profile declares no role carrying the worked-example instructional "
                   "function, so worked examples were not evaluated on this artifact",
            evidence_ref=_ref(observation)))
    elif minimum is None:
        properties.append(_prop(
            "worked_examples", "not_started",
            reason="the resolved composition supplies no worked_examples.minimum_instances; %d instance(s) "
                   "were observed but compared against nothing" % instances,
            evidence_ref=_ref(observation), observed={"instances": instances}))
    elif instances < minimum and _unobservable_by_family(
            worked, "worked_examples", {"minimum_instances": minimum}) is not None:
        properties.append(_unobservable_by_family(
            worked, "worked_examples", {"minimum_instances": minimum}))
    elif instances < minimum:
        msg = ("worked examples: %d observed instance(s) is below the selected minimum of %d (%s)"
               % (instances, minimum,
                  worked.get("reason") or "no heading matched the worked-example role"))
        status = _posture_status(exp.posture(resolved, "worked_examples"))
        (errors if status == "blocked" else warnings).append(msg)
        properties.append(_prop(
            "worked_examples", status, reason=msg, evidence_ref=_ref(observation),
            observed={"instances": instances, "status": worked.get("status")},
            expected={"minimum_instances": minimum},
            source=exp.source_of(resolved, "worked_examples", "minimum_instances")))
    else:
        if expected_n is not None and instances < expected_n:
            warnings.append("worked-example cadence: %d observed instance(s) is below the selected target of "
                            "%d (advisory; how many examples a topic needs is a teaching judgment)"
                            % (instances, expected_n))
        properties.append(_prop(
            "worked_examples", "passed_automated",
            evidence_ref=_ref(observation, min(worked.get("evidence_lines") or [None])),
            observed={"instances": instances, "words": worked.get("words")},
            expected={"minimum_instances": minimum, "expected_instances": expected_n},
            source=exp.source_of(resolved, "worked_examples", "minimum_instances")))

    # ---------------------------------------------------------------------------------------------
    # practice — independent practice must EXIST; guided practice is observed and reported
    # ---------------------------------------------------------------------------------------------
    independent = fn(FN_INDEPENDENT)
    guided = fn(FN_GUIDED)
    required_independent = exp.value(resolved, "practice", "independent_practice_required")
    min_items = exp.value(resolved, "practice_volume", "minimum_independent_items")
    posture = exp.posture(resolved, "practice")
    if required_independent is None:
        properties.append(_prop(
            "practice", "not_started",
            reason="the resolved composition states no practice expectation, so practice structure was "
                   "observed but compared against nothing",
            evidence_ref=_ref(observation),
            observed={"independent": independent.get("status"), "guided": guided.get("status") or "not_declared"}))
    elif required_independent and independent.get("status") != ao.EVIDENCE_OBSERVED             and _unobservable_by_family(independent, "practice",
                                        {"independent_practice_required": True}) is not None:
        properties.append(_unobservable_by_family(
            independent, "practice", {"independent_practice_required": True}))
    elif required_independent and independent.get("status") != ao.EVIDENCE_OBSERVED:
        msg = ("practice: no independent practice section was observed on the artifact (%s)"
               % (independent.get("reason") or "the selected profile declares no role carrying the "
                                               "independent-practice function"))
        status = _posture_status(posture)
        (errors if status == "blocked" else warnings).append(msg)
        properties.append(_prop(
            "practice", status, reason=msg, evidence_ref=_ref(observation),
            observed={"independent": independent.get("status") or "role_not_declared"},
            expected={"independent_practice_required": True},
            source=exp.source_of(resolved, "practice", "independent_practice_required")))
    else:
        items = independent.get("items", 0)
        # DELIVERY MODE. A family may deliver the required practice by a companion artifact instead of
        # enumerating it on the page, but only in a mode the PARENT profile blessed. A mode outside
        # `permitted_delivery` is a family inventing its own permission, which is exactly what the selector
        # arrangement exists to stop, so it is a finding rather than a silently honoured value.
        mode = exp.value(resolved, "practice", "delivery_mode")
        permitted = exp.value(resolved, "practice", "permitted_delivery")
        if mode is not None and permitted is not None and mode not in permitted:
            msg = ("practice delivery: the resolved composition selects delivery_mode %r, which is not in the "
                   "parent profile's permitted_delivery %s. A family may SELECT a blessed delivery mode; it "
                   "may not declare one." % (mode, list(permitted)))
            status = _posture_status(posture)
            (errors if status == "blocked" else warnings).append(msg)
            properties.append(_prop(
                "practice", status, reason=msg, evidence_ref=_ref(observation),
                observed={"delivery_mode": mode},
                expected={"permitted_delivery": permitted},
                source=exp.source_of(resolved, "practice", "delivery_mode")))
        else:
            companion = (mode == "companion_routed")
            # Volume is only meaningful for on-page enumeration. Under companion routing the items are in an
            # artifact this layer never opens, so warning that "0 items" is below a target would be reporting
            # the instrument's reach as the course's shortfall.
            if not companion and min_items is not None and items < min_items:
                warnings.append("practice volume: %d observed independent practice item(s) is below the "
                                "selected target of %d (advisory)" % (items, min_items))
            if not guided:
                warnings.append("guided practice: the selected anatomy profile declares no role carrying the "
                                "guided-practice function, so it was not evaluated — guided practice is "
                                "carried inside worked-example prose in the produced corpus and is not "
                                "separately observable")
            row = _prop(
                "practice", "passed_automated",
                evidence_ref=_ref(observation, min(independent.get("evidence_lines") or [None])),
                observed={"delivery_mode": mode or "unspecified",
                          "independent_items": ("not_counted_companion_routed" if companion else items),
                          "guided": guided.get("status") or "not_declared"},
                expected={"minimum_independent_items": (None if companion else min_items),
                          "permitted_delivery": permitted},
                source=exp.source_of(resolved, "practice", "independent_practice_required"))
            if companion:
                # The honest limit of the permission, on the row rather than only in the profile.
                row["notes"] = [
                    "delivery_mode `companion_routed`: what was observed is that the page carries a "
                    "practice-routing beat. The companion artifact itself was NOT opened — nothing in this "
                    "layer reads a linked PDF or an LMS item — so this is NOT evidence that the practice "
                    "exists, is ungraded, or is adequate. Item volume is reported not_counted for the same "
                    "reason.",
                ]
            properties.append(row)

    # ---------------------------------------------------------------------------------------------
    # learning_outcomes — observed on the page, AND declared-vs-observed reconciled
    # ---------------------------------------------------------------------------------------------
    outcomes = fn(FN_OUTCOMES)
    required_on_page = exp.value(resolved, "learning_outcomes", "required_on_page")
    reconcile_declared = exp.value(resolved, "learning_outcomes", "declared_outcomes_must_appear_on_page")
    min_out = exp.value(resolved, "learning_outcomes_volume", "minimum_items")
    posture = exp.posture(resolved, "learning_outcomes")
    declared_outcomes = [str(x).strip() for x in (declared.get("learning_outcomes") or []) if str(x).strip()]
    if required_on_page is None:
        properties.append(_prop(
            "learning_outcomes", "not_started",
            reason="the resolved composition states no learning-outcome expectation, so outcomes were "
                   "observed but compared against nothing",
            evidence_ref=_ref(observation), observed={"status": outcomes.get("status")}))
    elif required_on_page and outcomes.get("status") != ao.EVIDENCE_OBSERVED             and _unobservable_by_family(outcomes, "learning_outcomes",
                                        {"required_on_page": True}) is not None:
        properties.append(_unobservable_by_family(
            outcomes, "learning_outcomes", {"required_on_page": True}))
    elif required_on_page and outcomes.get("status") != ao.EVIDENCE_OBSERVED:
        msg = ("learning outcomes: no outcome section was observed on the artifact (%s)"
               % (outcomes.get("reason") or "the selected profile declares no role carrying the "
                                            "learning-outcome function"))
        status = _posture_status(posture)
        (errors if status == "blocked" else warnings).append(msg)
        properties.append(_prop(
            "learning_outcomes", status, reason=msg, evidence_ref=_ref(observation),
            observed={"status": outcomes.get("status") or "role_not_declared"},
            expected={"required_on_page": True},
            source=exp.source_of(resolved, "learning_outcomes", "required_on_page")))
    else:
        items = outcomes.get("items", 0)
        sub = []
        if min_out is not None and items < min_out:
            warnings.append("learning outcomes: %d observed enumerated item(s) is below the selected minimum "
                            "of %d (advisory)" % (items, min_out))
        if reconcile_declared and declared_outcomes:
            # THE DECLARED-VS-OBSERVED RECONCILIATION. This is the property v2 could not check: it required
            # outcomes in the plan, expected them on the page, and reconciled neither. A plan may not promise
            # capabilities the page never states, and the test is COUNT-based rather than text-matching
            # because judging whether a page's wording expresses a declared outcome is a reading task, not a
            # string comparison.
            if items < len(declared_outcomes):
                msg = ("declared learning outcomes: the plan declares %d outcome(s) but only %d enumerated "
                       "outcome item(s) are observed on the artifact — a plan may not promise capabilities "
                       "the page does not state" % (len(declared_outcomes), items))
                status = _posture_status(posture)
                (errors if status == "blocked" else warnings).append(msg)
                sub.append(msg)
        elif reconcile_declared and not declared_outcomes:
            sub.append("no declared outcome list was supplied, so the declared-vs-observed reconciliation "
                       "was not performed")
        if sub and any("may not promise" in s for s in sub):
            properties.append(_prop(
                "learning_outcomes", _posture_status(posture), reason="; ".join(sub),
                evidence_ref=_ref(observation, min(outcomes.get("evidence_lines") or [None])),
                observed={"observed_items": items}, expected={"declared_outcomes": len(declared_outcomes)},
                source=exp.source_of(resolved, "learning_outcomes", "declared_outcomes_must_appear_on_page")))
        else:
            row = _prop(
                "learning_outcomes", "passed_automated",
                evidence_ref=_ref(observation, min(outcomes.get("evidence_lines") or [None])),
                observed={"observed_items": items},
                expected={"required_on_page": True, "minimum_items": min_out,
                          "declared_outcomes": len(declared_outcomes) or None},
                source=exp.source_of(resolved, "learning_outcomes", "required_on_page"))
            if sub:
                row["notes"] = sub
            properties.append(row)

    # ---------------------------------------------------------------------------------------------
    # cross_week_consistency — corpus-scoped. A single page CANNOT exhibit it.
    # ---------------------------------------------------------------------------------------------
    if corpus is None:
        properties.append(_prop(
            "cross_week_consistency", "not_applicable",
            reason="only one artifact was observed. Shape agreement is a statement about a COURSE and is not "
                   "observable from a single page; this is NOT a finding that the course is consistent.",
            evidence_ref=_ref(observation)))
    else:
        agreement = corpus.get("level_2_count_agreement")
        minimum = exp.value(resolved, "cross_week_consistency", "minimum_agreement")
        divergent = corpus.get("divergent_artifacts") or []
        observed_shape = {"artifact_count": corpus.get("artifact_count"),
                          "shape_basis": corpus.get("shape_basis"),
                          "conforming": len(corpus.get("conforming_artifacts") or []),
                          "divergent": divergent,
                          "level_2_count_agreement": agreement}
        if minimum is None:
            properties.append(_prop(
                "cross_week_consistency", "warning" if divergent else "passed_automated",
                reason=("the resolved composition sets no minimum_agreement, so agreement was measured and "
                        "reported but not compared: %d of %d artifact(s) diverge from the modal role sequence"
                        % (len(divergent), corpus.get("artifact_count"))) if divergent else None,
                evidence_ref=_ref(observation), observed=observed_shape,
                source=exp.source_of(resolved, "cross_week_consistency", "expected")))
        elif agreement is not None and agreement < minimum:
            msg = ("cross-week consistency: role-sequence agreement %.2f is below the selected minimum %.2f "
                   "(%d divergent artifact(s))" % (agreement, minimum, len(divergent)))
            status = _posture_status(exp.posture(resolved, "cross_week_consistency"))
            (errors if status == "blocked" else warnings).append(msg)
            properties.append(_prop("cross_week_consistency", status, reason=msg,
                                    evidence_ref=_ref(observation), observed=observed_shape,
                                    expected={"minimum_agreement": minimum},
                                    source=exp.source_of(resolved, "cross_week_consistency",
                                                         "minimum_agreement")))
        else:
            properties.append(_prop("cross_week_consistency", "passed_automated",
                                    evidence_ref=_ref(observation), observed=observed_shape,
                                    expected={"minimum_agreement": minimum}))
    return _apply_unratified_profile_downgrade(anatomy_profile, errors, warnings, properties)


def receipt_entry(errors, warnings, properties, status_reason=None):
    """Build the receipt entry, deriving the aggregate status from the property dispositions.

    The aggregate is DERIVED, never asserted: `_check_accounting.property_findings` refuses an entry whose
    status is better than its worst property, so computing it here from the same rule is what keeps the two
    consistent instead of hoping they agree.
    """
    aggregate = acct.aggregate_status(properties) or "passed_automated"
    entry = {"check": CHECK_ID, "status": aggregate, "errors": list(errors), "properties": properties}
    if warnings:
        entry["warnings"] = list(warnings)
    if aggregate in acct.NEEDS_REASON:
        reasons = [p.get("status_reason") for p in properties
                   if acct.normalise(p["status"]) == aggregate and p.get("status_reason")]
        entry["status_reason"] = status_reason or ("; ".join(reasons) or "see per-property dispositions")
    return entry


def run_path(root, rel_path, control_profile, declared=None, corpus_paths=None):
    """Observe one artifact and evaluate it. Read-only."""
    resolved = exp.resolve_settings(control_profile, root=ROOT)
    _apath, anatomy = exp.anatomy_profile_path(resolved, root=ROOT)
    observation = ao.observe_instructional_file(root, rel_path)
    projection = ao.project_roles(observation, anatomy)
    corpus = None
    if corpus_paths:
        corpus = ao.observe_corpus(root, corpus_paths, profile=anatomy)
    # The anatomy profile RECORD is passed, not just its projection: whether its role expectations may block
    # depends on its lifecycle, and a projection carries no lifecycle.
    errors, warnings, properties = evaluate(observation, projection, resolved, declared, corpus,
                                            anatomy_profile=anatomy)
    return {
        "observation": observation, "projection": projection, "resolved": resolved,
        "expectation_provenance": exp.provenance_record(control_profile, resolved, root=ROOT),
        "errors": errors, "warnings": warnings, "properties": properties,
        "receipt_entry": receipt_entry(errors, warnings, properties),
    }


# =====================================================================================================
# self-test over the benchmark cases
#
# The strong reference must come back clean and each damaged derivative must come back non-passing on EXACTLY
# the declared property set — an unexpected extra failure fails the test just as surely as a missing one,
# because a checker that flags everything discriminates nothing.
# =====================================================================================================


def self_test():
    errs = []
    cases = bench.load_cases()
    rows = cases.get("cases") or []
    if not rows:
        return ["self-test found no benchmark cases in examples/page_observation_benchmarks/benchmark_cases.yml"]
    base = bench.scratch_root()
    for case in rows:
        cid = case.get("case_id") or "<unnamed>"
        want = set((case.get("expect") or {}).get("anatomy_properties_not_passing") or [])
        scratch = os.path.join(base, "anatomy", cid)
        try:
            root, rel, plan = bench.materialize(case, scratch, cases=cases)
            res = run_path(root, rel, case["control_profile"], declared=plan, corpus_paths=None)
        except Exception as e:                                                       # noqa: BLE001
            errs.append("%s: materialize/evaluate raised %s: %s" % (cid, type(e).__name__, e))
            continue
        got = {p["property"] for p in res["properties"]
               if acct.normalise(p["status"]) not in acct.PASSING
               and acct.normalise(p["status"]) != "not_applicable"}
        if got != want:
            errs.append("%s: expected non-passing %s, got %s (missing=%s unexpected=%s)"
                        % (cid, sorted(want), sorted(got), sorted(want - got), sorted(got - want)))
        # every property row must be ladder-valid, reasoned, and evidence-referenced
        errs.extend("%s: %s" % (cid, f) for f in acct.property_findings(CHECK_ID, res["receipt_entry"]))
        # the observed side must declare itself artifact-derived, never request-derived
        prov = res["observation"].get("provenance") or {}
        if prov.get("derived_from") != "artifact_bytes_only":
            errs.append("%s: the observation does not declare itself artifact-derived" % cid)
        # a strong case must additionally leave no structural error at all
        if case.get("kind") == "strong" and res["errors"]:
            errs.append("%s: the STRONG reference produced structural error(s): %s" % (cid, res["errors"]))
    return errs


def main(argv=None):
    import argparse
    ap = argparse.ArgumentParser(description="observed page anatomy/extent/examples/practice/outcomes (read-only)")
    ap.add_argument("--root")
    ap.add_argument("--path", help="artifact path relative to --root")
    ap.add_argument("--control-profile", default="control_profile:authoring_weekly_course_page")
    ap.add_argument("--declared", help="optional declared plan YAML to reconcile against the observation")
    ap.add_argument("--corpus", nargs="*", help="optional sibling artifact paths for the corpus property")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args(argv)
    print(CHECK_ID)
    if a.path:
        if not a.root:
            print("  ERROR: --path requires --root")
            print("RESULT: 1 ERROR")
            return 1
        declared = None
        if a.declared:
            with open(a.declared, encoding="utf-8") as fh:
                declared = yaml.safe_load(fh) or {}
        res = run_path(a.root, a.path, a.control_profile, declared=declared, corpus_paths=a.corpus)
        for p in res["properties"]:
            print("  %-24s %-18s %s" % (p["property"], p["status"], p.get("status_reason") or ""))
        for w in res["warnings"]:
            print("  WARNING:", w)
        for e in res["errors"]:
            print("  ERROR:", e)
        print("RESULT: %d ERROR" % len(res["errors"]))
        return 1 if res["errors"] else 0
    errs = self_test()
    for e in errs:
        print("  ERROR (detector):", e)
    print("RESULT: %d ERROR" % len(errs))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
