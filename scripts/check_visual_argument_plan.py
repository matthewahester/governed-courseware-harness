#!/usr/bin/env python3
"""curriculum-agent-v3 — read-only structural guard for the STATS-FAMILY visual-ARGUMENT plan (the conditional
block inside contract:visual_plan). Evidence, not certification. Writes nothing; executes NO code.

IT BINDS BY EXPLICIT PROFILE SELECTION (rebound 2026-07-30, owner-ratified decision
`family_binding_by_discipline_name` = option B). The plan record declares
`visual_argument_standard_selection: selected | not_selected`, and that declaration — nothing else — decides
whether this standard applies. A statistics course whose composition did not select the standard does not
receive it; a non-statistics course whose composition did select it does.

WHAT IT NO LONGER DOES, AND WHY. It used to match the week's `course_family` against a stem list
(statistic / probability / inference / ...), so a course was held to the standard because of its NAME. The
published portfolio showed the name does not predict the construction: modern-sas matches `statistic` and
carries zero visuals across fifteen weeks legitimately, because SAS output is tabular; integral-transforms
matches no stem yet carries four to five resolving figures per unit. A stem list is a second, invisible
selector behind the visible one. `course_family` is still REQUIRED metadata on a plan record and is still
worth stating — it may support a human's recommendation — but nothing here reads it to decide applicability.

It READS control:statistics_visual_argument_standard as the single source of truth for its honest evidence
categories, page-profile floors, and required-role vocabulary (it duplicates none of them) — exactly as
check:public_page_structure reads the page-anatomy profile.

MIXED SEVERITY (preserved from v2 Patch 51):
  BLOCK (ERROR, gates the visual_plan ARTIFACT, never release):
    * a SELECTED plan with no visual_argument_plan block and no SUBSTANTIVE exemption;
    * a missing/invalid block field (intensity/profile/minimums/roles/scaffold doctrine); low intensity with no rationale;
    * a bound artifact with no honest evidence_category (or an unknown one); an unpaired code_scaffold;
    * a required visual role carried by NO artifact, or ONLY by non-counting artifacts (code_scaffold /
      decorative_image / off-profile notation_table / contrast-less comparison_table);
    * a worked_examples row with neither visual_artifact_ids nor a no_visual_rationale; a worked example
      claiming a code_scaffold / decorative_image as its visual move.
  WARN ONLY (advisory unmet_visual_standard; never a release gate):
    * counted artifacts below minimum_visible_artifacts / minimum_example_visuals;
    * minimum_visible_artifacts below the page_profile family floor (unless intensity low + rationale);
    * a comparison_table without a conceptual_contrast (recorded but does NOT count).
  NEVER AUTOMATED: visual quality/sufficiency, pedagogy, math/stat correctness, accessibility conformance,
    source legality, release.

Self-tests over examples/authoring_fixtures/ (schema_type: visual_argument_plan): a fixture with
bad_for containing this check must produce >= 1 ERROR; warn_for -> 0 ERROR + >= 1 WARN; else clean (0/0).
"""
import glob
import os
import re
import sys

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIXDIR = os.path.join(ROOT, "examples", "authoring_fixtures")
STANDARD = os.path.join(ROOT, "controls", "pedagogy", "statistics_visual_argument_standard.yml")
CHECK_KEY = "visual_argument_plan"
SCHEMA = "visual_argument_plan"
INTENSITIES = {"low", "medium", "high"}
SCAFFOLD_DOCTRINE = {"paired_only"}


def _load(p):
    with open(p, encoding="utf-8") as f:
        return yaml.safe_load(f)


# The governed values of the plan record's selection discriminator. `selected` binds the standard;
# `not_selected` records a considered non-applicability. ABSENT is neither, and is an error.
SELECTION_SELECTED = "selected"
SELECTION_NOT_SELECTED = "not_selected"
SELECTION_VALUES = (SELECTION_SELECTED, SELECTION_NOT_SELECTED)
SELECTION_FIELD = "visual_argument_standard_selection"


def _standard():
    """READ the canonical stats visual standard — categories, floors, roles (single source of truth).

    IT NO LONGER READS FAMILY STEMS, and that absence is the point. Until 2026-07-30 this returned a stem
    tuple that `applies()` and `validate()` matched against the week's `course_family`, so a course was held
    to the statistics visual-argument standard because of its NAME. The owner ratified option B of
    `family_binding_by_discipline_name`: the standard binds on explicit profile SELECTION. The control record
    keeps the stems under `course_family_is_advisory_only.recommendation_stems_not_binding` as a hint for a
    human choosing a composition, and nothing in this module reads them.
    """
    d = _load(STANDARD) or {}
    cats = d.get("visual_artifact_categories") or {}
    strong = set(cats.get("strong") or [])
    conditional = set(cats.get("conditional") or [])
    never = set(cats.get("never_count") or [])
    floors = {}
    for prof, spec in (d.get("visual_intensity_targets_by_page_profile") or {}).items():
        if isinstance(spec, dict) and "floor" in spec:
            floors[prof] = spec["floor"]
    roles = set(d.get("required_visual_roles_vocabulary") or [])
    return strong, conditional, never, floors, roles


def _norm(s):
    return re.sub(r"\s+", " ", str(s or "")).strip().lower()


def _present(v):
    if v is None:
        return False
    if isinstance(v, (list, dict)):
        return len(v) > 0
    return str(v).strip() != "" and not str(v).strip().startswith("<")


def _substantive(v, min_len=25, min_words=4):
    t = str(v or "").strip()
    if len(t) < min_len or t.startswith("<"):
        return False
    return len({w for w in re.split(r"\W+", t.lower()) if w}) >= min_words


def _as_int(v):
    try:
        return int(str(v).strip())
    except Exception:
        return None


def counted_ids(arts, profile, strong, never):
    counted, reasons = set(), {}
    for a in arts:
        aid = str(a.get("id") or "").strip()
        if not aid:
            continue
        if _norm(a.get("public_or_private")) not in ("public", ""):
            reasons[aid] = "private (public-page counting only)"
            continue
        cat = _norm(a.get("evidence_category"))
        if cat in strong:
            counted.add(aid)
        elif cat == "comparison_table":
            if _present(a.get("conceptual_contrast")):
                counted.add(aid)
            else:
                reasons[aid] = "comparison_table without conceptual_contrast (does not count)"
        elif cat == "notation_table":
            if profile == "notation_focused":
                counted.add(aid)
            else:
                reasons[aid] = "notation_table off a notation_focused page (does not count)"
        else:
            reasons[aid] = "%s never counts" % (cat or "uncategorized")
    return counted, reasons


def applies(d):
    """True iff this record declares that the composition SELECTED the statistics visual-argument standard.

    ONE source of truth for the binding rule, so a caller that needs to record an honest `not_applicable`
    status (the Authoring runtime) does not re-derive it and drift from
    control:statistics_visual_argument_standard.

    SELECTION, NOT DISCIPLINE. This used to match the week's `course_family` against a stem list, so a course
    was bound by its name. It is bound by an explicit, recorded selection now, and `course_family` is not
    consulted here at all — a statistics course whose composition did not select the standard does not
    receive it, and a non-statistics course whose composition did select it does.

    An ABSENT selection is not "does not apply" — that is an error inside `validate` — so this returns False
    for it and callers must check errors first.
    """
    return _norm(d.get(SELECTION_FIELD)) == SELECTION_SELECTED


def validate(d):
    """Return (errors, warnings) for one visual_argument_plan fixture/artifact."""
    errs, warns = [], []
    strong, conditional, never, floors, roles = _standard()
    categories = strong | conditional | never

    # THE DISCRIMINATOR MUST BE DECLARED, and since 2026-07-30 the discriminator is SELECTION.
    #
    # An ABSENT selection and a DECLARED non-selection are different facts and may not collapse into the same
    # clean skip. That guard is inherited unchanged from the stem era, where its absence meant a statistics
    # week escaped the standard entirely by omitting one optional field while the receipt still recorded
    # passed_automated. Only the field it guards has moved.
    #
    # Requiring the field DECLARED is a structural completeness obligation, not a pedagogy verdict: it asks
    # the run to say which standard it chose, never whether the visuals are good. Whether the standard is
    # then SATISFIED stays advisory and reviewer-judged
    # (controls/pedagogy/statistics_visual_argument_standard.yml: advisory, invariant false, never a
    # release gate).
    selection = _norm(d.get(SELECTION_FIELD))
    if not selection:
        errs.append("%s is not declared, so it cannot be determined whether the statistics visual-argument "
                    "standard applies — an undeclared discriminator is not a clean skip. Declare it "
                    "%r (the run's composition selected control:statistics_visual_argument_standard) or "
                    "%r (it did not). The course's discipline or name does NOT decide this: option B of the "
                    "ratified decision `family_binding_by_discipline_name` made explicit selection the "
                    "binding." % (SELECTION_FIELD, SELECTION_SELECTED, SELECTION_NOT_SELECTED))
        return errs, warns
    if selection not in SELECTION_VALUES:
        errs.append("%s is %r, which is not one of the governed values %s"
                    % (SELECTION_FIELD, d.get(SELECTION_FIELD), list(SELECTION_VALUES)))
        return errs, warns

    # `course_family` stays REQUIRED metadata and stays NON-BINDING. It is checked for presence because a
    # plan record that cannot say what course it belongs to is incomplete, and it is never consulted to
    # decide applicability — the assertion below is the only thing in this module that reads it.
    if "course_family" not in d or not _norm(d.get("course_family")):
        errs.append("course_family is not declared. It no longer decides whether this standard applies "
                    "(selection does), but a plan record must still say which course it belongs to.")
        return errs, warns

    bound = (selection == SELECTION_SELECTED)
    vap = d.get("visual_argument_plan")

    if not bound and vap is None:
        return errs, warns                       # DECLARED non-selection, no opt-in block: not_applicable
    if bound and vap is None:
        if _substantive(d.get("visual_argument_exempt_rationale")):
            return errs, warns                   # a substantive exemption is first-class
        if _norm(d.get("visual_need_decision")) == "not_needed" and _substantive(d.get("no_visual_rationale")):
            return errs, warns                   # not_needed + substantive rationale IS the week-level exemption
        errs.append("the composition SELECTED control:statistics_visual_argument_standard, which requires a "
                    "visual_argument_plan block (or a SUBSTANTIVE visual_argument_exempt_rationale / a "
                    "not_needed decision with a substantive no_visual_rationale). Course %r."
                    % str(d.get("course_family")))
        return errs, warns
    if not isinstance(vap, dict):
        errs.append("visual_argument_plan must be a mapping")
        return errs, warns

    intensity = _norm(vap.get("visual_intensity"))
    if intensity not in INTENSITIES:
        errs.append("visual_intensity %r not in %s" % (vap.get("visual_intensity"), sorted(INTENSITIES)))
    if intensity == "low" and not _substantive(vap.get("intensity_rationale")):
        errs.append("visual_intensity 'low' requires a substantive intensity_rationale")

    profile = _norm(vap.get("page_profile"))
    if profile not in floors:
        errs.append("page_profile %r not in %s" % (vap.get("page_profile"), sorted(floors)))

    min_vis = _as_int(vap.get("minimum_visible_artifacts"))
    if min_vis is None or min_vis < 0:
        errs.append("minimum_visible_artifacts must be a non-negative integer")
    min_ex = _as_int(vap.get("minimum_example_visuals"))
    if min_ex is None or min_ex < 0:
        errs.append("minimum_example_visuals must be a non-negative integer")

    req_roles = vap.get("required_visual_roles")
    req_roles = [_norm(r) for r in req_roles] if isinstance(req_roles, list) else None
    if not req_roles:
        errs.append("required_visual_roles must be a non-empty list from %s" % sorted(roles))
        req_roles = []
    for r in req_roles:
        if r not in roles:
            errs.append("required_visual_roles entry %r not in %s" % (r, sorted(roles)))

    if _norm(vap.get("code_scaffolds_count")) not in SCAFFOLD_DOCTRINE:
        errs.append("code_scaffolds_count must be 'paired_only' (a scaffold counts only paired with a "
                    "rendered/static expected-output visual)")

    arts = [a for a in (d.get("visual_artifacts") or []) if isinstance(a, dict)]
    by_id = {str(a.get("id") or "").strip(): a for a in arts if str(a.get("id") or "").strip()}
    for a in arts:
        aid = str(a.get("id") or "").strip() or "<no id>"
        cat = _norm(a.get("evidence_category"))
        if cat not in categories:
            errs.append("artifact %r needs an honest evidence_category in %s (got %r)"
                        % (aid, sorted(categories), a.get("evidence_category")))
            continue
        if cat == "comparison_table" and not _present(a.get("conceptual_contrast")):
            warns.append("artifact %r: comparison_table without a conceptual_contrast does NOT count "
                         "(unmet_visual_standard bookkeeping)" % aid)
        if cat == "code_scaffold":
            paired = str(a.get("paired_output_artifact_id") or "").strip()
            lab_only = str(a.get("lab_activity_only") or "").strip().lower() in ("true", "yes", "1")
            if lab_only:
                continue
            target = by_id.get(paired)
            if not paired or paired.startswith("<") or target is None:
                errs.append("code_scaffold %r must pair with a rendered/static expected-output artifact "
                            "(paired_output_artifact_id) or declare lab_activity_only: true" % aid)
            elif _norm(target.get("evidence_category")) not in strong:
                errs.append("code_scaffold %r pairs with %r whose evidence_category is not a strong visual "
                            "category" % (aid, paired))

    counted, uncounted = counted_ids(arts, profile, strong, never)

    for r in req_roles:
        if r not in roles:
            continue
        carriers = [str(a.get("id") or "").strip() for a in arts if _norm(a.get("visual_role")) == r]
        if not carriers:
            errs.append("required visual role %r is carried by NO artifact" % r)
        elif not any(c in counted for c in carriers):
            errs.append("required visual role %r is carried ONLY by non-counting artifacts %s — a "
                        "code_scaffold / notation_table / decorative_image / contrast-less table cannot "
                        "satisfy a required role" % (r, carriers))

    wex = vap.get("worked_examples")
    linked_counted = set()
    if not isinstance(wex, list) or not wex:
        # SUBSTANTIVE, not merely present. `_present` accepts "n/a", "-", or a single word, so a rationale
        # that states nothing discharged the obligation to state something — v2's predecessor required a
        # real reason here. This reuses the substance test this checker ALREADY applies to the week-level
        # exemption at :163, so the two exemption routes are held to one standard. It judges LENGTH and
        # DISTINCT WORDS only, never pedagogical merit, which stays reviewer-judged.
        if not _substantive(vap.get("worked_examples_none_rationale")):
            errs.append("worked_examples must list one row per major worked example (an empty list requires "
                        "a SUBSTANTIVE worked_examples_none_rationale — a stand-in such as 'n/a' states no "
                        "reason)")
    else:
        for i, row in enumerate(wex):
            loc = "worked_examples[%d]" % i
            if not isinstance(row, dict) or not _present(row.get("example_id")):
                errs.append("%s needs an example_id" % loc)
                continue
            ex = str(row.get("example_id")).strip()
            ids = row.get("visual_artifact_ids")
            ids = [str(x).strip() for x in ids if _present(x)] if isinstance(ids, list) else []
            if not ids:
                # Same standard as the whole-list exemption above: a per-example opt-out must state a reason.
                if not _substantive(row.get("no_visual_rationale")):
                    errs.append("worked example %r has no visual move and no SUBSTANTIVE no_visual_rationale "
                                "(prose + formulas alone is not a visual move, and a stand-in such as 'n/a' "
                                "is not a reason)" % ex)
                continue
            for vid in ids:
                a = by_id.get(vid)
                if a is None:
                    errs.append("worked example %r references unknown artifact %r" % (ex, vid))
                    continue
                cat = _norm(a.get("evidence_category"))
                if cat in ("code_scaffold", "decorative_image"):
                    errs.append("worked example %r claims %s %r as its visual move — reference the paired "
                                "rendered/static output instead" % (ex, cat, vid))
                elif vid in counted:
                    linked_counted.add(vid)
                else:
                    warns.append("worked example %r references %r, which does not count (%s)"
                                 % (ex, vid, uncounted.get(vid, "uncounted")))

    if min_vis is not None and len(counted) < min_vis:
        warns.append("unmet_visual_standard: %d counted artifact(s) < minimum_visible_artifacts %d"
                     % (len(counted), min_vis))
    if min_ex is not None and len(linked_counted) < min_ex:
        warns.append("unmet_visual_standard: %d counted worked-example visual(s) < minimum_example_visuals %d"
                     % (len(linked_counted), min_ex))
    if profile in floors and min_vis is not None and min_vis < floors[profile] and intensity != "low":
        warns.append("unmet_visual_standard: minimum_visible_artifacts %d is below the %s family floor %d "
                     "(declare visual_intensity 'low' with a rationale to accept this)"
                     % (min_vis, profile, floors[profile]))
    return errs, warns


def _discipline_name_cannot_bind():
    """NEGATIVE PROOF that discipline-name binding cannot reappear through omission, fallback, or default.

    The owner ratified `family_binding_by_discipline_name` = option B: the statistics visual-argument
    standard binds on explicit profile SELECTION. Deleting the stem match is not the same as proving it
    cannot come back — a fallback, a default, or a helper reading `course_family` would restore it silently
    and every fixture would still pass, because every shipped fixture now declares its selection. These are
    synthetic records built to have the OLD discriminator and not the new one.
    """
    errs = []
    # Built from the SHIPPED clean fixture rather than hand-rolled, so this proof exercises a plan the
    # checker really accepts and cannot drift from the record shape it is asserting about.
    _clean = _load(os.path.join(FIXDIR, "visual_argument.clean.yml")) or {}
    plan = _clean.get("visual_argument_plan")
    artifacts = _clean.get("visual_artifacts") or []
    if not plan:
        return ["the negative proof could not load the clean fixture's plan, so it asserts nothing"]

    # (1) A STATS-NAMED course that did NOT select must NOT be bound, and must NOT be asked for a plan.
    for family in ("statistical_inference", "probability_theory", "biostatistics", "bayesian_inference",
                   "regression_analysis", "data_science_foundations", "stochastic_processes"):
        rec = {"schema_type": SCHEMA, SELECTION_FIELD: SELECTION_NOT_SELECTED, "course_family": family,
               "visual_need_decision": "optional"}
        if applies(rec):
            errs.append("a course named %r bound the standard WITHOUT selecting it — discipline-name "
                        "binding has returned" % family)
        e, _w = validate(rec)
        if e:
            errs.append("a declared non-selection named %r produced errors %s — the standard is being "
                        "demanded of a course that did not select it" % (family, e[:1]))

    # (2) A NON-STATS-NAMED course that DID select must be fully bound, plan demanded and evaluated.
    rec = {"schema_type": SCHEMA, SELECTION_FIELD: SELECTION_SELECTED,
           "course_family": "comparative_literature", "visual_need_decision": "required"}
    if not applies(rec):
        errs.append("a selecting composition was not bound because the course name is not a stats one — "
                    "selection must bind regardless of discipline")
    e, _w = validate(rec)
    if not e:
        errs.append("a SELECTED record with no visual_argument_plan and no exemption produced no error; the "
                    "standard is not actually being applied to non-stats-named selectors")
    ok, _w = validate(dict(rec, visual_argument_plan=plan, visual_artifacts=artifacts))
    if ok:
        errs.append("a complete plan under a non-stats course name still failed: %s" % ok[:2])

    # (3) An ABSENT selection is an ERROR, never a silent skip — even with a stats name present.
    rec = {"schema_type": SCHEMA, "course_family": "statistical_inference",
           "visual_need_decision": "optional"}
    if applies(rec):
        errs.append("an ABSENT selection was treated as binding")
    e, _w = validate(rec)
    if not any(SELECTION_FIELD in x for x in e):
        errs.append("an absent selection did not raise the undeclared-discriminator error (got %s) — "
                    "omission is once again a clean skip" % e)

    # (4) The MODULE must not read the stems at all. `_standard()` returning them would let a future edit
    #     re-add a fallback without touching anything a fixture can see.
    std = _standard()
    for part in std:
        if isinstance(part, (set, tuple, list)) and any(
                isinstance(x, str) and x in ("statistic", "biostat", "stochastic") for x in part):
            errs.append("_standard() still returns the discipline stem list, so a fallback could re-bind "
                        "on course name without any fixture noticing")
    return errs


def self_test():
    errs = _discipline_name_cannot_bind()
    fx = [p for p in sorted(glob.glob(os.path.join(FIXDIR, "*.yml")))
          if (_load(p) or {}).get("schema_type") == SCHEMA]
    if not fx:
        return ["self-test found no visual_argument_plan fixtures"]
    for p in fx:
        d = _load(p)
        e, w = validate(d)
        b = os.path.basename(p)
        bad = CHECK_KEY in (d.get("bad_for") or [])
        warn = CHECK_KEY in (d.get("warn_for") or [])
        want = d.get("expect_error_contains")
        if bad and not e:
            errs.append("bad fixture %s produced no ERROR" % b)
        if bad and want and not any(want in x for x in e):
            errs.append("bad fixture %s did not raise the expected error containing %r (errors=%s)" % (b, want, e))
        if warn and e:
            errs.append("warn fixture %s raised an ERROR (expected warnings only): %s" % (b, e))
        if warn and not w:
            errs.append("warn fixture %s raised no WARNING" % b)
        if not bad and not warn and (e or w):
            errs.append("clean fixture %s not clean: errors=%s warns=%s" % (b, e, w))
    return errs


def main(argv):
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--path")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args(argv)
    print("check:visual_argument_plan (stats-family visual-ARGUMENT record; targets advisory)")
    if a.path:
        e, w = validate(_load(a.path))
        for x in e:
            print("  ERROR:", x)
        for x in w:
            print("  WARN:", x)
        print("RESULT: %d ERROR, %d WARN" % (len(e), len(w)))
        return 1 if e else 0
    errs = self_test()
    for x in errs:
        print("  ERROR (self-test):", x)
    print("RESULT: %d ERROR" % len(errs))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
